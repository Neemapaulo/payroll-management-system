# main.py
import os
import sqlite3
from tkinter import messagebox, ttk
from datetime import datetime
import customtkinter as ctk
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

# ================== DATABASE FUNCTIONS ==================
def connect():
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    
    # Create employees table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT,
            name TEXT,
            department TEXT,
            emp_type TEXT,
            basic REAL,
            hourly REAL,
            hours REAL,
            allowance REAL,
            deduction REAL,
            net REAL
        )
    ''')
    conn.commit()
    conn.close()

def fetch_employees():
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM employees")
    rows = cur.fetchall()
    conn.close()
    return rows

def insert_employee(emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net):
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute('''
        INSERT INTO employees (emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net))
    conn.commit()
    conn.close()

def update_employee(id, emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net):
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute('''
        UPDATE employees 
        SET emp_id=?, name=?, department=?, emp_type=?, basic=?, hourly=?, hours=?, allowance=?, deduction=?, net=?
        WHERE id=?
    ''', (emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net, id))
    conn.commit()
    conn.close()

def delete_employee(id):
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM employees WHERE id=?", (id,))
    conn.commit()
    conn.close()

def search_employee(search_term):
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM employees WHERE name LIKE ? OR emp_id LIKE ? OR department LIKE ?", 
               (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
    rows = cur.fetchall()
    conn.close()
    return rows

def reset_system():
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM employees")
    conn.commit()
    conn.close()

# ================== SYSTEM SETTINGS ==================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

class ModernPayrollSystem:
    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("Enterprise Payroll System - CAJJONSUDE ENTERPRISE LTD")
        self.window.geometry("1400x800")
        
        # Center window
        self.center_window()
        
        self.current_role = None
        self.selected_employee_id = None
        self.type_var = ctk.StringVar(value="Permanent")
        
        # Create database and tables
        connect()
        
        # Initialize default users
        self.create_default_users()
        
        # Load logo
        self.load_logo()
        
        # Setup login page
        self.setup_login()
        
        # Setup status bar
        self.setup_status_bar()
        
        self.window.mainloop()
    
    def load_logo(self):
        """Load logo from file or create modern text logo"""
        try:
            from PIL import Image
            # Jaribu kupakia logo kubwa
            logo_img = Image.open("logo.png")
            logo_img = logo_img.resize((120, 120))
            self.logo_large = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(120, 120))
            
            # Logo ndogo kwa header
            logo_small = Image.open("logo.png")
            logo_small = logo_small.resize((40, 40))
            self.logo_small = ctk.CTkImage(light_image=logo_small, dark_image=logo_small, size=(40, 40))
            
            self.has_logo = True
        except:
            self.has_logo = False
    
    def center_window(self):
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_status_bar(self):
        """Modern status bar at bottom"""
        self.status_bar = ctk.CTkFrame(self.window, height=30, fg_color="#2C3E50", corner_radius=0)
        self.status_bar.pack(side="bottom", fill="x")
        
        # Database status
        db_frame = ctk.CTkFrame(self.status_bar, fg_color="transparent")
        db_frame.pack(side="left", padx=15)
        ctk.CTkLabel(db_frame, text="●", text_color="#4CAF50", font=ctk.CTkFont(size=14)).pack(side="left", padx=(0,5))
        ctk.CTkLabel(db_frame, text="Database Connected", font=ctk.CTkFont(size=11), text_color="#95A5A6").pack(side="left")
        
        # Time
        self.time_label = ctk.CTkLabel(self.status_bar, text="", font=ctk.CTkFont(size=11), text_color="#95A5A6")
        self.time_label.pack(side="right", padx=15)
        self.update_time()
        
        # Version
        ctk.CTkLabel(self.status_bar, text="v2.0.0", font=ctk.CTkFont(size=11), text_color="#95A5A6").pack(side="right", padx=15)
    
    def update_time(self):
        """Update time on status bar"""
        self.time_label.configure(text=datetime.now().strftime("%H:%M:%S • %d-%m-%Y"))
        self.window.after(1000, self.update_time)
    
    # ---------------- CREATE DEFAULT USERS ----------------
    def create_default_users(self):
        conn = sqlite3.connect("payroll.db")
        cur = conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT,
                role TEXT
            )
        ''')
        
        # Check if users exist
        cur.execute("SELECT COUNT(*) FROM users")
        count = cur.fetchone()[0]
        
        if count == 0:
            # Add default users
            users = [
                ("admin", "admin123", "Admin"),
                ("hr", "hr123", "HR")
            ]
            for u, p, r in users:
                cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (u, p, r))
            print("Default users created")
        
        conn.commit()
        conn.close()
    
    # ---------------- LOGIN PAGE ----------------
    def setup_login(self):
        self.login_frame = ctk.CTkFrame(self.window, fg_color="#1A1A1A")
        self.login_frame.pack(fill="both", expand=True)
        
        container = ctk.CTkFrame(self.login_frame, fg_color="transparent")
        container.place(relx=0.5, rely=0.5, anchor="center")
        
        # ===== LOGO SECTION =====
        logo_container = ctk.CTkFrame(container, fg_color="transparent")
        logo_container.pack(pady=(0, 20))
        
        if self.has_logo:
            logo_label = ctk.CTkLabel(logo_container, image=self.logo_large, text="")
            logo_label.pack()
        else:
            logo_circle = ctk.CTkFrame(logo_container, width=100, height=100, corner_radius=50, fg_color="#4CAF50")
            logo_circle.pack()
            logo_circle.pack_propagate(False)
            ctk.CTkLabel(logo_circle, text="CE", font=ctk.CTkFont(size=40, weight="bold"), text_color="white").pack(expand=True)
        
        ctk.CTkLabel(container, text="CAJJONSUDE", font=ctk.CTkFont(size=32, weight="bold"), text_color="#4CAF50").pack()
        ctk.CTkLabel(container, text="ENTERPRISE LTD", font=ctk.CTkFont(size=18), text_color="gray").pack()
        
        # Login card
        login_card = ctk.CTkFrame(container, corner_radius=15, width=380, height=380, fg_color="#2C3E50")
        login_card.pack()
        login_card.pack_propagate(False)
        
        ctk.CTkLabel(login_card, text="🔐 Secure Login", font=ctk.CTkFont(size=20, weight="bold"), text_color="#4CAF50").pack(pady=(30,20))
        
        # Username
        ctk.CTkLabel(login_card, text="Username", font=ctk.CTkFont(size=12), text_color="gray").pack(anchor="w", padx=40)
        self.username_entry = ctk.CTkEntry(login_card, width=300, height=40, placeholder_text="Enter your username", 
                                          corner_radius=8, border_width=2, border_color="#34495E")
        self.username_entry.pack(pady=(0, 15), padx=40)
        
        # Password
        ctk.CTkLabel(login_card, text="Password", font=ctk.CTkFont(size=12), text_color="gray").pack(anchor="w", padx=40)
        self.password_entry = ctk.CTkEntry(login_card, width=300, height=40, placeholder_text="Enter your password", 
                                          show="•", corner_radius=8, border_width=2, border_color="#34495E")
        self.password_entry.pack(pady=(0, 20), padx=40)
        
        # Login button
        login_btn = ctk.CTkButton(login_card, text="▶  LOGIN", width=300, height=45, 
                                  font=ctk.CTkFont(size=15, weight="bold"),
                                  fg_color="#4CAF50", hover_color="#45a049",
                                  corner_radius=8, command=self.login)
        login_btn.pack(pady=(0, 15), padx=40)
        
        self.password_entry.bind("<Return>", lambda e: self.login())
    
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        conn = sqlite3.connect("payroll.db")
        cur = conn.cursor()
        cur.execute("SELECT role FROM users WHERE username=? AND password=?", (username, password))
        row = cur.fetchone()
        conn.close()
        
        if row:
            self.current_role = row[0]
            self.login_frame.pack_forget()
            self.setup_dashboard()
        else:
            messagebox.showerror("Error", "Invalid Credentials")
    
    # ---------------- DASHBOARD ----------------
    def setup_dashboard(self):
        self.dashboard_frame = ctk.CTkFrame(self.window, fg_color="#1A1A1A")
        self.dashboard_frame.pack(fill="both", expand=True)
        
        # Configure grid
        self.dashboard_frame.grid_columnconfigure(1, weight=1)
        self.dashboard_frame.grid_rowconfigure(0, weight=1)
        
        # Sidebar
        self.setup_sidebar()
        
        # Content frame
        self.content = ctk.CTkFrame(self.dashboard_frame, fg_color="#1A1A1A", corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        
        # Pages
        self.home_page = ctk.CTkFrame(self.content, fg_color="transparent")
        self.employee_page = ctk.CTkFrame(self.content, fg_color="transparent")
        self.users_page = ctk.CTkFrame(self.content, fg_color="transparent")
        
        # Header
        self.setup_header()
        
        self.show_home()
    
    # ---------------- SIDEBAR ----------------
    def setup_sidebar(self):
        self.sidebar = ctk.CTkFrame(self.dashboard_frame, width=280, corner_radius=0, fg_color="#2C3E50")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        
        # Logo section
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent", height=160)
        logo_frame.pack(pady=(30, 20), fill="x")
        logo_frame.pack_propagate(False)
        
        if self.has_logo:
            logo_label = ctk.CTkLabel(logo_frame, image=self.logo_small, text="")
            logo_label.pack(pady=(0, 10))
        else:
            circle_logo = ctk.CTkFrame(logo_frame, width=70, height=70, corner_radius=35, fg_color="#4CAF50")
            circle_logo.pack(pady=(0, 10))
            circle_logo.pack_propagate(False)
            ctk.CTkLabel(circle_logo, text="CE", font=ctk.CTkFont(size=28, weight="bold"), text_color="white").pack(expand=True)
        
        ctk.CTkLabel(logo_frame, text="CAJJONSUDE", font=ctk.CTkFont(size=20, weight="bold"), text_color="#4CAF50").pack()
        ctk.CTkLabel(logo_frame, text="ENTERPRISE LTD", font=ctk.CTkFont(size=11), text_color="#95A5A6").pack()
        
        # User role badge
        role_badge = ctk.CTkFrame(logo_frame, fg_color="#34495E", corner_radius=15, height=25)
        role_badge.pack(pady=(10, 0))
        role_badge.pack_propagate(False)
        ctk.CTkLabel(role_badge, text=f"👤 {self.current_role}", font=ctk.CTkFont(size=12), text_color="#4CAF50").pack(padx=15, pady=2)
        
        # Separator
        separator = ctk.CTkFrame(self.sidebar, height=2, fg_color="#34495E")
        separator.pack(fill="x", padx=20, pady=20)
        
        # Menu items
        menu_items = [
            ("🏠  Home", self.show_home),
            ("👥  Employees", self.show_employees),
            ("⚙️  User Management", self.show_users),
            ("🔄  Reset System", self.reset_system),
            ("🚪  Logout", self.logout)
        ]
        
        for text, cmd in menu_items:
            btn = ctk.CTkButton(self.sidebar, text=text, fg_color="transparent", 
                               hover_color="#34495E", anchor="w", height=45,
                               font=ctk.CTkFont(size=14), command=cmd)
            btn.pack(fill="x", padx=15, pady=2)
        
        # Dark mode toggle
        self.dark_btn = ctk.CTkButton(self.sidebar, text="🌙  Dark Mode", command=self.toggle_dark_mode, 
                                     fg_color="transparent", anchor="w", height=40,
                                     font=ctk.CTkFont(size=13))
        self.dark_btn.pack(side="bottom", pady=20, padx=15, fill="x")
    
    # ---------------- HEADER ----------------
    def setup_header(self):
        header = ctk.CTkFrame(self.content, height=70, fg_color="#2C3E50", corner_radius=0)
        header.pack(fill="x")
        
        # Left side with logo and title
        left_frame = ctk.CTkFrame(header, fg_color="transparent")
        left_frame.pack(side="left", padx=20, pady=15)
        
        if self.has_logo:
            logo_label = ctk.CTkLabel(left_frame, image=self.logo_small, text="")
            logo_label.pack(side="left", padx=(0, 10))
        else:
            ctk.CTkLabel(left_frame, text="🏢", font=ctk.CTkFont(size=30), text_color="#4CAF50").pack(side="left", padx=(0, 10))
        
        self.page_title = ctk.CTkLabel(left_frame, text="Home", font=ctk.CTkFont(size=22, weight="bold"), text_color="white")
        self.page_title.pack(side="left")
        
        # Right side with user info
        right_frame = ctk.CTkFrame(header, fg_color="transparent")
        right_frame.pack(side="right", padx=30, pady=15)
        
        # User avatar
        avatar = ctk.CTkFrame(right_frame, width=35, height=35, corner_radius=17, fg_color="#4CAF50")
        avatar.pack(side="left", padx=(0, 10))
        avatar.pack_propagate(False)
        ctk.CTkLabel(avatar, text="👤", font=ctk.CTkFont(size=18), text_color="white").pack(expand=True)
        
        # User role
        ctk.CTkLabel(right_frame, text=self.current_role, font=ctk.CTkFont(size=12, weight="bold"), 
                    text_color="#4CAF50").pack(side="left")
    
    def toggle_dark_mode(self):
        if ctk.get_appearance_mode() == "Dark":
            ctk.set_appearance_mode("Light")
            self.dark_btn.configure(text="🌑  Dark Mode")
        else:
            ctk.set_appearance_mode("Dark")
            self.dark_btn.configure(text="🌙  Dark Mode")
    
    # ---------------- HOME PAGE ----------------
    def show_home(self):
        self.page_title.configure(text="Home")
        self.clear_content()
        self.home_page.pack(fill="both", expand=True)
        self.update_dashboard()
    
    def update_dashboard(self):
        for widget in self.home_page.winfo_children():
            widget.destroy()
        
        data = fetch_employees()
        total_emp = len(data)
        total_pay = sum(row[10] for row in data) if data else 0
        
        # Welcome banner
        welcome_frame = ctk.CTkFrame(self.home_page, corner_radius=15, fg_color="#2C3E50", height=150)
        welcome_frame.pack(fill="x", padx=30, pady=30)
        welcome_frame.pack_propagate(False)
        
        welcome_inner = ctk.CTkFrame(welcome_frame, fg_color="transparent")
        welcome_inner.pack(expand=True, fill="both", padx=30)
        
        ctk.CTkLabel(welcome_inner, text=f"Welcome back, {self.current_role}!", 
                    font=ctk.CTkFont(size=32, weight="bold"), text_color="#4CAF50").pack(anchor="w")
        ctk.CTkLabel(welcome_inner, text="Here's what's happening with your payroll today.", 
                    font=ctk.CTkFont(size=14), text_color="#95A5A6").pack(anchor="w")
        
        # Stats cards
        stats_frame = ctk.CTkFrame(self.home_page, fg_color="transparent")
        stats_frame.pack(fill="x", padx=30)
        stats_frame.grid_columnconfigure(0, weight=1)
        stats_frame.grid_columnconfigure(1, weight=1)
        
        # Total Employees Card
        emp_card = ctk.CTkFrame(stats_frame, corner_radius=15, fg_color="#2C3E50", height=180)
        emp_card.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        emp_card.grid_propagate(False)
        
        emp_top = ctk.CTkFrame(emp_card, fg_color="transparent")
        emp_top.pack(fill="x", padx=20, pady=(20,10))
        ctk.CTkLabel(emp_top, text="👥", font=ctk.CTkFont(size=40)).pack(side="left")
        ctk.CTkLabel(emp_top, text="Total Employees", font=ctk.CTkFont(size=14), text_color="#95A5A6").pack(side="right")
        
        ctk.CTkLabel(emp_card, text=str(total_emp), font=ctk.CTkFont(size=48, weight="bold"), text_color="#4CAF50").pack(pady=10)
        ctk.CTkLabel(emp_card, text="Active employees", font=ctk.CTkFont(size=11), text_color="#95A5A6").pack()
        
        # Total Payroll Card
        pay_card = ctk.CTkFrame(stats_frame, corner_radius=15, fg_color="#2C3E50", height=180)
        pay_card.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        pay_card.grid_propagate(False)
        
        pay_top = ctk.CTkFrame(pay_card, fg_color="transparent")
        pay_top.pack(fill="x", padx=20, pady=(20,10))
        ctk.CTkLabel(pay_top, text="💰", font=ctk.CTkFont(size=40)).pack(side="left")
        ctk.CTkLabel(pay_top, text="Total Payroll", font=ctk.CTkFont(size=14), text_color="#95A5A6").pack(side="right")
        
        ctk.CTkLabel(pay_card, text=f"TZS {total_pay:,.0f}", font=ctk.CTkFont(size=36, weight="bold"), text_color="#4CAF50").pack(pady=10)
        ctk.CTkLabel(pay_card, text="Monthly payroll", font=ctk.CTkFont(size=11), text_color="#95A5A6").pack()
    
    # ---------------- EMPLOYEE PAGE ----------------
    def show_employees(self):
        self.page_title.configure(text="Employee Management")
        self.clear_content()
        self.employee_page.pack(fill="both", expand=True)
        self.setup_employee_ui()
        self.view_employees()
        self.apply_role_permissions()
    
    def setup_employee_ui(self):
        for widget in self.employee_page.winfo_children():
            widget.destroy()
        
        # Main container
        main_container = ctk.CTkFrame(self.employee_page, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left panel - Form
        form_panel = ctk.CTkFrame(main_container, width=320, corner_radius=15, fg_color="#2C3E50")
        form_panel.pack(side="left", fill="y", padx=(0,20))
        form_panel.pack_propagate(False)
        
        # Form header
        header_frame = ctk.CTkFrame(form_panel, fg_color="transparent", height=50)
        header_frame.pack(fill="x", padx=15, pady=15)
        ctk.CTkLabel(header_frame, text="📝 Employee Details", font=ctk.CTkFont(size=18, weight="bold"), text_color="#4CAF50").pack()
        
        # Scrollable form
        form = ctk.CTkScrollableFrame(form_panel, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=15, pady=(0,15))
        
        # Form fields
        fields = [
            ("🆔 Employee ID:", "emp_id"),
            ("👤 Full Name:", "name"),
            ("🏢 Department:", "dept"),
            ("💰 Basic Salary:", "basic"),
            ("⏱️ Hourly Rate:", "hourly"),
            ("📊 Hours Worked:", "hours"),
            ("➕ Allowance:", "allowance"),
            ("➖ Deduction:", "deduction")
        ]
        
        self.entries = {}
        for label, key in fields:
            ctk.CTkLabel(form, text=label, font=ctk.CTkFont(size=12), text_color="#95A5A6").pack(anchor="w", pady=(10,2))
            entry = ctk.CTkEntry(form, height=38, corner_radius=8, border_width=2, border_color="#34495E")
            entry.pack(fill="x", pady=(0,5))
            self.entries[key] = entry
        
        # Employee Type
        ctk.CTkLabel(form, text="📌 Employee Type:", font=ctk.CTkFont(size=12), text_color="#95A5A6").pack(anchor="w", pady=(10,2))
        type_combo = ctk.CTkComboBox(form, values=["Permanent","Contract"], variable=self.type_var, 
                                     command=self.toggle_fields, height=38, corner_radius=8,
                                     border_width=2, border_color="#34495E")
        type_combo.pack(fill="x", pady=(0,15))
        
        # Buttons
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(fill="x", pady=15)
        
        self.add_btn = ctk.CTkButton(btn_frame, text="➕ Add Employee", command=self.add_employee, 
                                     fg_color="#4CAF50", height=40, corner_radius=8)
        self.add_btn.pack(fill="x", pady=2)
        
        self.load_btn = ctk.CTkButton(btn_frame, text="📂 Load Selected", command=self.load_selected, 
                                      fg_color="#2980b9", height=40, corner_radius=8)
        self.load_btn.pack(fill="x", pady=2)
        
        self.update_btn = ctk.CTkButton(btn_frame, text="💾 Save Update", command=self.save_update, 
                                        fg_color="#f39c12", height=40, corner_radius=8)
        self.update_btn.pack(fill="x", pady=2)
        
        self.delete_btn = ctk.CTkButton(btn_frame, text="🗑️ Delete", command=self.delete_selected, 
                                        fg_color="#c0392b", height=40, corner_radius=8)
        self.delete_btn.pack(fill="x", pady=2)
        
        self.pdf_btn = ctk.CTkButton(btn_frame, text="📄 Generate Payslip", command=self.generate_pdf, 
                                     fg_color="#16a085", height=40, corner_radius=8)
        self.pdf_btn.pack(fill="x", pady=2)
        
        # Right panel - Table
        table_panel = ctk.CTkFrame(main_container, corner_radius=15, fg_color="#2C3E50")
        table_panel.pack(side="right", fill="both", expand=True)
        
        # Search bar
        search_frame = ctk.CTkFrame(table_panel, fg_color="transparent")
        search_frame.pack(fill="x", padx=15, pady=15)
        
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="🔍 Search by name, ID or department...", 
                                         height=38, corner_radius=8, border_width=2, border_color="#34495E")
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0,10))
        
        ctk.CTkButton(search_frame, text="Search", command=self.search, width=100, 
                      height=38, corner_radius=8).pack(side="right")
        
        # Treeview
        tree_frame = ctk.CTkFrame(table_panel)
        tree_frame.pack(fill="both", expand=True, padx=15, pady=(0,15))
        
        columns = ("ID","EmpID","Name","Dept","Type","Basic","Hourly","Hours","Allowance","Deduction","Net")
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2C3E50", foreground="white", 
                       fieldbackground="#2C3E50", rowheight=35, font=('Arial', 10))
        style.configure("Treeview.Heading", background="#34495E", foreground="white", 
                       font=('Arial', 10, 'bold'))
        style.map("Treeview", background=[("selected", "#4CAF50")])
        
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=90)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
    
    def toggle_fields(self, choice=None):
        if self.type_var.get() == "Permanent":
            self.entries['hourly'].configure(state="disabled")
            self.entries['hours'].configure(state="disabled")
            self.entries['basic'].configure(state="normal")
        else:
            self.entries['basic'].configure(state="disabled")
            self.entries['hourly'].configure(state="normal")
            self.entries['hours'].configure(state="normal")
    
    def calculate_net(self):
        emp_type = self.type_var.get()
        basic = float(self.entries['basic'].get() or 0)
        hourly = float(self.entries['hourly'].get() or 0)
        hours = float(self.entries['hours'].get() or 0)
        allowance = float(self.entries['allowance'].get() or 0)
        deduction = float(self.entries['deduction'].get() or 0)
        
        if emp_type == "Permanent":
            gross = basic + allowance
        else:
            gross = (hourly * hours) + allowance
        return gross - deduction
    
    def add_employee(self):
        try:
            emp_id = self.entries['emp_id'].get()
            name = self.entries['name'].get()
            dept = self.entries['dept'].get()
            
            if not emp_id or not name:
                messagebox.showerror("Error", "Employee ID and Name are required")
                return
            
            emp_type = self.type_var.get()
            basic = float(self.entries['basic'].get() or 0)
            hourly = float(self.entries['hourly'].get() or 0)
            hours = float(self.entries['hours'].get() or 0)
            allowance = float(self.entries['allowance'].get() or 0)
            deduction = float(self.entries['deduction'].get() or 0)
            
            net = self.calculate_net()
            
            insert_employee(emp_id, name, dept, emp_type, basic, hourly, hours, allowance, deduction, net)
            
            self.view_employees()
            self.clear_fields()
            messagebox.showinfo("Success", "✅ Employee added successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add employee: {str(e)}")
    
    def view_employees(self, rows=None):
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        data = rows if rows else fetch_employees()
        for row in data:
            self.tree.insert("", "end", values=row)
    
    def clear_fields(self):
        for entry in self.entries.values():
            entry.delete(0, 'end')
    
    def load_selected(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select a record first")
            return
        
        values = self.tree.item(selected, "values")
        
        self.clear_fields()
        
        self.entries['emp_id'].insert(0, values[1])
        self.entries['name'].insert(0, values[2])
        self.entries['dept'].insert(0, values[3])
        self.type_var.set(values[4])
        self.entries['basic'].insert(0, values[5])
        self.entries['hourly'].insert(0, values[6])
        self.entries['hours'].insert(0, values[7])
        self.entries['allowance'].insert(0, values[8])
        self.entries['deduction'].insert(0, values[9])
        
        self.toggle_fields()
    
    def save_update(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select a record to update")
            return
        
        values = self.tree.item(selected, "values")
        record_id = values[0]
        
        try:
            emp_id = self.entries['emp_id'].get()
            name = self.entries['name'].get()
            dept = self.entries['dept'].get()
            emp_type = self.type_var.get()
            basic = float(self.entries['basic'].get() or 0)
            hourly = float(self.entries['hourly'].get() or 0)
            hours = float(self.entries['hours'].get() or 0)
            allowance = float(self.entries['allowance'].get() or 0)
            deduction = float(self.entries['deduction'].get() or 0)
            net = self.calculate_net()
            
            update_employee(record_id, emp_id, name, dept, emp_type, basic, hourly, hours, allowance, deduction, net)
            
            self.view_employees()
            self.clear_fields()
            messagebox.showinfo("Success", "✅ Employee updated successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def delete_selected(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select a record to delete")
            return
        
        if messagebox.askyesno("Confirm", "Delete selected employee?"):
            values = self.tree.item(selected, "values")
            delete_employee(values[0])
            self.view_employees()
            messagebox.showinfo("Success", "✅ Employee deleted!")
    
    def search(self):
        search_term = self.search_entry.get()
        if not search_term:
            self.view_employees()
            return
        
        rows = search_employee(search_term)
        self.view_employees(rows)
    
    # ========== PDF PAYSLIP GENERATION ==========
    def generate_pdf(self):
        """Generate professional PDF payslip with employee summary table"""
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select an employee first")
            return
        
        values = self.tree.item(selected, "values")
        file = f"Payslip_{values[2]}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
        
        try:
            # ===== PDF DOCUMENT SETUP =====
            doc = SimpleDocTemplate(file, pagesize=A4,
                                   rightMargin=40, leftMargin=40,
                                   topMargin=40, bottomMargin=40)
            elements = []
            styles = getSampleStyleSheet()
            
            # ===== CUSTOM STYLES =====
            styles.add(ParagraphStyle(
                name='CompanyName',
                parent=styles['Normal'],
                fontName='Helvetica-Bold',
                fontSize=22,
                textColor=colors.HexColor('#2C3E50'),
                alignment=1,  # Center
                spaceAfter=6
            ))
            
            styles.add(ParagraphStyle(
                name='CompanySub',
                parent=styles['Normal'],
                fontName='Helvetica',
                fontSize=12,
                textColor=colors.HexColor('#7F8C8D'),
                alignment=1,
                spaceAfter=20
            ))
            
            styles.add(ParagraphStyle(
                name='PayslipTitle',
                parent=styles['Normal'],
                fontName='Helvetica-Bold',
                fontSize=18,
                textColor=colors.HexColor('#4CAF50'),
                alignment=1,
                spaceAfter=15,
                backColor=colors.HexColor('#F0F0F0'),
                borderPadding=10,
                borderRadius=5
            ))
            
            styles.add(ParagraphStyle(
                name='SectionHeader',
                parent=styles['Normal'],
                fontName='Helvetica-Bold',
                fontSize=14,
                textColor=colors.HexColor('#4CAF50'),
                spaceBefore=20,
                spaceAfter=10,
                underline=True
            ))
            
            # ===== HEADER SECTION =====
            elements.append(Paragraph("CAJJONSUDE ENTERPRISE LTD", styles['CompanyName']))
            elements.append(Paragraph("Payroll Management System", styles['CompanySub']))
            
            # Decorative line
            elements.append(Paragraph(
                f'<para align="center"><font color="{colors.HexColor("#4CAF50")}">' + 
                '━' * 50 + '</font></para>', 
                styles['Normal']
            ))
            elements.append(Spacer(1, 0.2 * inch))
            
            # Payslip Title
            elements.append(Paragraph("PAYSLIP", styles['PayslipTitle']))
            elements.append(Spacer(1, 0.2 * inch))
            
            # Reference and Date
            ref_data = [
                [f"<b>Payslip #:</b> PSL-{datetime.now().strftime('%Y%m')}-{values[1]}", 
                 f"<b>Date:</b> {datetime.now().strftime('%d %B, %Y')}"]
            ]
            ref_table = Table(ref_data, colWidths=[250, 250])
            ref_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ALIGN', (0, 0), (0, 0), 'LEFT'),
                ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#7F8C8D')),
            ]))
            elements.append(ref_table)
            elements.append(Spacer(1, 0.3 * inch))
            
            # ===== EMPLOYEE SUMMARY TABLE =====
            elements.append(Paragraph("EMPLOYEE SUMMARY", styles['SectionHeader']))
            
            emp_data = [
                ["<b>Employee ID</b>", f"{values[1]}", "<b>Department</b>", f"{values[3]}"],
                ["<b>Full Name</b>", f"{values[2]}", "<b>Employment Type</b>", f"{values[4]}"],
                ["<b>Join Date</b>", "01 Jan 2024", "<b>Bank Name</b>", "CRDB Bank"],
            ]
            
            emp_table = Table(emp_data, colWidths=[100, 150, 100, 150])
            emp_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTNAME', (3, 0), (3, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#4CAF50')),
                ('TEXTCOLOR', (2, 0), (2, -1), colors.HexColor('#4CAF50')),
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F9F9F9')),
                ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            elements.append(emp_table)
            elements.append(Spacer(1, 0.3 * inch))
            
            # ===== SALARY DETAILS =====
            elements.append(Paragraph("SALARY DETAILS", styles['SectionHeader']))
            
            # Parse values
            basic = float(values[5] or 0)
            hourly = float(values[6] or 0)
            hours = float(values[7] or 0)
            allowance = float(values[8] or 0)
            deduction = float(values[9] or 0)
            net = float(values[10] or 0)
            
            # Calculate for contract employees
            if values[4] == "Contract":
                basic = hourly * hours
            
            # Calculate tax and other deductions (example)
            tax = (basic + allowance) * 0.2
            nssf = (basic + allowance) * 0.05
            nhif = (basic + allowance) * 0.03
            other_deductions = deduction - (tax + nssf + nhif) if deduction > (tax + nssf + nhif) else 0
            
            # Earnings Table
            earnings_data = [
                ["<b>EARNINGS</b>", "<b>AMOUNT (TZS)</b>"],
                ["Basic Salary", f"{basic:,.0f}"],
                ["House Allowance", f"{allowance:,.0f}"],
                ["Transport Allowance", "0"],
                ["Meal Allowance", "0"],
                ["", ""],
                ["<b>TOTAL EARNINGS</b>", f"<b>{basic + allowance:,.0f}</b>"],
            ]
            
            # Deductions Table
            deductions_data = [
                ["<b>DEDUCTIONS</b>", "<b>AMOUNT (TZS)</b>"],
                ["PAYE Tax", f"{tax:,.0f}"],
                ["NSSF (5%)", f"{nssf:,.0f}"],
                ["NHIF (3%)", f"{nhif:,.0f}"],
                ["Other Deductions", f"{other_deductions:,.0f}"],
                ["", ""],
                ["<b>TOTAL DEDUCTIONS</b>", f"<b>{tax + nssf + nhif + other_deductions:,.0f}</b>"],
            ]
            
            # Create Earnings Table with styling
            earnings_table = Table(earnings_data, colWidths=[200, 150])
            earnings_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4CAF50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#E8F5E9')),
                ('GRID', (0, 0), (-1, -2), 1, colors.HexColor('#BDC3C7')),
                ('BOX', (0, 0), (-1, -1), 2, colors.HexColor('#4CAF50')),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            # Create Deductions Table with styling
            deductions_table = Table(deductions_data, colWidths=[200, 150])
            deductions_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E74C3C')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#FDEDEC')),
                ('GRID', (0, 0), (-1, -2), 1, colors.HexColor('#BDC3C7')),
                ('BOX', (0, 0), (-1, -1), 2, colors.HexColor('#E74C3C')),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            # Combine tables side by side
            combined = Table([[earnings_table, deductions_table]], colWidths=[300, 300])
            combined.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]))
            elements.append(combined)
            elements.append(Spacer(1, 0.3 * inch))
            
            # ===== NET SALARY SUMMARY =====
            total_earnings = basic + allowance
            total_deductions = tax + nssf + nhif + other_deductions
            
            net_data = [
                ["", "", ""],
                ["<b>GROSS PAY</b>", f"<b>TZS {total_earnings:,.0f}</b>", ""],
                ["<b>TOTAL DEDUCTIONS</b>", f"<b>TZS {total_deductions:,.0f}</b>", ""],
                ["", "", ""],
                ["<b>NET PAY</b>", f"<b>TZS {net:,.0f}</b>", ""],
            ]
            
            net_table = Table(net_data, colWidths=[150, 200, 150])
            net_table.setStyle(TableStyle([
                ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 1), (1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 1), (-1, -1), 14),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
                ('BACKGROUND', (0, 4), (1, 4), colors.HexColor('#4CAF50')),
                ('TEXTCOLOR', (0, 4), (1, 4), colors.white),
                ('LINEBELOW', (0, 3), (-1, 3), 2, colors.HexColor('#4CAF50')),
            ]))
            elements.append(net_table)
            elements.append(Spacer(1, 0.3 * inch))
            
            # ===== PAYMENT INFORMATION =====
            elements.append(Paragraph("PAYMENT INFORMATION", styles['SectionHeader']))
            
            payment_data = [
                ["<b>Payment Method:</b> Bank Transfer", "<b>Bank:</b> CRDB Bank"],
                ["<b>Account Name:</b> " + values[2], "<b>Account #:</b> 0150-XXXXXXX"],
                ["<b>Payment Date:</b> " + datetime.now().strftime('%d %B, %Y'), "<b>Status:</b> <font color='#4CAF50'>✓ PAID</font>"],
            ]
            
            payment_table = Table(payment_data, colWidths=[300, 300])
            payment_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#E8F5E9')),
                ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            elements.append(payment_table)
            elements.append(Spacer(1, 0.3 * inch))
            
            # ===== FOOTER =====
            # Decorative line
            elements.append(Paragraph(
                f'<para align="center"><font color="{colors.HexColor("#BDC3C7")}">' + 
                '─' * 60 + '</font></para>', 
                styles['Normal']
            ))
            elements.append(Spacer(1, 0.1 * inch))
            
            # Notes
            notes = [
                ["This is a computer-generated document. No signature is required."],
                ["For any queries, contact HR Department: hr@cajjonsude.co.tz | Tel: +255 123 456 789"],
                [f"Generated on: {datetime.now().strftime('%d %B %Y at %H:%M')}"]
            ]
            
            notes_table = Table(notes, colWidths=[550])
            notes_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Oblique'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#95A5A6')),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(notes_table)
            
            # ===== BUILD PDF =====
            doc.build(elements)
            
            # Open PDF
            os.startfile(file)
            messagebox.showinfo("Success", 
                f"✅ Professional payslip generated!\n\n"
                f"File: {file}\n"
                f"Employee: {values[2]}\n"
                f"Net Salary: TZS {net:,.0f}"
            )
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {str(e)}")
            import traceback
            traceback.print_exc()
    
    # ========== USER MANAGEMENT KAMILI ==========
    def show_users(self):
        if self.current_role != "Admin":
            messagebox.showwarning("Access Denied", "Only Admin can access User Management")
            return
        
        self.page_title.configure(text="User Management")
        self.clear_content()
        self.users_page.pack(fill="both", expand=True)
        self.setup_users_ui()
        self.view_users()
    
    def setup_users_ui(self):
        """Setup User Management Interface"""
        for widget in self.users_page.winfo_children():
            widget.destroy()
        
        # Main container
        main_container = ctk.CTkFrame(self.users_page, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left panel - Form
        form_panel = ctk.CTkFrame(main_container, width=320, corner_radius=15, fg_color="#2C3E50")
        form_panel.pack(side="left", fill="y", padx=(0,20))
        form_panel.pack_propagate(False)
        
        # Form header
        header_frame = ctk.CTkFrame(form_panel, fg_color="transparent", height=50)
        header_frame.pack(fill="x", padx=15, pady=15)
        ctk.CTkLabel(header_frame, text="👥 User Management", font=ctk.CTkFont(size=18, weight="bold"), 
                    text_color="#4CAF50").pack()
        
        # Form fields
        form = ctk.CTkFrame(form_panel, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=15, pady=(0,15))
        
        # Username
        ctk.CTkLabel(form, text="👤 Username:", font=ctk.CTkFont(size=12), text_color="#95A5A6").pack(anchor="w", pady=(10,2))
        self.new_username = ctk.CTkEntry(form, height=38, corner_radius=8, border_width=2, border_color="#34495E",
                                         placeholder_text="Enter username")
        self.new_username.pack(fill="x", pady=(0,10))
        
        # Password
        ctk.CTkLabel(form, text="🔑 Password:", font=ctk.CTkFont(size=12), text_color="#95A5A6").pack(anchor="w", pady=(5,2))
        self.new_password = ctk.CTkEntry(form, height=38, corner_radius=8, border_width=2, border_color="#34495E",
                                         placeholder_text="Enter password", show="•")
        self.new_password.pack(fill="x", pady=(0,10))
        
        # Role
        ctk.CTkLabel(form, text="🎭 Role:", font=ctk.CTkFont(size=12), text_color="#95A5A6").pack(anchor="w", pady=(5,2))
        self.user_role = ctk.StringVar(value="HR")
        role_combo = ctk.CTkComboBox(form, values=["Admin", "HR"], variable=self.user_role,
                                      height=38, corner_radius=8, border_width=2, border_color="#34495E")
        role_combo.pack(fill="x", pady=(0,15))
        
        # Buttons
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(fill="x", pady=15)
        
        self.add_user_btn = ctk.CTkButton(btn_frame, text="➕ Add User", command=self.add_user,
                                          fg_color="#4CAF50", height=40, corner_radius=8)
        self.add_user_btn.pack(fill="x", pady=2)
        
        self.delete_user_btn = ctk.CTkButton(btn_frame, text="🗑️ Delete User", command=self.delete_user,
                                             fg_color="#c0392b", height=40, corner_radius=8)
        self.delete_user_btn.pack(fill="x", pady=2)
        
        # Right panel - Users Table
        table_panel = ctk.CTkFrame(main_container, corner_radius=15, fg_color="#2C3E50")
        table_panel.pack(side="right", fill="both", expand=True)
        
        # Table header
        table_header = ctk.CTkFrame(table_panel, fg_color="transparent", height=40)
        table_header.pack(fill="x", padx=15, pady=15)
        ctk.CTkLabel(table_header, text="📋 Registered Users", font=ctk.CTkFont(size=16, weight="bold"), 
                    text_color="#4CAF50").pack(side="left")
        
        # Users Treeview
        tree_frame = ctk.CTkFrame(table_panel)
        tree_frame.pack(fill="both", expand=True, padx=15, pady=(0,15))
        
        columns = ("ID", "Username", "Role")
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2C3E50", foreground="white", 
                       fieldbackground="#2C3E50", rowheight=35, font=('Arial', 11))
        style.configure("Treeview.Heading", background="#34495E", foreground="white", 
                       font=('Arial', 11, 'bold'))
        style.map("Treeview", background=[("selected", "#4CAF50")])
        
        self.users_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        # Define headings
        self.users_tree.heading("ID", text="ID")
        self.users_tree.heading("Username", text="Username")
        self.users_tree.heading("Role", text="Role")
        
        # Set column widths
        self.users_tree.column("ID", width=80, anchor="center")
        self.users_tree.column("Username", width=200, anchor="w")
        self.users_tree.column("Role", width=150, anchor="center")
        
        # Scrollbar
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.users_tree.yview)
        self.users_tree.configure(yscrollcommand=vsb.set)
        
        self.users_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
    
    def view_users(self):
        """Load and display users from database"""
        for row in self.users_tree.get_children():
            self.users_tree.delete(row)
        
        conn = sqlite3.connect("payroll.db")
        cur = conn.cursor()
        cur.execute("SELECT id, username, role FROM users ORDER BY id")
        users = cur.fetchall()
        conn.close()
        
        for user in users:
            self.users_tree.insert("", "end", values=user)
    
    def add_user(self):
        """Add new user to system"""
        username = self.new_username.get().strip()
        password = self.new_password.get().strip()
        role = self.user_role.get()
        
        # Validation
        if not username or not password:
            messagebox.showerror("Error", "Username and Password are required!")
            return
        
        if len(username) < 3:
            messagebox.showerror("Error", "Username must be at least 3 characters!")
            return
        
        if len(password) < 4:
            messagebox.showerror("Error", "Password must be at least 4 characters!")
            return
        
        try:
            conn = sqlite3.connect("payroll.db")
            cur = conn.cursor()
            
            # Check if username exists
            cur.execute("SELECT id FROM users WHERE username=?", (username,))
            if cur.fetchone():
                messagebox.showerror("Error", "Username already exists!")
                conn.close()
                return
            
            # Insert new user
            cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                       (username, password, role))
            conn.commit()
            conn.close()
            
            # Clear fields
            self.new_username.delete(0, 'end')
            self.new_password.delete(0, 'end')
            self.user_role.set("HR")
            
            # Refresh users list
            self.view_users()
            
            messagebox.showinfo("Success", f"✅ User '{username}' added successfully as {role}!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add user: {str(e)}")
    
    def delete_user(self):
        """Delete selected user"""
        selected = self.users_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a user to delete!")
            return
        
        # Get user details
        user = self.users_tree.item(selected[0])["values"]
        username = user[1]
        role = user[2]
        
        # Prevent deleting yourself
        if username == "admin":
            messagebox.showerror("Error", "Cannot delete the main Admin user!")
            return
        
        # Confirmation
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete user '{username}'?"):
            return
        
        try:
            conn = sqlite3.connect("payroll.db")
            cur = conn.cursor()
            cur.execute("DELETE FROM users WHERE username=?", (username,))
            conn.commit()
            conn.close()
            
            # Refresh users list
            self.view_users()
            
            messagebox.showinfo("Success", f"✅ User '{username}' deleted successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete user: {str(e)}")
    
    # ---------------- RESET ----------------
    def reset_system(self):
        if self.current_role != "Admin":
            messagebox.showwarning("Access Denied", "Only Admin can reset system")
            return
        if messagebox.askyesno("Confirm", "Reset entire system? This will delete all employees!"):
            reset_system()
            self.view_employees()
            self.update_dashboard()
            messagebox.showinfo("Success", "✅ System reset successfully!")
    
    # ---------------- UTILITY ----------------
    def clear_content(self):
        for page in [self.home_page, self.employee_page, self.users_page]:
            page.pack_forget()
    
    def apply_role_permissions(self):
        if hasattr(self, 'add_btn'):
            if self.current_role == "HR":
                self.add_btn.configure(state="normal")
                self.pdf_btn.configure(state="normal")
                self.update_btn.configure(state="disabled")
                self.delete_btn.configure(state="disabled")
                self.load_btn.configure(state="disabled")
            else:  # Admin
                self.add_btn.configure(state="normal")
                self.update_btn.configure(state="normal")
                self.delete_btn.configure(state="normal")
                self.pdf_btn.configure(state="normal")
                self.load_btn.configure(state="normal")
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.dashboard_frame.destroy()
            self.setup_login()

# ================== START APPLICATION ==================
if __name__ == "__main__":
    print("=" * 60)
    print("  🚀 CAJJONSUDE ENTERPRISE PAYROLL SYSTEM v2.0")
    print("=" * 60)
    print("  ✅ Initializing system...")
    print("  ✅ Loading modules...")
    print("  ✅ Connecting to database...")
    print("  ✅ Starting user interface...")
    print("=" * 60)
    
    app = ModernPayrollSystem()# main.py
import os
import sqlite3
from tkinter import messagebox, ttk
from datetime import datetime
import customtkinter as ctk
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

# ================== DATABASE FUNCTIONS ==================
def connect():
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    
    # Create employees table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            emp_id TEXT,
            name TEXT,
            department TEXT,
            emp_type TEXT,
            basic REAL,
            hourly REAL,
            hours REAL,
            allowance REAL,
            deduction REAL,
            net REAL
        )
    ''')
    conn.commit()
    conn.close()

def fetch_employees():
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM employees")
    rows = cur.fetchall()
    conn.close()
    return rows

def insert_employee(emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net):
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute('''
        INSERT INTO employees (emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net))
    conn.commit()
    conn.close()

def update_employee(id, emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net):
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute('''
        UPDATE employees 
        SET emp_id=?, name=?, department=?, emp_type=?, basic=?, hourly=?, hours=?, allowance=?, deduction=?, net=?
        WHERE id=?
    ''', (emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net, id))
    conn.commit()
    conn.close()

def delete_employee(id):
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM employees WHERE id=?", (id,))
    conn.commit()
    conn.close()

def search_employee(search_term):
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM employees WHERE name LIKE ? OR emp_id LIKE ? OR department LIKE ?", 
               (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%'))
    rows = cur.fetchall()
    conn.close()
    return rows

def reset_system():
    conn = sqlite3.connect("payroll.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM employees")
    conn.commit()
    conn.close()

# ================== SYSTEM SETTINGS ==================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

class ModernPayrollSystem:
    def __init__(self):
        self.window = ctk.CTk()
        self.window.title("Enterprise Payroll System - CAJJONSUDE ENTERPRISE LTD")
        self.window.geometry("1400x800")
        
        # Center window
        self.center_window()
        
        self.current_role = None
        self.selected_employee_id = None
        self.type_var = ctk.StringVar(value="Permanent")
        
        # Create database and tables
        connect()
        
        # Initialize default users
        self.create_default_users()
        
        # Load logo
        self.load_logo()
        
        # Setup login page
        self.setup_login()
        
        # Setup status bar
        self.setup_status_bar()
        
        self.window.mainloop()
    
    def load_logo(self):
        """Load logo from file or create modern text logo"""
        try:
            from PIL import Image
            # Jaribu kupakia logo kubwa
            logo_img = Image.open("logo.png")
            logo_img = logo_img.resize((120, 120))
            self.logo_large = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=(120, 120))
            
            # Logo ndogo kwa header
            logo_small = Image.open("logo.png")
            logo_small = logo_small.resize((40, 40))
            self.logo_small = ctk.CTkImage(light_image=logo_small, dark_image=logo_small, size=(40, 40))
            
            self.has_logo = True
        except:
            self.has_logo = False
    
    def center_window(self):
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_status_bar(self):
        """Modern status bar at bottom"""
        self.status_bar = ctk.CTkFrame(self.window, height=30, fg_color="#2C3E50", corner_radius=0)
        self.status_bar.pack(side="bottom", fill="x")
        
        # Database status
        db_frame = ctk.CTkFrame(self.status_bar, fg_color="transparent")
        db_frame.pack(side="left", padx=15)
        ctk.CTkLabel(db_frame, text="●", text_color="#4CAF50", font=ctk.CTkFont(size=14)).pack(side="left", padx=(0,5))
        ctk.CTkLabel(db_frame, text="Database Connected", font=ctk.CTkFont(size=11), text_color="#95A5A6").pack(side="left")
        
        # Time
        self.time_label = ctk.CTkLabel(self.status_bar, text="", font=ctk.CTkFont(size=11), text_color="#95A5A6")
        self.time_label.pack(side="right", padx=15)
        self.update_time()
        
        # Version
        ctk.CTkLabel(self.status_bar, text="v2.0.0", font=ctk.CTkFont(size=11), text_color="#95A5A6").pack(side="right", padx=15)
    
    def update_time(self):
        """Update time on status bar"""
        self.time_label.configure(text=datetime.now().strftime("%H:%M:%S • %d-%m-%Y"))
        self.window.after(1000, self.update_time)
    
    # ---------------- CREATE DEFAULT USERS ----------------
    def create_default_users(self):
        conn = sqlite3.connect("payroll.db")
        cur = conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT,
                role TEXT
            )
        ''')
        
        # Check if users exist
        cur.execute("SELECT COUNT(*) FROM users")
        count = cur.fetchone()[0]
        
        if count == 0:
            # Add default users
            users = [
                ("admin", "admin123", "Admin"),
                ("hr", "hr123", "HR")
            ]
            for u, p, r in users:
                cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", (u, p, r))
            print("Default users created")
        
        conn.commit()
        conn.close()
    
    # ---------------- LOGIN PAGE ----------------
    def setup_login(self):
        self.login_frame = ctk.CTkFrame(self.window, fg_color="#1A1A1A")
        self.login_frame.pack(fill="both", expand=True)
        
        container = ctk.CTkFrame(self.login_frame, fg_color="transparent")
        container.place(relx=0.5, rely=0.5, anchor="center")
        
        # ===== LOGO SECTION =====
        logo_container = ctk.CTkFrame(container, fg_color="transparent")
        logo_container.pack(pady=(0, 20))
        
        if self.has_logo:
            logo_label = ctk.CTkLabel(logo_container, image=self.logo_large, text="")
            logo_label.pack()
        else:
            logo_circle = ctk.CTkFrame(logo_container, width=100, height=100, corner_radius=50, fg_color="#4CAF50")
            logo_circle.pack()
            logo_circle.pack_propagate(False)
            ctk.CTkLabel(logo_circle, text="CE", font=ctk.CTkFont(size=40, weight="bold"), text_color="white").pack(expand=True)
        
        ctk.CTkLabel(container, text="CAJJONSUDE", font=ctk.CTkFont(size=32, weight="bold"), text_color="#4CAF50").pack()
        ctk.CTkLabel(container, text="ENTERPRISE LTD", font=ctk.CTkFont(size=18), text_color="gray").pack()
        
        # Login card
        login_card = ctk.CTkFrame(container, corner_radius=15, width=380, height=380, fg_color="#2C3E50")
        login_card.pack()
        login_card.pack_propagate(False)
        
        ctk.CTkLabel(login_card, text="🔐 Secure Login", font=ctk.CTkFont(size=20, weight="bold"), text_color="#4CAF50").pack(pady=(30,20))
        
        # Username
        ctk.CTkLabel(login_card, text="Username", font=ctk.CTkFont(size=12), text_color="gray").pack(anchor="w", padx=40)
        self.username_entry = ctk.CTkEntry(login_card, width=300, height=40, placeholder_text="Enter your username", 
                                          corner_radius=8, border_width=2, border_color="#34495E")
        self.username_entry.pack(pady=(0, 15), padx=40)
        
        # Password
        ctk.CTkLabel(login_card, text="Password", font=ctk.CTkFont(size=12), text_color="gray").pack(anchor="w", padx=40)
        self.password_entry = ctk.CTkEntry(login_card, width=300, height=40, placeholder_text="Enter your password", 
                                          show="•", corner_radius=8, border_width=2, border_color="#34495E")
        self.password_entry.pack(pady=(0, 20), padx=40)
        
        # Login button
        login_btn = ctk.CTkButton(login_card, text="▶  LOGIN", width=300, height=45, 
                                  font=ctk.CTkFont(size=15, weight="bold"),
                                  fg_color="#4CAF50", hover_color="#45a049",
                                  corner_radius=8, command=self.login)
        login_btn.pack(pady=(0, 15), padx=40)
        
        self.password_entry.bind("<Return>", lambda e: self.login())
    
    def login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        conn = sqlite3.connect("payroll.db")
        cur = conn.cursor()
        cur.execute("SELECT role FROM users WHERE username=? AND password=?", (username, password))
        row = cur.fetchone()
        conn.close()
        
        if row:
            self.current_role = row[0]
            self.login_frame.pack_forget()
            self.setup_dashboard()
        else:
            messagebox.showerror("Error", "Invalid Credentials")
    
    # ---------------- DASHBOARD ----------------
    def setup_dashboard(self):
        self.dashboard_frame = ctk.CTkFrame(self.window, fg_color="#1A1A1A")
        self.dashboard_frame.pack(fill="both", expand=True)
        
        # Configure grid
        self.dashboard_frame.grid_columnconfigure(1, weight=1)
        self.dashboard_frame.grid_rowconfigure(0, weight=1)
        
        # Sidebar
        self.setup_sidebar()
        
        # Content frame
        self.content = ctk.CTkFrame(self.dashboard_frame, fg_color="#1A1A1A", corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        
        # Pages
        self.home_page = ctk.CTkFrame(self.content, fg_color="transparent")
        self.employee_page = ctk.CTkFrame(self.content, fg_color="transparent")
        self.users_page = ctk.CTkFrame(self.content, fg_color="transparent")
        
        # Header
        self.setup_header()
        
        self.show_home()
    
    # ---------------- SIDEBAR ----------------
    def setup_sidebar(self):
        self.sidebar = ctk.CTkFrame(self.dashboard_frame, width=280, corner_radius=0, fg_color="#2C3E50")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        
        # Logo section
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent", height=160)
        logo_frame.pack(pady=(30, 20), fill="x")
        logo_frame.pack_propagate(False)
        
        if self.has_logo:
            logo_label = ctk.CTkLabel(logo_frame, image=self.logo_small, text="")
            logo_label.pack(pady=(0, 10))
        else:
            circle_logo = ctk.CTkFrame(logo_frame, width=70, height=70, corner_radius=35, fg_color="#4CAF50")
            circle_logo.pack(pady=(0, 10))
            circle_logo.pack_propagate(False)
            ctk.CTkLabel(circle_logo, text="CE", font=ctk.CTkFont(size=28, weight="bold"), text_color="white").pack(expand=True)
        
        ctk.CTkLabel(logo_frame, text="CAJJONSUDE", font=ctk.CTkFont(size=20, weight="bold"), text_color="#4CAF50").pack()
        ctk.CTkLabel(logo_frame, text="ENTERPRISE LTD", font=ctk.CTkFont(size=11), text_color="#95A5A6").pack()
        
        # User role badge
        role_badge = ctk.CTkFrame(logo_frame, fg_color="#34495E", corner_radius=15, height=25)
        role_badge.pack(pady=(10, 0))
        role_badge.pack_propagate(False)
        ctk.CTkLabel(role_badge, text=f"👤 {self.current_role}", font=ctk.CTkFont(size=12), text_color="#4CAF50").pack(padx=15, pady=2)
        
        # Separator
        separator = ctk.CTkFrame(self.sidebar, height=2, fg_color="#34495E")
        separator.pack(fill="x", padx=20, pady=20)
        
        # Menu items
        menu_items = [
            ("🏠  Home", self.show_home),
            ("👥  Employees", self.show_employees),
            ("⚙️  User Management", self.show_users),
            ("🔄  Reset System", self.reset_system),
            ("🚪  Logout", self.logout)
        ]
        
        for text, cmd in menu_items:
            btn = ctk.CTkButton(self.sidebar, text=text, fg_color="transparent", 
                               hover_color="#34495E", anchor="w", height=45,
                               font=ctk.CTkFont(size=14), command=cmd)
            btn.pack(fill="x", padx=15, pady=2)
        
        # Dark mode toggle
        self.dark_btn = ctk.CTkButton(self.sidebar, text="🌙  Dark Mode", command=self.toggle_dark_mode, 
                                     fg_color="transparent", anchor="w", height=40,
                                     font=ctk.CTkFont(size=13))
        self.dark_btn.pack(side="bottom", pady=20, padx=15, fill="x")
    
    # ---------------- HEADER ----------------
    def setup_header(self):
        header = ctk.CTkFrame(self.content, height=70, fg_color="#2C3E50", corner_radius=0)
        header.pack(fill="x")
        
        # Left side with logo and title
        left_frame = ctk.CTkFrame(header, fg_color="transparent")
        left_frame.pack(side="left", padx=20, pady=15)
        
        if self.has_logo:
            logo_label = ctk.CTkLabel(left_frame, image=self.logo_small, text="")
            logo_label.pack(side="left", padx=(0, 10))
        else:
            ctk.CTkLabel(left_frame, text="🏢", font=ctk.CTkFont(size=30), text_color="#4CAF50").pack(side="left", padx=(0, 10))
        
        self.page_title = ctk.CTkLabel(left_frame, text="Home", font=ctk.CTkFont(size=22, weight="bold"), text_color="white")
        self.page_title.pack(side="left")
        
        # Right side with user info
        right_frame = ctk.CTkFrame(header, fg_color="transparent")
        right_frame.pack(side="right", padx=30, pady=15)
        
        # User avatar
        avatar = ctk.CTkFrame(right_frame, width=35, height=35, corner_radius=17, fg_color="#4CAF50")
        avatar.pack(side="left", padx=(0, 10))
        avatar.pack_propagate(False)
        ctk.CTkLabel(avatar, text="👤", font=ctk.CTkFont(size=18), text_color="white").pack(expand=True)
        
        # User role
        ctk.CTkLabel(right_frame, text=self.current_role, font=ctk.CTkFont(size=12, weight="bold"), 
                    text_color="#4CAF50").pack(side="left")
    
    def toggle_dark_mode(self):
        if ctk.get_appearance_mode() == "Dark":
            ctk.set_appearance_mode("Light")
            self.dark_btn.configure(text="🌑  Dark Mode")
        else:
            ctk.set_appearance_mode("Dark")
            self.dark_btn.configure(text="🌙  Dark Mode")
    
    # ---------------- HOME PAGE ----------------
    def show_home(self):
        self.page_title.configure(text="Home")
        self.clear_content()
        self.home_page.pack(fill="both", expand=True)
        self.update_dashboard()
    
    def update_dashboard(self):
        for widget in self.home_page.winfo_children():
            widget.destroy()
        
        data = fetch_employees()
        total_emp = len(data)
        total_pay = sum(row[10] for row in data) if data else 0
        
        # Welcome banner
        welcome_frame = ctk.CTkFrame(self.home_page, corner_radius=15, fg_color="#2C3E50", height=150)
        welcome_frame.pack(fill="x", padx=30, pady=30)
        welcome_frame.pack_propagate(False)
        
        welcome_inner = ctk.CTkFrame(welcome_frame, fg_color="transparent")
        welcome_inner.pack(expand=True, fill="both", padx=30)
        
        ctk.CTkLabel(welcome_inner, text=f"Welcome back, {self.current_role}!", 
                    font=ctk.CTkFont(size=32, weight="bold"), text_color="#4CAF50").pack(anchor="w")
        ctk.CTkLabel(welcome_inner, text="Here's what's happening with your payroll today.", 
                    font=ctk.CTkFont(size=14), text_color="#95A5A6").pack(anchor="w")
        
        # Stats cards
        stats_frame = ctk.CTkFrame(self.home_page, fg_color="transparent")
        stats_frame.pack(fill="x", padx=30)
        stats_frame.grid_columnconfigure(0, weight=1)
        stats_frame.grid_columnconfigure(1, weight=1)
        
        # Total Employees Card
        emp_card = ctk.CTkFrame(stats_frame, corner_radius=15, fg_color="#2C3E50", height=180)
        emp_card.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        emp_card.grid_propagate(False)
        
        emp_top = ctk.CTkFrame(emp_card, fg_color="transparent")
        emp_top.pack(fill="x", padx=20, pady=(20,10))
        ctk.CTkLabel(emp_top, text="👥", font=ctk.CTkFont(size=40)).pack(side="left")
        ctk.CTkLabel(emp_top, text="Total Employees", font=ctk.CTkFont(size=14), text_color="#95A5A6").pack(side="right")
        
        ctk.CTkLabel(emp_card, text=str(total_emp), font=ctk.CTkFont(size=48, weight="bold"), text_color="#4CAF50").pack(pady=10)
        ctk.CTkLabel(emp_card, text="Active employees", font=ctk.CTkFont(size=11), text_color="#95A5A6").pack()
        
        # Total Payroll Card
        pay_card = ctk.CTkFrame(stats_frame, corner_radius=15, fg_color="#2C3E50", height=180)
        pay_card.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        pay_card.grid_propagate(False)
        
        pay_top = ctk.CTkFrame(pay_card, fg_color="transparent")
        pay_top.pack(fill="x", padx=20, pady=(20,10))
        ctk.CTkLabel(pay_top, text="💰", font=ctk.CTkFont(size=40)).pack(side="left")
        ctk.CTkLabel(pay_top, text="Total Payroll", font=ctk.CTkFont(size=14), text_color="#95A5A6").pack(side="right")
        
        ctk.CTkLabel(pay_card, text=f"TZS {total_pay:,.0f}", font=ctk.CTkFont(size=36, weight="bold"), text_color="#4CAF50").pack(pady=10)
        ctk.CTkLabel(pay_card, text="Monthly payroll", font=ctk.CTkFont(size=11), text_color="#95A5A6").pack()
    
    # ---------------- EMPLOYEE PAGE ----------------
    def show_employees(self):
        self.page_title.configure(text="Employee Management")
        self.clear_content()
        self.employee_page.pack(fill="both", expand=True)
        self.setup_employee_ui()
        self.view_employees()
        self.apply_role_permissions()
    
    def setup_employee_ui(self):
        for widget in self.employee_page.winfo_children():
            widget.destroy()
        
        # Main container
        main_container = ctk.CTkFrame(self.employee_page, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left panel - Form
        form_panel = ctk.CTkFrame(main_container, width=320, corner_radius=15, fg_color="#2C3E50")
        form_panel.pack(side="left", fill="y", padx=(0,20))
        form_panel.pack_propagate(False)
        
        # Form header
        header_frame = ctk.CTkFrame(form_panel, fg_color="transparent", height=50)
        header_frame.pack(fill="x", padx=15, pady=15)
        ctk.CTkLabel(header_frame, text="📝 Employee Details", font=ctk.CTkFont(size=18, weight="bold"), text_color="#4CAF50").pack()
        
        # Scrollable form
        form = ctk.CTkScrollableFrame(form_panel, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=15, pady=(0,15))
        
        # Form fields
        fields = [
            ("🆔 Employee ID:", "emp_id"),
            ("👤 Full Name:", "name"),
            ("🏢 Department:", "dept"),
            ("💰 Basic Salary:", "basic"),
            ("⏱️ Hourly Rate:", "hourly"),
            ("📊 Hours Worked:", "hours"),
            ("➕ Allowance:", "allowance"),
            ("➖ Deduction:", "deduction")
        ]
        
        self.entries = {}
        for label, key in fields:
            ctk.CTkLabel(form, text=label, font=ctk.CTkFont(size=12), text_color="#95A5A6").pack(anchor="w", pady=(10,2))
            entry = ctk.CTkEntry(form, height=38, corner_radius=8, border_width=2, border_color="#34495E")
            entry.pack(fill="x", pady=(0,5))
            self.entries[key] = entry
        
        # Employee Type
        ctk.CTkLabel(form, text="📌 Employee Type:", font=ctk.CTkFont(size=12), text_color="#95A5A6").pack(anchor="w", pady=(10,2))
        type_combo = ctk.CTkComboBox(form, values=["Permanent","Contract"], variable=self.type_var, 
                                     command=self.toggle_fields, height=38, corner_radius=8,
                                     border_width=2, border_color="#34495E")
        type_combo.pack(fill="x", pady=(0,15))
        
        # Buttons
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(fill="x", pady=15)
        
        self.add_btn = ctk.CTkButton(btn_frame, text="➕ Add Employee", command=self.add_employee, 
                                     fg_color="#4CAF50", height=40, corner_radius=8)
        self.add_btn.pack(fill="x", pady=2)
        
        self.load_btn = ctk.CTkButton(btn_frame, text="📂 Load Selected", command=self.load_selected, 
                                      fg_color="#2980b9", height=40, corner_radius=8)
        self.load_btn.pack(fill="x", pady=2)
        
        self.update_btn = ctk.CTkButton(btn_frame, text="💾 Save Update", command=self.save_update, 
                                        fg_color="#f39c12", height=40, corner_radius=8)
        self.update_btn.pack(fill="x", pady=2)
        
        self.delete_btn = ctk.CTkButton(btn_frame, text="🗑️ Delete", command=self.delete_selected, 
                                        fg_color="#c0392b", height=40, corner_radius=8)
        self.delete_btn.pack(fill="x", pady=2)
        
        self.pdf_btn = ctk.CTkButton(btn_frame, text="📄 Generate Payslip", command=self.generate_pdf, 
                                     fg_color="#16a085", height=40, corner_radius=8)
        self.pdf_btn.pack(fill="x", pady=2)
        
        # Right panel - Table
        table_panel = ctk.CTkFrame(main_container, corner_radius=15, fg_color="#2C3E50")
        table_panel.pack(side="right", fill="both", expand=True)
        
        # Search bar
        search_frame = ctk.CTkFrame(table_panel, fg_color="transparent")
        search_frame.pack(fill="x", padx=15, pady=15)
        
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="🔍 Search by name, ID or department...", 
                                         height=38, corner_radius=8, border_width=2, border_color="#34495E")
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0,10))
        
        ctk.CTkButton(search_frame, text="Search", command=self.search, width=100, 
                      height=38, corner_radius=8).pack(side="right")
        
        # Treeview
        tree_frame = ctk.CTkFrame(table_panel)
        tree_frame.pack(fill="both", expand=True, padx=15, pady=(0,15))
        
        columns = ("ID","EmpID","Name","Dept","Type","Basic","Hourly","Hours","Allowance","Deduction","Net")
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2C3E50", foreground="white", 
                       fieldbackground="#2C3E50", rowheight=35, font=('Arial', 10))
        style.configure("Treeview.Heading", background="#34495E", foreground="white", 
                       font=('Arial', 10, 'bold'))
        style.map("Treeview", background=[("selected", "#4CAF50")])
        
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=20)
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=90)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
    
    def toggle_fields(self, choice=None):
        if self.type_var.get() == "Permanent":
            self.entries['hourly'].configure(state="disabled")
            self.entries['hours'].configure(state="disabled")
            self.entries['basic'].configure(state="normal")
        else:
            self.entries['basic'].configure(state="disabled")
            self.entries['hourly'].configure(state="normal")
            self.entries['hours'].configure(state="normal")
    
    def calculate_net(self):
        emp_type = self.type_var.get()
        basic = float(self.entries['basic'].get() or 0)
        hourly = float(self.entries['hourly'].get() or 0)
        hours = float(self.entries['hours'].get() or 0)
        allowance = float(self.entries['allowance'].get() or 0)
        deduction = float(self.entries['deduction'].get() or 0)
        
        if emp_type == "Permanent":
            gross = basic + allowance
        else:
            gross = (hourly * hours) + allowance
        return gross - deduction
    
    def add_employee(self):
        try:
            emp_id = self.entries['emp_id'].get()
            name = self.entries['name'].get()
            dept = self.entries['dept'].get()
            
            if not emp_id or not name:
                messagebox.showerror("Error", "Employee ID and Name are required")
                return
            
            emp_type = self.type_var.get()
            basic = float(self.entries['basic'].get() or 0)
            hourly = float(self.entries['hourly'].get() or 0)
            hours = float(self.entries['hours'].get() or 0)
            allowance = float(self.entries['allowance'].get() or 0)
            deduction = float(self.entries['deduction'].get() or 0)
            
            net = self.calculate_net()
            
            insert_employee(emp_id, name, dept, emp_type, basic, hourly, hours, allowance, deduction, net)
            
            self.view_employees()
            self.clear_fields()
            messagebox.showinfo("Success", "✅ Employee added successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add employee: {str(e)}")
    
    def view_employees(self, rows=None):
        for row in self.tree.get_children():
            self.tree.delete(row)
        
        data = rows if rows else fetch_employees()
        for row in data:
            self.tree.insert("", "end", values=row)
    
    def clear_fields(self):
        for entry in self.entries.values():
            entry.delete(0, 'end')
    
    def load_selected(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select a record first")
            return
        
        values = self.tree.item(selected, "values")
        
        self.clear_fields()
        
        self.entries['emp_id'].insert(0, values[1])
        self.entries['name'].insert(0, values[2])
        self.entries['dept'].insert(0, values[3])
        self.type_var.set(values[4])
        self.entries['basic'].insert(0, values[5])
        self.entries['hourly'].insert(0, values[6])
        self.entries['hours'].insert(0, values[7])
        self.entries['allowance'].insert(0, values[8])
        self.entries['deduction'].insert(0, values[9])
        
        self.toggle_fields()
    
    def save_update(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select a record to update")
            return
        
        values = self.tree.item(selected, "values")
        record_id = values[0]
        
        try:
            emp_id = self.entries['emp_id'].get()
            name = self.entries['name'].get()
            dept = self.entries['dept'].get()
            emp_type = self.type_var.get()
            basic = float(self.entries['basic'].get() or 0)
            hourly = float(self.entries['hourly'].get() or 0)
            hours = float(self.entries['hours'].get() or 0)
            allowance = float(self.entries['allowance'].get() or 0)
            deduction = float(self.entries['deduction'].get() or 0)
            net = self.calculate_net()
            
            update_employee(record_id, emp_id, name, dept, emp_type, basic, hourly, hours, allowance, deduction, net)
            
            self.view_employees()
            self.clear_fields()
            messagebox.showinfo("Success", "✅ Employee updated successfully!")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def delete_selected(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Select a record to delete")
            return
        
        if messagebox.askyesno("Confirm", "Delete selected employee?"):
            values = self.tree.item(selected, "values")
            delete_employee(values[0])
            self.view_employees()
            messagebox.showinfo("Success", "✅ Employee deleted!")
    
    def search(self):
        search_term = self.search_entry.get()
        if not search_term:
            self.view_employees()
            return
        
        rows = search_employee(search_term)
        self.view_employees(rows)
    
    # ========== PDF PAYSLIP GENERATION ==========
    def generate_pdf(self):
        """Generate professional PDF payslip with employee summary table"""
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select an employee first")
            return
        
        values = self.tree.item(selected, "values")
        file = f"Payslip_{values[2]}_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf"
        
        try:
            # ===== PDF DOCUMENT SETUP =====
            doc = SimpleDocTemplate(file, pagesize=A4,
                                   rightMargin=40, leftMargin=40,
                                   topMargin=40, bottomMargin=40)
            elements = []
            styles = getSampleStyleSheet()
            
            # ===== CUSTOM STYLES =====
            styles.add(ParagraphStyle(
                name='CompanyName',
                parent=styles['Normal'],
                fontName='Helvetica-Bold',
                fontSize=22,
                textColor=colors.HexColor('#2C3E50'),
                alignment=1,  # Center
                spaceAfter=6
            ))
            
            styles.add(ParagraphStyle(
                name='CompanySub',
                parent=styles['Normal'],
                fontName='Helvetica',
                fontSize=12,
                textColor=colors.HexColor('#7F8C8D'),
                alignment=1,
                spaceAfter=20
            ))
            
            styles.add(ParagraphStyle(
                name='PayslipTitle',
                parent=styles['Normal'],
                fontName='Helvetica-Bold',
                fontSize=18,
                textColor=colors.HexColor('#4CAF50'),
                alignment=1,
                spaceAfter=15,
                backColor=colors.HexColor('#F0F0F0'),
                borderPadding=10,
                borderRadius=5
            ))
            
            styles.add(ParagraphStyle(
                name='SectionHeader',
                parent=styles['Normal'],
                fontName='Helvetica-Bold',
                fontSize=14,
                textColor=colors.HexColor('#4CAF50'),
                spaceBefore=20,
                spaceAfter=10,
                underline=True
            ))
            
            # ===== HEADER SECTION =====
            elements.append(Paragraph("CAJJONSUDE ENTERPRISE LTD", styles['CompanyName']))
            elements.append(Paragraph("Payroll Management System", styles['CompanySub']))
            
            # Decorative line
            elements.append(Paragraph(
                f'<para align="center"><font color="{colors.HexColor("#4CAF50")}">' + 
                '━' * 50 + '</font></para>', 
                styles['Normal']
            ))
            elements.append(Spacer(1, 0.2 * inch))
            
            # Payslip Title
            elements.append(Paragraph("PAYSLIP", styles['PayslipTitle']))
            elements.append(Spacer(1, 0.2 * inch))
            
            # Reference and Date
            ref_data = [
                [f"<b>Payslip #:</b> PSL-{datetime.now().strftime('%Y%m')}-{values[1]}", 
                 f"<b>Date:</b> {datetime.now().strftime('%d %B, %Y')}"]
            ]
            ref_table = Table(ref_data, colWidths=[250, 250])
            ref_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ALIGN', (0, 0), (0, 0), 'LEFT'),
                ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#7F8C8D')),
            ]))
            elements.append(ref_table)
            elements.append(Spacer(1, 0.3 * inch))
            
            # ===== EMPLOYEE SUMMARY TABLE =====
            elements.append(Paragraph("EMPLOYEE SUMMARY", styles['SectionHeader']))
            
            emp_data = [
                ["<b>Employee ID</b>", f"{values[1]}", "<b>Department</b>", f"{values[3]}"],
                ["<b>Full Name</b>", f"{values[2]}", "<b>Employment Type</b>", f"{values[4]}"],
                ["<b>Join Date</b>", "01 Jan 2024", "<b>Bank Name</b>", "CRDB Bank"],
            ]
            
            emp_table = Table(emp_data, colWidths=[100, 150, 100, 150])
            emp_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                ('FONTNAME', (3, 0), (3, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor('#4CAF50')),
                ('TEXTCOLOR', (2, 0), (2, -1), colors.HexColor('#4CAF50')),
                ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F9F9F9')),
                ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
                ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            elements.append(emp_table)
            elements.append(Spacer(1, 0.3 * inch))
            
            # ===== SALARY DETAILS =====
            elements.append(Paragraph("SALARY DETAILS", styles['SectionHeader']))
            
            # Parse values
            basic = float(values[5] or 0)
            hourly = float(values[6] or 0)
            hours = float(values[7] or 0)
            allowance = float(values[8] or 0)
            deduction = float(values[9] or 0)
            net = float(values[10] or 0)
            
            # Calculate for contract employees
            if values[4] == "Contract":
                basic = hourly * hours
            
            # Calculate tax and other deductions (example)
            tax = (basic + allowance) * 0.2
            nssf = (basic + allowance) * 0.05
            nhif = (basic + allowance) * 0.03
            other_deductions = deduction - (tax + nssf + nhif) if deduction > (tax + nssf + nhif) else 0
            
            # Earnings Table
            earnings_data = [
                ["<b>EARNINGS</b>", "<b>AMOUNT (TZS)</b>"],
                ["Basic Salary", f"{basic:,.0f}"],
                ["House Allowance", f"{allowance:,.0f}"],
                ["Transport Allowance", "0"],
                ["Meal Allowance", "0"],
                ["", ""],
                ["<b>TOTAL EARNINGS</b>", f"<b>{basic + allowance:,.0f}</b>"],
            ]
            
            # Deductions Table
            deductions_data = [
                ["<b>DEDUCTIONS</b>", "<b>AMOUNT (TZS)</b>"],
                ["PAYE Tax", f"{tax:,.0f}"],
                ["NSSF (5%)", f"{nssf:,.0f}"],
                ["NHIF (3%)", f"{nhif:,.0f}"],
                ["Other Deductions", f"{other_deductions:,.0f}"],
                ["", ""],
                ["<b>TOTAL DEDUCTIONS</b>", f"<b>{tax + nssf + nhif + other_deductions:,.0f}</b>"],
            ]
            
            # Create Earnings Table with styling
            earnings_table = Table(earnings_data, colWidths=[200, 150])
            earnings_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4CAF50')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#E8F5E9')),
                ('GRID', (0, 0), (-1, -2), 1, colors.HexColor('#BDC3C7')),
                ('BOX', (0, 0), (-1, -1), 2, colors.HexColor('#4CAF50')),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            # Create Deductions Table with styling
            deductions_table = Table(deductions_data, colWidths=[200, 150])
            deductions_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#E74C3C')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#FDEDEC')),
                ('GRID', (0, 0), (-1, -2), 1, colors.HexColor('#BDC3C7')),
                ('BOX', (0, 0), (-1, -1), 2, colors.HexColor('#E74C3C')),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            
            # Combine tables side by side
            combined = Table([[earnings_table, deductions_table]], colWidths=[300, 300])
            combined.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ]))
            elements.append(combined)
            elements.append(Spacer(1, 0.3 * inch))
            
            # ===== NET SALARY SUMMARY =====
            total_earnings = basic + allowance
            total_deductions = tax + nssf + nhif + other_deductions
            
            net_data = [
                ["", "", ""],
                ["<b>GROSS PAY</b>", f"<b>TZS {total_earnings:,.0f}</b>", ""],
                ["<b>TOTAL DEDUCTIONS</b>", f"<b>TZS {total_deductions:,.0f}</b>", ""],
                ["", "", ""],
                ["<b>NET PAY</b>", f"<b>TZS {net:,.0f}</b>", ""],
            ]
            
            net_table = Table(net_data, colWidths=[150, 200, 150])
            net_table.setStyle(TableStyle([
                ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
                ('FONTNAME', (1, 1), (1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 1), (-1, -1), 14),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('ALIGN', (1, 1), (1, -1), 'RIGHT'),
                ('BACKGROUND', (0, 4), (1, 4), colors.HexColor('#4CAF50')),
                ('TEXTCOLOR', (0, 4), (1, 4), colors.white),
                ('LINEBELOW', (0, 3), (-1, 3), 2, colors.HexColor('#4CAF50')),
            ]))
            elements.append(net_table)
            elements.append(Spacer(1, 0.3 * inch))
            
            # ===== PAYMENT INFORMATION =====
            elements.append(Paragraph("PAYMENT INFORMATION", styles['SectionHeader']))
            
            payment_data = [
                ["<b>Payment Method:</b> Bank Transfer", "<b>Bank:</b> CRDB Bank"],
                ["<b>Account Name:</b> " + values[2], "<b>Account #:</b> 0150-XXXXXXX"],
                ["<b>Payment Date:</b> " + datetime.now().strftime('%d %B, %Y'), "<b>Status:</b> <font color='#4CAF50'>✓ PAID</font>"],
            ]
            
            payment_table = Table(payment_data, colWidths=[300, 300])
            payment_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#E8F5E9')),
                ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#BDC3C7')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
            ]))
            elements.append(payment_table)
            elements.append(Spacer(1, 0.3 * inch))
            
            # ===== FOOTER =====
            # Decorative line
            elements.append(Paragraph(
                f'<para align="center"><font color="{colors.HexColor("#BDC3C7")}">' + 
                '─' * 60 + '</font></para>', 
                styles['Normal']
            ))
            elements.append(Spacer(1, 0.1 * inch))
            
            # Notes
            notes = [
                ["This is a computer-generated document. No signature is required."],
                ["For any queries, contact HR Department: hr@cajjonsude.co.tz | Tel: +255 123 456 789"],
                [f"Generated on: {datetime.now().strftime('%d %B %Y at %H:%M')}"]
            ]
            
            notes_table = Table(notes, colWidths=[550])
            notes_table.setStyle(TableStyle([
                ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Oblique'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#95A5A6')),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ]))
            elements.append(notes_table)
            
            # ===== BUILD PDF =====
            doc.build(elements)
            
            # Open PDF
            os.startfile(file)
            messagebox.showinfo("Success", 
                f"✅ Professional payslip generated!\n\n"
                f"File: {file}\n"
                f"Employee: {values[2]}\n"
                f"Net Salary: TZS {net:,.0f}"
            )
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate PDF: {str(e)}")
            import traceback
            traceback.print_exc()
    
    # ========== USER MANAGEMENT KAMILI ==========
    def show_users(self):
        if self.current_role != "Admin":
            messagebox.showwarning("Access Denied", "Only Admin can access User Management")
            return
        
        self.page_title.configure(text="User Management")
        self.clear_content()
        self.users_page.pack(fill="both", expand=True)
        self.setup_users_ui()
        self.view_users()
    
    def setup_users_ui(self):
        """Setup User Management Interface"""
        for widget in self.users_page.winfo_children():
            widget.destroy()
        
        # Main container
        main_container = ctk.CTkFrame(self.users_page, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left panel - Form
        form_panel = ctk.CTkFrame(main_container, width=320, corner_radius=15, fg_color="#2C3E50")
        form_panel.pack(side="left", fill="y", padx=(0,20))
        form_panel.pack_propagate(False)
        
        # Form header
        header_frame = ctk.CTkFrame(form_panel, fg_color="transparent", height=50)
        header_frame.pack(fill="x", padx=15, pady=15)
        ctk.CTkLabel(header_frame, text="👥 User Management", font=ctk.CTkFont(size=18, weight="bold"), 
                    text_color="#4CAF50").pack()
        
        # Form fields
        form = ctk.CTkFrame(form_panel, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=15, pady=(0,15))
        
        # Username
        ctk.CTkLabel(form, text="👤 Username:", font=ctk.CTkFont(size=12), text_color="#95A5A6").pack(anchor="w", pady=(10,2))
        self.new_username = ctk.CTkEntry(form, height=38, corner_radius=8, border_width=2, border_color="#34495E",
                                         placeholder_text="Enter username")
        self.new_username.pack(fill="x", pady=(0,10))
        
        # Password
        ctk.CTkLabel(form, text="🔑 Password:", font=ctk.CTkFont(size=12), text_color="#95A5A6").pack(anchor="w", pady=(5,2))
        self.new_password = ctk.CTkEntry(form, height=38, corner_radius=8, border_width=2, border_color="#34495E",
                                         placeholder_text="Enter password", show="•")
        self.new_password.pack(fill="x", pady=(0,10))
        
        # Role
        ctk.CTkLabel(form, text="🎭 Role:", font=ctk.CTkFont(size=12), text_color="#95A5A6").pack(anchor="w", pady=(5,2))
        self.user_role = ctk.StringVar(value="HR")
        role_combo = ctk.CTkComboBox(form, values=["Admin", "HR"], variable=self.user_role,
                                      height=38, corner_radius=8, border_width=2, border_color="#34495E")
        role_combo.pack(fill="x", pady=(0,15))
        
        # Buttons
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.pack(fill="x", pady=15)
        
        self.add_user_btn = ctk.CTkButton(btn_frame, text="➕ Add User", command=self.add_user,
                                          fg_color="#4CAF50", height=40, corner_radius=8)
        self.add_user_btn.pack(fill="x", pady=2)
        
        self.delete_user_btn = ctk.CTkButton(btn_frame, text="🗑️ Delete User", command=self.delete_user,
                                             fg_color="#c0392b", height=40, corner_radius=8)
        self.delete_user_btn.pack(fill="x", pady=2)
        
        # Right panel - Users Table
        table_panel = ctk.CTkFrame(main_container, corner_radius=15, fg_color="#2C3E50")
        table_panel.pack(side="right", fill="both", expand=True)
        
        # Table header
        table_header = ctk.CTkFrame(table_panel, fg_color="transparent", height=40)
        table_header.pack(fill="x", padx=15, pady=15)
        ctk.CTkLabel(table_header, text="📋 Registered Users", font=ctk.CTkFont(size=16, weight="bold"), 
                    text_color="#4CAF50").pack(side="left")
        
        # Users Treeview
        tree_frame = ctk.CTkFrame(table_panel)
        tree_frame.pack(fill="both", expand=True, padx=15, pady=(0,15))
        
        columns = ("ID", "Username", "Role")
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="#2C3E50", foreground="white", 
                       fieldbackground="#2C3E50", rowheight=35, font=('Arial', 11))
        style.configure("Treeview.Heading", background="#34495E", foreground="white", 
                       font=('Arial', 11, 'bold'))
        style.map("Treeview", background=[("selected", "#4CAF50")])
        
        self.users_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=15)
        
        # Define headings
        self.users_tree.heading("ID", text="ID")
        self.users_tree.heading("Username", text="Username")
        self.users_tree.heading("Role", text="Role")
        
        # Set column widths
        self.users_tree.column("ID", width=80, anchor="center")
        self.users_tree.column("Username", width=200, anchor="w")
        self.users_tree.column("Role", width=150, anchor="center")
        
        # Scrollbar
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.users_tree.yview)
        self.users_tree.configure(yscrollcommand=vsb.set)
        
        self.users_tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
    
    def view_users(self):
        """Load and display users from database"""
        for row in self.users_tree.get_children():
            self.users_tree.delete(row)
        
        conn = sqlite3.connect("payroll.db")
        cur = conn.cursor()
        cur.execute("SELECT id, username, role FROM users ORDER BY id")
        users = cur.fetchall()
        conn.close()
        
        for user in users:
            self.users_tree.insert("", "end", values=user)
    
    def add_user(self):
        """Add new user to system"""
        username = self.new_username.get().strip()
        password = self.new_password.get().strip()
        role = self.user_role.get()
        
        # Validation
        if not username or not password:
            messagebox.showerror("Error", "Username and Password are required!")
            return
        
        if len(username) < 3:
            messagebox.showerror("Error", "Username must be at least 3 characters!")
            return
        
        if len(password) < 4:
            messagebox.showerror("Error", "Password must be at least 4 characters!")
            return
        
        try:
            conn = sqlite3.connect("payroll.db")
            cur = conn.cursor()
            
            # Check if username exists
            cur.execute("SELECT id FROM users WHERE username=?", (username,))
            if cur.fetchone():
                messagebox.showerror("Error", "Username already exists!")
                conn.close()
                return
            
            # Insert new user
            cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                       (username, password, role))
            conn.commit()
            conn.close()
            
            # Clear fields
            self.new_username.delete(0, 'end')
            self.new_password.delete(0, 'end')
            self.user_role.set("HR")
            
            # Refresh users list
            self.view_users()
            
            messagebox.showinfo("Success", f"✅ User '{username}' added successfully as {role}!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add user: {str(e)}")
    
    def delete_user(self):
        """Delete selected user"""
        selected = self.users_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a user to delete!")
            return
        
        # Get user details
        user = self.users_tree.item(selected[0])["values"]
        username = user[1]
        role = user[2]
        
        # Prevent deleting yourself
        if username == "admin":
            messagebox.showerror("Error", "Cannot delete the main Admin user!")
            return
        
        # Confirmation
        if not messagebox.askyesno("Confirm", f"Are you sure you want to delete user '{username}'?"):
            return
        
        try:
            conn = sqlite3.connect("payroll.db")
            cur = conn.cursor()
            cur.execute("DELETE FROM users WHERE username=?", (username,))
            conn.commit()
            conn.close()
            
            # Refresh users list
            self.view_users()
            
            messagebox.showinfo("Success", f"✅ User '{username}' deleted successfully!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete user: {str(e)}")
    
    # ---------------- RESET ----------------
    def reset_system(self):
        if self.current_role != "Admin":
            messagebox.showwarning("Access Denied", "Only Admin can reset system")
            return
        if messagebox.askyesno("Confirm", "Reset entire system? This will delete all employees!"):
            reset_system()
            self.view_employees()
            self.update_dashboard()
            messagebox.showinfo("Success", "✅ System reset successfully!")
    
    # ---------------- UTILITY ----------------
    def clear_content(self):
        for page in [self.home_page, self.employee_page, self.users_page]:
            page.pack_forget()
    
    def apply_role_permissions(self):
        if hasattr(self, 'add_btn'):
            if self.current_role == "HR":
                self.add_btn.configure(state="normal")
                self.pdf_btn.configure(state="normal")
                self.update_btn.configure(state="disabled")
                self.delete_btn.configure(state="disabled")
                self.load_btn.configure(state="disabled")
            else:  # Admin
                self.add_btn.configure(state="normal")
                self.update_btn.configure(state="normal")
                self.delete_btn.configure(state="normal")
                self.pdf_btn.configure(state="normal")
                self.load_btn.configure(state="normal")
    
    def logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.dashboard_frame.destroy()
            self.setup_login()

# ================== START APPLICATION ==================
if __name__ == "__main__":
    print("=" * 60)
    print("  🚀 CAJJONSUDE ENTERPRISE PAYROLL SYSTEM v2.0")
    print("=" * 60)
    print("  ✅ Initializing system...")
    print("  ✅ Loading modules...")
    print("  ✅ Connecting to database...")
    print("  ✅ Starting user interface...")
    print("=" * 60)
    
    app = ModernPayrollSystem()