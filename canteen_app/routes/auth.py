"""
routes/auth.py
Handles user authentication: register, login, logout
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from database.db import get_db, hash_password

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle student and admin login."""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if not email or not password:
            flash('Please fill all fields.', 'error')
            return render_template('login.html')

        conn = get_db()
        user = conn.execute(
            'SELECT * FROM users WHERE email = ? AND password = ?',
            (email, hash_password(password))
        ).fetchone()
        conn.close()

        if user:
            # Store user info in session
            session['user_id'] = user['id']
            session['user_name'] = user['name']
            session['user_email'] = user['email']
            session['is_admin'] = bool(user['is_admin'])

            if user['is_admin']:
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('student.dashboard'))
        else:
            flash('Invalid email or password.', 'error')

    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Handle new student registration."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        roll_no = request.form.get('roll_no', '').strip()

        if not all([name, email, password]):
            flash('Please fill all required fields.', 'error')
            return render_template('register.html')

        conn = get_db()
        try:
            conn.execute(
                'INSERT INTO users (name, email, password, roll_no) VALUES (?, ?, ?, ?)',
                (name, email, hash_password(password), roll_no)
            )
            conn.commit()
            flash('Account created! Please login.', 'success')
            return redirect(url_for('auth.login'))
        except Exception:
            flash('Email already registered.', 'error')
        finally:
            conn.close()

    return render_template('register.html')


@auth_bp.route('/logout')
def logout():
    """Clear session and redirect to landing."""
    session.clear()
    return redirect(url_for('index'))
