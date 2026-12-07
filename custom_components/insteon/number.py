"""Support for the configuration properties of Insteon devices as numbers."""

from typing import override

from pyinsteon.config import LED_DIMMING, ON_LEVEL

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .api.properties import LED_BRIGHTNESS_MAX
from .entity import InsteonPropertyEntity
from .utils import async_add_insteon_property_entities

# The device stores the on level as a value from 0 to 255.
ON_LEVEL_MAX = 255


async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up the Insteon numbers from a config entry."""
    async_add_insteon_property_entities(
        hass, InsteonLedBrightnessNumber, async_add_entities
    )
    async_add_insteon_property_entities(hass, InsteonOnLevelNumber, async_add_entities)


class InsteonLedBrightnessNumber(InsteonPropertyEntity, NumberEntity):
    """A Class for the LED brightness of an Insteon device."""

    property_name = LED_DIMMING
    _attr_translation_key = "led_brightness"
    _attr_native_min_value = 0
    _attr_native_max_value = LED_BRIGHTNESS_MAX
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    @property
    @override
    def native_value(self) -> int | None:
        """Return the LED brightness."""
        return self._prop.value

    @override
    async def async_set_native_value(self, value: float) -> None:
        """Set the LED brightness."""
        await self._async_write(int(value))


class InsteonOnLevelNumber(InsteonPropertyEntity, NumberEntity):
    """A Class for the on level of an Insteon dimmer.

    The on level is the brightness the load goes to when the device is turned
    on at the device. The number is a percentage of the full brightness.
    """

    property_name = ON_LEVEL
    _attr_translation_key = "on_level"
    _attr_native_min_value = 0
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_native_unit_of_measurement = PERCENTAGE
    _attr_mode = NumberMode.SLIDER

    @property
    @override
    def native_value(self) -> int | None:
        """Return the on level as a percentage."""
        if self._prop.value is None:
            return None
        return round(self._prop.value * 100 / ON_LEVEL_MAX)

    @override
    async def async_set_native_value(self, value: float) -> None:
        """Set the on level from a percentage."""
        await self._async_write(round(value * ON_LEVEL_MAX / 100))
