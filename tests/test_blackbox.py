import unittest
import os
import sys

# Ensure UKPL directory is in Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from discount import calculate_discount
import database

class TestBlackboxDiscount(unittest.TestCase):
    """
    Blackbox Testing Suite for ShopSphere — Member Discount Calculator.
    Covers Equivalence Class Partitioning (ECP), Boundary Value Analysis (BVA),
    and State Transition Testing on the login lockout mechanism.
    """

    # --- 1. EQUIVALENCE CLASS PARTITIONING (ECP) ---

    def test_ecp_valid_inputs(self):
        """
        Valid partitions: belanja in [0, 10000000], member_tier in [0, 1, 2]
        """
        self.assertEqual(calculate_discount(1500000, 2), 'GOLD_HIGH')
        self.assertEqual(calculate_discount(500000, 1), 'SILVER_LOW')
        self.assertEqual(calculate_discount(0, 0), 'BRONZE_LOW')

    def test_ecp_invalid_inputs(self):
        """
        Invalid partitions: belanja < 0 or belanja > 10000000, member_tier < 0 or member_tier > 2
        """
        # belanja out of bounds
        self.assertEqual(calculate_discount(-100, 1), 'ERROR')
        self.assertEqual(calculate_discount(10000001, 1), 'ERROR')
        # member_tier out of bounds
        self.assertEqual(calculate_discount(500000, -1), 'ERROR')
        self.assertEqual(calculate_discount(500000, 3), 'ERROR')

    def test_ecp_non_integer_inputs(self):
        """
        Invalid partitions for non-integers in member_tier, or non-numeric belanja
        """
        self.assertEqual(calculate_discount('abc', 2), 'ERROR')
        self.assertEqual(calculate_discount(1500000, 1.5), 'ERROR')
        self.assertEqual(calculate_discount(1500000, 'abc'), 'ERROR')

    def test_ecp_output_classes(self):
        """
        Valid output classes: GOLD_HIGH, GOLD_LOW, SILVER_HIGH, SILVER_LOW, BRONZE_HIGH, BRONZE_LOW, ERROR
        """
        self.assertEqual(calculate_discount(1500000, 2), 'GOLD_HIGH')
        self.assertEqual(calculate_discount(500000, 2), 'GOLD_LOW')
        self.assertEqual(calculate_discount(1500000, 1), 'SILVER_HIGH')
        self.assertEqual(calculate_discount(500000, 1), 'SILVER_LOW')
        self.assertEqual(calculate_discount(1500000, 0), 'BRONZE_HIGH')
        self.assertEqual(calculate_discount(500000, 0), 'BRONZE_LOW')
        self.assertEqual(calculate_discount(-50, 0), 'ERROR')


    # --- 2. BOUNDARY VALUE ANALYSIS (BVA) ---

    def test_bva_belanja_boundaries(self):
        """
        BVA for belanja boundaries (-1, 0, 1, 999999, 1000000, 1000001, 10000000, 10000001) with member_tier = 2 (Gold)
        """
        # Lower boundary
        self.assertEqual(calculate_discount(-1, 2), 'ERROR')
        self.assertEqual(calculate_discount(0, 2), 'GOLD_LOW')
        self.assertEqual(calculate_discount(1, 2), 'GOLD_LOW')
        
        # Mid boundary (Discount activation point: 1,000,000)
        self.assertEqual(calculate_discount(999999, 2), 'GOLD_LOW')
        self.assertEqual(calculate_discount(1000000, 2), 'GOLD_HIGH')
        self.assertEqual(calculate_discount(1000001, 2), 'GOLD_HIGH')
        
        # Upper boundary
        self.assertEqual(calculate_discount(10000000, 2), 'GOLD_HIGH')
        self.assertEqual(calculate_discount(10000001, 2), 'ERROR')

    def test_bva_member_tier_boundaries(self):
        """
        BVA for member_tier boundaries (-1, 0, 1, 2, 3) with belanja = 1500000
        """
        self.assertEqual(calculate_discount(1500000, -1), 'ERROR')
        self.assertEqual(calculate_discount(1500000, 0), 'BRONZE_HIGH')
        self.assertEqual(calculate_discount(1500000, 1), 'SILVER_HIGH')
        self.assertEqual(calculate_discount(1500000, 2), 'GOLD_HIGH')
        self.assertEqual(calculate_discount(1500000, 3), 'ERROR')


class TestStateTransitionLogin(unittest.TestCase):
    """
    State Transition Testing untuk sistem lockout login ShopSphere.
    Menguji semua transisi state yang mungkin:
    Unlocked -> Attempt1 -> Attempt2 -> Locked -> Locked (saat terkunci).

    Setiap test berjalan di atas user baru yang di-setup() dan dibersihkan
    di tearDown() agar tidak terjadi test pollution antar test case.
    """

    def setUp(self):
        """Inisialisasi DB dan buat akun test bersih sebelum setiap test."""
        database.init_db()
        # Hapus user test jika sudah ada (dari run sebelumnya)
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE username = 'test_user'")
        conn.commit()
        conn.close()
        database.register_user('test_user', 'password123')

    def tearDown(self):
        """Bersihkan user test dari DB setelah setiap test selesai."""
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE username = 'test_user'")
        conn.commit()
        conn.close()

    def test_state_transitions(self):
        # 1. State: Unlocked (0 failed attempts)
        is_locked, remaining = database.check_login_lockout('test_user')
        self.assertFalse(is_locked)

        # 2. Transition: Failed Login 1 -> State: Attempt 1
        user, err = database.login_user('test_user', 'wrong_pass')
        self.assertIsNone(user)
        self.assertIn("Percobaan 1/3", err)

        # 3. Transition: Failed Login 2 -> State: Attempt 2
        user, err = database.login_user('test_user', 'wrong_pass')
        self.assertIsNone(user)
        self.assertIn("Percobaan 2/3", err)

        # 4. Transition: Failed Login 3 -> State: Attempt 3 (Account Locked)
        user, err = database.login_user('test_user', 'wrong_pass')
        self.assertIsNone(user)
        self.assertIn("dikunci", err)  # "Terlalu banyak percobaan gagal. Akun dikunci selama 30 detik."

        # Verify state is locked
        is_locked, remaining = database.check_login_lockout('test_user')
        self.assertTrue(is_locked)
        self.assertTrue(remaining > 0)

        # 5. Transition: Correct password when locked -> still rejected
        user, err = database.login_user('test_user', 'password123')
        self.assertIsNone(user)
        self.assertIn("terkunci", err)  # "Akun terkunci. Coba lagi dalam Xs."

if __name__ == '__main__':
    unittest.main()

