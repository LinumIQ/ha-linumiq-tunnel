"""Binary sensors of the LinumIQ Tunnel integration."""

from homeassistant.components.binary_sensor import BinarySensorDeviceClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .companion.binary_sensor import (
    CompanionBinarySensorDescription,
    async_add_binary_sensors,
)
from .companion.coordinator import CompanionConfigEntry
from .companion.payload import as_bool, value_at

# The coordinator does all requests
PARALLEL_UPDATES = 0

CONNECTED = CompanionBinarySensorDescription(
    key="connected",
    translation_key="connected",
    device_class=BinarySensorDeviceClass.CONNECTIVITY,
    value_fn=lambda payload: as_bool(value_at(payload, "connected")),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: CompanionConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add Running, Problem and Connected."""
    async_add_binary_sensors(entry, async_add_entities, (CONNECTED,))
