import unittest
from decimal import Decimal
from driver import Driver


class TestDriver(unittest.TestCase):
    def test_initial_state(self):
        d = Driver("ali1", (1, 2), "BIKE")
        self.assertEqual((d.username, d.position, d.service_category), ("ali1", (1, 2), "BIKE"))
        self.assertEqual(d.credit, Decimal("0"))
        self.assertEqual(d.status, "FREE")
        self.assertIsNone(d.current_order)
        self.assertTrue(d.is_available())

    def test_read_only_properties(self):
        d = Driver("ali1", (1, 2), "BIKE")
        with self.assertRaises(AttributeError):
            d.credit = Decimal("1000")
        with self.assertRaises(AttributeError):
            d.status = "BUSY"

    def test_invalid_inputs(self):
        with self.assertRaises(TypeError): Driver(5, (1, 2), "BIKE")
        with self.assertRaises(ValueError): Driver("a_b", (1, 2), "BIKE")
        with self.assertRaises(ValueError): Driver("a" * 26, (1, 2), "BIKE")
        with self.assertRaises(ValueError): Driver("", (1, 2), "BIKE")
        with self.assertRaises(TypeError): Driver("a", [1, 2], "BIKE")
        with self.assertRaises(ValueError): Driver("a", (1, 2, 3), "BIKE")
        with self.assertRaises(TypeError): Driver("a", (1, True), "BIKE")
        with self.assertRaises(TypeError): Driver("a", (1.0, 2), "BIKE")
        with self.assertRaises(ValueError): Driver("a", (1, 2), "bike")
        with self.assertRaises(TypeError): Driver("a", (1, 2), 3)
