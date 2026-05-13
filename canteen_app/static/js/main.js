/**
 * main.js – CanteenOS Global JavaScript
 * Handles: Toast notifications, Dark mode, Clock, Mobile nav
 */

// ── Toast Notifications ──────────────────────────────────────────────────────
/**
 * Show a toast popup message
 * @param {string} message - Text to display
 * @param {string} type    - 'success' | 'error' | 'info'
 * @param {number} duration - Duration in ms (default 3500)
 */
function showToast(message, type = 'info', duration = 3500) {
    const container = document.getElementById('toast-container');
    if (!container) return;

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);

    // Auto remove after duration
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease forwards';
        setTimeout(() => toast.remove(), 300);
    }, duration);
}


// ── Dark Mode ─────────────────────────────────────────────────────────────────
function toggleDark() {
    const isDark = document.body.classList.toggle('dark');
    localStorage.setItem('theme', isDark ? 'dark' : 'light');
    document.getElementById('darkToggle').textContent = isDark ? '☀️' : '🌙';
}

// Apply saved theme on load
(function applyTheme() {
    const saved = localStorage.getItem('theme');
    if (saved === 'dark') {
        document.body.classList.add('dark');
        const btn = document.getElementById('darkToggle');
        if (btn) btn.textContent = '☀️';
    }
})();


// ── Real-Time Clock ───────────────────────────────────────────────────────────
function updateClock() {
    const el = document.getElementById('clock');
    if (!el) return;
    const now = new Date();
    el.textContent = now.toLocaleTimeString('en-IN', {
        hour: '2-digit',
        minute: '2-digit',
        hour12: true
    });
}
updateClock();
setInterval(updateClock, 1000);


// ── Mobile Navigation ─────────────────────────────────────────────────────────
function toggleMobileNav() {
    const nav = document.getElementById('mobile-nav');
    if (nav) nav.classList.toggle('open');
}

// Close mobile nav when clicking outside
document.addEventListener('click', function(e) {
    const nav = document.getElementById('mobile-nav');
    const toggle = document.querySelector('.nav-toggle');
    if (nav && toggle && !nav.contains(e.target) && !toggle.contains(e.target)) {
        nav.classList.remove('open');
    }
});


// ── Scroll-based Navbar Shadow ─────────────────────────────────────────────────
window.addEventListener('scroll', function() {
    const navbar = document.getElementById('navbar');
    if (navbar) {
        navbar.style.boxShadow = window.scrollY > 10
            ? '0 2px 20px rgba(0,0,0,0.1)'
            : 'none';
    }
});


// ── Auto-dismiss Flash Messages ────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', function() {
    const flashes = document.querySelectorAll('.flash');
    flashes.forEach(flash => {
        setTimeout(() => {
            flash.style.transition = 'opacity 0.5s ease';
            flash.style.opacity = '0';
            setTimeout(() => flash.remove(), 500);
        }, 3000);
    });
});
