"""Client for an external item price API (configured via PRICE_API_URL, not part of this repository).

The API gets one item at a time and answers with its value in coins. The client is deliberately gentle: one request at
a time by default, a short backoff when the API says it is busy (HTTP 429), and a cache for repeated items.
"""

import asyncio
import json
import logging
import time
from typing import Dict, Optional, Tuple

import aiohttp

from .errors import BackendError

log = logging.getLogger(__name__)

_CACHE_MAX = 20_000


class PriceClient:
    def __init__(self, session: aiohttp.ClientSession, url: str, api_key: Optional[str] = None, concurrency: int = 1, ttl: float = 600.0):
        self._session = session
        self._url = url
        self._headers = {"x-api-key": api_key} if api_key else {}
        self._sem = asyncio.Semaphore(concurrency)
        self._ttl = ttl
        self._cache: Dict[str, Tuple[float, Optional[dict]]] = {}

    async def _check(self, payload: dict) -> Optional[dict]:
        """The API's answer, None when it cannot read the item."""
        key = json.dumps(payload, sort_keys=True)
        hit = self._cache.get(key)
        if hit and hit[0] > time.monotonic():
            return hit[1]
        async with self._sem:
            hit = self._cache.get(key)  # the same item may have been asked while we waited (stacks, duplicates)
            if hit and hit[0] > time.monotonic():
                return hit[1]
            answer = await self._post(payload)
            if len(self._cache) >= _CACHE_MAX:
                self._cache.clear()
            self._cache[key] = (time.monotonic() + self._ttl, answer)
        return answer

    async def _post(self, payload: dict) -> Optional[dict]:
        for attempt in range(5):
            try:
                async with self._session.post(self._url, json=payload, headers=self._headers) as r:
                    if r.status == 429:
                        await asyncio.sleep(0.25 * 2**attempt)
                        continue
                    if r.status in (400, 404, 422):
                        return None
                    if r.status in (401, 403):
                        raise BackendError("Der Preis-Dienst hat den API-Key abgelehnt.")
                    if r.status != 200:
                        raise BackendError(f"Der Preis-Dienst antwortet mit HTTP {r.status}.")
                    return await r.json(content_type=None)
            except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as e:
                log.warning("price request failed: %s", e)
                raise BackendError("Der Preis-Dienst ist gerade nicht erreichbar.") from None
        raise BackendError("Der Preis-Dienst ist gerade ausgelastet. Bitte gleich nochmal versuchen.")

    async def value_of(self, item_bytes: Optional[str] = None, custom_data: Optional[str] = None, count: int = 1) -> int:
        """Value of one item (a whole stack) in coins, 0 when the API has no price for it."""
        payload = {"itemBytes": item_bytes} if item_bytes else {"customData": custom_data, "count": count}
        data = await self._check(payload)
        try:
            return max(0, int((data or {}).get("refPrice") or 0))
        except (TypeError, ValueError):
            return 0


class NoPriceApi:
    """Used when PRICE_API_URL is not set: every item falls back to the bazaar."""

    async def value_of(self, item_bytes: Optional[str] = None, custom_data: Optional[str] = None, count: int = 1) -> int:
        return 0
