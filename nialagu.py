import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import json
import os
import calendar
import mysql.connector
from mysql.connector import Error
import base64
from io import BytesIO

# Untuk foto profil (dengan fallback jika PIL tidak ada)
try:
    from PIL import Image, ImageTk, ImageOps
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("PIL (Pillow) tidak tersedia. Fitur gambar akan dibatasi.")

# Untuk PDF export (dengan fallback)
try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    print("ReportLab tidak tersedia. Fitur PDF akan dibatasi.")


class DatabaseConnection:
    def __init__(self):
        self.host = "localhost"
        self.user = "root"
        self.password = ""
        self.database = "inventory_system"
        self.connection = None
    
    def connect(self):
        try:
            # Coba koneksi ke MySQL tanpa database dulu untuk buat database jika belum ada
            temp_conn = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password
            )
            temp_cursor = temp_conn.cursor()
            
            # Buat database jika belum ada
            temp_cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
            temp_conn.commit()
            temp_cursor.close()
            temp_conn.close()
            
            # Sekarang koneksi ke database yang sudah ada/dibuat
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database
            )
            print("Koneksi database berhasil!")
            return self.connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            messagebox.showwarning("Database Warning", 
                                f"Tidak dapat terhubung ke database MySQL: {e}\n"
                                "Aplikasi akan menggunakan data lokal sementara.")
            return None
    
    def close(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()


class LoginWindow:
    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success
        self.profile_data = self.load_profile()
        
        # Setup login window
        self.setup_login_ui()
    
    def setup_login_ui(self):
        self.login_frame = tk.Frame(self.root, bg="#292421")
        self.login_frame.place(relwidth=1, relheight=1)
        
        # Left side - Decorative
        left_frame = tk.Frame(self.login_frame, bg="#A75F37", width=500)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Logo dan branding
        tk.Label(left_frame, text="🛍️", font=("Arial", 120), bg="#A75F37", fg="#F2E7DD").pack(pady=80)
        tk.Label(left_frame, text="PT. MOSSDOOM\nINDONESIA", font=("Arial", 32, "bold"), 
                bg="#A75F37", fg="#F2E7DD").pack()
        tk.Label(left_frame, text="Sistem Inventory Tas Wanita", font=("Arial", 14), 
                bg="#A75F37", fg="#F2D6CE").pack(pady=20)
        
        # Right side - Login form
        right_frame = tk.Frame(self.login_frame, bg="#F2E7DD")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        form_container = tk.Frame(right_frame, bg="#F2E7DD")
        form_container.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(form_container, text="LOGIN", font=("Arial", 28, "bold"), 
                bg="#F2E7DD", fg="#292421").pack(pady=30)
        
        # Username field
        tk.Label(form_container, text="Username", font=("Arial", 12, "bold"), 
                bg="#F2E7DD", fg="#292421", anchor="w").pack(fill=tk.X, padx=40)
        username_frame = tk.Frame(form_container, bg="#F2E7DD", relief=tk.SOLID, bd=2)
        username_frame.pack(fill=tk.X, padx=40, pady=(5, 20))
        tk.Label(username_frame, text="👤", bg="#F2E7DD", font=("Arial", 14)).pack(side=tk.LEFT, padx=10)
        self.username_entry = tk.Entry(username_frame, font=("Arial", 12), border=0, bg="#F2E7DD")
        self.username_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=12)
        self.username_entry.insert(0, "admin")  # Default username
        
        # Password field
        tk.Label(form_container, text="Password", font=("Arial", 12, "bold"), 
                bg="#F2E7DD", fg="#292421", anchor="w").pack(fill=tk.X, padx=40)
        password_frame = tk.Frame(form_container, bg="#F2E7DD", relief=tk.SOLID, bd=2)
        password_frame.pack(fill=tk.X, padx=40, pady=(5, 30))
        tk.Label(password_frame, text="🔒", bg="#F2E7DD", font=("Arial", 14)).pack(side=tk.LEFT, padx=10)
        self.password_entry = tk.Entry(password_frame, font=("Arial", 12), show="●", border=0, bg="#F2E7DD")
        self.password_entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=12)
        self.password_entry.insert(0, "password")  # Default password
        
        # Login button
        login_btn = tk.Button(form_container, text="MASUK", font=("Arial", 14, "bold"), 
                             bg="#7A958F", fg="#F2E7DD", border=0, cursor="hand2",
                             command=self.attempt_login, pady=15)
        login_btn.pack(fill=tk.X, padx=40, pady=10)
        
        # Bind Enter key untuk login
        self.password_entry.bind('<Return>', lambda e: self.attempt_login())
        
        # Footer info
        tk.Label(form_container, text="Default: admin / password", 
                font=("Arial", 9), bg="#F2E7DD", fg="#A75F37").pack(pady=10)
        tk.Label(form_container, text="© 2025 PT. MOSSDOOM INDONESIA", 
                font=("Arial", 9), bg="#F2E7DD", fg="#A75F37").pack(pady=10)
    
    def load_profile(self):
        """Load data profil dari file JSON"""
        try:
            if os.path.exists("profile_data.json"):
                with open("profile_data.json", "r", encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading profile: {e}")
        
        # Default profile data
        return {
            "Username": "admin", 
            "Password": "password", 
            "Nama": "Administrator", 
            "Jabatan": "Admin Sistem",
            "Tanggal Lahir": "1990-01-01",
            "No Telp": "081234567890",
            "Email": "admin@mossdoom.com",
            "Alamat": "Jl. Contoh No. 123, Kota"
        }
    
    def attempt_login(self):
        """Coba login dengan username dan password"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        
        if username == self.profile_data.get("Username", "admin") and \
           password == self.profile_data.get("Password", "password"):
            self.login_frame.destroy()
            self.on_success()
        else:
            messagebox.showerror("Login Gagal", "Username atau password salah!")
            self.password_entry.delete(0, tk.END)


class InventorySystem:
    def __init__(self, root):
        self.root = root
        self.root.title("PT. MOSSDOOM INDONESIA - Sistem Inventory Tas Wanita")
        self.root.geometry("1400x800")
        self.root.configure(bg="#F2E7DD")
        
        # Database connection
        self.db = DatabaseConnection()
        self.conn = self.db.connect()
        
        # Inisialisasi data
        self.data_barang = []
        self.data_barang_masuk = []
        self.data_barang_keluar = []
        self.notes_data = []
        self.current_page = "beranda"
        self.image_cache = {}
        
        # Setup database dan load data
        if self.conn:
            self.create_tables()
            self.load_all_data()
        else:
            messagebox.showwarning("Database Warning", 
                                "Tidak dapat terhubung ke database. Aplikasi akan menggunakan data lokal sementara.")
            self.load_sample_data()
        
        # Load data tambahan
        self.load_notes()
        self.profile_data = self.load_profile()
        
        # Show login first
        LoginWindow(root, self.setup_ui)
    
    def create_tables(self):
        """Create necessary tables if they don't exist"""
        if not self.conn:
            return
            
        try:
            cursor = self.conn.cursor()
            
            # Table barang
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS barang (
                    kode VARCHAR(10) PRIMARY KEY,
                    nama VARCHAR(255),
                    kategori VARCHAR(50),
                    satuan VARCHAR(10),
                    stok INT,
                    harga_beli DECIMAL(15,2),
                    harga_jual DECIMAL(15,2),
                    gambar LONGBLOB
                )
            """)
            
            # Table barang_masuk
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS barang_masuk (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    tanggal VARCHAR(20),
                    kode_transaksi VARCHAR(20),
                    kode_barang VARCHAR(10),
                    nama VARCHAR(255),
                    jumlah INT,
                    harga_beli DECIMAL(15,2),
                    total DECIMAL(15,2),
                    supplier VARCHAR(255),
                    FOREIGN KEY (kode_barang) REFERENCES barang(kode)
                )
            """)
            
            # Table barang_keluar
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS barang_keluar (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    tanggal VARCHAR(20),
                    kode_transaksi VARCHAR(20),
                    kode_barang VARCHAR(10),
                    nama VARCHAR(255),
                    jumlah INT,
                    harga_jual DECIMAL(15,2),
                    total DECIMAL(15,2),
                    alamat_customer TEXT,
                    FOREIGN KEY (kode_barang) REFERENCES barang(kode)
                )
            """)
            
            self.conn.commit()
            cursor.close()
            
            # Insert sample data if tables are empty
            self.insert_sample_data()
            
        except Error as e:
            print(f"Error creating tables: {e}")
    
    def insert_sample_data(self):
        """Insert sample data into database"""
        if not self.conn:
            return
            
        try:
            cursor = self.conn.cursor()
            
            # Check if data already exists
            cursor.execute("SELECT COUNT(*) FROM barang")
            if cursor.fetchone()[0] > 0:
                cursor.close()
                return
            
            # Sample barang data
            sample_barang = [
                ("T001", "Tas Selempang Zenith", "Selempang", "pcs", 128, 110000.00, 170000.00, None),
                ("T002", "Tas Tote Bag Naomi", "Tote Bag", "pcs", 70, 149000.00, 209000.00, None),
                ("T003", "Tas Handbag Hellena", "Handbag", "pcs", 90, 129000.00, 189000.00, None),
                ("T004", "Tas Shoulderbag Reyna", "Shoulder Bag", "pcs", 43, 109000.00, 169000.00, None),
                ("T005", "Tas Selempang Lysmare", "Selempang", "pcs", 40, 114000.00, 174000.00, None),
                ("T006", "Tas Selempang Gradien", "Selempang", "pcs", 50, 174000.00, 234000.00, None),
                ("T007", "Tas Selempang Myla", "Selempang", "pcs", 28, 119000.00, 179000.00, None),
                ("T008", "Tas Selempang Rosalie", "Selempang", "pcs", 33, 124000.00, 184000.00, None),
                ("T009", "Tas Tote Bag Catly", "Tote Bag", "pcs", 29, 109000.00, 169000.00, None),
                ("T010", "Tas Shoulderbag Gradien", "Shoulder Bag", "pcs", 46, 119000.00, 179000.00, None)
            ]
            
            for item in sample_barang:
                cursor.execute("""
                    INSERT INTO barang (kode, nama, kategori, satuan, stok, harga_beli, harga_jual, gambar)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, item)
            
            # Sample barang_masuk data
            sample_masuk = [
                ("02/10/2025", "BS-001", "T005", "Tas Selempang Lysmare", 100, 114000.00, 11400000.00, "PT. Canvas Kreas"),
                ("02/10/2025", "BS-002", "T002", "Tas Tote Bag Naomi", 100, 149000.00, 14900000.00, "PT. Nee Fashion")
            ]
            
            for item in sample_masuk:
                cursor.execute("""
                    INSERT INTO barang_masuk (tanggal, kode_transaksi, kode_barang, nama, jumlah, harga_beli, total, supplier)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, item)
            
            # Sample barang_keluar data
            sample_keluar = [
                ("01/10/2025", "JT-001", "T002", "Tas Tote Bag Naomi", 3, 209000.00, 627000.00, "Jl. Melati No. 8, Kota Banjarbaru"),
                ("01/10/2025", "JT-002", "T001", "Tas Selempang Zenith", 4, 170000.00, 680000.00, "Dusun Krajan, RT 02 RW 03, Desa Tegalrejo"),
                ("01/10/2025", "JT-003", "T006", "Tas Selempang Gradien", 2, 234000.00, 468000.00, "Perumahan Bukit Indah, Blok B No. 5")
            ]
            
            for item in sample_keluar:
                cursor.execute("""
                    INSERT INTO barang_keluar (tanggal, kode_transaksi, kode_barang, nama, jumlah, harga_jual, total, alamat_customer)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, item)
            
            self.conn.commit()
            cursor.close()
            print("Sample data berhasil dimasukkan!")
            
        except Error as e:
            print(f"Error inserting sample data: {e}")
    
    def load_sample_data(self):
        """Load sample data jika database tidak tersedia"""
        self.data_barang = [
            {"kode": "T001", "nama": "Tas Selempang Zenith", "kategori": "Selempang", "satuan": "pcs", "stok": 128, "harga_beli": 110000.00, "harga_jual": 170000.00, "gambar": None},
            {"kode": "T002", "nama": "Tas Tote Bag Naomi", "kategori": "Tote Bag", "satuan": "pcs", "stok": 70, "harga_beli": 149000.00, "harga_jual": 209000.00, "gambar": None},
            {"kode": "T003", "nama": "Tas Handbag Hellena", "kategori": "Handbag", "satuan": "pcs", "stok": 90, "harga_beli": 129000.00, "harga_jual": 189000.00, "gambar": None}
        ]
        
        self.data_barang_masuk = [
            {"tanggal": "02/10/2025", "kode_transaksi": "BS-001", "kode_barang": "T005", "nama": "Tas Selempang Lysmare", "jumlah": 100, "harga_beli": 114000.00, "total": 11400000.00, "supplier": "PT. Canvas Kreas"},
            {"tanggal": "02/10/2025", "kode_transaksi": "BS-002", "kode_barang": "T002", "nama": "Tas Tote Bag Naomi", "jumlah": 100, "harga_beli": 149000.00, "total": 14900000.00, "supplier": "PT. Nee Fashion"}
        ]
        
        self.data_barang_keluar = [
            {"tanggal": "01/10/2025", "kode_transaksi": "JT-001", "kode_barang": "T002", "nama": "Tas Tote Bag Naomi", "jumlah": 3, "harga_jual": 209000.00, "total": 627000.00, "alamat_customer": "Jl. Melati No. 8, Kota Banjarbaru"},
            {"tanggal": "01/10/2025", "kode_transaksi": "JT-002", "kode_barang": "T001", "nama": "Tas Selempang Zenith", "jumlah": 4, "harga_jual": 170000.00, "total": 680000.00, "alamat_customer": "Dusun Krajan, RT 02 RW 03, Desa Tegalrejo"}
        ]
    
    def load_all_data(self):
        """Load semua data dari database"""
        self.data_barang = self.load_data_barang()
        self.data_barang_masuk = self.load_data_barang_masuk()
        self.data_barang_keluar = self.load_data_barang_keluar()
    
    def load_data_barang(self):
        """Load barang data from database"""
        if not self.conn:
            return self.data_barang if hasattr(self, 'data_barang') else []
            
        try:
            cursor = self.conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM barang")
            data = cursor.fetchall()
            cursor.close()
            
            # Convert Decimal to float for compatibility
            for item in data:
                if 'harga_beli' in item and item['harga_beli']:
                    item['harga_beli'] = float(item['harga_beli'])
                if 'harga_jual' in item and item['harga_jual']:
                    item['harga_jual'] = float(item['harga_jual'])
            
            return data
        except Error as e:
            print(f"Error loading barang data: {e}")
            return []
    
    def load_data_barang_masuk(self):
        """Load barang_masuk data from database"""
        if not self.conn:
            return self.data_barang_masuk if hasattr(self, 'data_barang_masuk') else []
            
        try:
            cursor = self.conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM barang_masuk")
            data = cursor.fetchall()
            cursor.close()
            
            # Convert Decimal to float for compatibility
            for item in data:
                if 'harga_beli' in item and item['harga_beli']:
                    item['harga_beli'] = float(item['harga_beli'])
                if 'total' in item and item['total']:
                    item['total'] = float(item['total'])
            
            return data
        except Error as e:
            print(f"Error loading barang_masuk data: {e}")
            return []
    
    def load_data_barang_keluar(self):
        """Load barang_keluar data from database"""
        if not self.conn:
            return self.data_barang_keluar if hasattr(self, 'data_barang_keluar') else []
            
        try:
            cursor = self.conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM barang_keluar")
            data = cursor.fetchall()
            cursor.close()
            
            # Convert Decimal to float for compatibility
            for item in data:
                if 'harga_jual' in item and item['harga_jual']:
                    item['harga_jual'] = float(item['harga_jual'])
                if 'total' in item and item['total']:
                    item['total'] = float(item['total'])
            
            return data
        except Error as e:
            print(f"Error loading barang_keluar data: {e}")
            return []
    
    def save_barang(self, barang_data):
        """Save barang data to database"""
        if not self.conn:
            # Simpan ke local data
            existing_index = next((i for i, item in enumerate(self.data_barang) 
                                 if item["kode"] == barang_data["kode"]), -1)
            if existing_index >= 0:
                self.data_barang[existing_index] = barang_data
            else:
                self.data_barang.append(barang_data)
            return True
            
        try:
            cursor = self.conn.cursor()
            
            # Handle image data
            gambar_data = barang_data.get('gambar')
            if gambar_data and hasattr(gambar_data, 'read'):
                # If it's a file object, read it
                gambar_data = gambar_data.read()
            
            cursor.execute("""
                INSERT INTO barang (kode, nama, kategori, satuan, stok, harga_beli, harga_jual, gambar)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                nama=%s, kategori=%s, satuan=%s, stok=%s, harga_beli=%s, harga_jual=%s, gambar=%s
            """, (
                barang_data['kode'], barang_data['nama'], barang_data['kategori'], barang_data['satuan'],
                barang_data['stok'], barang_data['harga_beli'], barang_data['harga_jual'], gambar_data,
                barang_data['nama'], barang_data['kategori'], barang_data['satuan'], barang_data['stok'],
                barang_data['harga_beli'], barang_data['harga_jual'], gambar_data
            ))
            self.conn.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error saving barang: {e}")
            return False
    
    def save_barang_masuk(self, barang_masuk_data):
        """Save barang_masuk data to database"""
        if not self.conn:
            # Simpan ke local data
            self.data_barang_masuk.append(barang_masuk_data)
            return True
            
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO barang_masuk (tanggal, kode_transaksi, kode_barang, nama, jumlah, harga_beli, total, supplier)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                barang_masuk_data['tanggal'], barang_masuk_data['kode_transaksi'], barang_masuk_data['kode_barang'],
                barang_masuk_data['nama'], barang_masuk_data['jumlah'], barang_masuk_data['harga_beli'],
                barang_masuk_data['total'], barang_masuk_data['supplier']
            ))
            self.conn.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error saving barang_masuk: {e}")
            return False
    
    def save_barang_keluar(self, barang_keluar_data):
        """Save barang_keluar data to database"""
        if not self.conn:
            # Simpan ke local data
            self.data_barang_keluar.append(barang_keluar_data)
            return True
            
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                INSERT INTO barang_keluar (tanggal, kode_transaksi, kode_barang, nama, jumlah, harga_jual, total, alamat_customer)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                barang_keluar_data['tanggal'], barang_keluar_data['kode_transaksi'], barang_keluar_data['kode_barang'],
                barang_keluar_data['nama'], barang_keluar_data['jumlah'], barang_keluar_data['harga_jual'],
                barang_keluar_data['total'], barang_keluar_data['alamat_customer']
            ))
            self.conn.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error saving barang_keluar: {e}")
            return False
    
    def delete_barang(self, kode):
        """Delete barang from database"""
        if not self.conn:
            # Hapus dari local data
            self.data_barang = [item for item in self.data_barang if item["kode"] != kode]
            return True
            
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM barang WHERE kode = %s", (kode,))
            self.conn.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error deleting barang: {e}")
            return False
    
    def delete_barang_masuk(self, kode_transaksi):
        """Delete barang_masuk from database"""
        if not self.conn:
            # Hapus dari local data
            self.data_barang_masuk = [item for item in self.data_barang_masuk if item["kode_transaksi"] != kode_transaksi]
            return True
            
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM barang_masuk WHERE kode_transaksi = %s", (kode_transaksi,))
            self.conn.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error deleting barang_masuk: {e}")
            return False
    
    def delete_barang_keluar(self, kode_transaksi):
        """Delete barang_keluar from database"""
        if not self.conn:
            # Hapus dari local data
            self.data_barang_keluar = [item for item in self.data_barang_keluar if item["kode_transaksi"] != kode_transaksi]
            return True
            
        try:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM barang_keluar WHERE kode_transaksi = %s", (kode_transaksi,))
            self.conn.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error deleting barang_keluar: {e}")
            return False
    
    def update_barang_stok(self, kode, new_stok):
        """Update barang stock in database"""
        if not self.conn:
            # Update local data
            for item in self.data_barang:
                if item["kode"] == kode:
                    item["stok"] = new_stok
                    break
            return True
            
        try:
            cursor = self.conn.cursor()
            cursor.execute("UPDATE barang SET stok = %s WHERE kode = %s", (new_stok, kode))
            self.conn.commit()
            cursor.close()
            return True
        except Error as e:
            print(f"Error updating barang stok: {e}")
            return False
    
    def load_profile(self):
        """Load profile data from file"""
        try:
            if os.path.exists("profile_data.json"):
                with open("profile_data.json", "r", encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading profile: {e}")
        
        # Default profile
        return {
            "Username": "admin", 
            "Password": "password", 
            "Nama": "Administrator", 
            "Jabatan": "Admin Sistem",
            "Tanggal Lahir": "1990-01-01",
            "No Telp": "081234567890",
            "Email": "admin@mossdoom.com",
            "Alamat": "Jl. Contoh No. 123, Kota"
        }
    
    def calculate_totals(self):
        """Calculate total pemasukan, pengeluaran, and saldo"""
        try:
            total_pemasukan = sum(item.get('total', 0) for item in self.data_barang_keluar)
            total_pengeluaran = sum(item.get('total', 0) for item in self.data_barang_masuk)
            saldo = total_pemasukan - total_pengeluaran
            
            return float(total_pemasukan), float(total_pengeluaran), float(saldo)
        except Exception as e:
            print(f"Error calculating totals: {e}")
            return 0, 0, 0
    
    def generate_transaksi_from_data(self):
        """Generate data transaksi dari barang masuk dan keluar"""
        self.data_transaksi = []
        no = 1
        
        # Transaksi barang keluar (penjualan)
        for item in self.data_barang_keluar:
            self.data_transaksi.append({
                "no": no,
                "tanggal": item["tanggal"],
                "no_transaksi": item["kode_transaksi"],
                "jenis": "Penjualan",
                "total": item["total"],
                "keterangan": f"Penjualan {item['nama']}",
                "pihak": item.get("alamat_customer", "Customer")
            })
            no += 1
        
        # Transaksi barang masuk (pembelian)
        for item in self.data_barang_masuk:
            self.data_transaksi.append({
                "no": no,
                "tanggal": item["tanggal"],
                "no_transaksi": item["kode_transaksi"],
                "jenis": "Pembelian",
                "total": item["total"],
                "keterangan": f"Pembelian {item['nama']}",
                "pihak": item.get("supplier", "Supplier")
            })
            no += 1
        
        # Sort by date
        try:
            self.data_transaksi.sort(key=lambda x: datetime.strptime(x["tanggal"], "%d/%m/%Y"))
        except:
            pass
        
        # Update numbering
        for i, item in enumerate(self.data_transaksi, 1):
            item["no"] = i
    
    def generate_rekap_detail(self):
        """Generate rekap detail keuangan"""
        self.rekap_detail = []
        no = 1
        
        # Pemasukan dari barang keluar
        for item in self.data_barang_keluar:
            self.rekap_detail.append({
                "no": no,
                "tanggal": item["tanggal"],
                "keterangan": f"Penjualan {item['nama']} ({item['jumlah']} pcs)",
                "tipe": "Pemasukan",
                "jumlah": item["total"]
            })
            no += 1
        
        # Pengeluaran dari barang masuk
        for item in self.data_barang_masuk:
            self.rekap_detail.append({
                "no": no,
                "tanggal": item["tanggal"],
                "keterangan": f"Pembelian {item['nama']} ({item['jumlah']} pcs)",
                "tipe": "Pengeluaran",
                "jumlah": item["total"]
            })
            no += 1
        
        # Sort by date
        try:
            self.rekap_detail.sort(key=lambda x: datetime.strptime(x["tanggal"], "%d/%m/%Y"))
        except:
            pass
        
        # Update numbering
        for i, item in enumerate(self.rekap_detail, 1):
            item["no"] = i
    
    def auto_save(self):
        """Refresh data dari database"""
        if self.conn:
            self.load_all_data()
        self.generate_transaksi_from_data()
        self.generate_rekap_detail()
    
    def setup_ui(self):
        """Setup user interface utama"""
        # Header
        header = tk.Frame(self.root, bg="#292421", height=60)
        header.pack(fill=tk.X)
        
        title_label = tk.Label(header, text="PT. MOSSDOOM INDONESIA - Sistem Inventory Tas Wanita", 
                               bg="#292421", fg="#F2E7DD", font=("Arial", 16, "bold"))
        title_label.pack(side=tk.LEFT, padx=20, pady=15)
        
        date_label = tk.Label(header, text=datetime.now().strftime("%d %B %Y"), 
                             bg="#A75F37", fg="#F2E7DD", font=("Arial", 10), padx=15, pady=5)
        date_label.pack(side=tk.RIGHT, padx=20, pady=15)
        
        # Main container
        main_container = tk.Frame(self.root, bg="#F2E7DD")
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Setup sidebar
        self.setup_sidebar(main_container)
        
        # Content area
        self.content_area = tk.Frame(main_container, bg="#F2E7DD")
        self.content_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Setup right sidebar
        self.setup_right_sidebar(main_container)
        
        # Show default page
        self.show_beranda()
    
    def setup_sidebar(self, parent):
        """Setup sidebar dengan menu navigasi"""
        self.sidebar = tk.Frame(parent, bg="#D9B99F", width=200)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)
        
        # User info section
        user_frame = tk.Frame(self.sidebar, bg="#A75F37", height=200)
        user_frame.pack(fill=tk.X)
        user_frame.pack_propagate(False)
        
        # Load foto profil
        self.load_profile_photo_sidebar(user_frame)
        
        # User info labels
        tk.Label(user_frame, text="Selamat datang!", bg="#A75F37", fg="#F2E7DD", 
                font=("Arial", 10, "bold")).pack(pady=(10, 5))
        self.user_name_label = tk.Label(user_frame, text=self.profile_data.get("Nama", "Admin"), 
                                       bg="#A75F37", fg="#F2E7DD", font=("Arial", 10, "bold"))
        self.user_name_label.pack()
        self.user_jabatan_label = tk.Label(user_frame, text=self.profile_data.get("Jabatan", "Admin Sistem"), 
                                          bg="#A75F37", fg="#F2E7DD", font=("Arial", 9))
        self.user_jabatan_label.pack(pady=(0, 10))
        
        # Menu buttons
        menus = [
            ("🏠 Beranda", "beranda"),
            ("📦 Data Barang", "data_barang"),
            ("📥 Barang Masuk", "data_barang_masuk"),
            ("📤 Barang Keluar", "data_barang_keluar"),
            ("💳 Data Transaksi", "data_transaksi"),
            ("💰 Rekap Keuangan", "rekap_keuangan"),
            ("📊 Grafik Keuangan", "grafik_keuangan"),
            ("👤 Edit Profil", "edit_profil")
        ]
        
        self.menu_buttons = {}
        for menu_text, menu_id in menus:
            btn = tk.Button(self.sidebar, text=menu_text, bg="#D9B99F", fg="#292421",
                          font=("Arial", 10), relief=tk.FLAT, anchor="w", padx=15, pady=12,
                          command=lambda m=menu_id: self.change_page(m))
            btn.pack(fill=tk.X)
            self.menu_buttons[menu_id] = btn
        
        # Sidebar bottom buttons
        bottom_frame = tk.Frame(self.sidebar, bg="#D9B99F")
        bottom_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=10)
        
        tk.Button(bottom_frame, text="🔄 Refresh Data", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 9), command=self.auto_save).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        tk.Button(bottom_frame, text="🚪 Keluar", bg="#A75F37", fg="#F2E7DD", 
                 font=("Arial", 9), command=self.root.quit).pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
    
    def setup_right_sidebar(self, parent):
        """Setup sidebar kanan dengan kalender dan catatan"""
        right_sidebar = tk.Frame(parent, bg="#D9B99F", width=250)
        right_sidebar.pack(side=tk.RIGHT, fill=tk.Y)
        right_sidebar.pack_propagate(False)
        
        # Kalender
        self.create_calendar(right_sidebar)
        
        # Catatan
        self.create_notes_widget(right_sidebar)
    
    def load_profile_photo_sidebar(self, parent):
        """Load foto profil untuk sidebar"""
        photo_frame = tk.Frame(parent, bg="#A75F37")
        photo_frame.pack(pady=15)
        
        if os.path.exists("profile_photo.png") and PIL_AVAILABLE:
            try:
                img = Image.open("profile_photo.png")
                img = img.resize((75, 75), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                photo_label = tk.Label(photo_frame, image=photo, bg="#A75F37")
                photo_label.image = photo
                photo_label.pack()
            except Exception as e:
                print(f"Error loading profile photo: {e}")
                tk.Label(photo_frame, text="👤", bg="#A75F37", fg="#F2E7DD", 
                        font=("Arial", 30)).pack()
        else:
            tk.Label(photo_frame, text="👤", bg="#A75F37", fg="#F2E7DD", 
                    font=("Arial", 30)).pack()
    
    def create_calendar(self, parent):
        """Buat widget kalender"""
        now = datetime.now()
        year = now.year
        month = now.month
        today = now.day
        
        cal_frame = tk.LabelFrame(parent, text=f"Kalender {calendar.month_name[month]} {year}", 
                                 bg="#F2E7DD", font=("Arial", 10, "bold"), padx=10, pady=10)
        cal_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # Hari dalam seminggu
        days = ["Min", "Sen", "Sel", "Rab", "Kam", "Jum", "Sab"]
        for i, day in enumerate(days):
            tk.Label(cal_frame, text=day, bg="#F2E7DD", font=("Arial", 8, "bold"), 
                    width=4).grid(row=0, column=i, padx=1, pady=1)
        
        # Isi kalender
        cal_data = calendar.monthcalendar(year, month)
        
        for week_num, week in enumerate(cal_data, start=1):
            for day_num, day in enumerate(week):
                if day != 0:
                    bg_color = "#7A958F" if day == today else "#F2E7DD"
                    fg_color = "#F2E7DD" if day == today else "#292421"
                    tk.Label(cal_frame, text=str(day), bg=bg_color, fg=fg_color,
                           width=4, height=1, font=("Arial", 8)).grid(row=week_num, column=day_num, padx=1, pady=1)
    
    def create_notes_widget(self, parent):
        """Buat widget catatan"""
        notes_frame = tk.LabelFrame(parent, text="Catatan & Notifikasi", 
                                   bg="#F2E7DD", font=("Arial", 10, "bold"), padx=10, pady=10)
        notes_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Auto-generate notes dari stok menipis
        auto_notes = []
        for item in self.data_barang:
            if item["stok"] < 10:
                auto_notes.append(("⚠️ Stok Menipis!", f"{item['nama']} tersisa {item['stok']}", "#A75F37"))
            elif item["stok"] < 30:
                auto_notes.append(("ℹ️ Stok Sedang", f"{item['nama']} tersisa {item['stok']}", "#CABE82"))
        
        # Combine dengan manual notes
        all_notes = auto_notes[:3] + self.notes_data[:3]
        
        # Display notes
        if not all_notes:
            tk.Label(notes_frame, text="Tidak ada notifikasi", bg="#F2E7DD", 
                    font=("Arial", 9), fg="#A75F37").pack(pady=10)
        
        for i, (title, desc, color) in enumerate(all_notes[:5]):
            note = tk.Frame(notes_frame, bg="#F2E7DD")
            note.pack(fill=tk.X, pady=5)
            
            # Color indicator
            tk.Frame(note, bg=color, width=4).pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))
            
            content_frame = tk.Frame(note, bg="#F2E7DD")
            content_frame.pack(fill=tk.X, expand=True)
            
            tk.Label(content_frame, text=title, bg="#F2E7DD", font=("Arial", 9, "bold"), 
                    anchor="w").pack(fill=tk.X)
            tk.Label(content_frame, text=desc, bg="#F2E7DD", font=("Arial", 8), 
                    fg="#A75F37", anchor="w", wraplength=200).pack(fill=tk.X)
        
        # Add note button
        tk.Button(notes_frame, text="+ Tambah Catatan", bg="#7A958F", fg="#F2E7DD",
                 font=("Arial", 9, "bold"), command=self.add_note).pack(fill=tk.X, pady=10)
    
    def add_note(self):
        """Dialog tambah catatan"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Tambah Catatan")
        dialog.geometry("400x300")
        dialog.configure(bg="#F2E7DD")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="TAMBAH CATATAN", font=("Arial", 16, "bold"), 
                bg="#F2E7DD", fg="#292421").pack(pady=20)
        
        # Form fields
        tk.Label(dialog, text="Judul:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                anchor="w").pack(fill=tk.X, padx=30)
        title_entry = tk.Entry(dialog, font=("Arial", 10), bg="#F2E7DD")
        title_entry.pack(fill=tk.X, padx=30, pady=5)
        
        tk.Label(dialog, text="Deskripsi:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                anchor="w").pack(fill=tk.X, padx=30, pady=(10,0))
        desc_entry = tk.Entry(dialog, font=("Arial", 10), bg="#F2E7DD")
        desc_entry.pack(fill=tk.X, padx=30, pady=5)
        
        tk.Label(dialog, text="Warna:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                anchor="w").pack(fill=tk.X, padx=30, pady=(10,0))
        color_combo = ttk.Combobox(dialog, values=["#7A958F", "#A75F37", "#CABE82", "#292421"], 
                                 state="readonly")
        color_combo.set("#7A958F")
        color_combo.pack(fill=tk.X, padx=30, pady=5)
        
        def save():
            if title_entry.get().strip():
                self.notes_data.append((title_entry.get(), desc_entry.get(), color_combo.get()))
                self.save_notes()
                messagebox.showinfo("Sukses", "Catatan berhasil ditambahkan!")
                dialog.destroy()
                self.refresh_ui()
        
        tk.Button(dialog, text="💾 Simpan", bg="#7A958F", fg="#F2E7DD", font=("Arial", 10, "bold"),
                 command=save).pack(pady=20)
    
    def load_notes(self):
        """Load data catatan dari file"""
        try:
            if os.path.exists("notes_data.json"):
                with open("notes_data.json", "r", encoding='utf-8') as f:
                    self.notes_data = json.load(f)
        except:
            self.notes_data = []
    
    def save_notes(self):
        """Simpan data catatan ke file"""
        try:
            with open("notes_data.json", "w", encoding='utf-8') as f:
                json.dump(self.notes_data, f, indent=4)
        except Exception as e:
            print(f"Error saving notes: {e}")
    
    def refresh_ui(self):
        """Refresh seluruh UI"""
        for widget in self.root.winfo_children():
            widget.destroy()
        self.setup_ui()
        self.change_page(self.current_page)
    
    def change_page(self, page):
        """Ganti halaman content"""
        self.current_page = page
        
        # Update menu button states
        for btn_id, btn in self.menu_buttons.items():
            if btn_id == page:
                btn.config(bg="#CABE82", font=("Arial", 10, "bold"))
            else:
                btn.config(bg="#D9B99F", font=("Arial", 10))
        
        # Clear content area
        for widget in self.content_area.winfo_children():
            widget.destroy()
        
        # Show selected page
        if page == "beranda":
            self.show_beranda()
        elif page == "data_barang":
            self.show_data_barang()
        elif page == "data_barang_masuk":
            self.show_data_barang_masuk()
        elif page == "data_barang_keluar":
            self.show_data_barang_keluar()
        elif page == "data_transaksi":
            self.show_data_transaksi()
        elif page == "rekap_keuangan":
            self.show_rekap_keuangan()
        elif page == "grafik_keuangan":
            self.show_grafik_keuangan()
        elif page == "edit_profil":
            self.show_edit_profil()
    
    def show_beranda(self):
        """Tampilkan halaman beranda"""
        # Header
        header_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        header_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(header_frame, text="BERANDA", font=("Arial", 24, "bold"), 
                bg="#F2E7DD", fg="#292421").pack()
        tk.Label(header_frame, text="Sistem Manajemen Inventory Tas Wanita", 
                font=("Arial", 12), bg="#F2E7DD", fg="#A75F37").pack()
        
        # Statistik cards
        stats_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        stats_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Hitung statistik
        total_barang = len(self.data_barang)
        total_stok = sum(item['stok'] for item in self.data_barang)
        total_pemasukan, total_pengeluaran, saldo = self.calculate_totals()
        
        stats_data = [
            ("📦 Total Barang", str(total_barang), "#7A958F"),
            ("📊 Total Stok", str(total_stok), "#A75F37"),
            ("💰 Total Pemasukan", f"Rp {total_pemasukan:,}", "#CABE82"),
            ("💵 Saldo", f"Rp {saldo:,}", "#292421")
        ]
        
        for i, (title, value, color) in enumerate(stats_data):
            card = tk.Frame(stats_frame, bg=color, relief=tk.RAISED, bd=2)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            
            tk.Label(card, text=title, bg=color, fg="#F2E7DD", 
                    font=("Arial", 12, "bold")).pack(pady=10)
            tk.Label(card, text=value, bg=color, fg="#F2E7DD", 
                    font=("Arial", 16, "bold")).pack(pady=10)
            
            stats_frame.columnconfigure(i, weight=1)
        
        # Menu cards
        cards_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        cards_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=30)
        
        menus = [
            ("📦", "Data Barang", "data_barang", "#7A958F"),
            ("📥", "Barang Masuk", "data_barang_masuk", "#A75F37"),
            ("📤", "Barang Keluar", "data_barang_keluar", "#CABE82"),
            ("💳", "Data Transaksi", "data_transaksi", "#292421"),
            ("💰", "Rekap Keuangan", "rekap_keuangan", "#7A958F"),
            ("📊", "Grafik Keuangan", "grafik_keuangan", "#A75F37")
        ]
        
        for i, (icon, title, page_id, color) in enumerate(menus):
            row = i // 3
            col = i % 3
            
            card = tk.Frame(cards_frame, bg="#F2D6CE", relief=tk.RAISED, bd=2)
            card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            
            # Icon
            icon_frame = tk.Frame(card, bg=color)
            icon_frame.pack(fill=tk.X, padx=10, pady=10)
            tk.Label(icon_frame, text=icon, font=("Arial", 40), bg=color, 
                    fg="#F2E7DD").pack(pady=10)
            
            # Title
            tk.Label(card, text=title, font=("Arial", 12, "bold"), 
                    bg="#F2D6CE", fg="#292421").pack(pady=10)
            
            # Button
            btn = tk.Button(card, text="🔹 BUKA", bg=color, fg="#F2E7DD", 
                     font=("Arial", 11, "bold"), border=0, cursor="hand2",
                     command=lambda p=page_id: self.change_page(p), pady=12)
            btn.pack(pady=10, padx=10, fill=tk.X)
            
            # Hover effect
            btn.bind("<Enter>", lambda e, b=btn, c=color: b.config(bg=self.darken_color(c)))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.config(bg=c))
        
        # Configure grid
        for i in range(3):
            cards_frame.columnconfigure(i, weight=1)
        for i in range(2):
            cards_frame.rowconfigure(i, weight=1)
    
    def darken_color(self, hex_color):
        """Darken color for hover effect"""
        hex_color = hex_color.lstrip('#')
        r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        r, g, b = max(0, r-30), max(0, g-30), max(0, b-30)
        return f'#{r:02x}{g:02x}{b:02x}'
    
    def show_data_barang(self):
        """Tampilkan halaman data barang dengan tampilan seperti e-commerce"""
        # Header
        header_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        header_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(header_frame, text="KATALOG PRODUK TAS WANITA", font=("Arial", 24, "bold"), 
                bg="#F2E7DD", fg="#292421").pack()
        tk.Label(header_frame, text="Kelola dan lihat katalog produk tas wanita terbaru", 
                font=("Arial", 12), bg="#F2E7DD", fg="#A75F37").pack()
        
        # Toolbar
        toolbar = tk.Frame(self.content_area, bg="#F2E7DD")
        toolbar.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(toolbar, text="➕ Tambah Barang", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), command=self.add_barang).pack(side=tk.LEFT, padx=5)
        tk.Button(toolbar, text="✏️ Edit Barang", bg="#A75F37", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), command=self.edit_barang).pack(side=tk.LEFT, padx=5)
        tk.Button(toolbar, text="🗑️ Hapus Barang", bg="#292421", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), command=self.delete_barang).pack(side=tk.LEFT, padx=5)
        tk.Button(toolbar, text="🖨 Cetak Laporan", bg="#CABE82", fg="#292421", 
                 font=("Arial", 10, "bold"), command=lambda: self.print_report_pdf("Data Barang")).pack(side=tk.LEFT, padx=5)
        
        # Search
        search_frame = tk.Frame(toolbar, bg="#F2E7DD")
        search_frame.pack(side=tk.RIGHT)
        tk.Label(search_frame, text="🔍", bg="#F2E7DD").pack(side=tk.LEFT, padx=5)
        self.search_barang = tk.Entry(search_frame, width=30, font=("Arial", 10), bg="#F2E7DD")
        self.search_barang.pack(side=tk.LEFT, padx=5, pady=5)
        self.search_barang.bind('<KeyRelease>', lambda e: self.filter_data_barang())
        
        # Container untuk produk grid
        self.product_container = tk.Frame(self.content_area, bg="#F2E7DD")
        self.product_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Tampilkan produk dalam grid
        self.show_product_grid()
    
    def show_product_grid(self):
        """Tampilkan produk dalam grid seperti e-commerce"""
        # Clear container
        for widget in self.product_container.winfo_children():
            widget.destroy()
        
        # Filter data berdasarkan pencarian
        search_term = self.search_barang.get().lower()
        filtered_data = [item for item in self.data_barang 
                        if search_term in item["kode"].lower() 
                        or search_term in item["nama"].lower()
                        or search_term in item["kategori"].lower()]
        
        if not filtered_data:
            no_data_frame = tk.Frame(self.product_container, bg="#F2E7DD")
            no_data_frame.pack(expand=True, fill=tk.BOTH)
            tk.Label(no_data_frame, text="📦 Tidak ada produk ditemukan", 
                    font=("Arial", 16), bg="#F2E7DD", fg="#A75F37").pack(expand=True)
            return
        
        # Create scrollable frame
        canvas = tk.Canvas(self.product_container, bg="#F2E7DD", highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.product_container, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="#F2E7DD")
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Arrange products in grid
        row, col = 0, 0
        max_cols = 3
        
        for i, item in enumerate(filtered_data):
            # Create product card
            product_card = self.create_product_card(scrollable_frame, item)
            product_card.grid(row=row, column=col, padx=15, pady=15, sticky="nsew")
            
            col += 1
            if col >= max_cols:
                col = 0
                row += 1
            
            # Configure grid weights
            scrollable_frame.columnconfigure(col, weight=1)
        
        # Pack canvas and scrollbar
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind("<MouseWheel>", _on_mousewheel)
    
    def create_product_card(self, parent, item):
        """Buat kartu produk seperti e-commerce"""
        card = tk.Frame(parent, bg="#FFFFFF", relief=tk.RAISED, bd=2, width=300, height=400)
        card.pack_propagate(False)
        
        # Product image
        image_frame = tk.Frame(card, bg="#F8F8F8", height=180)
        image_frame.pack(fill=tk.X, padx=10, pady=10)
        image_frame.pack_propagate(False)
        
        # Load and display product image
        self.load_product_image(image_frame, item)
        
        # Product info
        info_frame = tk.Frame(card, bg="#FFFFFF")
        info_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # Product name
        name_label = tk.Label(info_frame, text=item["nama"], bg="#FFFFFF", 
                             font=("Arial", 12, "bold"), fg="#292421", wraplength=250, justify="left")
        name_label.pack(anchor="w", pady=(0, 5))
        
        # Product category
        cat_label = tk.Label(info_frame, text=item["kategori"], bg="#FFFFFF",
                            font=("Arial", 9), fg="#A75F37")
        cat_label.pack(anchor="w", pady=(0, 5))
        
        # Product code
        code_label = tk.Label(info_frame, text=f"Kode: {item['kode']}", bg="#FFFFFF",
                             font=("Arial", 8), fg="#7A958F")
        code_label.pack(anchor="w", pady=(0, 5))
        
        # Stock info
        stock_color = "#A75F37" if item["stok"] < 10 else "#7A958F" if item["stok"] < 30 else "#292421"
        stock_label = tk.Label(info_frame, text=f"Stok: {item['stok']} {item['satuan']}", 
                              bg="#FFFFFF", font=("Arial", 9, "bold"), fg=stock_color)
        stock_label.pack(anchor="w", pady=(0, 10))
        
        # Price info
        price_frame = tk.Frame(info_frame, bg="#FFFFFF")
        price_frame.pack(fill=tk.X, pady=(0, 10))
        
        harga_beli_label = tk.Label(price_frame, text=f"Harga Beli: Rp {item['harga_beli']:,.0f}", 
                                   bg="#FFFFFF", font=("Arial", 9), fg="#A75F37")
        harga_beli_label.pack(anchor="w")
        
        harga_jual_label = tk.Label(price_frame, text=f"Harga Jual: Rp {item['harga_jual']:,.0f}", 
                                   bg="#FFFFFF", font=("Arial", 10, "bold"), fg="#292421")
        harga_jual_label.pack(anchor="w")
        
        # Action buttons
        action_frame = tk.Frame(card, bg="#FFFFFF")
        action_frame.pack(fill=tk.X, padx=10, pady=10)
        
        edit_btn = tk.Button(action_frame, text="✏️ Edit", bg="#CABE82", fg="#292421",
                           font=("Arial", 9, "bold"), width=8,
                           command=lambda i=item: self.edit_barang_selected(i))
        edit_btn.pack(side=tk.LEFT, padx=2)
        
        delete_btn = tk.Button(action_frame, text="🗑️ Hapus", bg="#A75F37", fg="#FFFFFF",
                             font=("Arial", 9, "bold"), width=8,
                             command=lambda k=item['kode']: self.delete_barang_selected(k, item['nama']))
        delete_btn.pack(side=tk.LEFT, padx=2)
        
        # Add hover effects
        def on_enter(e):
            card.config(bg="#F8F8F8")
        
        def on_leave(e):
            card.config(bg="#FFFFFF")
        
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        
        return card
    
    def load_product_image(self, parent, item):
        """Load dan tampilkan gambar produk"""
        # Clear existing widgets
        for widget in parent.winfo_children():
            widget.destroy()
        
        # Try to load image from database
        image_loaded = False
        
        if item.get('gambar') and PIL_AVAILABLE:
            try:
                # If image data is stored as BLOB in database
                if isinstance(item['gambar'], (bytes, bytearray)):
                    image_data = BytesIO(item['gambar'])
                    img = Image.open(image_data)
                    image_loaded = True
                else:
                    # Try to load from file path
                    img_path = item['gambar']
                    if os.path.exists(img_path):
                        img = Image.open(img_path)
                        image_loaded = True
            except Exception as e:
                print(f"Error loading product image: {e}")
                image_loaded = False
        
        if not image_loaded:
            # Create placeholder image based on category
            category_icons = {
                "Selempang": "👜",
                "Tote Bag": "🛍️",
                "Handbag": "👛",
                "Shoulder Bag": "💼",
                "Ransel": "🎒",
                "Clutch": "👝"
            }
            icon = category_icons.get(item['kategori'], "🛍️")
            
            placeholder = tk.Label(parent, text=icon, font=("Arial", 60), 
                                 bg="#F8F8F8", fg="#D9B99F")
            placeholder.pack(expand=True, fill=tk.BOTH)
            return
        
        # Resize and display image
        try:
            img = img.resize((160, 160), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            image_label = tk.Label(parent, image=photo, bg="#F8F8F8")
            image_label.image = photo
            image_label.pack(expand=True, fill=tk.BOTH)
        except Exception as e:
            print(f"Error displaying product image: {e}")
            placeholder = tk.Label(parent, text="🛍️", font=("Arial", 60), 
                                 bg="#F8F8F8", fg="#D9B99F")
            placeholder.pack(expand=True, fill=tk.BOTH)
    
    def edit_barang_selected(self, item):
        """Edit barang yang dipilih dari grid"""
        self.selected_barang_for_edit = item
        self.edit_barang_dialog()
    
    def delete_barang_selected(self, kode, nama):
        """Hapus barang yang dipilih dari grid"""
        if messagebox.askyesno("Konfirmasi", f"Hapus barang {kode} - {nama}?"):
            if self.delete_barang(kode):
                messagebox.showinfo("Sukses", "Barang berhasil dihapus!")
                self.auto_save()
                self.show_data_barang()
            else:
                messagebox.showerror("Error", "Gagal menghapus barang!")
    
    def filter_data_barang(self):
        """Filter data barang berdasarkan pencarian"""
        self.show_product_grid()
    
    def edit_barang_dialog(self):
        """Dialog edit barang dari grid"""
        if not hasattr(self, 'selected_barang_for_edit'):
            messagebox.showwarning("Peringatan", "Tidak ada barang yang dipilih!")
            return
        
        item_data = self.selected_barang_for_edit
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Barang")
        dialog.geometry("600x700")
        dialog.configure(bg="#F2E7DD")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Main frame dengan scroll
        main_frame = tk.Frame(dialog, bg="#F2E7DD")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="EDIT PRODUK", font=("Arial", 20, "bold"), 
                bg="#F2E7DD", fg="#292421").pack(pady=20)
        
        # Image section
        image_section = tk.Frame(main_frame, bg="#F2E7DD")
        image_section.pack(fill=tk.X, pady=10)
        
        tk.Label(image_section, text="Gambar Produk", font=("Arial", 12, "bold"), 
                bg="#F2E7DD", fg="#292421").pack()
        
        image_frame = tk.Frame(image_section, bg="#F8F8F8", relief=tk.SOLID, bd=1, width=200, height=200)
        image_frame.pack(pady=10)
        image_frame.pack_propagate(False)
        
        # Load current image
        self.current_product_image = None
        self.load_edit_product_image(image_frame, item_data)
        
        # Image buttons
        image_buttons = tk.Frame(image_section, bg="#F2E7DD")
        image_buttons.pack(pady=10)
        
        tk.Button(image_buttons, text="📷 Upload Gambar", bg="#7A958F", fg="#F2E7DD",
                 font=("Arial", 10, "bold"), command=lambda: self.upload_product_image(dialog, item_data)).pack(side=tk.LEFT, padx=5)
        
        # Form fields
        form_frame = tk.Frame(main_frame, bg="#F2E7DD")
        form_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        fields = [
            ("Kode Barang", "entry", True),  # readonly
            ("Nama Barang", "entry", False),
            ("Kategori", "combo", False),
            ("Satuan", "combo", False),
            ("Stok", "entry", False),
            ("Harga Beli", "entry", False),
            ("Harga Jual", "entry", False)
        ]
        
        entries = {}
        
        for field, field_type, is_readonly in fields:
            row = tk.Frame(form_frame, bg="#F2E7DD")
            row.pack(fill=tk.X, pady=8)
            tk.Label(row, text=field + ":", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                    width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
            
            if field_type == "combo":
                if field == "Kategori":
                    values = ["Selempang", "Tote Bag", "Ransel", "Clutch", "Handbag", "Shoulder Bag"]
                else:  # Satuan
                    values = ["pcs", "unit", "set"]
                    
                entry = ttk.Combobox(row, values=values, font=("Arial", 10), state="readonly")
                entry.set(item_data[field.lower().replace(" ", "_")])
            else:
                entry = tk.Entry(row, font=("Arial", 10), bg="#F2E7DD")
                if is_readonly:
                    entry.config(state="readonly")
                
                # Set nilai
                field_key = field.lower().replace(" ", "_")
                if field_key in item_data:
                    entry.insert(0, str(item_data[field_key]))
            
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
            entries[field] = entry
        
        button_frame = tk.Frame(main_frame, bg="#F2E7DD")
        button_frame.pack(pady=20)
        
        def save():
            try:
                # Update data
                item_data["nama"] = entries["Nama Barang"].get().strip()
                item_data["kategori"] = entries["Kategori"].get()
                item_data["satuan"] = entries["Satuan"].get()
                item_data["stok"] = int(entries["Stok"].get() or 0)
                item_data["harga_beli"] = float(entries["Harga Beli"].get().replace(".", "").replace(",", "") or 0)
                item_data["harga_jual"] = float(entries["Harga Jual"].get().replace(".", "").replace(",", "") or 0)
                
                # Update gambar jika ada
                if hasattr(self, 'current_product_image_data'):
                    item_data["gambar"] = self.current_product_image_data
                
                # Update database
                if self.save_barang(item_data):
                    messagebox.showinfo("Sukses", "Barang berhasil diupdate!")
                    dialog.destroy()
                    self.auto_save()
                    self.show_data_barang()
                else:
                    messagebox.showerror("Error", "Gagal mengupdate barang!")
                    
            except ValueError as e:
                messagebox.showerror("Error", "Input tidak valid! Pastikan angka diisi dengan benar.")
            except Exception as e:
                messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")
        
        tk.Button(button_frame, text="💾 Update Produk", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 12, "bold"), width=15, command=save).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="❌ Batal", bg="#A75F37", fg="#F2E7DD", 
                 font=("Arial", 12, "bold"), width=15, command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def load_edit_product_image(self, parent, item_data):
        """Load gambar produk untuk dialog edit"""
        for widget in parent.winfo_children():
            widget.destroy()
        
        image_loaded = False
        
        if item_data.get('gambar') and PIL_AVAILABLE:
            try:
                if isinstance(item_data['gambar'], (bytes, bytearray)):
                    image_data = BytesIO(item_data['gambar'])
                    img = Image.open(image_data)
                    image_loaded = True
                else:
                    img_path = item_data['gambar']
                    if os.path.exists(img_path):
                        img = Image.open(img_path)
                        image_loaded = True
            except Exception as e:
                print(f"Error loading product image for edit: {e}")
        
        if image_loaded:
            img = img.resize((180, 180), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            image_label = tk.Label(parent, image=photo, bg="#F8F8F8")
            image_label.image = photo
            image_label.pack(expand=True, fill=tk.BOTH)
        else:
            category_icons = {
                "Selempang": "👜",
                "Tote Bag": "🛍️",
                "Handbag": "👛",
                "Shoulder Bag": "💼",
                "Ransel": "🎒",
                "Clutch": "👝"
            }
            icon = category_icons.get(item_data['kategori'], "🛍️")
            
            placeholder = tk.Label(parent, text=icon, font=("Arial", 60), 
                                 bg="#F8F8F8", fg="#D9B99F")
            placeholder.pack(expand=True, fill=tk.BOTH)
    
    def upload_product_image(self, dialog, item_data):
        """Upload gambar produk"""
        if not PIL_AVAILABLE:
            messagebox.showerror("Error", "Library PIL (Pillow) belum terinstall!\n\nJalankan: pip install pillow")
            return
        
        filename = filedialog.askopenfilename(
            title="Pilih Gambar Produk",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                # Baca gambar
                with open(filename, 'rb') as f:
                    image_data = f.read()
                
                # Simpan di memory untuk preview dan penyimpanan
                self.current_product_image_data = image_data
                
                # Update preview
                image_frame = dialog.winfo_children()[0].winfo_children()[2]  # Dapatkan frame gambar
                for widget in image_frame.winfo_children():
                    widget.destroy()
                
                img = Image.open(BytesIO(image_data))
                img = img.resize((180, 180), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                
                image_label = tk.Label(image_frame, image=photo, bg="#F8F8F8")
                image_label.image = photo
                image_label.pack(expand=True, fill=tk.BOTH)
                
                messagebox.showinfo("Sukses", "Gambar produk berhasil diupload!")
                
            except Exception as e:
                messagebox.showerror("Error", f"Gagal upload gambar: {str(e)}")
    
    def add_barang(self):
        """Dialog tambah barang baru"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Tambah Barang Baru")
        dialog.geometry("500x600")
        dialog.configure(bg="#F2E7DD")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="TAMBAH PRODUK BARU", font=("Arial", 16, "bold"), 
                bg="#F2E7DD", fg="#292421").pack(pady=20)
        
        form_frame = tk.Frame(dialog, bg="#F2E7DD")
        form_frame.pack(padx=30, pady=10, fill=tk.BOTH, expand=True)
        
        fields = [
            ("Kode Barang", "entry"),
            ("Nama Barang", "entry"), 
            ("Kategori", "combo"),
            ("Satuan", "combo"),
            ("Stok Awal", "entry"),
            ("Harga Beli", "entry"),
            ("Harga Jual", "entry")
        ]
        
        entries = {}
        
        for field, field_type in fields:
            row = tk.Frame(form_frame, bg="#F2E7DD")
            row.pack(fill=tk.X, pady=8)
            tk.Label(row, text=field + ":", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                    width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
            
            if field_type == "combo":
                if field == "Kategori":
                    values = ["Selempang", "Tote Bag", "Ransel", "Clutch", "Handbag", "Shoulder Bag"]
                else:  # Satuan
                    values = ["pcs", "unit", "set"]
                    
                entry = ttk.Combobox(row, values=values, font=("Arial", 10), state="readonly")
                entry.set(values[0])
            else:
                entry = tk.Entry(row, font=("Arial", 10), bg="#F2E7DD")
                if field == "Stok Awal":
                    entry.insert(0, "0")
                elif field == "Harga Beli" or field == "Harga Jual":
                    entry.insert(0, "0")
            
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
            entries[field] = entry
        
        # Upload gambar section
        upload_frame = tk.Frame(form_frame, bg="#F2E7DD")
        upload_frame.pack(fill=tk.X, pady=15)
        
        tk.Label(upload_frame, text="Gambar Produk:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        
        self.new_product_image_data = None
        upload_btn = tk.Button(upload_frame, text="📷 Upload Gambar", bg="#CABE82", fg="#292421",
                              font=("Arial", 9, "bold"), command=lambda: self.upload_new_product_image())
        upload_btn.pack(side=tk.LEFT, padx=5)
        
        button_frame = tk.Frame(dialog, bg="#F2E7DD")
        button_frame.pack(pady=20)
        
        def save():
            try:
                # Validasi input
                kode = entries["Kode Barang"].get().strip()
                if not kode:
                    messagebox.showerror("Error", "Kode barang harus diisi!")
                    return
                
                # Cek kode duplikat
                if any(item["kode"] == kode for item in self.data_barang):
                    messagebox.showerror("Error", "Kode barang sudah ada!")
                    return
                
                # Buat data baru
                new_item = {
                    "kode": kode,
                    "nama": entries["Nama Barang"].get().strip(),
                    "kategori": entries["Kategori"].get(),
                    "satuan": entries["Satuan"].get(),
                    "stok": int(entries["Stok Awal"].get() or 0),
                    "harga_beli": float(entries["Harga Beli"].get().replace(".", "").replace(",", "") or 0),
                    "harga_jual": float(entries["Harga Jual"].get().replace(".", "").replace(",", "") or 0),
                    "gambar": self.new_product_image_data
                }
                
                # Simpan ke database
                if self.save_barang(new_item):
                    messagebox.showinfo("Sukses", "Barang berhasil ditambahkan!")
                    dialog.destroy()
                    self.auto_save()
                    self.show_data_barang()
                else:
                    messagebox.showerror("Error", "Gagal menyimpan barang!")
                    
            except ValueError as e:
                messagebox.showerror("Error", "Input tidak valid! Pastikan angka diisi dengan benar.")
            except Exception as e:
                messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")
        
        tk.Button(button_frame, text="💾 Simpan Produk", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 12, "bold"), width=15, command=save).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="❌ Batal", bg="#A75F37", fg="#F2E7DD", 
                 font=("Arial", 12, "bold"), width=15, command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def upload_new_product_image(self):
        """Upload gambar untuk produk baru"""
        if not PIL_AVAILABLE:
            messagebox.showerror("Error", "Library PIL (Pillow) belum terinstall!\n\nJalankan: pip install pillow")
            return
        
        filename = filedialog.askopenfilename(
            title="Pilih Gambar Produk",
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.gif"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'rb') as f:
                    self.new_product_image_data = f.read()
                messagebox.showinfo("Sukses", "Gambar produk berhasil diupload!")
            except Exception as e:
                messagebox.showerror("Error", f"Gagal upload gambar: {str(e)}")
    
    def edit_barang(self):
        """Edit barang dari menu (fallback ke tampilan grid)"""
        messagebox.showinfo("Info", "Silakan pilih produk yang akan diedit dari katalog dengan mengklik tombol 'Edit' pada produk yang diinginkan.")
    
    def delete_barang(self):
        """Hapus barang dari menu (fallback ke tampilan grid)"""
        messagebox.showinfo("Info", "Silakan pilih produk yang akan dihapus dari katalog dengan mengklik tombol 'Hapus' pada produk yang diinginkan.")

    # ... (methods lainnya tetap sama seperti sebelumnya)

    def show_data_barang_masuk(self):
        """Tampilkan halaman data barang masuk"""
        # Header
        header_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        header_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(header_frame, text="DATA BARANG MASUK", font=("Arial", 24, "bold"), 
                bg="#F2E7DD", fg="#292421").pack()
        
        # Toolbar
        toolbar = tk.Frame(self.content_area, bg="#F2E7DD")
        toolbar.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(toolbar, text="➕ Tambah Barang Masuk", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), command=self.add_barang_masuk).pack(side=tk.LEFT, padx=5)
        tk.Button(toolbar, text="🗑️ Hapus Data", bg="#292421", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), command=self.delete_barang_masuk).pack(side=tk.LEFT, padx=5)
        tk.Button(toolbar, text="🖨 Cetak Laporan", bg="#CABE82", fg="#292421", 
                 font=("Arial", 10, "bold"), command=lambda: self.print_report_pdf("Data Barang Masuk")).pack(side=tk.LEFT, padx=5)
        
        # Table frame
        table_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Create treeview
        columns = ("No", "Tanggal", "Kode Transaksi", "Kode Barang", "Nama Barang", "Jumlah", "Harga Beli", "Total", "Supplier")
        self.tree_masuk = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Configure columns
        self.tree_masuk.column("No", width=50, anchor="center")
        self.tree_masuk.column("Tanggal", width=100, anchor="center")
        self.tree_masuk.column("Kode Transaksi", width=120, anchor="center")
        self.tree_masuk.column("Kode Barang", width=100, anchor="center")
        self.tree_masuk.column("Nama Barang", width=150)
        self.tree_masuk.column("Jumlah", width=80, anchor="center")
        self.tree_masuk.column("Harga Beli", width=120, anchor="e")
        self.tree_masuk.column("Total", width=150, anchor="e")
        self.tree_masuk.column("Supplier", width=150)
        
        # Configure headings
        for col in columns:
            self.tree_masuk.heading(col, text=col)
        
        # Populate data
        self.populate_data_barang_masuk()
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_masuk.yview)
        self.tree_masuk.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree_masuk.pack(fill=tk.BOTH, expand=True)
    
    def populate_data_barang_masuk(self):
        """Populate data barang masuk ke treeview"""
        for item in self.tree_masuk.get_children():
            self.tree_masuk.delete(item)
        
        for i, item in enumerate(self.data_barang_masuk, 1):
            self.tree_masuk.insert("", "end", values=(
                i, 
                item["tanggal"], 
                item["kode_transaksi"], 
                item["kode_barang"], 
                item["nama"], 
                item["jumlah"], 
                f"Rp {item['harga_beli']:,.0f}", 
                f"Rp {item['total']:,.0f}", 
                item["supplier"]
            ))
    
    def add_barang_masuk(self):
        """Dialog tambah barang masuk"""
        if not self.data_barang:
            messagebox.showwarning("Peringatan", "Tidak ada data barang. Tambah barang terlebih dahulu!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Tambah Barang Masuk")
        dialog.geometry("500x500")
        dialog.configure(bg="#F2E7DD")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="TAMBAH BARANG MASUK", font=("Arial", 16, "bold"), 
                bg="#F2E7DD", fg="#292421").pack(pady=20)
        
        form_frame = tk.Frame(dialog, bg="#F2E7DD")
        form_frame.pack(padx=30, pady=10, fill=tk.BOTH, expand=True)
        
        # Fields
        entries = {}
        
        # Tanggal
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Tanggal:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        tanggal_entry = tk.Entry(row, font=("Arial", 10), bg="#F2E7DD")
        tanggal_entry.insert(0, datetime.now().strftime("%d/%m/%Y"))
        tanggal_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Tanggal"] = tanggal_entry
        
        # Kode Transaksi
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Kode Transaksi:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        kode_trans_entry = tk.Entry(row, font=("Arial", 10), bg="#F2E7DD")
        last_num = len(self.data_barang_masuk) + 1
        kode_trans_entry.insert(0, f"BM-{last_num:03d}")
        kode_trans_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Kode Transaksi"] = kode_trans_entry
        
        # Barang
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Pilih Barang:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        
        barang_combo = ttk.Combobox(row, values=[f"{item['kode']} - {item['nama']}" for item in self.data_barang], 
                                   font=("Arial", 10), state="readonly")
        barang_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Barang"] = barang_combo
        
        # Jumlah
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Jumlah:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        jumlah_entry = tk.Entry(row, font=("Arial", 10), bg="#F2E7DD")
        jumlah_entry.insert(0, "0")
        jumlah_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Jumlah"] = jumlah_entry
        
        # Harga Beli
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Harga Beli:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        harga_entry = tk.Entry(row, font=("Arial", 10), bg="#F2E7DD")
        harga_entry.insert(0, "0")
        harga_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Harga Beli"] = harga_entry
        
        # Supplier
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Supplier:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        supplier_entry = tk.Entry(row, font=("Arial", 10), bg="#F2E7DD")
        supplier_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Supplier"] = supplier_entry
        
        # Auto-fill harga ketika barang dipilih
        def on_barang_select(event):
            selected = barang_combo.get()
            if selected:
                kode = selected.split(" - ")[0]
                barang = next((item for item in self.data_barang if item["kode"] == kode), None)
                if barang:
                    harga_entry.delete(0, tk.END)
                    harga_entry.insert(0, str(barang["harga_beli"]))
        
        barang_combo.bind('<<ComboboxSelected>>', on_barang_select)
        
        button_frame = tk.Frame(dialog, bg="#F2E7DD")
        button_frame.pack(pady=20)
        
        def save():
            try:
                # Validasi
                if not barang_combo.get():
                    messagebox.showerror("Error", "Pilih barang terlebih dahulu!")
                    return
                
                selected_barang = barang_combo.get()
                kode_barang = selected_barang.split(" - ")[0]
                nama_barang = selected_barang.split(" - ")[1]
                
                jumlah = int(entries["Jumlah"].get() or 0)
                if jumlah <= 0:
                    messagebox.showerror("Error", "Jumlah harus lebih dari 0!")
                    return
                
                harga_beli = float(entries["Harga Beli"].get().replace(".", "").replace(",", "") or 0)
                if harga_beli <= 0:
                    messagebox.showerror("Error", "Harga beli harus lebih dari 0!")
                    return
                
                total = jumlah * harga_beli
                
                # Buat data baru
                new_item = {
                    "tanggal": entries["Tanggal"].get(),
                    "kode_transaksi": entries["Kode Transaksi"].get(),
                    "kode_barang": kode_barang,
                    "nama": nama_barang,
                    "jumlah": jumlah,
                    "harga_beli": harga_beli,
                    "total": total,
                    "supplier": entries["Supplier"].get()
                }
                
                # Update stok barang
                barang = next((item for item in self.data_barang if item["kode"] == kode_barang), None)
                if barang:
                    new_stok = barang["stok"] + jumlah
                    if self.update_barang_stok(kode_barang, new_stok):
                        barang["stok"] = new_stok
                
                # Simpan ke database
                if self.save_barang_masuk(new_item):
                    messagebox.showinfo("Sukses", "Barang masuk berhasil ditambahkan!")
                    dialog.destroy()
                    self.auto_save()
                    self.show_data_barang_masuk()
                else:
                    messagebox.showerror("Error", "Gagal menyimpan barang masuk!")
                    
            except ValueError as e:
                messagebox.showerror("Error", "Input tidak valid! Pastikan angka diisi dengan benar.")
            except Exception as e:
                messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")
        
        tk.Button(button_frame, text="💾 Simpan", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), width=12, command=save).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="❌ Batal", bg="#A75F37", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), width=12, command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def delete_barang_masuk(self):
        """Hapus data barang masuk terpilih"""
        selected = self.tree_masuk.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih data yang akan dihapus!")
            return
        
        item_values = self.tree_masuk.item(selected[0])['values']
        kode_trans = item_values[2]
        
        if messagebox.askyesno("Konfirmasi", f"Hapus transaksi {kode_trans}?"):
            # Dapatkan data yang akan dihapus
            item_to_delete = next((item for item in self.data_barang_masuk 
                                  if item["kode_transaksi"] == kode_trans), None)
            
            if item_to_delete:
                # Kembalikan stok barang
                barang = next((item for item in self.data_barang 
                             if item["kode"] == item_to_delete["kode_barang"]), None)
                if barang:
                    new_stok = barang["stok"] - item_to_delete["jumlah"]
                    if self.update_barang_stok(item_to_delete["kode_barang"], new_stok):
                        barang["stok"] = new_stok
                
                # Hapus dari database
                if self.delete_barang_masuk(kode_trans):
                    messagebox.showinfo("Sukses", "Data berhasil dihapus!")
                    self.auto_save()
                    self.show_data_barang_masuk()
                else:
                    messagebox.showerror("Error", "Gagal menghapus data!")
    
    def show_data_barang_keluar(self):
        """Tampilkan halaman data barang keluar"""
        # Header
        header_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        header_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(header_frame, text="DATA BARANG KELUAR", font=("Arial", 24, "bold"), 
                bg="#F2E7DD", fg="#292421").pack()
        
        # Toolbar
        toolbar = tk.Frame(self.content_area, bg="#F2E7DD")
        toolbar.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(toolbar, text="➕ Tambah Barang Keluar", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), command=self.add_barang_keluar).pack(side=tk.LEFT, padx=5)
        tk.Button(toolbar, text="🗑️ Hapus Data", bg="#292421", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), command=self.delete_barang_keluar).pack(side=tk.LEFT, padx=5)
        tk.Button(toolbar, text="🖨 Cetak Laporan", bg="#CABE82", fg="#292421", 
                 font=("Arial", 10, "bold"), command=lambda: self.print_report_pdf("Data Barang Keluar")).pack(side=tk.LEFT, padx=5)
        
        # Table frame
        table_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Create treeview
        columns = ("No", "Tanggal", "Kode Transaksi", "Kode Barang", "Nama Barang", "Jumlah", "Harga Jual", "Total", "Alamat Customer")
        self.tree_keluar = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Configure columns
        self.tree_keluar.column("No", width=50, anchor="center")
        self.tree_keluar.column("Tanggal", width=100, anchor="center")
        self.tree_keluar.column("Kode Transaksi", width=120, anchor="center")
        self.tree_keluar.column("Kode Barang", width=100, anchor="center")
        self.tree_keluar.column("Nama Barang", width=150)
        self.tree_keluar.column("Jumlah", width=80, anchor="center")
        self.tree_keluar.column("Harga Jual", width=120, anchor="e")
        self.tree_keluar.column("Total", width=150, anchor="e")
        self.tree_keluar.column("Alamat Customer", width=200)
        
        # Configure headings
        for col in columns:
            self.tree_keluar.heading(col, text=col)
        
        # Populate data
        self.populate_data_barang_keluar()
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree_keluar.yview)
        self.tree_keluar.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree_keluar.pack(fill=tk.BOTH, expand=True)
    
    def populate_data_barang_keluar(self):
        """Populate data barang keluar ke treeview"""
        for item in self.tree_keluar.get_children():
            self.tree_keluar.delete(item)
        
        for i, item in enumerate(self.data_barang_keluar, 1):
            self.tree_keluar.insert("", "end", values=(
                i, 
                item["tanggal"], 
                item["kode_transaksi"], 
                item["kode_barang"], 
                item["nama"], 
                item["jumlah"], 
                f"Rp {item['harga_jual']:,.0f}", 
                f"Rp {item['total']:,.0f}", 
                item["alamat_customer"]
            ))
    
    def add_barang_keluar(self):
        """Dialog tambah barang keluar"""
        if not self.data_barang:
            messagebox.showwarning("Peringatan", "Tidak ada data barang. Tambah barang terlebih dahulu!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Tambah Barang Keluar")
        dialog.geometry("500x550")
        dialog.configure(bg="#F2E7DD")
        dialog.transient(self.root)
        dialog.grab_set()
        
        tk.Label(dialog, text="TAMBAH BARANG KELUAR", font=("Arial", 16, "bold"), 
                bg="#F2E7DD", fg="#292421").pack(pady=20)
        
        form_frame = tk.Frame(dialog, bg="#F2E7DD")
        form_frame.pack(padx=30, pady=10, fill=tk.BOTH, expand=True)
        
        # Fields
        entries = {}
        
        # Tanggal
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Tanggal:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        tanggal_entry = tk.Entry(row, font=("Arial", 10), bg="#F2E7DD")
        tanggal_entry.insert(0, datetime.now().strftime("%d/%m/%Y"))
        tanggal_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Tanggal"] = tanggal_entry
        
        # Kode Transaksi
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Kode Transaksi:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        kode_trans_entry = tk.Entry(row, font=("Arial", 10), bg="#F2E7DD")
        last_num = len(self.data_barang_keluar) + 1
        kode_trans_entry.insert(0, f"BK-{last_num:03d}")
        kode_trans_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Kode Transaksi"] = kode_trans_entry
        
        # Barang
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Pilih Barang:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        
        barang_combo = ttk.Combobox(row, values=[f"{item['kode']} - {item['nama']} (Stok: {item['stok']})" for item in self.data_barang], 
                                   font=("Arial", 10), state="readonly")
        barang_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Barang"] = barang_combo
        
        # Jumlah
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Jumlah:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        jumlah_entry = tk.Entry(row, font=("Arial", 10), bg="#F2E7DD")
        jumlah_entry.insert(0, "0")
        jumlah_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Jumlah"] = jumlah_entry
        
        # Harga Jual
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Harga Jual:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        harga_entry = tk.Entry(row, font=("Arial", 10), bg="#F2E7DD")
        harga_entry.insert(0, "0")
        harga_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Harga Jual"] = harga_entry
        
        # Alamat Customer
        row = tk.Frame(form_frame, bg="#F2E7DD")
        row.pack(fill=tk.X, pady=8)
        tk.Label(row, text="Alamat Customer:", bg="#F2E7DD", font=("Arial", 10, "bold"), 
                width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        alamat_text = tk.Text(row, font=("Arial", 10), height=3, bg="#F2E7DD")
        alamat_text.pack(side=tk.LEFT, fill=tk.X, expand=True)
        entries["Alamat"] = alamat_text
        
        # Auto-fill harga ketika barang dipilih
        def on_barang_select(event):
            selected = barang_combo.get()
            if selected:
                kode = selected.split(" - ")[0]
                barang = next((item for item in self.data_barang if item["kode"] == kode), None)
                if barang:
                    harga_entry.delete(0, tk.END)
                    harga_entry.insert(0, str(barang["harga_jual"]))
        
        barang_combo.bind('<<ComboboxSelected>>', on_barang_select)
        
        button_frame = tk.Frame(dialog, bg="#F2E7DD")
        button_frame.pack(pady=20)
        
        def save():
            try:
                # Validasi
                if not barang_combo.get():
                    messagebox.showerror("Error", "Pilih barang terlebih dahulu!")
                    return
                
                selected_barang = barang_combo.get()
                kode_barang = selected_barang.split(" - ")[0]
                nama_barang = selected_barang.split(" - ")[1]
                
                # Cek stok
                barang = next((item for item in self.data_barang if item["kode"] == kode_barang), None)
                if not barang:
                    messagebox.showerror("Error", "Barang tidak ditemukan!")
                    return
                
                jumlah = int(entries["Jumlah"].get() or 0)
                if jumlah <= 0:
                    messagebox.showerror("Error", "Jumlah harus lebih dari 0!")
                    return
                
                if jumlah > barang["stok"]:
                    messagebox.showerror("Error", f"Stok tidak cukup! Stok tersedia: {barang['stok']}")
                    return
                
                harga_jual = float(entries["Harga Jual"].get().replace(".", "").replace(",", "") or 0)
                if harga_jual <= 0:
                    messagebox.showerror("Error", "Harga jual harus lebih dari 0!")
                    return
                
                total = jumlah * harga_jual
                alamat = entries["Alamat"].get("1.0", "end-1c").strip()
                
                if not alamat:
                    messagebox.showerror("Error", "Alamat customer harus diisi!")
                    return
                
                # Buat data baru
                new_item = {
                    "tanggal": entries["Tanggal"].get(),
                    "kode_transaksi": entries["Kode Transaksi"].get(),
                    "kode_barang": kode_barang,
                    "nama": nama_barang,
                    "jumlah": jumlah,
                    "harga_jual": harga_jual,
                    "total": total,
                    "alamat_customer": alamat
                }
                
                # Update stok barang
                new_stok = barang["stok"] - jumlah
                if self.update_barang_stok(kode_barang, new_stok):
                    barang["stok"] = new_stok
                
                # Simpan ke database
                if self.save_barang_keluar(new_item):
                    messagebox.showinfo("Sukses", "Barang keluar berhasil ditambahkan!")
                    dialog.destroy()
                    self.auto_save()
                    self.show_data_barang_keluar()
                else:
                    messagebox.showerror("Error", "Gagal menyimpan barang keluar!")
                    
            except ValueError as e:
                messagebox.showerror("Error", "Input tidak valid! Pastikan angka diisi dengan benar.")
            except Exception as e:
                messagebox.showerror("Error", f"Terjadi kesalahan: {str(e)}")
        
        tk.Button(button_frame, text="💾 Simpan", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), width=12, command=save).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="❌ Batal", bg="#A75F37", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), width=12, command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def delete_barang_keluar(self):
        """Hapus data barang keluar terpilih"""
        selected = self.tree_keluar.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih data yang akan dihapus!")
            return
        
        item_values = self.tree_keluar.item(selected[0])['values']
        kode_trans = item_values[2]
        
        if messagebox.askyesno("Konfirmasi", f"Hapus transaksi {kode_trans}?"):
            # Dapatkan data yang akan dihapus
            item_to_delete = next((item for item in self.data_barang_keluar 
                                  if item["kode_transaksi"] == kode_trans), None)
            
            if item_to_delete:
                # Kembalikan stok barang
                barang = next((item for item in self.data_barang 
                             if item["kode"] == item_to_delete["kode_barang"]), None)
                if barang:
                    new_stok = barang["stok"] + item_to_delete["jumlah"]
                    if self.update_barang_stok(item_to_delete["kode_barang"], new_stok):
                        barang["stok"] = new_stok
                
                # Hapus dari database
                if self.delete_barang_keluar(kode_trans):
                    messagebox.showinfo("Sukses", "Data berhasil dihapus!")
                    self.auto_save()
                    self.show_data_barang_keluar()
                else:
                    messagebox.showerror("Error", "Gagal menghapus data!")
    
    def show_data_transaksi(self):
        """Tampilkan halaman data transaksi"""
        self.generate_transaksi_from_data()
        
        # Header
        header_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        header_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(header_frame, text="DATA TRANSAKSI", font=("Arial", 24, "bold"), 
                bg="#F2E7DD", fg="#292421").pack()
        
        # Toolbar
        toolbar = tk.Frame(self.content_area, bg="#F2E7DD")
        toolbar.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(toolbar, text="🖨 Cetak Laporan", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), command=lambda: self.print_report_pdf("Data Transaksi")).pack(side=tk.LEFT, padx=5)
        
        # Table frame
        table_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Create treeview
        columns = ("No", "Tanggal", "No. Transaksi", "Jenis", "Total", "Keterangan", "Pihak Terkait")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Configure columns
        tree.column("No", width=50, anchor="center")
        tree.column("Tanggal", width=100, anchor="center")
        tree.column("No. Transaksi", width=120, anchor="center")
        tree.column("Jenis", width=100, anchor="center")
        tree.column("Total", width=150, anchor="e")
        tree.column("Keterangan", width=200)
        tree.column("Pihak Terkait", width=200)
        
        # Configure headings
        for col in columns:
            tree.heading(col, text=col)
        
        # Populate data
        for item in self.data_transaksi:
            tree.insert("", "end", values=(
                item["no"], 
                item["tanggal"], 
                item["no_transaksi"], 
                item["jenis"], 
                f"Rp {item['total']:,.0f}", 
                item["keterangan"], 
                item["pihak"]
            ))
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Summary
        summary_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        summary_frame.pack(fill=tk.X, padx=20, pady=10)
        
        total_pemasukan, total_pengeluaran, saldo = self.calculate_totals()
        
        # Card Pemasukan
        pemasukan_frame = tk.Frame(summary_frame, bg="#D5F4E6", relief=tk.SOLID, bd=2)
        pemasukan_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        tk.Label(pemasukan_frame, text="Total Pemasukan", bg="#D5F4E6", 
                font=("Arial", 12, "bold"), fg="#292421").pack(pady=10)
        tk.Label(pemasukan_frame, text=f"Rp {total_pemasukan:,.0f}", bg="#D5F4E6", 
                font=("Arial", 16, "bold"), fg="#7A958F").pack(pady=10)
        
        # Card Pengeluaran
        pengeluaran_frame = tk.Frame(summary_frame, bg="#FCE4EC", relief=tk.SOLID, bd=2)
        pengeluaran_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        tk.Label(pengeluaran_frame, text="Total Pengeluaran", bg="#FCE4EC", 
                font=("Arial", 12, "bold"), fg="#292421").pack(pady=10)
        tk.Label(pengeluaran_frame, text=f"Rp {total_pengeluaran:,.0f}", bg="#FCE4EC", 
                font=("Arial", 16, "bold"), fg="#A75F37").pack(pady=10)
        
        # Card Saldo
        saldo_frame = tk.Frame(summary_frame, bg="#E3F2FD", relief=tk.SOLID, bd=2)
        saldo_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        tk.Label(saldo_frame, text="Saldo", bg="#E3F2FD", 
                font=("Arial", 12, "bold"), fg="#292421").pack(pady=10)
        saldo_color = "#7A958F" if saldo >= 0 else "#A75F37"
        tk.Label(saldo_frame, text=f"Rp {saldo:,.0f}", bg="#E3F2FD", 
                font=("Arial", 16, "bold"), fg=saldo_color).pack(pady=10)
    
    def show_rekap_keuangan(self):
        """Tampilkan halaman rekap keuangan"""
        self.generate_rekap_detail()
        total_pemasukan, total_pengeluaran, saldo = self.calculate_totals()
        
        # Header
        header_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        header_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(header_frame, text="REKAP KEUANGAN", font=("Arial", 24, "bold"), 
                bg="#F2E7DD", fg="#292421").pack()
        
        # Toolbar
        toolbar = tk.Frame(self.content_area, bg="#F2E7DD")
        toolbar.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(toolbar, text="🖨 Cetak Laporan", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), command=lambda: self.print_report_pdf("Rekap Keuangan")).pack(side=tk.LEFT, padx=5)
        
        # Summary cards
        summary_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        summary_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Card Pemasukan
        pemasukan_frame = tk.Frame(summary_frame, bg="#D5F4E6", relief=tk.SOLID, bd=3)
        pemasukan_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        tk.Label(pemasukan_frame, text="💰", bg="#D5F4E6", font=("Arial", 30)).pack(pady=15)
        tk.Label(pemasukan_frame, text="Total Pemasukan", bg="#D5F4E6", 
                font=("Arial", 14, "bold"), fg="#292421").pack(pady=5)
        tk.Label(pemasukan_frame, text=f"Rp {total_pemasukan:,.0f}", bg="#D5F4E6", 
                font=("Arial", 18, "bold"), fg="#7A958F").pack(pady=10)
        
        # Card Pengeluaran
        pengeluaran_frame = tk.Frame(summary_frame, bg="#FCE4EC", relief=tk.SOLID, bd=3)
        pengeluaran_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        tk.Label(pengeluaran_frame, text="💸", bg="#FCE4EC", font=("Arial", 30)).pack(pady=15)
        tk.Label(pengeluaran_frame, text="Total Pengeluaran", bg="#FCE4EC", 
                font=("Arial", 14, "bold"), fg="#292421").pack(pady=5)
        tk.Label(pengeluaran_frame, text=f"Rp {total_pengeluaran:,.0f}", bg="#FCE4EC", 
                font=("Arial", 18, "bold"), fg="#A75F37").pack(pady=10)
        
        # Card Saldo
        saldo_frame = tk.Frame(summary_frame, bg="#E3F2FD", relief=tk.SOLID, bd=3)
        saldo_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        tk.Label(saldo_frame, text="💵", bg="#E3F2FD", font=("Arial", 30)).pack(pady=15)
        tk.Label(saldo_frame, text="Saldo", bg="#E3F2FD", 
                font=("Arial", 14, "bold"), fg="#292421").pack(pady=5)
        saldo_color = "#7A958F" if saldo >= 0 else "#A75F37"
        tk.Label(saldo_frame, text=f"Rp {saldo:,.0f}", bg="#E3F2FD", 
                font=("Arial", 18, "bold"), fg=saldo_color).pack(pady=10)
        
        # Table frame
        table_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Create treeview
        columns = ("No", "Tanggal", "Keterangan", "Tipe", "Jumlah")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        
        # Configure columns
        tree.column("No", width=50, anchor="center")
        tree.column("Tanggal", width=100, anchor="center")
        tree.column("Keterangan", width=300)
        tree.column("Tipe", width=100, anchor="center")
        tree.column("Jumlah", width=150, anchor="e")
        
        # Configure headings
        for col in columns:
            tree.heading(col, text=col)
        
        # Populate data
        for item in self.rekap_detail:
            tipe_color = "green" if item["tipe"] == "Pemasukan" else "red"
            tree.insert("", "end", values=(
                item["no"], 
                item["tanggal"], 
                item["keterangan"], 
                item["tipe"], 
                f"Rp {item['jumlah']:,.0f}"
            ), tags=(tipe_color,))
        
        # Configure tags
        tree.tag_configure("green", foreground="green")
        tree.tag_configure("red", foreground="red")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(fill=tk.BOTH, expand=True)
    
    def show_grafik_keuangan(self):
        """Tampilkan halaman grafik keuangan"""
        total_pemasukan, total_pengeluaran, saldo = self.calculate_totals()
        
        # Header
        header_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        header_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(header_frame, text="GRAFIK KEUANGAN", font=("Arial", 24, "bold"), 
                bg="#F2E7DD", fg="#292421").pack()
        
        # Toolbar
        toolbar = tk.Frame(self.content_area, bg="#F2E7DD")
        toolbar.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Button(toolbar, text="🖨 Cetak Laporan", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), command=lambda: self.print_report_pdf("Grafik Keuangan")).pack(side=tk.LEFT, padx=5)
        
        # Chart area
        chart_frame = tk.Frame(self.content_area, bg="#F2E7DD", relief=tk.SOLID, bd=2)
        chart_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(chart_frame, text="GRAFIK KEUANGAN PT. MOSSDOOM INDONESIA", 
                bg="#F2E7DD", font=("Arial", 16, "bold"), fg="#292421").pack(pady=20)
        
        # Bars container
        bars_frame = tk.Frame(chart_frame, bg="#F2E7DD")
        bars_frame.pack(pady=30, fill=tk.BOTH, expand=True)
        
        # Calculate bar heights
        max_val = max(total_pemasukan, total_pengeluaran, abs(saldo)) 
        if max_val == 0:
            max_val = 1  # Avoid division by zero
            
        max_height = 300
        height_pemasukan = int((total_pemasukan / max_val) * max_height) if max_val > 0 else 0
        height_pengeluaran = int((total_pengeluaran / max_val) * max_height) if max_val > 0 else 0
        height_saldo = int((abs(saldo) / max_val) * max_height) if max_val > 0 else 0
        
        # Data for bars
        data = [
            ("Pemasukan\nPenjualan", f"Rp {total_pemasukan:,.0f}", "#7A958F", height_pemasukan),
            ("Pengeluaran\nPembelian", f"Rp {total_pengeluaran:,.0f}", "#A75F37", height_pengeluaran),
            ("Saldo\nHasil Akhir", f"Rp {saldo:,.0f}", "#CABE82", height_saldo)
        ]
        
        # Create bars
        for label, value, color, height in data:
            bar_container = tk.Frame(bars_frame, bg="#F2E7DD")
            bar_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=50)
            
            # Bar
            if height > 0:
                bar_bg = tk.Frame(bar_container, bg=color, height=height, width=120)
                bar_bg.pack(side=tk.BOTTOM, pady=10)
                bar_bg.pack_propagate(False)
            else:
                # Show minimal bar for zero values
                bar_bg = tk.Frame(bar_container, bg="#D9B99F", height=50, width=120)
                bar_bg.pack(side=tk.BOTTOM, pady=10)
                bar_bg.pack_propagate(False)
            
            # Value label
            tk.Label(bar_container, text=value, bg="#F2E7DD", 
                    font=("Arial", 11, "bold"), fg=color).pack(pady=5)
            
            # Bar label
            tk.Label(bar_container, text=label, bg="#F2E7DD", 
                    font=("Arial", 10, "bold"), fg="#292421").pack(pady=5)
    
    def show_edit_profil(self):
        """Tampilkan halaman edit profil"""
        # Header
        header_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        header_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(header_frame, text="EDIT PROFIL", font=("Arial", 24, "bold"), 
                bg="#F2E7DD", fg="#292421").pack()
        
        # Main content
        main_frame = tk.Frame(self.content_area, bg="#F2E7DD")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=50, pady=20)
        
        # Left side - Photo
        left_frame = tk.Frame(main_frame, bg="#D9B99F", relief=tk.SOLID, bd=2)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10)
        
        self.photo_frame = tk.Frame(left_frame, bg="#CABE82", width=200, height=200)
        self.photo_frame.pack(padx=20, pady=20)
        self.photo_frame.pack_propagate(False)
        
        # Load current photo
        self.load_profile_photo_edit()
        
        tk.Label(left_frame, text="FOTO PROFIL", bg="#D9B99F", 
                font=("Arial", 12, "bold"), fg="#292421").pack(pady=10)
        
        # Photo buttons
        photo_buttons_frame = tk.Frame(left_frame, bg="#D9B99F")
        photo_buttons_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Button(photo_buttons_frame, text="📷 Upload Foto", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 10, "bold"), command=self.upload_photo_real).pack(fill=tk.X, pady=5)
        
        # Rotate buttons
        rotate_frame = tk.Frame(left_frame, bg="#D9B99F")
        rotate_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Button(rotate_frame, text="🔄 Rotasi Kanan", bg="#CABE82", fg="#292421",
                 font=("Arial", 9, "bold"), command=lambda: self.rotate_photo(90)).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        tk.Button(rotate_frame, text="🔄 Rotasi Kiri", bg="#CABE82", fg="#292421",
                 font=("Arial", 9, "bold"), command=lambda: self.rotate_photo(-90)).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=2)
        
        tk.Label(left_frame, text="Format: JPG, PNG\nMax: 5MB", bg="#D9B99F", 
                font=("Arial", 8), fg="#A75F37").pack(pady=10)
        
        # Right side - Form
        right_frame = tk.Frame(main_frame, bg="#F2E7DD")
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20)
        
        # Form fields
        fields = [
            ("Username", self.profile_data.get("Username", "admin")),
            ("Password", self.profile_data.get("Password", "password")),
            ("Nama", self.profile_data.get("Nama", "Administrator")),
            ("Jabatan", self.profile_data.get("Jabatan", "Admin Sistem")),
            ("Tanggal Lahir", self.profile_data.get("Tanggal Lahir", "1990-01-01")),
            ("No Telp", self.profile_data.get("No Telp", "081234567890")),
            ("Email", self.profile_data.get("Email", "admin@mossdoom.com"))
        ]
        
        self.profile_entries = {}
        for i, (label, default) in enumerate(fields):
            row_frame = tk.Frame(right_frame, bg="#F2E7DD")
            row_frame.pack(fill=tk.X, pady=5)
            
            tk.Label(row_frame, text=label, bg="#F2E7DD", 
                    font=("Arial", 10, "bold"), width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
            entry = tk.Entry(row_frame, font=("Arial", 10), width=40, bg="#F2E7DD")
            if label == "Password":
                entry.config(show="*")
            entry.insert(0, default)
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
            self.profile_entries[label] = entry
        
        # Alamat
        alamat_frame = tk.Frame(right_frame, bg="#F2E7DD")
        alamat_frame.pack(fill=tk.X, pady=5)
        tk.Label(alamat_frame, text="Alamat", bg="#F2E7DD", 
                font=("Arial", 10, "bold"), width=15, anchor="w", fg="#292421").pack(side=tk.LEFT)
        alamat_text = tk.Text(alamat_frame, font=("Arial", 10), height=3, width=40, bg="#F2E7DD")
        alamat_text.insert("1.0", self.profile_data.get("Alamat", "Jl. Contoh No. 123, Kota"))
        alamat_text.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.profile_entries["Alamat"] = alamat_text
        
        # Buttons
        button_frame = tk.Frame(right_frame, bg="#F2E7DD")
        button_frame.pack(fill=tk.X, pady=20)
        
        tk.Button(button_frame, text="💾 Simpan Perubahan", bg="#7A958F", fg="#F2E7DD", 
                 font=("Arial", 12, "bold"), command=self.save_profile_real).pack(side=tk.LEFT, 
                 fill=tk.X, expand=True, padx=5, pady=10)
        tk.Button(button_frame, text="❌ Batal", bg="#A75F37", fg="#F2E7DD", 
                 font=("Arial", 12, "bold"), command=lambda: self.change_page("beranda")).pack(side=tk.LEFT, 
                 fill=tk.X, expand=True, padx=5, pady=10)
    
    def load_profile_photo_edit(self):
        """Load foto profil untuk halaman edit"""
        if os.path.exists("profile_photo.png") and PIL_AVAILABLE:
            try:
                img = Image.open("profile_photo.png")
                img = img.resize((180, 180), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                
                # Clear existing widgets
                for widget in self.photo_frame.winfo_children():
                    widget.destroy()
                
                self.photo_label = tk.Label(self.photo_frame, image=photo, bg="#CABE82")
                self.photo_label.image = photo
                self.photo_label.pack(expand=True)
            except Exception as e:
                print(f"Error loading profile photo: {e}")
                for widget in self.photo_frame.winfo_children():
                    widget.destroy()
                tk.Label(self.photo_frame, text="👤", font=("Arial", 60), bg="#CABE82").pack(expand=True)
        else:
            for widget in self.photo_frame.winfo_children():
                widget.destroy()
            tk.Label(self.photo_frame, text="👤", font=("Arial", 60), bg="#CABE82").pack(expand=True)
    
    def rotate_photo(self, angle):
        """Rotasi foto profil"""
        if not PIL_AVAILABLE:
            messagebox.showerror("Error", "Library PIL (Pillow) belum terinstall!")
            return
        
        if not os.path.exists("profile_photo.png"):
            messagebox.showwarning("Peringatan", "Tidak ada foto profil untuk dirotasi!")
            return
        
        try:
            # Buka gambar
            img = Image.open("profile_photo.png")
            
            # Rotasi gambar
            img_rotated = img.rotate(angle, expand=True)
            
            # Simpan gambar yang sudah dirotasi
            img_rotated.save("profile_photo.png")
            
            # Update tampilan
            self.load_profile_photo_edit()
            
            messagebox.showinfo("Sukses", f"Foto berhasil dirotasi {abs(angle)} derajat!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal merotasi foto: {str(e)}")
    
    def upload_photo_real(self):
        """Upload foto profil"""
        if not PIL_AVAILABLE:
            messagebox.showerror("Error", "Library PIL (Pillow) belum terinstall!\n\nJalankan: pip install pillow")
            return
        
        filename = filedialog.askopenfilename(
            title="Pilih Foto Profil",
            filetypes=[("Image files", "*.jpg *.jpeg *.png"), ("All files", "*.*")]
        )
        if filename:
            try:
                img = Image.open(filename)
                img = img.resize((200, 200), Image.Resampling.LANCZOS)
                img.save("profile_photo.png")
                
                # Update display
                self.load_profile_photo_edit()
                
                messagebox.showinfo("Sukses", "Foto berhasil diupload!")
            except Exception as e:
                messagebox.showerror("Error", f"Gagal upload foto: {str(e)}")
    
    def save_profile_real(self):
        """Simpan perubahan profil"""
        profile_data = {}
        for label, entry in self.profile_entries.items():
            if label == "Alamat":
                profile_data[label] = entry.get("1.0", "end-1c")
            else:
                profile_data[label] = entry.get()
        
        try:
            with open("profile_data.json", "w", encoding='utf-8') as f:
                json.dump(profile_data, f, indent=4)
            
            self.profile_data = profile_data
            
            # Update sidebar
            self.user_name_label.config(text=profile_data.get("Nama", "Admin"))
            self.user_jabatan_label.config(text=profile_data.get("Jabatan", "Admin Sistem"))
            
            messagebox.showinfo("Sukses", "Profil berhasil diperbarui!")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menyimpan profil: {str(e)}")
    
    def print_report_pdf(self, report_type):
        """Export laporan ke PDF"""
        if not REPORTLAB_AVAILABLE:
            messagebox.showwarning("Info", "Library reportlab belum terinstall!\n\nUntuk install:\npip install reportlab\n\nSementara ini, laporan akan disimpan sebagai TXT")
            self.print_report_txt(report_type)
            return
        
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                title=f"Simpan Laporan {report_type}"
            )
            
            if not filename:
                return
            
            doc = SimpleDocTemplate(filename, pagesize=A4)
            elements = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], 
                                        fontSize=16, textColor=colors.HexColor('#292421'), 
                                        alignment=1)
            elements.append(Paragraph("PT. MOSSDOOM INDONESIA", title_style))
            elements.append(Paragraph(f"LAPORAN {report_type.upper()}", title_style))
            elements.append(Paragraph(f"Tanggal: {datetime.now().strftime('%d %B %Y %H:%M:%S')}", 
                                     styles['Normal']))
            elements.append(Spacer(1, 0.3*inch))
            
            if report_type == "Data Barang":
                data = [['No', 'Kode', 'Nama', 'Kategori', 'Stok', 'Harga Beli', 'Harga Jual']]
                for i, item in enumerate(self.data_barang, 1):
                    data.append([str(i), item['kode'], item['nama'][:20], 
                               item['kategori'], str(item['stok']), 
                               f"Rp {item['harga_beli']:,.0f}", f"Rp {item['harga_jual']:,.0f}"])
            
            elif report_type == "Data Barang Masuk":
                data = [['No', 'Tanggal', 'Kode', 'Nama', 'Jumlah', 'Total', 'Supplier']]
                for i, item in enumerate(self.data_barang_masuk, 1):
                    data.append([str(i), item['tanggal'], item['kode_barang'], 
                               item['nama'][:15], str(item['jumlah']), 
                               f"Rp {item['total']:,.0f}", item['supplier'][:15]])
            
            elif report_type == "Data Barang Keluar":
                data = [['No', 'Tanggal', 'Kode', 'Nama', 'Jumlah', 'Total']]
                for i, item in enumerate(self.data_barang_keluar, 1):
                    data.append([str(i), item['tanggal'], item['kode_barang'], 
                               item['nama'][:15], str(item['jumlah']), 
                               f"Rp {item['total']:,.0f}"])
            
            elif report_type == "Data Transaksi":
                self.generate_transaksi_from_data()
                data = [['No', 'Tanggal', 'No. Trans', 'Jenis', 'Total']]
                for item in self.data_transaksi:
                    data.append([str(item['no']), item['tanggal'], 
                               item['no_transaksi'], item['jenis'], 
                               f"Rp {item['total']:,.0f}"])
            
            elif report_type == "Rekap Keuangan":
                total_pemasukan, total_pengeluaran, saldo = self.calculate_totals()
                elements.append(Paragraph(f"Total Pemasukan: Rp {total_pemasukan:,.0f}", styles['Heading3']))
                elements.append(Paragraph(f"Total Pengeluaran: Rp {total_pengeluaran:,.0f}", styles['Heading3']))
                elements.append(Paragraph(f"Saldo: Rp {saldo:,.0f}", styles['Heading2']))
                elements.append(Spacer(1, 0.3*inch))
                
                self.generate_rekap_detail()
                data = [['No', 'Tanggal', 'Keterangan', 'Tipe', 'Jumlah']]
                for item in self.rekap_detail[:20]:
                    data.append([str(item['no']), item['tanggal'], 
                               item['keterangan'][:25], item['tipe'], 
                               f"Rp {item['jumlah']:,.0f}"])
            
            elif report_type == "Grafik Keuangan":
                total_pemasukan, total_pengeluaran, saldo = self.calculate_totals()
                elements.append(Paragraph("RINGKASAN KEUANGAN", styles['Heading2']))
                elements.append(Paragraph(f"Pemasukan: Rp {total_pemasukan:,.0f}", styles['Normal']))
                elements.append(Paragraph(f"Pengeluaran: Rp {total_pengeluaran:,.0f}", styles['Normal']))
                elements.append(Paragraph(f"Saldo: Rp {saldo:,.0f}", styles['Heading3']))
                data = None
            
            if data:
                table = Table(data)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                ]))
                elements.append(table)
            
            doc.build(elements)
            messagebox.showinfo("Sukses", f"Laporan PDF berhasil disimpan!\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal membuat PDF: {str(e)}")
    
    def print_report_txt(self, report_type):
        """Fallback: Export ke TXT jika PDF tidak tersedia"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title=f"Simpan Laporan {report_type}"
            )
            
            if not filename:
                return
            
            with open(filename, "w", encoding="utf-8") as f:
                f.write("="*80 + "\n")
                f.write("PT. MOSSDOOM INDONESIA\n")
                f.write(f"LAPORAN {report_type.upper()}\n")
                f.write(f"Tanggal: {datetime.now().strftime('%d %B %Y %H:%M:%S')}\n")
                f.write("="*80 + "\n\n")
                
                if report_type == "Data Barang":
                    for i, item in enumerate(self.data_barang, 1):
                        f.write(f"{i}. {item['kode']} - {item['nama']} | Stok: {item['stok']} | Harga Beli: Rp {item['harga_beli']:,.0f} | Harga Jual: Rp {item['harga_jual']:,.0f}\n")
                
                elif report_type == "Rekap Keuangan":
                    total_pemasukan, total_pengeluaran, saldo = self.calculate_totals()
                    f.write(f"Total Pemasukan: Rp {total_pemasukan:,.0f}\n")
                    f.write(f"Total Pengeluaran: Rp {total_pengeluaran:,.0f}\n")
                    f.write(f"Saldo: Rp {saldo:,.0f}\n\n")
                
                f.write("\n" + "="*80 + "\n")
            
            messagebox.showinfo("Sukses", f"Laporan TXT berhasil disimpan!\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal menyimpan: {str(e)}")
    
    def __del__(self):
        """Close database connection when object is destroyed"""
        if hasattr(self, 'db'):
            self.db.close()


def main():
    """Main function"""
    root = tk.Tk()
    app = InventorySystem(root)
    root.mainloop()


if __name__ == "__main__":
    main()