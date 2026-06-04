import unittest
import os
import sys

# Ensure UKPL directory is in Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from discount import calculate_discount

class TestWhiteboxDiscount(unittest.TestCase):
    """
    Whitebox Testing Suite for discount.py
    Focuses on statement, branch, and path coverage.
    """

    def test_path_1_invalid_types(self):
        """
        Path 1: Inputs are invalid types (e.g. strings that can't be converted, floats for tier).
        """
        # Non-numeric belanja
        self.assertEqual(calculate_discount('abc', 2), 'ERROR')
        # Float for member_tier
        self.assertEqual(calculate_discount(1500000, 1.5), 'ERROR')
        # String floats for member_tier
        self.assertEqual(calculate_discount(1500000, '2.0'), 'ERROR')
        # Boolean check
        self.assertEqual(calculate_discount(True, 2), 'ERROR')
        self.assertEqual(calculate_discount(1500000, False), 'ERROR')

    def test_path_2_belanja_out_of_bounds(self):
        """
        Path 2: Belanja is out of range [0, 10000000].
        """
        # belanja < 0
        self.assertEqual(calculate_discount(-100, 2), 'ERROR')
        # belanja > 10000000
        self.assertEqual(calculate_discount(10000001, 2), 'ERROR')

    def test_path_3_member_tier_out_of_bounds(self):
        """
        Path 3: Member tier is not in [0, 1, 2].
        """
        self.assertEqual(calculate_discount(500000, -1), 'ERROR')
        self.assertEqual(calculate_discount(500000, 3), 'ERROR')

    def test_path_4_gold_tier(self):
        """
        Path 4: Gold member (tier = 2) logic branches.
        """
        # belanja >= 1,000,000
        self.assertEqual(calculate_discount(1000000, 2), 'GOLD_HIGH')
        self.assertEqual(calculate_discount(2500000, 2), 'GOLD_HIGH')
        # belanja < 1,000,000
        self.assertEqual(calculate_discount(999999, 2), 'GOLD_LOW')
        self.assertEqual(calculate_discount(0, 2), 'GOLD_LOW')

    def test_path_5_silver_tier(self):
        """
        Path 5: Silver member (tier = 1) logic branches.
        """
        # belanja >= 1,000,000
        self.assertEqual(calculate_discount(1000000, 1), 'SILVER_HIGH')
        self.assertEqual(calculate_discount(1500000, 1), 'SILVER_HIGH')
        # belanja < 1,000,000
        self.assertEqual(calculate_discount(500000, 1), 'SILVER_LOW')
        self.assertEqual(calculate_discount(0, 1), 'SILVER_LOW')

    def test_path_6_bronze_tier(self):
        """
        Path 6: Bronze member (tier = 0) logic branches.
        """
        # belanja >= 1,000,000
        self.assertEqual(calculate_discount(1000000, 0), 'BRONZE_HIGH')
        self.assertEqual(calculate_discount(1200000, 0), 'BRONZE_HIGH')
        # belanja < 1,000,000
        self.assertEqual(calculate_discount(800000, 0), 'BRONZE_LOW')
        self.assertEqual(calculate_discount(0, 0), 'BRONZE_LOW')

if __name__ == '__main__':
    unittest.main()
