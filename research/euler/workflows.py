"""Workflow graph requirements. Each edge describes an obligation, not a guarantee."""

import json

# Each phase names its responsible actor and the unresolved precondition for
# advancing. A per-phase hold retains the interrupted phase for recovery review.
PHASES = {
    "daily_seating": ("user/caregiver", "Starting seating and support suitability"),
    "commode_seating": ("user/caregiver", "Prior transfer or suitability for ordinary seating"),
    "request_help": ("user/responder", "Accessible request, acknowledgement and response"),
    "private_access": ("user/caregiver", "Accessible private route and doorway"),
    "transfer_to_commode": ("user/caregiver", "Transfer technique, support and caregiver load"),
    "lower_clothing": ("user/caregiver", "One-hand access, posture and clothing assistance"),
    "position": ("user/caregiver", "Reach, positioning tolerance and propulsion assistance"),
    "secure_over_toilet": ("user/caregiver", "Alignment, braking and clearance over toilet"),
    "secure_dock": ("user/caregiver/machine", "Engagement, braking and clearance at external dock"),
    "configure_seat": ("user/caregiver/machine", "Support continuity, pinch gaps and interrupted motion"),
    "prepare_collection": ("user/caregiver/machine", "Internal alignment, spare capacity and seals"),
    "toilet": ("user", "Posture, sustained support and containment"),
    "wash_and_dry": ("user/caregiver", "Reach and assistance for personal cleanup"),
    "restore_seat": ("user/caregiver/machine", "Verified support and closure through restoration"),
    "seal_collection": ("user/caregiver/machine", "Verified seal and safe travel load"),
    "redress": ("user/caregiver", "Reach, repositioning and clothing assistance"),
    "release_alignment": ("user/caregiver/machine", "Verified travel setup before release"),
    "depart": ("user/caregiver", "Clear route and assistance for departure"),
    "transfer_to_daily": ("user/caregiver", "Transfer technique, support and caregiver load"),
    "dispose_waste": ("user/caregiver", "Flush access or safe module removal and disposal"),
    "clean_and_reset": ("user/caregiver", "Cleaning, reassembly and readiness for another cycle"),
    "daily_seating_reset": ("user/caregiver", "Daily seating restored and equipment reset"),
}

ENTRY = ("request_help", "private_access")
APPROACH = ("lower_clothing", "position")
USE = ("toilet", "wash_and_dry")
RESET = ("dispose_waste", "clean_and_reset", "daily_seating_reset")


def workflow(route):
    phases = {
        name: dict(actor=PHASES[name][0], unresolved=PHASES[name][1])
        for name in route
    }
    edges = [
        dict(source=source, target=target, event="advance_if_phase_requirements_met")
        for source, target in zip(route, route[1:])
    ]
    for name in route[:-1]:
        hold = "hold/" + name
        phases[hold] = dict(
            actor="user/caregiver/machine",
            unresolved="Safe stop and support, independent alert delivery, responder and egress",
        )
        edges.extend((
            dict(source=name, target=hold, event="abort_requested"),
            dict(source=hold, target=name, event="human_review_and_confirmed_safe_reentry"),
        ))
    return dict(start=route[0], goal=route[-1], phases=phases, edges=edges)


def graphs():
    a_use = (*APPROACH, "secure_over_toilet", *USE, "redress",
             "release_alignment", "depart", "transfer_to_daily", *RESET)
    return {
        "A": {
            "from_daily": workflow(("daily_seating", *ENTRY, "transfer_to_commode", *a_use)),
            "from_commode": workflow(("commode_seating", *ENTRY, *a_use)),
        },
        "B": {
            "from_daily": workflow(("daily_seating", *ENTRY, *APPROACH, "secure_dock",
                                    "configure_seat", *USE, "restore_seat", "redress",
                                    "release_alignment", "depart", *RESET)),
        },
        "C": {
            "from_daily": workflow(("daily_seating", *ENTRY, *APPROACH, "prepare_collection",
                                    *USE, "seal_collection", "redress", "depart", *RESET)),
        },
    }


if __name__ == "__main__":
    print(json.dumps(graphs(), indent=2))
