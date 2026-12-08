"""Sensors of the LinumIQ Tunnel integration."""

from homeassistant.components.sensor import SensorDeviceClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .companion.coordinator import CompanionConfigEntry
from .companion.payload import as_enum, as_text, value_at
from .companion.sensor import CompanionSensorDescription, async_add_sensors
from .const import TUNNEL_STATES

# The coordinator does all requests
PARALLEL_UPDATES = 0

SENSORS = (
    CompanionSensorDescription(
        key="status",
        translation_key="status",
        device_class=SensorDeviceClass.ENUM,
        options=list(TUNNEL_STATES),
        value_fn=lambda payload: as_enum(value_at(payload, "state"), TUNNEL_STATES),
    ),
    CompanionSensorDescription(
        key="public_url",
        translation_key="public_url",
        value_fn=lambda payload: as_text(value_at(payload, "public_url")),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: CompanionConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add Status and Public URL."""
    async_add_sensors(entry, async_add_entities, SENSORS)
