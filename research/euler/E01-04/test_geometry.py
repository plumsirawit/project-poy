from fractions import Fraction as F
import unittest
from polynomial import contact
from geometry import results, phase, value
from previous_check import results as previous
from recovery import results as recovery

class Tests(unittest.TestCase):
    def test_tangencies(self):
        self.assertIsNotNone(contact([F(1,9),F(-2,3),1],F(0),F(1)))
        self.assertIsNotNone(contact([1,-1],F(0),F(1)))
        self.assertIsNone(contact([F(1,4),-1,F(5,4)],F(0),F(1)))
    def test_counts(self):
        data=results()
        self.assertEqual(data['cases'],324)
        self.assertEqual(data['unresolved'],0)
        self.assertTrue(data['first_missed'])
    def test_prior(self):
        self.assertEqual(previous(),{'accepted_sweep':24,'accepted_clear':69,'refused_sweep':57,'refused_stop':12})
    def test_hold(self):
        for row in recovery().values():
            self.assertTrue(row['alert_delivered'])
            self.assertFalse(row['daily_seating_restored'])
            self.assertFalse(row['reset_complete'])
