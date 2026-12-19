import unittest
from collections import Counter, deque
from fractions import Fraction
from itertools import product

from reference import GRID, endpoints, results
from workflows import graphs


class ScalarTests(unittest.TestCase):
    def test_endpoints_against_exact_steps(self):
        for r in (*GRID, Fraction(2)):
            for c, t in product(GRID, repeat=2):
                for steps in (1, 4, 16):
                    point = 1 - c
                    path = [point]
                    # Advance by a fixed drift increment and include both endpoints.
                    for _ in range(steps):
                        point -= (r / steps) * t
                        path.append(point)
                    with self.subTest(c=c, r=r, t=t, steps=steps):
                        self.assertEqual(endpoints(c, r, t), (path[0], path[-1]))
                        self.assertEqual(min(path), min(endpoints(c, r, t)))

    def test_integer_grid_oracle(self):
        data = results()
        for interface, mm in (("external_A_B", 10), ("internal_C", 2)):
            self.assertEqual(data[interface]["initial_clearance_mm"], mm)
            for domain, rates in (("grid", range(5)), ("rate_bound_challenge", (8,))):
                cases = list(product(range(5), rates, range(5)))
                actual = Counter()
                worst = min(16 - 4 * c - r * t for c, r, t in cases)
                for c, r, t in cases:
                    margin = 16 - 4 * c - r * t
                    actual["contacts"] += margin == 0
                    actual["feasible"] += margin > 0
                    actual["accepted"] += c + t < 4
                    actual["accepted_feasible"] += c + t < 4 and margin > 0
                observed = data[interface][domain]
                self.assertEqual(observed["cases"], len(cases))
                self.assertEqual(observed["contacts"], actual["contacts"])
                self.assertEqual(observed["worst_case"]["minimum_clearance_mm"],
                                 str(Fraction(worst * mm, 16)))
                self.assertEqual(observed["counts"]["stale"], {
                    "completion": actual["feasible"],
                    "false_acceptance": len(cases) - actual["feasible"],
                    "false_refusal": 0,
                    "correct_refusal": 0,
                })
                self.assertEqual(observed["counts"]["interval"], {
                    "completion": actual["accepted_feasible"],
                    "false_acceptance": actual["accepted"] - actual["accepted_feasible"],
                    "false_refusal": actual["feasible"] - actual["accepted_feasible"],
                    "correct_refusal": len(cases) - actual["accepted"] -
                    actual["feasible"] + actual["accepted_feasible"],
                })

    def test_contact_witnesses(self):
        for fixture in results().values():
            grid = fixture["grid"]
            witness = grid["first_interaction"]
            self.assertEqual((witness["c"], witness["r"], witness["t"]), ("1/4", "3/4", "1"))
            self.assertEqual(witness["minimum_clearance_mm"], "0")
            self.assertIsNone(grid["first_false_acceptance"]["interval"])
            challenge = fixture["rate_bound_challenge"]
            witness = challenge["first_false_acceptance"]["interval"]
            self.assertEqual((witness["c"], witness["r"], witness["t"]), ("0", "2", "1/2"))
            self.assertEqual(witness["minimum_clearance_mm"], "0")
            self.assertEqual(witness["assumed_worst_normalized_clearance"], "1/2")
            self.assertEqual(challenge["counts"]["interval"]["false_acceptance"], 4)


class WorkflowTests(unittest.TestCase):
    def test_reachability_and_order(self):
        required = ("request_help", "private_access", "lower_clothing", "position",
                    "toilet", "wash_and_dry", "redress", "depart",
                    "dispose_waste", "clean_and_reset", "daily_seating_reset")
        workflows = graphs()
        self.assertEqual(set(workflows), {"A", "B", "C"})
        self.assertEqual(set(workflows["A"]), {"from_daily", "from_commode"})
        for architecture, routes in workflows.items():
            for start, graph in routes.items():
                with self.subTest(architecture=architecture, start=start):
                    phases = graph["phases"]
                    edges = graph["edges"]
                    self.assertIn(graph["start"], phases)
                    self.assertEqual(graph["goal"], required[-1])
                    self.assertTrue(all(p["actor"] and p["unresolved"] for p in phases.values()))
                    self.assertTrue(all(e["source"] in phases and e["target"] in phases for e in edges))
                    pending = deque([graph["start"]])
                    visited = set()
                    while pending:
                        phase = pending.popleft()
                        if phase in visited:
                            continue
                        visited.add(phase)
                        pending.extend(e["target"] for e in edges if e["source"] == phase)
                    self.assertEqual(visited, set(phases))
                    route = [graph["start"]]
                    for edge in edges:
                        if edge["event"] == "advance_if_phase_requirements_met":
                            self.assertEqual(edge["source"], route[-1])
                            route.append(edge["target"])
                    self.assertEqual(len(route), len(set(route)))
                    self.assertEqual([p for p in route if p in required], list(required))
                    for phase in route[:-1]:
                        hold = "hold/" + phase
                        self.assertEqual([e["target"] for e in edges if e["source"] == phase
                                          and e["event"] == "abort_requested"], [hold])
                        self.assertEqual([(e["target"], e["event"]) for e in edges
                                          if e["source"] == hold],
                                         [(phase, "human_review_and_confirmed_safe_reentry")])
                    self.assertFalse(any(e["source"] == graph["goal"] for e in edges))
                    self.assertEqual("transfer_to_daily" in route, architecture == "A")
                    self.assertEqual("transfer_to_commode" in route,
                                     architecture == "A" and start == "from_daily")
                    self.assertEqual("secure_dock" in route, architecture == "B")
                    self.assertEqual("prepare_collection" in route, architecture == "C")
