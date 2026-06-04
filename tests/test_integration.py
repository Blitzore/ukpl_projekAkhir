import unittest
import os
import sys

# Ensure UKPL directory is in Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app, init_app
import database

class TestShopSphereIntegration(unittest.TestCase):
    """
    Integration Testing Suite for ShopSphere.
    Verifies interaction between Frontend Routes, SQLite DB, Session, and Discount logic.
    """

    def setUp(self):
        self.app = app.test_client()
        self.app_context = app.app_context()
        self.app_context.push()
        init_app()
        database.clear_comments()
        # Ensure a clean database state for registration testing
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM users WHERE username = 'integrator'")
        conn.commit()
        conn.close()

    def tearDown(self):
        self.app_context.pop()

    def test_full_integration_flow(self):
        # 1. Register a new user
        response = self.app.post('/register', data={
            'username': 'integrator',
            'password': 'safePassword123'
        }, follow_redirects=True)
        # Registration success message in Indonesian
        self.assertIn(b"Registration successful", response.data)

        # Verify user exists in SQLite
        conn = database.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = 'integrator'")
        user_row = cursor.fetchone()
        conn.close()
        self.assertIsNotNone(user_row)
        self.assertEqual(user_row['username'], 'integrator')

        # 2. Login as the newly created user
        response = self.app.post('/login', data={
            'username': 'integrator',
            'password': 'safePassword123'
        }, follow_redirects=True)
        # Check welcome text (Indonesian)
        self.assertIn(b'integrator', response.data)
        self.assertIn(b'Selamat datang kembali', response.data)

        # 3. Calculate Discount (Belanja = 1500000, Member Tier = 2 (Gold) -> GOLD_HIGH)
        response = self.app.post('/calculate', data={
            'belanja': '1500000',
            'member_tier': '2'
        }, follow_redirects=True)
        self.assertIn(b'1500000', response.data)
        self.assertIn(b'GOLD_HIGH', response.data)
        self.assertIn(b'Harga yang Dibayar', response.data)
        # Gold 20% off: 1500000 - 300000 = 1,200,000
        self.assertIn(b'1,200,000', response.data)

        # 4. Post a comment on the Discussion Board
        response = self.app.post('/comment', data={
            'content': 'Integrasi sistem berjalan dengan sempurna!'
        }, follow_redirects=True)
        self.assertIn('Integrasi sistem berjalan dengan sempurna!'.encode('utf-8'), response.data)

        # Verify comment is stored in SQLite
        comments = database.get_comments()
        self.assertTrue(len(comments) > 0)
        self.assertEqual(comments[0]['username'], 'integrator')
        self.assertEqual(comments[0]['content'], 'Integrasi sistem berjalan dengan sempurna!')

        # 5. Download the product catalog (existing file in materials folder)
        response = self.app.get('/download?file=product_catalog.txt')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'ShopSphere', response.data)

        # 6. Logout and confirm return to login page
        response = self.app.get('/logout', follow_redirects=True)
        self.assertIn(b'Masuk Akun', response.data)
        self.assertNotIn(b'Selamat datang kembali, integrator', response.data)

if __name__ == '__main__':
    unittest.main()
