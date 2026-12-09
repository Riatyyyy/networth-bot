import asyncio
import unittest

from networth_bot.errors import BackendError, UserFacingError
from networth_bot.networth import BAZAAR, PRICE_API, compute, select_profile
from tests.helpers import FakeHypixel, FakePricer, blob, item

UUID = "a" * 32


def profile(name, selected=False, member=None, bank=0, game_mode=None):
    p = {"profile_id": name, "cute_name": name, "selected": selected, "members": {UUID: member or {}}, "banking": {"balance": bank}}
    if game_mode:
        p["game_mode"] = game_mode
    return p


def member():
    return {
        "currencies": {"coin_purse": 182_000_000},
        "profile": {"bank_account": 4_000_000},
        "inventory": {
            "inv_contents": blob([item("HYPERION", "§dHeroic Hyperion"), item("ENCHANTED_DIAMOND_BLOCK", "§9Enchanted Diamond Block", 64)]),
            "inv_armor": blob([item("NECRON_BOOTS", "Boots"), item("NECRON_LEGGINGS", "Legs"), None, item("NECRON_HELMET", "Helm")]),
            "backpack_contents": {"1": blob([item("JUNK", "Junk")]), "0": blob([item("RECOMBOBULATOR_3000", "Recomb")])},
            "bag_contents": {"talisman_bag": blob([item("HEGEMONY_ARTIFACT", "Hegemony")])},
            "sacks_counts": {"ENCHANTED_COAL": 100, "NOT_ON_BAZAAR": 5, "ENCHANTED_SAND": 0},
        },
        "pets_data": {"pets": [{"type": "GOLDEN_DRAGON", "tier": "LEGENDARY", "exp": 1.0}]},
    }


PRICES = {
    "HYPERION": 1_000_000_000,
    "NECRON_BOOTS": 100_000_000,
    "NECRON_LEGGINGS": 200_000_000,
    "NECRON_HELMET": 150_000_000,
    "HEGEMONY_ARTIFACT": 300_000_000,
    "PET_GOLDEN_DRAGON": 700_000_000,
}
BAZAAR_PRICES = {"ENCHANTED_DIAMOND_BLOCK": 200_000.0, "ENCHANTED_COAL": 2_000.0, "RECOMBOBULATOR_3000": 7_000_000.0}


def run(coro):
    return asyncio.run(coro)


class ComputeTest(unittest.TestCase):
    def test_full_profile(self):
        hyp = FakeHypixel([profile("Banana"), profile("Mango", selected=True, member=member(), bank=1_000_000_000, game_mode="ironman")], BAZAAR_PRICES)
        nw = run(compute("demo_kiwi", None, hyp, FakePricer(PRICES)))
        self.assertEqual(nw.player, "Demo_Kiwi")
        self.assertEqual(nw.profile, "Mango")
        self.assertEqual(nw.game_mode, "Ironman")
        self.assertEqual(nw.purse, 182_000_000)
        self.assertEqual(nw.bank, 1_004_000_000)
        by_id = {i.item_id: i for i in nw.items}
        self.assertEqual(by_id["ENCHANTED_DIAMOND_BLOCK"].value, 64 * 200_000)
        self.assertEqual(by_id["ENCHANTED_DIAMOND_BLOCK"].source, BAZAAR)
        self.assertEqual(by_id["HYPERION"].source, PRICE_API)
        self.assertEqual(by_id["ENCHANTED_COAL"].category, "sacks")
        self.assertEqual(by_id["ENCHANTED_COAL"].value, 200_000)
        self.assertNotIn("NOT_ON_BAZAAR", by_id)
        self.assertEqual(by_id["JUNK"].value, 0)
        self.assertEqual(nw.unpriced, 1)
        items_value = 1_000_000_000 + 12_800_000 + 450_000_000 + 7_000_000 + 300_000_000 + 700_000_000 + 200_000
        self.assertEqual(nw.items_value, items_value)
        self.assertEqual(nw.total, 182_000_000 + 1_004_000_000 + items_value)
        cats = [c.key for c, _, _ in nw.categories()]
        self.assertEqual(cats[0], "inventory")
        self.assertEqual(cats[1], "pets")
        self.assertEqual(nw.top(1)[0].item_id, "HYPERION")
        self.assertTrue(nw.api_inventory)

    def test_named_profile_case_insensitive(self):
        hyp = FakeHypixel([profile("Banana", member=member()), profile("Mango", selected=True)])
        nw = run(compute("Demo_Kiwi", "banana", hyp, FakePricer(PRICES)))
        self.assertEqual(nw.profile, "Banana")

    def test_unknown_profile_lists_names(self):
        hyp = FakeHypixel([profile("Banana"), profile("Mango", selected=True)])
        with self.assertRaises(UserFacingError) as ctx:
            run(compute("Demo_Kiwi", "Kiwi", hyp, FakePricer(PRICES)))
        self.assertIn("Banana, Mango", str(ctx.exception))

    def test_no_profiles(self):
        with self.assertRaises(UserFacingError):
            run(compute("Demo_Kiwi", None, FakeHypixel([]), FakePricer(PRICES)))

    def test_inventory_api_off(self):
        m = member()
        del m["inventory"]["inv_contents"]
        nw = run(compute("Demo_Kiwi", None, FakeHypixel([profile("Mango", True, m)], BAZAAR_PRICES), FakePricer(PRICES)))
        self.assertFalse(nw.api_inventory)

    def test_backend_error_reaches_user(self):
        hyp = FakeHypixel([profile("Mango", True, member())], BAZAAR_PRICES)
        with self.assertRaises(BackendError):
            run(compute("Demo_Kiwi", None, hyp, FakePricer(PRICES, fail=BackendError("down"))))

    def test_unexpected_error_becomes_backend_error(self):
        hyp = FakeHypixel([profile("Mango", True, member())], BAZAAR_PRICES)
        with self.assertRaises(BackendError):
            run(compute("Demo_Kiwi", None, hyp, FakePricer(PRICES, fail=KeyError("x"))))


class SelectProfileTest(unittest.TestCase):
    def test_selected_then_first(self):
        a, b = profile("A"), profile("B", selected=True)
        self.assertIs(select_profile([a, b], None), b)
        self.assertIs(select_profile([a, profile("C")], None), a)
        self.assertIsNone(select_profile([], None))


if __name__ == "__main__":
    unittest.main()
