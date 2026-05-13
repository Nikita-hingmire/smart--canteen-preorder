"""
Smart Canteen Pre-Ordering System
Main Flask Application Entry Point
"""

from flask import Flask, render_template, redirect, url_for, session
from database.db import init_db
from routes.auth import auth_bp
from routes.student import student_bp
from routes.admin import admin_bp
from routes.api import api_bp
import os

# Initialize Flask app
app = Flask(__name__)

# Secret key for session management (use env var in production)
app.secret_key = os.environ.get('SECRET_KEY', 'canteen_hackathon_secret_2024')

# Register blueprints (separate route files for clean code)
app.register_blueprint(auth_bp, url_prefix='/auth')
app.register_blueprint(student_bp, url_prefix='/student')
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(api_bp, url_prefix='/api')

# Home route - redirect based on login status
@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('is_admin'):
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('student.dashboard'))
    return render_template('landing.html')

# Initialize the database and run the app
if __name__ == '__main__':
    init_db()  # Create tables and seed data on first run
    print("🍽️  Smart Canteen System Running!")
    print("📱 Open: http://localhost:5000")
    print("👨‍🍳 Admin: admin@canteen.com / admin123")
    print("🎓 Student: Create an account via Register")
    app.run(debug=True, port=5000)
