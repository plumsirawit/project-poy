"""Interrupted-cycle conditional traces, varying responder and service."""
from itertools import product
import json

ROUTES = {
    "A_daily": ("daily_seat", "transfer_to_commode", "interrupted_use", "return_transfer"),
    "A_commode": ("commode_seat", "interrupted_use", "return_transfer"),
    "B": ("daily_seat", "configure_seat", "jam", "restore_seat"),
    "C": ("daily_seat", "prepare_collection", "full_collection", "seal_and_service"),
}


def trace(route, responder, service):
    path = list(ROUTES[route][:-1]) + ["hold_unproven_support"]
    if responder:
        path.append("responder_available")
        if route == "C" and not service:
            path.append("service_hold_unproven_containment")
        else:
            path.extend([ROUTES[route][-1], "personal_cleanup_redress", "daily_seat_restored"])
            if service:
                path.extend(["dispose_clean_reset", "complete"])
            else:
                path.append("reset_blocked")
    return {"path": path, "restored_seating": "daily_seat_restored" in path,
            "completed_reset": "complete" in path,
            "physical_recovery_verified": False}


def results():
    return {route: {f"responder={r},service={s}": trace(route, r, s)
                    for r,s in product((False,True), repeat=2)} for route in ROUTES}


if __name__ == "__main__":
    print(json.dumps(results(), indent=2))
