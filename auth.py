"""Login logic."""
from database import get_connection
from security import verify_password


def login(username: str, password: str):
    """Return the user row (dict) if credentials are valid, otherwise None."""
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username.strip(),)).fetchone()
    conn.close()
    if row and verify_password(password, row["password_hash"]):
        return dict(row)
    return None
