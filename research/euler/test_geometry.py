from fractions import Fraction as F
from itertools import product
import unittest
from geometry import contact, evaluate_case, gap, numerator, results, value


class GeometryTests(unittest.TestCase):
    def test_tangency_and_endpoint(self):
        self.assertIsNotNone(contact([F(1,4), -1, 1], F(0), F(1)))
        self.assertIsNotNone(contact([1, -1], F(0), F(1)))
        self.assertIsNone(contact([F(1,4), -1, F(5,4)], F(0), F(1)))
        self.assertIsNone(contact([1], F(0), F(1)))
        self.assertIsNotNone(contact([], F(0), F(0)))
        proof = contact([F(1,9), F(-2,3), 1], F(0), F(1))
        self.assertEqual(proof["distinct_roots"], 1)
        lo, hi = map(F, proof["root_interval"])
        self.assertLess(lo, F(1,3))
        self.assertGreater(hi, F(1,3))

    def test_projection_matches_rectangle_corners(self):
        for b,d,h,e,u in product((F(-1,8), F(0), F(1,8)),
                                 (F(-1,8), F(1,8)), (F(0), F(1,16)),
                                 (F(0), F(1,32)), (F(0), F(1,4), F(1), F(3,2), F(2))):
            t = 4*h*u*(1-u) if u <= 1 else h*(u-1)
            cos, sin = (1-t*t)/(1+t*t), 2*t/(1+t*t)
            xs = [b+d*u + x*cos-y*sin for x,y in product((-1,1), (-2,2))]
            expected = F(5,4)-e-max(map(abs, xs))
            self.assertEqual(gap(b,d,h,e,u), expected)
            self.assertEqual(min(value(numerator(b,d,h,e,s,u <= 1), u) for s in (-1,1)),
                             expected*(1+t*t))

    def test_counts_and_dense_samples(self):
        data = results()
        self.assertEqual(data["cases"], 162)
        self.assertEqual(data["counts"]["false_refusal"], 0)
        self.assertEqual(data["counts"]["unresolved"], 0)
        for b,d,h,L,e in product((F(-1,8), F(0), F(1,8)), (F(-1,8), F(0), F(1,8)),
                                  (F(0), F(1,32), F(1,16)), (F(0), F(1,2), F(1)),
                                  (F(0), F(1,32))):
            outcome, _ = evaluate_case(b,d,h,L,e)
            if outcome == "completion":
                self.assertTrue(all(gap(b,d,h,e,F(i,64)) > 0 for i in range(65)))
                self.assertTrue(all(gap(b,d,h,e,1+L*F(i,64)) > 0 for i in range(65)))


class RecoveryTests(unittest.TestCase):
    def test_availability_separate_from_reset(self):
        from recovery import ROUTES, trace
        for route in ROUTES:
            self.assertFalse(trace(route, False, True)["restored_seating"])
            self.assertTrue(trace(route, True, True)["completed_reset"])
            self.assertFalse(trace(route, True, False)["completed_reset"])
            self.assertEqual(trace(route, True, False)["restored_seating"], route != "C")
            self.assertFalse(trace(route, True, True)["physical_recovery_verified"])
        for route in ("A_daily", "A_commode"):
            self.assertIn("return_transfer", trace(route, True, True)["path"])
