"""
routes/api.py
JSON API endpoints used by the frontend via fetch/AJAX.
All responses return JSON for easy consumption.
"""

from flask import Blueprint, request, jsonify, session
from database.db import get_db
from datetime import datetime
import random
import string
import uuid

api_bp = Blueprint('api', __name__)


def get_user_id():
    return session.get('user_id')


def calc_est_time(base_prep_time):
    """
    Smart time calculation:
    Base prep time + (active orders * 2 minutes buffer)
    """
    conn = get_db()
    active = conn.execute(
        "SELECT COUNT(*) FROM orders WHERE status IN ('Pending','Preparing')"
    ).fetchone()[0]
    conn.close()
    return base_prep_time + (active * 2)


def gen_token():
    """Generate unique order token like CAN-A3F2."""
    return 'CAN-' + ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))


# ── CART APIs ────────────────────────────────────────────────────────────────

@api_bp.route('/cart/add', methods=['POST'])
def cart_add():
    """Add item to cart or increment quantity if already present."""
    if not get_user_id():
        return jsonify({'success': False, 'message': 'Not logged in'}), 401

    data = request.get_json()
    food_id = data.get('food_id')
    conn = get_db()

    # Check if item already in cart
    existing = conn.execute(
        'SELECT id, quantity FROM cart WHERE user_id=? AND food_id=?',
        (get_user_id(), food_id)
    ).fetchone()

    if existing:
        conn.execute(
            'UPDATE cart SET quantity=? WHERE id=?',
            (existing['quantity'] + 1, existing['id'])
        )
    else:
        conn.execute(
            'INSERT INTO cart (user_id, food_id, quantity) VALUES (?,?,1)',
            (get_user_id(), food_id)
        )

    conn.commit()
    count = conn.execute(
        'SELECT SUM(quantity) FROM cart WHERE user_id=?', (get_user_id(),)
    ).fetchone()[0] or 0
    conn.close()
    return jsonify({'success': True, 'cart_count': count})


@api_bp.route('/cart/update', methods=['POST'])
def cart_update():
    """Update quantity of cart item."""
    if not get_user_id():
        return jsonify({'success': False}), 401

    data = request.get_json()
    cart_id = data.get('cart_id')
    quantity = data.get('quantity', 1)
    conn = get_db()

    if quantity <= 0:
        conn.execute('DELETE FROM cart WHERE id=? AND user_id=?', (cart_id, get_user_id()))
    else:
        conn.execute('UPDATE cart SET quantity=? WHERE id=? AND user_id=?',
                     (quantity, cart_id, get_user_id()))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@api_bp.route('/cart/remove', methods=['POST'])
def cart_remove():
    """Remove an item from cart."""
    if not get_user_id():
        return jsonify({'success': False}), 401

    data = request.get_json()
    cart_id = data.get('cart_id')
    conn = get_db()
    conn.execute('DELETE FROM cart WHERE id=? AND user_id=?', (cart_id, get_user_id()))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@api_bp.route('/cart/count')
def cart_count():
    if not get_user_id():
        return jsonify({'count': 0})
    conn = get_db()
    count = conn.execute(
        'SELECT SUM(quantity) FROM cart WHERE user_id=?', (get_user_id(),)
    ).fetchone()[0] or 0
    conn.close()
    return jsonify({'count': count})


# ── ORDER APIs ───────────────────────────────────────────────────────────────

@api_bp.route('/order/place', methods=['POST'])
def place_order():
    """
    Place order from cart:
    1. Calculate total & estimated time
    2. Create order record
    3. Create order items
    4. Clear cart
    5. Return token number
    """
    if not get_user_id():
        return jsonify({'success': False, 'message': 'Not logged in'}), 401

    conn = get_db()
    cart_items = conn.execute('''
        SELECT c.id, c.quantity, f.price, f.prep_time, f.id as food_id, f.name
        FROM cart c JOIN food_items f ON c.food_id = f.id
        WHERE c.user_id = ?
    ''', (get_user_id(),)).fetchall()

    if not cart_items:
        conn.close()
        return jsonify({'success': False, 'message': 'Cart is empty'})

    total = sum(i['price'] * i['quantity'] for i in cart_items)
    max_prep = max(i['prep_time'] for i in cart_items)
    est_time = calc_est_time(max_prep)

    # Generate unique token
    token = gen_token()
    while conn.execute('SELECT id FROM orders WHERE token_no=?', (token,)).fetchone():
        token = gen_token()

    # Insert order
    cursor = conn.execute('''
        INSERT INTO orders (user_id, token_no, total_amount, estimated_time)
        VALUES (?, ?, ?, ?)
    ''', (get_user_id(), token, total, est_time))
    order_id = cursor.lastrowid

    # Insert order items & update order count
    for item in cart_items:
        conn.execute('''
            INSERT INTO order_items (order_id, food_id, quantity, price)
            VALUES (?, ?, ?, ?)
        ''', (order_id, item['food_id'], item['quantity'], item['price']))
        conn.execute(
            'UPDATE food_items SET order_count = order_count + ? WHERE id = ?',
            (item['quantity'], item['food_id'])
        )

    # Clear cart
    conn.execute('DELETE FROM cart WHERE user_id=?', (get_user_id(),))
    conn.commit()
    conn.close()

    return jsonify({
        'success': True,
        'token': token,
        'order_id': order_id,
        'total': total,
        'est_time': est_time
    })


@api_bp.route('/payment/simulate', methods=['POST'])
def simulate_payment():
    """
    Simulated payment processing for demo.
    In production, integrate Razorpay / Stripe here.
    """
    if not get_user_id():
        return jsonify({'success': False}), 401

    data = request.get_json()
    order_id = data.get('order_id')
    amount = data.get('amount')
    method = data.get('method', 'UPI')

    # Generate fake transaction ID
    txn_id = 'TXN' + uuid.uuid4().hex[:10].upper()

    conn = get_db()
    conn.execute('''
        INSERT INTO payments (order_id, user_id, amount, method, transaction_id)
        VALUES (?, ?, ?, ?, ?)
    ''', (order_id, get_user_id(), amount, method, txn_id))
    conn.execute('UPDATE orders SET payment_id=? WHERE id=?', (txn_id, order_id))
    conn.commit()
    conn.close()

    return jsonify({'success': True, 'transaction_id': txn_id})


# ── QUEUE STATUS API ─────────────────────────────────────────────────────────

@api_bp.route('/queue/<token>')
def queue_status(token):
    """
    Real-time queue status. Called by frontend every 5 seconds.
    Returns current position, pending count, estimated pickup time.
    """
    conn = get_db()
    order = conn.execute(
        'SELECT * FROM orders WHERE token_no=?', (token,)
    ).fetchone()

    if not order:
        conn.close()
        return jsonify({'success': False})

    # Queue position = orders before this one with same/earlier status
    position = conn.execute('''
        SELECT COUNT(*) FROM orders
        WHERE status IN ('Pending','Preparing')
        AND id <= ?
    ''', (order['id'],)).fetchone()[0]

    pending_count = conn.execute(
        "SELECT COUNT(*) FROM orders WHERE status='Pending'"
    ).fetchone()[0]

    conn.close()

    return jsonify({
        'success': True,
        'status': order['status'],
        'position': position,
        'pending_count': pending_count,
        'estimated_time': order['estimated_time'],
        'token': token
    })


# ── ADMIN APIs ───────────────────────────────────────────────────────────────

@api_bp.route('/admin/order/status', methods=['POST'])
def update_order_status():
    """Admin updates order status (Pending → Preparing → Ready → Completed)."""
    if not session.get('is_admin'):
        return jsonify({'success': False}), 403

    data = request.get_json()
    order_id = data.get('order_id')
    status = data.get('status')

    allowed = ['Pending', 'Preparing', 'Ready', 'Completed', 'Cancelled']
    if status not in allowed:
        return jsonify({'success': False, 'message': 'Invalid status'})

    conn = get_db()
    conn.execute(
        'UPDATE orders SET status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?',
        (status, order_id)
    )
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@api_bp.route('/admin/food/add', methods=['POST'])
def food_add():
    """Admin adds a new food item."""
    if not session.get('is_admin'):
        return jsonify({'success': False}), 403

    data = request.get_json()
    conn = get_db()
    conn.execute('''
        INSERT INTO food_items (name, description, price, category, image_url, prep_time)
        VALUES (?,?,?,?,?,?)
    ''', (data['name'], data.get('description', ''), float(data['price']),
          data.get('category', 'Main Course'), data.get('image_url', ''),
          int(data.get('prep_time', 10))))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@api_bp.route('/admin/food/edit', methods=['POST'])
def food_edit():
    """Admin edits an existing food item."""
    if not session.get('is_admin'):
        return jsonify({'success': False}), 403

    data = request.get_json()
    conn = get_db()
    conn.execute('''
        UPDATE food_items SET name=?, description=?, price=?, category=?,
        image_url=?, prep_time=?, is_available=? WHERE id=?
    ''', (data['name'], data.get('description', ''), float(data['price']),
          data.get('category', 'Main Course'), data.get('image_url', ''),
          int(data.get('prep_time', 10)), int(data.get('is_available', 1)),
          data['id']))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@api_bp.route('/admin/food/delete', methods=['POST'])
def food_delete():
    """Admin deletes a food item."""
    if not session.get('is_admin'):
        return jsonify({'success': False}), 403

    data = request.get_json()
    conn = get_db()
    conn.execute('DELETE FROM food_items WHERE id=?', (data['id'],))
    conn.commit()
    conn.close()
    return jsonify({'success': True})


@api_bp.route('/admin/orders/live')
def live_orders():
    """Return live pending/preparing orders for admin dashboard polling."""
    if not session.get('is_admin'):
        return jsonify({'success': False}), 403

    conn = get_db()
    orders = conn.execute('''
        SELECT o.id, o.token_no, o.status, o.total_amount, o.created_at,
               u.name as student_name, u.roll_no
        FROM orders o JOIN users u ON o.user_id = u.id
        WHERE o.status IN ('Pending','Preparing','Ready')
        ORDER BY o.created_at ASC
    ''').fetchall()
    conn.close()

    return jsonify([dict(o) for o in orders])
