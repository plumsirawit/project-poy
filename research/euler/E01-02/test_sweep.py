from fractions import Fraction as F
from itertools import product
import unittest

from sweep import GRID, gap, minima, results
from recovery import ROUTES, explore


class SweepTests(unittest.TestCase):
    def test_rational_vertex_matches_completed_square(self):
        for c, r, a, delay in product(GRID, repeat=4):
            if a == 0 or r >= 4 * a:
                expected = 1 - c - r
            else:
                expected = 1 - c - (r + 4 * a) ** 2 / (16 * a)
            sweep, through_stop = minima(c, r, a, delay)
            self.assertEqual(sweep[0], expected)
            self.assertEqual(through_stop[0], min(expected, 1 - c - r * (1 + delay)))
            for step in range(17):
                self.assertGreaterEqual(gap(c, r, a, F(step, 16)), sweep[0])

    def test_contact_and_stop(self):
        self.assertEqual(minima(F(0), F(0), F(1), F(0))[0], (F(0), F(1, 2)))
        self.assertEqual(minima(F(0), F(1, 2), F(0), F(1))[1], (F(0), F(2)))
        self.assertEqual(minima(F(1, 4), F(0), F(0), F(1))[0], (F(3, 4), F(0)))

    def test_partition(self):
        output = results()
        a, b = output.values()
        self.assertEqual(a["counts"], b["counts"])
        self.assertEqual(sum(a["counts"].values()), 625)
        self.assertEqual(a["counts"]["false_refusal"], 0)
        self.assertGreater(a["counts"]["false_acceptance_sweep"], 0)
        self.assertGreater(a["counts"]["false_acceptance_after_sweep"], 0)


class RecoveryTests(unittest.TestCase):
    def test_availability(self):
        for name in ROUTES:
            self.assertIsNotNone(explore(name, True, True)["completion_path"])
            self.assertIsNone(explore(name, False, True)["completion_path"])
            self.assertEqual(explore(name, False, True)["blocked_paths"][0][-1], "hold")
            self.assertIsNone(explore(name, True, False)["completion_path"])
        self.assertEqual(explore("C", True, False)["blocked_paths"][0][-1], "service_hold")
        for name in ("A_daily", "A_commode"):
            self.assertIn("return_transfer", explore(name, True, True)["completion_path"])
