import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import mysql.connector
from mysql.connector import Error
import datetime
import shutil
import os
import sys
from PIL import Image, ImageTk, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
import tempfile
import subprocess
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np

class FinancialApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Keuangan CV Victory Abadi Brothers")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f5f5f5')
        
        # Konfigurasi database MySQL
        self.db_config = {
            'host': 'localhost',
            'user': 'root',
            'password': '',
            'database': 'victory_finance'
        }
        
        # Buat folder untuk menyimpan gambar jika belum ada
        self.image_dir = "product_images"
        if not os.path.exists(self.image_dir):
            os.makedirs(self.image_dir)
        
        # Inisialisasi database
        self.init_database()
        
        # Frame untuk login
        self.login_frame = None
        # Frame untuk aplikasi utama
        self.main_frame = None
        
        # Tampilkan login terlebih dahulu
        self.show_login()
    
    def get_connection(self):
        """Membuat koneksi ke database MySQL"""
        try:
            connection = mysql.connector.connect(**self.db_config)
            return connection
        except Error as e:
            messagebox.showerror("Database Error", f"Error connecting to MySQL: {e}")
            return None
    
    def init_database(self):
        """Inisialisasi database dan tabel-tabel yang diperlukan"""
        try:
            # Buat database jika belum ada
            connection = mysql.connector.connect(
                host=self.db_config['host'],
                user=self.db_config['user'],
                password=self.db_config['password']
            )
            cursor = connection.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.db_config['database']}")
            connection.commit()
            cursor.close()
            connection.close()
            
            # Sekarang konek ke database yang sudah ada
            connection = self.get_connection()
            if connection is None:
                return
            
            cursor = connection.cursor()
            
            # Tabel users
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(25) UNIQUE NOT NULL,
                    password VARCHAR(25) NOT NULL,
                    nama VARCHAR(25) NOT NULL,
                    tempat_lahir VARCHAR(25),
                    tanggal_lahir VARCHAR(25),
                    jenis_kelamin VARCHAR(25),
                    jabatan VARCHAR(25),
                    no_telp VARCHAR(25),
                    level VARCHAR(25) DEFAULT 'user'
                )
            ''')
            
            # Tabel barang dengan kolom gambar
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS barang (
                    kode_barang VARCHAR(25) PRIMARY KEY,
                    nama_barang VARCHAR(25) NOT NULL,
                    harga INT NOT NULL,
                    stok INT DEFAULT 0,
                    keterangan TEXT,
                    gambar_path TEXT
                )
            ''')
            
            # Tabel supplier
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS supplier (
                    id_supplier VARCHAR(25) PRIMARY KEY,
                    nama_supplier VARCHAR(25) NOT NULL,
                    kontak VARCHAR(25),
                    alamat TEXT,
                    keterangan TEXT
                )
            ''')
            
            # Tabel customer
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS customer (
                    id_customer VARCHAR(25) PRIMARY KEY,
                    nama_customer VARCHAR(25) NOT NULL,
                    kontak VARCHAR(25),
                    alamat TEXT,
                    keterangan TEXT
                )
            ''')
            
            # Tabel transaksi
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transaksi (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    tanggal VARCHAR(25) NOT NULL,
                    jenis VARCHAR(25) NOT NULL,
                    kategori VARCHAR(25),
                    nominal INT NOT NULL,
                    keterangan TEXT
                )
            ''')
            
            # Tabel pengaturan
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS pengaturan (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    nama_cv VARCHAR(25),
                    alamat TEXT,
                    telepon VARCHAR(25),
                    email VARCHAR(25)
                )
            ''')
            
            # Insert admin user jika belum ada
            cursor.execute("SELECT * FROM users WHERE username='admin'")
            if not cursor.fetchone():
                cursor.execute(
                    "INSERT INTO users (username, password, nama, level) VALUES (%s, %s, %s, %s)",
                    ('admin', 'admin123', 'Administrator', 'admin')
                )
            
            # Insert owner user jika belum ada
            cursor.execute("SELECT * FROM users WHERE username='owner'")
            if not cursor.fetchone():
                cursor.execute(
                    "INSERT INTO users (username, password, nama, level) VALUES (%s, %s, %s, %s)",
                    ('owner', 'owner123', 'Pemilik Perusahaan', 'owner')
                )
            
            # Insert data barang default jika belum ada
            cursor.execute("SELECT COUNT(*) FROM barang")
            if cursor.fetchone()[0] == 0:
                self.import_barang_data(cursor)
            
            # Insert data pengaturan default
            cursor.execute("SELECT COUNT(*) FROM pengaturan")
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    "INSERT INTO pengaturan (nama_cv, alamat, telepon, email) VALUES (%s, %s, %s, %s)",
                    ('CV Victory Abadi Brothers', 'Jl. Merdeka No. 10, Surabaya', '087776056107', 'victorybrothers@gmail.com')
                )
            
            connection.commit()
            cursor.close()
            connection.close()
            
        except Error as e:
            messagebox.showerror("Database Error", f"Error initializing database: {e}")
    
    def import_barang_data(self, cursor):
        """Import data barang default dengan gambar"""
        try:
            # Data barang default - tanpa gambar karena gambar default tidak ada
            barang_data = [
                ('EL001', 'Camera Dome Hikvision DS2CE76H0T-ITPF 5MP', 420000, 10, 'Camera keamanan 5MP dengan teknologi canggih', None),
                ('EL002', 'Blender Sharp EM-120-WH', 504000, 15, 'Blender rumah tangga dengan motor kuat', None),
                ('EL003', 'Water Dispenser Sharp SW-DT40N-BL', 492000, 8, 'Dispenser air panas dan dingin', None),
                ('EL004', 'Hand Mixer Miyako HM-620', 360000, 20, 'Mixer tangan dengan 5 speed', None),
                ('EL005', 'Headset Gaming Cyborg CHG66', 300000, 25, 'Headset gaming dengan surround sound', None),
                ('EL006', 'EZVIZ Smart Bulb L1-COLOR', 210000, 30, 'Lampu smart RGB yang dapat dikontrol via app', None),
                ('EL007', 'Laptop ASUS A516JAO-VIPSO21', 9600000, 5, 'Laptop ASUS 14" dengan processor AMD', None),
                ('EL008', 'Mesin Laminating Hot & Cold A4', 330000, 12, 'Mesin laminating untuk dokumen A4', None),
                ('EL009', 'Blueprint Thermal Printer + Paper Roll', 1020000, 7, 'Printer thermal untuk label dan struk', None),
                ('EL010', 'Webcam Alvarus 1080P', 210000, 18, 'Webcam HD 1080P dengan microphone', None)
            ]
            
            for data in barang_data:
                cursor.execute(
                    "INSERT INTO barang (kode_barang, nama_barang, harga, stok, keterangan, gambar_path) VALUES (%s, %s, %s, %s, %s, %s)",
                    data
                )
                print(f"Barang berhasil ditambahkan: {data[1]}")
                
        except Exception as e:
            print(f"Error importing barang data: {e}")

    def show_login(self):
        """Menampilkan form login dengan desain modern"""
        if self.main_frame:
            self.main_frame.destroy()
        
        # Frame utama login dengan background yang bagus
        self.login_frame = tk.Frame(self.root, bg='#2c3e50')
        self.login_frame.pack(fill=tk.BOTH, expand=True)
        
        # Container utama untuk form login
        login_container = tk.Frame(self.login_frame, bg='white', relief='flat', bd=0)
        login_container.place(relx=0.5, rely=0.5, anchor='center', width=400, height=500)
        
        # Logo atau judul aplikasi
        logo_frame = tk.Frame(login_container, bg='white')
        logo_frame.pack(pady=(30, 20))
        
        # Icon elektronik kecil
        electronic_icon = "🔌⚡🔋"
        icon_label = tk.Label(logo_frame, text=electronic_icon, font=('Arial', 24), 
                             bg='white', fg='#3498db')
        icon_label.pack()
        
        # Judul aplikasi dengan gaya modern
        title_label = tk.Label(logo_frame, text="V-TECH", font=('Arial', 28, 'bold'), 
                              bg='white', fg='#2c3e50')
        title_label.pack()
        
        subtitle_label = tk.Label(logo_frame, text="Management System", 
                                 font=('Arial', 12), bg='white', fg='#7f8c8d')
        subtitle_label.pack(pady=(5, 0))
        
        # Form input
        form_frame = tk.Frame(login_container, bg='white')
        form_frame.pack(fill=tk.BOTH, padx=40, pady=20)
        
        # Username/Email field
        tk.Label(form_frame, text="Username atau Email", font=('Arial', 10), 
                bg='white', fg='#2c3e50', anchor='w').pack(fill=tk.X, pady=(10, 5))
        
        self.username_entry = tk.Entry(form_frame, font=('Arial', 12), 
                                      relief='solid', bd=1, bg='#ecf0f1')
        self.username_entry.pack(fill=tk.X, pady=(0, 15), ipady=8)
        self.username_entry.bind('<FocusIn>', lambda e: self.on_entry_focus_in(e, self.username_entry))
        self.username_entry.bind('<FocusOut>', lambda e: self.on_entry_focus_out(e, self.username_entry))
        
        # Password field
        password_frame = tk.Frame(form_frame, bg='white')
        password_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(password_frame, text="Password", font=('Arial', 10), 
                bg='white', fg='#2c3e50', anchor='w').pack(fill=tk.X, pady=(0, 5))
        
        self.password_frame = tk.Frame(password_frame, bg='#ecf0f1', relief='solid', bd=1)
        self.password_frame.pack(fill=tk.X)
        
        self.password_entry = tk.Entry(self.password_frame, font=('Arial', 12), 
                                      show='•', relief='flat', bd=0, bg='#ecf0f1')
        self.password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=8, padx=(10, 0))
        
        # Tombol tampilkan/sembunyikan password
        self.show_pass_btn = tk.Button(self.password_frame, text="👁", font=('Arial', 10),
                                      bg='#ecf0f1', fg='#2c3e50', relief='flat', bd=0,
                                      command=self.toggle_password_visibility)
        self.show_pass_btn.pack(side=tk.RIGHT, padx=10)
        
        self.password_entry.bind('<FocusIn>', lambda e: self.on_entry_focus_in(e, self.password_frame))
        self.password_entry.bind('<FocusOut>', lambda e: self.on_entry_focus_out(e, self.password_frame))
        
        # Checkbox remember me
        remember_frame = tk.Frame(form_frame, bg='white')
        remember_frame.pack(fill=tk.X, pady=(5, 15))
        
        self.remember_var = tk.BooleanVar()
        remember_check = tk.Checkbutton(remember_frame, text="Ingat saya", 
                                      variable=self.remember_var, bg='white',
                                      font=('Arial', 10), fg='#2c3e50')
        remember_check.pack(side=tk.LEFT)
        
        # Lupa password link
        forgot_link = tk.Label(remember_frame, text="Lupa password?", 
                             font=('Arial', 10, 'underline'), bg='white', 
                             fg='#3498db', cursor='hand2')
        forgot_link.pack(side=tk.RIGHT)
        forgot_link.bind('<Button-1>', lambda e: self.show_forgot_password())
        
        # Login button
        self.login_btn = tk.Button(form_frame, text="Masuk", font=('Arial', 12, 'bold'), 
                             bg='#3498db', fg='white', relief='flat',
                             width=20, height=2, command=self.do_login)
        self.login_btn.pack(fill=tk.X, pady=(10, 20))
        
        # Atau divider
        divider_frame = tk.Frame(form_frame, bg='white')
        divider_frame.pack(fill=tk.X, pady=10)
        
        tk.Frame(divider_frame, bg='#bdc3c7', height=1).pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(divider_frame, text="ATAU", font=('Arial', 10), 
                bg='white', fg='#7f8c8d').pack(side=tk.LEFT, padx=10)
        tk.Frame(divider_frame, bg='#bdc3c7', height=1).pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Login dengan Facebook (opsional)
        fb_login = tk.Button(form_frame, text="Masuk dengan Facebook", 
                           font=('Arial', 11, 'bold'), bg='#2980b9', fg='white',
                           relief='flat', command=self.facebook_login)
        fb_login.pack(fill=tk.X, pady=(10, 0))
        
        # Daftar akun baru
        register_frame = tk.Frame(form_frame, bg='white')
        register_frame.pack(fill=tk.X, pady=20)
        
        tk.Label(register_frame, text="Tidak punya akun?", font=('Arial', 10), 
                bg='white', fg='#2c3e50').pack(side=tk.LEFT)
        
        register_link = tk.Label(register_frame, text="Daftar", 
                               font=('Arial', 10, 'bold', 'underline'), 
                               bg='white', fg='#3498db', cursor='hand2')
        register_link.pack(side=tk.LEFT, padx=5)
        register_link.bind('<Button-1>', lambda e: self.show_register_form())
        
        # Info role/user rules
        rules_frame = tk.Frame(login_container, bg='#ecf0f1', relief='flat', bd=1)
        rules_frame.pack(fill=tk.X, padx=40, pady=(0, 20))
        
        rules_text = """Role & Akses:
• Owner: Akses penuh ke semua fitur
• Admin: Kelola user, produk, transaksi
• User: Lihat dashboard dan laporan"""
        
        rules_label = tk.Label(rules_frame, text=rules_text, font=('Arial', 9), 
                             bg='#ecf0f1', fg='#7f8c8d', justify=tk.LEFT)
        rules_label.pack(padx=10, pady=10)
        
        # Footer dengan informasi perusahaan
        footer_frame = tk.Frame(self.login_frame, bg='#2c3e50')
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=10)
        
        company_info = "CV Victory Abadi Brothers - victorybrothers@gmail.com - 087776056107"
        footer_label = tk.Label(footer_frame, text=company_info, font=('Arial', 9),
                              bg='#2c3e50', fg='#ecf0f1')
        footer_label.pack(pady=5)
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda event: self.do_login())
        
        # Set focus ke username field
        self.username_entry.focus()

    def on_entry_focus_in(self, event, widget):
        """Efek ketika field input mendapatkan fokus"""
        if isinstance(widget, tk.Entry):
            widget.configure(bg='white', relief='solid', bd=1)
        else:  # Frame untuk password
            widget.configure(bg='white')

    def on_entry_focus_out(self, event, widget):
        """Efek ketika field input kehilangan fokus"""
        if isinstance(widget, tk.Entry):
            if not widget.get():
                widget.configure(bg='#ecf0f1', relief='solid', bd=1)
        else:  # Frame untuk password
            if not self.password_entry.get():
                widget.configure(bg='#ecf0f1')

    def toggle_password_visibility(self):
        """Toggle tampilkan/sembunyikan password"""
        if self.password_entry.cget('show') == '':
            self.password_entry.configure(show='•')
            self.show_pass_btn.configure(text="👁")
        else:
            self.password_entry.configure(show='')
            self.show_pass_btn.configure(text="🔒")

    def show_forgot_password(self):
        """Menampilkan form lupa password"""
        forgot_window = tk.Toplevel(self.root)
        forgot_window.title("Lupa Password")
        forgot_window.geometry("400x300")
        forgot_window.resizable(False, False)
        forgot_window.configure(bg='white')
        forgot_window.transient(self.root)
        forgot_window.grab_set()
        
        # Center window
        forgot_window.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (400 // 2)
        y = (self.root.winfo_screenheight() // 2) - (300 // 2)
        forgot_window.geometry(f"+{x}+{y}")
        
        tk.Label(forgot_window, text="Reset Password", font=('Arial', 18, 'bold'),
                bg='white', fg='#2c3e50').pack(pady=30)
        
        tk.Label(forgot_window, text="Masukkan username atau email Anda:", 
                font=('Arial', 10), bg='white', fg='#2c3e50').pack(pady=10)
        
        email_entry = tk.Entry(forgot_window, font=('Arial', 12), width=30)
        email_entry.pack(pady=10, ipady=5)
        
        def reset_password():
            email = email_entry.get()
            if not email:
                messagebox.showerror("Error", "Harap masukkan username atau email!")
                return
            
            # Simulasi reset password
            messagebox.showinfo("Info", f"Link reset password telah dikirim ke {email}\n\n(Silahkan hubungi administrator untuk reset password)")
            forgot_window.destroy()
        
        tk.Button(forgot_window, text="Reset Password", font=('Arial', 12, 'bold'),
                 bg='#3498db', fg='white', command=reset_password).pack(pady=20)
        
        tk.Button(forgot_window, text="Kembali", font=('Arial', 10),
                 command=forgot_window.destroy).pack()

    def show_register_form(self):
        """Menampilkan form pendaftaran"""
        register_window = tk.Toplevel(self.root)
        register_window.title("Daftar Akun Baru")
        register_window.geometry("500x600")
        register_window.resizable(False, False)
        register_window.configure(bg='white')
        register_window.transient(self.root)
        register_window.grab_set()
        
        # Center window
        register_window.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.root.winfo_screenheight() // 2) - (600 // 2)
        register_window.geometry(f"+{x}+{y}")
        
        # Scrollable frame
        canvas = tk.Canvas(register_window, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(register_window, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        tk.Label(scrollable_frame, text="Daftar Akun Baru", font=('Arial', 20, 'bold'),
                bg='white', fg='#2c3e50').pack(pady=30)
        
        # Form fields
        fields = [
            ("Nama Lengkap", "nama_entry"),
            ("Username", "username_entry"),
            ("Email", "email_entry"),
            ("Password", "password_entry"),
            ("Konfirmasi Password", "confirm_entry"),
            ("No. Telepon", "phone_entry"),
            ("Jabatan", "position_entry")
        ]
        
        entries = {}
        
        for label_text, key in fields:
            tk.Label(scrollable_frame, text=label_text, font=('Arial', 10),
                    bg='white', fg='#2c3e50', anchor='w').pack(fill=tk.X, padx=50, pady=(10, 5))
            
            if "password" in key:
                entry = tk.Entry(scrollable_frame, font=('Arial', 12), show='•')
            else:
                entry = tk.Entry(scrollable_frame, font=('Arial', 12))
            
            entry.pack(fill=tk.X, padx=50, pady=(0, 10), ipady=5)
            entries[key] = entry
        
        # Level selection
        tk.Label(scrollable_frame, text="Level Akses", font=('Arial', 10),
                bg='white', fg='#2c3e50', anchor='w').pack(fill=tk.X, padx=50, pady=(10, 5))
        
        level_var = tk.StringVar(value="user")
        level_frame = tk.Frame(scrollable_frame, bg='white')
        level_frame.pack(fill=tk.X, padx=50, pady=(0, 20))
        
        ttk.Radiobutton(level_frame, text="User", variable=level_var, 
                       value="user").pack(side=tk.LEFT)
        ttk.Radiobutton(level_frame, text="Admin", variable=level_var, 
                       value="admin").pack(side=tk.LEFT, padx=20)
        
        def register_user():
            # Validasi dan proses pendaftaran
            if not all(entries[key].get() for key in ['nama_entry', 'username_entry', 'password_entry']):
                messagebox.showerror("Error", "Harap isi semua field yang wajib!")
                return
            
            if entries['password_entry'].get() != entries['confirm_entry'].get():
                messagebox.showerror("Error", "Password tidak cocok!")
                return
            
            # Simulasi pendaftaran
            messagebox.showinfo("Info", "Pendaftaran berhasil!\n\n(Silahkan hubungi administrator untuk aktivasi akun)")
            register_window.destroy()
        
        tk.Button(scrollable_frame, text="Daftar", font=('Arial', 12, 'bold'),
                 bg='#3498db', fg='white', command=register_user).pack(pady=20)
        
        tk.Button(scrollable_frame, text="Kembali", font=('Arial', 10),
                 command=register_window.destroy).pack()

    def facebook_login(self):
        """Simulasi login dengan Facebook"""
        messagebox.showinfo("Facebook Login", "Fitur login dengan Facebook sedang dalam pengembangan")

    def do_login(self):
        """Proses login - DIPERBAIKI"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Username dan password harus diisi!")
            return
        
        # Animasi loading
        original_text = self.login_btn.cget('text')
        self.login_btn.configure(text="Memproses...", state='disabled')
        self.root.update()
        
        connection = self.get_connection()
        if connection is None:
            self.login_btn.configure(text=original_text, state='normal')
            messagebox.showerror("Database Error", "Tidak dapat terhubung ke database!")
            return
            
        cursor = connection.cursor()
        
        try:
            # Query yang diperbaiki - pastikan kolom sesuai dengan struktur tabel
            cursor.execute("SELECT id, username, password, nama, level FROM users WHERE username=%s", (username,))
            user = cursor.fetchone()
            
            if user:
                # Periksa password
                if user[2] == password:  # user[2] adalah kolom password
                    self.current_user = {
                        'id': user[0],
                        'username': user[1],
                        'nama': user[3],
                        'level': user[4]
                    }
                    # Success animation
                    self.login_btn.configure(text="✓ Berhasil!", bg='#27ae60')
                    self.root.update()
                    self.root.after(1000, self.show_main_app)
                else:
                    self.login_btn.configure(text=original_text, state='normal')
                    messagebox.showerror("Error", "Username atau password salah!")
            else:
                self.login_btn.configure(text=original_text, state='normal')
                messagebox.showerror("Error", "Username atau password salah!")
                
        except Error as e:
            self.login_btn.configure(text=original_text, state='normal')
            messagebox.showerror("Database Error", f"Error during login: {e}")
        finally:
            cursor.close()
            connection.close()

    def show_main_app(self):
        """Menampilkan aplikasi utama setelah login berhasil"""
        if self.login_frame:
            self.login_frame.destroy()
        
        self.main_frame = tk.Frame(self.root, bg='#f0f0f0')
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create menu sidebar and content area
        self.create_sidebar()
        self.create_content_area()
        
        # Show dashboard by default
        self.show_dashboard()

    def create_sidebar(self):
        """Membuat sidebar menu berdasarkan role user"""
        self.sidebar = tk.Frame(self.main_frame, bg='#2c3e50', width=250)  # Lebarkan sidebar untuk logo
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)
        
        # User info dengan logo
        user_frame = tk.Frame(self.sidebar, bg='#34495e', height=100)
        user_frame.pack(fill=tk.X, pady=(0, 10))
        user_frame.pack_propagate(False)
        
        # Logo V-TECH di user info
        logo_user_frame = tk.Frame(user_frame, bg='#34495e')
        logo_user_frame.pack(pady=(10, 5))
        
        # Logo dengan ikon elektronik
        electronic_icon = "🔌⚡🔋"
        logo_label = tk.Label(logo_user_frame, text=electronic_icon, font=('Arial', 16), 
                             bg='#34495e', fg='#3498db')
        logo_label.pack(side=tk.LEFT, padx=(10, 5))
        
        # Nama aplikasi
        app_name_label = tk.Label(logo_user_frame, text="V-TECH", font=('Arial', 14, 'bold'), 
                                 bg='#34495e', fg='white')
        app_name_label.pack(side=tk.LEFT)
        
        # Info user
        user_info_frame = tk.Frame(user_frame, bg='#34495e')
        user_info_frame.pack(pady=(0, 10))
        
        tk.Label(user_info_frame, text=f"HALO, {self.current_user['nama'].upper()}", 
                font=('Arial', 10, 'bold'), fg='white', bg='#34495e').pack()
        tk.Label(user_info_frame, text=f"Role: {self.current_user['level'].upper()}", 
                font=('Arial', 9), fg='#bdc3c7', bg='#34495e').pack()
        
        # Menu items berdasarkan role dengan logo
        if self.current_user['level'] == 'owner':
            # Owner hanya bisa akses dashboard, transaksi, dan laporan
            menu_items = [
                ("📊 DASHBOARD", self.show_dashboard),
                ("💰 TRANSAKSI", self.show_transaksi),
                ("📈 LAPORAN", self.show_laporan),
                ("🚪 LOGOUT", self.logout)
            ]
        else:
            # Admin dan user bisa akses semua fitur kecuali penjualan
            menu_items = [
                ("📊 DASHBOARD", self.show_dashboard),
                ("📦 PRODUK KAMI", self.show_data_master),
                ("💰 TRANSAKSI", self.show_transaksi),
                ("📈 LAPORAN", self.show_laporan),
                ("👥 MANAJEMEN USER", self.show_manajemen_user),
                ("⚙️ PENGATURAN", self.show_pengaturan),
                ("🚪 LOGOUT", self.logout)
            ]
        
        for text, command in menu_items:
            btn_frame = tk.Frame(self.sidebar, bg='#2c3e50')
            btn_frame.pack(fill=tk.X, padx=10, pady=3)
            
            # Logo menu
            logo_text = text.split(' ')[0]  # Ambil emoji/logo
            menu_text = ' '.join(text.split(' ')[1:])  # Ambil teks menu
            
            logo_menu = tk.Label(btn_frame, text=logo_text, font=('Arial', 14), 
                               bg='#2c3e50', fg='#3498db', width=3, anchor='w')
            logo_menu.pack(side=tk.LEFT)
            
            # Tombol menu
            btn = tk.Button(btn_frame, text=menu_text, font=('Arial', 11), 
                           bg='#2c3e50', fg='white', anchor='w', relief='flat',
                           command=command)
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
            
            # Hover effect
            def on_enter(e, button=btn, frame=btn_frame, logo=logo_menu):
                button.configure(bg='#34495e')
                frame.configure(bg='#34495e')
                logo.configure(bg='#34495e')
            
            def on_leave(e, button=btn, frame=btn_frame, logo=logo_menu):
                button.configure(bg='#2c3e50')
                frame.configure(bg='#2c3e50')
                logo.configure(bg='#2c3e50')
            
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)
            logo_menu.bind("<Enter>", on_enter)
            logo_menu.bind("<Leave>", on_leave)
            btn_frame.bind("<Enter>", on_enter)
            btn_frame.bind("<Leave>", on_leave)

    def create_content_area(self):
        """Membuat area konten utama"""
        self.content_area = tk.Frame(self.main_frame, bg='#f0f0f0')
        self.content_area.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

    def clear_content_area(self):
        """Membersihkan area konten"""
        for widget in self.content_area.winfo_children():
            widget.destroy()

    def show_dashboard(self):
        """Menampilkan dashboard dengan statistik keuangan dan grafik"""
        self.clear_content_area()
        
        # Header dengan logo
        header_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Logo dashboard
        logo_label = tk.Label(header_frame, text="📊", font=('Arial', 24), 
                             bg='#f0f0f0')
        logo_label.pack(side=tk.LEFT, padx=(0, 10))
        
        header = tk.Label(header_frame, text="DASHBOARD", 
                         font=('Arial', 18, 'bold'), bg='#f0f0f0')
        header.pack(side=tk.LEFT)
        
        # Stats frame
        stats_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        stats_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Get today's stats
        connection = self.get_connection()
        if connection is None:
            return
            
        cursor = connection.cursor()
        
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        
        try:
            # Pemasukan hari ini
            cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE tanggal=%s AND jenis='pemasukan'", (today,))
            pemasukan = cursor.fetchone()[0] or 0
            
            # Pengeluaran hari ini
            cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE tanggal=%s AND jenis='pengeluaran'", (today,))
            pengeluaran = cursor.fetchone()[0] or 0
            
            # Jumlah transaksi hari ini
            cursor.execute("SELECT COUNT(*) FROM transaksi WHERE tanggal=%s", (today,))
            jumlah_transaksi = cursor.fetchone()[0]
            
            # Total saldo
            cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE jenis='pemasukan'")
            total_pemasukan = cursor.fetchone()[0] or 0
            cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE jenis='pengeluaran'")
            total_pengeluaran = cursor.fetchone()[0] or 0
            saldo = total_pemasukan - total_pengeluaran
            
        except Error as e:
            messagebox.showerror("Database Error", f"Error fetching dashboard data: {e}")
            pemasukan = pengeluaran = jumlah_transaksi = saldo = 0
        finally:
            cursor.close()
            connection.close()
        
        # Stat cards dengan ikon
        stat_cards = [
            ("💰", "PEMASUKAN HARI INI", f"Rp {pemasukan:,}", "#27ae60"),
            ("💸", "PENGELUARAN HARI INI", f"Rp {pengeluaran:,}", "#e74c3c"),
            ("📋", "JUMLAH TRANSAKSI", str(jumlah_transaksi), "#3498db"),
            ("💳", "TOTAL SALDO", f"Rp {saldo:,}", "#f39c12")
        ]
        
        for i, (icon, title, value, color) in enumerate(stat_cards):
            card = tk.Frame(stats_frame, bg=color, relief='raised', bd=1)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
            card.config(width=200, height=120)
            
            # Ikon statistik
            icon_label = tk.Label(card, text=icon, font=('Arial', 20), 
                                bg=color, fg='white')
            icon_label.pack(pady=(10, 5))
            
            tk.Label(card, text=title, font=('Arial', 10, 'bold'), 
                    bg=color, fg='white', wraplength=180).pack(pady=(0, 5))
            tk.Label(card, text=value, font=('Arial', 12, 'bold'), 
                    bg=color, fg='white').pack(pady=(0, 10))
            
            stats_frame.columnconfigure(i, weight=1)
        
        # Main content frame for chart and recent activity
        main_content_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        main_content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Left frame for chart
        chart_frame = tk.Frame(main_content_frame, bg='white', relief='sunken', bd=1)
        chart_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Header chart dengan ikon
        chart_header = tk.Frame(chart_frame, bg='white')
        chart_header.pack(fill=tk.X, pady=10)
        
        chart_icon = tk.Label(chart_header, text="📈", font=('Arial', 16), 
                             bg='white')
        chart_icon.pack(side=tk.LEFT, padx=(20, 10))
        
        tk.Label(chart_header, text="GRAFIK KEUANGAN", 
                font=('Arial', 14, 'bold'), bg='white').pack(side=tk.LEFT)
        
        # Create chart
        self.create_financial_chart(chart_frame)
        
        # Right frame for recent activity
        activity_frame = tk.Frame(main_content_frame, bg='white', relief='sunken', bd=1)
        activity_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Header activity dengan ikon
        activity_header = tk.Frame(activity_frame, bg='white')
        activity_header.pack(fill=tk.X, pady=10)
        
        activity_icon = tk.Label(activity_header, text="📋", font=('Arial', 16), 
                               bg='white')
        activity_icon.pack(side=tk.LEFT, padx=(20, 10))
        
        tk.Label(activity_header, text="AKTIVITAS TERBARU", 
                font=('Arial', 14, 'bold'), bg='white').pack(side=tk.LEFT)
        
        # Table for recent transactions
        columns = ('Tanggal', 'Jenis', 'Kategori', 'Nominal', 'Keterangan')
        tree = ttk.Treeview(activity_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column('Keterangan', width=200)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(activity_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
        
        # Load recent transactions
        connection = self.get_connection()
        if connection is None:
            return
            
        cursor = connection.cursor()
        
        try:
            cursor.execute("SELECT * FROM transaksi ORDER BY tanggal DESC, id DESC LIMIT 15")
            transactions = cursor.fetchall()
            
            for transaction in transactions:
                nominal_formatted = f"Rp {transaction[4]:,}"
                tree.insert('', tk.END, values=(
                    transaction[1], transaction[2], transaction[3], nominal_formatted, transaction[5]
                ))
        except Error as e:
            messagebox.showerror("Database Error", f"Error fetching recent transactions: {e}")
        finally:
            cursor.close()
            connection.close()

    def create_financial_chart(self, parent):
        """Membuat grafik keuangan"""
        try:
            # Get data for chart
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            # Get last 6 months data
            months = []
            pemasukan_data = []
            pengeluaran_data = []
            
            for i in range(5, -1, -1):
                month = (datetime.datetime.now().replace(day=1) - datetime.timedelta(days=30*i)).strftime('%Y-%m')
                months.append(datetime.datetime.strptime(month, '%Y-%m').strftime('%b %Y'))
                
                # Get pemasukan for this month
                cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE tanggal LIKE %s AND jenis='pemasukan'", (f"{month}%",))
                pemasukan = cursor.fetchone()[0] or 0
                pemasukan_data.append(pemasukan)
                
                # Get pengeluaran for this month
                cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE tanggal LIKE %s AND jenis='pengeluaran'", (f"{month}%",))
                pengeluaran = cursor.fetchone()[0] or 0
                pengeluaran_data.append(pengeluaran)
            
            cursor.close()
            connection.close()
            
            # Create matplotlib figure
            fig = Figure(figsize=(8, 4), dpi=100)
            ax = fig.add_subplot(111)
            
            x = np.arange(len(months))
            width = 0.35
            
            bars1 = ax.bar(x - width/2, pemasukan_data, width, label='Pemasukan', color='#27ae60')
            bars2 = ax.bar(x + width/2, pengeluaran_data, width, label='Pengeluaran', color='#e74c3c')
            
            ax.set_xlabel('Bulan')
            ax.set_ylabel('Nominal (Rp)')
            ax.set_title('Grafik Pemasukan dan Pengeluaran 6 Bulan Terakhir')
            ax.set_xticks(x)
            ax.set_xticklabels(months, rotation=45)
            ax.legend()
            
            # Format y-axis labels
            def format_currency(x, pos):
                if x >= 1e6:
                    return f'Rp {x/1e6:.1f}M'
                elif x >= 1e3:
                    return f'Rp {x/1e3:.0f}K'
                else:
                    return f'Rp {x:.0f}'
            
            ax.yaxis.set_major_formatter(plt.FuncFormatter(format_currency))
            
            fig.tight_layout()
            
            # Embed the figure in tkinter
            canvas = FigureCanvasTkAgg(fig, parent)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
        except Exception as e:
            # Show error message if chart cannot be created
            error_label = tk.Label(parent, text=f"Error creating chart: {str(e)}", 
                                  font=('Arial', 10), bg='white', fg='red')
            error_label.pack(expand=True)

    def show_data_master(self):
        """Menampilkan menu data master dengan tampilan seperti e-commerce"""
        self.clear_content_area()
        
        # Debug system
        self.debug_system()
        
        # Header dengan logo
        header_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        logo_label = tk.Label(header_frame, text="📦", font=('Arial', 24), 
                             bg='#f0f0f0')
        logo_label.pack(side=tk.LEFT, padx=(0, 10))
        
        header = tk.Label(header_frame, text="DATA MASTER", 
                         font=('Arial', 18, 'bold'), bg='#f0f0f0')
        header.pack(side=tk.LEFT)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.content_area)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Barang tab dengan tampilan grid seperti e-commerce
        barang_frame = ttk.Frame(notebook)
        notebook.add(barang_frame, text="📦 PRODUK KAMI")
        
        # Supplier tab
        supplier_frame = ttk.Frame(notebook)
        notebook.add(supplier_frame, text="🏢 DATA SUPPLIER")
        
        # Customer tab
        customer_frame = ttk.Frame(notebook)
        notebook.add(customer_frame, text="👥 DATA CUSTOMER")
        
        # Populate each tab
        self.setup_barang_tab_shopee_style(barang_frame)
        self.setup_supplier_tab(supplier_frame)
        self.setup_customer_tab(customer_frame)

    def setup_barang_tab_shopee_style(self, parent):
        """Setup tab data barang dengan tampilan seperti Shopee"""
        # Header
        header_frame = tk.Frame(parent, bg='#f0f0f0')
        header_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(header_frame, text="KATALOG PRODUK V-TECH", 
                font=('Arial', 18, 'bold'), bg='#f0f0f0').pack(side=tk.LEFT)
        
        # Search frame
        search_frame = tk.Frame(parent, bg='#f0f0f0')
        search_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(search_frame, text="Cari Produk:", font=('Arial', 12), bg='#f0f0f0').pack(side=tk.LEFT, padx=5)
        search_entry = tk.Entry(search_frame, font=('Arial', 12), width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        search_btn = tk.Button(search_frame, text="🔍 Search", font=('Arial', 10),
                              bg='#e74c3c', fg='white', command=lambda: refresh_products(search_entry.get()))
        search_btn.pack(side=tk.LEFT, padx=5)
        
        # Button tambah produk
        add_btn = tk.Button(search_frame, text="➕ Tambah Produk", font=('Arial', 10, 'bold'),
                           bg='#27ae60', fg='white', command=self.show_add_product_form)
        add_btn.pack(side=tk.RIGHT, padx=5)
        
        # Container untuk produk grid
        self.products_container = tk.Frame(parent, bg='#f0f0f0')
        self.products_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        def refresh_products(search_term=""):
            # Clear existing products
            for widget in self.products_container.winfo_children():
                widget.destroy()
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                if search_term:
                    cursor.execute(
                        "SELECT * FROM barang WHERE kode_barang LIKE %s OR nama_barang LIKE %s OR keterangan LIKE %s",
                        (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%')
                    )
                else:
                    cursor.execute("SELECT * FROM barang")
                
                products = cursor.fetchall()
                
                # Create product grid
                self.create_product_grid(products)
                
            except Error as e:
                messagebox.showerror("Database Error", f"Error fetching products: {e}")
            finally:
                cursor.close()
                connection.close()
        
        # Initial load
        refresh_products()

    def create_product_grid(self, products):
        """Membuat grid produk seperti e-commerce"""
        if not products:
            # Show empty state
            empty_label = tk.Label(self.products_container, text="📭 Tidak ada produk ditemukan", 
                                  font=('Arial', 14), bg='#f0f0f0', fg='gray')
            empty_label.pack(expand=True)
            return
        
        # Create scrollable frame
        canvas = tk.Canvas(self.products_container, bg='#f0f0f0', highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.products_container, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='#f0f0f0')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Calculate number of columns based on window width (3-4 columns)
        num_columns = 4
        
        # Create product cards
        for i, product in enumerate(products):
            row = i // num_columns
            col = i % num_columns
            
            product_frame = self.create_product_card(scrollable_frame, product)
            product_frame.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
            
            # Configure grid weights for responsiveness
            scrollable_frame.columnconfigure(col, weight=1)
            scrollable_frame.rowconfigure(row, weight=1)
        
        # Pack canvas and scrollbar
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def create_product_card(self, parent, product):
        """Membuat kartu produk individual seperti di e-commerce"""
        kode, nama, harga, stok, keterangan, gambar_path = product
        
        # Main product card frame
        card = tk.Frame(parent, bg='white', relief='raised', bd=1, cursor='hand2')
        card.pack_propagate(False)
        card.config(width=250, height=400)
        
        # Product image
        image_frame = tk.Frame(card, bg='white', height=180)
        image_frame.pack(fill=tk.X, padx=10, pady=10)
        image_frame.pack_propagate(False)
        
        image_label = tk.Label(image_frame, bg='white')
        image_label.pack(expand=True)
        
        # Load and display product image
        try:
            if gambar_path and os.path.exists(gambar_path):
                image = Image.open(gambar_path)
                image = image.resize((180, 180), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                image_label.config(image=photo)
                image_label.image = photo  # Keep a reference!
            else:
                # Buat gambar placeholder
                placeholder_img = Image.new('RGB', (180, 180), color='#f8f9fa')
                draw = ImageDraw.Draw(placeholder_img)
                draw.text((90, 80), "📷", fill='#6c757d', anchor='mm', font=ImageDraw.truetype("arial.ttf", 48))
                draw.text((90, 120), "No Image", fill='#6c757d', anchor='mm', font=None)
                photo = ImageTk.PhotoImage(placeholder_img)
                image_label.config(image=photo)
                image_label.image = photo
        except Exception as e:
            # Buat gambar placeholder jika error
            placeholder_img = Image.new('RGB', (180, 180), color='#f8f9fa')
            draw = ImageDraw.Draw(placeholder_img)
            draw.text((90, 90), f"❌\nError", fill='red', anchor='mm', font=None)
            photo = ImageTk.PhotoImage(placeholder_img)
            image_label.config(image=photo)
            image_label.image = photo
        
        # Product info
        info_frame = tk.Frame(card, bg='white')
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Product code
        code_label = tk.Label(info_frame, text=f"🏷️ Kode: {kode}", font=('Arial', 9), 
                             bg='white', fg='#666666', anchor='w')
        code_label.pack(anchor='w', pady=(0, 2))
        
        # Product name (truncate if too long)
        product_name = nama
        if len(product_name) > 40:
            product_name = product_name[:40] + "..."
        
        name_label = tk.Label(info_frame, text=product_name, font=('Arial', 10, 'bold'), 
                             bg='white', fg='#333333', wraplength=230, justify='left')
        name_label.pack(anchor='w', pady=(0, 5))
        
        # Price
        price_label = tk.Label(info_frame, text=f"💰 Rp {harga:,}", 
                              font=('Arial', 12, 'bold'), bg='white', fg='#e74c3c')
        price_label.pack(anchor='w', pady=(0, 2))
        
        # Stock info
        stock_status = "✅ Stok Tersedia" if stok > 0 else "❌ Stok Habis"
        stock_color = '#27ae60' if stok > 0 else '#e74c3c'
        stock_label = tk.Label(info_frame, text=f"{stock_status}: {stok}", 
                              font=('Arial', 9, 'bold'), bg='white', fg=stock_color)
        stock_label.pack(anchor='w')
        
        # Action buttons frame
        action_frame = tk.Frame(card, bg='white')
        action_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # View detail button
        view_btn = tk.Button(action_frame, text="👁 Lihat Detail", font=('Arial', 9),
                            bg='#3498db', fg='white', width=12,
                            command=lambda p=product: self.view_product_detail(p))
        view_btn.pack(side=tk.LEFT, padx=2)
        
        # Edit button
        edit_btn = tk.Button(action_frame, text="✏️ Edit", font=('Arial', 9),
                            bg='#f39c12', fg='white', width=8,
                            command=lambda k=kode: self.edit_barang_window(k))
        edit_btn.pack(side=tk.LEFT, padx=2)
        
        # Delete button
        delete_btn = tk.Button(action_frame, text="🗑️ Hapus", font=('Arial', 9),
                              bg='#e74c3c', fg='white', width=8,
                              command=lambda k=kode: self.delete_product(k))
        delete_btn.pack(side=tk.LEFT, padx=2)
        
        # Bind click events
        card.bind("<Button-1>", lambda e, p=product: self.view_product_detail(p))
        image_label.bind("<Button-1>", lambda e, p=product: self.view_product_detail(p))
        name_label.bind("<Button-1>", lambda e, p=product: self.view_product_detail(p))
        code_label.bind("<Button-1>", lambda e, p=product: self.view_product_detail(p))
        
        return card

    def view_product_detail(self, product):
        """Menampilkan detail produk dalam window terpisah"""
        kode, nama, harga, stok, keterangan, gambar_path = product
        
        detail_window = tk.Toplevel(self.root)
        detail_window.title(f"📦 Detail Produk - {nama}")
        detail_window.geometry("600x700")
        detail_window.resizable(False, False)
        detail_window.configure(bg='white')
        
        # Main frame
        main_frame = tk.Frame(detail_window, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Product image (larger)
        image_frame = tk.Frame(main_frame, bg='white')
        image_frame.pack(pady=10)
        
        image_label = tk.Label(image_frame, bg='white')
        image_label.pack()
        
        if gambar_path and os.path.exists(gambar_path):
            try:
                image = Image.open(gambar_path)
                image = image.resize((300, 300), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                image_label.config(image=photo)
                image_label.image = photo
            except Exception as e:
                placeholder_img = Image.new('RGB', (300, 300), color='#f8f9fa')
                draw = ImageDraw.Draw(placeholder_img)
                draw.text((150, 150), "📷", fill='#6c757d', anchor='mm', font=ImageDraw.truetype("arial.ttf", 72))
                draw.text((150, 200), "Gambar Tidak Tersedia", fill='#6c757d', anchor='mm')
                photo = ImageTk.PhotoImage(placeholder_img)
                image_label.config(image=photo)
                image_label.image = photo
        else:
            placeholder_img = Image.new('RGB', (300, 300), color='#f8f9fa')
            draw = ImageDraw.Draw(placeholder_img)
            draw.text((150, 150), "📷", fill='#6c757d', anchor='mm', font=ImageDraw.truetype("arial.ttf", 72))
            draw.text((150, 200), "Gambar Tidak Tersedia", fill='#6c757d', anchor='mm')
            photo = ImageTk.PhotoImage(placeholder_img)
            image_label.config(image=photo)
            image_label.image = photo
        
        # Product info
        info_frame = tk.Frame(main_frame, bg='white')
        info_frame.pack(fill=tk.X, pady=10)
        
        # Product code
        code_label = tk.Label(info_frame, text=f"🏷️ Kode Barang: {kode}", 
                             font=('Arial', 12), bg='white', fg='#666666')
        code_label.pack(anchor='w', pady=2)
        
        # Product name
        name_label = tk.Label(info_frame, text=nama, font=('Arial', 16, 'bold'), 
                             bg='white', fg='#333333', wraplength=560, justify='left')
        name_label.pack(anchor='w', pady=5)
        
        # Price
        price_label = tk.Label(info_frame, text=f"💰 Rp {harga:,}", 
                              font=('Arial', 20, 'bold'), bg='white', fg='#e74c3c')
        price_label.pack(anchor='w', pady=5)
        
        # Stock
        stock_status = "✅ Stok Tersedia" if stok > 0 else "❌ Stok Habis"
        stock_color = '#27ae60' if stok > 0 else '#e74c3c'
        stock_label = tk.Label(info_frame, text=f"{stock_status}: {stok} unit", 
                              font=('Arial', 12, 'bold'), bg='white', fg=stock_color)
        stock_label.pack(anchor='w', pady=2)
        
        # Description
        desc_frame = tk.Frame(main_frame, bg='white')
        desc_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(desc_frame, text="📝 Deskripsi Produk:", font=('Arial', 12, 'bold'), 
                bg='white').pack(anchor='w')
        
        desc_text = tk.Text(desc_frame, height=6, font=('Arial', 10), 
                           wrap=tk.WORD, bg='#f8f9fa', relief='flat')
        desc_text.insert('1.0', keterangan or "Tidak ada deskripsi")
        desc_text.config(state='disabled')
        desc_text.pack(fill=tk.X, pady=5)
        
        # Action buttons
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(pady=20)
        
        edit_btn = tk.Button(button_frame, text="✏️ Edit Produk", font=('Arial', 12),
                            bg='#3498db', fg='white', width=15,
                            command=lambda k=kode: [detail_window.destroy(), self.edit_barang_window(k)])
        edit_btn.pack(side=tk.LEFT, padx=10)
        
        close_btn = tk.Button(button_frame, text="❌ Tutup", font=('Arial', 12),
                             bg='#6c757d', fg='white', width=15,
                             command=detail_window.destroy)
        close_btn.pack(side=tk.LEFT, padx=10)

    def show_add_product_form(self):
        """Menampilkan form tambah produk - DIPERBAIKI"""
        form_window = tk.Toplevel(self.root)
        form_window.title("➕ Tambah Produk Baru")
        form_window.geometry("500x700")
        form_window.resizable(False, False)
        form_window.transient(self.root)
        form_window.grab_set()
        
        # Center window
        form_window.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.root.winfo_screenheight() // 2) - (700 // 2)
        form_window.geometry(f"+{x}+{y}")
        
        # Main frame dengan scrollbar
        main_frame = tk.Frame(form_window, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Canvas dan scrollbar
        canvas = tk.Canvas(main_frame, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        tk.Label(scrollable_frame, text="➕ TAMBAH PRODUK BARU", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
        
        # Form fields
        form_fields = tk.Frame(scrollable_frame, bg='white')
        form_fields.pack(fill=tk.BOTH, expand=True)
        
        # Kode Barang
        tk.Label(form_fields, text="🏷️ Kode Barang *", font=('Arial', 10), 
                bg='white', fg='#2c3e50').grid(row=0, column=0, padx=5, pady=10, sticky='e')
        kode_entry = tk.Entry(form_fields, font=('Arial', 12), width=30)
        kode_entry.grid(row=0, column=1, padx=5, pady=10, sticky='w')
        
        # Nama Barang
        tk.Label(form_fields, text="📦 Nama Barang *", font=('Arial', 10), 
                bg='white', fg='#2c3e50').grid(row=1, column=0, padx=5, pady=10, sticky='e')
        nama_entry = tk.Entry(form_fields, font=('Arial', 12), width=30)
        nama_entry.grid(row=1, column=1, padx=5, pady=10, sticky='w')
        
        # Harga
        tk.Label(form_fields, text="💰 Harga *", font=('Arial', 10), 
                bg='white', fg='#2c3e50').grid(row=2, column=0, padx=5, pady=10, sticky='e')
        harga_entry = tk.Entry(form_fields, font=('Arial', 12), width=30)
        harga_entry.grid(row=2, column=1, padx=5, pady=10, sticky='w')
        
        # Stok
        tk.Label(form_fields, text="📊 Stok Awal", font=('Arial', 10), 
                bg='white', fg='#2c3e50').grid(row=3, column=0, padx=5, pady=10, sticky='e')
        stok_entry = tk.Entry(form_fields, font=('Arial', 12), width=30)
        stok_entry.insert(0, "0")
        stok_entry.grid(row=3, column=1, padx=5, pady=10, sticky='w')
        
        # Keterangan
        tk.Label(form_fields, text="📝 Keterangan", font=('Arial', 10), 
                bg='white', fg='#2c3e50').grid(row=4, column=0, padx=5, pady=10, sticky='ne')
        keterangan_entry = tk.Text(form_fields, font=('Arial', 12), height=6, width=30)
        keterangan_entry.grid(row=4, column=1, padx=5, pady=10, sticky='w')
        
        # Image selection
        image_frame = tk.Frame(form_fields, relief='sunken', bd=1, bg='white')
        image_frame.grid(row=5, column=0, columnspan=2, padx=5, pady=15, sticky='we')
        
        tk.Label(image_frame, text="🖼️ Gambar Produk", font=('Arial', 12, 'bold'), 
                bg='white').pack(pady=10)
        
        image_label = tk.Label(image_frame, bg='white', width=200, height=200)
        image_label.pack(pady=10)
        
        current_image_path = None
        
        def choose_image():
            nonlocal current_image_path
            file_path = filedialog.askopenfilename(
                title="Pilih Gambar Produk",
                filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp *.webp")]
            )
            if file_path:
                try:
                    # Display image preview
                    image = Image.open(file_path)
                    image = image.resize((200, 200), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(image)
                    image_label.config(image=photo)
                    image_label.image = photo
                    current_image_path = file_path
                except Exception as e:
                    messagebox.showerror("Error", f"Gagal memuat gambar: {str(e)}")
        
        def clear_image():
            nonlocal current_image_path
            image_label.config(image='')
            image_label.image = None
            current_image_path = None
        
        image_button_frame = tk.Frame(image_frame, bg='white')
        image_button_frame.pack(pady=10)
        
        tk.Button(image_button_frame, text="🖼️ Pilih Gambar", font=('Arial', 10),
                 bg='#3498db', fg='white', command=choose_image).pack(side=tk.LEFT, padx=5)
        tk.Button(image_button_frame, text="🗑️ Hapus Gambar", font=('Arial', 10),
                 bg='#e74c3c', fg='white', command=clear_image).pack(side=tk.LEFT, padx=5)
        
        def save_product():
            kode = kode_entry.get().strip()
            nama = nama_entry.get().strip()
            harga = harga_entry.get().strip()
            stok = stok_entry.get().strip()
            keterangan = keterangan_entry.get("1.0", tk.END).strip()
            
            # Validasi input
            if not kode:
                messagebox.showerror("Error", "Kode Barang harus diisi!")
                kode_entry.focus()
                return
            
            if not nama:
                messagebox.showerror("Error", "Nama Barang harus diisi!")
                nama_entry.focus()
                return
            
            if not harga:
                messagebox.showerror("Error", "Harga harus diisi!")
                harga_entry.focus()
                return
            
            # Validasi angka
            try:
                harga = int(harga)
                if harga <= 0:
                    messagebox.showerror("Error", "Harga harus lebih dari 0!")
                    harga_entry.focus()
                    return
            except ValueError:
                messagebox.showerror("Error", "Harga harus berupa angka!")
                harga_entry.focus()
                return
            
            try:
                stok = int(stok) if stok else 0
                if stok < 0:
                    messagebox.showerror("Error", "Stok tidak boleh negatif!")
                    stok_entry.focus()
                    return
            except ValueError:
                messagebox.showerror("Error", "Stok harus berupa angka!")
                stok_entry.focus()
                return
            
            # Cek apakah kode barang sudah ada
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute("SELECT COUNT(*) FROM barang WHERE kode_barang = %s", (kode,))
                if cursor.fetchone()[0] > 0:
                    messagebox.showerror("Error", f"Kode barang '{kode}' sudah ada! Gunakan kode yang berbeda.")
                    kode_entry.focus()
                    return
            except Error as e:
                messagebox.showerror("Database Error", f"Error checking product code: {e}")
                return
            finally:
                cursor.close()
                connection.close()
            
            # Copy image to product_images folder
            gambar_path = None
            if current_image_path:
                try:
                    file_extension = os.path.splitext(current_image_path)[1]
                    filename = f"{kode}{file_extension}"
                    new_path = os.path.join(self.image_dir, filename)
                    shutil.copy2(current_image_path, new_path)
                    gambar_path = new_path
                    print(f"Gambar disimpan di: {gambar_path}")  # Debug
                except Exception as e:
                    messagebox.showerror("Error", f"Gagal menyimpan gambar: {str(e)}")
                    return
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute(
                    "INSERT INTO barang (kode_barang, nama_barang, harga, stok, keterangan, gambar_path) VALUES (%s, %s, %s, %s, %s, %s)",
                    (kode, nama, harga, stok, keterangan, gambar_path)
                )
                connection.commit()
                messagebox.showinfo("Sukses", "✅ Produk berhasil ditambahkan!")
                form_window.destroy()
                # Refresh product display
                self.show_data_master()
            except Error as e:
                if "Duplicate entry" in str(e):
                    messagebox.showerror("Error", "❌ Kode barang sudah ada!")
                else:
                    messagebox.showerror("Database Error", f"Error saving product: {e}")
            finally:
                cursor.close()
                connection.close()
        
        # Buttons frame
        button_frame = tk.Frame(scrollable_frame, bg='white')
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="💾 Simpan Produk", font=('Arial', 12, 'bold'),
                 bg='#27ae60', fg='white', padx=20, pady=10, command=save_product).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="❌ Batal", font=('Arial', 12),
                 bg='#95a5a6', fg='white', padx=20, pady=10, command=form_window.destroy).pack(side=tk.LEFT, padx=10)
        
        # Info
        info_label = tk.Label(scrollable_frame, text="* Field wajib diisi", 
                             font=('Arial', 9), bg='white', fg='#7f8c8d')
        info_label.pack(pady=10)

    def delete_product(self, kode_barang):
        """Menghapus produk"""
        if messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus produk {kode_barang}?"):
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                # Hapus gambar jika ada
                cursor.execute("SELECT gambar_path FROM barang WHERE kode_barang=%s", (kode_barang,))
                result = cursor.fetchone()
                if result and result[0] and os.path.exists(result[0]):
                    try:
                        os.remove(result[0])
                        print(f"Gambar dihapus: {result[0]}")  # Debug
                    except Exception as e:
                        print(f"Error deleting image: {e}")
                
                cursor.execute("DELETE FROM barang WHERE kode_barang=%s", (kode_barang,))
                connection.commit()
                messagebox.showinfo("Sukses", "✅ Produk berhasil dihapus!")
                # Refresh display
                self.show_data_master()
            except Error as e:
                messagebox.showerror("Database Error", f"Error deleting product: {e}")
            finally:
                cursor.close()
                connection.close()

    def edit_barang_window(self, kode_barang):
        """Window untuk edit barang dengan gambar"""
        print(f"Editing product: {kode_barang}")  # Debug
        
        # Get current data
        connection = self.get_connection()
        if connection is None:
            return
            
        cursor = connection.cursor()
        
        try:
            cursor.execute("SELECT * FROM barang WHERE kode_barang=%s", (kode_barang,))
            barang = cursor.fetchone()
            
            if not barang:
                messagebox.showerror("Error", "Data barang tidak ditemukan!")
                return
        except Error as e:
            messagebox.showerror("Database Error", f"Error fetching product data: {e}")
            return
        finally:
            cursor.close()
            connection.close()
        
        edit_window = tk.Toplevel(self.root)
        edit_window.title(f"✏️ Edit Barang - {kode_barang}")
        edit_window.geometry("500x700")
        edit_window.resizable(False, False)
        edit_window.transient(self.root)
        edit_window.grab_set()
        
        # Center window
        edit_window.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.root.winfo_screenheight() // 2) - (700 // 2)
        edit_window.geometry(f"+{x}+{y}")
        
        # Main frame dengan scrollbar
        main_frame = tk.Frame(edit_window, bg='white')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Canvas dan scrollbar
        canvas = tk.Canvas(main_frame, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        tk.Label(scrollable_frame, text="✏️ EDIT DATA BARANG", 
                font=('Arial', 16, 'bold'), bg='white').pack(pady=10)
        
        # Form frame
        form_frame = tk.Frame(scrollable_frame, bg='white')
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Kode Barang (readonly)
        tk.Label(form_frame, text="🏷️ Kode Barang", font=('Arial', 10), 
                bg='white', fg='#2c3e50').grid(row=0, column=0, padx=5, pady=10, sticky='e')
        kode_entry = tk.Entry(form_frame, font=('Arial', 12), width=30)
        kode_entry.insert(0, barang[0])
        kode_entry.config(state='readonly')
        kode_entry.grid(row=0, column=1, padx=5, pady=10, sticky='w')
        
        # Nama Barang
        tk.Label(form_frame, text="📦 Nama Barang *", font=('Arial', 10), 
                bg='white', fg='#2c3e50').grid(row=1, column=0, padx=5, pady=10, sticky='e')
        nama_entry = tk.Entry(form_frame, font=('Arial', 12), width=30)
        nama_entry.insert(0, barang[1])
        nama_entry.grid(row=1, column=1, padx=5, pady=10, sticky='w')
        
        # Harga
        tk.Label(form_frame, text="💰 Harga *", font=('Arial', 10), 
                bg='white', fg='#2c3e50').grid(row=2, column=0, padx=5, pady=10, sticky='e')
        harga_entry = tk.Entry(form_frame, font=('Arial', 12), width=30)
        harga_entry.insert(0, str(barang[2]))
        harga_entry.grid(row=2, column=1, padx=5, pady=10, sticky='w')
        
        # Stok
        tk.Label(form_frame, text="📊 Stok", font=('Arial', 10), 
                bg='white', fg='#2c3e50').grid(row=3, column=0, padx=5, pady=10, sticky='e')
        stok_entry = tk.Entry(form_frame, font=('Arial', 12), width=30)
        stok_entry.insert(0, str(barang[3]))
        stok_entry.grid(row=3, column=1, padx=5, pady=10, sticky='w')
        
        # Keterangan
        tk.Label(form_frame, text="📝 Keterangan", font=('Arial', 10), 
                bg='white', fg='#2c3e50').grid(row=4, column=0, padx=5, pady=10, sticky='ne')
        keterangan_entry = tk.Text(form_frame, font=('Arial', 12), height=6, width=30)
        keterangan_entry.insert('1.0', barang[4] or "")
        keterangan_entry.grid(row=4, column=1, padx=5, pady=10, sticky='w')
        
        # Frame untuk gambar
        image_frame = tk.Frame(form_frame, relief='sunken', bd=1, bg='white')
        image_frame.grid(row=5, column=0, columnspan=2, padx=5, pady=15, sticky='we')
        
        tk.Label(image_frame, text="🖼️ Gambar Barang", font=('Arial', 12, 'bold'), 
                bg='white').pack(pady=10)
        
        # Label untuk menampilkan gambar
        image_label = tk.Label(image_frame, bg='white', width=200, height=200)
        image_label.pack(pady=10)
        
        # Display current image if exists
        current_image_path = barang[5]
        if current_image_path and os.path.exists(current_image_path):
            try:
                image = Image.open(current_image_path)
                image = image.resize((200, 200), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                image_label.config(image=photo)
                image_label.image = photo  # Keep reference
            except Exception as e:
                # Show error if image cannot be loaded
                error_label = tk.Label(image_frame, text=f"❌ Error loading image:\n{str(e)}", 
                                      bg='white', fg='red', font=('Arial', 8))
                error_label.pack()
        else:
            # Show placeholder if no image
            placeholder_img = Image.new('RGB', (200, 200), color='#f8f9fa')
            draw = ImageDraw.Draw(placeholder_img)
            draw.text((100, 80), "📷", fill='#6c757d', anchor='mm', font=ImageDraw.truetype("arial.ttf", 48))
            draw.text((100, 120), "No Image\nAvailable", fill='#6c757d', anchor='mm')
            photo = ImageTk.PhotoImage(placeholder_img)
            image_label.config(image=photo)
            image_label.image = photo
        
        # Button untuk memilih gambar
        image_button_frame = tk.Frame(image_frame, bg='white')
        image_button_frame.pack(pady=10)
        
        def choose_image():
            nonlocal current_image_path
            file_path = filedialog.askopenfilename(
                title="Pilih Gambar Barang",
                filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp *.webp")]
            )
            if file_path:
                try:
                    # Display selected image
                    image = Image.open(file_path)
                    image = image.resize((200, 200), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(image)
                    image_label.config(image=photo)
                    image_label.image = photo
                    current_image_path = file_path
                except Exception as e:
                    messagebox.showerror("Error", f"Gagal memuat gambar: {str(e)}")
        
        def clear_image():
            nonlocal current_image_path
            image_label.config(image='')
            image_label.image = None
            current_image_path = None
        
        tk.Button(image_button_frame, text="🖼️ Pilih Gambar", font=('Arial', 10),
                 bg='#3498db', fg='white', command=choose_image).pack(side=tk.LEFT, padx=5)
        tk.Button(image_button_frame, text="🗑️ Hapus Gambar", font=('Arial', 10),
                 bg='#e74c3c', fg='white', command=clear_image).pack(side=tk.LEFT, padx=5)
        
        def simpan_perubahan():
            nama = nama_entry.get().strip()
            harga = harga_entry.get().strip()
            stok = stok_entry.get().strip()
            keterangan = keterangan_entry.get("1.0", tk.END).strip()
            
            # Validasi input
            if not nama:
                messagebox.showerror("Error", "Nama Barang harus diisi!")
                nama_entry.focus()
                return
            
            if not harga:
                messagebox.showerror("Error", "Harga harus diisi!")
                harga_entry.focus()
                return
            
            # Validasi angka
            try:
                harga = int(harga)
                if harga <= 0:
                    messagebox.showerror("Error", "Harga harus lebih dari 0!")
                    harga_entry.focus()
                    return
            except ValueError:
                messagebox.showerror("Error", "Harga harus berupa angka!")
                harga_entry.focus()
                return
            
            try:
                stok = int(stok) if stok else 0
                if stok < 0:
                    messagebox.showerror("Error", "Stok tidak boleh negatif!")
                    stok_entry.focus()
                    return
            except ValueError:
                messagebox.showerror("Error", "Stok harus berupa angka!")
                stok_entry.focus()
                return
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                # Handle image
                final_image_path = current_image_path
                
                # If new image was selected, copy it to product_images folder
                if current_image_path and current_image_path != barang[5]:
                    try:
                        file_extension = os.path.splitext(current_image_path)[1]
                        filename = f"{kode_barang}{file_extension}"
                        new_path = os.path.join(self.image_dir, filename)
                        
                        # Delete old image if exists
                        if barang[5] and os.path.exists(barang[5]):
                            try:
                                os.remove(barang[5])
                                print(f"Gambar lama dihapus: {barang[5]}")  # Debug
                            except Exception as e:
                                print(f"Error deleting old image: {e}")
                        
                        # Copy new image
                        shutil.copy2(current_image_path, new_path)
                        final_image_path = new_path
                        print(f"Gambar baru disimpan: {final_image_path}")  # Debug
                    except Exception as e:
                        messagebox.showerror("Error", f"Gagal menyimpan gambar: {str(e)}")
                        return
                elif current_image_path is None and barang[5]:
                    # If image was cleared, delete the old image
                    try:
                        if os.path.exists(barang[5]):
                            os.remove(barang[5])
                            print(f"Gambar dihapus: {barang[5]}")  # Debug
                    except Exception as e:
                        print(f"Error deleting image: {e}")
                
                cursor.execute(
                    "UPDATE barang SET nama_barang=%s, harga=%s, stok=%s, keterangan=%s, gambar_path=%s WHERE kode_barang=%s",
                    (nama, harga, stok, keterangan, final_image_path, kode_barang)
                )
                connection.commit()
                messagebox.showinfo("Sukses", "✅ Data barang berhasil diupdate!")
                edit_window.destroy()
                # Refresh product display
                self.show_data_master()
            except Error as e:
                messagebox.showerror("Database Error", f"Error updating product: {e}")
            finally:
                cursor.close()
                connection.close()
        
        # Buttons frame
        button_frame = tk.Frame(scrollable_frame, bg='white')
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="💾 Simpan Perubahan", font=('Arial', 12, 'bold'),
                 bg='#3498db', fg='white', padx=20, pady=10, command=simpan_perubahan).pack(side=tk.LEFT, padx=10)
        
        tk.Button(button_frame, text="❌ Batal", font=('Arial', 12),
                 bg='#95a5a6', fg='white', padx=20, pady=10, command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
        
        # Info
        info_label = tk.Label(scrollable_frame, text="* Field wajib diisi", 
                             font=('Arial', 9), bg='white', fg='#7f8c8d')
        info_label.pack(pady=10)

    def debug_system(self):
        """Fungsi untuk debug sistem"""
        print("\n" + "="*60)
        print("DEBUG SYSTEM INFORMATION")
        print("="*60)
        
        # 1. Cek database connection
        print("1. DATABASE CONNECTION:")
        connection = self.get_connection()
        if connection:
            print("   ✅ Database connected successfully")
            cursor = connection.cursor()
            
            # Cek data barang
            cursor.execute("SELECT COUNT(*) as total, SUM(CASE WHEN gambar_path IS NOT NULL AND gambar_path != '' THEN 1 ELSE 0 END) as with_images FROM barang")
            result = cursor.fetchone()
            print(f"   Total barang: {result[0]}")
            print(f"   Barang dengan gambar: {result[1]}")
            
            # Detail gambar
            cursor.execute("SELECT kode_barang, gambar_path FROM barang WHERE gambar_path IS NOT NULL AND gambar_path != ''")
            images = cursor.fetchall()
            print(f"   Detail gambar:")
            for kode, path in images:
                exists = "✅" if path and os.path.exists(path) else "❌"
                print(f"     {exists} {kode}: {path}")
            
            cursor.close()
            connection.close()
        else:
            print("   ❌ Database connection failed")
        
        # 2. Cek folder product_images
        print("\n2. PRODUCT_IMAGES FOLDER:")
        print(f"   Path: {os.path.abspath(self.image_dir)}")
        print(f"   Exists: {os.path.exists(self.image_dir)}")
        if os.path.exists(self.image_dir):
            print(f"   Readable: {os.access(self.image_dir, os.R_OK)}")
            print(f"   Writable: {os.access(self.image_dir, os.W_OK)}")
            files = os.listdir(self.image_dir)
            print(f"   Files: {len(files)}")
            for file in files[:5]:  # Tampilkan 5 file pertama
                print(f"     📄 {file}")
            if len(files) > 5:
                print(f"     ... dan {len(files)-5} file lainnya")
        
        # 3. Cek Python environment
        print("\n3. PYTHON ENVIRONMENT:")
        print(f"   Python version: {sys.version}")
        print(f"   PIL available: {'Yes'}")
        
        print("="*60)

    def setup_supplier_tab(self, parent):
        """Setup tab data supplier"""
        # Header
        header_frame = tk.Frame(parent, bg='#f0f0f0')
        header_frame.pack(fill=tk.X, padx=20, pady=10)
        
        logo_label = tk.Label(header_frame, text="🏢", font=('Arial', 24), 
                             bg='#f0f0f0')
        logo_label.pack(side=tk.LEFT, padx=(0, 10))
        
        header = tk.Label(header_frame, text="DATA SUPPLIER", font=('Arial', 16, 'bold'), bg='#f0f0f0')
        header.pack(side=tk.LEFT)
        
        # Form input
        form_frame = tk.Frame(parent)
        form_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(form_frame, text="🏷️ ID Supplier", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        id_entry = tk.Entry(form_frame, font=('Arial', 10))
        id_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="👤 Nama Supplier", font=('Arial', 10)).grid(row=0, column=2, padx=5, pady=5, sticky='e')
        nama_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        nama_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="📞 Kontak", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        kontak_entry = tk.Entry(form_frame, font=('Arial', 10))
        kontak_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="🏠 Alamat", font=('Arial', 10)).grid(row=1, column=2, padx=5, pady=5, sticky='e')
        alamat_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        alamat_entry.grid(row=1, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="📝 Keterangan", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        keterangan_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        keterangan_entry.grid(row=2, column=1, columnspan=3, padx=5, pady=5, sticky='we')
        
        # Buttons
        button_frame = tk.Frame(parent)
        button_frame.pack(fill=tk.X, padx=20, pady=5)
        
        def tambah_supplier():
            id_supplier = id_entry.get()
            nama = nama_entry.get()
            kontak = kontak_entry.get()
            alamat = alamat_entry.get()
            keterangan = keterangan_entry.get()
            
            if not id_supplier or not nama:
                messagebox.showerror("Error", "ID Supplier dan Nama harus diisi!")
                return
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute(
                    "INSERT INTO supplier (id_supplier, nama_supplier, kontak, alamat, keterangan) VALUES (%s, %s, %s, %s, %s)",
                    (id_supplier, nama, kontak, alamat, keterangan)
                )
                connection.commit()
                messagebox.showinfo("Sukses", "✅ Data supplier berhasil ditambahkan!")
                refresh_table()
                # Clear form
                id_entry.delete(0, tk.END)
                nama_entry.delete(0, tk.END)
                kontak_entry.delete(0, tk.END)
                alamat_entry.delete(0, tk.END)
                keterangan_entry.delete(0, tk.END)
            except Error as e:
                if "Duplicate entry" in str(e):
                    messagebox.showerror("Error", "❌ ID Supplier sudah ada!")
                else:
                    messagebox.showerror("Database Error", f"Error adding supplier: {e}")
            finally:
                cursor.close()
                connection.close()
        
        tambah_btn = tk.Button(button_frame, text="➕ Tambah Supplier", font=('Arial', 10, 'bold'),
                              bg='#27ae60', fg='white', command=tambah_supplier)
        tambah_btn.pack(side=tk.LEFT, padx=5)
        
        # Search
        search_frame = tk.Frame(parent)
        search_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(search_frame, text="🔍 Search:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        search_entry = tk.Entry(search_frame, font=('Arial', 10), width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        def on_search(*args):
            refresh_table(search_entry.get())
        
        search_entry.bind('<KeyRelease>', on_search)
        
        # Table
        table_frame = tk.Frame(parent)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ('NO', 'ID Supplier', 'Nama Supplier', 'Kontak', 'Alamat', 'Keterangan')
        tree = ttk.Treeview(table_frame, columns=columns, show='headings')
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column('Nama Supplier', width=150)
        tree.column('Alamat', width=150)
        tree.column('Keterangan', width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        def refresh_table(search_term=""):
            # Clear existing data
            for item in tree.get_children():
                tree.delete(item)
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                if search_term:
                    cursor.execute(
                        "SELECT * FROM supplier WHERE id_supplier LIKE %s OR nama_supplier LIKE %s OR kontak LIKE %s OR alamat LIKE %s OR keterangan LIKE %s",
                        (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%')
                    )
                else:
                    cursor.execute("SELECT * FROM supplier")
                
                rows = cursor.fetchall()
                
                for i, row in enumerate(rows, 1):
                    tree.insert('', tk.END, values=(
                        i, row[0], row[1], row[2], row[3], row[4]
                    ))
            except Error as e:
                messagebox.showerror("Database Error", f"Error fetching suppliers: {e}")
            finally:
                cursor.close()
                connection.close()
        
        # Context menu for edit/delete
        context_menu = tk.Menu(tree, tearoff=0)
        context_menu.add_command(label="✏️ Edit", command=lambda: edit_supplier())
        context_menu.add_command(label="🗑️ Hapus", command=lambda: hapus_supplier())
        
        def popup_menu(event):
            context_menu.post(event.x_root, event.y_root)
        
        tree.bind('<Button-3>', popup_menu)
        
        def edit_supplier():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Peringatan", "Pilih supplier yang akan diedit!")
                return
            
            item = tree.item(selected)
            values = item['values']
            
            # Open edit window
            edit_supplier_window(values[1])  # id_supplier is at index 1
        
        def hapus_supplier():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Peringatan", "Pilih supplier yang akan dihapus!")
                return
            
            item = tree.item(selected)
            id_supplier = item['values'][1]  # id_supplier is at index 1
            
            if messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus supplier {id_supplier}?"):
                connection = self.get_connection()
                if connection is None:
                    return
                    
                cursor = connection.cursor()
                
                try:
                    cursor.execute("DELETE FROM supplier WHERE id_supplier=%s", (id_supplier,))
                    connection.commit()
                    messagebox.showinfo("Sukses", "✅ Data supplier berhasil dihapus!")
                    refresh_table()
                except Error as e:
                    messagebox.showerror("Database Error", f"Error deleting supplier: {e}")
                finally:
                    cursor.close()
                    connection.close()
        
        def edit_supplier_window(id_supplier):
            """Window untuk edit supplier"""
            # Get current data
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute("SELECT * FROM supplier WHERE id_supplier=%s", (id_supplier,))
                supplier = cursor.fetchone()
                
                if not supplier:
                    messagebox.showerror("Error", "Data supplier tidak ditemukan!")
                    return
            except Error as e:
                messagebox.showerror("Database Error", f"Error fetching supplier data: {e}")
                return
            finally:
                cursor.close()
                connection.close()
            
            edit_window = tk.Toplevel(self.root)
            edit_window.title("✏️ Edit Supplier")
            edit_window.geometry("500x300")
            edit_window.resizable(False, False)
            
            tk.Label(edit_window, text="✏️ EDIT DATA SUPPLIER", font=('Arial', 14, 'bold')).pack(pady=10)
            
            form_frame = tk.Frame(edit_window)
            form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            tk.Label(form_frame, text="🏷️ ID Supplier", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
            id_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            id_entry_edit.insert(0, supplier[0])
            id_entry_edit.config(state='readonly')
            id_entry_edit.grid(row=0, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="👤 Nama Supplier", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
            nama_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            nama_entry_edit.insert(0, supplier[1])
            nama_entry_edit.grid(row=1, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="📞 Kontak", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
            kontak_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            kontak_entry_edit.insert(0, supplier[2] or "")
            kontak_entry_edit.grid(row=2, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="🏠 Alamat", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='e')
            alamat_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            alamat_entry_edit.insert(0, supplier[3] or "")
            alamat_entry_edit.grid(row=3, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="📝 Keterangan", font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='e')
            keterangan_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            keterangan_entry_edit.insert(0, supplier[4] or "")
            keterangan_entry_edit.grid(row=4, column=1, padx=5, pady=5, sticky='w')
            
            def simpan_perubahan():
                nama = nama_entry_edit.get()
                kontak = kontak_entry_edit.get()
                alamat = alamat_entry_edit.get()
                keterangan = keterangan_entry_edit.get()
                
                if not nama:
                    messagebox.showerror("Error", "Nama supplier harus diisi!")
                    return
                
                connection = self.get_connection()
                if connection is None:
                    return
                    
                cursor = connection.cursor()
                
                try:
                    cursor.execute(
                        "UPDATE supplier SET nama_supplier=%s, kontak=%s, alamat=%s, keterangan=%s WHERE id_supplier=%s",
                        (nama, kontak, alamat, keterangan, id_supplier)
                    )
                    connection.commit()
                    messagebox.showinfo("Sukses", "✅ Data supplier berhasil diupdate!")
                    edit_window.destroy()
                    refresh_table()
                except Error as e:
                    messagebox.showerror("Database Error", f"Error updating supplier: {e}")
                finally:
                    cursor.close()
                    connection.close()
            
            button_frame = tk.Frame(edit_window)
            button_frame.pack(pady=10)
            
            tk.Button(button_frame, text="💾 Simpan", font=('Arial', 10, 'bold'),
                     bg='#3498db', fg='white', command=simpan_perubahan).pack(side=tk.LEFT, padx=10)
            tk.Button(button_frame, text="❌ Batal", font=('Arial', 10),
                     command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
        
        # Initial load
        refresh_table()

    def setup_customer_tab(self, parent):
        """Setup tab data customer"""
        # Header
        header_frame = tk.Frame(parent, bg='#f0f0f0')
        header_frame.pack(fill=tk.X, padx=20, pady=10)
        
        logo_label = tk.Label(header_frame, text="👥", font=('Arial', 24), 
                             bg='#f0f0f0')
        logo_label.pack(side=tk.LEFT, padx=(0, 10))
        
        header = tk.Label(header_frame, text="DATA CUSTOMER", font=('Arial', 16, 'bold'), bg='#f0f0f0')
        header.pack(side=tk.LEFT)
        
        # Form input
        form_frame = tk.Frame(parent)
        form_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(form_frame, text="🏷️ ID Customer", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        id_entry = tk.Entry(form_frame, font=('Arial', 10))
        id_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="👤 Nama Customer", font=('Arial', 10)).grid(row=0, column=2, padx=5, pady=5, sticky='e')
        nama_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        nama_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="📞 Kontak", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        kontak_entry = tk.Entry(form_frame, font=('Arial', 10))
        kontak_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="🏠 Alamat", font=('Arial', 10)).grid(row=1, column=2, padx=5, pady=5, sticky='e')
        alamat_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        alamat_entry.grid(row=1, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="📝 Keterangan", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        keterangan_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        keterangan_entry.grid(row=2, column=1, columnspan=3, padx=5, pady=5, sticky='we')
        
        # Buttons
        button_frame = tk.Frame(parent)
        button_frame.pack(fill=tk.X, padx=20, pady=5)
        
        def tambah_customer():
            id_customer = id_entry.get()
            nama = nama_entry.get()
            kontak = kontak_entry.get()
            alamat = alamat_entry.get()
            keterangan = keterangan_entry.get()
            
            if not id_customer or not nama:
                messagebox.showerror("Error", "ID Customer dan Nama harus diisi!")
                return
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute(
                    "INSERT INTO customer (id_customer, nama_customer, kontak, alamat, keterangan) VALUES (%s, %s, %s, %s, %s)",
                    (id_customer, nama, kontak, alamat, keterangan)
                )
                connection.commit()
                messagebox.showinfo("Sukses", "✅ Data customer berhasil ditambahkan!")
                refresh_table()
                # Clear form
                id_entry.delete(0, tk.END)
                nama_entry.delete(0, tk.END)
                kontak_entry.delete(0, tk.END)
                alamat_entry.delete(0, tk.END)
                keterangan_entry.delete(0, tk.END)
            except Error as e:
                if "Duplicate entry" in str(e):
                    messagebox.showerror("Error", "❌ ID Customer sudah ada!")
                else:
                    messagebox.showerror("Database Error", f"Error adding customer: {e}")
            finally:
                cursor.close()
                connection.close()
        
        tambah_btn = tk.Button(button_frame, text="➕ Tambah Customer", font=('Arial', 10, 'bold'),
                              bg='#27ae60', fg='white', command=tambah_customer)
        tambah_btn.pack(side=tk.LEFT, padx=5)
        
        # Search
        search_frame = tk.Frame(parent)
        search_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(search_frame, text="🔍 Search:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        search_entry = tk.Entry(search_frame, font=('Arial', 10), width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        def on_search(*args):
            refresh_table(search_entry.get())
        
        search_entry.bind('<KeyRelease>', on_search)
        
        # Table
        table_frame = tk.Frame(parent)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ('NO', 'ID Customer', 'Nama Customer', 'Kontak', 'Alamat', 'Keterangan')
        tree = ttk.Treeview(table_frame, columns=columns, show='headings')
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column('Nama Customer', width=150)
        tree.column('Alamat', width=150)
        tree.column('Keterangan', width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        def refresh_table(search_term=""):
            # Clear existing data
            for item in tree.get_children():
                tree.delete(item)
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                if search_term:
                    cursor.execute(
                        "SELECT * FROM customer WHERE id_customer LIKE %s OR nama_customer LIKE %s OR kontak LIKE %s OR alamat LIKE %s OR keterangan LIKE %s",
                        (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%')
                    )
                else:
                    cursor.execute("SELECT * FROM customer")
                
                rows = cursor.fetchall()
                
                for i, row in enumerate(rows, 1):
                    tree.insert('', tk.END, values=(
                        i, row[0], row[1], row[2], row[3], row[4]
                    ))
            except Error as e:
                messagebox.showerror("Database Error", f"Error fetching customers: {e}")
            finally:
                cursor.close()
                connection.close()
        
        # Context menu for edit/delete
        context_menu = tk.Menu(tree, tearoff=0)
        context_menu.add_command(label="✏️ Edit", command=lambda: edit_customer())
        context_menu.add_command(label="🗑️ Hapus", command=lambda: hapus_customer())
        
        def popup_menu(event):
            context_menu.post(event.x_root, event.y_root)
        
        tree.bind('<Button-3>', popup_menu)
        
        def edit_customer():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Peringatan", "Pilih customer yang akan diedit!")
                return
            
            item = tree.item(selected)
            values = item['values']
            
            # Open edit window
            edit_customer_window(values[1])  # id_customer is at index 1
        
        def hapus_customer():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Peringatan", "Pilih customer yang akan dihapus!")
                return
            
            item = tree.item(selected)
            id_customer = item['values'][1]  # id_customer is at index 1
            
            if messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus customer {id_customer}?"):
                connection = self.get_connection()
                if connection is None:
                    return
                    
                cursor = connection.cursor()
                
                try:
                    cursor.execute("DELETE FROM customer WHERE id_customer=%s", (id_customer,))
                    connection.commit()
                    messagebox.showinfo("Sukses", "✅ Data customer berhasil dihapus!")
                    refresh_table()
                except Error as e:
                    messagebox.showerror("Database Error", f"Error deleting customer: {e}")
                finally:
                    cursor.close()
                    connection.close()
        
        def edit_customer_window(id_customer):
            """Window untuk edit customer"""
            # Get current data
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute("SELECT * FROM customer WHERE id_customer=%s", (id_customer,))
                customer = cursor.fetchone()
                
                if not customer:
                    messagebox.showerror("Error", "Data customer tidak ditemukan!")
                    return
            except Error as e:
                messagebox.showerror("Database Error", f"Error fetching customer data: {e}")
                return
            finally:
                cursor.close()
                connection.close()
            
            edit_window = tk.Toplevel(self.root)
            edit_window.title("✏️ Edit Customer")
            edit_window.geometry("500x300")
            edit_window.resizable(False, False)
            
            tk.Label(edit_window, text="✏️ EDIT DATA CUSTOMER", font=('Arial', 14, 'bold')).pack(pady=10)
            
            form_frame = tk.Frame(edit_window)
            form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            tk.Label(form_frame, text="🏷️ ID Customer", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
            id_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            id_entry_edit.insert(0, customer[0])
            id_entry_edit.config(state='readonly')
            id_entry_edit.grid(row=0, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="👤 Nama Customer", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
            nama_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            nama_entry_edit.insert(0, customer[1])
            nama_entry_edit.grid(row=1, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="📞 Kontak", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
            kontak_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            kontak_entry_edit.insert(0, customer[2] or "")
            kontak_entry_edit.grid(row=2, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="🏠 Alamat", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='e')
            alamat_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            alamat_entry_edit.insert(0, customer[3] or "")
            alamat_entry_edit.grid(row=3, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="📝 Keterangan", font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='e')
            keterangan_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            keterangan_entry_edit.insert(0, customer[4] or "")
            keterangan_entry_edit.grid(row=4, column=1, padx=5, pady=5, sticky='w')
            
            def simpan_perubahan():
                nama = nama_entry_edit.get()
                kontak = kontak_entry_edit.get()
                alamat = alamat_entry_edit.get()
                keterangan = keterangan_entry_edit.get()
                
                if not nama:
                    messagebox.showerror("Error", "Nama customer harus diisi!")
                    return
                
                connection = self.get_connection()
                if connection is None:
                    return
                    
                cursor = connection.cursor()
                
                try:
                    cursor.execute(
                        "UPDATE customer SET nama_customer=%s, kontak=%s, alamat=%s, keterangan=%s WHERE id_customer=%s",
                        (nama, kontak, alamat, keterangan, id_customer)
                    )
                    connection.commit()
                    messagebox.showinfo("Sukses", "✅ Data customer berhasil diupdate!")
                    edit_window.destroy()
                    refresh_table()
                except Error as e:
                    messagebox.showerror("Database Error", f"Error updating customer: {e}")
                finally:
                    cursor.close()
                    connection.close()
            
            button_frame = tk.Frame(edit_window)
            button_frame.pack(pady=10)
            
            tk.Button(button_frame, text="💾 Simpan", font=('Arial', 10, 'bold'),
                     bg='#3498db', fg='white', command=simpan_perubahan).pack(side=tk.LEFT, padx=10)
            tk.Button(button_frame, text="❌ Batal", font=('Arial', 10),
                     command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
        
        # Initial load
        refresh_table()

    def show_transaksi(self):
        """Menampilkan menu transaksi dengan CRUD lengkap dan fitur cetak"""
        self.clear_content_area()
        
        # Header dengan logo
        header_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        logo_label = tk.Label(header_frame, text="💰", font=('Arial', 24), 
                             bg='#f0f0f0')
        logo_label.pack(side=tk.LEFT, padx=(0, 10))
        
        header = tk.Label(header_frame, text="TRANSAKSI PEMASUKAN DAN PENGELUARAN", 
                         font=('Arial', 18, 'bold'), bg='#f0f0f0')
        header.pack(side=tk.LEFT)
        
        # Form input
        form_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        form_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Tanggal
        tk.Label(form_frame, text="📅 Tanggal", font=('Arial', 10), bg='#f0f0f0').grid(row=0, column=0, padx=5, pady=5, sticky='e')
        tanggal_entry = tk.Entry(form_frame, font=('Arial', 10))
        tanggal_entry.insert(0, datetime.datetime.now().strftime('%Y-%m-%d'))
        tanggal_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Jenis Transaksi
        tk.Label(form_frame, text="💰 Jenis", font=('Arial', 10), bg='#f0f0f0').grid(row=0, column=2, padx=5, pady=5, sticky='e')
        jenis_var = tk.StringVar()
        jenis_combo = ttk.Combobox(form_frame, textvariable=jenis_var, values=['pemasukan', 'pengeluaran'], font=('Arial', 10), state='readonly')
        jenis_combo.grid(row=0, column=3, padx=5, pady=5)
        
        # Kategori
        tk.Label(form_frame, text="📂 Kategori", font=('Arial', 10), bg='#f0f0f0').grid(row=1, column=0, padx=5, pady=5, sticky='e')
        kategori_entry = tk.Entry(form_frame, font=('Arial', 10))
        kategori_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Nominal
        tk.Label(form_frame, text="💵 Nominal", font=('Arial', 10), bg='#f0f0f0').grid(row=1, column=2, padx=5, pady=5, sticky='e')
        nominal_entry = tk.Entry(form_frame, font=('Arial', 10))
        nominal_entry.grid(row=1, column=3, padx=5, pady=5)
        
        # Keterangan
        tk.Label(form_frame, text="📝 Keterangan", font=('Arial', 10), bg='#f0f0f0').grid(row=2, column=0, padx=5, pady=5, sticky='e')
        keterangan_entry = tk.Entry(form_frame, font=('Arial', 10), width=50)
        keterangan_entry.grid(row=2, column=1, columnspan=3, padx=5, pady=5, sticky='we')
        
        # Buttons
        button_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        button_frame.pack(fill=tk.X, padx=20, pady=5)
        
        def tambah_transaksi():
            tanggal = tanggal_entry.get()
            jenis = jenis_var.get()
            kategori = kategori_entry.get()
            nominal = nominal_entry.get()
            keterangan = keterangan_entry.get()
            
            if not tanggal or not jenis or not nominal:
                messagebox.showerror("Error", "Tanggal, Jenis, dan Nominal harus diisi!")
                return
            
            # Validasi format tanggal
            try:
                datetime.datetime.strptime(tanggal, '%Y-%m-%d')
            except ValueError:
                messagebox.showerror("Error", "Format tanggal tidak valid! Gunakan format YYYY-MM-DD")
                return
            
            try:
                nominal = int(nominal)
            except ValueError:
                messagebox.showerror("Error", "Nominal harus angka!")
                return
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute(
                    "INSERT INTO transaksi (tanggal, jenis, kategori, nominal, keterangan) VALUES (%s, %s, %s, %s, %s)",
                    (tanggal, jenis, kategori, nominal, keterangan)
                )
                connection.commit()
                messagebox.showinfo("Sukses", "✅ Transaksi berhasil ditambahkan!")
                refresh_table()
                # Clear form
                kategori_entry.delete(0, tk.END)
                nominal_entry.delete(0, tk.END)
                keterangan_entry.delete(0, tk.END)
            except Error as e:
                messagebox.showerror("Database Error", f"Error adding transaction: {e}")
            finally:
                cursor.close()
                connection.close()
        
        tambah_btn = tk.Button(button_frame, text="➕ Tambah Transaksi", font=('Arial', 10, 'bold'),
                              bg='#27ae60', fg='white', command=tambah_transaksi)
        tambah_btn.pack(side=tk.LEFT, padx=5)
        
        # Cetak PDF Button
        cetak_pdf_btn = tk.Button(button_frame, text="📄 Cetak PDF", font=('Arial', 10, 'bold'),
                                 bg='#e74c3c', fg='white', command=self.cetak_transaksi_pdf)
        cetak_pdf_btn.pack(side=tk.LEFT, padx=5)
        
        # Print Button
        print_btn = tk.Button(button_frame, text="🖨️ Print", font=('Arial', 10, 'bold'),
                             bg='#3498db', fg='white', command=self.cetak_transaksi_print)
        print_btn.pack(side=tk.LEFT, padx=5)
        
        # Search
        search_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        search_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(search_frame, text="🔍 Search:", font=('Arial', 10), bg='#f0f0f0').pack(side=tk.LEFT, padx=5)
        search_entry = tk.Entry(search_frame, font=('Arial', 10), width=30)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        def on_search(*args):
            refresh_table(search_entry.get())
        
        search_entry.bind('<KeyRelease>', on_search)
        
        # Table
        table_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ('NO', 'Tanggal', 'Jenis', 'Kategori', 'Nominal', 'Keterangan')
        tree = ttk.Treeview(table_frame, columns=columns, show='headings')
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column('Kategori', width=150)
        tree.column('Keterangan', width=200)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        def refresh_table(search_term=""):
            # Clear existing data
            for item in tree.get_children():
                tree.delete(item)
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                if search_term:
                    cursor.execute(
                        "SELECT * FROM transaksi WHERE tanggal LIKE %s OR jenis LIKE %s OR kategori LIKE %s OR keterangan LIKE %s",
                        (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%')
                    )
                else:
                    cursor.execute("SELECT * FROM transaksi ORDER BY tanggal DESC, id DESC")
                
                rows = cursor.fetchall()
                
                for i, row in enumerate(rows, 1):
                    # Format nominal dengan separator ribuan
                    nominal_formatted = f"Rp {row[4]:,}"
                    tree.insert('', tk.END, values=(
                        i, row[1], row[2], row[3], nominal_formatted, row[5]
                    ))
            except Error as e:
                messagebox.showerror("Database Error", f"Error fetching transactions: {e}")
            finally:
                cursor.close()
                connection.close()
        
        # Context menu for edit/delete
        context_menu = tk.Menu(tree, tearoff=0)
        context_menu.add_command(label="✏️ Edit", command=lambda: edit_transaksi())
        context_menu.add_command(label="🗑️ Hapus", command=lambda: hapus_transaksi())
        
        def popup_menu(event):
            context_menu.post(event.x_root, event.y_root)
        
        tree.bind('<Button-3>', popup_menu)
        
        def edit_transaksi():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Peringatan", "Pilih transaksi yang akan diedit!")
                return
            
            item = tree.item(selected)
            values = item['values']
            
            # Get transaction ID from database
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute("SELECT * FROM transaksi WHERE tanggal=%s AND jenis=%s AND nominal=%s", 
                              (values[1], values[2], int(values[4].replace('Rp', '').replace(',', '').strip())))
                transaksi = cursor.fetchone()
                
                if transaksi:
                    edit_transaksi_window(transaksi[0])  # ID transaksi
            except Error as e:
                messagebox.showerror("Database Error", f"Error fetching transaction: {e}")
            finally:
                cursor.close()
                connection.close()
        
        def hapus_transaksi():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Peringatan", "Pilih transaksi yang akan dihapus!")
                return
            
            item = tree.item(selected)
            values = item['values']
            
            # Get transaction ID from database
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute("SELECT * FROM transaksi WHERE tanggal=%s AND jenis=%s AND nominal=%s", 
                              (values[1], values[2], int(values[4].replace('Rp', '').replace(',', '').strip())))
                transaksi = cursor.fetchone()
                
                if transaksi and messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus transaksi ini?"):
                    cursor.execute("DELETE FROM transaksi WHERE id=%s", (transaksi[0],))
                    connection.commit()
                    messagebox.showinfo("Sukses", "✅ Transaksi berhasil dihapus!")
                    refresh_table()
            except Error as e:
                messagebox.showerror("Database Error", f"Error deleting transaction: {e}")
            finally:
                cursor.close()
                connection.close()
        
        def edit_transaksi_window(transaksi_id):
            """Window untuk edit transaksi"""
            # Get current data
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute("SELECT * FROM transaksi WHERE id=%s", (transaksi_id,))
                transaksi = cursor.fetchone()
                
                if not transaksi:
                    messagebox.showerror("Error", "Data transaksi tidak ditemukan!")
                    return
            except Error as e:
                messagebox.showerror("Database Error", f"Error fetching transaction data: {e}")
                return
            finally:
                cursor.close()
                connection.close()
            
            edit_window = tk.Toplevel(self.root)
            edit_window.title("✏️ Edit Transaksi")
            edit_window.geometry("500x350")
            edit_window.resizable(False, False)
            
            tk.Label(edit_window, text="✏️ EDIT DATA TRANSAKSI", font=('Arial', 14, 'bold')).pack(pady=10)
            
            form_frame = tk.Frame(edit_window)
            form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            # Tanggal
            tk.Label(form_frame, text="📅 Tanggal", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
            tanggal_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            tanggal_entry_edit.insert(0, transaksi[1])
            tanggal_entry_edit.grid(row=0, column=1, padx=5, pady=5, sticky='w')
            
            # Jenis Transaksi
            tk.Label(form_frame, text="💰 Jenis", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
            jenis_var_edit = tk.StringVar(value=transaksi[2])
            jenis_combo_edit = ttk.Combobox(form_frame, textvariable=jenis_var_edit, 
                                           values=['pemasukan', 'pengeluaran'], 
                                           font=('Arial', 10), state='readonly')
            jenis_combo_edit.grid(row=1, column=1, padx=5, pady=5, sticky='w')
            
            # Kategori
            tk.Label(form_frame, text="📂 Kategori", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
            kategori_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            kategori_entry_edit.insert(0, transaksi[3] or "")
            kategori_entry_edit.grid(row=2, column=1, padx=5, pady=5, sticky='w')
            
            # Nominal
            tk.Label(form_frame, text="💵 Nominal", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='e')
            nominal_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            nominal_entry_edit.insert(0, str(transaksi[4]))
            nominal_entry_edit.grid(row=3, column=1, padx=5, pady=5, sticky='w')
            
            # Keterangan
            tk.Label(form_frame, text="📝 Keterangan", font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='e')
            keterangan_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            keterangan_entry_edit.insert(0, transaksi[5] or "")
            keterangan_entry_edit.grid(row=4, column=1, padx=5, pady=5, sticky='w')
            
            def simpan_perubahan():
                tanggal = tanggal_entry_edit.get()
                jenis = jenis_var_edit.get()
                kategori = kategori_entry_edit.get()
                nominal = nominal_entry_edit.get()
                keterangan = keterangan_entry_edit.get()
                
                if not tanggal or not jenis or not nominal:
                    messagebox.showerror("Error", "Tanggal, Jenis, dan Nominal harus diisi!")
                    return
                
                # Validasi format tanggal
                try:
                    datetime.datetime.strptime(tanggal, '%Y-%m-%d')
                except ValueError:
                    messagebox.showerror("Error", "Format tanggal tidak valid! Gunakan format YYYY-MM-DD")
                    return
                
                try:
                    nominal = int(nominal)
                except ValueError:
                    messagebox.showerror("Error", "Nominal harus angka!")
                    return
                
                connection = self.get_connection()
                if connection is None:
                    return
                    
                cursor = connection.cursor()
                
                try:
                    cursor.execute(
                        "UPDATE transaksi SET tanggal=%s, jenis=%s, kategori=%s, nominal=%s, keterangan=%s WHERE id=%s",
                        (tanggal, jenis, kategori, nominal, keterangan, transaksi_id)
                    )
                    connection.commit()
                    messagebox.showinfo("Sukses", "✅ Transaksi berhasil diupdate!")
                    edit_window.destroy()
                    refresh_table()
                except Error as e:
                    messagebox.showerror("Database Error", f"Error updating transaction: {e}")
                finally:
                    cursor.close()
                    connection.close()
            
            button_frame = tk.Frame(edit_window)
            button_frame.pack(pady=10)
            
            tk.Button(button_frame, text="💾 Simpan", font=('Arial', 10, 'bold'),
                     bg='#3498db', fg='white', command=simpan_perubahan).pack(side=tk.LEFT, padx=10)
            tk.Button(button_frame, text="❌ Batal", font=('Arial', 10),
                     command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
        
        # Initial load
        refresh_table()

    def cetak_transaksi_pdf(self):
        """Mencetak laporan transaksi ke PDF"""
        try:
            # Get all transactions
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            cursor.execute("SELECT * FROM transaksi ORDER BY tanggal DESC")
            transactions = cursor.fetchall()
            cursor.close()
            connection.close()
            
            if not transactions:
                messagebox.showwarning("Peringatan", "Tidak ada data transaksi untuk dicetak!")
                return
            
            # Create PDF
            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                title="Simpan Laporan Transaksi sebagai PDF"
            )
            
            if not file_path:
                return
            
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = styles['Heading1']
            normal_style = styles['Normal']
            
            # Title
            elements.append(Paragraph("LAPORAN TRANSAKSI KEUANGAN", title_style))
            elements.append(Paragraph("CV Victory Abadi Brothers", normal_style))
            elements.append(Paragraph(f"Tanggal Cetak: {datetime.datetime.now().strftime('%d-%m-%Y %H:%M')}", normal_style))
            elements.append(Spacer(1, 20))
            
            # Table data
            data = [['No', 'Tanggal', 'Jenis', 'Kategori', 'Nominal', 'Keterangan']]
            
            total_pemasukan = 0
            total_pengeluaran = 0
            
            for i, transaksi in enumerate(transactions, 1):
                nominal = transaksi[4]
                if transaksi[2] == 'pemasukan':
                    total_pemasukan += nominal
                else:
                    total_pengeluaran += nominal
                
                data.append([
                    str(i),
                    transaksi[1],
                    transaksi[2].title(),
                    transaksi[3] or '-',
                    f"Rp {nominal:,}",
                    transaksi[5] or '-'
                ])
            
            # Create table
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            elements.append(Spacer(1, 20))
            
            # Summary
            saldo = total_pemasukan - total_pengeluaran
            elements.append(Paragraph(f"Total Pemasukan: Rp {total_pemasukan:,}", normal_style))
            elements.append(Paragraph(f"Total Pengeluaran: Rp {total_pengeluaran:,}", normal_style))
            elements.append(Paragraph(f"Saldo: Rp {saldo:,}", styles['Heading2']))
            
            # Build PDF
            doc.build(elements)
            messagebox.showinfo("Sukses", f"✅ Laporan transaksi berhasil disimpan sebagai PDF!\n\nFile: {file_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mencetak PDF: {str(e)}")

    def cetak_transaksi_print(self):
        """Mencetak laporan transaksi ke printer"""
        try:
            # Create temporary PDF file
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
            temp_path = temp_file.name
            temp_file.close()
            
            # Get all transactions
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            cursor.execute("SELECT * FROM transaksi ORDER BY tanggal DESC")
            transactions = cursor.fetchall()
            cursor.close()
            connection.close()
            
            if not transactions:
                messagebox.showwarning("Peringatan", "Tidak ada data transaksi untuk dicetak!")
                return
            
            # Create PDF
            doc = SimpleDocTemplate(temp_path, pagesize=A4)
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = styles['Heading1']
            normal_style = styles['Normal']
            
            # Title
            elements.append(Paragraph("LAPORAN TRANSAKSI KEUANGAN", title_style))
            elements.append(Paragraph("CV Victory Abadi Brothers", normal_style))
            elements.append(Paragraph(f"Tanggal Cetak: {datetime.datetime.now().strftime('%d-%m-%Y %H:%M')}", normal_style))
            elements.append(Spacer(1, 20))
            
            # Table data
            data = [['No', 'Tanggal', 'Jenis', 'Kategori', 'Nominal', 'Keterangan']]
            
            total_pemasukan = 0
            total_pengeluaran = 0
            
            for i, transaksi in enumerate(transactions, 1):
                nominal = transaksi[4]
                if transaksi[2] == 'pemasukan':
                    total_pemasukan += nominal
                else:
                    total_pengeluaran += nominal
                
                data.append([
                    str(i),
                    transaksi[1],
                    transaksi[2].title(),
                    transaksi[3] or '-',
                    f"Rp {nominal:,}",
                    transaksi[5] or '-'
                ])
            
            # Create table
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            elements.append(Spacer(1, 20))
            
            # Summary
            saldo = total_pemasukan - total_pengeluaran
            elements.append(Paragraph(f"Total Pemasukan: Rp {total_pemasukan:,}", normal_style))
            elements.append(Paragraph(f"Total Pengeluaran: Rp {total_pengeluaran:,}", normal_style))
            elements.append(Paragraph(f"Saldo: Rp {saldo:,}", styles['Heading2']))
            
            # Build PDF
            doc.build(elements)
            
            # Print PDF
            if os.name == 'nt':  # Windows
                os.startfile(temp_path, "print")
            else:  # Linux and macOS
                subprocess.run(['lp', temp_path])
            
            messagebox.showinfo("Sukses", "✅ Laporan transaksi berhasil dikirim ke printer!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mencetak: {str(e)}")

    def show_laporan(self):
        """Menampilkan menu laporan dengan filter, grafik, dan fitur cetak"""
        self.clear_content_area()
        
        # Header dengan logo
        header_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        logo_label = tk.Label(header_frame, text="📈", font=('Arial', 24), 
                             bg='#f0f0f0')
        logo_label.pack(side=tk.LEFT, padx=(0, 10))
        
        header = tk.Label(header_frame, text="LAPORAN KEUANGAN", 
                         font=('Arial', 18, 'bold'), bg='#f0f0f0')
        header.pack(side=tk.LEFT)
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.content_area)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Tab 1: Data Transaksi
        transaksi_frame = ttk.Frame(notebook)
        notebook.add(transaksi_frame, text="📋 DATA TRANSAKSI")
        
        # Tab 2: Grafik Keuangan
        grafik_frame = ttk.Frame(notebook)
        notebook.add(grafik_frame, text="📊 GRAFIK KEUANGAN")
        
        # Setup each tab
        self.setup_laporan_transaksi_tab(transaksi_frame)
        self.setup_laporan_grafik_tab(grafik_frame)

    def setup_laporan_transaksi_tab(self, parent):
        """Setup tab data transaksi untuk laporan"""
        # Filter section
        filter_frame = tk.Frame(parent, bg='#f0f0f0')
        filter_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(filter_frame, text="🔍 Filter Laporan", font=('Arial', 12, 'bold'), bg='#f0f0f0').grid(row=0, column=0, columnspan=4, pady=5, sticky='w')
        
        # Tanggal Mulai
        tk.Label(filter_frame, text="📅 Mulai Tanggal", font=('Arial', 10), bg='#f0f0f0').grid(row=1, column=0, padx=5, pady=5, sticky='e')
        start_date = tk.Entry(filter_frame, font=('Arial', 10))
        start_date.insert(0, datetime.datetime.now().replace(day=1).strftime('%Y-%m-%d'))  # First day of current month
        start_date.grid(row=1, column=1, padx=5, pady=5)
        
        # Tanggal Sampai
        tk.Label(filter_frame, text="📅 Sampai Tanggal", font=('Arial', 10), bg='#f0f0f0').grid(row=1, column=2, padx=5, pady=5, sticky='e')
        end_date = tk.Entry(filter_frame, font=('Arial', 10))
        end_date.insert(0, datetime.datetime.now().strftime('%Y-%m-%d'))  # Current date
        end_date.grid(row=1, column=3, padx=5, pady=5)
        
        # Button Frame for Filter and Print
        button_filter_frame = tk.Frame(filter_frame, bg='#f0f0f0')
        button_filter_frame.grid(row=2, column=0, columnspan=4, padx=5, pady=5)
        
        def apply_filter():
            refresh_table(start_date.get(), end_date.get())
        
        filter_btn = tk.Button(button_filter_frame, text="🔍 Terapkan Filter", font=('Arial', 10, 'bold'),
                              bg='#3498db', fg='white', command=apply_filter)
        filter_btn.pack(side=tk.LEFT, padx=5)
        
        # Cetak PDF Button
        cetak_pdf_btn = tk.Button(button_filter_frame, text="📄 Cetak PDF", font=('Arial', 10, 'bold'),
                                 bg='#e74c3c', fg='white', command=lambda: self.cetak_laporan_pdf(start_date.get(), end_date.get()))
        cetak_pdf_btn.pack(side=tk.LEFT, padx=5)
        
        # Print Button
        print_btn = tk.Button(button_filter_frame, text="🖨️ Print", font=('Arial', 10, 'bold'),
                             bg='#f39c12', fg='white', command=lambda: self.cetak_laporan_print(start_date.get(), end_date.get()))
        print_btn.pack(side=tk.LEFT, padx=5)
        
        # Summary section
        summary_frame = tk.Frame(parent, bg='#f0f0f0')
        summary_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(summary_frame, text="📊 Ringkasan Laporan", font=('Arial', 12, 'bold'), bg='#f0f0f0').pack(anchor='w')
        
        total_pemasukan_label = tk.Label(summary_frame, text="💰 Total Pemasukan: Rp 0", font=('Arial', 10, 'bold'), 
                                        fg='#27ae60', bg='#f0f0f0')
        total_pemasukan_label.pack(anchor='w', pady=2)
        
        total_pengeluaran_label = tk.Label(summary_frame, text="💸 Total Pengeluaran: Rp 0", font=('Arial', 10, 'bold'), 
                                          fg='#e74c3c', bg='#f0f0f0')
        total_pengeluaran_label.pack(anchor='w', pady=2)
        
        saldo_label = tk.Label(summary_frame, text="💳 Saldo: Rp 0", font=('Arial', 11, 'bold'), 
                              bg='#f0f0f0')
        saldo_label.pack(anchor='w', pady=2)
        
        # Table
        table_frame = tk.Frame(parent, bg='#f0f0f0')
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ('NO', 'Tanggal', 'Jenis', 'Kategori', 'Nominal', 'Keterangan')
        tree = ttk.Treeview(table_frame, columns=columns, show='headings')
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column('Kategori', width=150)
        tree.column('Keterangan', width=200)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        def refresh_table(start="", end=""):
            # Clear existing data
            for item in tree.get_children():
                tree.delete(item)
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                query = "SELECT * FROM transaksi WHERE 1=1"
                params = []
                
                if start:
                    query += " AND tanggal >= %s"
                    params.append(start)
                
                if end:
                    query += " AND tanggal <= %s"
                    params.append(end)
                
                query += " ORDER BY tanggal DESC"
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                # Calculate totals
                total_pemasukan = 0
                total_pengeluaran = 0
                
                for i, row in enumerate(rows, 1):
                    # Format nominal dengan separator ribuan
                    nominal_formatted = f"Rp {row[4]:,}"
                    tree.insert('', tk.END, values=(
                        i, row[1], row[2], row[3], nominal_formatted, row[5]
                    ))
                    
                    # Calculate totals
                    if row[2] == 'pemasukan':
                        total_pemasukan += row[4]
                    else:
                        total_pengeluaran += row[4]
                
                # Update summary
                total_pemasukan_label.config(text=f"💰 Total Pemasukan: Rp {total_pemasukan:,}")
                total_pengeluaran_label.config(text=f"💸 Total Pengeluaran: Rp {total_pengeluaran:,}")
                saldo = total_pemasukan - total_pengeluaran
                saldo_color = '#27ae60' if saldo >= 0 else '#e74c3c'
                saldo_label.config(text=f"💳 Saldo: Rp {saldo:,}", fg=saldo_color)
                
            except Error as e:
                messagebox.showerror("Database Error", f"Error fetching report data: {e}")
            finally:
                cursor.close()
                connection.close()
        
        # Initial load with current month
        refresh_table(start_date.get(), end_date.get())

    def setup_laporan_grafik_tab(self, parent):
        """Setup tab grafik untuk laporan"""
        # Filter section
        filter_frame = tk.Frame(parent, bg='#f0f0f0')
        filter_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(filter_frame, text="📊 Pilih Jenis Grafik", font=('Arial', 12, 'bold'), bg='#f0f0f0').pack(anchor='w')
        
        # Chart type selection
        chart_type_var = tk.StringVar(value="bulanan")
        chart_frame = tk.Frame(filter_frame, bg='#f0f0f0')
        chart_frame.pack(fill=tk.X, pady=5)
        
        ttk.Radiobutton(chart_frame, text="Grafik Bulanan", variable=chart_type_var, 
                       value="bulanan", command=lambda: refresh_chart()).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(chart_frame, text="Grafik Kategori", variable=chart_type_var, 
                       value="kategori", command=lambda: refresh_chart()).pack(side=tk.LEFT, padx=10)
        
        # Period selection
        period_frame = tk.Frame(filter_frame, bg='#f0f0f0')
        period_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(period_frame, text="Periode:", font=('Arial', 10), bg='#f0f0f0').pack(side=tk.LEFT, padx=5)
        
        period_var = tk.StringVar(value="6bulan")
        ttk.Combobox(period_frame, textvariable=period_var, 
                    values=["3bulan", "6bulan", "1tahun"], 
                    state="readonly", width=10).pack(side=tk.LEFT, padx=5)
        
        def refresh_chart():
            chart_type = chart_type_var.get()
            period = period_var.get()
            
            # Clear existing chart
            for widget in chart_container.winfo_children():
                widget.destroy()
            
            if chart_type == "bulanan":
                self.create_monthly_chart(chart_container, period)
            else:
                self.create_category_chart(chart_container, period)
        
        refresh_btn = tk.Button(filter_frame, text="🔄 Refresh Grafik", font=('Arial', 10, 'bold'),
                              bg='#3498db', fg='white', command=refresh_chart)
        refresh_btn.pack(pady=5)
        
        # Chart container
        chart_container = tk.Frame(parent, bg='white', relief='sunken', bd=1)
        chart_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Initial chart load
        self.create_monthly_chart(chart_container, "6bulan")

    def create_monthly_chart(self, parent, period):
        """Membuat grafik bulanan"""
        try:
            # Get data based on period
            months_back = 6
            if period == "3bulan":
                months_back = 3
            elif period == "1tahun":
                months_back = 12
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            months = []
            pemasukan_data = []
            pengeluaran_data = []
            
            for i in range(months_back-1, -1, -1):
                month = (datetime.datetime.now().replace(day=1) - datetime.timedelta(days=30*i)).strftime('%Y-%m')
                months.append(datetime.datetime.strptime(month, '%Y-%m').strftime('%b %Y'))
                
                # Get pemasukan for this month
                cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE tanggal LIKE %s AND jenis='pemasukan'", (f"{month}%",))
                pemasukan = cursor.fetchone()[0] or 0
                pemasukan_data.append(pemasukan)
                
                # Get pengeluaran for this month
                cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE tanggal LIKE %s AND jenis='pengeluaran'", (f"{month}%",))
                pengeluaran = cursor.fetchone()[0] or 0
                pengeluaran_data.append(pengeluaran)
            
            cursor.close()
            connection.close()
            
            # Create matplotlib figure
            fig = Figure(figsize=(10, 6), dpi=100)
            ax = fig.add_subplot(111)
            
            x = np.arange(len(months))
            width = 0.35
            
            bars1 = ax.bar(x - width/2, pemasukan_data, width, label='Pemasukan', color='#27ae60')
            bars2 = ax.bar(x + width/2, pengeluaran_data, width, label='Pengeluaran', color='#e74c3c')
            
            ax.set_xlabel('Bulan')
            ax.set_ylabel('Nominal (Rp)')
            ax.set_title(f'Grafik Pemasukan dan Pengeluaran {months_back} Bulan Terakhir')
            ax.set_xticks(x)
            ax.set_xticklabels(months, rotation=45)
            ax.legend()
            
            # Format y-axis labels
            def format_currency(x, pos):
                if x >= 1e6:
                    return f'Rp {x/1e6:.1f}M'
                elif x >= 1e3:
                    return f'Rp {x/1e3:.0f}K'
                else:
                    return f'Rp {x:.0f}'
            
            ax.yaxis.set_major_formatter(plt.FuncFormatter(format_currency))
            
            # Add value labels on bars
            for bar in bars1:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'Rp {height/1e6:.1f}M' if height >= 1e6 else f'Rp {height/1e3:.0f}K',
                           ha='center', va='bottom', fontsize=8)
            
            for bar in bars2:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'Rp {height/1e6:.1f}M' if height >= 1e6 else f'Rp {height/1e3:.0f}K',
                           ha='center', va='bottom', fontsize=8)
            
            fig.tight_layout()
            
            # Embed the figure in tkinter
            canvas = FigureCanvasTkAgg(fig, parent)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
        except Exception as e:
            # Show error message if chart cannot be created
            error_label = tk.Label(parent, text=f"Error creating chart: {str(e)}", 
                                  font=('Arial', 10), bg='white', fg='red')
            error_label.pack(expand=True)

    def create_category_chart(self, parent, period):
        """Membuat grafik berdasarkan kategori"""
        try:
            # Calculate date range based on period
            if period == "3bulan":
                start_date = (datetime.datetime.now() - datetime.timedelta(days=90)).strftime('%Y-%m-%d')
            elif period == "6bulan":
                start_date = (datetime.datetime.now() - datetime.timedelta(days=180)).strftime('%Y-%m-%d')
            else:  # 1tahun
                start_date = (datetime.datetime.now() - datetime.timedelta(days=365)).strftime('%Y-%m-%d')
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            # Get expense categories
            cursor.execute("""
                SELECT kategori, SUM(nominal) as total 
                FROM transaksi 
                WHERE jenis='pengeluaran' AND tanggal >= %s AND kategori IS NOT NULL AND kategori != ''
                GROUP BY kategori 
                ORDER BY total DESC
                LIMIT 10
            """, (start_date,))
            
            categories = []
            amounts = []
            
            for row in cursor.fetchall():
                categories.append(row[0] or 'Lainnya')
                amounts.append(row[1])
            
            cursor.close()
            connection.close()
            
            if not categories:
                # Show message if no data
                no_data_label = tk.Label(parent, text="Tidak ada data pengeluaran untuk periode yang dipilih", 
                                       font=('Arial', 12), bg='white')
                no_data_label.pack(expand=True)
                return
            
            # Create matplotlib figure
            fig = Figure(figsize=(10, 6), dpi=100)
            ax = fig.add_subplot(111)
            
            # Create pie chart
            colors = plt.cm.Set3(np.linspace(0, 1, len(categories)))
            wedges, texts, autotexts = ax.pie(amounts, labels=categories, autopct='%1.1f%%', 
                                            colors=colors, startangle=90)
            
            ax.set_title(f'Grafik Pengeluaran Berdasarkan Kategori\n(Periode: {period})')
            
            # Improve appearance
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
            
            fig.tight_layout()
            
            # Embed the figure in tkinter
            canvas = FigureCanvasTkAgg(fig, parent)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
        except Exception as e:
            # Show error message if chart cannot be created
            error_label = tk.Label(parent, text=f"Error creating chart: {str(e)}", 
                                  font=('Arial', 10), bg='white', fg='red')
            error_label.pack(expand=True)

    def cetak_laporan_pdf(self, start_date, end_date):
        """Mencetak laporan keuangan ke PDF berdasarkan filter"""
        try:
            # Get filtered transactions
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            query = "SELECT * FROM transaksi WHERE 1=1"
            params = []
            
            if start_date:
                query += " AND tanggal >= %s"
                params.append(start_date)
            
            if end_date:
                query += " AND tanggal <= %s"
                params.append(end_date)
            
            query += " ORDER BY tanggal DESC"
            
            cursor.execute(query, params)
            transactions = cursor.fetchall()
            cursor.close()
            connection.close()
            
            if not transactions:
                messagebox.showwarning("Peringatan", "Tidak ada data transaksi untuk periode yang dipilih!")
                return
            
            # Create PDF
            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                title="Simpan Laporan Keuangan sebagai PDF"
            )
            
            if not file_path:
                return
            
            doc = SimpleDocTemplate(file_path, pagesize=A4)
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = styles['Heading1']
            normal_style = styles['Normal']
            
            # Title
            elements.append(Paragraph("LAPORAN KEUANGAN", title_style))
            elements.append(Paragraph("CV Victory Abadi Brothers", normal_style))
            elements.append(Paragraph(f"Periode: {start_date} hingga {end_date}", normal_style))
            elements.append(Paragraph(f"Tanggal Cetak: {datetime.datetime.now().strftime('%d-%m-%Y %H:%M')}", normal_style))
            elements.append(Spacer(1, 20))
            
            # Table data
            data = [['No', 'Tanggal', 'Jenis', 'Kategori', 'Nominal', 'Keterangan']]
            
            total_pemasukan = 0
            total_pengeluaran = 0
            
            for i, transaksi in enumerate(transactions, 1):
                nominal = transaksi[4]
                if transaksi[2] == 'pemasukan':
                    total_pemasukan += nominal
                else:
                    total_pengeluaran += nominal
                
                data.append([
                    str(i),
                    transaksi[1],
                    transaksi[2].title(),
                    transaksi[3] or '-',
                    f"Rp {nominal:,}",
                    transaksi[5] or '-'
                ])
            
            # Create table
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            elements.append(Spacer(1, 20))
            
            # Summary
            saldo = total_pemasukan - total_pengeluaran
            elements.append(Paragraph("RINGKASAN KEUANGAN", styles['Heading2']))
            elements.append(Paragraph(f"Total Pemasukan: Rp {total_pemasukan:,}", normal_style))
            elements.append(Paragraph(f"Total Pengeluaran: Rp {total_pengeluaran:,}", normal_style))
            elements.append(Paragraph(f"Saldo: Rp {saldo:,}", styles['Heading2']))
            
            # Build PDF
            doc.build(elements)
            messagebox.showinfo("Sukses", f"✅ Laporan keuangan berhasil disimpan sebagai PDF!\n\nFile: {file_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mencetak PDF: {str(e)}")

    def cetak_laporan_print(self, start_date, end_date):
        """Mencetak laporan keuangan ke printer berdasarkan filter"""
        try:
            # Create temporary PDF file
            temp_file = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
            temp_path = temp_file.name
            temp_file.close()
            
            # Get filtered transactions
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            query = "SELECT * FROM transaksi WHERE 1=1"
            params = []
            
            if start_date:
                query += " AND tanggal >= %s"
                params.append(start_date)
            
            if end_date:
                query += " AND tanggal <= %s"
                params.append(end_date)
            
            query += " ORDER BY tanggal DESC"
            
            cursor.execute(query, params)
            transactions = cursor.fetchall()
            cursor.close()
            connection.close()
            
            if not transactions:
                messagebox.showwarning("Peringatan", "Tidak ada data transaksi untuk periode yang dipilih!")
                return
            
            # Create PDF
            doc = SimpleDocTemplate(temp_path, pagesize=A4)
            elements = []
            
            # Styles
            styles = getSampleStyleSheet()
            title_style = styles['Heading1']
            normal_style = styles['Normal']
            
            # Title
            elements.append(Paragraph("LAPORAN KEUANGAN", title_style))
            elements.append(Paragraph("CV Victory Abadi Brothers", normal_style))
            elements.append(Paragraph(f"Periode: {start_date} hingga {end_date}", normal_style))
            elements.append(Paragraph(f"Tanggal Cetak: {datetime.datetime.now().strftime('%d-%m-%Y %H:%M')}", normal_style))
            elements.append(Spacer(1, 20))
            
            # Table data
            data = [['No', 'Tanggal', 'Jenis', 'Kategori', 'Nominal', 'Keterangan']]
            
            total_pemasukan = 0
            total_pengeluaran = 0
            
            for i, transaksi in enumerate(transactions, 1):
                nominal = transaksi[4]
                if transaksi[2] == 'pemasukan':
                    total_pemasukan += nominal
                else:
                    total_pengeluaran += nominal
                
                data.append([
                    str(i),
                    transaksi[1],
                    transaksi[2].title(),
                    transaksi[3] or '-',
                    f"Rp {nominal:,}",
                    transaksi[5] or '-'
                ])
            
            # Create table
            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            
            elements.append(table)
            elements.append(Spacer(1, 20))
            
            # Summary
            saldo = total_pemasukan - total_pengeluaran
            elements.append(Paragraph("RINGKASAN KEUANGAN", styles['Heading2']))
            elements.append(Paragraph(f"Total Pemasukan: Rp {total_pemasukan:,}", normal_style))
            elements.append(Paragraph(f"Total Pengeluaran: Rp {total_pengeluaran:,}", normal_style))
            elements.append(Paragraph(f"Saldo: Rp {saldo:,}", styles['Heading2']))
            
            # Build PDF
            doc.build(elements)
            
            # Print PDF
            if os.name == 'nt':  # Windows
                os.startfile(temp_path, "print")
            else:  # Linux and macOS
                subprocess.run(['lp', temp_path])
            
            messagebox.showinfo("Sukses", "✅ Laporan keuangan berhasil dikirim ke printer!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mencetak: {str(e)}")

    def show_manajemen_user(self):
        """Menampilkan menu manajemen user (hanya untuk admin)"""
        self.clear_content_area()
        
        # Cek apakah user adalah admin
        if self.current_user['level'] != 'admin':
            messagebox.showerror("Akses Ditolak", "Hanya admin yang dapat mengakses menu ini!")
            self.show_dashboard()
            return
        
        # Header dengan logo
        header_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        logo_label = tk.Label(header_frame, text="👥", font=('Arial', 24), 
                             bg='#f0f0f0')
        logo_label.pack(side=tk.LEFT, padx=(0, 10))
        
        header = tk.Label(header_frame, text="MANAJEMEN USER", 
                         font=('Arial', 18, 'bold'), bg='#f0f0f0')
        header.pack(side=tk.LEFT)
        
        # Frame untuk form tambah user
        form_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        form_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(form_frame, text="➕ Tambah User Baru", font=('Arial', 12, 'bold'), 
                bg='#f0f0f0').grid(row=0, column=0, columnspan=4, pady=5, sticky='w')
        
        # Username
        tk.Label(form_frame, text="👤 Username", font=('Arial', 10), 
                bg='#f0f0f0').grid(row=1, column=0, padx=5, pady=5, sticky='e')
        username_entry = tk.Entry(form_frame, font=('Arial', 10))
        username_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Password
        tk.Label(form_frame, text="🔒 Password", font=('Arial', 10), 
                bg='#f0f0f0').grid(row=1, column=2, padx=5, pady=5, sticky='e')
        password_entry = tk.Entry(form_frame, font=('Arial', 10), show='*')
        password_entry.grid(row=1, column=3, padx=5, pady=5)
        
        # Nama
        tk.Label(form_frame, text="👤 Nama Lengkap", font=('Arial', 10), 
                bg='#f0f0f0').grid(row=2, column=0, padx=5, pady=5, sticky='e')
        nama_entry = tk.Entry(form_frame, font=('Arial', 10))
        nama_entry.grid(row=2, column=1, padx=5, pady=5)
        
        # Level
        tk.Label(form_frame, text="⚙️ Level", font=('Arial', 10), 
                bg='#f0f0f0').grid(row=2, column=2, padx=5, pady=5, sticky='e')
        level_var = tk.StringVar(value='user')
        level_combo = ttk.Combobox(form_frame, textvariable=level_var, 
                                  values=['user', 'admin'], font=('Arial', 10), state='readonly')
        level_combo.grid(row=2, column=3, padx=5, pady=5)
        
        def tambah_user():
            username = username_entry.get()
            password = password_entry.get()
            nama = nama_entry.get()
            level = level_var.get()
            
            if not username or not password or not nama:
                messagebox.showerror("Error", "Username, password, dan nama harus diisi!")
                return
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute(
                    "INSERT INTO users (username, password, nama, level) VALUES (%s, %s, %s, %s)",
                    (username, password, nama, level)
                )
                connection.commit()
                messagebox.showinfo("Sukses", "✅ User berhasil ditambahkan!")
                refresh_table()
                # Clear form
                username_entry.delete(0, tk.END)
                password_entry.delete(0, tk.END)
                nama_entry.delete(0, tk.END)
                level_var.set('user')
            except Error as e:
                if "Duplicate entry" in str(e):
                    messagebox.showerror("Error", "❌ Username sudah ada!")
                else:
                    messagebox.showerror("Database Error", f"Error adding user: {e}")
            finally:
                cursor.close()
                connection.close()
        
        tambah_btn = tk.Button(form_frame, text="➕ Tambah User", font=('Arial', 10, 'bold'),
                              bg='#27ae60', fg='white', command=tambah_user)
        tambah_btn.grid(row=3, column=0, columnspan=4, pady=10)
        
        # Tabel user
        table_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ('NO', 'Username', 'Nama', 'Level', 'Aksi')
        tree = ttk.Treeview(table_frame, columns=columns, show='headings')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column('Nama', width=150)
        tree.column('Aksi', width=100)
        
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        def refresh_table():
            for item in tree.get_children():
                tree.delete(item)
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute("SELECT id, username, nama, level FROM users ORDER BY id")
                rows = cursor.fetchall()
                
                for i, row in enumerate(rows, 1):
                    tree.insert('', tk.END, values=(
                        i, row[1], row[2], row[3], '✏️/🗑️'
                    ))
            except Error as e:
                messagebox.showerror("Database Error", f"Error fetching users: {e}")
            finally:
                cursor.close()
                connection.close()
        
        def edit_user():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Peringatan", "Pilih user yang akan diedit!")
                return
            
            item = tree.item(selected)
            values = item['values']
            username = values[1]
            
            # Get user data
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
                user = cursor.fetchone()
                
                if not user:
                    messagebox.showerror("Error", "Data user tidak ditemukan!")
                    return
                
                # Open edit window
                edit_user_window(user)
            except Error as e:
                messagebox.showerror("Database Error", f"Error fetching user: {e}")
            finally:
                cursor.close()
                connection.close()
        
        def hapus_user():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Peringatan", "Pilih user yang akan dihapus!")
                return
            
            item = tree.item(selected)
            values = item['values']
            username = values[1]
            
            if username == self.current_user['username']:
                messagebox.showerror("Error", "Anda tidak dapat menghapus akun sendiri!")
                return
            
            if messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus user {username}?"):
                connection = self.get_connection()
                if connection is None:
                    return
                    
                cursor = connection.cursor()
                
                try:
                    cursor.execute("DELETE FROM users WHERE username=%s", (username,))
                    connection.commit()
                    messagebox.showinfo("Sukses", "✅ User berhasil dihapus!")
                    refresh_table()
                except Error as e:
                    messagebox.showerror("Database Error", f"Error deleting user: {e}")
                finally:
                    cursor.close()
                    connection.close()
        
        def edit_user_window(user):
            edit_window = tk.Toplevel(self.root)
            edit_window.title("✏️ Edit User")
            edit_window.geometry("400x300")
            edit_window.resizable(False, False)
            
            tk.Label(edit_window, text="✏️ EDIT USER", font=('Arial', 14, 'bold')).pack(pady=10)
            
            form_frame = tk.Frame(edit_window)
            form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            # Username (readonly)
            tk.Label(form_frame, text="👤 Username", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
            username_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            username_entry_edit.insert(0, user[1])
            username_entry_edit.config(state='readonly')
            username_entry_edit.grid(row=0, column=1, padx=5, pady=5, sticky='w')
            
            # Password
            tk.Label(form_frame, text="🔒 Password", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
            password_entry_edit = tk.Entry(form_frame, font=('Arial', 10), show='*')
            password_entry_edit.insert(0, user[2])
            password_entry_edit.grid(row=1, column=1, padx=5, pady=5, sticky='w')
            
            # Nama
            tk.Label(form_frame, text="👤 Nama", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
            nama_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            nama_entry_edit.insert(0, user[3])
            nama_entry_edit.grid(row=2, column=1, padx=5, pady=5, sticky='w')
            
            # Level
            tk.Label(form_frame, text="⚙️ Level", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='e')
            level_var_edit = tk.StringVar(value=user[9])
            level_combo_edit = ttk.Combobox(form_frame, textvariable=level_var_edit, 
                                           values=['user', 'admin'], font=('Arial', 10), state='readonly')
            level_combo_edit.grid(row=3, column=1, padx=5, pady=5, sticky='w')
            
            def simpan_perubahan():
                password = password_entry_edit.get()
                nama = nama_entry_edit.get()
                level = level_var_edit.get()
                
                if not password or not nama:
                    messagebox.showerror("Error", "Password dan nama harus diisi!")
                    return
                
                connection = self.get_connection()
                if connection is None:
                    return
                    
                cursor = connection.cursor()
                
                try:
                    cursor.execute(
                        "UPDATE users SET password=%s, nama=%s, level=%s WHERE username=%s",
                        (password, nama, level, user[1])
                    )
                    connection.commit()
                    messagebox.showinfo("Sukses", "✅ User berhasil diupdate!")
                    edit_window.destroy()
                    refresh_table()
                except Error as e:
                    messagebox.showerror("Database Error", f"Error updating user: {e}")
                finally:
                    cursor.close()
                    connection.close()
            
            button_frame = tk.Frame(edit_window)
            button_frame.pack(pady=10)
            
            tk.Button(button_frame, text="💾 Simpan", font=('Arial', 10, 'bold'),
                     bg='#3498db', fg='white', command=simpan_perubahan).pack(side=tk.LEFT, padx=10)
            tk.Button(button_frame, text="❌ Batal", font=('Arial', 10),
                     command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
        
        # Context menu
        context_menu = tk.Menu(tree, tearoff=0)
        context_menu.add_command(label="✏️ Edit", command=edit_user)
        context_menu.add_command(label="🗑️ Hapus", command=hapus_user)
        
        def popup_menu(event):
            context_menu.post(event.x_root, event.y_root)
        
        tree.bind('<Button-3>', popup_menu)
        
        refresh_table()

    def show_pengaturan(self):
        """Menampilkan menu pengaturan"""
        self.clear_content_area()
        
        # Header dengan logo
        header_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        logo_label = tk.Label(header_frame, text="⚙️", font=('Arial', 24), 
                             bg='#f0f0f0')
        logo_label.pack(side=tk.LEFT, padx=(0, 10))
        
        header = tk.Label(header_frame, text="PENGATURAN", 
                         font=('Arial', 18, 'bold'), bg='#f0f0f0')
        header.pack(side=tk.LEFT)
        
        # Form pengaturan
        form_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Ambil data pengaturan
        connection = self.get_connection()
        if connection is None:
            return
            
        cursor = connection.cursor()
        
        try:
            cursor.execute("SELECT * FROM pengaturan LIMIT 1")
            pengaturan = cursor.fetchone()
        except Error as e:
            messagebox.showerror("Database Error", f"Error fetching settings: {e}")
            return
        finally:
            cursor.close()
            connection.close()
        
        if not pengaturan:
            # Insert default settings
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.execute(
                "INSERT INTO pengaturan (nama_cv, alamat, telepon, email) VALUES (%s, %s, %s, %s)",
                ('CV Victory Abadi Brothers', 'Jl. Merdeka No. 10, Surabaya', '087776056107', 'victorybrothers@gmail.com')
            )
            connection.commit()
            cursor.close()
            connection.close()
            pengaturan = (1, 'CV Victory Abadi Brothers', 'Jl. Merdeka No. 10, Surabaya', '087776056107', 'victorybrothers@gmail.com')
        
        # Nama CV
        tk.Label(form_frame, text="🏢 Nama CV", font=('Arial', 10), bg='#f0f0f0').grid(row=0, column=0, padx=5, pady=5, sticky='e')
        nama_cv_entry = tk.Entry(form_frame, font=('Arial', 10), width=50)
        nama_cv_entry.insert(0, pengaturan[1])
        nama_cv_entry.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Alamat
        tk.Label(form_frame, text="🏠 Alamat", font=('Arial', 10), bg='#f0f0f0').grid(row=1, column=0, padx=5, pady=5, sticky='e')
        alamat_entry = tk.Text(form_frame, font=('Arial', 10), width=50, height=3)
        alamat_entry.insert('1.0', pengaturan[2])
        alamat_entry.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Telepon
        tk.Label(form_frame, text="📞 Telepon", font=('Arial', 10), bg='#f0f0f0').grid(row=2, column=0, padx=5, pady=5, sticky='e')
        telepon_entry = tk.Entry(form_frame, font=('Arial', 10), width=50)
        telepon_entry.insert(0, pengaturan[3])
        telepon_entry.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Email
        tk.Label(form_frame, text="📧 Email", font=('Arial', 10), bg='#f0f0f0').grid(row=3, column=0, padx=5, pady=5, sticky='e')
        email_entry = tk.Entry(form_frame, font=('Arial', 10), width=50)
        email_entry.insert(0, pengaturan[4])
        email_entry.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        def simpan_pengaturan():
            nama_cv = nama_cv_entry.get()
            alamat = alamat_entry.get('1.0', tk.END).strip()
            telepon = telepon_entry.get()
            email = email_entry.get()
            
            if not nama_cv:
                messagebox.showerror("Error", "Nama CV harus diisi!")
                return
            
            connection = self.get_connection()
            if connection is None:
                return
                
            cursor = connection.cursor()
            
            try:
                cursor.execute(
                    "UPDATE pengaturan SET nama_cv=%s, alamat=%s, telepon=%s, email=%s WHERE id=%s",
                    (nama_cv, alamat, telepon, email, pengaturan[0])
                )
                connection.commit()
                messagebox.showinfo("Sukses", "✅ Pengaturan berhasil disimpan!")
            except Error as e:
                messagebox.showerror("Database Error", f"Error saving settings: {e}")
            finally:
                cursor.close()
                connection.close()
        
        button_frame = tk.Frame(form_frame, bg='#f0f0f0')
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        tk.Button(button_frame, text="💾 Simpan Pengaturan", font=('Arial', 12, 'bold'),
                 bg='#3498db', fg='white', command=simpan_pengaturan).pack(side=tk.LEFT, padx=10)

    def logout(self):
        """Logout dan kembali ke login"""
        if messagebox.askyesno("Konfirmasi", "Apakah Anda yakin ingin logout?"):
            if self.main_frame:
                self.main_frame.destroy()
            self.current_user = None
            self.show_login()

def main():
    """Fungsi utama untuk menjalankan aplikasi"""
    root = tk.Tk()
    app = FinancialApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()