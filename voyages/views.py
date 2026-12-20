from django.db import transaction
from django.db.models import Q
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated, BasePermission, SAFE_METHODS
from rest_framework.exceptions import PermissionDenied

from .models import Voyage, Destination, Activite, Participant
from .serializers import (VoyageSerializer, DestinationSerializer,
                          ActiviteSerializer, ParticipantSerializer)
import requests
from rest_framework.views import APIView
from rest_framework.response import Response
from .services import geocoder, meteo, infos_pays

def voyage_de(obj):
    """Retrouve le voyage lié à n'importe quel objet."""
    if isinstance(obj, Voyage):
        return obj
    if isinstance(obj, Activite):
        return obj.destination.voyage
    return obj.voyage


def verifier_proprietaire(voyage, user):
    if voyage.proprietaire != user:
        raise PermissionDenied("Seul le propriétaire du voyage peut faire cette action.")


class EstProprietaireOuLecture(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return voyage_de(obj).proprietaire == request.user


class VoyageViewSet(ModelViewSet):
    serializer_class = VoyageSerializer
    permission_classes = [IsAuthenticated, EstProprietaireOuLecture]

    def get_queryset(self):
        user = self.request.user
        voyages = Voyage.objects.filter(
            Q(proprietaire=user) | Q(participants=user)
        ).distinct()

        statut = self.request.GET.get("statut")
        if statut:
            voyages = voyages.filter(statut=statut)

        titre = self.request.GET.get("titre")
        if titre:
            voyages = voyages.filter(titre__icontains=titre)

        apres = self.request.GET.get("apres")
        if apres:
            voyages = voyages.filter(date_debut__gte=apres)

        tri = self.request.GET.get("tri")
        if tri in ["titre", "-titre", "date_debut", "-date_debut"]:
            voyages = voyages.order_by(tri)

        return voyages

    def perform_create(self, serializer):
        with transaction.atomic():
            voyage = serializer.save(proprietaire=self.request.user)
            Participant.objects.create(
                voyage=voyage, utilisateur=self.request.user, role="proprietaire"
            )


class DestinationViewSet(ModelViewSet):
    serializer_class = DestinationSerializer
    permission_classes = [IsAuthenticated, EstProprietaireOuLecture]

    def get_queryset(self):
        user = self.request.user
        destinations = Destination.objects.filter(
            Q(voyage__proprietaire=user) | Q(voyage__participants=user)
        ).distinct()

        pays = self.request.GET.get("pays")
        if pays:
            destinations = destinations.filter(pays__icontains=pays)

        return destinations.order_by("date_arrivee")

    def perform_create(self, serializer):
        verifier_proprietaire(serializer.validated_data["voyage"], self.request.user)
        serializer.save()

    def perform_update(self, serializer):
        voyage = serializer.validated_data.get("voyage", serializer.instance.voyage)
        verifier_proprietaire(voyage, self.request.user)
        serializer.save()


class ActiviteViewSet(ModelViewSet):
    serializer_class = ActiviteSerializer
    permission_classes = [IsAuthenticated, EstProprietaireOuLecture]

    def get_queryset(self):
        user = self.request.user
        activites = Activite.objects.filter(
            Q(destination__voyage__proprietaire=user)
            | Q(destination__voyage__participants=user)
        ).distinct()

        categorie = self.request.GET.get("categorie")
        if categorie:
            activites = activites.filter(categorie=categorie)

        cout_max = self.request.GET.get("cout_max")
        if cout_max:
            activites = activites.filter(cout__lte=cout_max)

        return activites.order_by("date")

    def perform_create(self, serializer):
        verifier_proprietaire(serializer.validated_data["destination"].voyage,
                              self.request.user)
        serializer.save()

    def perform_update(self, serializer):
        destination = serializer.validated_data.get(
            "destination", serializer.instance.destination
        )
        verifier_proprietaire(destination.voyage, self.request.user)
        serializer.save()


class ParticipantViewSet(ModelViewSet):
    serializer_class = ParticipantSerializer
    permission_classes = [IsAuthenticated, EstProprietaireOuLecture]

    def get_queryset(self):
        user = self.request.user
        return Participant.objects.filter(
            Q(voyage__proprietaire=user) | Q(voyage__participants=user)
        ).distinct()

    def perform_create(self, serializer):
        verifier_proprietaire(serializer.validated_data["voyage"], self.request.user)
        serializer.save()

class DestinationDetailsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        user = request.user
        try:
            destination = Destination.objects.filter(
                Q(voyage__proprietaire=user) | Q(voyage__participants=user)
            ).distinct().get(pk=pk)
        except Destination.DoesNotExist:
            return Response({"detail": "Destination introuvable."}, status=404)

        resultat = {
            "destination": DestinationSerializer(destination).data,
            "activites": ActiviteSerializer(destination.activites.all(), many=True).data,
            "geolocalisation": None,
            "meteo": None,
            "pays": None,
            "erreurs": [],
        }

        try:
            lieu = geocoder(destination.ville)
            if lieu is None:
                resultat["erreurs"].append("Destination introuvable sur Open-Meteo.")
            else:
                resultat["geolocalisation"] = lieu
                resultat["meteo"] = meteo(lieu["latitude"], lieu["longitude"])
                if resultat["meteo"] is None:
                    resultat["erreurs"].append("Aucune donnée météo disponible.")
        except requests.RequestException:
            resultat["erreurs"].append("Le service Open-Meteo est inaccessible.")

        if resultat["geolocalisation"]:
            try:
                resultat["pays"] = infos_pays(resultat["geolocalisation"]["code_pays"])
                if resultat["pays"] is None:
                    resultat["erreurs"].append("Aucune information trouvée pour ce pays.")
            except requests.RequestException:
                resultat["erreurs"].append("Le service Countries est inaccessible.")

        return Response(resultat)
