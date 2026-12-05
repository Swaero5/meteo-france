"""Sensor entities for Météo-France Bouguenais."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Callable

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    UnitOfLength,
    UnitOfPressure,
    UnitOfSpeed,
    UnitOfTemperature,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    DOMAIN,
    NAME,
    STATION_ID,
    STATION_LATITUDE,
    STATION_LONGITUDE,
    STATION_NAME,
)


def _number(data: dict[str, Any], *keys: str) -> float | None:
    for key in keys:
        value = data.get(key)
        if value is not None:
            try:
                return float(value)
            except (TypeError, ValueError):
                return None
    return None


def _kelvin(data: dict[str, Any], *keys: str) -> float | None:
    value = _number(data, *keys)
    return round(value - 273.15, 2) if value is not None else None


def _kmh(data: dict[str, Any], *keys: str) -> float | None:
    value = _number(data, *keys)
    return round(value * 3.6, 2) if value is not None else None


def _hpa(data: dict[str, Any], *keys: str) -> float | None:
    value = _number(data, *keys)
    return round(value / 100, 2) if value is not None else None


def _km(data: dict[str, Any], *keys: str) -> float | None:
    value = _number(data, *keys)
    return round(value / 1000, 3) if value is not None else None


def _ray_wm2(data: dict[str, Any]) -> float | None:
    # ray_glo01 is hourly global radiation in J/m²; divide by 3600 s.
    value = _number(data, "ray_glo01", "ray_glob1")
    return round(value / 3600, 2) if value is not None else None


def _timestamp(data: dict[str, Any], *keys: str) -> datetime | None:
    for key in keys:
        value = data.get(key)
        if value:
            try:
                parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=datetime.now().astimezone().tzinfo)
                return parsed
            except ValueError:
                continue
    return None


@dataclass(frozen=True, kw_only=True)
class MeteoFranceSensorDescription(SensorEntityDescription):
    """Describe a Météo-France sensor."""

    value_fn: Callable[[dict[str, Any]], Any]


SENSORS: tuple[MeteoFranceSensorDescription, ...] = (
    MeteoFranceSensorDescription(
        key="temperature", translation_key="temperature", name="Température",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _kelvin(d, "t"),
    ),
    MeteoFranceSensorDescription(
        key="temperature_min", translation_key="temperature_min", name="Température minimale",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _kelvin(d, "tn", "t_min"),
    ),
    MeteoFranceSensorDescription(
        key="temperature_max", translation_key="temperature_max", name="Température maximale",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _kelvin(d, "tx", "t_max"),
    ),
    MeteoFranceSensorDescription(
        key="point_de_rosee", translation_key="point_de_rosee", name="Point de rosée",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _kelvin(d, "td"),
    ),
    MeteoFranceSensorDescription(
        key="humidite", translation_key="humidite", name="Humidité",
        native_unit_of_measurement="%", device_class=SensorDeviceClass.HUMIDITY,
        state_class=SensorStateClass.MEASUREMENT, value_fn=lambda d: _number(d, "u"),
    ),
    MeteoFranceSensorDescription(
        key="humidite_min", translation_key="humidite_min", name="Humidité minimale",
        native_unit_of_measurement="%", state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _number(d, "un"),
    ),
    MeteoFranceSensorDescription(
        key="humidite_max", translation_key="humidite_max", name="Humidité maximale",
        native_unit_of_measurement="%", state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _number(d, "ux"),
    ),
    MeteoFranceSensorDescription(
        key="vent_moyen", translation_key="vent_moyen", name="Vent moyen",
        native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR,
        device_class=SensorDeviceClass.WIND_SPEED, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _kmh(d, "ff"),
    ),
    MeteoFranceSensorDescription(
        key="direction_vent", translation_key="direction_vent", name="Direction du vent",
        native_unit_of_measurement="°", state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _number(d, "dd"),
    ),
    MeteoFranceSensorDescription(
        key="vent_max_moyen", translation_key="vent_max_moyen", name="Vent maximal moyen",
        native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR,
        device_class=SensorDeviceClass.WIND_SPEED, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _kmh(d, "fxy"),
    ),
    MeteoFranceSensorDescription(
        key="direction_vent_max", translation_key="direction_vent_max", name="Direction du vent maximal",
        native_unit_of_measurement="°", state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _number(d, "dxy"),
    ),
    MeteoFranceSensorDescription(
        key="rafale_max", translation_key="rafale_max", name="Rafale maximale",
        native_unit_of_measurement=UnitOfSpeed.KILOMETERS_PER_HOUR,
        device_class=SensorDeviceClass.WIND_SPEED, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _kmh(d, "fxi10", "fxi"),
    ),
    MeteoFranceSensorDescription(
        key="direction_rafale", translation_key="direction_rafale", name="Direction de la rafale",
        native_unit_of_measurement="°", state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _number(d, "dxi10", "dxi"),
    ),
    MeteoFranceSensorDescription(
        key="precipitations", translation_key="precipitations", name="Précipitations sur la période",
        native_unit_of_measurement="mm", state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _number(d, "rr1", "rr_per"),
    ),
    MeteoFranceSensorDescription(
        key="visibilite", translation_key="visibilite", name="Visibilité",
        native_unit_of_measurement=UnitOfLength.KILOMETERS,
        device_class=SensorDeviceClass.DISTANCE, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _km(d, "vv"),
    ),
    MeteoFranceSensorDescription(
        key="nebulosite", translation_key="nebulosite", name="Nébulosité",
        native_unit_of_measurement="octas", state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _number(d, "n"),
    ),
    MeteoFranceSensorDescription(
        key="pression_station", translation_key="pression_station", name="Pression à la station",
        native_unit_of_measurement=UnitOfPressure.HPA,
        device_class=SensorDeviceClass.PRESSURE, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _hpa(d, "pres"),
    ),
    MeteoFranceSensorDescription(
        key="pression_mer", translation_key="pression_mer", name="Pression au niveau de la mer",
        native_unit_of_measurement=UnitOfPressure.HPA,
        device_class=SensorDeviceClass.PRESSURE, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _hpa(d, "pmer"),
    ),
    MeteoFranceSensorDescription(
        key="ensoleillement", translation_key="ensoleillement", name="Durée d'ensoleillement",
        native_unit_of_measurement="min", state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _number(d, "insolh"),
    ),
    MeteoFranceSensorDescription(
        key="rayonnement_global", translation_key="rayonnement_global", name="Rayonnement global horaire",
        native_unit_of_measurement="J/m²", state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _number(d, "ray_glo01", "ray_glob1"),
    ),
    MeteoFranceSensorDescription(
        key="puissance_solaire_moyenne", translation_key="puissance_solaire_moyenne",
        name="Puissance solaire moyenne sur l'heure", native_unit_of_measurement="W/m²",
        state_class=SensorStateClass.MEASUREMENT, value_fn=_ray_wm2,
    ),
    MeteoFranceSensorDescription(
        key="temperature_sol_10cm", translation_key="temperature_sol_10cm", name="Température du sol à 10 cm",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _kelvin(d, "t_10"),
    ),
    MeteoFranceSensorDescription(
        key="temperature_sol_20cm", translation_key="temperature_sol_20cm", name="Température du sol à 20 cm",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _kelvin(d, "t_20"),
    ),
    MeteoFranceSensorDescription(
        key="temperature_sol_50cm", translation_key="temperature_sol_50cm", name="Température du sol à 50 cm",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _kelvin(d, "t_50"),
    ),
    MeteoFranceSensorDescription(
        key="temperature_sol_100cm", translation_key="temperature_sol_100cm", name="Température du sol à 100 cm",
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE, state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _kelvin(d, "t_100"),
    ),
    MeteoFranceSensorDescription(
        key="neige_au_sol", translation_key="neige_au_sol", name="Hauteur de neige au sol",
        native_unit_of_measurement="m", state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: _number(d, "sss", "ss"),
    ),
    MeteoFranceSensorDescription(
        key="etat_sol", translation_key="etat_sol", name="État du sol (code)",
        native_unit_of_measurement=None, value_fn=lambda d: _number(d, "etat_sol"),
    ),
    MeteoFranceSensorDescription(
        key="heure_observation", translation_key="heure_observation", name="Heure de validité de l'observation",
        device_class=SensorDeviceClass.TIMESTAMP, value_fn=lambda d: _timestamp(d, "validity_time"),
    ),
    MeteoFranceSensorDescription(
        key="heure_reference", translation_key="heure_reference", name="Heure de référence de l'observation",
        device_class=SensorDeviceClass.TIMESTAMP, value_fn=lambda d: _timestamp(d, "reference_time"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities
) -> None:
    """Set up sensor entities."""
    coordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        MeteoFranceSensor(coordinator, description) for description in SENSORS
    )


class MeteoFranceSensor(CoordinatorEntity, SensorEntity):
    """Representation of one Météo-France observation."""

    entity_description: MeteoFranceSensorDescription

    def __init__(self, coordinator, description: MeteoFranceSensorDescription) -> None:
        super().__init__(coordinator)
        self.entity_description = description
        self._attr_unique_id = f"{STATION_ID}_{description.key}"
        self._attr_has_entity_name = True
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, STATION_ID)},
            name=STATION_NAME,
            manufacturer="Météo-France",
            model="Station météorologique RADOME",
            configuration_url="https://donneespubliques.meteofrance.fr/",
            suggested_area="Extérieur",
        )

    @property
    def native_value(self):
        """Return the converted sensor value."""
        if not self.coordinator.data:
            return None
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Expose observation metadata without exposing credentials."""
        data = self.coordinator.data or {}
        return {
            "station_id": STATION_ID,
            "station": STATION_NAME,
            "latitude": data.get("lat", STATION_LATITUDE),
            "longitude": data.get("lon", STATION_LONGITUDE),
            "date_insertion": data.get("insert_time"),
            "source": "Météo-France – DPObs",
        }
