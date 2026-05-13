"""
routes/admin.py
Admin/canteen staff pages: dashboard, orders management, menu management
"""

from flask import Blueprint, render_template, session, redirect, url_for
from database.db import get_db
from functools import wraps
from datetime import datetime

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    """Decorator: only allow admin users."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin'):
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Admin overview with stats and recent orders."""
    conn = get_db()

    # Summary stats
    today = datetime.now().strftime('%Y-%m-%d')
    stats = {
        'total_orders': conn.execute(
            "SELECT COUNT(*) FROM orders WHERE DATE(created_at)=?", (today,)
        ).fetchone()[0],
        'pending': conn.execute(
            "SELECT COUNT(*) FROM orders WHERE status='Pending'"
        ).fetchone()[0],
        'preparing': conn.execute(
            "SELECT COUNT(*) FROM orders WHERE status='Preparing'"
        ).fetchone()[0],
        'revenue': conn.execute(
            "SELECT COALESCE(SUM(total_amount),0) FROM orders WHERE DATE(created_at)=? AND status!='Cancelled'",
            (today,)
        ).fetchone()[0],
    }

    # Recent 20 orders with student names
    orders = conn.execute('''
        SELECT o.*, u.name as student_name, u.roll_no
        FROM orders o JOIN users u ON o.user_id = u.id
        ORDER BY o.created_at DESC LIMIT 20
    ''').fetchall()

    # Popular items
    popular = conn.execute(
        'SELECT * FROM food_items ORDER BY order_count DESC LIMIT 5'
    ).fetchall()

    conn.close()
    return render_template('admin/dashboard.html', stats=stats, orders=orders, popular=popular)


@admin_bp.route('/menu')
@admin_required
def menu():
    """Admin menu management page."""
    conn = get_db()
    foods = conn.execute('SELECT * FROM food_items ORDER BY category, name').fetchall()
    conn.close()
    return render_template('admin/menu.html', foods=foods)


@admin_bp.route('/orders')
@admin_required
def orders():
    """Full orders list for admin."""
    conn = get_db()
    orders = conn.execute('''
        SELECT o.*, u.name as student_name, u.roll_no
        FROM orders o JOIN users u ON o.user_id = u.id
        ORDER BY o.created_at DESC
    ''').fetchall()

    order_list = []
    for order in orders:
        items = conn.execute('''
            SELECT oi.quantity, f.name, oi.price
            FROM order_items oi JOIN food_items f ON oi.food_id = f.id
            WHERE oi.order_id = ?
        ''', (order['id'],)).fetchall()
        order_list.append({'order': order, 'items': items})

    conn.close()
    return render_template('admin/orders.html', order_list=order_list)
