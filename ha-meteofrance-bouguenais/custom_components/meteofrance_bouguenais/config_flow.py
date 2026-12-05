"""Config flow for Météo-France Bouguenais."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import selector

from .api import MeteoFranceApi, MeteoFranceApiError
from .const import DOMAIN, NAME


class MeteoFranceBouguenaisConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Météo-France Bouguenais."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Ask for the Météo-France OAuth2 application ID."""
        errors: dict[str, str] = {}
        if user_input is not None:
            await self.async_set_unique_id("44020001")
            self._abort_if_unique_id_configured()
            try:
                api = MeteoFranceApi(self.hass, user_input["application_id"])
                await api.async_get_observation()
            except MeteoFranceApiError:
                errors["base"] = "cannot_connect"
            except (HomeAssistantError, ValueError):
                errors["base"] = "invalid_auth"
            else:
                return self.async_create_entry(
                    title=NAME,
                    data={"application_id": user_input["application_id"].strip()},
                )

        schema = vol.Schema(
            {
                vol.Required("application_id"): selector.TextSelector(
                    selector.TextSelectorConfig(type=selector.TextSelectorType.TEXT)
                )
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=schema,
            errors=errors,
            description_placeholders={
                "help": "Saisissez la valeur située après « Authorization: Basic » dans la commande cURL du portail Météo-France. Ne saisissez pas le jeton Bearer temporaire."
            },
        )
