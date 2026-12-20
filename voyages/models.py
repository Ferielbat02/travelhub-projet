from django.db import models
from django.contrib.auth.models import User


class Voyage(models.Model):
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    date_debut = models.DateField()
    date_fin = models.DateField()
    statut = models.CharField(max_length=20, default="planifie")
    proprietaire = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="voyages_crees"
    )
    participants = models.ManyToManyField(
        User, through="Participant", related_name="voyages_participes"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titre


class Destination(models.Model):
    voyage = models.ForeignKey(
        Voyage, on_delete=models.CASCADE, related_name="destinations"
    )
    ville = models.CharField(max_length=100)
    pays = models.CharField(max_length=100)
    date_arrivee = models.DateField()
    date_depart = models.DateField()

    def __str__(self):
        return f"{self.ville}, {self.pays}"


class Activite(models.Model):
    destination = models.ForeignKey(
        Destination, on_delete=models.CASCADE, related_name="activites"
    )
    nom = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    categorie = models.CharField(max_length=50)
    date = models.DateField()
    cout = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return self.nom


class Participant(models.Model):
    voyage = models.ForeignKey(Voyage, on_delete=models.CASCADE)
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, default="participant")
    date_ajout = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("voyage", "utilisateur")

    def __str__(self):
        return f"{self.utilisateur} - {self.voyage}"