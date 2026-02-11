import hashlib
import uuid
import base64
import json
import os
from datetime import datetime
import tkinter as tk
import sys


class LicenseManager:
    def __init__(self):
        self.license_file = 'license.lic'
    
    def get_hardware_id(self):
        """Generate hardware ID based on system information"""
        try:
            mac = ':'.join(['{:02x}'.format((uuid.getnode() >> elements) & 0xff) 
                           for elements in range(0, 8*6, 8)][::-1])
            import platform
            computer_name = platform.node()
            processor = platform.processor()
            combined = f"{mac}{computer_name}{processor}"
            hardware_id = hashlib.sha256(combined.encode()).hexdigest()[:32].upper()
            formatted_id = '-'.join([hardware_id[i:i+5] for i in range(0, len(hardware_id), 5)])
            return formatted_id
        except:
            return hashlib.sha256(str(uuid.getnode()).encode()).hexdigest()[:32].upper()
    
    def generate_license_key(self, hardware_id):
        """Generate license key from hardware ID"""
        clean_hardware_id = hardware_id.replace('-', '')
        first_hash = hashlib.sha256(clean_hardware_id.encode()).hexdigest()
        license_key = hashlib.sha256(first_hash.encode()).hexdigest()[:32].upper()
        formatted_key = '-'.join([license_key[i:i+5] for i in range(0, len(license_key), 5)])
        return formatted_key
    
    def simple_encrypt(self, text):
        """Simple encryption using base64 and XOR"""
        text_bytes = text.encode()
        key = b'my_shop_license_key_2024'
        encrypted = bytearray()
        for i in range(len(text_bytes)):
            encrypted.append(text_bytes[i] ^ key[i % len(key)])
        return base64.b64encode(encrypted).decode()
    
    def simple_decrypt(self, encrypted_text):
        """Simple decryption"""
        try:
            encrypted_bytes = base64.b64decode(encrypted_text)
            key = b'my_shop_license_key_2024'
            decrypted = bytearray()
            for i in range(len(encrypted_bytes)):
                decrypted.append(encrypted_bytes[i] ^ key[i % len(key)])
            return decrypted.decode()
        except:
            return None
    
    def save_license(self, hardware_id, license_key):
        """Save license data with simple encryption"""
        try:
            license_data = {
                'hardware_id': hardware_id,
                'license_key': license_key,
                'activated_date': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'version': '1.1.0'
            }
            json_data = json.dumps(license_data)
            encrypted_data = self.simple_encrypt(json_data)
            signature = hashlib.md5(encrypted_data.encode()).hexdigest()
            final_data = f"{signature}:{encrypted_data}"
            with open(self.license_file, 'w') as f:
                f.write(final_data)
            return True
        except Exception as e:
            print(f"Save error: {e}")
            return False
    
    def load_license(self):
        """Load and decrypt license data"""
        try:
            if not os.path.exists(self.license_file):
                return None
            with open(self.license_file, 'r') as f:
                file_data = f.read().strip()
            if not file_data:
                return None
            if ':' not in file_data:
                return None
            signature, encrypted_data = file_data.split(':', 1)
            if hashlib.md5(encrypted_data.encode()).hexdigest() != signature:
                return None
            json_data = self.simple_decrypt(encrypted_data)
            if not json_data:
                return None
            license_data = json.loads(json_data)
            return license_data
        except:
            return None
    
    def validate_license(self):
        """Validate license"""
        try:
            license_data = self.load_license()
            if not license_data:
                return False
            current_hardware_id = self.get_hardware_id()
            if license_data['hardware_id'] != current_hardware_id:
                return False
            expected_key = self.generate_license_key(current_hardware_id)
            clean_expected = expected_key.replace('-', '').upper()
            clean_stored = license_data['license_key'].replace('-', '').replace(' ', '').upper()
            return clean_stored == clean_expected
        except:
            return False
    
    def check_license(self):
        """Check license and show activation window if needed"""
        if not self.validate_license():
            activation_window = LicenseActivationWindow(self)
            activation_window.run()
            return False
        return True


class LicenseActivationWindow:
    def __init__(self, license_manager):
        self.license_manager = license_manager
        self.activation_window = tk.Tk()
        self.activation_window.title("सॉफ्टवेअर अ‍ॅक्टिव्हेशन")
        self.activation_window.geometry("700x600")
        self.activation_window.configure(bg='white')
        self.activation_window.resizable(False, False)
        self.center_window(self.activation_window)
        self.activation_window.grab_set()
        self.setup_ui()
    
    def center_window(self, window):
        window.update_idletasks()
        width = window.winfo_width()
        height = window.winfo_height()
        x = (window.winfo_screenwidth() // 2) - (width // 2)
        y = (window.winfo_screenheight() // 2) - (height // 2)
        window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_ui(self):
        main_frame = tk.Frame(self.activation_window, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)
        
        tk.Label(main_frame, text="सॉफ्टवेअर अ‍ॅक्टिव्हेशन", 
                font=('Arial', 20, 'bold'), bg='white', fg='#1a1a2e').pack(pady=(0, 30))
        
        hardware_id = self.license_manager.get_hardware_id()
        hardware_frame = tk.LabelFrame(main_frame, text="तुमचा Hardware ID", 
                                      bg='white', font=('Arial', 10, 'bold'))
        hardware_frame.pack(fill=tk.X, pady=(0, 20))
        tk.Label(hardware_frame, text=hardware_id, bg='white', 
                font=('Courier New', 14, 'bold'), fg='#e94560').pack(pady=10, padx=10)
        
        copy_btn = tk.Button(hardware_frame, text="📋 Copy to Clipboard", 
                           bg='#3a86ff', fg='white',
                           font=('Arial', 10), 
                           command=lambda: self.copy_to_clipboard(hardware_id))
        copy_btn.pack(pady=(0, 10))
        
        instructions = tk.LabelFrame(main_frame, text="सूचना", 
                                    bg='white', font=('Arial', 10, 'bold'))
        instructions.pack(fill=tk.X, pady=(0, 20))
        instruction_text = """
1. हा Hardware ID डेव्हलपरला पाठवा
2. डेव्हलपरकडून License Key मिळेल
3. खालील बॉक्समध्ये License Key टाका
4. 'Activate' बटण दाबा
"""
        tk.Label(instructions, text=instruction_text, bg='white', 
                font=('Arial', 9), justify=tk.LEFT).pack(pady=10, padx=10)
        
        license_frame = tk.Frame(main_frame, bg='white')
        license_frame.pack(fill=tk.X, pady=(0, 20))
        
        tk.Label(license_frame, text="License Key:", bg='white', 
                font=('Arial', 10)).pack(anchor='w', pady=(0, 5))
        
        self.license_key_entry = tk.Entry(license_frame, width=40, 
                                         font=('Courier New', 12))
        self.license_key_entry.pack(fill=tk.X, pady=(0, 10))
        
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(fill=tk.X)
        
        activate_btn = tk.Button(button_frame, text="✅ Activate", 
                               bg='#0fcea7', fg='white',
                               font=('Arial', 12, 'bold'), 
                               command=self.activate_license,
                               width=15)
        activate_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        exit_btn = tk.Button(button_frame, text="❌ Exit", 
                           bg='#e94560', fg='white',
                           font=('Arial', 12), 
                           command=self.exit_app,
                           width=15)
        exit_btn.pack(side=tk.RIGHT)
        
        self.status_label = tk.Label(main_frame, text="", bg='white', 
                                    fg='#e94560', font=('Arial', 10))
        self.status_label.pack(pady=10)
        
        self.activation_window.bind('<Return>', lambda e: self.activate_license())
    
    def copy_to_clipboard(self, text):
        self.activation_window.clipboard_clear()
        self.activation_window.clipboard_append(text)
        self.status_label.config(text="Hardware ID clipboard मध्ये copy केला!")
    
    def activate_license(self):
        license_key = self.license_key_entry.get().strip()
        hardware_id = self.license_manager.get_hardware_id()
        
        if not license_key:
            self.status_label.config(text="कृपया License Key प्रविष्ट करा")
            return
        
        clean_license_key = license_key.replace('-', '').replace(' ', '')
        clean_hardware_id = hardware_id.replace('-', '').replace(' ', '')
        expected_key = self.license_manager.generate_license_key(hardware_id)
        clean_expected_key = expected_key.replace('-', '')
        
        if clean_license_key.upper() == clean_expected_key:
            if self.license_manager.save_license(hardware_id, license_key):
                self.status_label.config(text="✅ सॉफ्टवेअर यशस्वीरित्या activate केले!", fg='#0fcea7')
                self.activation_window.after(2000, self.activation_window.destroy)
            else:
                self.status_label.config(text="❌ License save करताना त्रुटी")
        else:
            self.status_label.config(text="❌ अवैध License Key")
    
    def exit_app(self):
        self.activation_window.destroy()
        sys.exit(0)
    
    def run(self):
        self.activation_window.mainloop()