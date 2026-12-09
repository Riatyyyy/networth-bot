"""Networth of one SkyBlock profile: coins + every item the profile API shows.

Items are valued by the configured price API. Items it has no price for (and everything in the sacks) fall back to
the bazaar's instant-sell price and are marked as such.
"""

import asyncio
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

from . import items as itm
from .errors import BackendError, UserFacingError

PRICE_API = "api"
BAZAAR = "bazaar"
NO_PRICE = "none"


@dataclass(frozen=True)
class Category:
    key: str
    label: str
    emoji: str


CATEGORIES = (
    Category("inventory", "Inventar", "🧰"),
    Category("armor", "Rüstung", "🛡️"),
    Category("equipment", "Equipment", "📿"),
    Category("wardrobe", "Garderobe", "👕"),
    Category("ender_chest", "Ender Chest", "🔮"),
    Category("backpacks", "Rucksäcke", "🎒"),
    Category("accessories", "Accessoires", "💍"),
    Category("vault", "Tresor", "🔐"),
    Category("pets", "Pets", "🐲"),
    Category("sacks", "Säcke", "🧺"),
)
CATEGORY: Dict[str, Category] = {c.key: c for c in CATEGORIES}

GAME_MODES = {"ironman": "Ironman", "island": "Stranded", "bingo": "Bingo"}


@dataclass(frozen=True)
class PricedItem:
    category: str
    name: str
    item_id: str
    count: int
    value: int
    source: str  # PRICE_API, BAZAAR or NO_PRICE

    @property
    def display(self) -> str:
        name = self.name if len(self.name) <= 42 else self.name[:41] + "…"
        return f"{name} ×{self.count}" if self.count > 1 else name


@dataclass
class Networth:
    player: str
    uuid: str
    profile: str
    game_mode: Optional[str]
    purse: int
    bank: int
    items: List[PricedItem]
    api_inventory: bool
    priced_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def items_value(self) -> int:
        return sum(i.value for i in self.items)

    @property
    def total(self) -> int:
        return self.purse + self.bank + self.items_value

    @property
    def unpriced(self) -> int:
        return sum(1 for i in self.items if i.value <= 0)

    def categories(self) -> List[Tuple[Category, int, int]]:
        """(category, value, items) of every non-empty category, most valuable first"""
        acc: Dict[str, List[int]] = {}
        for i in self.items:
            v = acc.setdefault(i.category, [0, 0])
            v[0] += i.value
            v[1] += 1
        rows = [(CATEGORY[k], v[0], v[1]) for k, v in acc.items()]
        return sorted(rows, key=lambda r: r[1], reverse=True)

    def top(self, n: int = 5, category: Optional[str] = None) -> List[PricedItem]:
        pool = [i for i in self.items if i.value > 0 and (category is None or i.category == category)]
        return sorted(pool, key=lambda i: i.value, reverse=True)[:n]


def select_profile(profiles: List[dict], wanted: Optional[str]) -> Optional[dict]:
    if wanted:
        return next((p for p in profiles if str(p.get("cute_name", "")).lower() == wanted.strip().lower()), None)
    return next((p for p in profiles if p.get("selected")), profiles[0] if profiles else None)


def collect(member: dict) -> List[Tuple[str, itm.RawItem]]:
    """(category, item) of everything the profile API shows for this member"""
    inv = member.get("inventory") or {}
    bags = inv.get("bag_contents") or {}
    blobs = [
        ("inventory", inv.get("inv_contents")),
        ("armor", inv.get("inv_armor")),
        ("equipment", inv.get("equipment_contents")),
        ("wardrobe", inv.get("wardrobe_contents")),
        ("ender_chest", inv.get("ender_chest_contents")),
        ("vault", inv.get("personal_vault_contents")),
        ("accessories", bags.get("talisman_bag")),
    ]
    for key in ("backpack_icons", "backpack_contents"):
        for _, blob in sorted((inv.get(key) or {}).items(), key=lambda kv: int(kv[0]) if str(kv[0]).isdigit() else 0):
            blobs.append(("backpacks", blob))
    out: List[Tuple[str, itm.RawItem]] = []
    for cat, blob in blobs:
        for raw in itm.split_inventory((blob or {}).get("data")):
            out.append((cat, raw))
    for pet in (member.get("pets_data") or {}).get("pets") or []:
        raw = itm.pet_item(pet)
        if raw:
            out.append(("pets", raw))
    return out


async def _price(cat: str, raw: itm.RawItem, prices, bazaar: Dict[str, float]) -> PricedItem:
    value = await prices.value_of(item_bytes=raw.item_bytes, custom_data=raw.custom_data, count=raw.count)
    source = PRICE_API if value > 0 else NO_PRICE
    if value <= 0 and raw.item_id in bazaar:
        value, source = round(bazaar[raw.item_id] * raw.count), BAZAAR
    return PricedItem(cat, raw.name, raw.item_id, raw.count, value, source)


def _sacks(member: dict, bazaar: Dict[str, float]) -> List[PricedItem]:
    counts = (member.get("inventory") or {}).get("sacks_counts") or {}
    out = []
    for pid, n in counts.items():
        if n and n > 0 and pid in bazaar:
            out.append(PricedItem("sacks", itm.pretty_id(pid), pid, int(n), round(bazaar[pid] * n), BAZAAR))
    return out


async def compute(name: str, profile_name: Optional[str], hypixel, prices) -> Networth:
    uuid, player = await hypixel.resolve(name)
    profiles = await hypixel.profiles(uuid)
    if not profiles:
        raise UserFacingError(f"{player} hat kein SkyBlock-Profil.")
    profile = select_profile(profiles, profile_name)
    if profile is None:
        names = ", ".join(sorted(str(p.get("cute_name", "?")) for p in profiles))
        raise UserFacingError(f"{player} hat kein Profil „{profile_name}“. Vorhanden: {names}")
    member = (profile.get("members") or {}).get(uuid) or {}

    purse = int((member.get("currencies") or {}).get("coin_purse") or 0)
    bank = int((profile.get("banking") or {}).get("balance") or 0)
    bank += int((member.get("profile") or {}).get("bank_account") or 0)

    bazaar = await hypixel.bazaar_prices()
    results = await asyncio.gather(*(_price(cat, raw, prices, bazaar) for cat, raw in collect(member)), return_exceptions=True)
    for r in results:
        if isinstance(r, BaseException):
            raise r if isinstance(r, BackendError) else BackendError("Die Bewertung ist fehlgeschlagen.") from r
    priced: List[PricedItem] = list(results) + _sacks(member, bazaar)

    return Networth(
        player=player,
        uuid=uuid,
        profile=str(profile.get("cute_name") or "?"),
        game_mode=GAME_MODES.get(str(profile.get("game_mode") or "")),
        purse=purse,
        bank=bank,
        items=priced,
        api_inventory=bool((member.get("inventory") or {}).get("inv_contents")),
    )
