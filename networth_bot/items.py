"""Inventory NBT -> single items.

Hypixel stores every inventory of a profile as base64(gzip(NBT {i: [item, item, ...]})) — the same format as an
auction's item_bytes, only with many items. Each item is cut out unchanged and re-wrapped as {i: [item]}, so the price
API always gets exactly one item. Pets have no NBT in the profile API: they are described by their custom data
{id: "PET", petInfo: "<json>"}, the way the game stores a pet item.
"""

import base64
import gzip
import io
import json
import re
from dataclasses import dataclass
from typing import Any, List as TList, Optional

import nbtlib
from nbtlib import Compound, List, String

_COLOR = re.compile("§.")
# items in every inventory that have no market at all
SKIP_IDS = {"SKYBLOCK_MENU"}


@dataclass(frozen=True)
class RawItem:
    """One item, ready to be priced."""

    item_id: str
    name: str
    count: int
    item_bytes: Optional[str] = None  # base64(gzip(NBT {i: [item]}))
    custom_data: Optional[str] = None  # base64(gzip(NBT ExtraAttributes)) — pets


def _decode(b64: str) -> nbtlib.File:
    raw = base64.b64decode(b64)
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    return nbtlib.File.parse(io.BytesIO(raw))


def _encode(root: dict) -> str:
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0) as gz:
        nbtlib.File(root).write(gz)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _text(component: Any) -> str:
    """Plain text of a display name: legacy '§6Hyperion' or a JSON text component (1.21 item format)."""
    if isinstance(component, dict):
        return _text(component.get("text", "")) + "".join(_text(c) for c in component.get("extra", []))
    if isinstance(component, list):
        return "".join(_text(c) for c in component)
    if isinstance(component, str):
        s = component.strip()
        if s[:1] in ("{", "[", '"'):
            try:
                return _text(json.loads(s))
            except ValueError:
                return component
        return component
    return ""


def pretty_id(item_id: str) -> str:
    return item_id.replace("_", " ").title()


def _extra(item: Compound) -> Optional[Compound]:
    tag = item.get("tag")
    if isinstance(tag, Compound) and isinstance(tag.get("ExtraAttributes"), Compound):
        return tag["ExtraAttributes"]
    comp = item.get("components")
    if isinstance(comp, Compound) and isinstance(comp.get("minecraft:custom_data"), Compound):
        return comp["minecraft:custom_data"]
    return None


def _name(item: Compound, extra: Compound, item_id: str) -> str:
    raw = None
    tag = item.get("tag")
    if isinstance(tag, Compound) and isinstance(tag.get("display"), Compound):
        raw = tag["display"].get("Name")
    if raw is None and isinstance(item.get("components"), Compound):
        raw = item["components"].get("minecraft:custom_name")
    name = _COLOR.sub("", _text(raw)).strip() if raw is not None else ""
    if item_id == "ENCHANTED_BOOK":
        enchants = extra.get("enchantments")
        if isinstance(enchants, Compound) and len(enchants) == 1:
            (ench, lvl), = enchants.items()
            return f"Enchanted Book ({pretty_id(str(ench))} {int(lvl)})"
    return name or pretty_id(item_id)


def split_inventory(data_b64: Optional[str]) -> TList[RawItem]:
    """All real items of one inventory blob (empty slots and menu items skipped)."""
    if not data_b64:
        return []
    root = _decode(data_b64)
    out: TList[RawItem] = []
    for item in root.get("i") or []:
        if not isinstance(item, Compound):
            continue
        extra = _extra(item)
        if extra is None or "id" not in extra:
            continue
        item_id = str(extra["id"])
        if item_id in SKIP_IDS:
            continue
        count = int(item.get("Count", item.get("count", 1)))
        out.append(
            RawItem(
                item_id=item_id,
                name=_name(item, extra, item_id),
                count=max(count, 1),
                item_bytes=_encode({"i": List[Compound]([item])}),
            )
        )
    return out


_PET_KEYS = ("type", "active", "exp", "tier", "hideInfo", "heldItem", "candyUsed", "skin", "uuid", "uniqueId")


def pet_item(pet: dict) -> Optional[RawItem]:
    """A pet from members[uuid].pets_data.pets as custom data (petInfo JSON, like the game stores it)."""
    pet_type = pet.get("type")
    if not pet_type:
        return None
    info = {k: pet[k] for k in _PET_KEYS if pet.get(k) is not None}
    root = {"id": String("PET"), "petInfo": String(json.dumps(info, separators=(",", ":")))}
    if pet.get("uuid"):
        root["uuid"] = String(str(pet["uuid"]))
    tier = str(pet.get("tier") or "").title()
    name = pretty_id(str(pet_type)) + (f" ({tier})" if tier else "")
    return RawItem(item_id=f"PET_{pet_type}", name=name, count=1, custom_data=_encode(root))
