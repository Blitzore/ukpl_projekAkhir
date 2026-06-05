import unittest
import os
import sys

# Ensure UKPL directory is in Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from discount import calculate_discount

class TestWhiteboxDiscount(unittest.TestCase):
    """
    Whitebox Testing Suite untuk discount.py — ShopSphere Member Discount Calculator.
    Menggunakan metode Basis Path Testing (McCabe Cyclomatic Complexity).
    V(G) = 10, sehingga terdapat 10 jalur independen yang dikelompokkan ke dalam 6 test case.
    """

    def test_path_1_boolean_input(self):
        """
        Jalur 1: Salah satu atau kedua input bertipe boolean.
        Guard clause pertama langsung mengembalikan ERROR.
        """
        self.assertEqual(calculate_discount(True, 2), 'ERROR')       # belanja boolean
        self.assertEqual(calculate_discount(1500000, False), 'ERROR')# tier boolean
        self.assertEqual(calculate_discount(True, False), 'ERROR')   # keduanya boolean

    def test_path_2_invalid_type_conversion(self):
        """
        Jalur 2: Input bukan boolean, tapi gagal dikonversi ke numerik/int.
        Guard clause kedua mengembalikan ERROR saat konversi gagal.
        """
        self.assertEqual(calculate_discount('abc', 2), 'ERROR')      # belanja string non-numerik
        self.assertEqual(calculate_discount(1500000, 'abc'), 'ERROR') # tier string non-numerik
        self.assertEqual(calculate_discount(1500000, '2.0'), 'ERROR') # tier string float
        self.assertEqual(calculate_discount(1500000, 1.5), 'ERROR')  # tier float

    def test_path_3_belanja_out_of_bounds(self):
        """
        Jalur 3: Input valid secara tipe, tapi belanja di luar rentang [0, 10.000.000].
        Guard clause ketiga mengembalikan ERROR.
        """
        self.assertEqual(calculate_discount(-100, 2), 'ERROR')       # belanja < 0
        self.assertEqual(calculate_discount(10000001, 2), 'ERROR')   # belanja > 10.000.000

    def test_path_4_member_tier_out_of_bounds(self):
        """
        Jalur 4: Belanja valid, tapi member_tier tidak ada dalam {0, 1, 2}.
        Guard clause keempat mengembalikan ERROR.
        """
        self.assertEqual(calculate_discount(500000, -1), 'ERROR')
        self.assertEqual(calculate_discount(500000, 3), 'ERROR')

    def test_paths_5_6_gold_tier(self):
        """
        Jalur 5: member_tier == 2 (Gold) AND belanja >= 1.000.000 -> GOLD_HIGH.
        Jalur 6: member_tier == 2 (Gold) AND belanja < 1.000.000  -> GOLD_LOW.
        """
        # Jalur 5: Gold, belanja tinggi
        self.assertEqual(calculate_discount(1000000, 2), 'GOLD_HIGH') # tepat batas
        self.assertEqual(calculate_discount(2500000, 2), 'GOLD_HIGH') # di atas batas
        # Jalur 6: Gold, belanja rendah
        self.assertEqual(calculate_discount(999999, 2), 'GOLD_LOW')   # satu di bawah batas
        self.assertEqual(calculate_discount(0, 2), 'GOLD_LOW')        # minimum valid

    def test_paths_7_8_silver_tier(self):
        """
        Jalur 7: member_tier == 1 (Silver) AND belanja >= 1.000.000 -> SILVER_HIGH.
        Jalur 8: member_tier == 1 (Silver) AND belanja < 1.000.000  -> SILVER_LOW.
        """
        # Jalur 7: Silver, belanja tinggi
        self.assertEqual(calculate_discount(1000000, 1), 'SILVER_HIGH')
        self.assertEqual(calculate_discount(1500000, 1), 'SILVER_HIGH')
        # Jalur 8: Silver, belanja rendah
        self.assertEqual(calculate_discount(500000, 1), 'SILVER_LOW')
        self.assertEqual(calculate_discount(0, 1), 'SILVER_LOW')

    def test_paths_9_10_bronze_tier(self):
        """
        Jalur 9:  member_tier == 0 (Bronze) AND belanja >= 1.000.000 -> BRONZE_HIGH.
        Jalur 10: member_tier == 0 (Bronze) AND belanja < 1.000.000  -> BRONZE_LOW.
        """
        # Jalur 9: Bronze, belanja tinggi
        self.assertEqual(calculate_discount(1000000, 0), 'BRONZE_HIGH')
        self.assertEqual(calculate_discount(1200000, 0), 'BRONZE_HIGH')
        # Jalur 10: Bronze, belanja rendah
        self.assertEqual(calculate_discount(800000, 0), 'BRONZE_LOW')
        self.assertEqual(calculate_discount(0, 0), 'BRONZE_LOW')

if __name__ == '__main__':
    unittest.main()
