from decimal import Decimal

from validation import (validate_username, validate_position,
                        validate_category)


class Driver:
    """A delivery driver. Public state is read-only; the system mutates it
    through underscore-prefixed methods."""

    def __init__(self, username, position, service_category):
        self._username = validate_username(username)
        self._position = validate_position(position)
        self._service_category = validate_category(service_category)
        self._credit = Decimal("0")
        self._status = "FREE"
        self._current_order = None

    @property
    def username(self):
        return self._username

    @property
    def position(self):
        return self._position

    @property
    def service_category(self):
        return self._service_category

    @property
    def credit(self):
        return self._credit

    @property
    def status(self):
        return self._status

    @property
    def current_order(self):
        return self._current_order

    def is_available(self) -> bool:
        return self._status == "FREE"

    # ---- internal mutators (used by DeliverySystem) ----
    def _take_order(self, order):
        self._current_order = order
        self._status = "BUSY"

    def _move_to(self, position):
        self._position = position

    def _receive(self, amount):
        self._credit += amount

    def _release(self):
        self._current_order = None
        self._status = "FREE"
