from flask import Flask, render_template, request
import sqlite3
from datetime import datetime
import requests
from model import predict_attack

app = Flask(__name__)

# 🔐 REAL LOGIN (ADMIN)
REAL_USERNAME = "admin"
REAL_PASSWORD = "1234"

# 🔒 BLOCKED IP STORAGE
blocked_ips = set()

# ---------------- DATABASE LOGGING ----------------
def log_attempt(username, password, ip):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO logs VALUES (?, ?, ?, ?)", 
              (username, password, ip, datetime.now()))
    conn.commit()
    conn.close()

# ---------------- GET ATTEMPTS ----------------
def get_attempts(ip):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM logs WHERE ip=?", (ip,))
    attempts = c.fetchone()[0]
    conn.close()
    return attempts

# ---------------- IP LOCATION ----------------
def get_ip_location(ip):
    try:
        response = requests.get(f"http://ip-api.com/json/{ip}")
        data = response.json()
        country = data.get("country", "Unknown")
        city = data.get("city", "Unknown")
        return f"{country}, {city}"
    except:
        return "Location not found"

# ---------------- LOGIN ROUTE ----------------
@app.route('/', methods=['GET', 'POST'])
def login():
    ip = request.remote_addr

    # 🔒 BLOCKED IP CHECK
    if ip in blocked_ips:
        return render_template('login.html', message="⛔ Your IP is BLOCKED due to suspicious activity!")

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        # ✅ REAL ADMIN LOGIN
        if username == REAL_USERNAME and password == REAL_PASSWORD:
            return render_template('login.html', message="✅ Admin Login Successful!")

        # 🕵️ Honeypot logging
        log_attempt(username, password, ip)

        attempts = get_attempts(ip)
        result = predict_attack(attempts)

        # 🚨 ATTACK DETECTED → BLOCK
        if result == 1:
            blocked_ips.add(ip)
            location = get_ip_location(ip)
            return render_template(
                'login.html',
                message=f"🚨 ATTACK DETECTED! IP: {ip} | Location: {location} | Attempts: {attempts} | ⛔ BLOCKED"
            )

        return render_template(
            'login.html',
            message=f"❌ Invalid credentials (Attempts: {attempts})"
        )

    return render_template('login.html')

# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT * FROM logs")
    logs = c.fetchall()

    c.execute("SELECT COUNT(*) FROM logs")
    total = c.fetchone()[0]

    conn.close()

    return render_template('dashboard.html', logs=logs, total=total)

# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)