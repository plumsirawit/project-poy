"""Explicit, conditional interrupted-cycle workflow obligations."""
from collections import deque
import json

# In the absence of evidence, no edge promises physical recovery.
# Model availability as Boolean input to the reachability calculation.
ROUTES = {
    "A_daily": ("transfer_to_commode", "interrupted_commode_use", "return_transfer"),
    "A_commode": ("start_on_commode", "interrupted_commode_use", "return_transfer"),
    "B": ("configure_seat", "support_loss", "restore_seat"),
    "C": ("prepare_collection", "service_unavailable", "seal_and_service"),
}


def graph(route_name):
    entry, interruption, restoration = ROUTES[route_name]
    edges = [
        (entry, interruption, "fault"),
        (interruption, "hold", "stop_and_alert"),
        ("hold", "assisted_recovery", "responder_available"),
        ("assisted_recovery", restoration, "physical_recovery_confirmed"),
        (restoration, "wash_dry_redress", "support_confirmed"),
        ("wash_dry_redress", "daily_seating", "return_confirmed"),
        ("daily_seating", "clean_dispose_reset", "service_available"),
        ("clean_dispose_reset", "complete", "reset_confirmed"),
    ]
    if route_name == "C":
        # Include the possibility of waiting for service even after help arrives.
        edges.append(("assisted_recovery", "service_hold", "service_missing"))
        edges.append(("service_hold", restoration, "service_available"))
        edges[3] = ("assisted_recovery", restoration, "service_and_recovery_confirmed")
    return dict(start=entry, goal="complete", edges=edges,
                obligations={
                    "A_daily": "Transfer onto and back from commode, caregiver support unknown",
                    "A_commode": "Prior seating assumption and return transfer, support unknown",
                    "B": "Support continuity, rescue transfer or lift and safe reclosure unknown",
                    "C": "Containment during hold, access to alternate service and reset unknown",
                }[route_name])


def explore(route_name, responder, service):
    route = graph(route_name)
    # Conditional confirmations are optimistic abstractions for this graph.
    enabled = {"fault", "stop_and_alert", "physical_recovery_confirmed",
               "support_confirmed", "return_confirmed", "reset_confirmed"}
    if responder:
        enabled.add("responder_available")
    if service:
        enabled.update({"service_available", "service_and_recovery_confirmed"})
    else:
        enabled.add("service_missing")
    paths = {route["start"]: [route["start"]]}
    queue = deque(paths)
    while queue:
        state = queue.popleft()
        for source, target, condition in route["edges"]:
            if source == state and condition in enabled and target not in paths:
                paths[target] = paths[state] + [target]
                queue.append(target)
    dead_ends = [state for state in paths if state != route["goal"] and
                 not any(source == state and condition in enabled
                         for source, _, condition in route["edges"])]
    return dict(completion_path=paths.get(route["goal"]),
                blocked_paths=[paths[state] for state in dead_ends])


def results():
    return {name: {"graph": graph(name), "scenarios": {
        f"help={help_},service={service}": explore(name, help_, service)
        for help_ in (False, True) for service in (False, True)
    }} for name in ROUTES}


if __name__ == "__main__":
    print(json.dumps(results(), indent=2))
