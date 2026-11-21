# Snapbox order management (OOP)

## Run
    python main.py < input.txt
## Tests
    python -m unittest discover -s tests -v
    python -m unittest test_contract -v   # place the provided file here unchanged

## Architecture
- `driver.py` – `Driver`: read-only properties, internal `_take_order/_move_to/_receive/_release`.
- `order.py` – `Order`: read-only properties, internal `_assign/_set_status/_add_tip`.
- `delivery_system.py` – `DeliverySystem`: all business rules (cost, nearest assignment with
  oldest-first ties, status lifecycle, 80/20 payment). Per-instance state, no class attributes.
- `validation.py` – shared TypeError/ValueError checks.
- `main.py` – text interface only; no business logic.

## Creative feature: tipping
- `tip_driver(order_id: int, amount: Decimal) -> bool` – only for `DELIVERED` orders; 100% goes
  to the driver, company gets nothing. Returns `False` for unknown/undelivered orders (no change).
- `total_tips(username) -> Decimal` – sum of tips on that driver's orders (`KeyError` if unknown).
- Errors: `TypeError` if amount isn't `Decimal`; `ValueError` if non-positive/non-finite.
- Core API and statuses are unchanged. Tests: `tests/test_extension.py` (3 tests).

## AI usage
Initial code and tests were drafted with Claude; I reviewed, ran and must be able to explain them.

## Peer review
Fill `peer_review/review_1.md` and `review_2.md` after running your tests on classmates' repos
(repo name, test name, expected, actual, analysis).
