from django.db import models


class TargetUrl(models.Model):
    name = models.CharField(max_length=100, unique=True, default="google")
    url = models.URLField(default="https://google.com")
    description = models.CharField(max_length=255, default="Default search engine target")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name}: {self.url}"


class ClickEvent(models.Model):
    target = models.ForeignKey(TargetUrl, on_delete=models.SET_NULL, null=True, related_name="clicks")
    client_ip = models.CharField(max_length=45, blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    source = models.CharField(max_length=100, default="fastapi")
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Click on {self.target} at {self.timestamp}"
