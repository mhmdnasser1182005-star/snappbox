from decimal import Decimal

from validation import (validate_order_id, validate_category,
                        validate_position, validate_positive_decimal)


class Order:
    def __init__(self, order_id, service_category, starting_position,
                 finishing_position, cost):
        self._order_id = validate_order_id(order_id)
        self._service_category = validate_category(service_category)
        self._starting_position = validate_position(starting_position)
        self._finishing_position = validate_position(finishing_position)
        self._cost = validate_positive_decimal(cost, "cost")
        self._status = "PENDING"
        self._assigned_driver = None
        self._tip = Decimal("0")

    @property
    def order_id(self):
        return self._order_id

    @property
    def service_category(self):
        return self._service_category

    @property
    def starting_position(self):
        return self._starting_position

    @property
    def finishing_position(self):
        return self._finishing_position

    @property
    def cost(self):
        return self._cost

    @property
    def status(self):
        return self._status

    @property
    def assigned_driver(self):
        return self._assigned_driver

    @property
    def tip(self):
        return self._tip

    def is_pending(self) -> bool:
        return self._status == "PENDING"

    # ---- internal mutators ----
    def _assign(self, driver):
        self._assigned_driver = driver
        self._status = "ARRIVED"

    def _set_status(self, status):
        self._status = status

    def _add_tip(self, amount):
        self._tip += amount
