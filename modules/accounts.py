import tkinter as tk
from tkinter import ttk
from tkcalendar import DateEntry
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class AccountsTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = app.db
        self.setup_accounts_content()
    
    # ... बाकीचा कोड तसाच ...
    
    def setup_accounts_content(self):
        main_container = tk.Frame(self.parent, bg='white')
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        header_frame = tk.Frame(main_container, bg='white')
        header_frame.pack(fill=tk.X, pady=(0, 15), padx=10)
        tk.Label(header_frame, text="💳 खाते व्यवस्थापन", 
                font=('Arial', 20, 'bold'), bg='white').pack(side=tk.LEFT)
        
        self.accounts_notebook = ttk.Notebook(main_container)
        self.accounts_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Transactions Tab
        transactions_tab = tk.Frame(self.accounts_notebook, bg='white')
        self.accounts_notebook.add(transactions_tab, text="व्यवहार")
        self.setup_transactions_tab(transactions_tab)
        
        # Credit Transactions Tab
        credit_transactions_tab = tk.Frame(self.accounts_notebook, bg='white')
        self.accounts_notebook.add(credit_transactions_tab, text="उधारी व्यवहार")
        self.setup_credit_transactions_tab(credit_transactions_tab)
        
        # Manual Credit Tab
        manual_credit_tab = tk.Frame(self.accounts_notebook, bg='white')
        self.accounts_notebook.add(manual_credit_tab, text="मॅन्युअल उदारी")
        self.setup_manual_credit_tab(manual_credit_tab)
    
    def setup_transactions_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Filter Frame
        filter_frame = tk.LabelFrame(main_frame, text="शोध फिल्टर", bg='white', font=('Arial', 10, 'bold'))
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Transaction Type
        tk.Label(filter_frame, text="व्यवहार प्रकार:", bg='white', font=('Arial', 9)).grid(row=0, column=0, padx=5, pady=5)
        self.transaction_type_filter = ttk.Combobox(filter_frame, 
                                                   values=['सर्व', 'विक्री', 'खरेदी', 'उधारी जमा', 'मॅन्युअल उधारी'], 
                                                   width=20, font=('Arial', 9), state='readonly')
        self.transaction_type_filter.grid(row=0, column=1, padx=5, pady=5)
        self.transaction_type_filter.current(0)
        self.transaction_type_filter.bind('<<ComboboxSelected>>', lambda e: self.update_contact_filter())
        
        # Contact
        tk.Label(filter_frame, text="संपर्क:", bg='white', font=('Arial', 9)).grid(row=0, column=2, padx=5, pady=5)
        self.contact_filter = ttk.Combobox(filter_frame, width=20, font=('Arial', 9))
        self.contact_filter.grid(row=0, column=3, padx=5, pady=5)
        self.contact_filter.bind('<Return>', lambda e: self.from_date_filter.focus())
        
        # From Date
        tk.Label(filter_frame, text="तारीख पासून:", bg='white', font=('Arial', 9)).grid(row=1, column=0, padx=5, pady=5)
        self.from_date_filter = DateEntry(filter_frame, width=15, font=('Arial', 9), date_pattern='dd/mm/yyyy')
        self.from_date_filter.grid(row=1, column=1, padx=5, pady=5)
        self.from_date_filter.bind('<Return>', lambda e: self.to_date_filter.focus())
        
        # To Date
        tk.Label(filter_frame, text="तारीख पर्यंत:", bg='white', font=('Arial', 9)).grid(row=1, column=2, padx=5, pady=5)
        self.to_date_filter = DateEntry(filter_frame, width=15, font=('Arial', 9), date_pattern='dd/mm/yyyy')
        self.to_date_filter.grid(row=1, column=3, padx=5, pady=5)
        self.to_date_filter.bind('<Return>', lambda e: self.search_transactions())
        
        # Search Button
        search_btn = tk.Button(filter_frame, text="🔍 शोधा", bg='#3a86ff', fg='white',
                              font=('Arial', 9), command=self.search_transactions)
        search_btn.grid(row=1, column=4, padx=5, pady=5)
        
        # Table Frame
        table_frame = tk.Frame(main_frame, bg='white')
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('बिल क्र.', 'तारीख', 'प्रकार', 'संपर्क', 'एकूण', 'सवलत', 'जमा', 'उर्वरित', 'पेमेंट मोड', 'स्थिती')
        self.transactions_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        column_widths = [100, 120, 80, 150, 80, 70, 80, 80, 100, 80]
        for i, (col, width) in enumerate(zip(columns, column_widths)):
            self.transactions_tree.heading(col, text=col)
            self.transactions_tree.column(col, width=width, anchor='center')
        
        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.transactions_tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.transactions_tree.xview)
        self.transactions_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.transactions_tree.grid(row=0, column=0, sticky='nsew')
        scrollbar_y.grid(row=0, column=1, sticky='ns')
        scrollbar_x.grid(row=1, column=0, sticky='ew')
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Status Frame
        status_frame = tk.Frame(main_frame, bg='white')
        status_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(status_frame, text="एकूण व्यवहार:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT, padx=20)
        self.total_transactions_label = tk.Label(status_frame, text="₹0.00", bg='white', font=('Arial', 10, 'bold'), fg='#0fcea7')
        self.total_transactions_label.pack(side=tk.LEFT, padx=5)
        
        tk.Label(status_frame, text="एकूण उदारी:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT, padx=20)
        self.total_transactions_credit_label = tk.Label(status_frame, text="₹0.00", bg='white', font=('Arial', 10, 'bold'), fg='#e94560')
        self.total_transactions_credit_label.pack(side=tk.LEFT, padx=5)
        
        self.update_contact_filter()
        self.search_transactions()
    
    def update_contact_filter(self):
        transaction_type = self.transaction_type_filter.get()
        self.contact_filter.set('')
        
        try:
            contacts = []
            
            if transaction_type in ['सर्व', 'विक्री', 'उधारी जमा', 'मॅन्युअल उधारी']:
                self.db.cursor.execute("""
                    SELECT DISTINCT customer_name 
                    FROM sales 
                    WHERE customer_name IS NOT NULL 
                    AND customer_name != ''
                    AND customer_name NOT LIKE 'CUST-%'
                """)
                sales_contacts = [row[0] for row in self.db.cursor.fetchall()]
                contacts.extend(sales_contacts)
            
            if transaction_type in ['सर्व', 'खरेदी', 'उधारी जमा', 'मॅन्युअल उधारी']:
                self.db.cursor.execute("""
                    SELECT DISTINCT supplier_name 
                    FROM purchases 
                    WHERE supplier_name IS NOT NULL 
                    AND supplier_name != ''
                """)
                purchase_contacts = [row[0] for row in self.db.cursor.fetchall()]
                contacts.extend(purchase_contacts)
            
            if contacts:
                unique_contacts = sorted(set([c for c in contacts if c]))
                self.contact_filter['values'] = unique_contacts
            else:
                self.contact_filter['values'] = []
        except Exception as e:
            print(f"Error updating contact filter: {str(e)}")
            self.contact_filter['values'] = []
    
    def search_transactions(self):
        for item in self.transactions_tree.get_children():
            self.transactions_tree.delete(item)
        
        transaction_type = self.transaction_type_filter.get()
        contact = self.contact_filter.get()
        from_date = self.from_date_filter.get_date().strftime("%Y-%m-%d")
        to_date = self.to_date_filter.get_date().strftime("%Y-%m-%d")
        
        try:
            total_amount = 0
            total_credit = 0
            
            # Sales Transactions
            if transaction_type in ['सर्व', 'विक्री', 'उधारी जमा', 'मॅन्युअल उधारी']:
                sales_query = """
                    SELECT invoice_no, date, customer_name, total_amount, 
                           discount_amount, paid_amount, balance_amount, 
                           payment_mode, status, transaction_type
                    FROM sales 
                    WHERE 1=1
                """
                sales_params = []
                
                if transaction_type == 'विक्री':
                    sales_query += " AND transaction_type = 'विक्री'"
                elif transaction_type == 'उधारी जमा':
                    sales_query += " AND transaction_type = 'पेमेंट'"
                elif transaction_type == 'मॅन्युअल उधारी':
                    sales_query += " AND transaction_type = 'मॅन्युअल उधारी'"
                elif transaction_type == 'सर्व':
                    sales_query += " AND transaction_type IN ('विक्री', 'पेमेंट', 'मॅन्युअल उधारी')"
                
                if from_date:
                    sales_query += " AND DATE(date) >= ?"
                    sales_params.append(from_date)
                if to_date:
                    sales_query += " AND DATE(date) <= ?"
                    sales_params.append(to_date)
                if contact:
                    sales_query += " AND customer_name = ?"
                    sales_params.append(contact)
                
                sales_query += " ORDER BY date DESC"
                
                self.db.cursor.execute(sales_query, sales_params)
                sales_transactions = self.db.cursor.fetchall()
                
                for trans in sales_transactions:
                    invoice_no, date_str, contact_name, total, discount, paid, balance, payment_mode, status, original_type = trans
                    
                    display_type = 'विक्री'
                    if original_type == 'पेमेंट':
                        display_type = 'उधारी जमा'
                    elif original_type == 'मॅन्युअल उधारी':
                        display_type = 'मॅन्युअल उधारी'
                    
                    try:
                        date_obj = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
                        formatted_date = date_obj.strftime("%d/%m/%Y %H:%M")
                    except:
                        formatted_date = date_str
                    
                    balance_value = float(balance) if balance else 0
                    discount_value = float(discount) if discount else 0
                    
                    values = (
                        invoice_no,
                        formatted_date,
                        display_type,
                        contact_name if contact_name else "-",
                        f"₹{float(total):.2f}" if total else "₹0.00",
                        f"₹{discount_value:.2f}",
                        f"₹{float(paid):.2f}" if paid else "₹0.00",
                        f"₹{balance_value:.2f}",
                        payment_mode if payment_mode else "-",
                        status if status else "-"
                    )
                    
                    self.transactions_tree.insert('', tk.END, values=values)
                    total_amount += float(total) if total else 0
                    
                    if balance_value > 0:
                        total_credit += balance_value
            
            # Purchase Transactions
            if transaction_type in ['सर्व', 'खरेदी', 'उधारी जमा', 'मॅन्युअल उधारी']:
                purchases_query = """
                    SELECT invoice_no, date, supplier_name, total_amount, 
                           paid_amount, balance_amount, payment_mode, status, transaction_type
                    FROM purchases 
                    WHERE 1=1
                """
                purchases_params = []
                
                if transaction_type == 'खरेदी':
                    purchases_query += " AND transaction_type = 'खरेदी'"
                elif transaction_type == 'उधारी जमा':
                    purchases_query += " AND transaction_type = 'पेमेंट'"
                elif transaction_type == 'मॅन्युअल उधारी':
                    purchases_query += " AND transaction_type = 'मॅन्युअल उधारी'"
                elif transaction_type == 'सर्व':
                    purchases_query += " AND transaction_type IN ('खरेदी', 'पेमेंट', 'मॅन्युअल उधारी')"
                
                if from_date:
                    purchases_query += " AND DATE(date) >= ?"
                    purchases_params.append(from_date)
                if to_date:
                    purchases_query += " AND DATE(date) <= ?"
                    purchases_params.append(to_date)
                if contact:
                    purchases_query += " AND supplier_name = ?"
                    purchases_params.append(contact)
                
                purchases_query += " ORDER BY date DESC"
                
                self.db.cursor.execute(purchases_query, purchases_params)
                purchases_transactions = self.db.cursor.fetchall()
                
                for trans in purchases_transactions:
                    invoice_no, date_str, contact_name, total, paid, balance, payment_mode, status, original_type = trans
                    
                    display_type = 'खरेदी'
                    if original_type == 'पेमेंट':
                        display_type = 'उधारी जमा'
                    elif original_type == 'मॅन्युअल उधारी':
                        display_type = 'मॅन्युअल उधारी'
                    
                    try:
                        date_obj = datetime.strptime(date_str, "%Y-%m-%d %H:%M:%S")
                        formatted_date = date_obj.strftime("%d/%m/%Y %H:%M")
                    except:
                        formatted_date = date_str
                    
                    balance_value = float(balance) if balance else 0
                    discount_value = 0
                    
                    values = (
                        invoice_no,
                        formatted_date,
                        display_type,
                        contact_name if contact_name else "-",
                        f"₹{float(total):.2f}" if total else "₹0.00",
                        f"₹{discount_value:.2f}",
                        f"₹{float(paid):.2f}" if paid else "₹0.00",
                        f"₹{balance_value:.2f}",
                        payment_mode if payment_mode else "-",
                        status if status else "-"
                    )
                    
                    self.transactions_tree.insert('', tk.END, values=values)
                    total_amount += float(total) if total else 0
                    
                    if balance_value > 0:
                        total_credit += balance_value
            
            self.total_transactions_label.config(text=f"₹{total_amount:.2f}")
            self.total_transactions_credit_label.config(text=f"₹{total_credit:.2f}")
            
        except Exception as e:
            print(f"Error searching transactions: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def setup_credit_transactions_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        container = tk.Frame(main_frame, bg='white')
        container.pack(fill=tk.BOTH, expand=True)
        
        # Left Frame - Customer Credit
        left_frame = tk.Frame(container, bg='white')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        customer_frame = tk.LabelFrame(left_frame, text="ग्राहक उधारी", bg='white', font=('Arial', 12, 'bold'))
        customer_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Customer Search
        customer_search_frame = tk.Frame(customer_frame, bg='white')
        customer_search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(customer_search_frame, text="शोध:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT)
        
        self.customer_credit_search = tk.Entry(customer_search_frame, width=15, font=('Arial', 10))
        self.customer_credit_search.pack(side=tk.LEFT, padx=5)
        self.customer_credit_search.bind('<KeyRelease>', lambda e: self.search_customer_credit())
        
        tk.Label(customer_search_frame, text="पासून:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT, padx=(10, 5))
        
        self.cust_from_date = DateEntry(customer_search_frame, width=12, font=('Arial', 9), date_pattern='dd/mm/yyyy')
        self.cust_from_date.pack(side=tk.LEFT, padx=5)
        
        tk.Label(customer_search_frame, text="पर्यंत:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT, padx=(10, 5))
        
        self.cust_to_date = DateEntry(customer_search_frame, width=12, font=('Arial', 9), date_pattern='dd/mm/yyyy')
        self.cust_to_date.pack(side=tk.LEFT, padx=5)
        
        search_btn = tk.Button(customer_search_frame, text="🔍 शोधा", bg='#3a86ff', fg='white',
                              font=('Arial', 10), command=self.search_customer_credit)
        search_btn.pack(side=tk.LEFT, padx=5)
        
        # Customer Credit Tree
        customer_credit_tree_frame = tk.Frame(customer_frame, bg='white')
        customer_credit_tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        columns = ('नाव', 'एकूण उधारी', 'जमा', 'बाकी')
        self.customer_credit_tree = ttk.Treeview(customer_credit_tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.customer_credit_tree.heading(col, text=col)
            self.customer_credit_tree.column(col, width=150, anchor='center')
        
        self.customer_credit_tree.bind('<Double-1>', self.open_customer_credit_payment_form)
        
        scrollbar = ttk.Scrollbar(customer_credit_tree_frame, orient=tk.VERTICAL, command=self.customer_credit_tree.yview)
        self.customer_credit_tree.configure(yscrollcommand=scrollbar.set)
        
        self.customer_credit_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Right Frame - Supplier Credit
        right_frame = tk.Frame(container, bg='white')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        supplier_frame = tk.LabelFrame(right_frame, text="पुरवठादार उधारी", bg='white', font=('Arial', 12, 'bold'))
        supplier_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Supplier Search
        supplier_search_frame = tk.Frame(supplier_frame, bg='white')
        supplier_search_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(supplier_search_frame, text="शोध:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT)
        
        self.supplier_credit_search = tk.Entry(supplier_search_frame, width=15, font=('Arial', 10))
        self.supplier_credit_search.pack(side=tk.LEFT, padx=5)
        self.supplier_credit_search.bind('<KeyRelease>', lambda e: self.search_supplier_credit())
        
        tk.Label(supplier_search_frame, text="पासून:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT, padx=(10, 5))
        
        self.supp_from_date = DateEntry(supplier_search_frame, width=12, font=('Arial', 9), date_pattern='dd/mm/yyyy')
        self.supp_from_date.pack(side=tk.LEFT, padx=5)
        
        tk.Label(supplier_search_frame, text="पर्यंत:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT, padx=(10, 5))
        
        self.supp_to_date = DateEntry(supplier_search_frame, width=12, font=('Arial', 9), date_pattern='dd/mm/yyyy')
        self.supp_to_date.pack(side=tk.LEFT, padx=5)
        
        search_btn2 = tk.Button(supplier_search_frame, text="🔍 शोधा", bg='#3a86ff', fg='white',
                               font=('Arial', 10), command=self.search_supplier_credit)
        search_btn2.pack(side=tk.LEFT, padx=5)
        
        # Supplier Credit Tree
        supplier_credit_tree_frame = tk.Frame(supplier_frame, bg='white')
        supplier_credit_tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        columns = ('नाव', 'एकूण उधारी', 'जमा', 'बाकी')
        self.supplier_credit_tree = ttk.Treeview(supplier_credit_tree_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.supplier_credit_tree.heading(col, text=col)
            self.supplier_credit_tree.column(col, width=150, anchor='center')
        
        self.supplier_credit_tree.bind('<Double-1>', self.open_supplier_credit_payment_form)
        
        scrollbar2 = ttk.Scrollbar(supplier_credit_tree_frame, orient=tk.VERTICAL, command=self.supplier_credit_tree.yview)
        self.supplier_credit_tree.configure(yscrollcommand=scrollbar2.set)
        
        self.supplier_credit_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar2.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.load_customer_credit_data()
        self.load_supplier_credit_data()
    
    def load_customer_credit_data(self):
        try:
            for item in self.customer_credit_tree.get_children():
                self.customer_credit_tree.delete(item)
            
            # Get from sales table
            self.db.cursor.execute('''
                SELECT customer_name, 
                       SUM(balance_amount) as total_credit,
                       SUM(paid_amount) as total_paid,
                       SUM(total_amount) as total_bill
                FROM sales 
                WHERE customer_name NOT LIKE 'CUST-%' 
                AND balance_amount > 0
                GROUP BY customer_name
                ORDER BY customer_name
            ''')
            customers = self.db.cursor.fetchall()
            
            # Get from customers table
            self.db.cursor.execute('''
                SELECT name, credit_balance 
                FROM customers 
                WHERE credit_balance > 0 
                AND name NOT LIKE 'CUST-%'
            ''')
            db_customers = self.db.cursor.fetchall()
            
            # Combine data
            customer_dict = {}
            for customer in customers:
                name, total_credit, total_paid, total_bill = customer
                if total_credit > 0:
                    customer_dict[name] = {
                        'total_credit': total_credit,
                        'total_paid': total_paid or 0,
                        'balance': total_credit,
                        'total_bill': total_bill or 0
                    }
            
            for customer in db_customers:
                name, credit_balance = customer
                if credit_balance > 0:
                    if name in customer_dict:
                        customer_dict[name]['total_credit'] = credit_balance
                        customer_dict[name]['balance'] = credit_balance
                    else:
                        customer_dict[name] = {
                            'total_credit': credit_balance,
                            'total_paid': 0,
                            'balance': credit_balance,
                            'total_bill': 0
                        }
            
            for name, data in customer_dict.items():
                if data['balance'] > 0:
                    values = (
                        name,
                        f"₹{data['total_credit']:.2f}",
                        f"₹{data['total_paid']:.2f}",
                        f"₹{data['balance']:.2f}"
                    )
                    self.customer_credit_tree.insert('', tk.END, values=values)
        except Exception as e:
            print(f"Error loading customer credit data: {str(e)}")
    
    def search_customer_credit(self):
        search_text = self.customer_credit_search.get().strip()
        from_date = self.cust_from_date.get_date().strftime("%Y-%m-%d")
        to_date = self.cust_to_date.get_date().strftime("%Y-%m-%d")
        
        for item in self.customer_credit_tree.get_children():
            self.customer_credit_tree.delete(item)
        
        try:
            query = '''
                SELECT customer_name, 
                       SUM(balance_amount) as total_credit,
                       SUM(paid_amount) as total_paid,
                       SUM(total_amount) as total_bill
                FROM sales 
                WHERE customer_name NOT LIKE 'CUST-%' 
                AND balance_amount > 0
            '''
            params = []
            
            if search_text:
                query += " AND customer_name LIKE ?"
                params.append(f'%{search_text}%')
            if from_date:
                query += " AND DATE(date) >= ?"
                params.append(from_date)
            if to_date:
                query += " AND DATE(date) <= ?"
                params.append(to_date)
            
            query += " GROUP BY customer_name ORDER BY customer_name"
            
            self.db.cursor.execute(query, params)
            customers = self.db.cursor.fetchall()
            
            customer_query = '''
                SELECT name, credit_balance 
                FROM customers 
                WHERE credit_balance > 0 
                AND name NOT LIKE 'CUST-%'
            '''
            customer_params = []
            if search_text:
                customer_query += " AND name LIKE ?"
                customer_params.append(f'%{search_text}%')
            
            self.db.cursor.execute(customer_query, customer_params)
            db_customers = self.db.cursor.fetchall()
            
            customer_dict = {}
            for customer in customers:
                name, total_credit, total_paid, total_bill = customer
                if total_credit > 0:
                    customer_dict[name] = {
                        'total_credit': total_credit,
                        'total_paid': total_paid or 0,
                        'balance': total_credit,
                        'total_bill': total_bill or 0
                    }
            
            for customer in db_customers:
                name, credit_balance = customer
                if credit_balance > 0:
                    if name in customer_dict:
                        customer_dict[name]['total_credit'] = credit_balance
                        customer_dict[name]['balance'] = credit_balance
                    else:
                        customer_dict[name] = {
                            'total_credit': credit_balance,
                            'total_paid': 0,
                            'balance': credit_balance,
                            'total_bill': 0
                        }
            
            for name, data in customer_dict.items():
                if data['balance'] > 0:
                    values = (
                        name,
                        f"₹{data['total_credit']:.2f}",
                        f"₹{data['total_paid']:.2f}",
                        f"₹{data['balance']:.2f}"
                    )
                    self.customer_credit_tree.insert('', tk.END, values=values)
        except Exception as e:
            print(f"Error searching customer credit: {str(e)}")
    
    def open_customer_credit_payment_form(self, event):
        item = self.customer_credit_tree.selection()
        if not item:
            return
        
        values = self.customer_credit_tree.item(item, 'values')
        if not values:
            return
        
        customer_name = values[0]
        total_credit = float(values[1].replace('₹', '').replace(',', ''))
        paid = float(values[2].replace('₹', '').replace(',', ''))
        balance = float(values[3].replace('₹', '').replace(',', ''))
        
        dialog = tk.Toplevel(self.app.root)
        dialog.title("ग्राहक उधारी जमा")
        dialog.geometry("450x350")
        dialog.configure(bg='white')
        dialog.transient(self.app.root)
        dialog.grab_set()
        self.app.center_dialog(dialog)
        
        tk.Label(dialog, text="ग्राहक उधारी जमा", font=('Arial', 14, 'bold'), bg='white').pack(pady=10)
        
        form_frame = tk.Frame(dialog, bg='white')
        form_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Customer
        tk.Label(form_frame, text="ग्राहक:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        tk.Label(form_frame, text=customer_name, bg='white', font=('Arial', 10, 'bold')).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Total Credit
        tk.Label(form_frame, text="एकूण उधारी:", bg='white', font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='w')
        tk.Label(form_frame, text=f"₹{total_credit:.2f}", bg='white', font=('Arial', 10, 'bold')).grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Already Paid
        tk.Label(form_frame, text="आधी जमा:", bg='white', font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='w')
        tk.Label(form_frame, text=f"₹{paid:.2f}", bg='white', font=('Arial', 10)).grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Balance
        tk.Label(form_frame, text="बाकी:", bg='white', font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='w')
        tk.Label(form_frame, text=f"₹{balance:.2f}", bg='white', font=('Arial', 10, 'bold'), fg='#e94560').grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Amount
        tk.Label(form_frame, text="जमा रक्कम:", bg='white', font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='w')
        amount_entry = tk.Entry(form_frame, width=15, font=('Arial', 10))
        amount_entry.grid(row=4, column=1, padx=5, pady=5, sticky='w')
        amount_entry.insert(0, str(balance))
        
        # Payment Mode
        tk.Label(form_frame, text="मोड:", bg='white', font=('Arial', 10)).grid(row=5, column=0, padx=5, pady=5, sticky='w')
        payment_mode = ttk.Combobox(form_frame, values=['रोख', 'बँक'], width=15, font=('Arial', 10))
        payment_mode.grid(row=5, column=1, padx=5, pady=5, sticky='w')
        payment_mode.current(0)
        
        def save_payment():
            try:
                amount = float(amount_entry.get())
                if amount <= 0:
                    self.app.show_messagebox("त्रुटी", "रक्कम ० पेक्षा जास्त असावी")
                    return
                if amount > balance:
                    self.app.show_messagebox("त्रुटी", f"रक्कम बाकीपेक्षा ({balance:.2f}) जास्त असू शकत नाही")
                    return
                
                # Update customer credit
                self.db.cursor.execute('''
                    UPDATE customers SET credit_balance = credit_balance - ? 
                    WHERE name = ?
                ''', (amount, customer_name))
                
                # Insert payment record
                self.db.cursor.execute('''
                    INSERT INTO sales (invoice_no, customer_name, date, total_amount, 
                                     discount_amount, discount_type, paid_amount, 
                                     balance_amount, payment_mode, status, transaction_type)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    f"PAY-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    customer_name,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    0,
                    0,
                    '₹',
                    amount,
                    -amount,
                    payment_mode.get(),
                    'पूर्ण',
                    'पेमेंट'
                ))
                
                self.db.conn.commit()
                dialog.destroy()
                self.load_customer_credit_data()
            except ValueError:
                self.app.show_messagebox("त्रुटी", "कृपया वैध रक्कम प्रविष्ट करा")
            except Exception as e:
                self.app.show_messagebox("त्रुटी", f"उधारी जमा त्रुटी: {str(e)}")
        
        button_frame = tk.Frame(dialog, bg='white')
        button_frame.pack(pady=20)
        
        save_btn = tk.Button(button_frame, text="💰 उधारी जमा करा", bg='#0fcea7', fg='white',
                           font=('Arial', 12, 'bold'), command=save_payment)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        cancel_btn = tk.Button(button_frame, text="रद्द करा", bg='#e94560', fg='white',
                             font=('Arial', 12), command=dialog.destroy)
        cancel_btn.pack(side=tk.LEFT, padx=10)
    
    def load_supplier_credit_data(self):
        try:
            for item in self.supplier_credit_tree.get_children():
                self.supplier_credit_tree.delete(item)
            
            # Get from purchases table
            self.db.cursor.execute('''
                SELECT supplier_name, 
                       SUM(balance_amount) as total_credit,
                       SUM(paid_amount) as total_paid,
                       SUM(total_amount) as total_bill
                FROM purchases 
                WHERE balance_amount > 0
                GROUP BY supplier_name
                ORDER BY supplier_name
            ''')
            suppliers = self.db.cursor.fetchall()
            
            # Get from suppliers table
            self.db.cursor.execute('''
                SELECT name, credit_balance 
                FROM suppliers 
                WHERE credit_balance > 0
            ''')
            db_suppliers = self.db.cursor.fetchall()
            
            # Combine data
            supplier_dict = {}
            for supplier in suppliers:
                name, total_credit, total_paid, total_bill = supplier
                if total_credit > 0:
                    supplier_dict[name] = {
                        'total_credit': total_credit,
                        'total_paid': total_paid or 0,
                        'balance': total_credit,
                        'total_bill': total_bill or 0
                    }
            
            for supplier in db_suppliers:
                name, credit_balance = supplier
                if credit_balance > 0:
                    if name in supplier_dict:
                        supplier_dict[name]['total_credit'] = credit_balance
                        supplier_dict[name]['balance'] = credit_balance
                    else:
                        supplier_dict[name] = {
                            'total_credit': credit_balance,
                            'total_paid': 0,
                            'balance': credit_balance,
                            'total_bill': 0
                        }
            
            for name, data in supplier_dict.items():
                if data['balance'] > 0:
                    values = (
                        name,
                        f"₹{data['total_credit']:.2f}",
                        f"₹{data['total_paid']:.2f}",
                        f"₹{data['balance']:.2f}"
                    )
                    self.supplier_credit_tree.insert('', tk.END, values=values)
        except Exception as e:
            print(f"Error loading supplier credit data: {str(e)}")
    
    def search_supplier_credit(self):
        search_text = self.supplier_credit_search.get().strip()
        from_date = self.supp_from_date.get_date().strftime("%Y-%m-%d")
        to_date = self.supp_to_date.get_date().strftime("%Y-%m-%d")
        
        for item in self.supplier_credit_tree.get_children():
            self.supplier_credit_tree.delete(item)
        
        try:
            query = '''
                SELECT supplier_name, 
                       SUM(balance_amount) as total_credit,
                       SUM(paid_amount) as total_paid,
                       SUM(total_amount) as total_bill
                FROM purchases 
                WHERE balance_amount > 0
            '''
            params = []
            
            if search_text:
                query += " AND supplier_name LIKE ?"
                params.append(f'%{search_text}%')
            if from_date:
                query += " AND DATE(date) >= ?"
                params.append(from_date)
            if to_date:
                query += " AND DATE(date) <= ?"
                params.append(to_date)
            
            query += " GROUP BY supplier_name ORDER BY supplier_name"
            
            self.db.cursor.execute(query, params)
            suppliers = self.db.cursor.fetchall()
            
            supplier_query = '''
                SELECT name, credit_balance 
                FROM suppliers 
                WHERE credit_balance > 0
            '''
            supplier_params = []
            if search_text:
                supplier_query += " AND name LIKE ?"
                supplier_params.append(f'%{search_text}%')
            
            self.db.cursor.execute(supplier_query, supplier_params)
            db_suppliers = self.db.cursor.fetchall()
            
            supplier_dict = {}
            for supplier in suppliers:
                name, total_credit, total_paid, total_bill = supplier
                if total_credit > 0:
                    supplier_dict[name] = {
                        'total_credit': total_credit,
                        'total_paid': total_paid or 0,
                        'balance': total_credit,
                        'total_bill': total_bill or 0
                    }
            
            for supplier in db_suppliers:
                name, credit_balance = supplier
                if credit_balance > 0:
                    if name in supplier_dict:
                        supplier_dict[name]['total_credit'] = credit_balance
                        supplier_dict[name]['balance'] = credit_balance
                    else:
                        supplier_dict[name] = {
                            'total_credit': credit_balance,
                            'total_paid': 0,
                            'balance': credit_balance,
                            'total_bill': 0
                        }
            
            for name, data in supplier_dict.items():
                if data['balance'] > 0:
                    values = (
                        name,
                        f"₹{data['total_credit']:.2f}",
                        f"₹{data['total_paid']:.2f}",
                        f"₹{data['balance']:.2f}"
                    )
                    self.supplier_credit_tree.insert('', tk.END, values=values)
        except Exception as e:
            print(f"Error searching supplier credit: {str(e)}")
    
    def open_supplier_credit_payment_form(self, event):
        item = self.supplier_credit_tree.selection()
        if not item:
            return
        
        values = self.supplier_credit_tree.item(item, 'values')
        if not values:
            return
        
        supplier_name = values[0]
        total_credit = float(values[1].replace('₹', '').replace(',', ''))
        paid = float(values[2].replace('₹', '').replace(',', ''))
        balance = float(values[3].replace('₹', '').replace(',', ''))
        
        dialog = tk.Toplevel(self.app.root)
        dialog.title("पुरवठादार उधारी जमा")
        dialog.geometry("450x350")
        dialog.configure(bg='white')
        dialog.transient(self.app.root)
        dialog.grab_set()
        self.app.center_dialog(dialog)
        
        tk.Label(dialog, text="पुरवठादार उधारी जमा", font=('Arial', 14, 'bold'), bg='white').pack(pady=10)
        
        form_frame = tk.Frame(dialog, bg='white')
        form_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Supplier
        tk.Label(form_frame, text="पुरवठादार:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        tk.Label(form_frame, text=supplier_name, bg='white', font=('Arial', 10, 'bold')).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Total Credit
        tk.Label(form_frame, text="एकूण उधारी:", bg='white', font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='w')
        tk.Label(form_frame, text=f"₹{total_credit:.2f}", bg='white', font=('Arial', 10, 'bold')).grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Already Paid
        tk.Label(form_frame, text="आधी जमा:", bg='white', font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='w')
        tk.Label(form_frame, text=f"₹{paid:.2f}", bg='white', font=('Arial', 10)).grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Balance
        tk.Label(form_frame, text="बाकी:", bg='white', font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='w')
        tk.Label(form_frame, text=f"₹{balance:.2f}", bg='white', font=('Arial', 10, 'bold'), fg='#e94560').grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Amount
        tk.Label(form_frame, text="जमा रक्कम:", bg='white', font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='w')
        amount_entry = tk.Entry(form_frame, width=15, font=('Arial', 10))
        amount_entry.grid(row=4, column=1, padx=5, pady=5, sticky='w')
        amount_entry.insert(0, str(balance))
        
        # Payment Mode
        tk.Label(form_frame, text="मोड:", bg='white', font=('Arial', 10)).grid(row=5, column=0, padx=5, pady=5, sticky='w')
        payment_mode = ttk.Combobox(form_frame, values=['रोख', 'बँक'], width=15, font=('Arial', 10))
        payment_mode.grid(row=5, column=1, padx=5, pady=5, sticky='w')
        payment_mode.current(0)
        
        def save_payment():
            try:
                amount = float(amount_entry.get())
                if amount <= 0:
                    self.app.show_messagebox("त्रुटी", "रक्कम ० पेक्षा जास्त असावी")
                    return
                if amount > balance:
                    self.app.show_messagebox("त्रुटी", f"रक्कम बाकीपेक्षा ({balance:.2f}) जास्त असू शकत नाही")
                    return
                
                # Update supplier credit
                self.db.cursor.execute('''
                    UPDATE suppliers SET credit_balance = credit_balance - ? 
                    WHERE name = ?
                ''', (amount, supplier_name))
                
                # Insert payment record
                self.db.cursor.execute('''
                    INSERT INTO purchases (invoice_no, supplier_name, date, total_amount, 
                                         paid_amount, balance_amount, payment_mode, status, transaction_type)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    f"PAY-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                    supplier_name,
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    0,
                    amount,
                    -amount,
                    payment_mode.get(),
                    'पूर्ण',
                    'पेमेंट'
                ))
                
                self.db.conn.commit()
                dialog.destroy()
                self.load_supplier_credit_data()
            except ValueError:
                self.app.show_messagebox("त्रुटी", "कृपया वैध रक्कम प्रविष्ट करा")
            except Exception as e:
                self.app.show_messagebox("त्रुटी", f"उधारी जमा त्रुटी: {str(e)}")
        
        button_frame = tk.Frame(dialog, bg='white')
        button_frame.pack(pady=20)
        
        save_btn = tk.Button(button_frame, text="💰 उधारी जमा करा", bg='#0fcea7', fg='white',
                           font=('Arial', 12, 'bold'), command=save_payment)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        cancel_btn = tk.Button(button_frame, text="रद्द करा", bg='#e94560', fg='white',
                             font=('Arial', 12), command=dialog.destroy)
        cancel_btn.pack(side=tk.LEFT, padx=10)
    
    def setup_manual_credit_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Filter Frame
        filter_frame = tk.LabelFrame(main_frame, text="शोध आणि फिल्टर", bg='white', font=('Arial', 10, 'bold'))
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(filter_frame, text="प्रकार:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5)
        self.credit_type_combo = ttk.Combobox(filter_frame, values=['ग्राहक', 'पुरवठादार'], width=15, 
                                              font=('Arial', 10), state='readonly')
        self.credit_type_combo.grid(row=0, column=1, padx=5, pady=5)
        self.credit_type_combo.current(0)
        self.credit_type_combo.bind('<<ComboboxSelected>>', lambda e: self.load_manual_credit_list())
        
        tk.Label(filter_frame, text="शोध:", bg='white', font=('Arial', 10)).grid(row=0, column=2, padx=5, pady=5)
        self.manual_search_combo = ttk.Combobox(filter_frame, width=25, font=('Arial', 10))
        self.manual_search_combo.grid(row=0, column=3, padx=5, pady=5)
        self.manual_search_combo.bind('<KeyRelease>', self.search_manual_credit)
        
        search_btn = tk.Button(filter_frame, text="🔍 शोधा", bg='#3a86ff', fg='white',
                              font=('Arial', 10), command=self.search_manual_credit_list)
        search_btn.grid(row=0, column=4, padx=5, pady=5)
        
        # List Frame
        list_frame = tk.Frame(main_frame, bg='white')
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        columns = ('नाव', 'सध्याची उधारी', 'फोन')
        self.manual_credit_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.manual_credit_tree.heading(col, text=col)
            self.manual_credit_tree.column(col, width=150, anchor='center')
        
        self.manual_credit_tree.bind('<Double-1>', self.open_manual_credit_form)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.manual_credit_tree.yview)
        self.manual_credit_tree.configure(yscrollcommand=scrollbar.set)
        
        self.manual_credit_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.load_manual_credit_list()
    
    def load_manual_credit_list(self):
        credit_type = self.credit_type_combo.get()
        
        for item in self.manual_credit_tree.get_children():
            self.manual_credit_tree.delete(item)
        
        try:
            if credit_type == 'ग्राहक':
                # Get from customers table
                self.db.cursor.execute("""
                    SELECT name, credit_balance, phone 
                    FROM customers 
                    WHERE name NOT LIKE 'CUST-%' 
                    ORDER BY name
                """)
                customers_from_db = self.db.cursor.fetchall()
                
                # Get from sales table
                self.db.cursor.execute("""
                    SELECT DISTINCT customer_name 
                    FROM sales 
                    WHERE customer_name NOT LIKE 'CUST-%'
                    AND customer_name NOT IN (
                        SELECT name FROM customers WHERE name NOT LIKE 'CUST-%'
                    )
                """)
                customers_from_sales = self.db.cursor.fetchall()
                
                all_customers = []
                for name, credit, phone in customers_from_db:
                    all_customers.append((name, credit, phone))
                
                for (customer_name,) in customers_from_sales:
                    self.db.cursor.execute("""
                        SELECT SUM(balance_amount) 
                        FROM sales 
                        WHERE customer_name = ? 
                        AND balance_amount > 0
                    """, (customer_name,))
                    credit_result = self.db.cursor.fetchone()
                    credit_balance = credit_result[0] if credit_result and credit_result[0] else 0
                    all_customers.append((customer_name, credit_balance, ""))
                
                names = [row[0] for row in all_customers]
                self.manual_search_combo['values'] = names
                
                for name, credit, phone in all_customers:
                    self.manual_credit_tree.insert('', tk.END, values=(
                        name, 
                        f"₹{credit:.2f}", 
                        phone if phone else "-"
                    ))
            else:
                # Get from suppliers table
                self.db.cursor.execute("""
                    SELECT name, credit_balance, phone 
                    FROM suppliers 
                    ORDER BY name
                """)
                suppliers_from_db = self.db.cursor.fetchall()
                
                # Get from purchases table
                self.db.cursor.execute("""
                    SELECT DISTINCT supplier_name 
                    FROM purchases 
                    WHERE supplier_name NOT IN (
                        SELECT name FROM suppliers
                    )
                """)
                suppliers_from_purchases = self.db.cursor.fetchall()
                
                all_suppliers = []
                for name, credit, phone in suppliers_from_db:
                    all_suppliers.append((name, credit, phone))
                
                for (supplier_name,) in suppliers_from_purchases:
                    self.db.cursor.execute("""
                        SELECT SUM(balance_amount) 
                        FROM purchases 
                        WHERE supplier_name = ? 
                        AND balance_amount > 0
                    """, (supplier_name,))
                    credit_result = self.db.cursor.fetchone()
                    credit_balance = credit_result[0] if credit_result and credit_result[0] else 0
                    all_suppliers.append((supplier_name, credit_balance, ""))
                
                names = [row[0] for row in all_suppliers]
                self.manual_search_combo['values'] = names
                
                for name, credit, phone in all_suppliers:
                    self.manual_credit_tree.insert('', tk.END, values=(
                        name, 
                        f"₹{credit:.2f}", 
                        phone if phone else "-"
                    ))
        except Exception as e:
            print(f"Error loading manual credit list: {str(e)}")
    
    def search_manual_credit(self, event):
        search_text = self.manual_search_combo.get().strip()
        if len(search_text) < 2:
            return
        
        credit_type = self.credit_type_combo.get()
        
        try:
            if credit_type == 'ग्राहक':
                self.db.cursor.execute("""
                    SELECT name 
                    FROM customers 
                    WHERE name NOT LIKE 'CUST-%' 
                    AND name LIKE ? 
                    ORDER BY name LIMIT 10
                """, (f'%{search_text}%',))
            else:
                self.db.cursor.execute("""
                    SELECT name 
                    FROM suppliers 
                    WHERE name LIKE ? 
                    ORDER BY name LIMIT 10
                """, (f'%{search_text}%',))
            
            names = [row[0] for row in self.db.cursor.fetchall()]
            self.manual_search_combo['values'] = names
        except Exception as e:
            print(f"Error searching manual credit: {str(e)}")
    
    def search_manual_credit_list(self):
        search_text = self.manual_search_combo.get().strip()
        credit_type = self.credit_type_combo.get()
        
        for item in self.manual_credit_tree.get_children():
            self.manual_credit_tree.delete(item)
        
        try:
            if credit_type == 'ग्राहक':
                customer_query = """
                    SELECT name, credit_balance, phone 
                    FROM customers 
                    WHERE name NOT LIKE 'CUST-%'
                """
                params = []
                if search_text:
                    customer_query += " AND name LIKE ?"
                    params.append(f'%{search_text}%')
                customer_query += " ORDER BY name"
                
                self.db.cursor.execute(customer_query, params)
                customers_from_db = self.db.cursor.fetchall()
                
                sales_query = """
                    SELECT DISTINCT customer_name 
                    FROM sales 
                    WHERE customer_name NOT LIKE 'CUST-%'
                    AND customer_name NOT IN (
                        SELECT name FROM customers WHERE name NOT LIKE 'CUST-%'
                    )
                """
                sales_params = []
                if search_text:
                    sales_query += " AND customer_name LIKE ?"
                    sales_params.append(f'%{search_text}%')
                
                self.db.cursor.execute(sales_query, sales_params)
                customers_from_sales = self.db.cursor.fetchall()
                
                all_customers = []
                for name, credit, phone in customers_from_db:
                    all_customers.append((name, credit, phone))
                
                for (customer_name,) in customers_from_sales:
                    self.db.cursor.execute("""
                        SELECT SUM(balance_amount) 
                        FROM sales 
                        WHERE customer_name = ? 
                        AND balance_amount > 0
                    """, (customer_name,))
                    credit_result = self.db.cursor.fetchone()
                    credit_balance = credit_result[0] if credit_result and credit_result[0] else 0
                    all_customers.append((customer_name, credit_balance, ""))
                
                for name, credit, phone in all_customers:
                    self.manual_credit_tree.insert('', tk.END, values=(
                        name, 
                        f"₹{credit:.2f}", 
                        phone if phone else "-"
                    ))
            else:
                supplier_query = """
                    SELECT name, credit_balance, phone 
                    FROM suppliers 
                    WHERE 1=1
                """
                params = []
                if search_text:
                    supplier_query += " AND name LIKE ?"
                    params.append(f'%{search_text}%')
                supplier_query += " ORDER BY name"
                
                self.db.cursor.execute(supplier_query, params)
                suppliers_from_db = self.db.cursor.fetchall()
                
                purchase_query = """
                    SELECT DISTINCT supplier_name 
                    FROM purchases 
                    WHERE supplier_name NOT IN (
                        SELECT name FROM suppliers
                    )
                """
                purchase_params = []
                if search_text:
                    purchase_query += " AND supplier_name LIKE ?"
                    purchase_params.append(f'%{search_text}%')
                
                self.db.cursor.execute(purchase_query, purchase_params)
                suppliers_from_purchases = self.db.cursor.fetchall()
                
                all_suppliers = []
                for name, credit, phone in suppliers_from_db:
                    all_suppliers.append((name, credit, phone))
                
                for (supplier_name,) in suppliers_from_purchases:
                    self.db.cursor.execute("""
                        SELECT SUM(balance_amount) 
                        FROM purchases 
                        WHERE supplier_name = ? 
                        AND balance_amount > 0
                    """, (supplier_name,))
                    credit_result = self.db.cursor.fetchone()
                    credit_balance = credit_result[0] if credit_result and credit_result[0] else 0
                    all_suppliers.append((supplier_name, credit_balance, ""))
                
                for name, credit, phone in all_suppliers:
                    self.manual_credit_tree.insert('', tk.END, values=(
                        name, 
                        f"₹{credit:.2f}", 
                        phone if phone else "-"
                    ))
        except Exception as e:
            print(f"Error searching manual credit list: {str(e)}")
    
    def open_manual_credit_form(self, event):
        item = self.manual_credit_tree.selection()
        if not item:
            return
        
        values = self.manual_credit_tree.item(item, 'values')
        if not values:
            return
        
        name = values[0]
        current_credit = float(values[1].replace('₹', '').replace(',', ''))
        credit_type = self.credit_type_combo.get()
        
        dialog = tk.Toplevel(self.app.root)
        dialog.title("मॅन्युअल उधारी जोडा")
        dialog.geometry("450x350")
        dialog.configure(bg='white')
        dialog.transient(self.app.root)
        dialog.grab_set()
        self.app.center_dialog(dialog)
        
        tk.Label(dialog, text=f"{credit_type} उधारी जोडा", font=('Arial', 14, 'bold'), bg='white').pack(pady=10)
        
        form_frame = tk.Frame(dialog, bg='white')
        form_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Contact
        tk.Label(form_frame, text=f"{credit_type}:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        tk.Label(form_frame, text=name, bg='white', font=('Arial', 10, 'bold')).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Current Credit
        tk.Label(form_frame, text="सध्याची उधारी:", bg='white', font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='w')
        tk.Label(form_frame, text=f"₹{current_credit:.2f}", bg='white', font=('Arial', 10, 'bold')).grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # New Credit
        tk.Label(form_frame, text="नवीन उधारी:", bg='white', font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='w')
        new_credit_entry = tk.Entry(form_frame, width=15, font=('Arial', 10))
        new_credit_entry.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        new_credit_entry.insert(0, "0")
        
        # New Total
        tk.Label(form_frame, text="नवीन एकूण उधारी:", bg='white', font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='w')
        new_total_label = tk.Label(form_frame, text=f"₹{current_credit:.2f}", bg='white', font=('Arial', 10, 'bold'), fg='#e94560')
        new_total_label.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        def calculate_new_total(event=None):
            try:
                new_credit = float(new_credit_entry.get())
                new_total = current_credit + new_credit
                new_total_label.config(text=f"₹{new_total:.2f}")
            except:
                new_total_label.config(text=f"₹{current_credit:.2f}")
        
        new_credit_entry.bind('<KeyRelease>', calculate_new_total)
        
        # Note
        tk.Label(form_frame, text="नोंद:", bg='white', font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='w')
        note_entry = tk.Entry(form_frame, width=25, font=('Arial', 10))
        note_entry.grid(row=4, column=1, padx=5, pady=5, sticky='w')
        note_entry.insert(0, "मॅन्युअल उधारी जोडली")
        
        def add_credit():
            try:
                new_credit = float(new_credit_entry.get())
                if new_credit <= 0:
                    self.app.show_messagebox("त्रुटी", "उधारी रक्कम ० पेक्षा जास्त असावी")
                    return
                
                new_total = current_credit + new_credit
                note = note_entry.get()
                
                if credit_type == 'ग्राहक':
                    # Update customer credit
                    self.db.cursor.execute('''
                        UPDATE customers SET credit_balance = ? 
                        WHERE name = ?
                    ''', (new_total, name))
                    
                    # Insert manual credit record
                    self.db.cursor.execute('''
                        INSERT INTO sales (invoice_no, customer_name, date, total_amount, 
                                         discount_amount, discount_type, paid_amount, 
                                         balance_amount, payment_mode, status, transaction_type)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        f"MAN-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        name,
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        new_credit,
                        0,
                        '₹',
                        0,
                        new_credit,
                        'उदारी',
                        'उदारी',
                        'मॅन्युअल उधारी'
                    ))
                else:
                    # Update supplier credit
                    self.db.cursor.execute('''
                        UPDATE suppliers SET credit_balance = ? 
                        WHERE name = ?
                    ''', (new_total, name))
                    
                    # Insert manual credit record
                    self.db.cursor.execute('''
                        INSERT INTO purchases (invoice_no, supplier_name, date, total_amount, 
                                             paid_amount, balance_amount, payment_mode, status, transaction_type)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        f"MAN-{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        name,
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        new_credit,
                        0,
                        new_credit,
                        'उदारी',
                        'उदारी',
                        'मॅन्युअल उधारी'
                    ))
                
                self.db.conn.commit()
                dialog.destroy()
                self.load_manual_credit_list()
                self.load_customer_credit_data()
                self.load_supplier_credit_data()
            except ValueError:
                self.app.show_messagebox("त्रुटी", "कृपया वैध रक्कम प्रविष्ट करा")
            except Exception as e:
                self.app.show_messagebox("त्रुटी", f"उधारी जोड त्रुटी: {str(e)}")
        
        button_frame = tk.Frame(dialog, bg='white')
        button_frame.pack(pady=20)
        
        add_btn = tk.Button(button_frame, text="➕ उधारी जोडा", bg='#0fcea7', fg='white',
                           font=('Arial', 12, 'bold'), command=add_credit)
        add_btn.pack(side=tk.LEFT, padx=10)
        
        cancel_btn = tk.Button(button_frame, text="रद्द करा", bg='#e94560', fg='white',
                             font=('Arial', 12), command=dialog.destroy)
        cancel_btn.pack(side=tk.LEFT, padx=10)
    
    def refresh_accounts_tab(self):
        self.update_contact_filter()
        self.search_transactions()
        self.load_customer_credit_data()
        self.load_supplier_credit_data()
        self.load_manual_credit_list()