import unittest

from orders import create_order, order_total

PRICES = {"sku-1": 5, "sku-2": 7, "sku-3": 11}


class OrderTests(unittest.TestCase):
    def test_duplicates_removed(self):
        order = create_order(["sku-1", "sku-1"])
        self.assertEqual(order["items"], ["sku-1"])

    def test_order_total(self):
        order = create_order(["sku-1", "sku-2", "sku-3"])
        self.assertEqual(len(order["items"]), 3, f"expected 3 items, got {len(order['items'])}")
        self.assertEqual(order_total(order, PRICES), 23)


if __name__ == "__main__":
    unittest.main()
