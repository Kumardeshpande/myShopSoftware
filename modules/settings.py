import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class SettingsTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = app.db
        self.setup_settings_content()
    
    # ... बाकीचा कोड तसाच ...
    
    def setup_settings_content(self):
        main_container = tk.Frame(self.parent, bg='white')
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        header_frame = tk.Frame(main_container, bg='white')
        header_frame.pack(fill=tk.X, pady=(0, 15), padx=10)
        tk.Label(header_frame, text="⚙️ सेटिंग", 
                font=('Arial', 20, 'bold'), bg='white').pack(side=tk.LEFT)
        
        self.settings_notebook = ttk.Notebook(main_container)
        self.settings_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Business Info Tab
        business_info_tab = tk.Frame(self.settings_notebook, bg='white')
        self.settings_notebook.add(business_info_tab, text="व्यवसाय माहिती")
        self.setup_business_info_tab(business_info_tab)
        
        # Print Settings Tab
        print_settings_tab = tk.Frame(self.settings_notebook, bg='white')
        self.settings_notebook.add(print_settings_tab, text="बिल प्रिंटिंग सेटिंग")
        self.setup_print_settings_tab(print_settings_tab)
        
        # Backup Tab
        backup_tab = tk.Frame(self.settings_notebook, bg='white')
        self.settings_notebook.add(backup_tab, text="बॅकअप")
        self.setup_backup_tab(backup_tab)
        
        # User Settings Tab
        user_settings_tab = tk.Frame(self.settings_notebook, bg='white')
        self.settings_notebook.add(user_settings_tab, text="वापरकर्ते सेटिंग")
        self.setup_user_settings_tab(user_settings_tab)
    
    def setup_business_info_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="🏢 व्यवसाय माहिती", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=(0, 20))
        
        form_frame = tk.LabelFrame(main_frame, text="माहिती भरा", bg='white', font=('Arial', 10, 'bold'))
        form_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Shop Name
        tk.Label(form_frame, text="दुकानाचे नाव:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=10, pady=10, sticky='w')
        self.shop_name_entry = tk.Entry(form_frame, width=40, font=('Arial', 10))
        self.shop_name_entry.grid(row=0, column=1, padx=10, pady=10, sticky='w')
        self.shop_name_entry.insert(0, self.app.shop_name)
        self.shop_name_entry.bind('<Return>', lambda e: self.owner_name_entry.focus())
        
        # Owner Name
        tk.Label(form_frame, text="मालकाचे नाव:", bg='white', font=('Arial', 10)).grid(row=1, column=0, padx=10, pady=10, sticky='w')
        self.owner_name_entry = tk.Entry(form_frame, width=40, font=('Arial', 10))
        self.owner_name_entry.grid(row=1, column=1, padx=10, pady=10, sticky='w')
        self.owner_name_entry.bind('<Return>', lambda e: self.address_entry.focus())
        
        # Address
        tk.Label(form_frame, text="पत्ता:", bg='white', font=('Arial', 10)).grid(row=2, column=0, padx=10, pady=10, sticky='w')
        self.address_entry = tk.Entry(form_frame, width=40, font=('Arial', 10))
        self.address_entry.grid(row=2, column=1, padx=10, pady=10, sticky='w')
        self.address_entry.bind('<Return>', lambda e: self.save_business_info())
        
        # Phone
        tk.Label(form_frame, text="फोन:", bg='white', font=('Arial', 10)).grid(row=3, column=0, padx=10, pady=10, sticky='w')
        self.phone_entry = tk.Entry(form_frame, width=40, font=('Arial', 10))
        self.phone_entry.grid(row=3, column=1, padx=10, pady=10, sticky='w')
        
        # Email
        tk.Label(form_frame, text="ईमेल:", bg='white', font=('Arial', 10)).grid(row=4, column=0, padx=10, pady=10, sticky='w')
        self.email_entry = tk.Entry(form_frame, width=40, font=('Arial', 10))
        self.email_entry.grid(row=4, column=1, padx=10, pady=10, sticky='w')
        
        # GST No
        tk.Label(form_frame, text="GST क्रमांक:", bg='white', font=('Arial', 10)).grid(row=5, column=0, padx=10, pady=10, sticky='w')
        self.gst_entry = tk.Entry(form_frame, width=40, font=('Arial', 10))
        self.gst_entry.grid(row=5, column=1, padx=10, pady=10, sticky='w')
        
        self.load_business_info()
        
        def save_business_info():
            shop_name = self.shop_name_entry.get().strip()
            owner_name = self.owner_name_entry.get().strip()
            address = self.address_entry.get().strip()
            phone = self.phone_entry.get().strip()
            email = self.email_entry.get().strip()
            gst = self.gst_entry.get().strip()
            
            if not shop_name:
                self.app.show_messagebox("त्रुटी", "कृपया दुकानाचे नाव प्रविष्ट करा")
                return
            
            try:
                self.db.cursor.execute("SELECT COUNT(*) FROM shop_info")
                count = self.db.cursor.fetchone()[0]
                
                if count == 0:
                    self.db.cursor.execute('''
                        INSERT INTO shop_info (shop_name, owner_name, address, phone, email, gst_no)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (shop_name, owner_name, address, phone, email, gst))
                else:
                    self.db.cursor.execute('''
                        UPDATE shop_info SET shop_name = ?, owner_name = ?, address = ?, 
                        phone = ?, email = ?, gst_no = ?
                    ''', (shop_name, owner_name, address, phone, email, gst))
                
                self.db.conn.commit()
                self.app.shop_name = shop_name
                self.app.root.title(f"{self.app.shop_name} आवृत्ती १.१.०")
                self.app.show_messagebox("यशस्वी", "व्यवसाय माहिती अपडेट झाली")
            except Exception as e:
                self.app.show_messagebox("त्रुटी", f"माहिती सेव्ह त्रुटी: {str(e)}")
        
        save_btn = tk.Button(form_frame, text="💾 सेव्ह करा", bg='#0fcea7', fg='white',
                           font=('Arial', 12), command=save_business_info)
        save_btn.grid(row=6, column=0, columnspan=2, pady=20)
    
    def load_business_info(self):
        try:
            self.db.cursor.execute("SELECT shop_name, owner_name, address, phone, email, gst_no FROM shop_info LIMIT 1")
            result = self.db.cursor.fetchone()
            
            if result:
                shop_name, owner_name, address, phone, email, gst_no = result
                self.shop_name_entry.delete(0, tk.END)
                self.shop_name_entry.insert(0, shop_name if shop_name else "")
                self.owner_name_entry.delete(0, tk.END)
                self.owner_name_entry.insert(0, owner_name if owner_name else "")
                self.address_entry.delete(0, tk.END)
                self.address_entry.insert(0, address if address else "")
                self.phone_entry.delete(0, tk.END)
                self.phone_entry.insert(0, phone if phone else "")
                self.email_entry.delete(0, tk.END)
                self.email_entry.insert(0, email if email else "")
                self.gst_entry.delete(0, tk.END)
                self.gst_entry.insert(0, gst_no if gst_no else "")
        except:
            pass
    
    def setup_print_settings_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="🖨️ बिल प्रिंटिंग सेटिंग", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=(0, 20))
        
        form_frame = tk.LabelFrame(main_frame, text="सेटिंग", bg='white', font=('Arial', 10, 'bold'))
        form_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Header Text
        tk.Label(form_frame, text="हेडर टेक्स्ट:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=10, pady=10, sticky='w')
        self.header_entry = tk.Entry(form_frame, width=40, font=('Arial', 10))
        self.header_entry.grid(row=0, column=1, padx=10, pady=10, sticky='w')
        self.header_entry.bind('<Return>', lambda e: self.footer_entry.focus())
        
        # Footer Text
        tk.Label(form_frame, text="फूटर टेक्स्ट:", bg='white', font=('Arial', 10)).grid(row=1, column=0, padx=10, pady=10, sticky='w')
        self.footer_entry = tk.Entry(form_frame, width=40, font=('Arial', 10))
        self.footer_entry.grid(row=1, column=1, padx=10, pady=10, sticky='w')
        self.footer_entry.bind('<Return>', lambda e: self.font_size_entry.focus())
        
        # Font Size
        tk.Label(form_frame, text="फॉन्ट साइझ:", bg='white', font=('Arial', 10)).grid(row=2, column=0, padx=10, pady=10, sticky='w')
        self.font_size_entry = tk.Entry(form_frame, width=10, font=('Arial', 10))
        self.font_size_entry.grid(row=2, column=1, padx=10, pady=10, sticky='w')
        self.font_size_entry.insert(0, "10")
        self.font_size_entry.bind('<Return>', lambda e: self.save_print_settings())
        
        self.load_print_settings()
        
        def save_print_settings():
            try:
                header_text = self.header_entry.get().strip()
                footer_text = self.footer_entry.get().strip()
                font_size = int(self.font_size_entry.get())
                
                if font_size < 6 or font_size > 20:
                    self.app.show_messagebox("त्रुटी", "फॉन्ट साइझ ६ ते २० दरम्यान असावा")
                    return
                
                self.db.cursor.execute("SELECT COUNT(*) FROM print_settings")
                count = self.db.cursor.fetchone()[0]
                
                if count == 0:
                    self.db.cursor.execute('''
                        INSERT INTO print_settings (header_text, footer_text, font_size)
                        VALUES (?, ?, ?)
                    ''', (header_text, footer_text, font_size))
                else:
                    self.db.cursor.execute('''
                        UPDATE print_settings SET header_text = ?, footer_text = ?, font_size = ?
                    ''', (header_text, footer_text, font_size))
                
                self.db.conn.commit()
                self.app.show_messagebox("यशस्वी", "प्रिंट सेटिंग्स सेव्ह झाल्या")
            except ValueError:
                self.app.show_messagebox("त्रुटी", "कृपया वैध फॉन्ट साइझ प्रविष्ट करा")
            except Exception as e:
                self.app.show_messagebox("त्रुटी", f"सेटिंग्स सेव्ह त्रुटी: {str(e)}")
        
        save_btn = tk.Button(form_frame, text="💾 सेव्ह करा", bg='#0fcea7', fg='white',
                           font=('Arial', 12), command=save_print_settings)
        save_btn.grid(row=3, column=0, columnspan=2, pady=20)
    
    def load_print_settings(self):
        try:
            self.db.cursor.execute("SELECT header_text, footer_text, font_size FROM print_settings LIMIT 1")
            result = self.db.cursor.fetchone()
            
            if result:
                header_text, footer_text, font_size = result
                self.header_entry.delete(0, tk.END)
                self.header_entry.insert(0, header_text if header_text else "")
                self.footer_entry.delete(0, tk.END)
                self.footer_entry.insert(0, footer_text if footer_text else "")
                self.font_size_entry.delete(0, tk.END)
                self.font_size_entry.insert(0, str(font_size))
        except:
            pass
    
    def setup_backup_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="💾 बॅकअप सेटिंग", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=(0, 20))
        
        form_frame = tk.LabelFrame(main_frame, text="ऑटो बॅकअप सेटिंग", bg='white', font=('Arial', 10, 'bold'))
        form_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Auto Backup Checkbox
        self.auto_backup_var = tk.IntVar(value=0)
        auto_backup_check = tk.Checkbutton(form_frame, text="ऑटो बॅकअप सक्षम करा", 
                                          variable=self.auto_backup_var, bg='white', font=('Arial', 10))
        auto_backup_check.grid(row=0, column=0, padx=10, pady=10, sticky='w', columnspan=2)
        
        # Backup Path
        tk.Label(form_frame, text="बॅकअप पाथ:", bg='white', font=('Arial', 10)).grid(row=1, column=0, padx=10, pady=10, sticky='w')
        self.backup_path_entry = tk.Entry(form_frame, width=30, font=('Arial', 10))
        self.backup_path_entry.grid(row=1, column=1, padx=10, pady=10, sticky='w')
        
        browse_btn = tk.Button(form_frame, text="🔍 ब्राउझ करा", bg='#3a86ff', fg='white',
                              font=('Arial', 9), command=self.browse_backup_path)
        browse_btn.grid(row=1, column=2, padx=10, pady=10)
        
        # Backup Interval
        tk.Label(form_frame, text="बॅकअप अंतर (तास):", bg='white', font=('Arial', 10)).grid(row=2, column=0, padx=10, pady=10, sticky='w')
        self.backup_interval_entry = tk.Entry(form_frame, width=10, font=('Arial', 10))
        self.backup_interval_entry.grid(row=2, column=1, padx=10, pady=10, sticky='w')
        self.backup_interval_entry.insert(0, "24")
        
        # Keep Days
        tk.Label(form_frame, text="फाइल्स ठेवा (दिवस):", bg='white', font=('Arial', 10)).grid(row=3, column=0, padx=10, pady=10, sticky='w')
        self.keep_days_entry = tk.Entry(form_frame, width=10, font=('Arial', 10))
        self.keep_days_entry.grid(row=3, column=1, padx=10, pady=10, sticky='w')
        self.keep_days_entry.insert(0, "30")
        
        self.load_backup_settings()
        
        def save_backup_settings():
            try:
                auto_backup = self.auto_backup_var.get()
                backup_path = self.backup_path_entry.get().strip()
                backup_interval = int(self.backup_interval_entry.get())
                keep_days = int(self.keep_days_entry.get())
                
                if backup_path and not os.path.exists(backup_path):
                    os.makedirs(backup_path)
                
                if backup_interval < 1:
                    self.app.show_messagebox("त्रुटी", "बॅकअप अंतर १ तासापेक्षा कमी असू शकत नाही")
                    return
                
                if keep_days < 1:
                    self.app.show_messagebox("त्रुटी", "फाइल्स ठेवण्याचा कालावधी १ दिवसापेक्षा कमी असू शकत नाही")
                    return
                
                self.db.cursor.execute("SELECT COUNT(*) FROM backup_settings")
                count = self.db.cursor.fetchone()[0]
                
                if count == 0:
                    self.db.cursor.execute('''
                        INSERT INTO backup_settings (auto_backup, backup_path, backup_interval_hours, keep_days)
                        VALUES (?, ?, ?, ?)
                    ''', (auto_backup, backup_path, backup_interval, keep_days))
                else:
                    self.db.cursor.execute('''
                        UPDATE backup_settings SET auto_backup = ?, backup_path = ?, 
                        backup_interval_hours = ?, keep_days = ?
                    ''', (auto_backup, backup_path, backup_interval, keep_days))
                
                self.db.conn.commit()
                self.app.show_messagebox("यशस्वी", "बॅकअप सेटिंग्स सेव्ह झाल्या")
            except ValueError:
                self.app.show_messagebox("त्रुटी", "कृपया वैध संख्या प्रविष्ट करा")
            except Exception as e:
                self.app.show_messagebox("त्रुटी", f"सेटिंग्स सेव्ह त्रुटी: {str(e)}")
        
        save_btn = tk.Button(form_frame, text="💾 सेव्ह करा", bg='#0fcea7', fg='white',
                           font=('Arial', 12), command=save_backup_settings)
        save_btn.grid(row=4, column=0, columnspan=3, pady=20)
        
        # Manual Backup Frame
        manual_frame = tk.LabelFrame(main_frame, text="मॅन्युअल बॅकअप", bg='white', font=('Arial', 10, 'bold'))
        manual_frame.pack(fill=tk.X, pady=(0, 20))
        
        backup_btn = tk.Button(manual_frame, text="💾 आजचा बॅकअप करा", bg='#3a86ff', fg='white',
                              font=('Arial', 12), width=20, command=self.create_backup)
        backup_btn.pack(side=tk.LEFT, padx=10, pady=10)
        
        restore_btn = tk.Button(manual_frame, text="🔄 बॅकअप रिस्टोर करा", bg='#f0a500', fg='white',
                               font=('Arial', 12), width=20, command=self.restore_backup_with_password)
        restore_btn.pack(side=tk.LEFT, padx=10, pady=10)
    
    def load_backup_settings(self):
        try:
            self.db.cursor.execute("SELECT auto_backup, backup_path, backup_interval_hours, keep_days FROM backup_settings LIMIT 1")
            result = self.db.cursor.fetchone()
            
            if result:
                auto_backup, backup_path, backup_interval, keep_days = result
                self.auto_backup_var.set(auto_backup)
                self.backup_path_entry.delete(0, tk.END)
                self.backup_path_entry.insert(0, backup_path if backup_path else "")
                self.backup_interval_entry.delete(0, tk.END)
                self.backup_interval_entry.insert(0, str(backup_interval))
                self.keep_days_entry.delete(0, tk.END)
                self.keep_days_entry.insert(0, str(keep_days))
        except:
            pass
    
    def browse_backup_path(self):
        path = filedialog.askdirectory(title="बॅकअप पाथ निवडा")
        if path:
            self.backup_path_entry.delete(0, tk.END)
            self.backup_path_entry.insert(0, path)
    
    def create_backup(self):
        backup_path = self.backup_path_entry.get().strip()
        if not backup_path:
            self.app.show_messagebox("त्रुटी", "कृपया बॅकअप पाथ निवडा")
            return
        
        try:
            if not os.path.exists(backup_path):
                os.makedirs(backup_path)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(backup_path, f"shop_backup_{timestamp}.db")
            
            shutil.copy2('shop_management.db', backup_file)
            
            self.db.cursor.execute('''
                UPDATE backup_settings SET last_backup = ?
            ''', (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),))
            self.db.conn.commit()
            
            self.app.show_messagebox("यशस्वी", f"बॅकअप यशस्वी!\nफाइल: {backup_file}")
        except Exception as e:
            self.app.show_messagebox("त्रुटी", f"बॅकअप त्रुटी: {str(e)}")
    
    def restore_backup_with_password(self):
        dialog = tk.Toplevel(self.app.root)
        dialog.title("बॅकअप रिस्टोर - पासवर्ड")
        dialog.geometry("400x200")
        dialog.configure(bg='white')
        dialog.transient(self.app.root)
        dialog.grab_set()
        self.app.center_dialog(dialog)
        
        tk.Label(dialog, text="पासवर्ड प्रविष्ट करा", font=('Arial', 14, 'bold'), bg='white').pack(pady=10)
        
        password_entry = tk.Entry(dialog, show="*", font=('Arial', 12), width=20)
        password_entry.pack(pady=10)
        password_entry.focus()
        
        def verify_password():
            password = password_entry.get().strip()
            if password == "admin":
                dialog.destroy()
                self.restore_backup()
            else:
                self.app.show_messagebox("त्रुटी", "चुकीचा पासवर्ड")
                dialog.destroy()
        
        verify_btn = tk.Button(dialog, text="पुष्टी करा", bg='#0fcea7', fg='white',
                              font=('Arial', 12), command=verify_password)
        verify_btn.pack(pady=10)
        
        dialog.bind('<Return>', lambda e: verify_password())
    
    def restore_backup(self):
        backup_file = filedialog.askopenfilename(
            title="बॅकअप फाइल निवडा",
            filetypes=[("Database files", "*.db"), ("All files", "*.*")]
        )
        
        if not backup_file:
            return
        
        try:
            if os.path.exists('shop_management.db'):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                old_backup = f"shop_management_old_{timestamp}.db"
                shutil.copy2('shop_management.db', old_backup)
            
            shutil.copy2(backup_file, 'shop_management.db')
            
            self.app.show_messagebox("यशस्वी", "बॅकअप रिस्टोर यशस्वी!\nकृपया प्रोग्राम रीस्टार्ट करा.")
            self.app.root.quit()
        except Exception as e:
            self.app.show_messagebox("त्रुटी", f"रिस्टोर त्रुटी: {str(e)}")
    
    def setup_user_settings_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="👤 वापरकर्ते सेटिंग", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=(0, 20))
        
        if self.app.user_type != 'admin':
            tk.Label(main_frame, text="तुमच्याकडे या सेटिंगसाठी परवानगी नाही", 
                    font=('Arial', 12), bg='white', fg='#e94560').pack(pady=50)
            return
        
        form_frame = tk.LabelFrame(main_frame, text="नवीन वापरकर्ता जोडा", bg='white', font=('Arial', 10, 'bold'))
        form_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Username
        tk.Label(form_frame, text="वापरकर्ता नाव:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=10, pady=10, sticky='w')
        self.new_username_entry = tk.Entry(form_frame, width=20, font=('Arial', 10))
        self.new_username_entry.grid(row=0, column=1, padx=10, pady=10, sticky='w')
        self.new_username_entry.bind('<Return>', lambda e: self.new_password_entry.focus())
        
        # Password
        tk.Label(form_frame, text="पासवर्ड:", bg='white', font=('Arial', 10)).grid(row=1, column=0, padx=10, pady=10, sticky='w')
        self.new_password_entry = tk.Entry(form_frame, width=20, font=('Arial', 10), show="*")
        self.new_password_entry.grid(row=1, column=1, padx=10, pady=10, sticky='w')
        self.new_password_entry.bind('<Return>', lambda e: self.new_fullname_entry.focus())
        
        # Full Name
        tk.Label(form_frame, text="पूर्ण नाव:", bg='white', font=('Arial', 10)).grid(row=2, column=0, padx=10, pady=10, sticky='w')
        self.new_fullname_entry = tk.Entry(form_frame, width=20, font=('Arial', 10))
        self.new_fullname_entry.grid(row=2, column=1, padx=10, pady=10, sticky='w')
        self.new_fullname_entry.bind('<Return>', lambda e: self.user_type_combo.focus())
        
        # User Type
        tk.Label(form_frame, text="वापरकर्ता प्रकार:", bg='white', font=('Arial', 10)).grid(row=3, column=0, padx=10, pady=10, sticky='w')
        self.user_type_combo = ttk.Combobox(form_frame, values=['user', 'admin'], width=10, font=('Arial', 10), state='readonly')
        self.user_type_combo.grid(row=3, column=1, padx=10, pady=10, sticky='w')
        self.user_type_combo.current(0)
        self.user_type_combo.bind('<Return>', lambda e: self.add_user())
        
        def add_user():
            username = self.new_username_entry.get().strip()
            password = self.new_password_entry.get().strip()
            fullname = self.new_fullname_entry.get().strip()
            usertype = self.user_type_combo.get()
            
            if not username or not password:
                self.app.show_messagebox("त्रुटी", "कृपया वापरकर्ता नाव आणि पासवर्ड प्रविष्ट करा")
                return
            
            try:
                self.db.cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", (username,))
                if self.db.cursor.fetchone()[0] > 0:
                    self.app.show_messagebox("त्रुटी", "हा वापरकर्ता नाव आधीच अस्तित्वात आहे")
                    return
                
                self.db.cursor.execute('''
                    INSERT INTO users (username, password, full_name, user_type)
                    VALUES (?, ?, ?, ?)
                ''', (username, password, fullname, usertype))
                self.db.conn.commit()
                
                self.new_username_entry.delete(0, tk.END)
                self.new_password_entry.delete(0, tk.END)
                self.new_fullname_entry.delete(0, tk.END)
                self.user_type_combo.current(0)
                
                self.app.show_messagebox("यशस्वी", f"वापरकर्ता '{username}' यशस्वीरित्या जोडला")
            except Exception as e:
                self.app.show_messagebox("त्रुटी", f"वापरकर्ता जोड त्रुटी: {str(e)}")
        
        add_btn = tk.Button(form_frame, text="➕ वापरकर्ता जोडा", bg='#0fcea7', fg='white',
                           font=('Arial', 12), command=add_user)
        add_btn.grid(row=4, column=0, columnspan=2, pady=20)
        
        # Users List
        list_frame = tk.LabelFrame(main_frame, text="वापरकर्ता यादी", bg='white', font=('Arial', 10, 'bold'))
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        columns = ('क्रमांक', 'वापरकर्ता नाव', 'पूर्ण नाव', 'प्रकार')
        self.users_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=150, anchor='center')
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.users_tree.yview)
        self.users_tree.configure(yscrollcommand=scrollbar.set)
        
        self.users_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.load_users_list()
    
    def load_users_list(self):
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)
        
        try:
            self.db.cursor.execute("SELECT username, full_name, user_type FROM users")
            users = self.db.cursor.fetchall()
            
            for i, user in enumerate(users, 1):
                username, full_name, user_type = user
                self.users_tree.insert('', tk.END, values=(
                    i,
                    username,
                    full_name if full_name else "",
                    "व्यवस्थापक" if user_type == "admin" else "वापरकर्ता"
                ))
        except Exception as e:
            print(f"Error loading users: {e}")
    
    def refresh_settings_tab(self):
        self.load_business_info()
        self.load_print_settings()
        self.load_backup_settings()
        self.load_users_list()