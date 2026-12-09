"""Mojang (name -> uuid), Hypixel profiles and bazaar prices, each with a small cache."""

import asyncio
import logging
import re
import time
from typing import Dict, List, Tuple
from urllib.parse import quote

import aiohttp

from .errors import UserFacingError

log = logging.getLogger(__name__)

MOJANG = "https://api.mojang.com/users/profiles/minecraft/{}"
MOJANG_FALLBACK = "https://api.minecraftservices.com/minecraft/profile/lookup/name/{}"
PROFILES = "https://api.hypixel.net/v2/skyblock/profiles"
BAZAAR = "https://api.hypixel.net/v2/skyblock/bazaar"

_NAME = re.compile(r"^[A-Za-z0-9_]{1,16}$")
_NET_ERRORS = (aiohttp.ClientError, asyncio.TimeoutError, ValueError)


class Hypixel:
    def __init__(self, session: aiohttp.ClientSession, api_key: str, profile_ttl: float = 60.0, bazaar_ttl: float = 300.0):
        self._session = session
        self._key = api_key
        self._profile_ttl = profile_ttl
        self._bazaar_ttl = bazaar_ttl
        self._profiles: Dict[str, Tuple[float, list]] = {}
        self._bazaar: Tuple[float, Dict[str, float]] = (0.0, {})
        self._bazaar_lock = asyncio.Lock()

    async def resolve(self, name: str) -> Tuple[str, str]:
        """(uuid without dashes, name in its real spelling)"""
        if not _NAME.match(name):
            raise UserFacingError(f"„{name}“ ist kein gültiger Minecraft-Name.")
        for url in (MOJANG, MOJANG_FALLBACK):
            try:
                async with self._session.get(url.format(quote(name))) as r:
                    if r.status in (204, 404):
                        raise UserFacingError(f"Den Spieler „{name}“ gibt es nicht.")
                    if r.status == 200:
                        data = await r.json(content_type=None)
                        return str(data["id"]).replace("-", ""), str(data.get("name") or name)
            except (*_NET_ERRORS, KeyError):
                continue
        raise UserFacingError("Die Mojang-API antwortet gerade nicht. Bitte gleich nochmal versuchen.")

    async def profiles(self, uuid: str) -> List[dict]:
        hit = self._profiles.get(uuid)
        if hit and hit[0] > time.monotonic():
            return hit[1]
        try:
            async with self._session.get(PROFILES, params={"uuid": uuid}, headers={"API-Key": self._key}) as r:
                if r.status == 403:
                    raise UserFacingError("Der Hypixel-API-Key wurde abgelehnt.")
                if r.status == 429:
                    raise UserFacingError("Das Hypixel-API-Limit ist erreicht. Bitte kurz warten.")
                data = await r.json(content_type=None)
        except _NET_ERRORS:
            raise UserFacingError("Die Hypixel-API antwortet gerade nicht.") from None
        if not data.get("success"):
            raise UserFacingError(f"Hypixel-API: {data.get('cause') or 'unbekannter Fehler'}")
        profiles = data.get("profiles") or []
        self._profiles[uuid] = (time.monotonic() + self._profile_ttl, profiles)
        return profiles

    async def bazaar_prices(self) -> Dict[str, float]:
        """product id -> instant-sell price. Empty (or the last good table) when the bazaar API fails."""
        async with self._bazaar_lock:
            expires, prices = self._bazaar
            if expires > time.monotonic():
                return prices
            try:
                async with self._session.get(BAZAAR) as r:
                    data = await r.json(content_type=None)
                fresh = {
                    pid: float((p.get("quick_status") or {}).get("sellPrice") or 0)
                    for pid, p in (data.get("products") or {}).items()
                }
                prices = {k: v for k, v in fresh.items() if v > 0}
                self._bazaar = (time.monotonic() + self._bazaar_ttl, prices)
            except (*_NET_ERRORS, AttributeError) as e:
                log.warning("bazaar prices unavailable: %s", e)
                self._bazaar = (time.monotonic() + 30.0, prices)
            return prices
