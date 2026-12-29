"""Export cached diagnostics without device identifiers or configuration."""

from __future__ import annotations

import platform
from datetime import date
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import __version__ as HA_VERSION
from homeassistant.core import HomeAssistant
from homeassistant.loader import async_get_integration

from .const import DOMAIN


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: ConfigEntry
) -> dict[str, Any]:
    """Summarize only the selected entry without contacting the source."""
    integration = await async_get_integration(hass, DOMAIN)
    runtime = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    health = None
    if entry.state.value == "loaded" and runtime is not None:
        refreshed = runtime.shell.refreshtime
        health = {
            "coordinator_update_success": runtime.last_update_success,
            "has_source_refresh": refreshed is not None,
            "days_since_source_refresh": (
                max(0, (date.today() - refreshed.date()).days)
                if refreshed is not None
                else None
            ),
        }
    return {
        "diagnostic_schema_version": 1,
        "environment": {
            "home_assistant_version": HA_VERSION,
            "integration_version": integration.version,
            "python_version": platform.python_version(),
        },
        "entry_state": entry.state.value,
        "health": health,
    }
