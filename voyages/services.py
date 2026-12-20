import requests

TIMEOUT = 10  # on attend au maximum 10 secondes une réponse


def geocoder(ville):
    """Open-Meteo (REST) : trouve les coordonnées d'une ville."""
    reponse = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": ville, "count": 1, "language": "fr", "format": "json"},
        timeout=TIMEOUT,
    )
    reponse.raise_for_status()
    resultats = reponse.json().get("results")
    if not resultats:
        return None
    lieu = resultats[0]
    return {
        "ville": lieu.get("name"),
        "latitude": lieu.get("latitude"),
        "longitude": lieu.get("longitude"),
        "code_pays": lieu.get("country_code"),
    }


def meteo(latitude, longitude):
    """Open-Meteo (REST) : la météo actuelle à ces coordonnées."""
    reponse = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m,precipitation,wind_speed_10m,weather_code",
        },
        timeout=TIMEOUT,
    )
    reponse.raise_for_status()
    actuel = reponse.json().get("current")
    if not actuel:
        return None
    return {
        "temperature_c": actuel.get("temperature_2m"),
        "precipitations_mm": actuel.get("precipitation"),
        "vent_kmh": actuel.get("wind_speed_10m"),
        "code_meteo": actuel.get("weather_code"),
    }


REQUETE_PAYS = """
query ($code: ID!) {
  country(code: $code) {
    name
    capital
    currency
    continent { name }
    languages { name }
  }
}
"""


def infos_pays(code_pays):
    """Countries (GraphQL) : seulement les infos utiles sur un pays."""
    reponse = requests.post(
        "https://countries.trevorblades.com/",
        json={"query": REQUETE_PAYS, "variables": {"code": code_pays}},
        timeout=TIMEOUT,
    )
    reponse.raise_for_status()
    pays = (reponse.json().get("data") or {}).get("country")
    if not pays:
        return None
    return {
        "nom": pays["name"],
        "capitale": pays["capital"],
        "continent": pays["continent"]["name"],
        "monnaie": pays["currency"],
        "langues": [langue["name"] for langue in pays["languages"]],
    }