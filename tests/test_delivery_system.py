import unittest
from decimal import Decimal
from delivery_system import DeliverySystem


class TestDeliverySystem(unittest.TestCase):
    def setUp(self):
        self.s = DeliverySystem()

    def test_add_driver_and_duplicate(self):
        self.assertTrue(self.s.add_driver("a", (0, 0), "BIKE"))
        self.assertFalse(self.s.add_driver("a", (5, 5), "VAN"))
        self.assertEqual(self.s.total_drivers, 1)
        self.assertEqual(self.s.get_driver("a"), ("FREE", (0, 0), Decimal("0")))

    def test_systems_are_independent(self):
        other = DeliverySystem()
        self.s.add_driver("a", (0, 0), "BIKE")
        self.assertEqual(other.total_drivers, 0)

    def test_order_ids_and_equal_positions(self):
        self.assertEqual(self.s.create_order("BIKE", (0, 0), (0, 1)), 1)
        self.assertIsNone(self.s.create_order("BIKE", (2, 2), (2, 2)))
        self.assertEqual(self.s.create_order("BIKE", (0, 0), (0, 2)), 2)

    def test_cost_uses_pending_count_including_new(self):
        self.s.create_order("BIKE", (0, 0), (0, 3))   # k=1,d=3 -> 400
        self.s.create_order("BIKE", (0, 0), (0, 3))   # k=2,d=3 -> 500
        self.s.create_order("VAN", (0, 0), (0, 3))    # k=1,d=3 -> 400
        self.assertEqual(self.s.get_order(1)[2], Decimal("400"))
        self.assertEqual(self.s.get_order(2)[2], Decimal("500"))
        self.assertEqual(self.s.get_order(3)[2], Decimal("400"))

    def test_assign_nearest_compatible_with_tie(self):
        self.s.add_driver("a", (0, 0), "BIKE")
        self.s.create_order("VAN", (0, 1), (5, 5))
        self.s.create_order("BIKE", (3, 0), (5, 5))
        self.s.create_order("BIKE", (0, 3), (5, 5))   # tie with #2 -> older wins
        self.assertEqual(self.s.assign_next_order("a"), 2)
        self.assertEqual(self.s.get_order(2)[:2], ("ARRIVED", "a"))
        self.assertEqual(self.s.get_driver("a")[0], "BUSY")

    def test_assign_none_busy_and_unknown(self):
        self.s.add_driver("a", (0, 0), "BIKE")
        self.assertIsNone(self.s.assign_next_order("a"))
        self.s.create_order("BIKE", (1, 1), (2, 2))
        self.s.create_order("BIKE", (1, 2), (2, 2))
        self.s.assign_next_order("a")
        with self.assertRaises(RuntimeError): self.s.assign_next_order("a")
        with self.assertRaises(KeyError): self.s.assign_next_order("zzz")

    def _delivered_flow(self):
        self.s.add_driver("a", (0, 0), "BIKE")
        oid = self.s.create_order("BIKE", (1, 1), (3, 3))  # cost 100*(1+4)=500
        self.s.assign_next_order("a")
        return oid

    def test_full_lifecycle_and_payment(self):
        oid = self._delivered_flow()
        self.assertTrue(self.s.update_order_status("a", oid, "PICKUP"))
        self.assertEqual(self.s.get_driver("a")[1], (1, 1))
        self.assertTrue(self.s.update_order_status("a", oid, "DELIVERED"))
        self.assertEqual(self.s.get_driver("a"), ("FREE", (3, 3), Decimal("400")))
        self.assertEqual(self.s.get_company_credit(), Decimal("100"))
        self.assertEqual(self.s.company_credit, Decimal("100"))
        self.assertEqual(self.s.get_order(oid)[:2], ("DELIVERED", "a"))

    def test_illegal_transitions_change_nothing(self):
        oid = self._delivered_flow()
        self.assertFalse(self.s.update_order_status("a", oid, "DELIVERED"))  # skip
        self.assertFalse(self.s.update_order_status("a", oid, "ARRIVED"))
        self.assertFalse(self.s.update_order_status("a", oid, "PENDING"))
        self.s.update_order_status("a", oid, "PICKUP")
        self.assertFalse(self.s.update_order_status("a", oid, "PICKUP"))
        self.s.update_order_status("a", oid, "DELIVERED")
        self.assertFalse(self.s.update_order_status("a", oid, "DELIVERED"))  # repeat
        self.assertEqual(self.s.get_driver("a")[2], Decimal("400"))
        self.assertEqual(self.s.get_company_credit(), Decimal("100"))

    def test_other_drivers_order_and_missing(self):
        oid = self._delivered_flow()
        self.s.add_driver("b", (0, 0), "BIKE")
        self.assertFalse(self.s.update_order_status("b", oid, "PICKUP"))
        self.assertFalse(self.s.update_order_status("b", 99, "PICKUP"))
        with self.assertRaises(KeyError): self.s.update_order_status("zz", oid, "PICKUP")
        with self.assertRaises(ValueError): self.s.update_order_status("a", oid, "BAD")

    def test_lists_preserve_registration_order(self):
        for n in ("c", "a", "b"):
            self.s.add_driver(n, (0, 0), "BIKE")
        self.assertEqual(self.s.get_driver_list("FREE"), ["c", "a", "b"])
        self.assertEqual(self.s.get_driver_list("BUSY"), [])
        self.s.create_order("BIKE", (0, 0), (1, 1))
        self.s.create_order("VAN", (0, 0), (1, 1))
        self.assertEqual(self.s.get_order_list("PENDING"), [1, 2])
        self.assertEqual(self.s.get_order_list("DELIVERED"), [])

    def test_near_drivers(self):
        self.s.add_driver("far", (9, 9), "BIKE")
        self.s.add_driver("n1", (1, 0), "BIKE")
        self.s.add_driver("n2", (0, 1), "VAN")
        self.assertEqual(self.s.get_near_drivers((0, 0), 2), ["n1", "n2"])
        self.assertEqual(self.s.get_near_drivers((0, 0), 0), [])
        self.assertEqual(len(self.s.get_near_drivers((0, 0), 10)), 3)

    def test_near_drivers_excludes_busy(self):
        self.s.add_driver("a", (0, 0), "BIKE")
        self.s.create_order("BIKE", (1, 1), (2, 2))
        self.s.assign_next_order("a")
        self.assertEqual(self.s.get_near_drivers((0, 0), 5), [])

    def test_count_orders_inclusive_any_status(self):
        self.s.create_order("BIKE", (0, 2), (5, 5))
        self.s.create_order("VAN", (0, 3), (5, 6))
        self.assertEqual(self.s.count_orders((0, 0), 2, "START"), 1)
        self.assertEqual(self.s.count_orders((0, 0), 3, "START"), 2)
        self.assertEqual(self.s.count_orders((5, 5), 0, "FINISH"), 1)

    def test_nearest_pending(self):
        self.assertIsNone(self.s.get_nearest_pending_order((0, 0)))
        self.s.create_order("BIKE", (0, 4), (9, 9))
        self.s.create_order("VAN", (4, 0), (9, 9))
        self.assertEqual(self.s.get_nearest_pending_order((0, 0)), 1)

    def test_validation_errors(self):
        with self.assertRaises(TypeError): self.s.create_order("BIKE", [0, 0], (1, 1))
        with self.assertRaises(ValueError): self.s.create_order("CAR", (0, 0), (1, 1))
        with self.assertRaises(TypeError): self.s.get_order("1")
        with self.assertRaises(ValueError): self.s.get_order(0)
        with self.assertRaises(ValueError): self.s.count_orders((0, 0), 1, "MID")
        with self.assertRaises(ValueError): self.s.count_orders((0, 0), -1, "START")
        with self.assertRaises(TypeError): self.s.get_near_drivers((0, 0), True)
        with self.assertRaises(ValueError): self.s.get_order_list("DONE")

    def test_missing_lookups_return_none(self):
        self.assertIsNone(self.s.get_driver("nobody"))
        self.assertIsNone(self.s.get_order(7))

    def test_failed_ops_do_not_consume_ids(self):
        self.s.create_order("BIKE", (1, 1), (1, 1))
        self.assertEqual(self.s.create_order("BIKE", (1, 1), (2, 2)), 1)
