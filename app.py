from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'budget_tracker_secret_2026'
DATABASE = 'budget.db'

def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (username TEXT PRIMARY KEY, password TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS income 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, amount REAL, category TEXT, date TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS expenses 
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, amount REAL, category TEXT, date TEXT)''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()
        
        if user:
            session['user'] = username
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error="Invalid username or password")
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = sqlite3.connect(DATABASE)
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            conn.close()
            return render_template('signup.html', error="Username already exists")
    
    return render_template('signup.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    
    username = session['user']
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    
    # Get totals
    c.execute("SELECT SUM(amount) FROM income WHERE username=?", (username,))
    total_income = c.fetchone()[0] or 0
    
    c.execute("SELECT SUM(amount) FROM expenses WHERE username=?", (username,))
    total_expenses = c.fetchone()[0] or 0
    
    balance = total_income - total_expenses
    
    # Get income list (last 5)
    c.execute("SELECT amount, category, date FROM income WHERE username=? ORDER BY date DESC LIMIT 5", (username,))
    income_list = [{'amount': row[0], 'category': row[1], 'date': row[2]} for row in c.fetchall()]
    
    # Get expense list (last 5)
    c.execute("SELECT amount, category, date FROM expenses WHERE username=? ORDER BY date DESC LIMIT 5", (username,))
    expense_list = [{'amount': row[0], 'category': row[1], 'date': row[2]} for row in c.fetchall()]
    
    # Expense categories for pie chart
    c.execute("SELECT category, SUM(amount) FROM expenses WHERE username=? GROUP BY category", (username,))
    expense_categories = dict(c.fetchall())
    
    conn.close()
    
    return render_template('dashboard.html', 
                         total_income=total_income,
                         total_expenses=total_expenses,
                         balance=balance,
                         income_list=income_list,
                         expense_list=expense_list,
                         expense_categories=expense_categories)

@app.route('/add_income', methods=['POST'])
def add_income():
    if 'user' not in session:
        return jsonify({'error': 'Not logged in'})
    
    username = session['user']
    data = request.json
    amount = float(data['amount'])
    category = data['category']
    date = datetime.now().strftime('%Y-%m-%d %H:%M')
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("INSERT INTO income (username, amount, category, date) VALUES (?, ?, ?, ?)", 
              (username, amount, category, date))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/add_expense', methods=['POST'])
def add_expense():
    if 'user' not in session:
        return jsonify({'error': 'Not logged in'})
    
    username = session['user']
    data = request.json
    amount = float(data['amount'])
    category = data['category']
    date = datetime.now().strftime('%Y-%m-%d %H:%M')
    
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("INSERT INTO expenses (username, amount, category, date) VALUES (?, ?, ?, ?)", 
              (username, amount, category, date))
    conn.commit()
    conn.close()
    return jsonify({'success': True})

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)