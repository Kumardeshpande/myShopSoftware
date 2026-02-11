import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import random
import string
import tempfile
import os
import sys
import subprocess
from reportlab.lib.pagesizes import A6
from reportlab.pdfgen import canvas

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class StockTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = app.db
        self.setup_stock_content()
    
    # ... बाकीचा कोड तसाच ...
    
    def setup_stock_content(self):
        main_container = tk.Frame(self.parent, bg='white')
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        main_container.grid_rowconfigure(0, weight=0)
        main_container.grid_rowconfigure(1, weight=1)
        main_container.grid_columnconfigure(0, weight=1)
        
        header_frame = tk.Frame(main_container, bg='white')
        header_frame.grid(row=0, column=0, sticky='ew', pady=(0, 15), padx=10)
        tk.Label(header_frame, text="📦 स्टॉक व्यवस्थापन", 
                font=('Arial', 20, 'bold'), bg='white').pack(side=tk.LEFT)
        
        self.stock_notebook = ttk.Notebook(main_container)
        self.stock_notebook.grid(row=1, column=0, sticky='nsew', padx=10, pady=10)
        
        # Stock Tab
        stock_tab = tk.Frame(self.stock_notebook, bg='white')
        self.stock_notebook.add(stock_tab, text="स्टॉक")
        stock_tab.grid_rowconfigure(0, weight=1)
        stock_tab.grid_columnconfigure(0, weight=1)
        self.setup_stock_tab(stock_tab)
        
        # Category & Barcode Tab
        category_tab = tk.Frame(self.stock_notebook, bg='white')
        self.stock_notebook.add(category_tab, text="कॅटेगरी - बारकोड")
        category_tab.grid_rowconfigure(0, weight=1)
        category_tab.grid_columnconfigure(0, weight=1)
        self.setup_category_tab(category_tab)
    
    def setup_stock_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Search Frame
        search_frame = tk.Frame(main_frame, bg='white')
        search_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(search_frame, text="उत्पादन शोधा:", bg='white', 
                font=('Arial', 10)).pack(side=tk.LEFT)
        
        self.stock_search_entry = tk.Entry(search_frame, width=30, font=('Arial', 10))
        self.stock_search_entry.pack(side=tk.LEFT, padx=5)
        self.stock_search_entry.bind('<Return>', lambda e: self.search_stock())
        
        search_btn = tk.Button(search_frame, text="🔍 शोधा", bg='#3a86ff', fg='white',
                              font=('Arial', 10), command=self.search_stock)
        search_btn.pack(side=tk.LEFT, padx=5)
        
        new_product_btn = tk.Button(search_frame, text="+ नवीन उत्पादन", bg='#0fcea7', fg='white',
                                   font=('Arial', 10), command=self.add_new_product)
        new_product_btn.pack(side=tk.LEFT, padx=5)
        
        refresh_btn = tk.Button(search_frame, text="🔄 रिफ्रेश", bg='#f0a500', fg='white',
                               font=('Arial', 10), command=self.load_stock_by_category)
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        tk.Label(search_frame, text="कॅटेगिरी:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT, padx=(20,5))
        
        self.stock_category_combo = ttk.Combobox(search_frame, width=20, font=('Arial', 10))
        self.stock_category_combo.pack(side=tk.LEFT, padx=5)
        self.stock_category_combo.bind('<<ComboboxSelected>>', lambda e: self.load_stock_by_category())
        
        # Table Frame
        table_frame = tk.Frame(main_frame, bg='white')
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('क्रमांक', 'उत्पादन', 'बारकोड', 'कॅटेगिरी', 'खरेदी किं.', 'विक्री किं.', 
                   'स्टॉक', 'किमान', 'एकूण किंमत', 'एडिट', 'डिलीट')
        
        self.stock_tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        column_widths = [50, 150, 100, 100, 80, 80, 60, 60, 100, 60, 60]
        for i, (col, width) in enumerate(zip(columns, column_widths)):
            self.stock_tree.heading(col, text=col)
            if i in [0, 4, 5, 6, 7, 8]:
                self.stock_tree.column(col, width=width, anchor='e')
            elif i in [9, 10]:
                self.stock_tree.column(col, width=width, anchor='center')
            else:
                self.stock_tree.column(col, width=width, anchor='w')
        
        self.stock_tree.bind('<Double-1>', self.edit_stock_item)
        
        scrollbar_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.stock_tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.stock_tree.xview)
        self.stock_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.stock_tree.grid(row=0, column=0, sticky='nsew')
        scrollbar_y.grid(row=0, column=1, sticky='ns')
        scrollbar_x.grid(row=1, column=0, sticky='ew')
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        self.load_stock_categories()
        self.load_stock_by_category()
    
    def load_stock_categories(self):
        try:
            self.db.cursor.execute("SELECT DISTINCT category FROM products WHERE category IS NOT NULL AND category != '' ORDER BY category")
            categories = [row[0] for row in self.db.cursor.fetchall()]
            self.stock_category_combo['values'] = ['सर्व'] + categories
            self.stock_category_combo.current(0)
        except:
            pass
    
    def load_stock_by_category(self):
        category = self.stock_category_combo.get()
        for item in self.stock_tree.get_children():
            self.stock_tree.delete(item)
        
        try:
            if category == 'सर्व' or not category:
                self.db.cursor.execute('''
                    SELECT id, name, barcode, category, purchase_price, sale_price, stock, min_stock
                    FROM products 
                    ORDER BY category, name
                ''')
            else:
                self.db.cursor.execute('''
                    SELECT id, name, barcode, category, purchase_price, sale_price, stock, min_stock
                    FROM products 
                    WHERE category = ?
                    ORDER BY name
                ''', (category,))
            
            products = self.db.cursor.fetchall()
            
            for i, product in enumerate(products, 1):
                product_id, name, barcode, category, purchase_price, sale_price, stock, min_stock = product
                total_value = purchase_price * stock
                
                values = (
                    i,
                    name,
                    barcode if barcode else "-",
                    category if category else "-",
                    f"₹{purchase_price:.2f}",
                    f"₹{sale_price:.2f}",
                    stock,
                    min_stock,
                    f"₹{total_value:.2f}",
                    "✏️",
                    "🗑️"
                )
                self.stock_tree.insert('', tk.END, values=values, tags=(f'product_{product_id}',))
        except:
            pass
    
    def search_stock(self):
        search_text = self.stock_search_entry.get().strip()
        category = self.stock_category_combo.get()
        
        if not search_text:
            self.load_stock_by_category()
            return
        
        for item in self.stock_tree.get_children():
            self.stock_tree.delete(item)
        
        try:
            if category == 'सर्व' or not category:
                self.db.cursor.execute('''
                    SELECT id, name, barcode, category, purchase_price, sale_price, stock, min_stock
                    FROM products 
                    WHERE name LIKE ? OR barcode LIKE ? OR category LIKE ?
                    ORDER BY category, name
                ''', (f'%{search_text}%', f'%{search_text}%', f'%{search_text}%'))
            else:
                self.db.cursor.execute('''
                    SELECT id, name, barcode, category, purchase_price, sale_price, stock, min_stock
                    FROM products 
                    WHERE (name LIKE ? OR barcode LIKE ?) AND category = ?
                    ORDER BY name
                ''', (f'%{search_text}%', f'%{search_text}%', category))
            
            products = self.db.cursor.fetchall()
            
            for i, product in enumerate(products, 1):
                product_id, name, barcode, category, purchase_price, sale_price, stock, min_stock = product
                total_value = purchase_price * stock
                
                values = (
                    i,
                    name,
                    barcode if barcode else "-",
                    category if category else "-",
                    f"₹{purchase_price:.2f}",
                    f"₹{sale_price:.2f}",
                    stock,
                    min_stock,
                    f"₹{total_value:.2f}",
                    "✏️",
                    "🗑️"
                )
                self.stock_tree.insert('', tk.END, values=values, tags=(f'product_{product_id}',))
        except:
            pass
    
    def edit_stock_item(self, event):
        item = self.stock_tree.identify_row(event.y)
        column = self.stock_tree.identify_column(event.x)
        
        if not item:
            return
        
        values = self.stock_tree.item(item, 'values')
        product_name = values[1]
        
        if column == '#11':
            confirm = messagebox.askyesno("डिलीट", f"तुम्हाला '{product_name}' डिलीट करायचे आहे का?")
            if confirm:
                self.delete_stock_item(product_name)
        elif column == '#10':
            self.edit_stock_details(product_name)
    
    def delete_stock_item(self, product_name):
        try:
            self.db.cursor.execute("DELETE FROM sale_items WHERE product_name = ?", (product_name,))
            self.db.cursor.execute("DELETE FROM products WHERE name = ?", (product_name,))
            self.db.conn.commit()
            self.load_stock_by_category()
        except:
            pass
    
    def edit_stock_details(self, product_name):
        try:
            self.db.cursor.execute('''
                SELECT id, name, barcode, category, purchase_price, sale_price, stock, min_stock, unit
                FROM products WHERE name = ?
            ''', (product_name,))
            product = self.db.cursor.fetchone()
            
            if not product:
                return
            
            dialog = tk.Toplevel(self.app.root)
            dialog.title("उत्पादन एडिट")
            dialog.geometry("500x400")
            dialog.configure(bg='white')
            dialog.transient(self.app.root)
            dialog.grab_set()
            self.app.center_dialog(dialog)
            
            tk.Label(dialog, text="उत्पादन माहिती एडिट", font=('Arial', 14, 'bold'), bg='white').pack(pady=10)
            
            form_frame = tk.Frame(dialog, bg='white')
            form_frame.pack(pady=10, padx=20)
            
            # Name
            tk.Label(form_frame, text="उत्पादन नाव:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='w')
            name_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
            name_entry.grid(row=0, column=1, padx=5, pady=5)
            name_entry.insert(0, product[1])
            name_entry.bind('<Return>', lambda e: barcode_entry.focus())
            
            # Barcode
            tk.Label(form_frame, text="बारकोड:", bg='white', font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='w')
            barcode_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
            barcode_entry.grid(row=1, column=1, padx=5, pady=5)
            barcode_entry.insert(0, product[2] if product[2] else "")
            barcode_entry.bind('<Return>', lambda e: category_entry.focus())
            
            # Category
            tk.Label(form_frame, text="कॅटेगिरी:", bg='white', font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='w')
            category_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
            category_entry.grid(row=2, column=1, padx=5, pady=5)
            category_entry.insert(0, product[3] if product[3] else "")
            category_entry.bind('<Return>', lambda e: purchase_price_entry.focus())
            
            # Purchase Price
            tk.Label(form_frame, text="खरेदी किंमत:", bg='white', font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='w')
            purchase_price_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
            purchase_price_entry.grid(row=3, column=1, padx=5, pady=5)
            purchase_price_entry.insert(0, str(product[4]))
            purchase_price_entry.bind('<Return>', lambda e: sale_price_entry.focus())
            
            # Sale Price
            tk.Label(form_frame, text="विक्री किंमत:", bg='white', font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='w')
            sale_price_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
            sale_price_entry.grid(row=4, column=1, padx=5, pady=5)
            sale_price_entry.insert(0, str(product[5]))
            sale_price_entry.bind('<Return>', lambda e: stock_entry.focus())
            
            # Stock
            tk.Label(form_frame, text="स्टॉक:", bg='white', font=('Arial', 10)).grid(row=5, column=0, padx=5, pady=5, sticky='w')
            stock_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
            stock_entry.grid(row=5, column=1, padx=5, pady=5)
            stock_entry.insert(0, str(product[6]))
            stock_entry.bind('<Return>', lambda e: min_stock_entry.focus())
            
            # Min Stock
            tk.Label(form_frame, text="किमान स्टॉक:", bg='white', font=('Arial', 10)).grid(row=6, column=0, padx=5, pady=5, sticky='w')
            min_stock_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
            min_stock_entry.grid(row=6, column=1, padx=5, pady=5)
            min_stock_entry.insert(0, str(product[7]))
            min_stock_entry.bind('<Return>', lambda e: unit_entry.focus())
            
            # Unit
            tk.Label(form_frame, text="युनिट:", bg='white', font=('Arial', 10)).grid(row=7, column=0, padx=5, pady=5, sticky='w')
            unit_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
            unit_entry.grid(row=7, column=1, padx=5, pady=5)
            unit_entry.insert(0, product[8] if product[8] else "पीसी")
            unit_entry.bind('<Return>', lambda e: save_changes())
            
            def save_changes():
                try:
                    self.db.cursor.execute('''
                        UPDATE products SET 
                        name = ?, barcode = ?, category = ?, purchase_price = ?, 
                        sale_price = ?, stock = ?, min_stock = ?, unit = ?
                        WHERE id = ?
                    ''', (
                        name_entry.get(),
                        barcode_entry.get() if barcode_entry.get() else None,
                        category_entry.get() if category_entry.get() else None,
                        float(purchase_price_entry.get()),
                        float(sale_price_entry.get()),
                        int(stock_entry.get()),
                        int(min_stock_entry.get()),
                        unit_entry.get(),
                        product[0]
                    ))
                    self.db.conn.commit()
                    dialog.destroy()
                    self.load_stock_by_category()
                except Exception as e:
                    self.app.show_messagebox("त्रुटी", f"अपडेट त्रुटी: {str(e)}")
            
            button_frame = tk.Frame(dialog, bg='white')
            button_frame.pack(pady=20)
            
            save_btn = tk.Button(button_frame, text="💾 सेव्ह करा", bg='#0fcea7', fg='white',
                               font=('Arial', 10), command=save_changes)
            save_btn.pack(side=tk.LEFT, padx=10)
            
            cancel_btn = tk.Button(button_frame, text="रद्द करा", bg='#e94560', fg='white',
                                 font=('Arial', 10), command=dialog.destroy)
            cancel_btn.pack(side=tk.LEFT, padx=10)
        except Exception as e:
            self.app.show_messagebox("त्रुटी", f"एडिट त्रुटी: {str(e)}")
    
    def add_new_product(self):
        dialog = tk.Toplevel(self.app.root)
        dialog.title("नवीन उत्पादन")
        dialog.geometry("500x400")
        dialog.configure(bg='white')
        dialog.transient(self.app.root)
        dialog.grab_set()
        self.app.center_dialog(dialog)
        
        tk.Label(dialog, text="नवीन उत्पादन माहिती", font=('Arial', 14, 'bold'), bg='white').pack(pady=10)
        
        form_frame = tk.Frame(dialog, bg='white')
        form_frame.pack(pady=10, padx=20)
        
        # Name
        tk.Label(form_frame, text="उत्पादन नाव*:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='w')
        name_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        name_entry.grid(row=0, column=1, padx=5, pady=5)
        name_entry.bind('<Return>', lambda e: barcode_entry.focus())
        
        # Barcode
        tk.Label(form_frame, text="बारकोड:", bg='white', font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='w')
        barcode_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        barcode_entry.grid(row=1, column=1, padx=5, pady=5)
        barcode_entry.bind('<Return>', lambda e: category_entry.focus())
        
        # Category
        tk.Label(form_frame, text="कॅटेगिरी:", bg='white', font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='w')
        category_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        category_entry.grid(row=2, column=1, padx=5, pady=5)
        category_entry.bind('<Return>', lambda e: purchase_price_entry.focus())
        
        # Purchase Price
        tk.Label(form_frame, text="खरेदी किंमत:", bg='white', font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='w')
        purchase_price_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        purchase_price_entry.grid(row=3, column=1, padx=5, pady=5)
        purchase_price_entry.insert(0, "0")
        purchase_price_entry.bind('<Return>', lambda e: sale_price_entry.focus())
        
        # Sale Price
        tk.Label(form_frame, text="विक्री किंमत:", bg='white', font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='w')
        sale_price_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        sale_price_entry.grid(row=4, column=1, padx=5, pady=5)
        sale_price_entry.insert(0, "0")
        sale_price_entry.bind('<Return>', lambda e: stock_entry.focus())
        
        # Stock
        tk.Label(form_frame, text="स्टॉक:", bg='white', font=('Arial', 10)).grid(row=5, column=0, padx=5, pady=5, sticky='w')
        stock_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        stock_entry.grid(row=5, column=1, padx=5, pady=5)
        stock_entry.insert(0, "0")
        stock_entry.bind('<Return>', lambda e: min_stock_entry.focus())
        
        # Min Stock
        tk.Label(form_frame, text="किमान स्टॉक:", bg='white', font=('Arial', 10)).grid(row=6, column=0, padx=5, pady=5, sticky='w')
        min_stock_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        min_stock_entry.grid(row=6, column=1, padx=5, pady=5)
        min_stock_entry.insert(0, "10")
        min_stock_entry.bind('<Return>', lambda e: unit_entry.focus())
        
        # Unit
        tk.Label(form_frame, text="युनिट:", bg='white', font=('Arial', 10)).grid(row=7, column=0, padx=5, pady=5, sticky='w')
        unit_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        unit_entry.grid(row=7, column=1, padx=5, pady=5)
        unit_entry.insert(0, "पीसी")
        unit_entry.bind('<Return>', lambda e: save_product())
        
        def save_product():
            name = name_entry.get().strip()
            if not name:
                self.app.show_messagebox("त्रुटी", "कृपया उत्पादनाचे नाव प्रविष्ट करा")
                return
            
            try:
                self.db.cursor.execute('''
                    INSERT INTO products (barcode, name, category, purchase_price, 
                                        sale_price, stock, min_stock, unit, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    barcode_entry.get() if barcode_entry.get() else None,
                    name,
                    category_entry.get() if category_entry.get() else None,
                    float(purchase_price_entry.get()),
                    float(sale_price_entry.get()),
                    int(stock_entry.get()),
                    int(min_stock_entry.get()),
                    unit_entry.get(),
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ))
                self.db.conn.commit()
                dialog.destroy()
                self.load_stock_by_category()
            except Exception as e:
                self.app.show_messagebox("त्रुटी", f"उत्पादन जोड त्रुटी: {str(e)}")
        
        button_frame = tk.Frame(dialog, bg='white')
        button_frame.pack(pady=20)
        
        save_btn = tk.Button(button_frame, text="💾 सेव्ह करा", bg='#0fcea7', fg='white',
                           font=('Arial', 10), command=save_product)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        cancel_btn = tk.Button(button_frame, text="रद्द करा", bg='#e94560', fg='white',
                             font=('Arial', 10), command=dialog.destroy)
        cancel_btn.pack(side=tk.LEFT, padx=10)
    
    def setup_category_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Left Frame - Category Management
        left_frame = tk.Frame(main_frame, bg='white')
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Add Category
        add_category_frame = tk.LabelFrame(left_frame, text="नवीन कॅटेगिरी जोडा", bg='white', font=('Arial', 10, 'bold'))
        add_category_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(add_category_frame, text="नवीन कॅटेगिरी नाव:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT, padx=10, pady=10)
        
        self.new_category_entry = tk.Entry(add_category_frame, width=25, font=('Arial', 10))
        self.new_category_entry.pack(side=tk.LEFT, padx=5, pady=10)
        self.new_category_entry.bind('<Return>', lambda e: self.add_category())
        
        add_btn = tk.Button(add_category_frame, text="➕ जोडा", bg='#0fcea7', fg='white',
                          font=('Arial', 10), command=self.add_category)
        add_btn.pack(side=tk.LEFT, padx=10, pady=10)
        
        # Category Details
        details_frame = tk.LabelFrame(left_frame, text="कॅटेगिरी विवरण", bg='white', font=('Arial', 10, 'bold'))
        details_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('कॅटेगिरी', 'उत्पादन संख्या', 'एकूण किंमत', 'एडिट', 'डिलीट')
        self.category_tree = ttk.Treeview(details_frame, columns=columns, show='headings', height=15)
        
        column_widths = [150, 120, 120, 60, 60]
        for i, (col, width) in enumerate(zip(columns, column_widths)):
            self.category_tree.heading(col, text=col)
            if i in [3, 4]:
                self.category_tree.column(col, width=width, anchor='center')
            else:
                self.category_tree.column(col, width=width, anchor='w')
        
        self.category_tree.bind('<Double-1>', self.handle_category_tree_double_click)
        
        scrollbar_y = ttk.Scrollbar(details_frame, orient=tk.VERTICAL, command=self.category_tree.yview)
        scrollbar_x = ttk.Scrollbar(details_frame, orient=tk.HORIZONTAL, command=self.category_tree.xview)
        self.category_tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        self.category_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Right Frame - Barcode Management
        right_frame = tk.Frame(main_frame, bg='white')
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        barcode_frame = tk.LabelFrame(right_frame, text="बारकोड व्यवस्थापन", bg='white', font=('Arial', 10, 'bold'))
        barcode_frame.pack(fill=tk.BOTH, expand=True)
        
        # Filter
        filter_frame = tk.Frame(barcode_frame, bg='white')
        filter_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(filter_frame, text="बारकोड फिल्टर:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT)
        
        self.barcode_filter_combo = ttk.Combobox(filter_frame, values=['सर्व', 'बारकोड असलेले', 'बारकोड नसलेले'], 
                                                width=15, font=('Arial', 10), state='readonly')
        self.barcode_filter_combo.pack(side=tk.LEFT, padx=5)
        self.barcode_filter_combo.current(0)
        self.barcode_filter_combo.bind('<<ComboboxSelected>>', lambda e: self.load_barcode_products())
        
        # Search & Barcode
        search_frame = tk.Frame(barcode_frame, bg='white')
        search_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Label(search_frame, text="उत्पादन शोधा:", bg='white', font=('Arial', 10)).pack(side=tk.LEFT)
        
        self.product_search_combo = ttk.Combobox(search_frame, width=25, font=('Arial', 10))
        self.product_search_combo.pack(side=tk.LEFT, padx=5)
        self.product_search_combo.bind('<KeyRelease>', self.search_products_for_barcode)
        self.product_search_combo.bind('<<ComboboxSelected>>', self.load_product_for_barcode)
        
        self.barcode_entry_cat = tk.Entry(search_frame, width=20, font=('Arial', 10))
        self.barcode_entry_cat.pack(side=tk.LEFT, padx=5)
        self.barcode_entry_cat.insert(0, "")
        
        generate_btn = tk.Button(search_frame, text="🔢 जनरेट", bg='#3a86ff', fg='white',
                               font=('Arial', 10), command=self.generate_barcode)
        generate_btn.pack(side=tk.LEFT, padx=5)
        
        save_btn = tk.Button(search_frame, text="💾 सेव्ह", bg='#0fcea7', fg='white',
                           font=('Arial', 10), command=self.save_barcode)
        save_btn.pack(side=tk.LEFT, padx=5)
        
        print_btn = tk.Button(search_frame, text="🖨️ प्रिंट", bg='#f0a500', fg='white',
                            font=('Arial', 10), command=self.print_barcode)
        print_btn.pack(side=tk.LEFT, padx=5)
        
        # Barcode List
        barcode_list_frame = tk.Frame(barcode_frame, bg='white')
        barcode_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        barcode_columns = ('उत्पादन', 'बारकोड', 'कॅटेगिरी')
        self.barcode_tree = ttk.Treeview(barcode_list_frame, columns=barcode_columns, show='headings', height=15)
        
        for col in barcode_columns:
            self.barcode_tree.heading(col, text=col)
            self.barcode_tree.column(col, width=150, anchor='w')
        
        barcode_scrollbar = ttk.Scrollbar(barcode_list_frame, orient=tk.VERTICAL, command=self.barcode_tree.yview)
        self.barcode_tree.configure(yscrollcommand=barcode_scrollbar.set)
        
        self.barcode_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        barcode_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.load_category_details()
        self.load_all_products_for_search()
        self.load_barcode_products()
    
    def search_products_for_barcode(self, event):
        search_text = self.product_search_combo.get().strip()
        if len(search_text) < 2:
            return
        
        try:
            self.db.cursor.execute("SELECT name FROM products WHERE name LIKE ? ORDER BY name LIMIT 10", 
                                  (f'%{search_text}%',))
            products = [row[0] for row in self.db.cursor.fetchall()]
            self.product_search_combo['values'] = products
        except:
            pass
    
    def load_product_for_barcode(self, event):
        product_name = self.product_search_combo.get()
        if product_name:
            try:
                self.db.cursor.execute("SELECT barcode FROM products WHERE name = ?", (product_name,))
                result = self.db.cursor.fetchone()
                if result:
                    barcode = result[0]
                    self.barcode_entry_cat.delete(0, tk.END)
                    self.barcode_entry_cat.insert(0, barcode if barcode else "")
            except:
                pass
    
    def load_all_products_for_search(self):
        try:
            self.db.cursor.execute("SELECT name FROM products ORDER BY name")
            products = [row[0] for row in self.db.cursor.fetchall()]
            self.product_search_combo['values'] = products
        except:
            pass
    
    def generate_barcode(self):
        barcode = ''.join(random.choices(string.digits, k=13))
        self.barcode_entry_cat.delete(0, tk.END)
        self.barcode_entry_cat.insert(0, barcode)
    
    def save_barcode(self):
        product_name = self.product_search_combo.get()
        barcode = self.barcode_entry_cat.get().strip()
        
        if not product_name:
            self.app.show_messagebox("त्रुटी", "कृपया उत्पादन निवडा")
            return
        
        if not barcode:
            self.app.show_messagebox("त्रुटी", "कृपया बारकोड प्रविष्ट करा")
            return
        
        try:
            self.db.cursor.execute("SELECT name FROM products WHERE barcode = ? AND name != ?", (barcode, product_name))
            existing_product = self.db.cursor.fetchone()
            
            if existing_product:
                self.app.show_messagebox("त्रुटी", f"हा बारकोड आधीच '{existing_product[0]}' या उत्पादनासाठी वापरला आहे")
                return
            
            self.db.cursor.execute("UPDATE products SET barcode = ? WHERE name = ?", (barcode, product_name))
            self.db.conn.commit()
            
            self.barcode_entry_cat.delete(0, tk.END)
            self.product_search_combo.set('')
            self.load_barcode_products()
        except Exception as e:
            self.app.show_messagebox("त्रुटी", f"बारकोड सेव त्रुटी: {str(e)}")
    
    def print_barcode(self):
        product_name = self.product_search_combo.get()
        barcode = self.barcode_entry_cat.get().strip()
        
        if not product_name or not barcode:
            self.app.show_messagebox("त्रुटी", "कृपया उत्पादन आणि बारकोड निवडा")
            return
        
        try:
            from reportlab.lib.pagesizes import A6
            
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
            pdf_path = temp_file.name
            
            c = canvas.Canvas(pdf_path, pagesize=A6)
            width, height = A6
            
            c.setFont("Helvetica-Bold", 14)
            c.drawString(20, height - 40, self.app.shop_name)
            
            c.setFont("Helvetica", 10)
            c.drawString(20, height - 70, product_name[:30])
            
            c.setFont("Helvetica-Bold", 20)
            c.drawString(20, height - 110, barcode)
            
            c.setFont("Helvetica", 8)
            c.drawString(20, height - 130, f"किंमत: ₹{self.get_product_price(product_name):.2f}")
            
            c.save()
            
            if sys.platform == "win32":
                os.startfile(pdf_path, "print")
            elif sys.platform == "darwin":
                subprocess.Popen(['open', pdf_path])
            else:
                subprocess.Popen(['xdg-open', pdf_path])
        except Exception as e:
            self.app.show_messagebox("त्रुटी", f"बारकोड प्रिंट त्रुटी: {str(e)}")
    
    def get_product_price(self, product_name):
        try:
            self.db.cursor.execute("SELECT sale_price FROM products WHERE name = ?", (product_name,))
            result = self.db.cursor.fetchone()
            if result:
                return result[0]
        except:
            pass
        return 0.0
    
    def handle_category_tree_double_click(self, event):
        item = self.category_tree.identify_row(event.y)
        column = self.category_tree.identify_column(event.x)
        
        if not item:
            return
        
        values = self.category_tree.item(item, 'values')
        category_name = values[0]
        
        if column == '#4':
            confirm = messagebox.askyesno("डिलीट", f"तुम्हाला '{category_name}' कॅटेगिरी डिलीट करायची आहे का?")
            if confirm:
                self.delete_category(category_name)
        elif column == '#3':
            new_name = tk.simpledialog.askstring("कॅटेगिरी नाव बदला", "नवीन नाव प्रविष्ट करा:", initialvalue=category_name)
            if new_name and new_name != category_name:
                self.edit_category(category_name, new_name)
    
    def add_category(self):
        category_name = self.new_category_entry.get().strip()
        if not category_name:
            self.app.show_messagebox("त्रुटी", "कृपया कॅटेगिरी नाव प्रविष्ट करा")
            return
        
        try:
            self.db.cursor.execute("INSERT INTO products (category, name) VALUES (?, 'डमी')", (category_name,))
            self.db.conn.commit()
            self.new_category_entry.delete(0, tk.END)
            self.load_category_details()
        except Exception as e:
            self.app.show_messagebox("त्रुटी", f"कॅटेगिरी जोड त्रुटी: {str(e)}")
    
    def edit_category(self, old_category, new_category):
        if new_category and new_category != old_category:
            try:
                self.db.cursor.execute("UPDATE products SET category = ? WHERE category = ?", (new_category, old_category))
                self.db.conn.commit()
                self.load_category_details()
            except Exception as e:
                self.app.show_messagebox("त्रुटी", f"कॅटेगिरी बदल त्रुटी: {str(e)}")
    
    def delete_category(self, category):
        if not category:
            return
        
        try:
            self.db.cursor.execute("SELECT COUNT(*) FROM products WHERE category = ? AND name != 'डमी'", (category,))
            count = self.db.cursor.fetchone()[0]
            
            if count > 0:
                self.app.show_messagebox("त्रुटी", f"या कॅटेगिरीमध्ये {count} उत्पादन आहेत. फक्त रिकामी कॅटेगिरी डिलीट करता येईल.")
                return
            
            self.db.cursor.execute("DELETE FROM products WHERE category = ? AND name = 'डमी'", (category,))
            self.db.conn.commit()
            self.load_category_details()
        except Exception as e:
            self.app.show_messagebox("त्रुटी", f"कॅटेगिरी डिलीट त्रुटी: {str(e)}")
    
    def load_category_details(self):
        for item in self.category_tree.get_children():
            self.category_tree.delete(item)
        
        try:
            self.db.cursor.execute('''
                SELECT category, COUNT(*) as product_count, SUM(sale_price * stock) as total_value
                FROM products 
                WHERE category IS NOT NULL AND category != '' AND name != 'डमी'
                GROUP BY category
                ORDER BY category
            ''')
            categories = self.db.cursor.fetchall()
            
            for category in categories:
                cat_name, count, total = category
                self.category_tree.insert('', tk.END, values=(cat_name, count, f"₹{total or 0:.2f}", "✏️", "🗑️"))
        except:
            pass
    
    def load_barcode_products(self):
        for item in self.barcode_tree.get_children():
            self.barcode_tree.delete(item)
        
        filter_type = self.barcode_filter_combo.get()
        
        try:
            if filter_type == 'बारकोड असलेले':
                query = '''
                    SELECT name, barcode, category
                    FROM products 
                    WHERE barcode IS NOT NULL AND barcode != ''
                    ORDER BY category, name
                    LIMIT 50
                '''
            elif filter_type == 'बारकोड नसलेले':
                query = '''
                    SELECT name, barcode, category
                    FROM products 
                    WHERE barcode IS NULL OR barcode = ''
                    ORDER BY category, name
                    LIMIT 50
                '''
            else:
                query = '''
                    SELECT name, barcode, category
                    FROM products 
                    ORDER BY category, name
                    LIMIT 50
                '''
            
            self.db.cursor.execute(query)
            products = self.db.cursor.fetchall()
            
            for product in products:
                name, barcode, category = product
                self.barcode_tree.insert('', tk.END, values=(name, barcode if barcode else "", category if category else ""))
        except:
            pass
    
    def refresh_stock_tab(self):
        self.load_stock_categories()
        self.load_stock_by_category()
        self.load_category_details()
        self.load_all_products_for_search()
        self.load_barcode_products()