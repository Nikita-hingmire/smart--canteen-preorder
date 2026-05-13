# 🍽️ CanteenOS – Smart Canteen Pre-Ordering System

> A hackathon-ready full-stack web app that lets students pre-order college canteen meals and skip the queue.

---

## 🚀 Quick Start (3 steps)

```bash
# 1. Install Python dependency
pip install flask

# 2. Run the app (database auto-created on first run)
python app.py

# 3. Open in browser
http://localhost:5000
```

---

## 🔐 Default Credentials

| Role    | Email               | Password   |
|---------|---------------------|------------|
| Admin   | admin@canteen.com   | admin123   |
| Student | Register new account | any        |

---

## 📁 Project Structure

```
canteen_app/
├── app.py                    # Flask app entry point
├── database/
│   ├── db.py                 # DB setup, schema, sample data
│   └── canteen.db            # SQLite DB (auto-created)
├── routes/
│   ├── auth.py               # Login, Register, Logout
│   ├── student.py            # Student pages
│   ├── admin.py              # Admin pages
│   └── api.py                # JSON API endpoints (AJAX)
├── templates/
│   ├── base.html             # Common navbar, layout
│   ├── landing.html          # Home page
│   ├── login.html / register.html
│   ├── student/
│   │   ├── dashboard.html    # Food menu
│   │   ├── cart.html         # Cart + checkout
│   │   ├── queue.html        # Live order tracking
│   │   └── orders.html       # Order history
│   └── admin/
│       ├── dashboard.html    # Admin overview + live orders
│       ├── menu.html         # Menu management
│       └── orders.html       # All orders list
└── static/
    ├── css/main.css          # Complete design system
    └── js/main.js            # Global JS utilities
```

---

## ✨ Features

### 👨‍🎓 Student
- Register/Login with session management
- Browse full food menu with images, prices, prep times
- Search & filter by category
- Add to cart, update quantities, remove items
- Checkout with payment simulation (UPI/Card/Cash)
- Unique token number (e.g. `CAN-A3F7`) for each order
- Live queue tracking with auto-refresh every 5 seconds
- Order history with status tracking
- Digital receipt with transaction ID
- QR code visual at pickup counter

### 👨‍🍳 Admin/Canteen Staff
- Secure admin login
- Live orders queue (auto-refreshes every 6 seconds)
- One-click status updates: Pending → Preparing → Ready → Completed
- Add / Edit / Delete menu items
- Daily stats: orders, revenue, pending count
- Most popular items display
- Rush Hour Alert when > 10 active orders

### 🤖 Smart Features
- Estimated prep time = base time + (active orders × 2 min buffer)
- Rush Hour detection and alerts
- Most Ordered Items section
- Dark mode toggle (persisted in localStorage)
- Real-time clock in bottom corner
- Toast notifications for all key events
- Fully responsive mobile layout

---

## 🗄️ Database Schema

| Table        | Purpose                          |
|-------------|----------------------------------|
| users        | Students and admin accounts      |
| food_items   | Menu items with all details      |
| cart         | Per-user shopping cart           |
| orders       | Placed orders with token + status|
| order_items  | Individual items in each order   |
| payments     | Payment records (simulated)      |

---

## 🛠️ Tech Stack

| Layer     | Technology              |
|-----------|-------------------------|
| Backend   | Python 3 + Flask        |
| Database  | SQLite (via sqlite3)    |
| Frontend  | HTML5, CSS3, Vanilla JS |
| AJAX      | Fetch API               |
| Fonts     | Syne + DM Sans (Google) |

---

## 📡 API Endpoints

| Method | Endpoint                    | Description              |
|--------|-----------------------------|--------------------------|
| POST   | /api/cart/add               | Add item to cart         |
| POST   | /api/cart/update            | Update quantity          |
| POST   | /api/cart/remove            | Remove item              |
| GET    | /api/cart/count             | Get cart count           |
| POST   | /api/order/place            | Place order from cart    |
| POST   | /api/payment/simulate       | Simulate payment         |
| GET    | /api/queue/<token>          | Get live queue status    |
| POST   | /api/admin/order/status     | Update order status      |
| POST   | /api/admin/food/add         | Add food item            |
| POST   | /api/admin/food/edit        | Edit food item           |
| POST   | /api/admin/food/delete      | Delete food item         |
| GET    | /api/admin/orders/live      | Live active orders       |

---

## 🏆 Hackathon Presentation Tips

1. **Start with the problem**: "Students waste 15+ mins queuing at canteen every day"
2. **Demo flow**: Register → Browse → Add to cart → Checkout → Show live token → Admin marks Ready → Queue page updates
3. **Highlight**: The queue auto-refresh is live – open student + admin in two tabs side-by-side
4. **Tech talking points**: SQLite for zero-setup, Flask Blueprints for clean architecture, AJAX for real-time UX without WebSockets

---

*Built for college hackathons. Modify freely!* 🚀
