"""A made-up profile for tests and example screenshots. Player, uuid and every number are fictional."""

from datetime import datetime, timezone

from networth_bot.networth import BAZAAR, NO_PRICE, PRICE_API, Networth, PricedItem

PLAYER = "Demo_Kiwi"
UUID = "0d3e0b1f5c6a4e1b9a7f2c4d8e6b1a20"
PRICED_AT = datetime(2026, 12, 9, 18, 42, tzinfo=timezone.utc)

M, B = 1_000_000, 1_000_000_000

# (name, item id, count, value, source)
ITEMS = {
    "inventory": [
        ("Heroic Hyperion ✪✪✪✪✪", "HYPERION", 1, int(1.12 * B), PRICE_API),
        ("Withered Giant's Sword ✪✪✪✪✪", "GIANTS_SWORD", 1, 214 * M, PRICE_API),
        ("Divan's Drill", "DIVAN_DRILL", 1, 152 * M, PRICE_API),
        ("Fabled Gyrokinetic Wand", "GYROKINETIC_WAND", 1, int(38.6 * M), PRICE_API),
        ("Ice Spray Wand", "ICE_SPRAY_WAND", 1, int(14.2 * M), PRICE_API),
        ("Enchanted Diamond Block", "ENCHANTED_DIAMOND_BLOCK", 64, 64 * 205_000, BAZAAR),
        ("Heroic Aspect of the Void", "ASPECT_OF_THE_VOID", 1, int(12.4 * M), PRICE_API),
        ("Kismet Feather", "KISMET_FEATHER", 7, 7 * 1_310_000, BAZAAR),
        ("Infinileap", "INFINITE_SPIRIT_LEAP", 1, int(9.15 * M), PRICE_API),
        ("Builder's Wand", "BUILDERS_WAND", 1, int(7.6 * M), PRICE_API),
        ("Spirit Leap", "SPIRIT_LEAP", 16, 16 * 46_000, PRICE_API),
    ],
    "armor": [
        ("Ancient Necron's Chestplate ✪✪✪✪✪", "POWER_WITHER_CHESTPLATE", 1, 412 * M, PRICE_API),
        ("Ancient Necron's Leggings ✪✪✪✪✪", "POWER_WITHER_LEGGINGS", 1, 356 * M, PRICE_API),
        ("Ancient Necron's Helmet ✪✪✪✪✪", "POWER_WITHER_HELMET", 1, 198 * M, PRICE_API),
        ("Ancient Necron's Boots ✪✪✪✪✪", "POWER_WITHER_BOOTS", 1, 184 * M, PRICE_API),
    ],
    "equipment": [
        ("Molten Necklace", "MOLTEN_NECKLACE", 1, int(18.5 * M), PRICE_API),
        ("Molten Cloak", "MOLTEN_CLOAK", 1, int(14.2 * M), PRICE_API),
        ("Molten Belt", "MOLTEN_BELT", 1, int(12.8 * M), PRICE_API),
        ("Molten Bracelet", "MOLTEN_BRACELET", 1, int(11.4 * M), PRICE_API),
    ],
    "wardrobe": [
        ("Renowned Final Destination Chestplate", "FINAL_DESTINATION_CHESTPLATE", 1, 46 * M, PRICE_API),
        ("Renowned Final Destination Leggings", "FINAL_DESTINATION_LEGGINGS", 1, 41 * M, PRICE_API),
        ("Renowned Final Destination Helmet", "FINAL_DESTINATION_HELMET", 1, 33 * M, PRICE_API),
        ("Renowned Final Destination Boots", "FINAL_DESTINATION_BOOTS", 1, 31 * M, PRICE_API),
        ("Ancient Shadow Assassin Chestplate ✪✪✪✪✪", "SHADOW_ASSASSIN_CHESTPLATE", 1, 52 * M, PRICE_API),
        ("Ancient Shadow Assassin Leggings ✪✪✪✪✪", "SHADOW_ASSASSIN_LEGGINGS", 1, 44 * M, PRICE_API),
        ("Ancient Shadow Assassin Helmet ✪✪✪✪✪", "SHADOW_ASSASSIN_HELMET", 1, 21 * M, PRICE_API),
        ("Ancient Shadow Assassin Boots ✪✪✪✪✪", "SHADOW_ASSASSIN_BOOTS", 1, 26 * M, PRICE_API),
        ("Clean Divan's Chestplate", "DIVAN_CHESTPLATE", 1, 98 * M, PRICE_API),
        ("Clean Divan's Leggings", "DIVAN_LEGGINGS", 1, 87 * M, PRICE_API),
        ("Clean Divan's Helmet", "DIVAN_HELMET", 1, 64 * M, PRICE_API),
        ("Clean Divan's Boots", "DIVAN_BOOTS", 1, 61 * M, PRICE_API),
    ],
    "ender_chest": [
        ("Precise Terminator", "TERMINATOR", 1, 968 * M, PRICE_API),
        ("Midas' Sword", "MIDAS_SWORD", 1, 52 * M, PRICE_API),
        ("Spiritual Juju Shortbow", "JUJU_SHORTBOW", 1, int(6.2 * M), PRICE_API),
        ("Withered Shadow Fury ✪✪✪✪✪", "SHADOW_FURY", 1, 38 * M, PRICE_API),
        ("Heroic Spirit Sceptre", "BAT_WAND", 1, 21 * M, PRICE_API),
        ("Recombobulator 3000", "RECOMBOBULATOR_3000", 12, 12 * 7_050_000, BAZAAR),
        ("Fuming Potato Book", "FUMING_POTATO_BOOK", 18, 18 * 1_420_000, BAZAAR),
        ("Hot Potato Book", "HOT_POTATO_BOOK", 40, 40 * 82_000, BAZAAR),
        ("Bonzo's Mask", "BONZO_MASK", 1, int(2.1 * M), PRICE_API),
        ("Dungeon Chest Key", "DUNGEON_CHEST_KEY", 3, 0, NO_PRICE),
    ],
    "backpacks": [
        ("Enchanted Book (Chimera 1)", "ENCHANTED_BOOK", 1, 176 * M, PRICE_API),
        ("Enchanted Book (Ultimate Wise 5)", "ENCHANTED_BOOK", 1, int(4.8 * M), PRICE_API),
        ("Enchanted Book (Duplex 1)", "ENCHANTED_BOOK", 1, int(2.4 * M), PRICE_API),
        ("Wither Catalyst", "WITHER_CATALYST", 64, 64 * 41_000, BAZAAR),
        ("Jumbo Backpack", "JUMBO_BACKPACK", 3, 3 * 6_300_000, PRICE_API),
        ("Greater Backpack", "GREATER_BACKPACK", 6, 6 * 1_100_000, PRICE_API),
        ("Handle of a Necron's Blade", "NECRON_HANDLE", 1, 512 * M, PRICE_API),
        ("Enchanted Gold Block", "ENCHANTED_GOLD_BLOCK", 128, 128 * 51_000, BAZAAR),
        ("Experience Bottle", "EXP_BOTTLE", 64, 0, NO_PRICE),
    ],
    "accessories": [
        ("Hegemony Artifact", "HEGEMONY_ARTIFACT", 1, 284 * M, PRICE_API),
        ("Master Skull - Tier 7", "MASTER_SKULL_TIER_7", 1, 64 * M, PRICE_API),
        ("Treasure Artifact", "TREASURE_ARTIFACT", 1, 42 * M, PRICE_API),
        ("Wither Relic", "WITHER_RELIC", 1, 41 * M, PRICE_API),
        ("Scarf's Grimoire", "SCARF_GRIMOIRE", 1, 26 * M, PRICE_API),
        ("Bat Person Artifact", "BAT_PERSON_ARTIFACT", 1, 14 * M, PRICE_API),
        ("Seal of the Family", "SEAL_OF_THE_FAMILY", 1, 12 * M, PRICE_API),
    ],
    "vault": [
        ("Fabled Dark Claymore ✪✪✪✪✪", "DARK_CLAYMORE", 1, 118 * M, PRICE_API),
        ("Giant's Sword", "GIANTS_SWORD", 1, 32 * M, PRICE_API),
    ],
    "pets": [
        ("Golden Dragon (Legendary)", "PET_GOLDEN_DRAGON", 1, 684 * M, PRICE_API),
        ("Ender Dragon (Legendary)", "PET_ENDER_DRAGON", 1, 498 * M, PRICE_API),
        ("Scatha (Legendary)", "PET_SCATHA", 1, 128 * M, PRICE_API),
        ("Jerry (Mythic)", "PET_JERRY", 1, 112 * M, PRICE_API),
        ("Ammonite (Legendary)", "PET_AMMONITE", 1, 71 * M, PRICE_API),
        ("Black Cat (Mythic)", "PET_BLACK_CAT", 1, 36 * M, PRICE_API),
        ("Griffin (Legendary)", "PET_GRIFFIN", 1, 24 * M, PRICE_API),
        ("Blue Whale (Legendary)", "PET_BLUE_WHALE", 1, int(9.6 * M), PRICE_API),
        ("Mithril Golem (Legendary)", "PET_MITHRIL_GOLEM", 1, int(7.9 * M), PRICE_API),
        ("Elephant (Legendary)", "PET_ELEPHANT", 1, int(4.2 * M), PRICE_API),
        ("Spirit (Legendary)", "PET_SPIRIT", 1, int(3.8 * M), PRICE_API),
        ("Rabbit (Legendary)", "PET_RABBIT", 1, int(2.7 * M), PRICE_API),
        ("Bee (Legendary)", "PET_BEE", 1, int(1.9 * M), PRICE_API),
        ("Enderman (Mythic)", "PET_ENDERMAN", 1, int(1.6 * M), PRICE_API),
        ("Parrot (Legendary)", "PET_PARROT", 1, int(1.2 * M), PRICE_API),
        ("Baby Yeti (Legendary)", "PET_BABY_YETI", 1, 960_000, PRICE_API),
        ("Bat (Mythic)", "PET_BAT", 1, 0, NO_PRICE),
    ],
    "sacks": [
        ("Enchanted Mithril", "ENCHANTED_MITHRIL", 2_310, 2_310 * 6_100, BAZAAR),
        ("Fine Jade Gemstone", "FINE_JADE_GEM", 412, 412 * 21_500, BAZAAR),
        ("Enchanted Coal Block", "ENCHANTED_COAL_BLOCK", 96, 96 * 52_000, BAZAAR),
        ("Enchanted Iron Block", "ENCHANTED_IRON_BLOCK", 74, 74 * 41_000, BAZAAR),
        ("Enchanted Redstone Block", "ENCHANTED_REDSTONE_BLOCK", 51, 51 * 33_000, BAZAAR),
        ("Enchanted Lapis Block", "ENCHANTED_LAPIS_BLOCK", 38, 38 * 29_000, BAZAAR),
    ],
}

# ordinary filler everybody carries around: (category, name, item id, value) — keeps the item counts realistic
FILLER = {
    "inventory": [("Aspect of the End", "ASPECT_OF_THE_END", 96_000), ("Rogue Sword", "ROGUE_SWORD", 18_000),
                  ("Jungle Axe", "JUNGLE_AXE", 21_000), ("Grappling Hook", "GRAPPLING_HOOK", 410_000),
                  ("Enchanted Ender Pearl", "ENCHANTED_ENDER_PEARL", 0)],
    "accessories": [("Speed Talisman", "SPEED_TALISMAN", 1_200), ("Feather Ring", "FEATHER_RING", 24_000),
                    ("Wolf Ring", "WOLF_RING", 380_000), ("Haste Ring", "HASTE_RING", 41_000),
                    ("Candy Relic", "CANDY_RELIC", 2_300_000), ("Pig's Foot", "PIGS_FOOT", 55_000)],
    "backpacks": [("Superboom TNT", "SUPERBOOM_TNT", 160_000), ("Decoy", "DECOY", 12_000),
                  ("Healing Tissue", "HEALING_TISSUE", 9_000)],
    "ender_chest": [("Spirit Bone", "SPIRIT_BONE", 310_000), ("Enchanted Bone", "ENCHANTED_BONE", 74_000)],
}
FILLER_COPIES = {"inventory": 3, "accessories": 7, "backpacks": 6, "ender_chest": 4}


def build() -> Networth:
    rows = [PricedItem(cat, n, i, c, v, s) for cat, entries in ITEMS.items() for n, i, c, v, s in entries]
    for cat, entries in FILLER.items():
        for copy in range(FILLER_COPIES[cat]):
            for name, item_id, value in entries:
                scale = 1 + 0.07 * copy  # different reforges / enchants -> different prices
                rows.append(PricedItem(cat, name, item_id, 1, int(value * scale), PRICE_API if value else NO_PRICE))
    return Networth(
        player=PLAYER,
        uuid=UUID,
        profile="Mango",
        game_mode=None,
        purse=182_400_000,
        bank=1_064_000_000,
        items=rows,
        api_inventory=True,
        priced_at=PRICED_AT,
    )


if __name__ == "__main__":
    from networth_bot import fmt

    nw = build()
    print("total", fmt.coins(nw.total), "items", len(nw.items), "unpriced", nw.unpriced)
    for cat, value, n in nw.categories():
        print(f"{cat.label:<12} {fmt.coins(value):>7} {n}")
