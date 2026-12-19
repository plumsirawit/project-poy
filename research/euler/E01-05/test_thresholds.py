import unittest
from fractions import Fraction as F
from polynomial import contact
from thresholds import results, walls, witness
from recovery import results as recovery_results


class Tests(unittest.TestCase):
    def test_tangency(self):
        self.assertIsNotNone(contact([F(1, 4), -1, 1], F(0), F(1)))

    def test_discriminating_point(self):
        path = (F(-1, 8), F(0), F(0), F(1, 2))
        self.assertIsNone(witness(walls(*path, F(3, 128), F(0), True)))
        self.assertIsNotNone(witness(walls(*path, F(3, 128), F(1, 2), True)))

    def test_recovery(self):
        self.assertEqual(recovery_results()['suppressed'],
                         {'any_ack': 32, 'current_id': 24, 'confirmed_arrival': 0})
