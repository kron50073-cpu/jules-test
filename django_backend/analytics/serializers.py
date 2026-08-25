from rest_framework import serializers
from .models import TargetUrl, ClickEvent


class TargetUrlSerializer(serializers.ModelSerializer):
    class Meta:
        model = TargetUrl
        fields = ["id", "name", "url", "description", "created_at", "updated_at"]


class ClickEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = ClickEvent
        fields = ["id", "target", "client_ip", "user_agent", "source", "timestamp"]
