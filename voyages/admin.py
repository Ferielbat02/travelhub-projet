from django.contrib import admin
from .models import Voyage, Destination, Activite, Participant


@admin.register(Voyage)
class VoyageAdmin(admin.ModelAdmin):
    list_display = ("titre", "proprietaire", "date_debut", "date_fin", "statut")
    search_fields = ("titre", "description")
    list_filter = ("statut", "date_debut")


@admin.register(Destination)
class DestinationAdmin(admin.ModelAdmin):
    list_display = ("ville", "pays", "voyage", "date_arrivee", "date_depart")
    search_fields = ("ville", "pays")
    list_filter = ("pays",)


@admin.register(Activite)
class ActiviteAdmin(admin.ModelAdmin):
    list_display = ("nom", "categorie", "destination", "date", "cout")
    search_fields = ("nom", "categorie")
    list_filter = ("categorie", "date")


@admin.register(Participant)
class ParticipantAdmin(admin.ModelAdmin):
    list_display = ("utilisateur", "voyage", "role", "date_ajout")
    list_filter = ("role",)