"""Find the home robots already in Home Assistant and build the review link.

Everything here is local: it reads Home Assistant's own device and entity
registries and makes no network calls.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import re
from urllib.parse import quote, urlencode

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .const import (
    COMPANY_KEYWORDS,
    LINK_SOURCE,
    LITTER_BOX_MODEL_PATTERNS,
    MODEL_SLUGS,
    OWNED_BUCKETS,
    OWNED_OVER_2_YEARS,
    REVIEW_URL,
    ROBOT_ENTITY_DOMAINS,
)

# Devices "added" before this date carry a placeholder date from older Home
# Assistant versions, so their real age is unknown.
_EARLIEST_REAL_DATE = datetime(2013, 1, 1, tzinfo=timezone.utc)


@dataclass(frozen=True)
class Robot:
    """A home robot found in Home Assistant."""

    device_id: str
    label: str
    manufacturer: str
    model: str
    added: datetime | None  # when the device was added to Home Assistant, if known


def _alnum(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def is_robot(manufacturer: str, model: str, entity_domains: set[str]) -> bool:
    """Robot vacuums and mowers by entity type; litter boxes by manufacturer and model."""
    if entity_domains & ROBOT_ENTITY_DOMAINS:
        return True
    text = _alnum(f"{manufacturer} {model}")
    return any(pattern in text for pattern in LITTER_BOX_MODEL_PATTERNS)


def company_for(manufacturer: str, model: str) -> str | None:
    """RealRobotOwners company slug for a device, or None if not a listed maker."""
    text = f"{manufacturer} {model}".lower()
    for keyword, slug in COMPANY_KEYWORDS:
        if keyword in text:
            return slug
    return None


def model_slug_for(company: str | None, manufacturer: str, model: str) -> str | None:
    """A RealRobotOwners model slug, only when the device's model clearly names it."""
    if not company or not model:
        return None
    text = _alnum(f"{manufacturer} {model}")
    matches = [slug for slug in MODEL_SLUGS.get(company, ()) if _alnum(slug) in text]
    return max(matches, key=len) if matches else None


def owned_answer(days: int) -> str:
    """The review form's answer to "How long have you owned it?"."""
    for limit, answer in OWNED_BUCKETS:
        if days < limit:
            return answer
    return OWNED_OVER_2_YEARS


def duration_words(days: int) -> str:
    """Plain words for how long the robot has been owned."""
    if days < 45:
        return "about a month"
    if days < 365:
        return f"about {round(days / 30.4)} months"
    if days < 548:
        return "over a year"
    return f"about {round(days / 365)} years"


def review_link(robot: Robot, days_owned: int | None) -> str:
    """Link to the review form, filled in with what Home Assistant already knows."""
    company = company_for(robot.manufacturer, robot.model)
    params: list[tuple[str, str]] = []
    if company:
        params.append(("company", company))
        slug = model_slug_for(company, robot.manufacturer, robot.model)
        if slug:
            params.append(("robot", slug))
    if days_owned is not None:
        params.append(("owned", owned_answer(days_owned)))
    params.append(("from", LINK_SOURCE))
    return f"{REVIEW_URL}?{urlencode(params, quote_via=quote)}"


def _real_date(value: object) -> datetime | None:
    if not isinstance(value, datetime):
        return None
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    if value < _EARLIEST_REAL_DATE or value > datetime.now(timezone.utc):
        return None
    return value


def find_robots(hass: HomeAssistant) -> list[Robot]:
    """Every enabled home-robot device in Home Assistant."""
    dev_reg = dr.async_get(hass)
    ent_reg = er.async_get(hass)
    robots: list[Robot] = []
    for device in dev_reg.devices.values():
        if device.disabled or device.entry_type is dr.DeviceEntryType.SERVICE:
            continue
        domains = {
            entity.domain
            for entity in er.async_entries_for_device(ent_reg, device.id)
        }
        manufacturer = device.manufacturer or ""
        model = device.model or ""
        if not is_robot(manufacturer, model, domains):
            continue
        label = (
            device.name_by_user
            or device.name
            or " ".join(part for part in (manufacturer, model) if part)
            or "robot"
        )
        robots.append(
            Robot(
                device_id=device.id,
                label=label,
                manufacturer=manufacturer,
                model=model,
                added=_real_date(getattr(device, "created_at", None)),
            )
        )
    return robots
