import unittest
from decimal import Decimal
from delivery_system import DeliverySystem


class TestTipping(unittest.TestCase):
    def setUp(self):
        self.s = DeliverySystem()
        self.s.add_driver("a", (0, 0), "BIKE")
        self.oid = self.s.create_order("BIKE", (1, 1), (3, 3))  # 500
        self.s.assign_next_order("a")

    def _deliver(self):
        self.s.update_order_status("a", self.oid, "PICKUP")
        self.s.update_order_status("a", self.oid, "DELIVERED")

    def test_tip_goes_fully_to_driver(self):
        self._deliver()
        self.assertTrue(self.s.tip_driver(self.oid, Decimal("50")))
        self.assertEqual(self.s.get_driver("a")[2], Decimal("450"))
        self.assertEqual(self.s.get_company_credit(), Decimal("100"))
        self.assertEqual(self.s.total_tips("a"), Decimal("50"))

    def test_tip_rejected_before_delivery_or_unknown_order(self):
        self.assertFalse(self.s.tip_driver(self.oid, Decimal("5")))
        self.assertFalse(self.s.tip_driver(99, Decimal("5")))
        self.assertEqual(self.s.get_driver("a")[2], Decimal("0"))

    def test_tip_validation_and_accumulation(self):
        self._deliver()
        with self.assertRaises(TypeError): self.s.tip_driver(self.oid, 10)
        with self.assertRaises(ValueError): self.s.tip_driver(self.oid, Decimal("-1"))
        self.s.tip_driver(self.oid, Decimal("10"))
        self.s.tip_driver(self.oid, Decimal("15"))
        self.assertEqual(self.s.total_tips("a"), Decimal("25"))
