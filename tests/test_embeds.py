import unittest

from tests.demo_profile import build
from networth_bot import embeds
from networth_bot.networth import BAZAAR, CATEGORIES, PRICE_API, Networth, PricedItem


def within_limits(test, e):
    test.assertLessEqual(len(e), 6000)
    test.assertLessEqual(len(e.fields), 25)
    test.assertLessEqual(len(e.description or ""), 4096)
    for f in e.fields:
        test.assertLessEqual(len(f.name), 256)
        test.assertLessEqual(len(f.value), 1024)


class EmbedTest(unittest.TestCase):
    def setUp(self):
        self.nw = build()

    def test_overview(self):
        e = embeds.overview(self.nw, "https://example.invalid/head.png")
        within_limits(self, e)
        self.assertEqual(e.title, "💰 8.86B Networth")
        self.assertEqual(len([f for f in e.fields if f.inline]) % 3, 0)
        top = e.fields[-1]
        self.assertEqual(top.name, "🏆 Wertvollste Items")
        self.assertIn("Heroic Hyperion", top.value.splitlines()[0])
        self.assertIn("6 ohne Preis", e.footer.text)

    def test_every_category(self):
        for c in CATEGORIES:
            within_limits(self, embeds.category(self.nw, c.key))
        pets = embeds.category(self.nw, "pets")
        self.assertEqual(len(pets.description.splitlines()), embeds.TOP_CATEGORY + 1)
        self.assertIn("… und 1 weitere", pets.description)

    def test_markdown_in_names_escaped(self):
        nw = Networth("A", "u", "P", None, 0, 0, [PricedItem("inventory", "*Star* Sword_x", "X", 1, 5, PRICE_API)], True)
        self.assertIn(r"\*Star\* Sword\_x", embeds.category(nw, "inventory").description)

    def test_options(self):
        opts = embeds.category_options(self.nw)
        self.assertEqual(opts[0].label, "Inventar")
        self.assertEqual(len(opts), 10)

    def test_huge_profile_stays_within_limits(self):
        rows = [PricedItem("backpacks", "X" * 60, "X", 64, 10**12, BAZAAR) for _ in range(2000)]
        nw = Networth("A" * 16, "u", "P" * 20, "Ironman", 10**12, 10**12, rows, False)
        within_limits(self, embeds.overview(nw, "x"))
        within_limits(self, embeds.category(nw, "backpacks", "x"))


if __name__ == "__main__":
    unittest.main()
