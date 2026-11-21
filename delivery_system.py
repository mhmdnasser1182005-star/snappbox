from decimal import Decimal

from driver import Driver
from order import Order
from validation import (manhattan, validate_username, validate_position,
                        validate_category, validate_order_id,
                        validate_order_status, validate_driver_status,
                        validate_non_negative_int, validate_endpoint,
                        validate_positive_decimal)

_NEXT_STATUS = {"PICKUP": "ARRIVED", "DELIVERED": "PICKUP"}  # new -> required old


class DeliverySystem:
    def __init__(self):
        self._drivers = {}   # username -> Driver (insertion ordered)
        self._orders = {}    # order_id -> Order (insertion ordered)
        self._next_order_id = 1
        self._company_credit = Decimal("0")

    # ---- properties ----
    @property
    def company_credit(self):
        return self._company_credit

    @property
    def total_drivers(self):
        return len(self._drivers)

    # ---- commands ----
    def add_driver(self, username, position, service_category) -> bool:
        validate_username(username)
        validate_position(position)
        validate_category(service_category)
        if username in self._drivers:
            return False
        self._drivers[username] = Driver(username, position, service_category)
        return True

    def create_order(self, service_category, starting_position, finishing_position):
        validate_category(service_category)
        validate_position(starting_position)
        validate_position(finishing_position)
        if starting_position == finishing_position:
            return None
        k = 1 + sum(1 for o in self._orders.values()
                    if o.is_pending() and o.service_category == service_category)
        d = manhattan(starting_position, finishing_position)
        cost = Decimal(100) * Decimal(k + d)
        order = Order(self._next_order_id, service_category,
                      starting_position, finishing_position, cost)
        self._orders[order.order_id] = order
        self._next_order_id += 1
        return order.order_id

    def _nearest_pending(self, position, category=None):
        best, best_d = None, None
        for order in self._orders.values():  # registration order -> ties go to oldest
            if not order.is_pending():
                continue
            if category is not None and order.service_category != category:
                continue
            d = manhattan(position, order.starting_position)
            if best is None or d < best_d:
                best, best_d = order, d
        return best

    def assign_next_order(self, username):
        validate_username(username)
        driver = self._drivers.get(username)
        if driver is None:
            raise KeyError(username)
        if not driver.is_available():
            raise RuntimeError("driver is busy")
        order = self._nearest_pending(driver.position, driver.service_category)
        if order is None:
            return None
        order._assign(driver)
        driver._take_order(order)
        return order.order_id

    def update_order_status(self, username, order_id, new_status) -> bool:
        validate_username(username)
        validate_order_id(order_id)
        validate_order_status(new_status)
        driver = self._drivers.get(username)
        if driver is None:
            raise KeyError(username)
        order = self._orders.get(order_id)
        if order is None or order.assigned_driver is not driver:
            return False
        if driver.current_order is not order:
            return False
        if new_status not in _NEXT_STATUS or order.status != _NEXT_STATUS[new_status]:
            return False
        order._set_status(new_status)
        if new_status == "PICKUP":
            driver._move_to(order.starting_position)
        else:
            driver._move_to(order.finishing_position)
            driver._receive(order.cost * Decimal("0.8"))
            self._company_credit += order.cost * Decimal("0.2")
            driver._release()
        return True

    # ---- queries ----
    def get_driver(self, username):
        validate_username(username)
        d = self._drivers.get(username)
        return None if d is None else (d.status, d.position, d.credit)

    def get_order(self, order_id):
        validate_order_id(order_id)
        o = self._orders.get(order_id)
        if o is None:
            return None
        name = o.assigned_driver.username if o.assigned_driver else None
        return (o.status, name, o.cost)

    def get_order_list(self, status):
        validate_order_status(status)
        return [o.order_id for o in self._orders.values() if o.status == status]

    def get_driver_list(self, status):
        validate_driver_status(status)
        return [d.username for d in self._drivers.values() if d.status == status]

    def get_near_drivers(self, position, count):
        validate_position(position)
        validate_non_negative_int(count, "count")
        free = [d for d in self._drivers.values() if d.is_available()]
        free.sort(key=lambda d: manhattan(position, d.position))  # stable sort
        return [d.username for d in free[:count]]

    def count_orders(self, position, distance, endpoint) -> int:
        validate_position(position)
        validate_non_negative_int(distance, "distance")
        validate_endpoint(endpoint)
        attr = "starting_position" if endpoint == "START" else "finishing_position"
        return sum(1 for o in self._orders.values()
                   if manhattan(position, getattr(o, attr)) <= distance)

    def get_nearest_pending_order(self, position):
        validate_position(position)
        order = self._nearest_pending(position)
        return None if order is None else order.order_id

    def get_company_credit(self):
        return self._company_credit

    # ---- creative feature: tipping (see README) ----
    def tip_driver(self, order_id, amount) -> bool:
        validate_order_id(order_id)
        validate_positive_decimal(amount, "tip")
        order = self._orders.get(order_id)
        if order is None or order.status != "DELIVERED" or order.assigned_driver is None:
            return False
        order.assigned_driver._receive(amount)
        order._add_tip(amount)
        return True

    def total_tips(self, username):
        validate_username(username)
        if username not in self._drivers:
            raise KeyError(username)
        return sum((o.tip for o in self._orders.values()
                    if o.assigned_driver is not None
                    and o.assigned_driver.username == username), Decimal("0"))
