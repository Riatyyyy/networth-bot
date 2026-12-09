import unittest

from networth_bot import fmt


class CoinsTest(unittest.TestCase):
    def test_units(self):
        cases = {
            0: "0",
            950: "950",
            1_000: "1.00k",
            12_345: "12.3k",
            999_600: "1.00M",
            9_996_000: "10.0M",
            182_400_000: "182M",
            1_064_000_000: "1.06B",
            -2_500_000: "-2.50M",
        }
        for value, text in cases.items():
            self.assertEqual(fmt.coins(value), text, value)

    def test_items(self):
        self.assertEqual(fmt.items(1), "1 Item")
        self.assertEqual(fmt.items(38), "38 Items")


if __name__ == "__main__":
    unittest.main()
