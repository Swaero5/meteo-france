"""Asynchronous client for Météo-France public observation API."""

from __future__ import annotations

from datetime import datetime, timezone
import logging
import time
from typing import Any

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.exceptions import HomeAssistantError

from .const import API_BASE, LOGGER, STATION_ID, TOKEN_URL


class MeteoFranceApiError(HomeAssistantError):
    """Raised when the Météo-France API cannot provide observations."""


class MeteoFranceApi:
    """Small API client which renews its OAuth2 token automatically."""

    def __init__(self, hass: HomeAssistant, application_id: str) -> None:
        self._session = async_get_clientsession(hass)
        self._application_id = application_id.strip()
        self._access_token: str | None = None
        self._token_expires_at = 0.0

    async def _async_refresh_token(self) -> None:
        """Obtain a short-lived access token using the portal application ID."""
        try:
            async with self._session.post(
                TOKEN_URL,
                data={"grant_type": "client_credentials"},
                headers={"Authorization": f"Basic {self._application_id}"},
                timeout=aiohttp.ClientTimeout(total=20),
            ) as response:
                response.raise_for_status()
                payload = await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise MeteoFranceApiError(
                "Impossible d'obtenir un jeton OAuth2 auprès de Météo-France."
            ) from err

        token = payload.get("access_token")
        if not token:
            raise MeteoFranceApiError(
                "Météo-France n'a pas renvoyé de jeton OAuth2."
            )
        expires_in = int(payload.get("expires_in", 3600))
        self._access_token = str(token)
        self._token_expires_at = time.monotonic() + max(60, expires_in - 90)

    async def async_get_observation(self) -> dict[str, Any]:
        """Fetch the latest hourly observation for Nantes-Bouguenais."""
        if not self._access_token or time.monotonic() >= self._token_expires_at:
            await self._async_refresh_token()

        # The hourly product is made available around HH:10 UTC.
        now = datetime.now(timezone.utc)
        requested_time = now.replace(minute=0, second=0, microsecond=0)
        date_param = requested_time.strftime("%Y-%m-%dT%H:%M:%SZ")
        url = f"{API_BASE}/station/horaire"
        params = {
            "id_station": STATION_ID,
            "date": date_param,
            "format": "json",
        }

        for attempt in range(2):
            try:
                async with self._session.get(
                    url,
                    params=params,
                    headers={
                        "Authorization": f"Bearer {self._access_token}",
                        "Accept": "application/json",
                    },
                    timeout=aiohttp.ClientTimeout(total=25),
                ) as response:
                    if response.status == 401 and attempt == 0:
                        await self._async_refresh_token()
                        continue
                    response.raise_for_status()
                    payload = await response.json(content_type=None)
                    return self._extract_observation(payload)
            except aiohttp.ClientResponseError as err:
                raise MeteoFranceApiError(
                    f"Erreur HTTP Météo-France ({err.status}). Vérifiez l'abonnement à l'API DPObs."
                ) from err
            except (aiohttp.ClientError, TimeoutError, ValueError) as err:
                raise MeteoFranceApiError(
                    "Impossible de récupérer les observations de Nantes-Bouguenais."
                ) from err

        raise MeteoFranceApiError("Authentification Météo-France refusée.")

    @staticmethod
    def _extract_observation(payload: Any) -> dict[str, Any]:
        """Normalize JSON object, list or GeoJSON feature response."""
        if isinstance(payload, dict):
            if "properties" in payload and isinstance(payload["properties"], dict):
                return payload["properties"]
            if "features" in payload and payload["features"]:
                return MeteoFranceApi._extract_observation(payload["features"][0])
            if "data" in payload and isinstance(payload["data"], list) and payload["data"]:
                return MeteoFranceApi._extract_observation(payload["data"][0])
            return payload

        if isinstance(payload, list) and payload:
            return MeteoFranceApi._extract_observation(payload[0])

        raise MeteoFranceApiError(
            "La réponse Météo-France ne contient aucune observation pour cette station."
        )
