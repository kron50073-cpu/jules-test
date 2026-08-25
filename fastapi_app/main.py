import os
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import httpx

app = FastAPI(
    title="Quantum Google Launcher Gateway",
    description="Microservice built with FastAPI orchestrating single-button Google launches via Django REST API.",
    version="1.0.0"
)

DJANGO_API_BASE_URL = os.getenv("DJANGO_API_BASE_URL", "http://127.0.0.1:8000/api")


class LaunchRequest(BaseModel):
    target_name: str = "google"


@app.get("/", response_class=HTMLResponse)
async def serve_index():
    static_file_path = os.path.join(os.path.dirname(__file__), "static", "index.html")
    if os.path.exists(static_file_path):
        with open(static_file_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    raise HTTPException(status_code=404, detail="Index file not found")


@app.post("/api/v1/launch")
async def launch_target(request: Request, launch_data: LaunchRequest):
    target_name = launch_data.target_name

    async with httpx.AsyncClient() as client:
        # Step 1: Query Django REST API for target details
        try:
            target_res = await client.get(f"{DJANGO_API_BASE_URL}/targets/{target_name}/", timeout=5.0)
        except httpx.RequestError as exc:
            # Fallback if Django API backend is unreachable during direct standalone execution
            return JSONResponse(
                content={
                    "status": "launched_with_fallback",
                    "url": "https://google.com",
                    "target": target_name,
                    "warning": f"Django backend error: {exc}"
                }
            )

        if target_res.status_code != 200:
            target_url = "https://google.com"
            target_id = None
        else:
            target_data = target_res.json()
            target_url = target_data.get("url", "https://google.com")
            target_id = target_data.get("id")

        # Step 2: Log event back to Django REST API asynchronously
        client_ip = request.client.host if request.client else "127.0.0.1"
        user_agent = request.headers.get("user-agent", "Unknown")

        try:
            await client.post(
                f"{DJANGO_API_BASE_URL}/clicks/",
                json={
                    "target": target_id,
                    "client_ip": client_ip,
                    "user_agent": user_agent,
                    "source": "fastapi_gateway"
                },
                timeout=5.0
            )
        except httpx.RequestError:
            pass  # Audit log failure is non-blocking

        return {
            "status": "success",
            "url": target_url,
            "target": target_name
        }


@app.get("/api/v1/stats")
async def get_stats():
    async with httpx.AsyncClient() as client:
        try:
            summary_res = await client.get(f"{DJANGO_API_BASE_URL}/clicks/summary/", timeout=5.0)
            if summary_res.status_code == 200:
                return {"status": "online", "analytics": summary_res.json()}
        except httpx.RequestError:
            pass

    return {
        "status": "degraded",
        "analytics": {"total_clicks": 0, "google_clicks": 0, "recent_events": []}
    }


# Mount static files directory if needed
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")
