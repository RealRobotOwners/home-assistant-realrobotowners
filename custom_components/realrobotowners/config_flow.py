"""Setup and options for RealRobotOwners.

Setup asks nothing. Options: how many months to wait before asking, and which
robots never to ask about.
"""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.selector import (
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
)

from .const import (
    CONF_ASK_AFTER_MONTHS,
    CONF_SKIP_DEVICES,
    DEFAULT_ASK_AFTER_MONTHS,
    DOMAIN,
)
from .robots import find_robots


class RealRobotOwnersConfigFlow(ConfigFlow, domain=DOMAIN):
    """One confirm step; nothing to type."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(
                title="RealRobotOwners",
                data={},
                options={
                    CONF_ASK_AFTER_MONTHS: DEFAULT_ASK_AFTER_MONTHS,
                    CONF_SKIP_DEVICES: [],
                },
            )
        return self.async_show_form(step_id="user")

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return RealRobotOwnersOptionsFlow()


class RealRobotOwnersOptionsFlow(OptionsFlow):
    """When to ask, and which robots to leave out."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is not None:
            user_input[CONF_ASK_AFTER_MONTHS] = int(user_input[CONF_ASK_AFTER_MONTHS])
            user_input.setdefault(CONF_SKIP_DEVICES, [])
            return self.async_create_entry(data=user_input)

        options = self.config_entry.options
        robots = {robot.device_id: robot.label for robot in find_robots(self.hass)}
        fields: dict[Any, Any] = {
            vol.Required(
                CONF_ASK_AFTER_MONTHS,
                default=options.get(CONF_ASK_AFTER_MONTHS, DEFAULT_ASK_AFTER_MONTHS),
            ): NumberSelector(
                NumberSelectorConfig(
                    min=1,
                    max=24,
                    step=1,
                    mode=NumberSelectorMode.BOX,
                    unit_of_measurement="months",
                )
            ),
        }
        if robots:
            skipped = [d for d in options.get(CONF_SKIP_DEVICES, []) if d in robots]
            fields[vol.Optional(CONF_SKIP_DEVICES, default=skipped)] = cv.multi_select(
                robots
            )
        return self.async_show_form(step_id="init", data_schema=vol.Schema(fields))
