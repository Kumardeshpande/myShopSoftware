import tkinter as tk
from tkinter import ttk
from tkcalendar import DateEntry
from datetime import datetime
import tempfile
import os
import sys
import subprocess
import webbrowser
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class ReportsTab:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = app.db
        self.setup_reports_content()
    
    # ... बाकीचा कोड तसाच ...
    
    def setup_reports_content(self):
        main_container = tk.Frame(self.parent, bg='white')
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        header_frame = tk.Frame(main_container, bg='white')
        header_frame.pack(fill=tk.X, pady=(0, 15), padx=10)
        tk.Label(header_frame, text="📊 अहवाल", 
                font=('Arial', 20, 'bold'), bg='white').pack(side=tk.LEFT)
        
        self.reports_notebook = ttk.Notebook(main_container)
        self.reports_notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Daily Report Tab
        daily_report_tab = tk.Frame(self.reports_notebook, bg='white')
        self.reports_notebook.add(daily_report_tab, text="दैनिक अहवाल")
        self.setup_daily_report_tab(daily_report_tab)
        
        # Monthly Report Tab
        monthly_report_tab = tk.Frame(self.reports_notebook, bg='white')
        self.reports_notebook.add(monthly_report_tab, text="मासिक अहवाल")
        self.setup_monthly_report_tab(monthly_report_tab)
        
        # Credit Report Tab
        credit_report_tab = tk.Frame(self.reports_notebook, bg='white')
        self.reports_notebook.add(credit_report_tab, text="उधारी अहवाल")
        self.setup_credit_report_tab(credit_report_tab)
    
    def setup_daily_report_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="📅 दैनिक अहवाल", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=(0, 20))
        
        # Date Selection
        filter_frame = tk.LabelFrame(main_frame, text="तारीख निवडा", bg='white', font=('Arial', 10, 'bold'))
        filter_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(filter_frame, text="तारीख:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=10, pady=10)
        self.daily_date_entry = DateEntry(filter_frame, width=15, font=('Arial', 10), date_pattern='dd/mm/yyyy')
        self.daily_date_entry.grid(row=0, column=1, padx=10, pady=10)
        self.daily_date_entry.bind('<Return>', lambda e: self.generate_daily_report())
        
        generate_btn = tk.Button(filter_frame, text="📊 जनरेट करा", bg='#3a86ff', fg='white',
                               font=('Arial', 10), command=self.generate_daily_report)
        generate_btn.grid(row=0, column=2, padx=10, pady=10)
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(fill=tk.X, pady=20)
        
        print_btn = tk.Button(button_frame, text="🖨️ प्रिंट करा", bg='#f0a500', fg='white',
                            font=('Arial', 10), width=15, command=self.print_daily_report)
        print_btn.pack(side=tk.LEFT, padx=10)
        
        export_btn = tk.Button(button_frame, text="📁 PDF एक्सपोर्ट करा", bg='#0fcea7', fg='white',
                             font=('Arial', 10), width=15, command=self.export_daily_report_pdf)
        export_btn.pack(side=tk.LEFT, padx=10)
    
    def generate_daily_report(self):
        date_obj = self.daily_date_entry.get_date()
        date_str = date_obj.strftime("%Y-%m-%d")
        
        try:
            report_window = tk.Toplevel(self.app.root)
            report_window.title(f"दैनिक अहवाल - {date_obj.strftime('%d/%m/%Y')}")
            report_window.geometry("1000x700")
            report_window.configure(bg='white')
            self.app.center_dialog(report_window)
            
            text_widget = tk.Text(report_window, bg='white', font=('Arial', 11), wrap=tk.WORD)
            scrollbar = tk.Scrollbar(report_window, command=text_widget.yview)
            text_widget.configure(yscrollcommand=scrollbar.set)
            
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            report_data = self.get_daily_report_data(date_str)
            text_widget.insert(tk.END, report_data)
            text_widget.config(state=tk.DISABLED)
            
            export_btn = tk.Button(report_window, text="📁 PDF एक्सपोर्ट करा", bg='#0fcea7', fg='white',
                                 font=('Arial', 12, 'bold'), 
                                 command=lambda: self.export_daily_report_pdf(date_str))
            export_btn.pack(pady=10)
        except:
            pass
    
    def get_daily_report_data(self, date_str):
        try:
            report = ""
            report += "="*70 + "\n"
            report += f"{'दैनिक अहवाल':^70}\n"
            report += f"{self.app.shop_name:^70}\n"
            report += f"{'तारीख: ' + datetime.strptime(date_str, '%Y-%m-%d').strftime('%d/%m/%Y'):^70}\n"
            report += "="*70 + "\n\n"
            
            # Sales Summary
            report += "📊 विक्री सारांश:\n"
            report += "-"*70 + "\n"
            
            self.db.cursor.execute('''
                SELECT SUM(total_amount) as total, SUM(paid_amount) as paid, SUM(balance_amount) as balance
                FROM sales 
                WHERE DATE(date) = ? AND transaction_type = 'विक्री'
            ''', (date_str,))
            sales_result = self.db.cursor.fetchone()
            
            total_sales = sales_result[0] or 0
            paid_sales = sales_result[1] or 0
            balance_sales = sales_result[2] or 0
            
            report += f"एकूण विक्री: ₹{total_sales:,.2f}\n"
            report += f"जमा रक्कम: ₹{paid_sales:,.2f}\n"
            report += f"बाकी रक्कम: ₹{balance_sales:,.2f}\n\n"
            
            # Purchase Summary
            report += "🛒 खरेदी सारांश:\n"
            report += "-"*70 + "\n"
            
            self.db.cursor.execute('''
                SELECT SUM(total_amount) as total, SUM(paid_amount) as paid, SUM(balance_amount) as balance
                FROM purchases 
                WHERE DATE(date) = ? AND transaction_type = 'खरेदी'
            ''', (date_str,))
            purchase_result = self.db.cursor.fetchone()
            
            total_purchase = purchase_result[0] or 0
            paid_purchase = purchase_result[1] or 0
            balance_purchase = purchase_result[2] or 0
            
            report += f"एकूण खरेदी: ₹{total_purchase:,.2f}\n"
            report += f"जमा रक्कम: ₹{paid_purchase:,.2f}\n"
            report += f"बाकी रक्कम: ₹{balance_purchase:,.2f}\n\n"
            
            # Credit Summary
            report += "💳 उधारी सारांश:\n"
            report += "-"*70 + "\n"
            report += f"एकूण उधारी येणे (ग्राहक): ₹{balance_sales:,.2f}\n"
            report += f"एकूण उधारी देणे (पुरवठादार): ₹{balance_purchase:,.2f}\n\n"
            
            # Payment Collections
            self.db.cursor.execute('''
                SELECT SUM(paid_amount) as total_paid
                FROM sales 
                WHERE DATE(date) = ? AND transaction_type = 'पेमेंट' AND balance_amount < 0
            ''', (date_str,))
            customer_payment_result = self.db.cursor.fetchone()
            total_customer_payment = customer_payment_result[0] or 0
            
            self.db.cursor.execute('''
                SELECT SUM(paid_amount) as total_paid
                FROM purchases 
                WHERE DATE(date) = ? AND transaction_type = 'पेमेंट' AND balance_amount < 0
            ''', (date_str,))
            supplier_payment_result = self.db.cursor.fetchone()
            total_supplier_payment = supplier_payment_result[0] or 0
            
            report += f"एकूण उधारी आली (ग्राहक): ₹{total_customer_payment:,.2f}\n"
            report += f"एकूण उधारी दिली (पुरवठादार): ₹{total_supplier_payment:,.2f}\n\n"
            
            # Net Balance
            report += "💰 एकूण शिल्लक:\n"
            report += "-"*70 + "\n"
            net_balance = (total_sales - total_purchase) + (total_customer_payment - total_supplier_payment)
            report += f"एकूण नफा/तोटा: ₹{net_balance:,.2f}\n\n"
            
            report += "="*70 + "\n"
            report += f"{'तयार केल्याची वेळ: ' + datetime.now().strftime('%d/%m/%Y %H:%M:%S'):^70}\n"
            report += "="*70 + "\n"
            
            return report
        except Exception as e:
            return f"त्रुटी: {str(e)}"
    
    def print_daily_report(self):
        try:
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
            pdf_path = temp_file.name
            
            doc = SimpleDocTemplate(pdf_path, pagesize=A4)
            elements = []
            
            styles = getSampleStyleSheet()
            title_style = styles['Heading1']
            title_style.alignment = 1
            title_style.textColor = colors.HexColor('#1a1a2e')
            
            subtitle_style = styles['Heading2']
            subtitle_style.alignment = 1
            subtitle_style.textColor = colors.HexColor('#e94560')
            
            normal_style = styles['Normal']
            
            elements.append(Paragraph("दैनिक अहवाल", title_style))
            elements.append(Paragraph(self.app.shop_name, subtitle_style))
            elements.append(Paragraph(f"तारीख: {self.daily_date_entry.get_date().strftime('%d/%m/%Y')}", normal_style))
            elements.append(Paragraph("="*50, normal_style))
            elements.append(Paragraph("<br/>", normal_style))
            
            date_str = self.daily_date_entry.get_date().strftime("%Y-%m-%d")
            report_data = self.get_daily_report_data(date_str)
            
            lines = report_data.split('\n')
            for line in lines:
                if line.strip():
                    if line.startswith('=') or line.startswith('-'):
                        elements.append(Paragraph(line, normal_style))
                    elif ':' in line:
                        parts = line.split(':')
                        if len(parts) >= 2:
                            bold_text = f"<b>{parts[0]}:</b> {':'.join(parts[1:])}"
                            elements.append(Paragraph(bold_text, normal_style))
                    else:
                        elements.append(Paragraph(line, normal_style))
                    elements.append(Paragraph("<br/>", normal_style))
            
            elements.append(Paragraph(f"तयार केल्याची वेळ: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", normal_style))
            
            doc.build(elements)
            
            if sys.platform == "win32":
                os.startfile(pdf_path, "print")
            elif sys.platform == "darwin":
                subprocess.Popen(['open', pdf_path])
            else:
                subprocess.Popen(['xdg-open', pdf_path])
        except:
            pass
    
    def export_daily_report_pdf(self, date_str=None):
        if not date_str:
            date_obj = self.daily_date_entry.get_date()
            date_str = date_obj.strftime("%Y-%m-%d")
        
        try:
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
            pdf_path = temp_file.name
            
            doc = SimpleDocTemplate(pdf_path, pagesize=A4)
            elements = []
            
            styles = getSampleStyleSheet()
            title_style = styles['Heading1']
            title_style.alignment = 1
            title_style.textColor = colors.HexColor('#1a1a2e')
            
            subtitle_style = styles['Heading2']
            subtitle_style.alignment = 1
            subtitle_style.textColor = colors.HexColor('#e94560')
            
            normal_style = styles['Normal']
            
            elements.append(Paragraph("दैनिक अहवाल", title_style))
            elements.append(Paragraph(self.app.shop_name, subtitle_style))
            elements.append(Paragraph(f"तारीख: {datetime.strptime(date_str, '%Y-%m-%d').strftime('%d/%m/%Y')}", normal_style))
            elements.append(Paragraph("="*50, normal_style))
            elements.append(Paragraph("<br/>", normal_style))
            
            report_data = self.get_daily_report_data(date_str)
            
            lines = report_data.split('\n')
            for line in lines:
                if line.strip():
                    if line.startswith('=') or line.startswith('-'):
                        elements.append(Paragraph(line, normal_style))
                    elif ':' in line:
                        parts = line.split(':')
                        if len(parts) >= 2:
                            bold_text = f"<b>{parts[0]}:</b> {':'.join(parts[1:])}"
                            elements.append(Paragraph(bold_text, normal_style))
                    else:
                        elements.append(Paragraph(line, normal_style))
                    elements.append(Paragraph("<br/>", normal_style))
            
            elements.append(Paragraph(f"तयार केल्याची वेळ: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", normal_style))
            
            doc.build(elements)
            webbrowser.open(pdf_path)
        except:
            pass
    
    def setup_monthly_report_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="📆 मासिक अहवाल", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=(0, 20))
        
        # Month Selection
        filter_frame = tk.LabelFrame(main_frame, text="महिना निवडा", bg='white', font=('Arial', 10, 'bold'))
        filter_frame.pack(fill=tk.X, pady=(0, 20))
        
        current_year = datetime.now().year
        months = ["जानेवारी", "फेब्रुवारी", "मार्च", "एप्रिल", "मे", "जून", 
                 "जुलै", "ऑगस्ट", "सप्टेंबर", "ऑक्टोबर", "नोव्हेंबर", "डिसेंबर"]
        
        tk.Label(filter_frame, text="महिना:", bg='white', font=('Arial', 10)).grid(row=0, column=0, padx=10, pady=10)
        self.month_combo = ttk.Combobox(filter_frame, values=months, width=15, font=('Arial', 10))
        self.month_combo.grid(row=0, column=1, padx=10, pady=10)
        self.month_combo.current(datetime.now().month - 1)
        self.month_combo.bind('<Return>', lambda e: self.year_entry.focus())
        
        tk.Label(filter_frame, text="वर्ष:", bg='white', font=('Arial', 10)).grid(row=0, column=2, padx=10, pady=10)
        self.year_entry = tk.Entry(filter_frame, width=10, font=('Arial', 10))
        self.year_entry.grid(row=0, column=3, padx=10, pady=10)
        self.year_entry.insert(0, str(current_year))
        self.year_entry.bind('<Return>', lambda e: self.generate_monthly_report())
        
        generate_btn = tk.Button(filter_frame, text="📊 जनरेट करा", bg='#3a86ff', fg='white',
                               font=('Arial', 10), command=self.generate_monthly_report)
        generate_btn.grid(row=0, column=4, padx=10, pady=10)
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(fill=tk.X, pady=20)
        
        print_btn = tk.Button(button_frame, text="🖨️ प्रिंट करा", bg='#f0a500', fg='white',
                            font=('Arial', 10), width=15, command=self.print_monthly_report)
        print_btn.pack(side=tk.LEFT, padx=10)
        
        export_btn = tk.Button(button_frame, text="📁 PDF एक्सपोर्ट करा", bg='#0fcea7', fg='white',
                             font=('Arial', 10), width=15, command=self.export_monthly_report_pdf)
        export_btn.pack(side=tk.LEFT, padx=10)
    
    def generate_monthly_report(self):
        month_index = self.month_combo.current() + 1
        year = self.year_entry.get()
        
        try:
            month = month_index
            year = int(year)
            
            from_date = f"{year}-{month:02d}-01"
            if month == 12:
                next_month = 1
                next_year = year + 1
            else:
                next_month = month + 1
                next_year = year
            to_date = f"{next_year}-{next_month:02d}-01"
            
            report_window = tk.Toplevel(self.app.root)
            report_window.title(f"मासिक अहवाल - {self.month_combo.get()} {year}")
            report_window.geometry("1000x700")
            report_window.configure(bg='white')
            self.app.center_dialog(report_window)
            
            text_widget = tk.Text(report_window, bg='white', font=('Arial', 11), wrap=tk.WORD)
            scrollbar = tk.Scrollbar(report_window, command=text_widget.yview)
            text_widget.configure(yscrollcommand=scrollbar.set)
            
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            report_data = self.get_monthly_report_data(from_date, to_date, month_index, year)
            text_widget.insert(tk.END, report_data)
            text_widget.config(state=tk.DISABLED)
            
            export_btn = tk.Button(report_window, text="📁 PDF एक्सपोर्ट करा", bg='#0fcea7', fg='white',
                                 font=('Arial', 12, 'bold'), 
                                 command=lambda: self.export_monthly_report_pdf(from_date, to_date, month_index, year))
            export_btn.pack(pady=10)
        except:
            pass
    
    def get_monthly_report_data(self, from_date, to_date, month, year):
        try:
            report = ""
            report += "="*70 + "\n"
            report += f"{'मासिक अहवाल':^70}\n"
            report += f"{self.app.shop_name:^70}\n"
            report += f"{'महिना: ' + self.month_combo.get() + ' ' + str(year):^70}\n"
            report += "="*70 + "\n\n"
            
            # Sales Summary
            report += "📊 विक्री सारांश:\n"
            report += "-"*70 + "\n"
            
            self.db.cursor.execute('''
                SELECT SUM(total_amount) as total, SUM(paid_amount) as paid, SUM(balance_amount) as balance
                FROM sales 
                WHERE date >= ? AND date < ? AND transaction_type = 'विक्री'
            ''', (from_date, to_date))
            sales_result = self.db.cursor.fetchone()
            
            total_sales = sales_result[0] or 0
            paid_sales = sales_result[1] or 0
            balance_sales = sales_result[2] or 0
            
            report += f"एकूण विक्री: ₹{total_sales:,.2f}\n"
            report += f"जमा रक्कम: ₹{paid_sales:,.2f}\n"
            report += f"बाकी रक्कम: ₹{balance_sales:,.2f}\n\n"
            
            # Purchase Summary
            report += "🛒 खरेदी सारांश:\n"
            report += "-"*70 + "\n"
            
            self.db.cursor.execute('''
                SELECT SUM(total_amount) as total, SUM(paid_amount) as paid, SUM(balance_amount) as balance
                FROM purchases 
                WHERE date >= ? AND date < ? AND transaction_type = 'खरेदी'
            ''', (from_date, to_date))
            purchase_result = self.db.cursor.fetchone()
            
            total_purchase = purchase_result[0] or 0
            paid_purchase = purchase_result[1] or 0
            balance_purchase = purchase_result[2] or 0
            
            report += f"एकूण खरेदी: ₹{total_purchase:,.2f}\n"
            report += f"जमा रक्कम: ₹{paid_purchase:,.2f}\n"
            report += f"बाकी रक्कम: ₹{balance_purchase:,.2f}\n\n"
            
            # Credit Summary
            report += "💳 उधारी सारांश:\n"
            report += "-"*70 + "\n"
            report += f"एकूण उधारी येणे (ग्राहक): ₹{balance_sales:,.2f}\n"
            report += f"एकूण उधारी देणे (पुरवठादार): ₹{balance_purchase:,.2f}\n\n"
            
            # Daily Sales
            report += "📈 दैनंदिन विक्री:\n"
            report += "-"*70 + "\n"
            
            self.db.cursor.execute('''
                SELECT DATE(date) as sale_date, COUNT(*) as count, SUM(total_amount) as total
                FROM sales 
                WHERE date >= ? AND date < ? AND transaction_type = 'विक्री'
                GROUP BY DATE(date)
                ORDER BY sale_date
            ''', (from_date, to_date))
            daily_sales = self.db.cursor.fetchall()
            
            if daily_sales:
                for sale in daily_sales:
                    sale_date, count, total = sale
                    formatted_date = datetime.strptime(sale_date, '%Y-%m-%d').strftime('%d/%m/%Y')
                    report += f"{formatted_date}: {count} विक्री, ₹{total or 0:,.2f}\n"
            else:
                report += "कोणतीही विक्री नाही\n"
            report += "\n"
            
            # Payment Collections
            self.db.cursor.execute('''
                SELECT SUM(paid_amount) as total_paid
                FROM sales 
                WHERE date >= ? AND date < ? AND transaction_type = 'पेमेंट' AND balance_amount < 0
            ''', (from_date, to_date))
            customer_payment_result = self.db.cursor.fetchone()
            total_customer_payment = customer_payment_result[0] or 0
            
            self.db.cursor.execute('''
                SELECT SUM(paid_amount) as total_paid
                FROM purchases 
                WHERE date >= ? AND date < ? AND transaction_type = 'पेमेंट' AND balance_amount < 0
            ''', (from_date, to_date))
            supplier_payment_result = self.db.cursor.fetchone()
            total_supplier_payment = supplier_payment_result[0] or 0
            
            # Net Balance
            report += "💰 एकूण शिल्लक:\n"
            report += "-"*70 + "\n"
            net_balance = (total_sales - total_purchase) + (total_customer_payment - total_supplier_payment)
            report += f"एकूण नफा/तोटा: ₹{net_balance:,.2f}\n\n"
            
            report += "="*70 + "\n"
            report += f"{'तयार केल्याची वेळ: ' + datetime.now().strftime('%d/%m/%Y %H:%M:%S'):^70}\n"
            report += "="*70 + "\n"
            
            return report
        except Exception as e:
            return f"त्रुटी: {str(e)}"
    
    def print_monthly_report(self):
        try:
            month_index = self.month_combo.current() + 1
            year = int(self.year_entry.get())
            month = month_index
            
            from_date = f"{year}-{month:02d}-01"
            if month == 12:
                next_month = 1
                next_year = year + 1
            else:
                next_month = month + 1
                next_year = year
            to_date = f"{next_year}-{next_month:02d}-01"
            
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
            pdf_path = temp_file.name
            
            doc = SimpleDocTemplate(pdf_path, pagesize=A4)
            elements = []
            
            styles = getSampleStyleSheet()
            title_style = styles['Heading1']
            title_style.alignment = 1
            title_style.textColor = colors.HexColor('#1a1a2e')
            
            subtitle_style = styles['Heading2']
            subtitle_style.alignment = 1
            subtitle_style.textColor = colors.HexColor('#e94560')
            
            normal_style = styles['Normal']
            
            elements.append(Paragraph("मासिक अहवाल", title_style))
            elements.append(Paragraph(self.app.shop_name, subtitle_style))
            elements.append(Paragraph(f"महिना: {self.month_combo.get()} {year}", normal_style))
            elements.append(Paragraph("="*50, normal_style))
            elements.append(Paragraph("<br/>", normal_style))
            
            report_data = self.get_monthly_report_data(from_date, to_date, month, year)
            
            lines = report_data.split('\n')
            for line in lines:
                if line.strip():
                    if line.startswith('=') or line.startswith('-'):
                        elements.append(Paragraph(line, normal_style))
                    elif ':' in line:
                        parts = line.split(':')
                        if len(parts) >= 2:
                            bold_text = f"<b>{parts[0]}:</b> {':'.join(parts[1:])}"
                            elements.append(Paragraph(bold_text, normal_style))
                    else:
                        elements.append(Paragraph(line, normal_style))
                    elements.append(Paragraph("<br/>", normal_style))
            
            elements.append(Paragraph(f"तयार केल्याची वेळ: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", normal_style))
            
            doc.build(elements)
            
            if sys.platform == "win32":
                os.startfile(pdf_path, "print")
            elif sys.platform == "darwin":
                subprocess.Popen(['open', pdf_path])
            else:
                subprocess.Popen(['xdg-open', pdf_path])
        except:
            pass
    
    def export_monthly_report_pdf(self, from_date=None, to_date=None, month=None, year=None):
        if not from_date:
            month_index = self.month_combo.current() + 1
            year = int(self.year_entry.get())
            month = month_index
            
            from_date = f"{year}-{month:02d}-01"
            if month == 12:
                next_month = 1
                next_year = year + 1
            else:
                next_month = month + 1
                next_year = year
            to_date = f"{next_year}-{next_month:02d}-01"
        
        try:
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
            pdf_path = temp_file.name
            
            doc = SimpleDocTemplate(pdf_path, pagesize=A4)
            elements = []
            
            styles = getSampleStyleSheet()
            title_style = styles['Heading1']
            title_style.alignment = 1
            title_style.textColor = colors.HexColor('#1a1a2e')
            
            subtitle_style = styles['Heading2']
            subtitle_style.alignment = 1
            subtitle_style.textColor = colors.HexColor('#e94560')
            
            normal_style = styles['Normal']
            
            elements.append(Paragraph("मासिक अहवाल", title_style))
            elements.append(Paragraph(self.app.shop_name, subtitle_style))
            elements.append(Paragraph(f"महिना: {self.month_combo.get()} {year}", normal_style))
            elements.append(Paragraph("="*50, normal_style))
            elements.append(Paragraph("<br/>", normal_style))
            
            report_data = self.get_monthly_report_data(from_date, to_date, month, year)
            
            lines = report_data.split('\n')
            for line in lines:
                if line.strip():
                    if line.startswith('=') or line.startswith('-'):
                        elements.append(Paragraph(line, normal_style))
                    elif ':' in line:
                        parts = line.split(':')
                        if len(parts) >= 2:
                            bold_text = f"<b>{parts[0]}:</b> {':'.join(parts[1:])}"
                            elements.append(Paragraph(bold_text, normal_style))
                    else:
                        elements.append(Paragraph(line, normal_style))
                    elements.append(Paragraph("<br/>", normal_style))
            
            elements.append(Paragraph(f"तयार केल्याची वेळ: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", normal_style))
            
            doc.build(elements)
            webbrowser.open(pdf_path)
        except:
            pass
    
    def setup_credit_report_tab(self, parent):
        main_frame = tk.Frame(parent, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(main_frame, text="💳 उधारी अहवाल", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=(0, 20))
        
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(pady=20)
        
        customer_credit_btn = tk.Button(button_frame, text="👥 ग्राहक उधारी (येणे बाकी)", bg='#3a86ff', fg='white',
                                       font=('Arial', 12, 'bold'), width=25, command=self.show_customer_credit_report)
        customer_credit_btn.pack(pady=10)
        
        supplier_credit_btn = tk.Button(button_frame, text="🏭 पुरवठादार उधारी (देणे बाकी)", bg='#e94560', fg='white',
                                       font=('Arial', 12, 'bold'), width=25, command=self.show_supplier_credit_report)
        supplier_credit_btn.pack(pady=10)
    
    def show_customer_credit_report(self):
        try:
            self.db.cursor.execute('''
                SELECT name, credit_balance, phone 
                FROM customers 
                WHERE credit_balance > 0 AND name NOT LIKE 'CUST-%'
                ORDER BY credit_balance DESC
            ''')
            customers = self.db.cursor.fetchall()
            
            report_window = tk.Toplevel(self.app.root)
            report_window.title("ग्राहक उधारी अहवाल")
            report_window.geometry("1000x700")
            report_window.configure(bg='white')
            self.app.center_dialog(report_window)
            
            text_widget = tk.Text(report_window, bg='white', font=('Arial', 11), wrap=tk.WORD)
            scrollbar = tk.Scrollbar(report_window, command=text_widget.yview)
            text_widget.configure(yscrollcommand=scrollbar.set)
            
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            total_credit = 0
            report = "="*70 + "\n"
            report += f"{'ग्राहक उधारी अहवाल (येणे बाकी)':^70}\n"
            report += f"{self.app.shop_name:^70}\n"
            report += f"{'तारीख: ' + datetime.now().strftime('%d/%m/%Y'):^70}\n"
            report += "="*70 + "\n\n"
            
            if customers:
                report += f"{'क्रमांक':<5} {'ग्राहक नाव':<30} {'फोन':<15} {'उधारी रक्कम':>15}\n"
                report += "-"*70 + "\n"
                
                for i, customer in enumerate(customers, 1):
                    name, credit, phone = customer
                    total_credit += credit
                    report += f"{i:<5} {name:<30} {(phone if phone else '-'):<15} ₹{credit:>12,.2f}\n"
                
                report += "-"*70 + "\n"
                report += f"{'एकूण':<50} ₹{total_credit:>12,.2f}\n\n"
            else:
                report += "कोणतेही ग्राहक उधारी नाही\n\n"
            
            report += "="*70 + "\n"
            report += f"{'तयार केल्याची वेळ: ' + datetime.now().strftime('%d/%m/%Y %H:%M:%S'):^70}\n"
            report += "="*70 + "\n"
            
            text_widget.insert(tk.END, report)
            text_widget.config(state=tk.DISABLED)
            
            export_btn = tk.Button(report_window, text="📁 PDF एक्सपोर्ट करा", bg='#0fcea7', fg='white',
                                 font=('Arial', 12, 'bold'), 
                                 command=lambda: self.export_customer_credit_report_pdf(customers, total_credit))
            export_btn.pack(pady=10)
        except:
            pass
    
    def show_supplier_credit_report(self):
        try:
            self.db.cursor.execute('''
                SELECT name, credit_balance, phone 
                FROM suppliers 
                WHERE credit_balance > 0
                ORDER BY credit_balance DESC
            ''')
            suppliers = self.db.cursor.fetchall()
            
            report_window = tk.Toplevel(self.app.root)
            report_window.title("पुरवठादार उधारी अहवाल")
            report_window.geometry("1000x700")
            report_window.configure(bg='white')
            self.app.center_dialog(report_window)
            
            text_widget = tk.Text(report_window, bg='white', font=('Arial', 11), wrap=tk.WORD)
            scrollbar = tk.Scrollbar(report_window, command=text_widget.yview)
            text_widget.configure(yscrollcommand=scrollbar.set)
            
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            total_credit = 0
            report = "="*70 + "\n"
            report += f"{'पुरवठादार उधारी अहवाल (देणे बाकी)':^70}\n"
            report += f"{self.app.shop_name:^70}\n"
            report += f"{'तारीख: ' + datetime.now().strftime('%d/%m/%Y'):^70}\n"
            report += "="*70 + "\n\n"
            
            if suppliers:
                report += f"{'क्रमांक':<5} {'पुरवठादार नाव':<30} {'फोन':<15} {'उधारी रक्कम':>15}\n"
                report += "-"*70 + "\n"
                
                for i, supplier in enumerate(suppliers, 1):
                    name, credit, phone = supplier
                    total_credit += credit
                    report += f"{i:<5} {name:<30} {(phone if phone else '-'):<15} ₹{credit:>12,.2f}\n"
                
                report += "-"*70 + "\n"
                report += f"{'एकूण':<50} ₹{total_credit:>12,.2f}\n\n"
            else:
                report += "कोणतीही पुरवठादार उधारी नाही\n\n"
            
            report += "="*70 + "\n"
            report += f"{'तयार केल्याची वेळ: ' + datetime.now().strftime('%d/%m/%Y %H:%M:%S'):^70}\n"
            report += "="*70 + "\n"
            
            text_widget.insert(tk.END, report)
            text_widget.config(state=tk.DISABLED)
            
            export_btn = tk.Button(report_window, text="📁 PDF एक्सपोर्ट करा", bg='#0fcea7', fg='white',
                                 font=('Arial', 12, 'bold'), 
                                 command=lambda: self.export_supplier_credit_report_pdf(suppliers, total_credit))
            export_btn.pack(pady=10)
        except:
            pass
    
    def export_customer_credit_report_pdf(self, customers, total_credit):
        try:
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
            pdf_path = temp_file.name
            
            doc = SimpleDocTemplate(pdf_path, pagesize=A4)
            elements = []
            
            styles = getSampleStyleSheet()
            title_style = styles['Heading1']
            title_style.alignment = 1
            title_style.textColor = colors.HexColor('#3a86ff')
            
            subtitle_style = styles['Heading2']
            subtitle_style.alignment = 1
            subtitle_style.textColor = colors.HexColor('#1a1a2e')
            
            normal_style = styles['Normal']
            
            elements.append(Paragraph("ग्राहक उधारी अहवाल (येणे बाकी)", title_style))
            elements.append(Paragraph(self.app.shop_name, subtitle_style))
            elements.append(Paragraph(f"तारीख: {datetime.now().strftime('%d/%m/%Y')}", normal_style))
            elements.append(Paragraph("="*50, normal_style))
            elements.append(Paragraph("<br/>", normal_style))
            
            if customers:
                table_data = [['क्रमांक', 'ग्राहक नाव', 'फोन', 'उधारी रक्कम']]
                
                for i, customer in enumerate(customers, 1):
                    name, credit, phone = customer
                    table_data.append([str(i), name, phone if phone else '-', f"₹{credit:,.2f}"])
                
                table_data.append(['', '', 'एकूण:', f"₹{total_credit:,.2f}"])
                
                table = Table(table_data)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3a86ff')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -2), colors.white),
                    ('TEXTCOLOR', (0, 1), (-1, -2), colors.black),
                    ('ALIGN', (3, 1), (3, -1), 'RIGHT'),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 10),
                    ('GRID', (0, 0), (-1, -2), 1, colors.grey),
                    ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f0a500')),
                    ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
                    ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ]))
                elements.append(table)
                elements.append(Paragraph("<br/>", normal_style))
            else:
                elements.append(Paragraph("कोणतेही ग्राहक उधारी नाही", normal_style))
                elements.append(Paragraph("<br/>", normal_style))
            
            elements.append(Paragraph(f"तयार केल्याची वेळ: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", normal_style))
            
            doc.build(elements)
            webbrowser.open(pdf_path)
        except:
            pass
    
    def export_supplier_credit_report_pdf(self, suppliers, total_credit):
        try:
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
            pdf_path = temp_file.name
            
            doc = SimpleDocTemplate(pdf_path, pagesize=A4)
            elements = []
            
            styles = getSampleStyleSheet()
            title_style = styles['Heading1']
            title_style.alignment = 1
            title_style.textColor = colors.HexColor('#e94560')
            
            subtitle_style = styles['Heading2']
            subtitle_style.alignment = 1
            subtitle_style.textColor = colors.HexColor('#1a1a2e')
            
            normal_style = styles['Normal']
            
            elements.append(Paragraph("पुरवठादार उधारी अहवाल (देणे बाकी)", title_style))
            elements.append(Paragraph(self.app.shop_name, subtitle_style))
            elements.append(Paragraph(f"तारीख: {datetime.now().strftime('%d/%m/%Y')}", normal_style))
            elements.append(Paragraph("="*50, normal_style))
            elements.append(Paragraph("<br/>", normal_style))
            
            if suppliers:
                table_data = [['क्रमांक', 'पुरवठादार नाव', 'फोन', 'उधारी रक्कम']]
                
                for i, supplier in enumerate(suppliers, 1):
                    name, credit, phone = supplier
                    table_data.append([str(i), name, phone if phone else '-', f"₹{credit:,.2f}"])
                
                table_data.append(['', '', 'एकूण:', f"₹{total_credit:,.2f}"])
                
                table = Table(table_data)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e94560')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 12),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -2), colors.white),
                    ('TEXTCOLOR', (0, 1), (-1, -2), colors.black),
                    ('ALIGN', (3, 1), (3, -1), 'RIGHT'),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 10),
                    ('GRID', (0, 0), (-1, -2), 1, colors.grey),
                    ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f0a500')),
                    ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
                    ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ]))
                elements.append(table)
                elements.append(Paragraph("<br/>", normal_style))
            else:
                elements.append(Paragraph("कोणतीही पुरवठादार उधारी नाही", normal_style))
                elements.append(Paragraph("<br/>", normal_style))
            
            elements.append(Paragraph(f"तयार केल्याची वेळ: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", normal_style))
            
            doc.build(elements)
            webbrowser.open(pdf_path)
        except:
            pass
    
    def refresh_reports_tab(self):
        # No need to refresh anything initially
        pass