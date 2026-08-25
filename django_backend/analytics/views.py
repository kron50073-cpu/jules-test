from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import TargetUrl, ClickEvent
from .serializers import TargetUrlSerializer, ClickEventSerializer


class TargetUrlViewSet(viewsets.ModelViewSet):
    queryset = TargetUrl.objects.all()
    serializer_class = TargetUrlSerializer
    lookup_field = "name"


class ClickEventViewSet(viewsets.ModelViewSet):
    queryset = ClickEvent.objects.all().order_by("-timestamp")
    serializer_class = ClickEventSerializer

    @action(detail=False, methods=["get"])
    def summary(self, request):
        total_clicks = ClickEvent.objects.count()
        google_target = TargetUrl.objects.filter(name="google").first()
        google_clicks = ClickEvent.objects.filter(target=google_target).count() if google_target else 0
        recent_clicks = ClickEvent.objects.order_by("-timestamp")[:5]
        recent_serializer = ClickEventSerializer(recent_clicks, many=True)
        return Response({
            "total_clicks": total_clicks,
            "google_clicks": google_clicks,
            "recent_events": recent_serializer.data
        })
