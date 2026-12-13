"""binary_sensor.diagnostik_forsta_sidan (§4.4)."""

from __future__ import annotations

import time

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import ConfigType, DiscoveryInfoType

from .const import DOMAIN, SIGNAL_UPPDATERAD
from .sensor import STORA_ATTRIBUT, _rad


async def async_setup_platform(
    hass: HomeAssistant,
    config: ConfigType,
    async_add_entities: AddEntitiesCallback,
    discovery_info: DiscoveryInfoType | None = None,
) -> None:
    if discovery_info is None:
        return
    async_add_entities([ForstaSidan(hass.data[DOMAIN])])


class ForstaSidan(BinarySensorEntity):
    """På när det finns nya (okvitterade) fel eller varningar.

    Attributet kvitterade_fel ger första sidan en diskret indikator för fel som
    är kvitterade men fortfarande aktiva (§4.2).
    """

    _attr_name = "Diagnostik första sidan"
    _attr_unique_id = "diagnostik_forsta_sidan"
    _attr_device_class = BinarySensorDeviceClass.PROBLEM
    _attr_should_poll = False
    _unrecorded_attributes = STORA_ATTRIBUT

    def __init__(self, diag) -> None:
        self.diag = diag
        self.entity_id = f"binary_sensor.{DOMAIN}_forsta_sidan"

    @property
    def available(self) -> bool:
        return self.diag.utvarderad is not None

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(async_dispatcher_connect(self.hass, SIGNAL_UPPDATERAD, self._uppdatera))
        self._uppdatera()

    @callback
    def _uppdatera(self) -> None:
        lista = self.diag.liggare.problemlista(time.time())
        nya = [r for r in lista if r["lage"] == "nytt" and r["niva"] in ("fel", "varning")]
        kvitterade_fel = [r for r in lista if r["lage"] == "kvitterat" and r["niva"] == "fel"]
        self._attr_is_on = bool(nya)
        self._attr_extra_state_attributes = {
            "antal_nya": len(nya),
            "antal_kvitterade_fel": len(kvitterade_fel),
            "nya": [_rad(r) for r in nya],
            "kvitterade": [_rad(r) for r in kvitterade_fel],
        }
        self.async_write_ha_state()
