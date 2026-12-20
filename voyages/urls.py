from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import (VoyageViewSet, DestinationViewSet, ActiviteViewSet,
                    ParticipantViewSet, DestinationDetailsView)

router = DefaultRouter()
router.register("voyages", VoyageViewSet, basename="voyage")
router.register("destinations", DestinationViewSet, basename="destination")
router.register("activites", ActiviteViewSet, basename="activite")
router.register("participants", ParticipantViewSet, basename="participant")

urlpatterns = router.urls + [
    path("destinations/<int:pk>/details/", DestinationDetailsView.as_view(),
         name="destination-details"),
]