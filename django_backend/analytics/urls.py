from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TargetUrlViewSet, ClickEventViewSet

router = DefaultRouter()
router.register(r"targets", TargetUrlViewSet, basename="target")
router.register(r"clicks", ClickEventViewSet, basename="click")

urlpatterns = [
    path("", include(router.urls)),
]
