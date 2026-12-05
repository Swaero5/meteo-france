"""Constants for the Météo-France Bouguenais integration."""

from datetime import timedelta
import logging

DOMAIN = "meteofrance_bouguenais"
NAME = "Météo-France Bouguenais"
STATION_ID = "44020001"
STATION_NAME = "Nantes-Bouguenais"
STATION_LATITUDE = 47.15
STATION_LONGITUDE = -1.608833
API_BASE = "https://public-api.meteofrance.fr/public/DPObs/v2"
TOKEN_URL = "https://portail-api.meteofrance.fr/token"
SCAN_INTERVAL = timedelta(minutes=10)
LOGGER = logging.getLogger(__package__)
