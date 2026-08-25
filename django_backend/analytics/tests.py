from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from .models import TargetUrl, ClickEvent


class AnalyticsApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.target = TargetUrl.objects.create(
            name="google",
            url="https://google.com",
            description="Google search engine"
        )

    def test_get_target_list(self):
        response = self.client.get("/api/targets/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_get_target_detail(self):
        response = self.client.get("/api/targets/google/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["url"], "https://google.com")

    def test_create_click_event(self):
        response = self.client.post("/api/clicks/", {
            "target": self.target.id,
            "client_ip": "127.0.0.1",
            "user_agent": "TestAgent",
            "source": "fastapi"
        })
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ClickEvent.objects.count(), 1)

    def test_summary_endpoint(self):
        ClickEvent.objects.create(target=self.target, source="fastapi")
        response = self.client.get("/api/clicks/summary/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_clicks"], 1)
        self.assertEqual(response.data["google_clicks"], 1)
