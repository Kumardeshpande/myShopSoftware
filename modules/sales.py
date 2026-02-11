import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime
import tempfile
import os
import sys
import subprocess
from reportlab.lib.pagesizes import letter, inch
from reportlab.pdfgen import canvas

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class SalesTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = app.db
        self.sale_cart = []
        self.setup_sales_content()
    
    # ... बाकीचा कोड तसाच ...
    
    def setup_sales_content(self):
        main_container = tk.LabelFrame(self.parent, text="💰 नवीन विक्री", bg='white', 
                                      font=('Arial', 12, 'bold'), bd=2, relief=tk.GROOVE)
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        main_container.grid_rowconfigure(0, weight=0)
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        
        header_frame = tk.Frame(main_container, bg='white')
        header_frame.grid(row=0, column=0, sticky='ew', pady=(0, 15), padx=10)
        tk.Label(header_frame, text="💰 नवीन विक्री", 
                font=('Arial', 20, 'bold'), bg='white').pack(side=tk.LEFT)
        
        main_frame = tk.Frame(main_container, bg='white')
        main_frame.grid(row=1, column=0, sticky='nsew', padx=10, pady=10)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=2)
        
        self.setup_left_panel(main_frame)
        self.setup_right_panel(main_frame)
        
        self.load_categories_for_sale()
        self.load_customers_for_sale()
        self.generate_default_customer()
        self.calculate_sale_total()
    
    def setup_left_panel(self, main_frame):
        left_panel = tk.LabelFrame(main_frame, text="उत्पादन माहिती", bg='white', 
                                  font=('Arial', 10, 'bold'), bd=1, relief=tk.GROOVE)
        left_panel.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        
        for i in range(12):
            left_panel.grid_rowconfigure(i, weight=0)
        left_panel.grid_columnconfigure(0, weight=0)
        left_panel.grid_columnconfigure(1, weight=1)
        
        # Date
        tk.Label(left_panel, text="तारीख:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.sales_date_entry = DateEntry(left_panel, width=15, font=('Arial', 10), date_pattern='dd/mm/yyyy')
        self.sales_date_entry.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        self.sales_date_entry.bind('<Return>', lambda e: self.customer_combo.focus())
        
        # Customer
        tk.Label(left_panel, text="ग्राहक:", bg='white', font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.customer_combo = ttk.Combobox(left_panel, font=('Arial', 10))
        self.customer_combo.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        self.customer_combo.bind('<Return>', lambda e: self.barcode_search_entry.focus())
        self.customer_combo.bind('<FocusOut>', lambda e: self.add_customer_if_new())
        
        # Barcode
        tk.Label(left_panel, text="बारकोड:", bg='white', font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.barcode_search_entry = tk.Entry(left_panel, font=('Arial', 10))
        self.barcode_search_entry.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        self.barcode_search_entry.bind('<KeyRelease>', lambda e: self.auto_search_barcode())
        self.barcode_search_entry.bind('<Return>', lambda e: self.sales_category_combo.focus())
        
        # Category
        tk.Label(left_panel, text="कॅटेगिरी:", bg='white', font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='w')
        self.sales_category_combo = ttk.Combobox(left_panel, font=('Arial', 10))
        self.sales_category_combo.grid(row=3, column=1, padx=5, pady=5, sticky='ew')
        self.sales_category_combo.bind('<<ComboboxSelected>>', lambda e: self.load_products_by_category())
        self.sales_category_combo.bind('<Return>', lambda e: self.product_combo.focus())
        
        # Product
        tk.Label(left_panel, text="उत्पादन:", bg='white', font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='w')
        self.product_combo = ttk.Combobox(left_panel, font=('Arial', 10))
        self.product_combo.grid(row=4, column=1, padx=5, pady=5, sticky='ew')
        self.product_combo.bind('<<ComboboxSelected>>', lambda e: self.load_product_details())
        self.product_combo.bind('<Return>', lambda e: self.available_stock_label.focus())
        
        # Stock
        tk.Label(left_panel, text="उपलब्ध स्टॉक:", bg='white', font=('Arial', 10)).grid(row=5, column=0, padx=5, pady=5, sticky='w')
        self.available_stock_label = tk.Label(left_panel, text="0", bg='white', font=('Arial', 10))
        self.available_stock_label.grid(row=5, column=1, padx=5, pady=5, sticky='w')
        
        # Purchase Price
        tk.Label(left_panel, text="खरेदी किंमत:", bg='white', font=('Arial', 10)).grid(row=6, column=0, padx=5, pady=5, sticky='w')
        self.purchase_price_label = tk.Label(left_panel, text="₹0.00", bg='white', font=('Arial', 10))
        self.purchase_price_label.grid(row=6, column=1, padx=5, pady=5, sticky='w')
        
        # Sale Price
        tk.Label(left_panel, text="विक्री किंमत:", bg='white', font=('Arial', 10)).grid(row=7, column=0, padx=5, pady=5, sticky='w')
        self.price_label = tk.Label(left_panel, text="₹0.00", bg='white', font=('Arial', 10))
        self.price_label.grid(row=7, column=1, padx=5, pady=5, sticky='w')
        
        # Quantity
        tk.Label(left_panel, text="नग:", bg='white', font=('Arial', 10)).grid(row=8, column=0, padx=5, pady=5, sticky='w')
        self.quantity_entry = tk.Entry(left_panel, font=('Arial', 10))
        self.quantity_entry.grid(row=8, column=1, padx=5, pady=5, sticky='ew')
        self.quantity_entry.insert(0, "1")
        self.quantity_entry.bind('<KeyRelease>', lambda e: self.calculate_item_total())
        self.quantity_entry.bind('<Return>', lambda e: self.add_product_to_cart())
        
        # Item Total
        tk.Label(left_panel, text="एकूण:", bg='white', font=('Arial', 10)).grid(row=9, column=0, padx=5, pady=5, sticky='w')
        self.item_total_label = tk.Label(left_panel, text="₹0.00", bg='white', font=('Arial', 10))
        self.item_total_label.grid(row=9, column=1, padx=5, pady=5, sticky='w')
        
        # Add to Cart Button
        add_to_cart_btn = tk.Button(left_panel, text="➕ कार्टमध्ये ऍड", bg='#3a86ff', fg='white',
                                  font=('Arial', 10), command=self.add_product_to_cart)
        add_to_cart_btn.grid(row=10, column=0, columnspan=2, pady=10, sticky='ew')
    
    def setup_right_panel(self, main_frame):
        right_panel = tk.Frame(main_frame, bg='white')
        right_panel.grid(row=0, column=1, sticky='nsew')
        right_panel.grid_rowconfigure(0, weight=1)
        right_panel.grid_rowconfigure(1, weight=0)
        right_panel.grid_columnconfigure(0, weight=1)
        
        self.setup_cart_frame(right_panel)
        self.setup_bill_frame(right_panel)
    
    def setup_cart_frame(self, right_panel):
        cart_frame = tk.LabelFrame(right_panel, text="विक्री कार्ट", bg='white', 
                                  font=('Arial', 10, 'bold'), bd=1, relief=tk.GROOVE)
        cart_frame.grid(row=0, column=0, sticky='nsew', pady=(0, 10))
        cart_frame.grid_rowconfigure(0, weight=1)
        cart_frame.grid_columnconfigure(0, weight=1)
        
        columns = ('क्रमांक', 'उत्पादन', 'किंमत', 'प्रमाण', 'एकूण', 'काढा')
        self.cart_tree = ttk.Treeview(cart_frame, columns=columns, show='headings', height=10)
        
        column_widths = [50, 150, 80, 80, 100, 80]
        for i, (col, width) in enumerate(zip(columns, column_widths)):
            self.cart_tree.heading(col, text=col)
            self.cart_tree.column(col, width=width, anchor='center')
        
        self.cart_tree.bind('<Double-1>', self.delete_cart_item)
        
        scrollbar = ttk.Scrollbar(cart_frame, orient=tk.VERTICAL, command=self.cart_tree.yview)
        self.cart_tree.configure(yscrollcommand=scrollbar.set)
        self.cart_tree.grid(row=0, column=0, sticky='nsew')
        scrollbar.grid(row=0, column=1, sticky='ns')
    
    def setup_bill_frame(self, right_panel):
        bill_frame = tk.LabelFrame(right_panel, text="बिल माहिती", bg='white', 
                                  font=('Arial', 10, 'bold'), bd=1, relief=tk.GROOVE)
        bill_frame.grid(row=1, column=0, sticky='ew')
        
        for i in range(7):
            bill_frame.grid_rowconfigure(i, weight=0)
        bill_frame.grid_columnconfigure(0, weight=0)
        bill_frame.grid_columnconfigure(1, weight=1)
        
        # Total Amount
        tk.Label(bill_frame, text="एकूण बिल:", bg='white', font=('Arial', 11)).grid(row=0, column=0, padx=10, pady=5, sticky='w')
        self.total_amount_label = tk.Label(bill_frame, text="₹0.00", bg='white', font=('Arial', 11, 'bold'), fg='#0fcea7')
        self.total_amount_label.grid(row=0, column=1, padx=10, pady=5, sticky='w')
        
        # Discount
        tk.Label(bill_frame, text="सवलत:", bg='white', font=('Arial', 11)).grid(row=1, column=0, padx=10, pady=5, sticky='w')
        discount_frame = tk.Frame(bill_frame, bg='white')
        discount_frame.grid(row=1, column=1, padx=10, pady=5, sticky='w')
        discount_frame.grid_columnconfigure(0, weight=1)
        discount_frame.grid_columnconfigure(1, weight=0)
        
        self.discount_entry = tk.Entry(discount_frame, width=10, font=('Arial', 10))
        self.discount_entry.grid(row=0, column=0, sticky='ew')
        self.discount_entry.insert(0, "0")
        self.discount_entry.bind('<KeyRelease>', lambda e: self.calculate_sale_total())
        self.discount_entry.bind('<Return>', lambda e: self.discount_type.focus())
        
        self.discount_type = ttk.Combobox(discount_frame, values=['₹', '%'], width=5, state='readonly', font=('Arial', 10))
        self.discount_type.grid(row=0, column=1, padx=5, sticky='ew')
        self.discount_type.current(0)
        self.discount_type.bind('<<ComboboxSelected>>', lambda e: self.calculate_sale_total())
        self.discount_type.bind('<Return>', lambda e: self.final_total_label.focus())
        
        # Final Total
        tk.Label(bill_frame, text="सवलतीनंतर बिल:", bg='white', font=('Arial', 11)).grid(row=2, column=0, padx=10, pady=5, sticky='w')
        self.final_total_label = tk.Label(bill_frame, text="₹0.00", bg='white', font=('Arial', 11, 'bold'), fg='#f0a500')
        self.final_total_label.grid(row=2, column=1, padx=10, pady=5, sticky='w')
        
        # Paid Amount
        tk.Label(bill_frame, text="जमा रक्कम:", bg='white', font=('Arial', 11)).grid(row=3, column=0, padx=10, pady=5, sticky='w')
        self.paid_amount_entry = tk.Entry(bill_frame, width=15, font=('Arial', 10))
        self.paid_amount_entry.grid(row=3, column=1, padx=10, pady=5, sticky='ew')
        self.paid_amount_entry.bind('<KeyRelease>', lambda e: self.update_payment_mode())
        self.paid_amount_entry.bind('<Return>', lambda e: self.payment_mode.focus())
        
        # Balance
        tk.Label(bill_frame, text="बाकी रक्कम:", bg='white', font=('Arial', 11)).grid(row=4, column=0, padx=10, pady=5, sticky='w')
        self.balance_label = tk.Label(bill_frame, text="₹0.00", bg='white', font=('Arial', 11, 'bold'), fg='#7209b7')
        self.balance_label.grid(row=4, column=1, padx=10, pady=5, sticky='w')
        
        # Payment Mode
        tk.Label(bill_frame, text="पेमेंट मोड:", bg='white', font=('Arial', 11)).grid(row=5, column=0, padx=10, pady=5, sticky='w')
        self.payment_mode = ttk.Combobox(bill_frame, values=['रोख', 'UPI', 'उदारी', 'आंशिक जमा'], 
                                        width=15, state='readonly', font=('Arial', 10))
        self.payment_mode.grid(row=5, column=1, padx=10, pady=5, sticky='ew')
        self.payment_mode.current(0)
        self.payment_mode.bind('<Return>', lambda e: self.save_sale())
        
        # Buttons
        button_frame = tk.Frame(bill_frame, bg='white')
        button_frame.grid(row=6, column=0, columnspan=2, pady=10, sticky='ew')
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)
        
        save_btn = tk.Button(button_frame, text="💰 विक्री नोंदवा", bg='#0fcea7', fg='white',
                           font=('Arial', 12, 'bold'), command=self.save_sale)
        save_btn.grid(row=0, column=0, padx=(0, 5), sticky='ew')
        
        clear_btn = tk.Button(button_frame, text="🗑️ कार्ट क्लिअर करा", bg='#e94560', fg='white',
                            font=('Arial', 12), command=self.clear_sale_cart)
        clear_btn.grid(row=0, column=1, padx=(5, 0), sticky='ew')
    
    def load_categories_for_sale(self):
        try:
            self.db.cursor.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != '' ORDER BY category")
            categories = [row[0] for row in self.db.cursor.fetchall()]
            self.sales_category_combo['values'] = categories
        except:
            self.sales_category_combo['values'] = []
    
    def load_products_by_category(self):
        category = self.sales_category_combo.get()
        if category:
            try:
                self.db.cursor.execute("SELECT name FROM products WHERE category = ? ORDER BY name", (category,))
                products = [row[0] for row in self.db.cursor.fetchall()]
                self.product_combo['values'] = products
            except:
                self.product_combo['values'] = []
        else:
            self.product_combo['values'] = []
    
    def load_product_details(self):
        product_name = self.product_combo.get()
        if product_name:
            try:
                self.db.cursor.execute("SELECT sale_price, stock, purchase_price FROM products WHERE name = ?", (product_name,))
                result = self.db.cursor.fetchone()
                if result:
                    price, stock, purchase_price = result
                    self.price_label.config(text=f"₹{price:.2f}")
                    self.purchase_price_label.config(text=f"₹{purchase_price:.2f}")
                    self.available_stock_label.config(text=str(stock))
                    self.calculate_item_total()
            except:
                pass
    
    def load_customers_for_sale(self):
        try:
            self.db.cursor.execute("SELECT name FROM customers WHERE name NOT LIKE 'CUST-%' ORDER BY name")
            customers = [row[0] for row in self.db.cursor.fetchall()]
            self.customer_combo['values'] = customers
        except:
            self.customer_combo['values'] = []
    
    def generate_default_customer(self):
        unique_id = datetime.now().strftime('%Y%m%d%H%M%S')
        customer_name = f"CUST-{unique_id}"
        self.customer_combo.set(customer_name)
    
    def auto_search_barcode(self):
        barcode = self.barcode_search_entry.get().strip()
        if barcode:
            try:
                self.db.cursor.execute("SELECT name FROM products WHERE barcode = ?", (barcode,))
                result = self.db.cursor.fetchone()
                if result:
                    product_name = result[0]
                    self.product_combo.set(product_name)
                    self.load_product_details()
            except:
                pass
    
    def calculate_item_total(self):
        try:
            price_text = self.price_label.cget("text").replace('₹', '')
            price = float(price_text)
            quantity = int(self.quantity_entry.get())
            total = price * quantity
            self.item_total_label.config(text=f"₹{total:.2f}")
        except:
            self.item_total_label.config(text="₹0.00")
    
    def calculate_sale_total(self):
        total = sum(item['total'] for item in self.sale_cart)
        discount_text = self.discount_entry.get()
        discount_type = self.discount_type.get()
        discount = 0
        
        try:
            if discount_text:
                if discount_type == '₹':
                    discount = float(discount_text)
                else:
                    discount = total * (float(discount_text) / 100)
        except:
            discount = 0
        
        final_total = total - discount
        
        self.total_amount_label.config(text=f"₹{total:.2f}")
        self.final_total_label.config(text=f"₹{final_total:.2f}")
        
        if self.sale_cart:
            current_paid = self.paid_amount_entry.get()
            try:
                current_paid_value = float(current_paid) if current_paid else 0
                if abs(current_paid_value - final_total) > 0.01:
                    self.paid_amount_entry.delete(0, tk.END)
                    self.paid_amount_entry.insert(0, str(final_total))
                    current_paid_value = final_total
            except:
                self.paid_amount_entry.delete(0, tk.END)
                self.paid_amount_entry.insert(0, str(final_total))
                current_paid_value = final_total
            
            balance = final_total - current_paid_value
            if balance < 0:
                balance = 0
            self.balance_label.config(text=f"₹{balance:.2f}")
            
            if current_paid_value == final_total:
                self.payment_mode.set('रोख')
            else:
                self.payment_mode.set('आंशिक जमा')
        else:
            self.paid_amount_entry.delete(0, tk.END)
            self.paid_amount_entry.insert(0, "0")
            self.balance_label.config(text="₹0.00")
            self.payment_mode.set('रोख')
    
    def update_payment_mode(self):
        paid_text = self.paid_amount_entry.get()
        final_total_text = self.final_total_label.cget("text").replace('₹', '').replace(',', '')
        
        try:
            paid = float(paid_text) if paid_text else 0
            final_total = float(final_total_text)
            
            if paid == final_total:
                self.payment_mode.set('रोख')
            elif paid == 0:
                self.payment_mode.set('उदारी')
            elif paid < final_total:
                self.payment_mode.set('आंशिक जमा')
            else:
                self.payment_mode.set('रोख')
            
            balance = final_total - paid
            if balance < 0:
                balance = 0
            self.balance_label.config(text=f"₹{balance:.2f}")
        except:
            self.payment_mode.set('रोख')
            self.balance_label.config(text="₹0.00")
    
    def add_product_to_cart(self):
        product_name = self.product_combo.get()
        if not product_name:
            self.app.show_messagebox("त्रुटी", "कृपया उत्पादन निवडा")
            return
        
        try:
            available_stock = int(self.available_stock_label.cget("text"))
            price_text = self.price_label.cget("text").replace('₹', '')
            price = float(price_text)
            quantity = int(self.quantity_entry.get())
            
            if quantity > available_stock:
                self.app.show_messagebox("त्रुटी", f"स्टॉक अपुरा! उपलब्ध: {available_stock}")
                return
            
            total = price * quantity
            
            cart_item = {
                'name': product_name,
                'price': price,
                'quantity': quantity,
                'total': total
            }
            
            self.sale_cart.append(cart_item)
            
            cart_values = (
                len(self.sale_cart),
                product_name,
                f"₹{price:.2f}",
                quantity,
                f"₹{total:.2f}",
                "❌ काढा"
            )
            
            self.cart_tree.insert('', tk.END, values=cart_values)
            self.calculate_sale_total()
            
            self.quantity_entry.delete(0, tk.END)
            self.quantity_entry.insert(0, "1")
            self.item_total_label.config(text="₹0.00")
            self.product_combo.set('')
            self.price_label.config(text="₹0.00")
            self.purchase_price_label.config(text="₹0.00")
            self.available_stock_label.config(text="0")
            self.barcode_search_entry.delete(0, tk.END)
        except ValueError:
            self.app.show_messagebox("त्रुटी", "कृपया वैध प्रमाण प्रविष्ट करा")
    
    def delete_cart_item(self, event):
        item = self.cart_tree.identify_row(event.y)
        column = self.cart_tree.identify_column(event.x)
        if item and column == '#6':
            selected_item = self.cart_tree.selection()[0]
            index = int(self.cart_tree.item(selected_item, 'values')[0]) - 1
            self.sale_cart.pop(index)
            self.cart_tree.delete(selected_item)
            self.refresh_cart_indexes()
            self.calculate_sale_total()
    
    def refresh_cart_indexes(self):
        for i, item in enumerate(self.cart_tree.get_children(), 1):
            values = list(self.cart_tree.item(item, 'values'))
            values[0] = i
            self.cart_tree.item(item, values=values)
    
    def add_customer_if_new(self):
        customer_name = self.customer_combo.get().strip()
        if not customer_name:
            return
        if customer_name.startswith('CUST-'):
            return
        
        current_values = list(self.customer_combo['values'])
        if customer_name in current_values:
            return
        
        try:
            self.db.cursor.execute('''
                INSERT INTO customers (name, phone, address, credit_balance, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (
                customer_name,
                '',
                '',
                0,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))
            self.db.conn.commit()
            self.load_customers_for_sale()
        except Exception as e:
            print(f"ग्राहक जोड त्रुटी: {str(e)}")
    
    def save_sale(self):
        customer_name = self.customer_combo.get()
        payment_mode = self.payment_mode.get()
        
        if not customer_name:
            self.app.show_messagebox("त्रुटी", "कृपया ग्राहक नाव प्रविष्ट करा")
            return
        
        if not self.sale_cart:
            self.app.show_messagebox("त्रुटी", "कार्ट रिकामा आहे")
            return
        
        self.add_customer_if_new()
        
        total = sum(item['total'] for item in self.sale_cart)
        discount_text = self.discount_entry.get()
        discount_type = self.discount_type.get()
        discount = 0
        
        try:
            if discount_text:
                if discount_type == '₹':
                    discount = float(discount_text)
                else:
                    discount = total * (float(discount_text) / 100)
        except:
            discount = 0
        
        final_total = total - discount
        paid_text = self.paid_amount_entry.get()
        
        try:
            paid = float(paid_text) if paid_text else 0
        except:
            paid = 0
        
        balance = final_total - paid
        if balance < 0:
            balance = 0
        
        if customer_name.startswith('CUST-') and balance > 0:
            self.app.show_messagebox("त्रुटी", "डिफॉल्ट ग्राहकाला उधारी देता येणार नाही")
            return
        
        try:
            invoice_no = f"SALE-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            
            if balance == 0:
                status = 'पूर्ण'
            elif paid == 0:
                status = 'उदारी'
            else:
                status = 'आंशिक जमा'
            
            self.db.cursor.execute('''
                INSERT INTO sales (invoice_no, customer_name, date, total_amount, 
                                 discount_amount, discount_type, paid_amount, 
                                 balance_amount, payment_mode, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                invoice_no,
                customer_name,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                total,
                discount,
                discount_type,
                paid,
                balance,
                payment_mode,
                status
            ))
            
            sale_id = self.db.cursor.lastrowid
            
            for item in self.sale_cart:
                self.db.cursor.execute("SELECT id FROM products WHERE name = ?", (item['name'],))
                product_result = self.db.cursor.fetchone()
                product_id = product_result[0] if product_result else None
                
                self.db.cursor.execute('''
                    INSERT INTO sale_items (sale_id, product_id, product_name, 
                                          quantity, price, total)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    sale_id,
                    product_id,
                    item['name'],
                    item['quantity'],
                    item['price'],
                    item['total']
                ))
                
                if product_id:
                    self.db.cursor.execute('''
                        UPDATE products SET stock = stock - ? WHERE id = ?
                    ''', (item['quantity'], product_id))
            
            if balance > 0:
                if not customer_name.startswith('CUST-'):
                    self.db.cursor.execute('''
                        UPDATE customers SET credit_balance = credit_balance + ? 
                        WHERE name = ?
                    ''', (balance, customer_name))
                else:
                    self.db.cursor.execute('''
                        UPDATE customers SET credit_balance = 0 
                        WHERE name = ?
                    ''', (customer_name,))
            
            self.db.conn.commit()
            self.app.last_sale_id = sale_id
            
            self.show_bill_print_window(invoice_no, customer_name, total, discount, 
                                       final_total, paid, balance, payment_mode)
            
        except Exception as e:
            self.app.show_messagebox("त्रुटी", f"विक्री सेव त्रुटी: {str(e)}")
    
    def clear_sale_cart(self):
        self.sale_cart = []
        for item in self.cart_tree.get_children():
            self.cart_tree.delete(item)
        
        self.total_amount_label.config(text="₹0.00")
        self.final_total_label.config(text="₹0.00")
        self.balance_label.config(text="₹0.00")
        self.paid_amount_entry.delete(0, tk.END)
        self.paid_amount_entry.insert(0, "0")
        self.discount_entry.delete(0, tk.END)
        self.discount_entry.insert(0, "0")
        self.discount_type.current(0)
        self.generate_default_customer()
        self.product_combo.set('')
        self.price_label.config(text="₹0.00")
        self.purchase_price_label.config(text="₹0.00")
        self.available_stock_label.config(text="0")
        self.quantity_entry.delete(0, tk.END)
        self.quantity_entry.insert(0, "1")
        self.item_total_label.config(text="₹0.00")
        self.sales_category_combo.set('')
        self.barcode_search_entry.delete(0, tk.END)
        self.payment_mode.set('रोख')
    
    def get_print_setting(self, key):
        try:
            self.db.cursor.execute("SELECT " + key + " FROM print_settings LIMIT 1")
            result = self.db.cursor.fetchone()
            if result:
                return result[0]
        except:
            pass
        return None
    
    def show_bill_print_window(self, invoice_no, customer_name, total, discount, 
                              final_total, paid, balance, payment_mode):
        bill_window = tk.Toplevel(self.app.root)
        bill_window.title("बिल प्रिंट आणि पूर्वावलोकन")
        bill_window.geometry("500x700")
        bill_window.configure(bg='#f0f0f0')
        bill_window.transient(self.app.root)
        bill_window.grab_set()
        self.app.center_dialog(bill_window)
        
        main_frame = tk.Frame(bill_window, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        header_frame = tk.Frame(main_frame, bg='#ffffff', relief=tk.RAISED, bd=2)
        header_frame.pack(fill=tk.X, pady=(0, 10))
        tk.Label(header_frame, text="📄 बिल पूर्वावलोकन", 
                bg='#ffffff', fg='#1a1a2e', 
                font=('Arial', 16, 'bold')).pack(pady=8)
        
        preview_frame = tk.LabelFrame(main_frame, text="बिल तपशील", 
                                     bg='#ffffff', font=('Arial', 11, 'bold'),
                                     bd=2, relief=tk.GROOVE)
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        text_frame = tk.Frame(preview_frame, bg='#ffffff')
        text_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        bill_text = tk.Text(text_frame, bg='white', font=('Courier New', 10),
                           height=20, yscrollcommand=scrollbar.set,
                           wrap=tk.WORD, relief=tk.FLAT, bd=1)
        bill_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=bill_text.yview)
        
        header_text = self.get_print_setting('header_text')
        footer_text = self.get_print_setting('footer_text')
        
        bill_content = "="*50 + "\n"
        if header_text:
            bill_content += f"{header_text:^50}\n"
            bill_content += "="*50 + "\n"
        
        bill_content += f"{self.app.shop_name:^50}\n"
        bill_content += "="*50 + "\n"
        bill_content += f"{'बिल क्रमांक:':<18} {invoice_no}\n"
        bill_content += f"{'तारीख:':<18} {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}\n"
        bill_content += f"{'ग्राहक:':<18} {customer_name}\n"
        bill_content += "-"*50 + "\n"
        bill_content += f"{'उत्पादन':<25} {'नग':<6} {'दर':<8} {'एकूण':<10}\n"
        bill_content += "-"*50 + "\n"
        
        for item in self.sale_cart:
            product_name = item['name'][:23]
            quantity = str(item['quantity'])
            price = f"₹{item['price']:.2f}"
            item_total = f"₹{item['total']:.2f}"
            bill_content += f"{product_name:<25} {quantity:<6} {price:<8} {item_total:<10}\n"
        
        bill_content += "="*50 + "\n"
        bill_content += f"{'एकूण बिल:':<40} ₹{total:>10.2f}\n"
        if discount > 0:
            bill_content += f"{'सवलत:':<40} ₹{discount:>10.2f}\n"
        bill_content += f"{'सवलतीनंतर बिल:':<40} ₹{final_total:>10.2f}\n"
        bill_content += f"{'जमा रक्कम:':<40} ₹{paid:>10.2f}\n"
        if balance > 0:
            bill_content += f"{'बाकी रक्कम:':<40} ₹{balance:>10.2f} (उधारी)\n"
        else:
            bill_content += f"{'बाकी रक्कम:':<40} ₹{balance:>10.2f}\n"
        bill_content += f"{'पेमेंट मोड:':<40} {payment_mode:>10}\n"
        bill_content += "="*50 + "\n"
        if footer_text:
            bill_content += f"{footer_text:^50}\n"
            bill_content += "="*50 + "\n"
        bill_content += f"{'धन्यवाद! पुन्हा भेट द्या!':^50}\n"
        bill_content += "="*50 + "\n"
        
        bill_text.insert(tk.END, bill_content)
        bill_text.config(state=tk.DISABLED)
        
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(fill=tk.X)
        button_subframe = tk.Frame(button_frame, bg='#f0f0f0')
        button_subframe.pack(expand=True)
        
        print_btn = tk.Button(button_subframe, text="🖨️ प्रिंट करा", bg='#0fcea7', fg='white',
                            font=('Arial', 11, 'bold'), padx=15, pady=8,
                            command=lambda: self.print_bill_pdf(invoice_no, customer_name, total, 
                                                              discount, final_total, paid, balance, 
                                                              payment_mode, bill_window))
        print_btn.pack(side=tk.LEFT, padx=5)
        
        close_btn = tk.Button(button_subframe, text="✕ बंद करा", bg='#e94560', fg='white',
                            font=('Arial', 11, 'bold'), padx=15, pady=8,
                            command=lambda: self.close_bill_window(bill_window))
        close_btn.pack(side=tk.LEFT, padx=5)
        
        bill_window.bind('<Escape>', lambda e: self.close_bill_window(bill_window))
    
    def print_bill_pdf(self, invoice_no, customer_name, total, discount, final_total, 
                      paid, balance, payment_mode, bill_window):
        try:
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
            pdf_path = temp_file.name
            
            c = canvas.Canvas(pdf_path, pagesize=(3.5*inch, 11*inch))
            
            font_size_val = self.get_print_setting('font_size')
            if not font_size_val:
                font_size_val = 10
            
            c.setFont("Helvetica-Bold", font_size_val + 2)
            y = 10.5*inch
            
            header_text = self.get_print_setting('header_text')
            if header_text:
                c.drawCentredString(1.75*inch, y, header_text)
                y -= 0.2*inch
                c.setLineWidth(0.8)
                c.line(0.5*inch, y, 3.0*inch, y)
                y -= 0.2*inch
            
            c.drawCentredString(1.75*inch, y, self.app.shop_name)
            y -= 0.2*inch
            c.setLineWidth(0.8)
            c.line(0.5*inch, y, 3.0*inch, y)
            y -= 0.25*inch
            
            c.setFont("Helvetica", font_size_val)
            c.drawString(0.5*inch, y, f"बिल क्रमांक: {invoice_no}")
            y -= 0.18*inch
            c.drawString(0.5*inch, y, f"तारीख: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
            y -= 0.18*inch
            c.drawString(0.5*inch, y, f"ग्राहक: {customer_name}")
            y -= 0.18*inch
            
            c.setLineWidth(0.4)
            c.line(0.5*inch, y, 3.0*inch, y)
            y -= 0.2*inch
            
            c.setFont("Helvetica-Bold", font_size_val)
            c.drawString(0.5*inch, y, "उत्पादन")
            c.drawString(2.2*inch, y, "नग")
            c.drawString(2.5*inch, y, "दर")
            c.drawRightString(3.0*inch, y, "एकूण")
            y -= 0.18*inch
            
            c.setLineWidth(0.25)
            c.line(0.5*inch, y, 3.0*inch, y)
            y -= 0.18*inch
            
            c.setFont("Helvetica", font_size_val - 1)
            for item in self.sale_cart:
                if y < 1.5*inch:
                    c.showPage()
                    c.setFont("Helvetica", font_size_val - 1)
                    y = 10.5*inch
                product_name = item['name'][:18]
                c.drawString(0.5*inch, y, product_name)
                c.drawString(2.2*inch, y, f"x{item['quantity']}")
                c.drawString(2.5*inch, y, f"₹{item['price']:.2f}")
                c.drawRightString(3.0*inch, y, f"₹{item['total']:.2f}")
                y -= 0.18*inch
            
            y -= 0.18*inch
            c.setLineWidth(0.8)
            c.line(0.5*inch, y, 3.0*inch, y)
            y -= 0.2*inch
            
            c.setFont("Helvetica", font_size_val)
            c.drawString(0.5*inch, y, "एकूण बिल:")
            c.drawRightString(3.0*inch, y, f"₹{total:.2f}")
            y -= 0.18*inch
            
            if discount > 0:
                c.drawString(0.5*inch, y, "सवलत:")
                c.drawRightString(3.0*inch, y, f"₹{discount:.2f}")
                y -= 0.18*inch
            
            c.setFont("Helvetica-Bold", font_size_val + 1)
            c.drawString(0.5*inch, y, "सवलतीनंतर बिल:")
            c.drawRightString(3.0*inch, y, f"₹{final_total:.2f}")
            y -= 0.18*inch
            
            c.setFont("Helvetica", font_size_val)
            c.drawString(0.5*inch, y, f"जमा रक्कम: ₹{paid:.2f}")
            y -= 0.18*inch
            
            if balance > 0:
                c.setFont("Helvetica-Bold", font_size_val)
                c.drawString(0.5*inch, y, f"बाकी रक्कम: ₹{balance:.2f}")
                c.setFont("Helvetica", font_size_val - 1)
                c.drawString(0.5*inch, y-0.12*inch, "(उधारी)")
                y -= 0.3*inch
            else:
                c.drawString(0.5*inch, y, f"बाकी रक्कम: ₹{balance:.2f}")
                y -= 0.18*inch
            
            c.drawString(0.5*inch, y, f"पेमेंट: {payment_mode}")
            y -= 0.25*inch
            
            c.setLineWidth(0.8)
            c.line(0.5*inch, y, 3.0*inch, y)
            y -= 0.2*inch
            
            footer_text = self.get_print_setting('footer_text')
            if footer_text:
                c.setFont("Helvetica", font_size_val - 1)
                c.drawCentredString(1.75*inch, y, footer_text)
                y -= 0.18*inch
                c.setLineWidth(0.4)
                c.line(0.5*inch, y, 3.0*inch, y)
                y -= 0.18*inch
            
            c.setFont("Helvetica-Oblique", font_size_val)
            c.drawCentredString(1.75*inch, y, "धन्यवाद! पुन्हा भेट द्या!")
            c.save()
            
            if sys.platform == "win32":
                os.startfile(pdf_path, "print")
            elif sys.platform == "darwin":
                subprocess.Popen(['open', pdf_path])
            else:
                subprocess.Popen(['xdg-open', pdf_path])
            
            self.close_bill_window(bill_window)
        except Exception as e:
            self.app.show_messagebox("त्रुटी", f"बिल प्रिंट त्रुटी: {str(e)}")
    
    def close_bill_window(self, bill_window):
        bill_window.destroy()
        self.clear_sale_cart()
    
    def refresh_sales_tab(self):
        self.load_categories_for_sale()
        self.load_customers_for_sale()
        self.generate_default_customer()
        self.clear_sale_cart()