"""Builders for Hypixel-style inventory blobs and fake services (no network)."""

import base64
import gzip
import io
from typing import Dict, List, Optional

import nbtlib
from nbtlib import Byte, Compound, Int, List as NList, Short, String

from networth_bot.errors import UserFacingError


def item(item_id: str, name: str, count: int = 1, **extra) -> Compound:
    attrs = Compound({"id": String(item_id), **extra})
    return Compound({
        "id": Short(276),
        "Count": Byte(count),
        "Damage": Short(0),
        "tag": Compound({"display": Compound({"Name": String(name)}), "ExtraAttributes": attrs}),
    })


def blob(items: List[Optional[Compound]]) -> Dict[str, object]:
    """{"type": 0, "data": base64(gzip(NBT {i: [...]}))} like the profile API; None = empty slot"""
    slots = NList[Compound]([it if it is not None else Compound() for it in items])
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb") as gz:
        nbtlib.File({"i": slots}).write(gz)
    return {"type": 0, "data": base64.b64encode(buf.getvalue()).decode()}


def book(enchant: str, level: int) -> Compound:
    return item("ENCHANTED_BOOK", "§9Enchanted Book", enchantments=Compound({enchant: Int(level)}))


class FakeHypixel:
    def __init__(self, profiles: List[dict], bazaar: Optional[Dict[str, float]] = None, uuid: str = "a" * 32, name: str = "Demo_Kiwi"):
        self._profiles = profiles
        self._bazaar = bazaar or {}
        self.uuid = uuid
        self.name = name

    async def resolve(self, name: str):
        if name.lower() != self.name.lower():
            raise UserFacingError(f"Den Spieler „{name}“ gibt es nicht.")
        return self.uuid, self.name

    async def profiles(self, uuid: str):
        return self._profiles

    async def bazaar_prices(self):
        return self._bazaar


class FakePricer:
    """Prices by item id; raises `fail` when set."""

    def __init__(self, prices: Dict[str, int], fail: Optional[Exception] = None):
        self.prices = prices
        self.fail = fail
        self.calls = 0

    async def value_of(self, item_bytes=None, custom_data=None, count=1):
        self.calls += 1
        if self.fail:
            raise self.fail
        from networth_bot.items import _decode

        if item_bytes:
            root = _decode(item_bytes)
            item_id = str(root["i"][0]["tag"]["ExtraAttributes"]["id"])
        else:
            import json

            item_id = "PET_" + json.loads(str(_decode(custom_data)["petInfo"]))["type"]
        return self.prices.get(item_id, 0)
