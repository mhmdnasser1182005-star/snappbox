import unittest
from decimal import Decimal
from order import Order


class TestOrder(unittest.TestCase):
    def test_initial_state(self):
        o = Order(1, "VAN", (0, 0), (1, 1), Decimal("300"))
        self.assertEqual(o.status, "PENDING")
        self.assertTrue(o.is_pending())
        self.assertIsNone(o.assigned_driver)
        self.assertEqual(o.cost, Decimal("300"))

    def test_read_only(self):
        o = Order(1, "VAN", (0, 0), (1, 1), Decimal("300"))
        with self.assertRaises(AttributeError):
            o.cost = Decimal("1")

    def test_invalid(self):
        with self.assertRaises(TypeError): Order("1", "VAN", (0, 0), (1, 1), Decimal(1))
        with self.assertRaises(ValueError): Order(0, "VAN", (0, 0), (1, 1), Decimal(1))
        with self.assertRaises(TypeError): Order(True, "VAN", (0, 0), (1, 1), Decimal(1))
        with self.assertRaises(TypeError): Order(1, "VAN", (0, 0), (1, 1), 100)
        with self.assertRaises(ValueError): Order(1, "VAN", (0, 0), (1, 1), Decimal(0))
