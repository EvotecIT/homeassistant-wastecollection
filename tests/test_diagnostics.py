"""Exercise the public diagnostic export using cached runtime data."""

import asyncio
import json
from datetime import date, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock

from custom_components.waste_collection_schedule import diagnostics


def test_cached_health_is_private_and_entry_scoped(monkeypatch):
    """Report useful failure evidence without accessing private device data."""
    monkeypatch.setattr(
        diagnostics,
        "async_get_integration",
        AsyncMock(return_value=SimpleNamespace(version="1.2.3")),
    )
    entry = SimpleNamespace(
        entry_id="selected",
        version=1,
        data={"host": "private-host"},
        state=SimpleNamespace(value="loaded"),
    )
    hass = SimpleNamespace()
    monkeypatch.setattr(
        diagnostics, "date", SimpleNamespace(today=lambda: date(2026, 1, 10))
    )
    runtime = SimpleNamespace(last_update_success=False)
    runtime.shell = SimpleNamespace(
        refreshtime=datetime(2026, 1, 7, 12), url="private-address"
    )
    hass.data = {diagnostics.DOMAIN: {"selected": runtime, "other": object()}}
    report = asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
    assert report["environment"]["integration_version"] == "1.2.3"
    assert report["diagnostic_schema_version"] == 1
    assert "private" not in json.dumps(report)
    assert report["health"] == {
        "coordinator_update_success": False,
        "has_source_refresh": True,
        "days_since_source_refresh": 3,
    }
    runtime.shell.refreshtime = None
    empty = asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
    assert empty["health"]["days_since_source_refresh"] is None
    entry.state.value = "not_loaded"
    unloaded = asyncio.run(diagnostics.async_get_config_entry_diagnostics(hass, entry))
    assert unloaded["health"] is None
