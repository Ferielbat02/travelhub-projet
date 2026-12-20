import graphene
from graphene_django import DjangoObjectType
from graphql import GraphQLError
from django.contrib.auth.models import User
from django.db import transaction
from django.db.models import Q
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken

from .models import Voyage, Destination, Activite, Participant
from .serializers import STATUTS


# Authentification JWT  

def utilisateur_connecte(info):
    try:
        resultat = JWTAuthentication().authenticate(info.context)
    except InvalidToken:
        raise GraphQLError("Token invalide ou expiré.")
    if resultat is None:
        raise GraphQLError("Authentification requise.")
    return resultat[0]


def voyages_de(user):
    return Voyage.objects.filter(
        Q(proprietaire=user) | Q(participants=user)
    ).distinct()


# -Types (un type par modèle) 

class UtilisateurType(DjangoObjectType):
    class Meta:
        model = User
        fields = ("id", "username")


class ActiviteType(DjangoObjectType):
    class Meta:
        model = Activite
        fields = ("id", "nom", "description", "categorie", "date", "cout", "destination")


class DestinationType(DjangoObjectType):
    class Meta:
        model = Destination
        fields = ("id", "ville", "pays", "date_arrivee", "date_depart", "voyage", "activites")


class VoyageType(DjangoObjectType):
    class Meta:
        model = Voyage
        fields = ("id", "titre", "description", "date_debut", "date_fin",
                  "statut", "proprietaire", "destinations", "created_at")


# Query : lire 

class Query(graphene.ObjectType):
    voyages = graphene.List(VoyageType, statut=graphene.String())
    voyage = graphene.Field(VoyageType, id=graphene.Int(required=True))

    def resolve_voyages(root, info, statut=None):
        user = utilisateur_connecte(info)
        voyages = voyages_de(user)
        if statut:
            voyages = voyages.filter(statut=statut)
        return voyages

    def resolve_voyage(root, info, id):
        user = utilisateur_connecte(info)
        voyage = voyages_de(user).filter(id=id).first()
        if voyage is None:
            raise GraphQLError("Voyage introuvable.")
        return voyage


#  Mutations : créer, modifier, supprimer 

class CreerVoyage(graphene.Mutation):
    class Arguments:
        titre = graphene.String(required=True)
        date_debut = graphene.Date(required=True)
        date_fin = graphene.Date(required=True)
        description = graphene.String()

    voyage = graphene.Field(VoyageType)

    @classmethod
    def mutate(cls, root, info, titre, date_debut, date_fin, description=""):
        user = utilisateur_connecte(info)
        if date_fin < date_debut:
            raise GraphQLError("La date de fin doit être après la date de début.")
        with transaction.atomic():
            voyage = Voyage.objects.create(
                titre=titre, description=description,
                date_debut=date_debut, date_fin=date_fin, proprietaire=user,
            )
            Participant.objects.create(voyage=voyage, utilisateur=user, role="proprietaire")
        return CreerVoyage(voyage=voyage)


class ModifierVoyage(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)
        titre = graphene.String()
        statut = graphene.String()

    voyage = graphene.Field(VoyageType)

    @classmethod
    def mutate(cls, root, info, id, titre=None, statut=None):
        user = utilisateur_connecte(info)
        voyage = voyages_de(user).filter(id=id).first()
        if voyage is None:
            raise GraphQLError("Voyage introuvable.")
        if voyage.proprietaire != user:
            raise GraphQLError("Seul le propriétaire peut modifier ce voyage.")
        if titre:
            voyage.titre = titre
        if statut:
            if statut not in STATUTS:
                raise GraphQLError(f"Statut invalide. Choix possibles : {STATUTS}")
            voyage.statut = statut
        voyage.save()
        return ModifierVoyage(voyage=voyage)


class SupprimerVoyage(graphene.Mutation):
    class Arguments:
        id = graphene.Int(required=True)

    ok = graphene.Boolean()

    @classmethod
    def mutate(cls, root, info, id):
        user = utilisateur_connecte(info)
        voyage = voyages_de(user).filter(id=id).first()
        if voyage is None:
            raise GraphQLError("Voyage introuvable.")
        if voyage.proprietaire != user:
            raise GraphQLError("Seul le propriétaire peut supprimer ce voyage.")
        voyage.delete()
        return SupprimerVoyage(ok=True)


class Mutation(graphene.ObjectType):
    creer_voyage = CreerVoyage.Field()
    modifier_voyage = ModifierVoyage.Field()
    supprimer_voyage = SupprimerVoyage.Field()


schema = graphene.Schema(query=Query, mutation=Mutation)