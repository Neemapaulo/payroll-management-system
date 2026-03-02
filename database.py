# database.py
import sqlite3

DB_NAME = "payroll.db"

# ------------------ INITIAL SETUP ------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    
    # Employees table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT UNIQUE,
            name TEXT,
            dept TEXT,
            type TEXT,
            basic REAL,
            hourly REAL,
            hours REAL,
            allowance REAL,
            deduction REAL,
            net REAL
        )
    ''')
    
    # Users table is created in main.py
    conn.commit()
    conn.close()

init_db()

# ------------------ CRUD OPERATIONS ------------------

def fetch_employees():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM employees")
    rows = cur.fetchall()
    conn.close()
    return rows

def insert_employee(emp_id, name, dept, emp_type, basic, hourly, hours, allowance, deduction, net):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute('''
        INSERT INTO employees (emp_id, name, dept, type, basic, hourly, hours, allowance, deduction, net)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (emp_id, name, dept, emp_type, basic, hourly, hours, allowance, deduction, net))
    conn.commit()
    conn.close()

def update_employee(record_id, emp_id, name, dept, emp_type, basic, hourly, hours, allowance, deduction, net):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute('''
        UPDATE employees
        SET emp_id=?, name=?, dept=?, type=?, basic=?, hourly=?, hours=?, allowance=?, deduction=?, net=?
        WHERE id=?
    ''', (emp_id, name, dept, emp_type, basic, hourly, hours, allowance, deduction, net, record_id))
    conn.commit()
    conn.close()

def delete_employee(record_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM employees WHERE id=?", (record_id,))
    conn.commit()
    conn.close()

# ------------------ SEARCH ------------------
def search_employee(keyword):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    query = "SELECT * FROM employees WHERE emp_id LIKE ? OR name LIKE ? OR dept LIKE ?"
    keyword = f"%{keyword}%"
    cur.execute(query, (keyword, keyword, keyword))
    rows = cur.fetchall()
    conn.close()
    return rows

# ------------------ RESET SYSTEM ------------------
def reset_system():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("DELETE FROM employees")
    conn.commit()
    conn.close()