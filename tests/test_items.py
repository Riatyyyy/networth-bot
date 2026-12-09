import json
import unittest

from nbtlib import Compound, Int, String

from networth_bot import items as itm
from tests.helpers import blob, book, item


class SplitInventoryTest(unittest.TestCase):
    def setUp(self):
        self.hype = item("HYPERION", "§dHeroic Hyperion §6✪✪✪✪✪", upgrade_level=Int(5))
        self.data = blob([
            self.hype,
            None,
            item("SKYBLOCK_MENU", "§aSkyBlock Menu"),
            item("ENCHANTED_DIAMOND_BLOCK", "§9Enchanted Diamond Block", count=64),
            book("ultimate_wise", 5),
            Compound(),
        ])["data"]

    def test_items_names_counts(self):
        got = itm.split_inventory(self.data)
        self.assertEqual([g.item_id for g in got], ["HYPERION", "ENCHANTED_DIAMOND_BLOCK", "ENCHANTED_BOOK"])
        self.assertEqual(got[0].name, "Heroic Hyperion ✪✪✪✪✪")
        self.assertEqual(got[1].count, 64)
        self.assertEqual(got[2].name, "Enchanted Book (Ultimate Wise 5)")

    def test_each_item_rewrapped_unchanged(self):
        first = itm.split_inventory(self.data)[0]
        root = itm._decode(first.item_bytes)
        self.assertEqual(len(root["i"]), 1)
        self.assertEqual(root["i"][0], self.hype)

    def test_encoding_is_deterministic(self):
        # same item -> same payload -> one price request thanks to the cache
        a = itm.split_inventory(self.data)[0].item_bytes
        b = itm.split_inventory(self.data)[0].item_bytes
        self.assertEqual(a, b)

    def test_empty(self):
        self.assertEqual(itm.split_inventory(None), [])
        self.assertEqual(itm.split_inventory(""), [])

    def test_json_text_name(self):
        hype = item("HYPERION", '{"text":"","extra":[{"text":"Heroic ","color":"light_purple"},{"text":"Hyperion"}]}')
        got = itm.split_inventory(blob([hype])["data"])
        self.assertEqual(got[0].name, "Heroic Hyperion")


class PetTest(unittest.TestCase):
    def test_pet_custom_data(self):
        pet = {"uuid": "1234", "type": "GOLDEN_DRAGON", "exp": 2.1e8, "active": False, "tier": "LEGENDARY",
               "heldItem": "PET_ITEM_TIER_BOOST", "candyUsed": 0, "skin": None, "uniqueId": "u1"}
        raw = itm.pet_item(pet)
        self.assertEqual(raw.item_id, "PET_GOLDEN_DRAGON")
        self.assertEqual(raw.name, "Golden Dragon (Legendary)")
        root = itm._decode(raw.custom_data)
        self.assertEqual(root["id"], String("PET"))
        info = json.loads(str(root["petInfo"]))
        self.assertEqual(info["type"], "GOLDEN_DRAGON")
        self.assertEqual(info["tier"], "LEGENDARY")
        self.assertEqual(info["heldItem"], "PET_ITEM_TIER_BOOST")
        self.assertNotIn("skin", info)

    def test_pet_without_type(self):
        self.assertIsNone(itm.pet_item({"exp": 1}))


if __name__ == "__main__":
    unittest.main()
