import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sys
import os

# Add the current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db_manager import DatabaseManager
from modules.license_manager import LicenseManager, LicenseActivationWindow
from modules.login_window import LoginWindow
from modules.dashboard import DashboardTab
from modules.sales import SalesTab
from modules.purchases import PurchasesTab
from modules.stock import StockTab
from modules.accounts import AccountsTab
from modules.reports import ReportsTab
from modules.settings import SettingsTab


class ShopManagementApp:
    def __init__(self, username, user_type):
        self.username = username
        self.user_type = user_type
        self.root = tk.Tk()
        self.db = DatabaseManager()
        self.load_shop_info()
        
        self.root.title(f"{self.shop_name} आवृत्ती १.१.०")
        self.root.geometry("1400x750")
        self.root.state('zoomed')
        
        self.current_tab = 0
        self.sale_cart = []
        self.current_customer_id = None
        self.last_sale_id = None
        self.purchase_cart = []
        self.current_supplier_id = None
        self.last_purchase_id = None
        
        self.setup_ui()
        self.update_time_display()
        self.root.bind('<Return>', self.focus_next_widget)

    # ... बाकीचा कोड तसाच ...

    def focus_next_widget(self, event):
        event.widget.tk_focusNext().focus()
        return "break"

    def load_shop_info(self):
        try:
            self.db.cursor.execute("SELECT shop_name FROM shop_info LIMIT 1")
            result = self.db.cursor.fetchone()
            self.shop_name = result[0] if result else "माय शॉप"
        except:
            self.shop_name = "माय शॉप"

    def setup_ui(self):
        main_container = tk.Frame(self.root, bg='white')
        main_container.pack(fill=tk.BOTH, expand=True)
        
        self.setup_title_bar(main_container)
        self.setup_main_area(main_container)
        self.setup_status_bar()
        
        self.root.bind('<Control-q>', lambda e: self.root.quit())
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def setup_title_bar(self, parent):
        title_bar = tk.Frame(parent, bg='#1a1a2e', height=50)
        title_bar.pack(fill=tk.X, pady=(0, 2))
        
        left_frame = tk.Frame(title_bar, bg='#1a1a2e')
        left_frame.pack(side=tk.LEFT, padx=15)
        
        tk.Label(left_frame, text="🏪", bg='#1a1a2e', 
                fg='#e94560', font=('Arial', 24)).pack(side=tk.LEFT)
        
        shop_info = tk.Frame(left_frame, bg='#1a1a2e')
        shop_info.pack(side=tk.LEFT, padx=10)
        
        tk.Label(shop_info, text=self.shop_name, 
                bg='#1a1a2e', fg='white', 
                font=('Arial', 14, 'bold')).pack()
        tk.Label(shop_info, text="दुकान व्यवस्थापन सॉफ्टवेअर", 
                bg='#1a1a2e', fg='#e94560',
                font=('Arial', 12)).pack()
        
        center_frame = tk.Frame(title_bar, bg='#1a1a2e')
        center_frame.pack(side=tk.LEFT, expand=True)
        
        self.datetime_label = tk.Label(center_frame, 
                                      bg='#1a1a2e', fg='#f0a500',
                                      font=('Arial', 12))
        self.datetime_label.pack()
        
        right_frame = tk.Frame(title_bar, bg='#1a1a2e')
        right_frame.pack(side=tk.RIGHT, padx=15)
        
        tk.Label(right_frame, text=f"👤 {self.username}", 
                bg='#1a1a2e', fg='white',
                font=('Arial', 11)).pack(side=tk.RIGHT, padx=10)

    def setup_main_area(self, parent):
        notebook_frame = tk.Frame(parent, bg='white')
        notebook_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Custom.TNotebook', 
                       background='#16213e', 
                       borderwidth=0)
        style.configure('Custom.TNotebook.Tab', 
                       background='#0f3460', 
                       foreground='white',
                       padding=[15, 5],
                       font=('Arial', 10, 'bold'))
        style.map('Custom.TNotebook.Tab', 
                 background=[('selected', '#e94560')],
                 foreground=[('selected', 'white')])
        
        self.notebook = ttk.Notebook(notebook_frame, style='Custom.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        self.create_tabs()
        self.notebook.bind('<<NotebookTabChanged>>', self.on_tab_changed)

    def create_tabs(self):
        # Dashboard Tab
        dashboard_frame = tk.Frame(self.notebook, bg='#f8f9fa')
        self.notebook.add(dashboard_frame, text="  डॅशबोर्ड  ")
        self.dashboard_tab = DashboardTab(dashboard_frame, self)
        
        # Sales Tab
        sales_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(sales_frame, text="  नवीन विक्री  ")
        self.sales_tab = SalesTab(sales_frame, self)
        
        # Purchases Tab
        purchase_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(purchase_frame, text="  नवीन खरेदी  ")
        self.purchases_tab = PurchasesTab(purchase_frame, self)
        
        # Stock Tab
        stock_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(stock_frame, text="  स्टॉक व्यवस्थापन  ")
        self.stock_tab = StockTab(stock_frame, self)
        
        # Accounts Tab
        accounts_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(accounts_frame, text="  खाते व्यवस्थापन  ")
        self.accounts_tab = AccountsTab(accounts_frame, self)
        
        # Reports Tab
        reports_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(reports_frame, text="  अहवाल  ")
        self.reports_tab = ReportsTab(reports_frame, self)
        
        # Settings Tab
        settings_frame = tk.Frame(self.notebook, bg='white')
        self.notebook.add(settings_frame, text="  सेटिंग  ")
        self.settings_tab = SettingsTab(settings_frame, self)

    def on_tab_changed(self, event):
        self.current_tab = self.notebook.index(self.notebook.select())
        
        if self.current_tab == 0:  # Dashboard
            if hasattr(self, 'dashboard_tab'):
                self.dashboard_tab.update_dashboard_stats()
                self.dashboard_tab.refresh_low_stock_panel()
                self.dashboard_tab.refresh_high_credit_panel()
        elif self.current_tab == 1:  # Sales
            if hasattr(self, 'sales_tab'):
                self.sales_tab.refresh_sales_tab()
        elif self.current_tab == 2:  # Purchases
            if hasattr(self, 'purchases_tab'):
                self.purchases_tab.refresh_purchases_tab()
        elif self.current_tab == 3:  # Stock
            if hasattr(self, 'stock_tab'):
                self.stock_tab.refresh_stock_tab()
        elif self.current_tab == 4:  # Accounts
            if hasattr(self, 'accounts_tab'):
                self.accounts_tab.refresh_accounts_tab()
        elif self.current_tab == 5:  # Reports
            if hasattr(self, 'reports_tab'):
                self.reports_tab.refresh_reports_tab()
        elif self.current_tab == 6:  # Settings
            if hasattr(self, 'settings_tab'):
                self.settings_tab.refresh_settings_tab()

    def refresh_all_tabs(self):
        """Refresh all tabs when transaction completes"""
        if self.current_tab == 0:
            if hasattr(self, 'dashboard_tab'):
                self.dashboard_tab.update_dashboard_stats()
        elif self.current_tab == 1:
            if hasattr(self, 'sales_tab'):
                self.sales_tab.refresh_sales_tab()
        elif self.current_tab == 2:
            if hasattr(self, 'purchases_tab'):
                self.purchases_tab.refresh_purchases_tab()
        elif self.current_tab == 3:
            if hasattr(self, 'stock_tab'):
                self.stock_tab.refresh_stock_tab()
        elif self.current_tab == 4:
            if hasattr(self, 'accounts_tab'):
                self.accounts_tab.refresh_accounts_tab()
        elif self.current_tab == 5:
            if hasattr(self, 'reports_tab'):
                self.reports_tab.refresh_reports_tab()
        elif self.current_tab == 6:
            if hasattr(self, 'settings_tab'):
                self.settings_tab.refresh_settings_tab()

    def setup_status_bar(self):
        status_bar = tk.Frame(self.root, bg='#f8f9fa', height=30)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        
        tk.Label(status_bar, text="© 2023 माझे दुकान - सर्व हक्क राखीव", 
                bg='#f8f9fa', fg='#666', font=('Arial', 9)).pack(side=tk.RIGHT, padx=10)
        
        self.status_label = tk.Label(status_bar, text="तयार", bg='#f8f9fa', fg='#0fcea7', font=('Arial', 9))
        self.status_label.pack(side=tk.LEFT, padx=10)

    def update_time_display(self):
        now = datetime.now()
        date_str = now.strftime("%d/%m/%Y")
        time_str = now.strftime("%H:%M:%S")
        self.datetime_label.config(text=f"📅 {date_str} ⏰ {time_str}")
        self.root.after(1000, self.update_time_display)

    def on_closing(self):
        if messagebox.askokcancel("बाहेर पडा", "तुम्हाला प्रोग्राम बंद करायचे आहे का?"):
            self.db.conn.close()
            self.root.destroy()

    def center_dialog(self, dialog):
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')

    def show_messagebox(self, title, message):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("400x200")
        dialog.configure(bg='white')
        dialog.transient(self.root)
        dialog.grab_set()
        self.center_dialog(dialog)
        
        tk.Label(dialog, text=message, bg='white', font=('Arial', 12), wraplength=350).pack(pady=30, padx=20)
        ok_button = tk.Button(dialog, text="OK", bg='#0fcea7', fg='white',
                            font=('Arial', 12), width=15, command=dialog.destroy)
        ok_button.pack(pady=20)
        
        dialog.bind('<Return>', lambda e: dialog.destroy())
        dialog.bind('<Escape>', lambda e: dialog.destroy())

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    license_manager = LicenseManager()
    if license_manager.check_license():
        db = DatabaseManager()
        login_window = LoginWindow(db)
        login_window.run()