import sqlite3
import time
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shopsphere.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table with lockout columns
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            failed_attempts INTEGER DEFAULT 0,
            locked_until REAL DEFAULT 0
        )
    ''')
    
    # Create comments table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp REAL NOT NULL
        )
    ''')
    
    # Seed default demo accounts (INSERT OR IGNORE = safe to run every startup)
    cursor.execute("INSERT OR IGNORE INTO users (username, password, failed_attempts, locked_until) VALUES ('admin', 'admin123', 0, 0)")
    cursor.execute("INSERT OR IGNORE INTO users (username, password, failed_attempts, locked_until) VALUES ('customer', 'customer123', 0, 0)")
        
    conn.commit()
    conn.close()

def register_user(username, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, password, failed_attempts, locked_until) VALUES (?, ?, 0, 0)",
            (username, password)
        )
        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        success = False
    finally:
        conn.close()
    return success

def check_login_lockout(username):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT failed_attempts, locked_until FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        failed_attempts = row['failed_attempts']
        locked_until = row['locked_until']
        current_time = time.time()
        
        if locked_until > current_time:
            remaining = int(locked_until - current_time)
            return True, remaining
    return False, 0

def handle_login_success(username):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET failed_attempts = 0, locked_until = 0 WHERE username = ?", (username,))
    conn.commit()
    conn.close()

def handle_login_failure(username):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT failed_attempts FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    
    if row:
        attempts = row['failed_attempts'] + 1
        locked_until = 0
        if attempts >= 3:
            locked_until = time.time() + 30 # lock account for 30 seconds
            
        cursor.execute(
            "UPDATE users SET failed_attempts = ?, locked_until = ? WHERE username = ?",
            (attempts, locked_until, username)
        )
        conn.commit()
        conn.close()
        return attempts
    conn.close()
    return 0

def login_user(username, password):
    """
    Vulnerable login using string formatting. Prone to SQL Injection.
    Still integrates with the lockout state machine.
    """
    is_locked, remaining = check_login_lockout(username)
    if is_locked:
        return None, f"Akun terkunci. Coba lagi dalam {remaining} detik."
        
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Vulnerable query - unsafe string concatenation (SQL Injection target)
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    try:
        cursor.execute(query)
        user = cursor.fetchone()
    except sqlite3.Error as e:
        conn.close()
        return None, f"SQL Error: {str(e)}"
    
    conn.close()
    if user:
        handle_login_success(username)
        return dict(user), None
    else:
        attempts = handle_login_failure(username)
        # If attempts == 0, the username doesn't exist — don't reveal which field is wrong
        if attempts == 0:
            return None, "Username atau password salah."
        if attempts >= 3:
            return None, "Terlalu banyak percobaan gagal. Akun dikunci selama 30 detik."
        return None, f"Username atau password salah. Percobaan {attempts}/3."

def add_comment(username, content):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO comments (username, content, timestamp) VALUES (?, ?, ?)",
        (username, content, time.time())
    )
    conn.commit()
    conn.close()

def get_comments():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM comments ORDER BY timestamp DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(r) for r in rows]

def clear_comments():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM comments")
    conn.commit()
    conn.close()
