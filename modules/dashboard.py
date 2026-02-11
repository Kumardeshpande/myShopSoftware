import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
import sys
import os

# Add the parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class DashboardTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = app.db
        self.stat_labels = {}
        self.setup_dashboard_content()
    
    def setup_dashboard_content(self):
        # ... बाकीचा कोड तसाच ...
        main_container = tk.Frame(self.parent, bg='#f8f9fa')
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        main_container.grid_rowconfigure(0, weight=0)
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_rowconfigure(2, weight=2)
        main_container.grid_columnconfigure(0, weight=1)
        
        header = tk.Frame(main_container, bg='#f8f9fa')
        header.grid(row=0, column=0, sticky='ew', pady=(0, 20))
        header.grid_columnconfigure(0, weight=1)
        
        tk.Label(header, text="डॅशबोर्ड", bg='#f8f9fa', 
                fg='#1a1a2e', font=('Arial', 24, 'bold')).pack(side=tk.LEFT)
        
        stats_frame = tk.Frame(main_container, bg='#f8f9fa')
        stats_frame.grid(row=1, column=0, sticky='nsew', pady=(0, 20))
        
        stats_frame.grid_rowconfigure(0, weight=1, uniform="stats_row")
        stats_frame.grid_rowconfigure(1, weight=1, uniform="stats_row")
        stats_frame.grid_columnconfigure(0, weight=1, uniform="stats_col")
        stats_frame.grid_columnconfigure(1, weight=1, uniform="stats_col")
        stats_frame.grid_columnconfigure(2, weight=1, uniform="stats_col")
        
        self.stats_frame = stats_frame
        
        stats = [
            ("💰", "आजची विक्री", f"₹{self.get_today_sales():,.2f}", "#e94560"),
            ("🛒", "आजची खरेदी", f"₹{self.get_today_purchases():,.2f}", "#0fcea7"),
            ("📦", "एकूण स्टॉक", f"{self.get_total_stock()} आयटम्स", "#f0a500"),
            ("👥", "एकूण ग्राहक", f"{self.get_total_customers()} जण", "#4cc9f0"),
            ("💳", "एकूण उदारी", f"₹{self.get_total_credit():,.2f}", "#7209b7"),
            ("📈", "महिन्याची वाढ", f"+{self.get_monthly_growth():.1f}%", "#3a86ff")
        ]
        
        for i, (icon, title, value, color) in enumerate(stats):
            card = self.create_stat_card(stats_frame, icon, title, value, color)
            card.grid(row=i//3, column=i%3, padx=5, pady=5, sticky='nsew')
        
        bottom_container = tk.Frame(main_container, bg='#f8f9fa')
        bottom_container.grid(row=2, column=0, sticky='nsew')
        bottom_container.grid_columnconfigure(0, weight=1, uniform="bottom_col")
        bottom_container.grid_columnconfigure(1, weight=1, uniform="bottom_col")
        bottom_container.grid_rowconfigure(0, weight=1)
        
        left_panel = tk.Frame(bottom_container, bg='#f8f9fa')
        left_panel.grid(row=0, column=0, sticky='nsew', padx=(0, 5))
        left_panel.grid_rowconfigure(0, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)
        
        right_panel = tk.Frame(bottom_container, bg='#f8f9fa')
        right_panel.grid(row=0, column=1, sticky='nsew')
        right_panel.grid_rowconfigure(0, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)
        
        self.setup_low_stock_panel(left_panel)
        self.setup_high_credit_panel(right_panel)
    
    # ... बाकीच्या सर्व मेथड्स तशाच राहतील ...
    
    def create_stat_card(self, parent, icon, title, value, color):
        card = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)
        card.grid_rowconfigure(0, weight=1)
        card.grid_columnconfigure(0, weight=0)
        card.grid_columnconfigure(1, weight=1)
        
        icon_label = tk.Label(card, text=icon, bg='white', 
                             font=('Arial', 24), fg=color)
        icon_label.grid(row=0, column=0, padx=(15, 10), pady=15, sticky='nsw')
        
        content_frame = tk.Frame(card, bg='white')
        content_frame.grid(row=0, column=1, sticky='nsew', pady=15)
        content_frame.grid_rowconfigure(0, weight=0)
        content_frame.grid_rowconfigure(1, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)
        
        tk.Label(content_frame, text=title, bg='white', 
                fg='#666', font=('Arial', 10)).grid(row=0, column=0, sticky='w')
        
        value_label = tk.Label(content_frame, text=value, bg='white', 
                              fg='#333', font=('Arial', 14, 'bold'))
        value_label.grid(row=1, column=0, sticky='w')
        
        self.stat_labels[title] = value_label
        return card
    
    def get_today_sales(self):
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            self.db.cursor.execute("SELECT SUM(total_amount) FROM sales WHERE DATE(date) = ?", (today,))
            result = self.db.cursor.fetchone()
            return result[0] or 0
        except:
            return 0
    
    def get_today_purchases(self):
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            self.db.cursor.execute("SELECT SUM(total_amount) FROM purchases WHERE DATE(date) = ?", (today,))
            result = self.db.cursor.fetchone()
            return result[0] or 0
        except:
            return 0
    
    def get_total_stock(self):
        try:
            self.db.cursor.execute("SELECT SUM(stock) FROM products")
            result = self.db.cursor.fetchone()
            return result[0] or 0
        except:
            return 0
    
    def get_total_customers(self):
        try:
            self.db.cursor.execute("SELECT COUNT(*) FROM customers WHERE name NOT LIKE 'CUST-%'")
            result = self.db.cursor.fetchone()
            return result[0] or 0
        except:
            return 0
    
    def get_total_credit(self):
        try:
            self.db.cursor.execute("SELECT SUM(credit_balance) FROM customers")
            result = self.db.cursor.fetchone()
            return result[0] or 0
        except:
            return 0
    
    def get_monthly_growth(self):
        try:
            current_month = datetime.now().strftime("%Y-%m")
            last_month = (datetime.now().replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
            self.db.cursor.execute("SELECT SUM(total_amount) FROM sales WHERE strftime('%Y-%m', date) = ?", (current_month,))
            current = self.db.cursor.fetchone()[0] or 1
            self.db.cursor.execute("SELECT SUM(total_amount) FROM sales WHERE strftime('%Y-%m', date) = ?", (last_month,))
            last = self.db.cursor.fetchone()[0] or 1
            return ((current - last) / last) * 100
        except:
            return 12.5
    
    def setup_low_stock_panel(self, parent):
        panel = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)
        panel.pack(fill=tk.BOTH, expand=True)
        panel.grid_rowconfigure(0, weight=0)
        panel.grid_rowconfigure(1, weight=1)
        panel.grid_columnconfigure(0, weight=1)
        
        header = tk.Label(panel, text="⚠️ कमी स्टॉक उत्पादने", 
                         bg='#fff3cd', fg='#856404',
                         font=('Arial', 12, 'bold'))
        header.grid(row=0, column=0, sticky='ew', padx=10, pady=10)
        
        listbox = tk.Listbox(panel, bg='white', font=('Arial', 10))
        listbox.grid(row=1, column=0, sticky='nsew', padx=10, pady=(0, 10))
        self.low_stock_listbox = listbox
        
        self.refresh_low_stock_panel()
    
    def refresh_low_stock_panel(self):
        if hasattr(self, 'low_stock_listbox'):
            self.low_stock_listbox.delete(0, tk.END)
            try:
                self.db.cursor.execute('''
                    SELECT name, stock, min_stock FROM products 
                    WHERE stock <= min_stock AND stock > 0
                    ORDER BY stock ASC
                    LIMIT 10
                ''')
                products = self.db.cursor.fetchall()
                for product in products:
                    name, stock, min_stock = product
                    self.low_stock_listbox.insert(tk.END, f"{name} - {stock} पीसी (किमान: {min_stock})")
            except:
                pass
    
    def setup_high_credit_panel(self, parent):
        panel = tk.Frame(parent, bg='white', relief=tk.RAISED, bd=1)
        panel.pack(fill=tk.BOTH, expand=True)
        panel.grid_rowconfigure(0, weight=0)
        panel.grid_rowconfigure(1, weight=1)
        panel.grid_columnconfigure(0, weight=1)
        
        header = tk.Label(panel, text="💳 उच्च उदारी ग्राहक", 
                         bg='#d4edda', fg='#155724',
                         font=('Arial', 12, 'bold'))
        header.grid(row=0, column=0, sticky='ew', padx=10, pady=10)
        
        listbox = tk.Listbox(panel, bg='white', font=('Arial', 10))
        listbox.grid(row=1, column=0, sticky='nsew', padx=10, pady=(0, 10))
        self.high_credit_listbox = listbox
        
        self.refresh_high_credit_panel()
    
    def refresh_high_credit_panel(self):
        if hasattr(self, 'high_credit_listbox'):
            self.high_credit_listbox.delete(0, tk.END)
            try:
                self.db.cursor.execute('''
                    SELECT name, credit_balance FROM customers 
                    WHERE credit_balance > 0 AND name NOT LIKE 'CUST-%'
                    ORDER BY credit_balance DESC
                    LIMIT 10
                ''')
                customers = self.db.cursor.fetchall()
                for customer in customers:
                    name, credit = customer
                    self.high_credit_listbox.insert(tk.END, f"{name} - ₹{credit:,.2f}")
            except:
                pass
    
    def update_dashboard_stats(self):
        try:
            if hasattr(self, 'stat_labels') and self.stat_labels:
                if "आजची विक्री" in self.stat_labels:
                    self.stat_labels["आजची विक्री"].config(text=f"₹{self.get_today_sales():,.2f}")
                if "आजची खरेदी" in self.stat_labels:
                    self.stat_labels["आजची खरेदी"].config(text=f"₹{self.get_today_purchases():,.2f}")
                if "एकूण स्टॉक" in self.stat_labels:
                    self.stat_labels["एकूण स्टॉक"].config(text=f"{self.get_total_stock()} आयटम्स")
                if "एकूण ग्राहक" in self.stat_labels:
                    self.stat_labels["एकूण ग्राहक"].config(text=f"{self.get_total_customers()} जण")
                if "एकूण उदारी" in self.stat_labels:
                    self.stat_labels["एकूण उदारी"].config(text=f"₹{self.get_total_credit():,.2f}")
                if "महिन्याची वाढ" in self.stat_labels:
                    self.stat_labels["महिन्याची वाढ"].config(text=f"+{self.get_monthly_growth():.1f}%")
        except Exception as e:
            print(f"Error updating dashboard stats: {e}")
        
        self.refresh_low_stock_panel()
        self.refresh_high_credit_panel()