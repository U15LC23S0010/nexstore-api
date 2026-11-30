from rest_framework.routers import DefaultRouter
from shuttle.views import ShuttleViewSet

router = DefaultRouter()
router.register("shuttles", ShuttleViewSet, basename="shuttles")

urlpatterns = router.urls