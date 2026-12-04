"""RealRobotOwners: asks once for a review of each home robot in Home Assistant.

That is all it does. It finds the robot vacuums, mowers and self-cleaning litter
boxes already in Home Assistant, waits until each one has been owned for a while,
and shows one notification with a link to the review form on realrobotowners.com.
It never sends anything anywhere; the owner chooses whether to click the link.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from homeassistant.components import persistent_notification
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store

from .const import (
    ASK_HOUR,
    CONF_ASK_AFTER_MONTHS,
    CONF_SKIP_DEVICES,
    DEFAULT_ASK_AFTER_MONTHS,
    DOMAIN,
    STORAGE_KEY,
    STORAGE_VERSION,
    UNKNOWN_AGE_ASK_AFTER_DAYS,
)
from .robots import Robot, duration_words, find_robots, review_link


def _message(robot: Robot, days_owned: int | None) -> str:
    owned = (
        f"for {duration_words(days_owned)}" if days_owned is not None else "for a while"
    )
    return (
        f"You've had your {robot.label} {owned}. Other owners would like to know "
        "how it's holding up.\n\n"
        f"[Leave a review on RealRobotOwners]({review_link(robot, days_owned)}) "
        "(about a minute)\n\n"
        "This is the only time you'll be asked about this robot."
    )


def ask_due_robots(
    hass: HomeAssistant, options: dict[str, Any], devices: dict[str, Any], now: datetime
) -> bool:
    """Show the review notification for every robot that is due. Returns True if
    the stored record changed."""
    ask_after_days = round(
        float(options.get(CONF_ASK_AFTER_MONTHS, DEFAULT_ASK_AFTER_MONTHS)) * 30.4
    )
    skip = set(options.get(CONF_SKIP_DEVICES, []))
    changed = False
    for robot in find_robots(hass):
        record = devices.get(robot.device_id)
        if record is None:
            record = {"first_seen": now.isoformat(), "asked": False}
            devices[robot.device_id] = record
            changed = True
        if record["asked"] or robot.device_id in skip:
            continue

        if robot.added is not None:
            days_owned: int | None = (now - robot.added).days
            due = days_owned >= ask_after_days
        else:
            days_owned = None
            first_seen = datetime.fromisoformat(record["first_seen"])
            due = (now - first_seen) >= timedelta(days=UNKNOWN_AGE_ASK_AFTER_DAYS)
        if not due:
            continue

        persistent_notification.async_create(
            hass,
            _message(robot, days_owned),
            title=f"How is your {robot.label} holding up?",
            notification_id=f"{DOMAIN}_{robot.device_id}",
        )
        record["asked"] = True
        changed = True
    return changed


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Check once Home Assistant has started, then every day at ASK_HOUR."""
    store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, STORAGE_KEY)
    data = await store.async_load() or {}
    devices: dict[str, Any] = data.setdefault("devices", {})

    async def _check(*_: Any) -> None:
        if ask_due_robots(hass, dict(entry.options), devices, datetime.now(timezone.utc)):
            await store.async_save(data)

    entry.async_on_unload(async_at_started(hass, _check))
    entry.async_on_unload(
        async_track_time_change(hass, _check, hour=ASK_HOUR, minute=0, second=0)
    )
    entry.async_on_unload(entry.add_update_listener(_options_updated))
    return True


async def _options_updated(hass: HomeAssistant, entry: ConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Nothing to tear down beyond the listeners removed by async_on_unload."""
    return True
