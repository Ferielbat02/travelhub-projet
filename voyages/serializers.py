from rest_framework import serializers
from .models import Voyage, Destination, Activite, Participant

STATUTS = ["planifie", "en_cours", "termine", "annule"]


class VoyageSerializer(serializers.ModelSerializer):
    proprietaire = serializers.ReadOnlyField(source="proprietaire.username")

    class Meta:
        model = Voyage
        fields = ["id", "titre", "description", "date_debut", "date_fin",
                  "statut", "proprietaire", "created_at"]

    def validate_statut(self, value):
        if value not in STATUTS:
            raise serializers.ValidationError(
                f"Statut invalide. Choix possibles : {STATUTS}"
            )
        return value

    def validate(self, data):
        debut = data.get("date_debut", getattr(self.instance, "date_debut", None))
        fin = data.get("date_fin", getattr(self.instance, "date_fin", None))
        if debut and fin and fin < debut:
            raise serializers.ValidationError(
                "La date de fin doit être après la date de début."
            )
        return data


class DestinationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Destination
        fields = ["id", "voyage", "ville", "pays", "date_arrivee", "date_depart"]

    def validate(self, data):
        voyage = data.get("voyage", getattr(self.instance, "voyage", None))
        arrivee = data.get("date_arrivee", getattr(self.instance, "date_arrivee", None))
        depart = data.get("date_depart", getattr(self.instance, "date_depart", None))
        if arrivee and depart and depart < arrivee:
            raise serializers.ValidationError(
                "La date de départ doit être après la date d'arrivée."
            )
        if voyage and arrivee and depart:
            if arrivee < voyage.date_debut or depart > voyage.date_fin:
                raise serializers.ValidationError(
                    "Les dates de la destination doivent être dans les dates du voyage."
                )
        return data


class ActiviteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Activite
        fields = ["id", "destination", "nom", "description", "categorie",
                  "date", "cout"]

    def validate_cout(self, value):
        if value < 0:
            raise serializers.ValidationError("Le coût ne peut pas être négatif.")
        return value

    def validate(self, data):
        destination = data.get("destination", getattr(self.instance, "destination", None))
        date = data.get("date", getattr(self.instance, "date", None))
        if destination and date:
            if date < destination.date_arrivee or date > destination.date_depart:
                raise serializers.ValidationError(
                    "La date de l'activité doit être pendant le séjour à la destination."
                )
        return data


class ParticipantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Participant
        fields = ["id", "voyage", "utilisateur", "role", "date_ajout"]