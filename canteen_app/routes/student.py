"""
routes/student.py
Student-facing pages: dashboard, menu, cart, orders, queue status
"""

from flask import Blueprint, render_template, session, redirect, url_for
from database.db import get_db
from functools import wraps

student_bp = Blueprint('student', __name__)


def login_required(f):
    """Decorator: redirect to login if not authenticated."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session or session.get('is_admin'):
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated


@student_bp.route('/dashboard')
@login_required
def dashboard():
    """Student home: show menu and featured items."""
    conn = get_db()

    # Get all available food items
    foods = conn.execute(
        'SELECT * FROM food_items WHERE is_available = 1 ORDER BY category, name'
    ).fetchall()

    # Get top 3 most ordered items
    popular = conn.execute(
        'SELECT * FROM food_items WHERE is_available = 1 ORDER BY order_count DESC LIMIT 3'
    ).fetchall()

    # Count active orders for rush hour alert
    active_orders = conn.execute(
        "SELECT COUNT(*) as cnt FROM orders WHERE status IN ('Pending','Preparing')"
    ).fetchone()['cnt']

    # Get cart count for navbar badge
    cart_count = conn.execute(
        'SELECT SUM(quantity) as cnt FROM cart WHERE user_id = ?',
        (session['user_id'],)
    ).fetchone()['cnt'] or 0

    conn.close()

    # Rush hour = more than 10 active orders
    rush_hour = active_orders > 10

    return render_template('student/dashboard.html',
                           foods=foods,
                           popular=popular,
                           rush_hour=rush_hour,
                           active_orders=active_orders,
                           cart_count=cart_count)


@student_bp.route('/cart')
@login_required
def cart():
    """Show student's cart."""
    conn = get_db()
    items = conn.execute('''
        SELECT c.id, c.quantity, f.name, f.price, f.image_url, f.prep_time, f.id as food_id
        FROM cart c JOIN food_items f ON c.food_id = f.id
        WHERE c.user_id = ?
    ''', (session['user_id'],)).fetchall()
    conn.close()

    total = sum(i['price'] * i['quantity'] for i in items)
    return render_template('student/cart.html', items=items, total=total)


@student_bp.route('/orders')
@login_required
def orders():
    """Show student's order history."""
    conn = get_db()
    orders = conn.execute(
        'SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC',
        (session['user_id'],)
    ).fetchall()

    # Build order details
    order_list = []
    for order in orders:
        items = conn.execute('''
            SELECT oi.quantity, oi.price, f.name
            FROM order_items oi JOIN food_items f ON oi.food_id = f.id
            WHERE oi.order_id = ?
        ''', (order['id'],)).fetchall()
        order_list.append({'order': order, 'items': items})

    conn.close()
    return render_template('student/orders.html', order_list=order_list)


@student_bp.route('/queue/<token>')
@login_required
def queue_status(token):
    """Live queue status page for a specific order."""
    conn = get_db()
    order = conn.execute(
        'SELECT * FROM orders WHERE token_no = ? AND user_id = ?',
        (token, session['user_id'])
    ).fetchone()

    if not order:
        conn.close()
        return redirect(url_for('student.orders'))

    items = conn.execute('''
        SELECT oi.quantity, oi.price, f.name
        FROM order_items oi JOIN food_items f ON oi.food_id = f.id
        WHERE oi.order_id = ?
    ''', (order['id'],)).fetchall()

    payment = conn.execute(
        'SELECT * FROM payments WHERE order_id = ?', (order['id'],)
    ).fetchone()

    conn.close()
    return render_template('student/queue.html', order=order, items=items, payment=payment)
