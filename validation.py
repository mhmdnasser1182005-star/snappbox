"""Shared input validation helpers (TypeError for wrong type, ValueError for bad value)."""
import re
from decimal import Decimal

CATEGORIES = ("BIKE", "VAN", "TRUCK")
DRIVER_STATUSES = ("FREE", "BUSY")
ORDER_STATUSES = ("PENDING", "ARRIVED", "PICKUP", "DELIVERED")
ENDPOINTS = ("START", "FINISH")
_USERNAME_RE = re.compile(r"[A-Za-z0-9]{1,25}")


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def validate_username(value):
    if not isinstance(value, str):
        raise TypeError("username must be str")
    if not _USERNAME_RE.fullmatch(value):
        raise ValueError("username must be 1-25 English letters/digits")
    return value


def validate_position(value):
    if not isinstance(value, tuple):
        raise TypeError("position must be a tuple")
    if len(value) != 2:
        raise ValueError("position must have exactly two coordinates")
    if not all(_is_int(c) for c in value):
        raise TypeError("coordinates must be int")
    return value


def _validate_choice(value, allowed, name):
    if not isinstance(value, str):
        raise TypeError(f"{name} must be str")
    if value not in allowed:
        raise ValueError(f"invalid {name}: {value!r}")
    return value


def validate_category(value):
    return _validate_choice(value, CATEGORIES, "service category")


def validate_driver_status(value):
    return _validate_choice(value, DRIVER_STATUSES, "driver status")


def validate_order_status(value):
    return _validate_choice(value, ORDER_STATUSES, "order status")


def validate_endpoint(value):
    return _validate_choice(value, ENDPOINTS, "endpoint")


def validate_order_id(value):
    if not _is_int(value):
        raise TypeError("order_id must be int")
    if value <= 0:
        raise ValueError("order_id must be positive")
    return value


def validate_non_negative_int(value, name):
    if not _is_int(value):
        raise TypeError(f"{name} must be int")
    if value < 0:
        raise ValueError(f"{name} must be non-negative")
    return value


def validate_positive_decimal(value, name):
    if not isinstance(value, Decimal):
        raise TypeError(f"{name} must be Decimal")
    if not value.is_finite() or value <= 0:
        raise ValueError(f"{name} must be a positive finite Decimal")
    return value


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])
