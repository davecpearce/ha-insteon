"""Support for the configuration properties of Insteon devices as selects."""

from typing import Any, override

from pyinsteon.config import RAMP_RATE, RAMP_RATE_IN_SEC
from pyinsteon.constants import RAMP_RATES_SEC

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .entity import InsteonPropertyEntity
from .utils import async_add_insteon_property_entities


def _ramp_rate_option(seconds: float) -> str:
    """Return the option for a ramp rate, like 0_5_s or 1_5_min."""
    value, unit = (seconds / 60, "min") if seconds >= 60 else (seconds, "s")
    return f"{value:g}_{unit}".replace(".", "_")


# A device has a fixed set of ramp rates, from 0.1 seconds to 8 minutes.
RAMP_RATE_OPTIONS: dict[str, float] = {
    _ramp_rate_option(seconds): seconds for seconds in sorted(RAMP_RATES_SEC)
}


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the Insteon selects from a config entry."""
    async_add_insteon_property_entities(hass, InsteonRampRateSelect, async_add_entities)


class InsteonRampRateSelect(InsteonPropertyEntity, SelectEntity):
    """A Class for the ramp rate of an Insteon dimmer.

    The ramp rate is the time the load takes to reach the on level. The entity
    reads and writes the ramp rate in seconds, which pyinsteon derives from the
    ramp rate property of the device.
    """

    property_name = RAMP_RATE_IN_SEC
    _attr_translation_key = "ramp_rate"
    _attr_options = list(RAMP_RATE_OPTIONS)

    @property
    @override
    def _update_source(self) -> Any:
        """Return the ramp rate property, which changes on each read and write."""
        return self._insteon_device.properties[RAMP_RATE]

    @property
    @override
    def current_option(self) -> str | None:
        """Return the ramp rate of the device."""
        if self._prop.value is None:
            return None
        option = _ramp_rate_option(self._prop.value)
        return option if option in RAMP_RATE_OPTIONS else None

    @override
    async def async_select_option(self, option: str) -> None:
        """Set the ramp rate of the device."""
        await self._async_write(RAMP_RATE_OPTIONS[option])
