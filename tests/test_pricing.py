import asyncio
import unittest

import aiohttp
from aiohttp import web

from networth_bot.errors import BackendError
from networth_bot.pricing import NoPriceApi, PriceClient


class PriceClientTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.hits = 0
        self.mode = "busy_once"
        self.seen_keys = []

        async def handler(request):
            self.hits += 1
            self.seen_keys.append(request.headers.get("x-api-key"))
            body = await request.json()
            if self.mode == "busy_once" and self.hits == 1:
                return web.json_response({"error": "busy"}, status=429)
            if self.mode == "forbidden":
                return web.json_response({"error": "nope"}, status=403)
            if body.get("itemBytes") == "bad":
                return web.json_response({"error": "unreadable"}, status=422)
            if body.get("itemBytes") == "none":
                return web.json_response({"refPrice": 0})
            if body.get("itemBytes") == "garbage":
                return web.json_response({"refPrice": "n/a"})
            return web.json_response({"refPrice": 123_000_000})

        app = web.Application()
        app.router.add_post("/v1/price", handler)
        self.runner = web.AppRunner(app)
        await self.runner.setup()
        site = web.TCPSite(self.runner, "127.0.0.1", 0)
        await site.start()
        port = site._server.sockets[0].getsockname()[1]
        self.url = f"http://127.0.0.1:{port}/v1/price"
        self.session = aiohttp.ClientSession()
        self.prices = PriceClient(self.session, self.url, "test-key")

    async def asyncTearDown(self):
        await self.session.close()
        await self.runner.cleanup()

    async def test_retry_on_429_then_cache(self):
        self.assertEqual(await self.prices.value_of(item_bytes="abc"), 123_000_000)
        self.assertEqual(self.hits, 2)
        self.assertEqual(await self.prices.value_of(item_bytes="abc"), 123_000_000)
        self.assertEqual(self.hits, 2)
        self.assertEqual(set(self.seen_keys), {"test-key"})

    async def test_identical_parallel_items_asked_once(self):
        self.mode = "ok"
        got = await asyncio.gather(*(self.prices.value_of(item_bytes="same") for _ in range(10)))
        self.assertEqual(set(got), {123_000_000})
        self.assertEqual(self.hits, 1)

    async def test_unreadable_no_price_and_garbage(self):
        self.mode = "ok"
        self.assertEqual(await self.prices.value_of(item_bytes="bad"), 0)
        self.assertEqual(await self.prices.value_of(item_bytes="none"), 0)
        self.assertEqual(await self.prices.value_of(item_bytes="garbage"), 0)

    async def test_without_key_no_header(self):
        self.mode = "ok"
        await PriceClient(self.session, self.url).value_of(item_bytes="abc")
        self.assertEqual(self.seen_keys, [None])

    async def test_forbidden(self):
        self.mode = "forbidden"
        with self.assertRaises(BackendError):
            await self.prices.value_of(item_bytes="abc")

    async def test_unreachable(self):
        prices = PriceClient(self.session, "http://127.0.0.1:9/v1/price")
        with self.assertRaises(BackendError):
            await prices.value_of(item_bytes="abc")

    async def test_no_price_api(self):
        self.assertEqual(await NoPriceApi().value_of(item_bytes="abc"), 0)


if __name__ == "__main__":
    unittest.main()
