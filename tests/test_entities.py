"""Tests of the entities of the LinumIQ Tunnel integration."""

from collections.abc import Callable
from typing import Any

import pytest

from custom_components.linumiq_tunnel.const import TUNNEL_STATES
from homeassistant.const import STATE_OFF, STATE_ON, STATE_UNKNOWN
from homeassistant.core import HomeAssistant, State
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant.common import MockConfigEntry

from .const import DOMAIN, STATUS

pytestmark = pytest.mark.usefixtures("running_app")

ENTITIES = {
    ("binary_sensor", "running"),
    ("binary_sensor", "problem"),
    ("binary_sensor", "connected"),
    ("sensor", "status"),
    ("sensor", "public_url"),
    ("switch", "app"),
    ("switch", "start_on_boot"),
    ("switch", "watchdog"),
    ("switch", "auto_update"),
    ("switch", "show_in_sidebar"),
}


async def setup_with_status(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    status: Callable[..., None],
    payload: dict[str, Any],
) -> None:
    """Set up the entry with the app answering the payload."""
    status(payload)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


def get_state(hass: HomeAssistant, platform: str, key: str) -> State:
    """Return the state of the entity with the given key."""
    entity_id = er.async_get(hass).async_get_entity_id(
        platform, DOMAIN, f"{DOMAIN}_{key}"
    )
    assert entity_id is not None
    state = hass.states.get(entity_id)
    assert state is not None
    return state


async def test_entities(
    hass: HomeAssistant,
    config_entry: MockConfigEntry,
    status: Callable[..., None],
    entity_registry: er.EntityRegistry,
) -> None:
    """A connected tunnel."""
    await setup_with_status(hass, config_entry, status, STATUS)

    entries = er.async_entries_for_config_entry(entity_registry, config_entry.entry_id)
    assert {(entry.domain, entry.unique_id) for entry in entries} == {
        (platform, f"{DOMAIN}_{key}") for platform, key in ENTITIES
    }
    assert get_state(hass, "binary_sensor", "running").state == STATE_ON
    problem = get_state(hass, "binary_sensor", "problem")
    assert problem.state == STATE_OFF
    assert problem.attributes["messages"] == []
    assert get_state(hass, "binary_sensor", "connected").state == STATE_ON
    tunnel = get_state(hass, "sensor", "status")
    assert tunnel.state == "connected"
    assert tunnel.attributes["options"] == list(TUNNEL_STATES)
    assert get_state(hass, "sensor", "public_url").state == "https://myhome.example.com"


async def test_not_paired(
    hass: HomeAssistant, config_entry: MockConfigEntry, status: Callable[..., None]
) -> None:
    """A pairing in progress: no public address yet."""
    payload = {
        **STATUS,
        "state": "pairing",
        "paired": False,
        "connected": False,
        "subdomain": None,
        "public_url": None,
    }

    await setup_with_status(hass, config_entry, status, payload)

    assert get_state(hass, "sensor", "status").state == "pairing"
    assert get_state(hass, "binary_sensor", "connected").state == STATE_OFF
    assert get_state(hass, "sensor", "public_url").state == STATE_UNKNOWN


async def test_problem_with_messages(
    hass: HomeAssistant, config_entry: MockConfigEntry, status: Callable[..., None]
) -> None:
    """The messages are kept within the contract's limits."""
    messages = ["Login failed: the token was refused.", 42, "", "x" * 300]
    messages += [f"Message {number}" for number in range(6)]
    payload = {
        **STATUS,
        "state": "login_failed",
        "connected": False,
        "problem": True,
        "messages": messages,
    }

    await setup_with_status(hass, config_entry, status, payload)

    problem = get_state(hass, "binary_sensor", "problem")
    assert problem.state == STATE_ON
    assert problem.attributes["messages"] == [
        "Login failed: the token was refused.",
        "x" * 200,
        "Message 0",
        "Message 1",
        "Message 2",
    ]
    assert get_state(hass, "sensor", "status").state == "login_failed"


async def test_values_outside_the_contract_are_unknown(
    hass: HomeAssistant, config_entry: MockConfigEntry, status: Callable[..., None]
) -> None:
    """A new state, wrong types and missing keys are unknown, never an error."""
    payload = {
        "api": 1,
        "app": "linumiq_tunnel",
        "state": "a_state_from_a_newer_app",
        "connected": "yes",
        "problem": 1,
        "public_url": 443,
        "messages": "not a list",
    }

    await setup_with_status(hass, config_entry, status, payload)

    assert get_state(hass, "sensor", "status").state == STATE_UNKNOWN
    assert get_state(hass, "binary_sensor", "connected").state == STATE_UNKNOWN
    problem = get_state(hass, "binary_sensor", "problem")
    assert problem.state == STATE_UNKNOWN
    assert problem.attributes["messages"] == []
    assert get_state(hass, "sensor", "public_url").state == STATE_UNKNOWN
