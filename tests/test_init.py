"""The integration inside a running Home Assistant."""

from datetime import timedelta
from unittest.mock import patch

from freezegun.api import FrozenDateTimeFactory
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)

from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers import device_registry as dr, entity_registry as er
from homeassistant.util import dt as dt_util

from custom_components.realrobotowners.const import (
    CONF_ASK_AFTER_MONTHS,
    CONF_SKIP_DEVICES,
    DOMAIN,
)

NOW = dt_util.parse_datetime("2026-12-04T09:00:00+00:00")
CREATE = "custom_components.realrobotowners.persistent_notification.async_create"


def _add(hass, source, key, manufacturer, model, name, domain):
    dev = dr.async_get(hass).async_get_or_create(
        config_entry_id=source.entry_id,
        identifiers={("test", key)},
        manufacturer=manufacturer,
        model=model,
        name=name,
    )
    er.async_get(hass).async_get_or_create(domain, "test", key, device_id=dev.id)
    return dev


async def _robots(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    """Devices added to Home Assistant at different times."""
    source = MockConfigEntry(domain="test")
    source.add_to_hass(hass)
    devs = {}
    freezer.move_to(NOW - timedelta(days=420))
    devs["litter"] = _add(hass, source, "lr4", "Whisker", "Litter-Robot 4", "Litter-Robot 4", "vacuum")
    freezer.move_to(NOW - timedelta(days=240))
    devs["roborock"] = _add(hass, source, "rr", "Xiaomi", "roborock.vacuum.a70", "Roborock S7", "vacuum")
    devs["pura"] = _add(hass, source, "pm", "PETKIT", "Pura Max", "Pura Max", "sensor")
    devs["camera"] = _add(hass, source, "cam", "eufy", "eufyCam 3", "Front door", "camera")
    devs["fountain"] = _add(hass, source, "ft", "PETKIT", "Eversweet Solo 2", "Water fountain", "sensor")
    freezer.move_to(NOW - timedelta(days=60))
    devs["mower"] = _add(hass, source, "mw", "Husqvarna", "Automower 430X", "Mower", "lawn_mower")
    freezer.move_to(NOW)
    return devs


async def _setup(hass, options=None):
    await hass.config.async_set_time_zone("UTC")
    entry = MockConfigEntry(
        domain=DOMAIN,
        options=options or {CONF_ASK_AFTER_MONTHS: 6, CONF_SKIP_DEVICES: []},
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _asked(mock):
    return {c.kwargs["notification_id"]: c for c in mock.call_args_list}


async def test_asks_once_for_owned_robots_only(hass, freezer):
    devs = await _robots(hass, freezer)
    with patch(CREATE) as create:
        entry = await _setup(hass)
        asked = _asked(create)

        assert set(asked) == {
            f"{DOMAIN}_{devs['litter'].id}",
            f"{DOMAIN}_{devs['roborock'].id}",
            f"{DOMAIN}_{devs['pura'].id}",
        }
        litter = asked[f"{DOMAIN}_{devs['litter'].id}"]
        message = litter.args[1]
        assert litter.kwargs["title"] == "How is your Litter-Robot 4 holding up?"
        assert "You've had your Litter-Robot 4 for over a year." in message
        assert (
            "https://realrobotowners.com/review/?company=whisker&robot=litter-robot-4"
            "&owned=1%20to%202%20years&from=home-assistant" in message
        )
        rr = asked[f"{DOMAIN}_{devs['roborock'].id}"].args[1]
        assert "Roborock S7 for about 8 months" in rr
        assert "?company=roborock&owned=6%20to%2012%20months&from=home-assistant" in rr
        pura = asked[f"{DOMAIN}_{devs['pura'].id}"].args[1]
        assert "company=petkit&robot=pura-max" in pura

        # Next morning at 10:00: nothing new.
        create.reset_mock()
        freezer.move_to(NOW + timedelta(days=1, hours=1))
        async_fire_time_changed(hass)
        await hass.async_block_till_done()
        assert create.call_count == 0

        # After a restart (reload) it still remembers.
        assert await hass.config_entries.async_reload(entry.entry_id)
        await hass.async_block_till_done()
        assert create.call_count == 0

        # The mower reaches 6 months (it was added 60 days ago): asked once.
        freezer.move_to(NOW + timedelta(days=125, hours=1))
        async_fire_time_changed(hass)
        await hass.async_block_till_done()
        assert set(_asked(create)) == {f"{DOMAIN}_{devs['mower'].id}"}


async def test_skipped_robots_are_never_asked(hass, freezer):
    devs = await _robots(hass, freezer)
    with patch(CREATE) as create:
        await _setup(
            hass, {CONF_ASK_AFTER_MONTHS: 6, CONF_SKIP_DEVICES: [devs["roborock"].id]}
        )
        assert f"{DOMAIN}_{devs['roborock'].id}" not in _asked(create)
        assert len(_asked(create)) == 2


async def test_unknown_age_asks_after_a_week_without_owned(hass, freezer):
    from custom_components.realrobotowners.robots import Robot

    robot = Robot("dev1", "Robot vacuum", "Shark", "RV2001", None)
    with patch(
        "custom_components.realrobotowners.find_robots", return_value=[robot]
    ), patch(CREATE) as create:
        await _setup(hass)
        assert create.call_count == 0
        freezer.move_to(NOW + timedelta(days=8, hours=1))
        async_fire_time_changed(hass)
        await hass.async_block_till_done()
        assert create.call_count == 1
        message = create.call_args.args[1]
        assert "You've had your Robot vacuum for a while." in message
        assert "?company=shark&from=home-assistant" in message


async def test_setup_and_options_flow(hass, freezer):
    devs = await _robots(hass, freezer)
    await hass.config.async_set_time_zone("UTC")
    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert result["type"] is FlowResultType.FORM
    with patch(CREATE):
        result = await hass.config_entries.flow.async_configure(result["flow_id"], {})
        await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    entry = result["result"]
    assert entry.options == {CONF_ASK_AFTER_MONTHS: 6, CONF_SKIP_DEVICES: []}

    # Only one setup allowed.
    again = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": config_entries.SOURCE_USER}
    )
    assert again["type"] is FlowResultType.ABORT

    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.FORM
    schema_keys = {str(k) for k in result["data_schema"].schema}
    assert schema_keys == {CONF_ASK_AFTER_MONTHS, CONF_SKIP_DEVICES}
    with patch(CREATE):
        result = await hass.config_entries.options.async_configure(
            result["flow_id"],
            {CONF_ASK_AFTER_MONTHS: 12.0, CONF_SKIP_DEVICES: [devs["mower"].id]},
        )
        await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert entry.options == {CONF_ASK_AFTER_MONTHS: 12, CONF_SKIP_DEVICES: [devs["mower"].id]}
