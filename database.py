import sqlite3
import json
from datetime import datetime
from contextlib import contextmanager
from config import DATABASE_PATH


@contextmanager
def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.execute("PRAGMA journal_mode=WAL")
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS masters (
                user_id       INTEGER PRIMARY KEY,
                username      TEXT,
                name          TEXT NOT NULL,
                location      TEXT NOT NULL,
                phone         TEXT NOT NULL,
                services      TEXT NOT NULL,
                hourly_rate   REAL NOT NULL,
                experience    INTEGER DEFAULT 0,
                description   TEXT DEFAULT '',
                rating        REAL DEFAULT 0.0,
                rating_count  INTEGER DEFAULT 0,
                available     INTEGER DEFAULT 1,
                created_at    TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS customers (
                user_id    INTEGER PRIMARY KEY,
                username   TEXT,
                name       TEXT,
                location   TEXT,
                phone      TEXT,
                created_at TEXT DEFAULT (datetime('now'))
            );

            CREATE TABLE IF NOT EXISTS requests (
                id                INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id       INTEGER NOT NULL,
                service           TEXT NOT NULL,
                service_detail    TEXT DEFAULT '',
                location          TEXT NOT NULL,
                description       TEXT NOT NULL,
                urgency           TEXT DEFAULT 'flexible',
                phone             TEXT NOT NULL,
                status            TEXT DEFAULT 'open',
                assigned_master   INTEGER,
                created_at        TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (customer_id) REFERENCES customers(user_id),
                FOREIGN KEY (assigned_master) REFERENCES masters(user_id)
            );

            CREATE TABLE IF NOT EXISTS reviews (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                request_id  INTEGER NOT NULL UNIQUE,
                customer_id INTEGER NOT NULL,
                master_id   INTEGER NOT NULL,
                rating      INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
                comment     TEXT DEFAULT '',
                created_at  TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (request_id) REFERENCES requests(id),
                FOREIGN KEY (customer_id) REFERENCES customers(user_id),
                FOREIGN KEY (master_id) REFERENCES masters(user_id)
            );

            CREATE TABLE IF NOT EXISTS user_prefs (
                user_id INTEGER PRIMARY KEY,
                lang    TEXT DEFAULT 'ru'
            );

            CREATE INDEX IF NOT EXISTS idx_requests_status
                ON requests(status);
            CREATE INDEX IF NOT EXISTS idx_requests_customer
                ON requests(customer_id);
            CREATE INDEX IF NOT EXISTS idx_requests_master
                ON requests(assigned_master);
            CREATE INDEX IF NOT EXISTS idx_reviews_master
                ON reviews(master_id);
        """)


# --------------- Master operations ---------------

def upsert_master(user_id: int, username: str, name: str, location: str,
                  phone: str, services: list[str], hourly_rate: float,
                  experience: int, description: str):
    services_json = json.dumps(services)
    with get_db() as conn:
        conn.execute("""
            INSERT INTO masters (user_id, username, name, location, phone,
                                 services, hourly_rate, experience, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username=excluded.username, name=excluded.name,
                location=excluded.location, phone=excluded.phone,
                services=excluded.services, hourly_rate=excluded.hourly_rate,
                experience=excluded.experience, description=excluded.description
        """, (user_id, username, name, location, phone, services_json,
              hourly_rate, experience, description))


def get_master(user_id: int) -> dict | None:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM masters WHERE user_id = ?",
                           (user_id,)).fetchone()
        if row:
            d = dict(row)
            d["services"] = json.loads(d["services"])
            return d
    return None


def find_masters(service: str, location: str) -> list[dict]:
    """Find available masters matching a service in the same location."""
    location_lower = location.lower().strip()
    with get_db() as conn:
        rows = conn.execute("""
            SELECT * FROM masters
            WHERE available = 1
            ORDER BY rating DESC, rating_count DESC
        """).fetchall()

    results = []
    for row in rows:
        d = dict(row)
        d["services"] = json.loads(d["services"])
        if d["location"].lower().strip() == location_lower and \
                service.lower() in [s.lower() for s in d["services"]]:
            results.append(d)
    return results


def toggle_availability(user_id: int) -> bool | None:
    with get_db() as conn:
        row = conn.execute("SELECT available FROM masters WHERE user_id = ?",
                           (user_id,)).fetchone()
        if not row:
            return None
        new_status = 0 if row["available"] else 1
        conn.execute("UPDATE masters SET available = ? WHERE user_id = ?",
                     (new_status, user_id))
        return bool(new_status)


def update_master_rating(master_id: int):
    with get_db() as conn:
        row = conn.execute("""
            SELECT AVG(rating) as avg_r, COUNT(*) as cnt
            FROM reviews WHERE master_id = ?
        """, (master_id,)).fetchone()
        if row and row["cnt"] > 0:
            conn.execute("""
                UPDATE masters SET rating = ROUND(?, 1), rating_count = ?
                WHERE user_id = ?
            """, (row["avg_r"], row["cnt"], master_id))


# --------------- Customer operations ---------------

def upsert_customer(user_id: int, username: str, name: str,
                    location: str, phone: str):
    with get_db() as conn:
        conn.execute("""
            INSERT INTO customers (user_id, username, name, location, phone)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                username=excluded.username, name=excluded.name,
                location=excluded.location, phone=excluded.phone
        """, (user_id, username, name, location, phone))


def get_customer(user_id: int) -> dict | None:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM customers WHERE user_id = ?",
                           (user_id,)).fetchone()
        return dict(row) if row else None


# --------------- Request operations ---------------

def create_request(customer_id: int, service: str, service_detail: str,
                   location: str, description: str, urgency: str,
                   phone: str) -> int:
    with get_db() as conn:
        cur = conn.execute("""
            INSERT INTO requests
                (customer_id, service, service_detail, location,
                 description, urgency, phone)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (customer_id, service, service_detail, location,
              description, urgency, phone))
        return cur.lastrowid


def get_request(request_id: int) -> dict | None:
    with get_db() as conn:
        row = conn.execute("SELECT * FROM requests WHERE id = ?",
                           (request_id,)).fetchone()
        return dict(row) if row else None


def get_open_requests_for_master(master: dict) -> list[dict]:
    """Get open requests that match a master's services and location."""
    location_lower = master["location"].lower().strip()
    with get_db() as conn:
        rows = conn.execute("""
            SELECT * FROM requests
            WHERE status = 'open'
            ORDER BY created_at DESC
        """).fetchall()

    results = []
    master_services = [s.lower() for s in master["services"]]
    for row in rows:
        d = dict(row)
        if d["location"].lower().strip() == location_lower and \
                d["service"].lower() in master_services:
            results.append(d)
    return results


def accept_request(request_id: int, master_id: int) -> bool:
    with get_db() as conn:
        row = conn.execute("SELECT status FROM requests WHERE id = ?",
                           (request_id,)).fetchone()
        if not row or row["status"] != "open":
            return False
        conn.execute("""
            UPDATE requests SET status = 'accepted', assigned_master = ?
            WHERE id = ?
        """, (master_id, request_id))
        return True


def reject_master(request_id: int) -> bool:
    """Customer rejected the assigned master — reopen the request."""
    with get_db() as conn:
        row = conn.execute("SELECT status FROM requests WHERE id = ?",
                           (request_id,)).fetchone()
        if not row or row["status"] != "accepted":
            return False
        conn.execute("""
            UPDATE requests SET status = 'open', assigned_master = NULL
            WHERE id = ?
        """, (request_id,))
        return True


def cancel_request(request_id: int, customer_id: int) -> bool:
    """Cancel an open request. Only the customer who created it can cancel."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT status, customer_id FROM requests WHERE id = ?",
            (request_id,),
        ).fetchone()
        if not row or row["status"] != "open" or row["customer_id"] != customer_id:
            return False
        conn.execute(
            "UPDATE requests SET status = 'cancelled' WHERE id = ?",
            (request_id,),
        )
        return True


def complete_request(request_id: int) -> bool:
    with get_db() as conn:
        row = conn.execute("SELECT status FROM requests WHERE id = ?",
                           (request_id,)).fetchone()
        if not row or row["status"] != "accepted":
            return False
        conn.execute("UPDATE requests SET status = 'completed' WHERE id = ?",
                     (request_id,))
        return True


def get_customer_requests(customer_id: int) -> list[dict]:
    with get_db() as conn:
        rows = conn.execute("""
            SELECT r.*, m.name as master_name, m.phone as master_phone,
                   m.rating as master_rating, m.username as master_username,
                   m.user_id as master_user_id
            FROM requests r
            LEFT JOIN masters m ON r.assigned_master = m.user_id
            WHERE r.customer_id = ?
            ORDER BY r.created_at DESC
            LIMIT 10
        """, (customer_id,)).fetchall()
        return [dict(r) for r in rows]


def get_master_accepted_jobs(master_id: int) -> list[dict]:
    with get_db() as conn:
        rows = conn.execute("""
            SELECT r.*, c.name as customer_name
            FROM requests r
            JOIN customers c ON r.customer_id = c.user_id
            WHERE r.assigned_master = ?
            AND r.status IN ('accepted', 'completed')
            ORDER BY r.created_at DESC
            LIMIT 10
        """, (master_id,)).fetchall()
        return [dict(r) for r in rows]


# --------------- Review operations ---------------

def create_review(request_id: int, customer_id: int, master_id: int,
                  rating: int, comment: str):
    with get_db() as conn:
        conn.execute("""
            INSERT INTO reviews (request_id, customer_id, master_id, rating, comment)
            VALUES (?, ?, ?, ?, ?)
        """, (request_id, customer_id, master_id, rating, comment))
    update_master_rating(master_id)


def has_review(request_id: int) -> bool:
    with get_db() as conn:
        row = conn.execute("SELECT 1 FROM reviews WHERE request_id = ?",
                           (request_id,)).fetchone()
        return row is not None


# --------------- User preferences ---------------

def get_user_lang(user_id: int) -> str:
    """Return the stored language code for a user, defaulting to 'ru'."""
    with get_db() as conn:
        row = conn.execute("SELECT lang FROM user_prefs WHERE user_id = ?",
                           (user_id,)).fetchone()
        return row["lang"] if row else "ru"


def set_user_lang(user_id: int, lang: str) -> None:
    with get_db() as conn:
        conn.execute("""
            INSERT INTO user_prefs (user_id, lang) VALUES (?, ?)
            ON CONFLICT(user_id) DO UPDATE SET lang = excluded.lang
        """, (user_id, lang))
