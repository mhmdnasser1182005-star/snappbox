"""Text interface. Only parses commands and prints; all logic is in DeliverySystem.
NOTE: the I/O format below is a best guess of the Quera format; adjust the
OUTPUT strings in one place (the handlers) if the judge expects different text."""
import sys
from delivery_system import DeliverySystem


def _pos(a, b):
    return (int(a), int(b))


def _fmt_ok(flag):
    return "success" if flag else "failure"


def _fmt_list(lst):
    return " ".join(str(x) for x in lst) if lst else "empty"


def _fmt_none(v):
    return "failure" if v is None else str(v)


def handle(system, parts):
    cmd, a = parts[0], parts[1:]
    if cmd == "ADD-DRIVER":
        return _fmt_ok(system.add_driver(a[0], _pos(a[1], a[2]), a[3]))
    if cmd == "CREATE-ORDER":
        return _fmt_none(system.create_order(a[0], _pos(a[1], a[2]), _pos(a[3], a[4])))
    if cmd == "ASSIGN-NEXT-ORDER":
        return _fmt_none(system.assign_next_order(a[0]))
    if cmd == "GET-DRIVER":
        r = system.get_driver(a[0])
        return "failure" if r is None else f"{r[0]} {r[1][0]} {r[1][1]} {r[2]}"
    if cmd == "ORDER-UPDATE":
        return _fmt_ok(system.update_order_status(a[0], int(a[1]), a[2]))
    if cmd == "GET-ORDER":
        r = system.get_order(int(a[0]))
        return "failure" if r is None else f"{r[0]} {r[1] or 'none'} {r[2]}"
    if cmd == "GET-ORDER-LIST":
        return _fmt_list(system.get_order_list(a[0]))
    if cmd == "GET-DRIVER-LIST":
        return _fmt_list(system.get_driver_list(a[0]))
    if cmd == "GET-NEAR-DRIVER":
        return _fmt_list(system.get_near_drivers(_pos(a[0], a[1]), int(a[2])))
    if cmd == "GET-CNT-ORDER":
        return str(system.count_orders(_pos(a[0], a[1]), int(a[2]), a[3]))
    if cmd == "GET-NEAREST-PENDING-ORDER":
        return _fmt_none(system.get_nearest_pending_order(_pos(a[0], a[1])))
    if cmd == "GET-COMPANY":
        return str(system.get_company_credit())
    return "invalid command"


def main():
    system = DeliverySystem()
    for line in sys.stdin:
        parts = line.split()
        if not parts:
            continue
        if parts[0] == "END":
            break
        try:
            print(handle(system, parts))
        except (TypeError, ValueError, KeyError, RuntimeError, IndexError):
            print("failure")


if __name__ == "__main__":
    main()
