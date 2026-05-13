"""
database/db.py
Handles SQLite database setup, table creation, and sample data seeding.
"""

import sqlite3
import os
import hashlib
from datetime import datetime

# Path to the SQLite database file
DB_PATH = os.path.join(os.path.dirname(__file__), 'canteen.db')


def get_db():
    """Connect to the SQLite database and return connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dicts
    conn.execute("PRAGMA journal_mode=WAL")  # Better concurrent access
    return conn


def hash_password(password):
    """Simple SHA-256 password hashing."""
    return hashlib.sha256(password.encode()).hexdigest()


def init_db():
    """Create all tables and seed sample data if DB doesn't exist."""
    conn = get_db()
    cursor = conn.cursor()

    # ── USERS TABLE ──────────────────────────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            email       TEXT UNIQUE NOT NULL,
            password    TEXT NOT NULL,
            roll_no     TEXT,
            is_admin    INTEGER DEFAULT 0,
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # ── FOOD ITEMS TABLE ─────────────────────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS food_items (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            name            TEXT NOT NULL,
            description     TEXT,
            price           REAL NOT NULL,
            category        TEXT DEFAULT 'Main Course',
            image_url       TEXT,
            prep_time       INTEGER DEFAULT 10,
            is_available    INTEGER DEFAULT 1,
            order_count     INTEGER DEFAULT 0,
            created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # ── ORDERS TABLE ─────────────────────────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            token_no        TEXT NOT NULL UNIQUE,
            status          TEXT DEFAULT 'Pending',
            total_amount    REAL NOT NULL,
            estimated_time  INTEGER DEFAULT 15,
            payment_id      TEXT,
            created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
            updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    # ── ORDER ITEMS TABLE ────────────────────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id    INTEGER NOT NULL,
            food_id     INTEGER NOT NULL,
            quantity    INTEGER NOT NULL,
            price       REAL NOT NULL,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (food_id) REFERENCES food_items(id)
        )
    ''')

    # ── CART TABLE ───────────────────────────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cart (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            food_id     INTEGER NOT NULL,
            quantity    INTEGER DEFAULT 1,
            added_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (food_id) REFERENCES food_items(id)
        )
    ''')

    # ── PAYMENTS TABLE ───────────────────────────────────────────────────────
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS payments (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id        INTEGER NOT NULL,
            user_id         INTEGER NOT NULL,
            amount          REAL NOT NULL,
            method          TEXT DEFAULT 'UPI',
            status          TEXT DEFAULT 'Success',
            transaction_id  TEXT NOT NULL,
            paid_at         DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    conn.commit()

    # Seed admin account if not exists
    cursor.execute("SELECT id FROM users WHERE email='admin@canteen.com'")
    if not cursor.fetchone():
        cursor.execute('''
            INSERT INTO users (name, email, password, is_admin)
            VALUES (?, ?, ?, 1)
        ''', ('Canteen Admin', 'admin@canteen.com', hash_password('admin123')))

    # Seed sample food items if empty
    cursor.execute("SELECT COUNT(*) FROM food_items")
    if cursor.fetchone()[0] == 0:
        _seed_food_items(cursor)

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")


def _seed_food_items(cursor):
    """Insert sample food items for demo."""
    items = [
        # (name, description, price, category, image_url, prep_time)
        ('Veg Biryani', 'Fragrant basmati rice with fresh vegetables and aromatic spices', 60, 'Main Course',
         'https://images.unsplash.com/photo-1563379091339-03246963d96c?w=400&q=80', 15),
        ('Chicken Biryani', 'Classic Hyderabadi-style chicken biryani with raita', 90, 'Main Course',
         'https://images.unsplash.com/photo-1589302168068-964664d93dc0?w=400&q=80', 20),
        ('Masala Dosa', 'Crispy golden dosa with spiced potato filling and chutneys', 45, 'Breakfast',
         'https://images.unsplash.com/photo-1630383249896-424e482df921?w=400&q=80', 10),
        ('Paneer Butter Masala', 'Rich and creamy paneer in buttery tomato gravy', 80, 'Main Course',
         'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400&q=80', 15),
        ('Samosa (2 pcs)', 'Crispy samosas stuffed with spiced potatoes and peas', 20, 'Snacks',
         'https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&q=80', 5),
        ('Cold Coffee', 'Chilled blended coffee with milk and ice cream', 40, 'Beverages',
         'https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=400&q=80', 5),
        ('Veg Sandwich', 'Toasted sandwich with fresh veggies, cheese and mint chutney', 35, 'Snacks',
         'https://images.unsplash.com/photo-1528735602780-2552fd46c7af?w=400&q=80', 7),
        ('Mango Lassi', 'Thick creamy mango yogurt drink', 30, 'Beverages',
         'https://images.unsplash.com/photo-1553361371-9b22f78e8b1d?w=400&q=80', 5),
        ('Idli Sambar (3 pcs)', 'Steamed rice idlis with hot sambar and coconut chutney', 35, 'Breakfast',
         'https://images.unsplash.com/photo-1589301760014-d929f3979dbc?w=400&q=80', 8),
        ('Chole Bhature', 'Fluffy bhature served with spicy chickpea curry', 55, 'Main Course',
         'https://images.unsplash.com/photo-1626132647523-66c22e07c2d1?w=400&q=80', 12),
        ('Veg Pulao', 'Light and flavorful rice cooked with seasonal vegetables', 50, 'Main Course',
         'https://images.unsplash.com/photo-1645177628172-a94c1f96ddf5?w=400&q=80', 10),
        ('Chai', 'Piping hot Indian spiced tea', 10, 'Beverages',
         'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=400&q=80', 3),
    ]
    cursor.executemany('''
        INSERT INTO food_items (name, description, price, category, image_url, prep_time, order_count)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', [(i[0], i[1], i[2], i[3], i[4], i[5], 0) for i in items])
