import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.data import build_item_table, build_order_table, load_tables
from src.metrics import category_table, kpis, monthly, repeat_customers


class TestRetailMetrics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = load_tables()
        cls.df = build_order_table(cls.tables)
        cls.items = build_item_table(cls.tables, cls.df)

    def test_revenue_is_delivered_only(self):
        k = kpis(self.df)
        delivered = self.df[self.df["is_delivered"]]
        self.assertAlmostEqual(k["revenue"], delivered["item_revenue"].sum(), places=2)
        self.assertLess(k["orders"], k["all_orders"])

    def test_repeat_rate_is_low(self):
        customers = repeat_customers(self.df)
        rate = (customers["orders"] > 1).mean()
        self.assertGreater(rate, 0.01)
        self.assertLess(rate, 0.10)

    def test_category_shares_add_to_100(self):
        cat = category_table(self.items)
        self.assertAlmostEqual(cat["share_pct"].sum(), 100, places=4)

    def test_partial_months_flagged(self):
        mon = monthly(self.df)
        self.assertTrue(mon["is_partial"].any())
        self.assertFalse(mon[~mon["is_partial"]]["revenue"].isna().any())


if __name__ == "__main__":
    unittest.main()
