"""Intentionally insecure code — a test fixture for exercising the security
vulnerability scanner. Do NOT use any of this in real code.
"""

import hashlib
import os
import pickle
import sqlite3
import subprocess

# Hardcoded credentials (bandit B105 / B106)
DB_PASSWORD = "SuperSecret123!"
API_KEY = "sk_live_hardcoded_api_key_do_not_use"


def get_user(conn: sqlite3.Connection, username: str):
    """SQL injection via string formatting (bandit B608)."""
    cursor = conn.cursor()
    query = "SELECT * FROM users WHERE username = '%s'" % username
    cursor.execute(query)
    return cursor.fetchone()


def run_command(user_input: str):
    """Command injection via shell=True / os.system (bandit B602, B605)."""
    subprocess.call("echo " + user_input, shell=True)
    os.system("ls " + user_input)


def evaluate(expression: str):
    """Arbitrary code execution via eval (bandit B307)."""
    return eval(expression)  # noqa: S307


def load_object(data: bytes):
    """Insecure deserialization (bandit B301)."""
    return pickle.loads(data)


def hash_password(password: str) -> str:
    """Weak hashing algorithm (bandit B324)."""
    return hashlib.md5(password.encode()).hexdigest()


def check_access(user_role: str):
    """Using assert for a security check (bandit B101)."""
    assert user_role == "admin"
    return True
