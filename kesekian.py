import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import datetime
import shutil
import os
from PIL import Image, ImageTk
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
import tempfile
import subprocess

class FinancialApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Keuangan CV Victory Abadi Brothers")
        self.root.geometry("1200x700")
        self.root.configure(bg='#f0f0f0')
        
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
    
    def init_database(self):
        """Inisialisasi database dan tabel-tabel yang diperlukan"""
        conn = sqlite3.connect('victory_finance.db')
        cursor = conn.cursor()
        
        # Tabel users
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                nama TEXT NOT NULL,
                tempat_lahir TEXT,
                tanggal_lahir TEXT,
                jenis_kelamin TEXT,
                jabatan TEXT,
                no_telp TEXT,
                level TEXT DEFAULT 'user'
            )
        ''')
        
        # Tabel barang dengan kolom gambar
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS barang (
                kode_barang TEXT PRIMARY KEY,
                nama_barang TEXT NOT NULL,
                harga INTEGER NOT NULL,
                stok INTEGER DEFAULT 0,
                keterangan TEXT,
                gambar_path TEXT
            )
        ''')
        
        # Tabel supplier
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS supplier (
                id_supplier TEXT PRIMARY KEY,
                nama_supplier TEXT NOT NULL,
                kontak TEXT,
                alamat TEXT,
                keterangan TEXT
            )
        ''')
        
        # Tabel customer
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customer (
                id_customer TEXT PRIMARY KEY,
                nama_customer TEXT NOT NULL,
                kontak TEXT,
                alamat TEXT,
                keterangan TEXT
            )
        ''')
        
        # Tabel transaksi
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transaksi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tanggal TEXT NOT NULL,
                jenis TEXT NOT NULL,
                kategori TEXT,
                nominal INTEGER NOT NULL,
                keterangan TEXT
            )
        ''')
        
        # Tabel pengaturan
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pengaturan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama_cv TEXT,
                alamat TEXT,
                telepon TEXT,
                email TEXT
            )
        ''')
        
        # Insert admin user jika belum ada
        cursor.execute("SELECT * FROM users WHERE username='admin'")
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO users (username, password, nama, level) VALUES (?, ?, ?, ?)",
                ('admin', 'admin123', 'Administrator', 'admin')
            )
        
        # Insert owner user jika belum ada
        cursor.execute("SELECT * FROM users WHERE username='owner'")
        if not cursor.fetchone():
            cursor.execute(
                "INSERT INTO users (username, password, nama, level) VALUES (?, ?, ?, ?)",
                ('owner', 'owner123', 'Pemilik Perusahaan', 'owner')
            )
        
        # Insert data barang dari Excel jika belum ada
        cursor.execute("SELECT COUNT(*) FROM barang")
        if cursor.fetchone()[0] == 0:
            self.import_barang_data(cursor)
        
        # Insert data pengaturan default
        cursor.execute("SELECT COUNT(*) FROM pengaturan")
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO pengaturan (nama_cv, alamat, telepon, email) VALUES (?, ?, ?, ?)",
                ('CV Victory Abadi Brothers', 'Jl. Merdeka No. 10, Surabaya', '087776056107', 'victorybrothers@gmail.com')
            )
        
        conn.commit()
        conn.close()
    
    def import_barang_data(self, cursor):
        """Import data barang dengan gambar dari path yang diberikan"""
        try:
            # Data barang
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
                    "INSERT INTO barang (kode_barang, nama_barang, harga, stok, keterangan, gambar_path) VALUES (?, ?, ?, ?, ?, ?)",
                    data
                )
                print(f"Barang berhasil ditambahkan: {data[1]}")
                
        except Exception as e:
            print(f"Error importing barang data: {e}")

    def show_login(self):
        """Menampilkan form login"""
        if self.main_frame:
            self.main_frame.destroy()
        
        self.login_frame = tk.Frame(self.root, bg='#f0f0f0')
        self.login_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_frame = tk.Frame(self.login_frame, bg='#2c3e50', height=100)
        header_frame.pack(fill=tk.X, pady=(0, 50))
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, text="CV Victory Abadi Brothers", 
                              font=('Arial', 20, 'bold'), fg='white', bg='#2c3e50')
        title_label.pack(expand=True)
        
        welcome_label = tk.Label(header_frame, text="Selamat Datang!", 
                                font=('Arial', 14), fg='white', bg='#2c3e50')
        welcome_label.pack(expand=True)
        
        # Login form
        form_frame = tk.Frame(self.login_frame, bg='#f0f0f0')
        form_frame.pack(expand=True)
        
        tk.Label(form_frame, text="Username", font=('Arial', 12), bg='#f0f0f0').grid(row=0, column=0, padx=10, pady=10, sticky='e')
        self.username_entry = tk.Entry(form_frame, font=('Arial', 12), width=20)
        self.username_entry.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(form_frame, text="Password", font=('Arial', 12), bg='#f0f0f0').grid(row=1, column=0, padx=10, pady=10, sticky='e')
        self.password_entry = tk.Entry(form_frame, font=('Arial', 12), width=20, show='*')
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)
        
        # Login button
        login_btn = tk.Button(form_frame, text="Login", font=('Arial', 12, 'bold'), 
                             bg='#3498db', fg='white', width=15, command=self.do_login)
        login_btn.grid(row=2, column=0, columnspan=2, pady=20)
        
        # Footer links
        footer_frame = tk.Frame(self.login_frame, bg='#f0f0f0')
        footer_frame.pack(side=tk.BOTTOM, pady=20)
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda event: self.do_login())
    
    def do_login(self):
        """Proses login"""
        username = self.username_entry.get()
        password = self.password_entry.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Username dan password harus diisi!")
            return
        
        conn = sqlite3.connect('victory_finance.db')
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            self.current_user = {
                'id': user[0],
                'username': user[1],
                'nama': user[3],
                'level': user[9]
            }
            self.show_main_app()
        else:
            messagebox.showerror("Error", "Username atau password salah!")
    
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
        self.sidebar = tk.Frame(self.main_frame, bg='#2c3e50', width=200)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)
        
        # User info
        user_frame = tk.Frame(self.sidebar, bg='#34495e', height=80)
        user_frame.pack(fill=tk.X, pady=(0, 10))
        user_frame.pack_propagate(False)
        
        tk.Label(user_frame, text=f"HALO, {self.current_user['nama'].upper()}", 
                font=('Arial', 12, 'bold'), fg='white', bg='#34495e').pack(expand=True)
        tk.Label(user_frame, text=f"Role: {self.current_user['level'].upper()}", 
                font=('Arial', 10), fg='#bdc3c7', bg='#34495e').pack(expand=True)
        
        # Menu items berdasarkan role
        if self.current_user['level'] == 'owner':
            # Owner hanya bisa akses dashboard, transaksi, dan laporan
            menu_items = [
                ("DASHBOARD", self.show_dashboard),
                ("TRANSAKSI", self.show_transaksi),
                ("LAPORAN", self.show_laporan),
                ("LOGOUT", self.logout)
            ]
        else:
            # Admin dan user bisa akses semua fitur kecuali penjualan
            menu_items = [
                ("DASHBOARD", self.show_dashboard),
                ("PRODUK KAMI", self.show_data_master),
                ("TRANSAKSI", self.show_transaksi),
                ("LAPORAN", self.show_laporan),
                ("MANAJEMEN USER", self.show_manajemen_user),
                ("PENGATURAN", self.show_pengaturan),
                ("LOGOUT", self.logout)
            ]
        
        for text, command in menu_items:
            btn = tk.Button(self.sidebar, text=text, font=('Arial', 11), 
                           bg='#2c3e50', fg='white', anchor='w', relief='flat',
                           command=command)
            btn.pack(fill=tk.X, padx=10, pady=5)
    
    def create_content_area(self):
        """Membuat area konten utama"""
        self.content_area = tk.Frame(self.main_frame, bg='#f0f0f0')
        self.content_area.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
    
    def clear_content_area(self):
        """Membersihkan area konten"""
        for widget in self.content_area.winfo_children():
            widget.destroy()
    
    def show_dashboard(self):
        """Menampilkan dashboard dengan statistik keuangan"""
        self.clear_content_area()
        
        # Header
        header = tk.Label(self.content_area, text="DASHBOARD", 
                         font=('Arial', 18, 'bold'), bg='#f0f0f0')
        header.pack(pady=20)
        
        # Stats frame
        stats_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        stats_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Get today's stats
        conn = sqlite3.connect('victory_finance.db')
        cursor = conn.cursor()
        
        today = datetime.datetime.now().strftime('%Y-%m-%d')
        
        # Pemasukan hari ini
        cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE tanggal=? AND jenis='pemasukan'", (today,))
        pemasukan = cursor.fetchone()[0] or 0
        
        # Pengeluaran hari ini
        cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE tanggal=? AND jenis='pengeluaran'", (today,))
        pengeluaran = cursor.fetchone()[0] or 0
        
        # Jumlah transaksi hari ini
        cursor.execute("SELECT COUNT(*) FROM transaksi WHERE tanggal=?", (today,))
        jumlah_transaksi = cursor.fetchone()[0]
        
        # Total saldo
        cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE jenis='pemasukan'")
        total_pemasukan = cursor.fetchone()[0] or 0
        cursor.execute("SELECT SUM(nominal) FROM transaksi WHERE jenis='pengeluaran'")
        total_pengeluaran = cursor.fetchone()[0] or 0
        saldo = total_pemasukan - total_pengeluaran
        
        conn.close()
        
        # Stat cards
        stat_cards = [
            ("PEMASUKAN HARI INI", f"Rp {pemasukan:,}", "#2ecc71"),
            ("PENGELUARAN HARI INI", f"Rp {pengeluaran:,}", "#e74c3c"),
            ("JUMLAH TRANSAKSI", str(jumlah_transaksi), "#3498db"),
            ("TOTAL SALDO", f"Rp {saldo:,}", "#f39c12")
        ]
        
        for i, (title, value, color) in enumerate(stat_cards):
            card = tk.Frame(stats_frame, bg=color, relief='raised', bd=1)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
            card.config(width=200, height=100)
            
            tk.Label(card, text=title, font=('Arial', 12, 'bold'), 
                    bg=color, fg='white', wraplength=180).pack(pady=(10, 5))
            tk.Label(card, text=value, font=('Arial', 14, 'bold'), 
                    bg=color, fg='white').pack(pady=(5, 10))
            
            stats_frame.columnconfigure(i, weight=1)
        
        # Recent activity section
        activity_frame = tk.Frame(self.content_area, bg='white', relief='sunken', bd=1)
        activity_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tk.Label(activity_frame, text="AKTIVITAS TERBARU", 
                font=('Arial', 14, 'bold'), bg='white').pack(pady=20)
        
        # Table for recent transactions
        columns = ('Tanggal', 'Jenis', 'Kategori', 'Nominal', 'Keterangan')
        tree = ttk.Treeview(activity_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        tree.column('Keterangan', width=200)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(activity_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
        
        # Load recent transactions
        conn = sqlite3.connect('victory_finance.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM transaksi ORDER BY tanggal DESC, id DESC LIMIT 10")
        transactions = cursor.fetchall()
        conn.close()
        
        for transaction in transactions:
            nominal_formatted = f"Rp {transaction[4]:,}"
            tree.insert('', tk.END, values=(
                transaction[1], transaction[2], transaction[3], nominal_formatted, transaction[5]
            ))

    def show_data_master(self):
        """Menampilkan menu data master dengan tampilan seperti e-commerce"""
        self.clear_content_area()
        
        # Create notebook for tabs
        notebook = ttk.Notebook(self.content_area)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Barang tab dengan tampilan grid seperti e-commerce
        barang_frame = ttk.Frame(notebook)
        notebook.add(barang_frame, text="PRODUK KAMI")
        
        # Supplier tab
        supplier_frame = ttk.Frame(notebook)
        notebook.add(supplier_frame, text="DATA SUPPLIER")
        
        # Customer tab
        customer_frame = ttk.Frame(notebook)
        notebook.add(customer_frame, text="DATA CUSTOMER")
        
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
        
        search_btn = tk.Button(search_frame, text="Search", font=('Arial', 10),
                              bg='#ff5722', fg='white', command=lambda: refresh_products(search_entry.get()))
        search_btn.pack(side=tk.LEFT, padx=5)
        
        # Button tambah produk
        add_btn = tk.Button(search_frame, text="+ Tambah Produk", font=('Arial', 10, 'bold'),
                           bg='#27ae60', fg='white', command=self.show_add_product_form)
        add_btn.pack(side=tk.RIGHT, padx=5)
        
        # Container untuk produk grid
        self.products_container = tk.Frame(parent, bg='#f0f0f0')
        self.products_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        def refresh_products(search_term=""):
            # Clear existing products
            for widget in self.products_container.winfo_children():
                widget.destroy()
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            if search_term:
                cursor.execute(
                    "SELECT * FROM barang WHERE kode_barang LIKE ? OR nama_barang LIKE ? OR keterangan LIKE ?",
                    (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%')
                )
            else:
                cursor.execute("SELECT * FROM barang")
            
            products = cursor.fetchall()
            conn.close()
            
            # Create product grid
            self.create_product_grid(products)
        
        # Initial load
        refresh_products()

    def create_product_grid(self, products):
        """Membuat grid produk seperti e-commerce"""
        if not products:
            # Show empty state
            empty_label = tk.Label(self.products_container, text="Tidak ada produk ditemukan", 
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
        if gambar_path and os.path.exists(gambar_path):
            try:
                image = Image.open(gambar_path)
                image = image.resize((180, 180), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                image_label.config(image=photo)
                image_label.image = photo
            except Exception as e:
                # Show placeholder if image fails to load
                placeholder = tk.Label(image_frame, text="No Image", 
                                      bg='#f8f9fa', fg='#6c757d', font=('Arial', 10))
                placeholder.pack(expand=True, fill=tk.BOTH)
        else:
            # Show placeholder if no image
            placeholder = tk.Label(image_frame, text="No Image", 
                                  bg='#f8f9fa', fg='#6c757d', font=('Arial', 10))
            placeholder.pack(expand=True, fill=tk.BOTH)
        
        # Product info
        info_frame = tk.Frame(card, bg='white')
        info_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # Product code
        code_label = tk.Label(info_frame, text=f"Kode: {kode}", font=('Arial', 9), 
                             bg='white', fg='#666666', anchor='w')
        code_label.pack(anchor='w', pady=(0, 2))
        
        # Product name (truncate if too long)
        product_name = nama
        if len(product_name) > 40:
            product_name = product_name[:40] + "..."
        
        name_label = tk.Label(info_frame, text=product_name, font=('Arial', 10), 
                             bg='white', fg='#333333', wraplength=230, justify='left')
        name_label.pack(anchor='w', pady=(0, 5))
        
        # Price
        price_label = tk.Label(info_frame, text=f"Rp {harga:,}", 
                              font=('Arial', 12, 'bold'), bg='white', fg='#ff5722')
        price_label.pack(anchor='w', pady=(0, 2))
        
        # Stock info
        stock_status = "Stok Tersedia" if stok > 0 else "Stok Habis"
        stock_color = '#28a745' if stok > 0 else '#e74c3c'
        stock_label = tk.Label(info_frame, text=f"{stock_status}: {stok}", 
                              font=('Arial', 9, 'bold'), bg='white', fg=stock_color)
        stock_label.pack(anchor='w')
        
        # Action buttons frame
        action_frame = tk.Frame(card, bg='white')
        action_frame.pack(fill=tk.X, padx=10, pady=10)
        
        # View detail button
        view_btn = tk.Button(action_frame, text="Lihat Detail", font=('Arial', 9),
                            bg='#3498db', fg='white', width=10,
                            command=lambda p=product: self.view_product_detail(p))
        view_btn.pack(side=tk.LEFT, padx=2)
        
        # Edit button
        edit_btn = tk.Button(action_frame, text="Edit", font=('Arial', 9),
                            bg='#f39c12', fg='white', width=6,
                            command=lambda k=kode: self.edit_barang_window(k))
        edit_btn.pack(side=tk.LEFT, padx=2)
        
        # Delete button
        delete_btn = tk.Button(action_frame, text="Hapus", font=('Arial', 9),
                              bg='#e74c3c', fg='white', width=6,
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
        detail_window.title(f"Detail Produk - {nama}")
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
                placeholder = tk.Label(image_frame, text="Gambar Tidak Tersedia", 
                                      bg='#f8f9fa', fg='#6c757d', font=('Arial', 12),
                                      width=40, height=15)
                placeholder.pack()
        else:
            placeholder = tk.Label(image_frame, text="Gambar Tidak Tersedia", 
                                  bg='#f8f9fa', fg='#6c757d', font=('Arial', 12),
                                  width=40, height=15)
            placeholder.pack()
        
        # Product info
        info_frame = tk.Frame(main_frame, bg='white')
        info_frame.pack(fill=tk.X, pady=10)
        
        # Product code
        code_label = tk.Label(info_frame, text=f"Kode Barang: {kode}", 
                             font=('Arial', 12), bg='white', fg='#666666')
        code_label.pack(anchor='w', pady=2)
        
        # Product name
        name_label = tk.Label(info_frame, text=nama, font=('Arial', 16, 'bold'), 
                             bg='white', fg='#333333', wraplength=560, justify='left')
        name_label.pack(anchor='w', pady=5)
        
        # Price
        price_label = tk.Label(info_frame, text=f"Rp {harga:,}", 
                              font=('Arial', 20, 'bold'), bg='white', fg='#ff5722')
        price_label.pack(anchor='w', pady=5)
        
        # Stock
        stock_status = "Stok Tersedia" if stok > 0 else "Stok Habis"
        stock_color = '#28a745' if stok > 0 else '#e74c3c'
        stock_label = tk.Label(info_frame, text=f"{stock_status}: {stok} unit", 
                              font=('Arial', 12, 'bold'), bg='white', fg=stock_color)
        stock_label.pack(anchor='w', pady=2)
        
        # Description
        desc_frame = tk.Frame(main_frame, bg='white')
        desc_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(desc_frame, text="Deskripsi Produk:", font=('Arial', 12, 'bold'), 
                bg='white').pack(anchor='w')
        
        desc_text = tk.Text(desc_frame, height=4, font=('Arial', 10), 
                           wrap=tk.WORD, bg='#f8f9fa', relief='flat')
        desc_text.insert('1.0', keterangan or "Tidak ada deskripsi")
        desc_text.config(state='disabled')
        desc_text.pack(fill=tk.X, pady=5)
        
        # Action buttons
        button_frame = tk.Frame(main_frame, bg='white')
        button_frame.pack(pady=20)
        
        edit_btn = tk.Button(button_frame, text="Edit Produk", font=('Arial', 12),
                            bg='#3498db', fg='white', width=15,
                            command=lambda k=kode: [detail_window.destroy(), self.edit_barang_window(k)])
        edit_btn.pack(side=tk.LEFT, padx=10)
        
        close_btn = tk.Button(button_frame, text="Tutup", font=('Arial', 12),
                             bg='#6c757d', fg='white', width=15,
                             command=detail_window.destroy)
        close_btn.pack(side=tk.LEFT, padx=10)

    def show_add_product_form(self):
        """Menampilkan form tambah produk"""
        form_window = tk.Toplevel(self.root)
        form_window.title("Tambah Produk Baru")
        form_window.geometry("500x600")
        form_window.resizable(False, False)
        
        # Main frame
        main_frame = tk.Frame(form_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(main_frame, text="TAMBAH PRODUK BARU", font=('Arial', 16, 'bold')).pack(pady=10)
        
        # Form fields
        form_fields = tk.Frame(main_frame)
        form_fields.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(form_fields, text="Kode Barang", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        kode_entry = tk.Entry(form_fields, font=('Arial', 10))
        kode_entry.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        tk.Label(form_fields, text="Nama Barang", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        nama_entry = tk.Entry(form_fields, font=('Arial', 10))
        nama_entry.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        tk.Label(form_fields, text="Harga", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        harga_entry = tk.Entry(form_fields, font=('Arial', 10))
        harga_entry.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        tk.Label(form_fields, text="Stok", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='e')
        stok_entry = tk.Entry(form_fields, font=('Arial', 10))
        stok_entry.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        tk.Label(form_fields, text="Keterangan", font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='e')
        keterangan_entry = tk.Entry(form_fields, font=('Arial', 10))
        keterangan_entry.grid(row=4, column=1, padx=5, pady=5, sticky='w')
        
        # Image selection
        image_frame = tk.Frame(form_fields, relief='sunken', bd=1, bg='white')
        image_frame.grid(row=5, column=0, columnspan=2, padx=5, pady=10, sticky='we')
        
        tk.Label(image_frame, text="Gambar Produk", font=('Arial', 10, 'bold')).pack(pady=5)
        
        image_label = tk.Label(image_frame, bg='white', width=150, height=150)
        image_label.pack(pady=5)
        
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
                    image = image.resize((150, 150), Image.Resampling.LANCZOS)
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
        
        image_button_frame = tk.Frame(image_frame)
        image_button_frame.pack(pady=5)
        
        tk.Button(image_button_frame, text="Pilih Gambar", font=('Arial', 8),
                 command=choose_image).pack(side=tk.LEFT, padx=2)
        tk.Button(image_button_frame, text="Hapus Gambar", font=('Arial', 8),
                 command=clear_image).pack(side=tk.LEFT, padx=2)
        
        def save_product():
            kode = kode_entry.get()
            nama = nama_entry.get()
            harga = harga_entry.get()
            stok = stok_entry.get()
            keterangan = keterangan_entry.get()
            
            if not kode or not nama or not harga:
                messagebox.showerror("Error", "Kode, Nama, dan Harga harus diisi!")
                return
            
            try:
                harga = int(harga)
                stok = int(stok) if stok else 0
            except ValueError:
                messagebox.showerror("Error", "Harga dan Stok harus angka!")
                return
            
            # Copy image to product_images folder
            gambar_path = None
            if current_image_path:
                try:
                    file_extension = os.path.splitext(current_image_path)[1]
                    filename = f"{kode}{file_extension}"
                    new_path = os.path.join(self.image_dir, filename)
                    shutil.copy2(current_image_path, new_path)
                    gambar_path = new_path
                except Exception as e:
                    messagebox.showerror("Error", f"Gagal menyimpan gambar: {str(e)}")
                    return
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            try:
                cursor.execute(
                    "INSERT INTO barang (kode_barang, nama_barang, harga, stok, keterangan, gambar_path) VALUES (?, ?, ?, ?, ?, ?)",
                    (kode, nama, harga, stok, keterangan, gambar_path)
                )
                conn.commit()
                messagebox.showinfo("Sukses", "Produk berhasil ditambahkan!")
                form_window.destroy()
                # Refresh product display
                self.show_data_master()
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Kode barang sudah ada!")
            finally:
                conn.close()
        
        # Buttons
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Simpan", font=('Arial', 12, 'bold'),
                 bg='#27ae60', fg='white', command=save_product).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Batal", font=('Arial', 12),
                 command=form_window.destroy).pack(side=tk.LEFT, padx=10)

    def delete_product(self, kode_barang):
        """Menghapus produk"""
        if messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus produk {kode_barang}?"):
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            # Hapus gambar jika ada
            cursor.execute("SELECT gambar_path FROM barang WHERE kode_barang=?", (kode_barang,))
            result = cursor.fetchone()
            if result and result[0] and os.path.exists(result[0]):
                try:
                    os.remove(result[0])
                except:
                    pass
            
            cursor.execute("DELETE FROM barang WHERE kode_barang=?", (kode_barang,))
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Sukses", "Produk berhasil dihapus!")
            # Refresh display
            self.show_data_master()

    def edit_barang_window(self, kode_barang):
        """Window untuk edit barang dengan gambar"""
        # Get current data
        conn = sqlite3.connect('victory_finance.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM barang WHERE kode_barang=?", (kode_barang,))
        barang = cursor.fetchone()
        conn.close()
        
        if not barang:
            messagebox.showerror("Error", "Data barang tidak ditemukan!")
            return
        
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Barang")
        edit_window.geometry("500x700")
        edit_window.resizable(False, False)
        
        # Main frame
        main_frame = tk.Frame(edit_window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tk.Label(main_frame, text="EDIT DATA BARANG", font=('Arial', 14, 'bold')).pack(pady=10)
        
        # Form frame
        form_frame = tk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Kode Barang (readonly)
        tk.Label(form_frame, text="Kode Barang", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        kode_entry = tk.Entry(form_frame, font=('Arial', 10))
        kode_entry.insert(0, barang[0])
        kode_entry.config(state='readonly')
        kode_entry.grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Nama Barang
        tk.Label(form_frame, text="Nama Barang", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        nama_entry = tk.Entry(form_frame, font=('Arial', 10))
        nama_entry.insert(0, barang[1])
        nama_entry.grid(row=1, column=1, padx=5, pady=5, sticky='w')
        
        # Harga
        tk.Label(form_frame, text="Harga", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        harga_entry = tk.Entry(form_frame, font=('Arial', 10))
        harga_entry.insert(0, str(barang[2]))
        harga_entry.grid(row=2, column=1, padx=5, pady=5, sticky='w')
        
        # Stok
        tk.Label(form_frame, text="Stok", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='e')
        stok_entry = tk.Entry(form_frame, font=('Arial', 10))
        stok_entry.insert(0, str(barang[3]))
        stok_entry.grid(row=3, column=1, padx=5, pady=5, sticky='w')
        
        # Keterangan
        tk.Label(form_frame, text="Keterangan", font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='e')
        keterangan_entry = tk.Entry(form_frame, font=('Arial', 10))
        keterangan_entry.insert(0, barang[4] or "")
        keterangan_entry.grid(row=4, column=1, padx=5, pady=5, sticky='w')
        
        # Frame untuk gambar
        image_frame = tk.Frame(form_frame, relief='sunken', bd=1, bg='white')
        image_frame.grid(row=5, column=0, columnspan=2, padx=5, pady=10, sticky='we')
        
        tk.Label(image_frame, text="Gambar Barang", font=('Arial', 10, 'bold')).pack(pady=5)
        
        # Label untuk menampilkan gambar
        image_label = tk.Label(image_frame, bg='white', width=200, height=200)
        image_label.pack(pady=5)
        
        # Display current image if exists
        current_image_path = barang[5]
        if current_image_path:
            try:
                image = Image.open(current_image_path)
                image = image.resize((200, 200), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(image)
                image_label.config(image=photo)
                image_label.image = photo
            except:
                pass
        
        # Button untuk memilih gambar
        image_button_frame = tk.Frame(image_frame)
        image_button_frame.pack(pady=5)
        
        def choose_image():
            file_path = filedialog.askopenfilename(
                title="Pilih Gambar Barang",
                filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif *.bmp")]
            )
            if file_path:
                nonlocal current_image_path
                try:
                    # Copy gambar ke folder product_images
                    filename = f"{kode_barang}_{os.path.basename(file_path)}"
                    new_path = os.path.join(self.image_dir, filename)
                    shutil.copy2(file_path, new_path)
                    
                    # Tampilkan gambar
                    image = Image.open(new_path)
                    image = image.resize((200, 200), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(image)
                    image_label.config(image=photo)
                    image_label.image = photo
                    current_image_path = new_path
                except Exception as e:
                    messagebox.showerror("Error", f"Gagal memuat gambar: {str(e)}")
        
        def clear_image():
            nonlocal current_image_path
            image_label.config(image='')
            image_label.image = None
            current_image_path = None
        
        tk.Button(image_button_frame, text="Pilih Gambar", font=('Arial', 8),
                 command=choose_image).pack(side=tk.LEFT, padx=2)
        tk.Button(image_button_frame, text="Hapus Gambar", font=('Arial', 8),
                 command=clear_image).pack(side=tk.LEFT, padx=2)
        
        def simpan_perubahan():
            nama = nama_entry.get()
            harga = harga_entry.get()
            stok = stok_entry.get()
            keterangan = keterangan_entry.get()
            
            if not nama or not harga:
                messagebox.showerror("Error", "Nama dan Harga harus diisi!")
                return
            
            try:
                harga = int(harga)
                stok = int(stok) if stok else 0
            except ValueError:
                messagebox.showerror("Error", "Harga dan Stok harus angka!")
                return
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            # Hapus gambar lama jika ada dan diganti dengan yang baru
            if current_image_path != barang[5] and barang[5] and os.path.exists(barang[5]):
                try:
                    os.remove(barang[5])
                except:
                    pass  # Ignore error if file doesn't exist
            
            cursor.execute(
                "UPDATE barang SET nama_barang=?, harga=?, stok=?, keterangan=?, gambar_path=? WHERE kode_barang=?",
                (nama, harga, stok, keterangan, current_image_path, kode_barang)
            )
            conn.commit()
            conn.close()
            
            messagebox.showinfo("Sukses", "Data barang berhasil diupdate!")
            edit_window.destroy()
            # Refresh table in parent window
            self.show_data_master()
        
        button_frame = tk.Frame(form_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=10)
        
        tk.Button(button_frame, text="Simpan", font=('Arial', 10, 'bold'),
                 bg='#3498db', fg='white', command=simpan_perubahan).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Batal", font=('Arial', 10),
                 command=edit_window.destroy).pack(side=tk.LEFT, padx=10)

    def setup_supplier_tab(self, parent):
        """Setup tab data supplier"""
        # Header
        header = tk.Label(parent, text="DATA SUPPLIER", font=('Arial', 16, 'bold'))
        header.pack(pady=10)
        
        # Form input
        form_frame = tk.Frame(parent)
        form_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(form_frame, text="ID Supplier", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        id_entry = tk.Entry(form_frame, font=('Arial', 10))
        id_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Nama Supplier", font=('Arial', 10)).grid(row=0, column=2, padx=5, pady=5, sticky='e')
        nama_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        nama_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Kontak", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        kontak_entry = tk.Entry(form_frame, font=('Arial', 10))
        kontak_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Alamat", font=('Arial', 10)).grid(row=1, column=2, padx=5, pady=5, sticky='e')
        alamat_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        alamat_entry.grid(row=1, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Keterangan", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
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
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            try:
                cursor.execute(
                    "INSERT INTO supplier (id_supplier, nama_supplier, kontak, alamat, keterangan) VALUES (?, ?, ?, ?, ?)",
                    (id_supplier, nama, kontak, alamat, keterangan)
                )
                conn.commit()
                messagebox.showinfo("Sukses", "Data supplier berhasil ditambahkan!")
                refresh_table()
                # Clear form
                id_entry.delete(0, tk.END)
                nama_entry.delete(0, tk.END)
                kontak_entry.delete(0, tk.END)
                alamat_entry.delete(0, tk.END)
                keterangan_entry.delete(0, tk.END)
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "ID Supplier sudah ada!")
            finally:
                conn.close()
        
        tambah_btn = tk.Button(button_frame, text="+ Tambah Supplier", font=('Arial', 10, 'bold'),
                              bg='#27ae60', fg='white', command=tambah_supplier)
        tambah_btn.pack(side=tk.LEFT, padx=5)
        
        # Search
        search_frame = tk.Frame(parent)
        search_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(search_frame, text="Search:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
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
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            if search_term:
                cursor.execute(
                    "SELECT * FROM supplier WHERE id_supplier LIKE ? OR nama_supplier LIKE ? OR kontak LIKE ? OR alamat LIKE ? OR keterangan LIKE ?",
                    (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%')
                )
            else:
                cursor.execute("SELECT * FROM supplier")
            
            rows = cursor.fetchall()
            conn.close()
            
            for i, row in enumerate(rows, 1):
                tree.insert('', tk.END, values=(
                    i, row[0], row[1], row[2], row[3], row[4]
                ))
        
        # Context menu for edit/delete
        context_menu = tk.Menu(tree, tearoff=0)
        context_menu.add_command(label="Edit", command=lambda: edit_supplier())
        context_menu.add_command(label="Hapus", command=lambda: hapus_supplier())
        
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
                conn = sqlite3.connect('victory_finance.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM supplier WHERE id_supplier=?", (id_supplier,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Sukses", "Data supplier berhasil dihapus!")
                refresh_table()
        
        def edit_supplier_window(id_supplier):
            """Window untuk edit supplier"""
            # Get current data
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM supplier WHERE id_supplier=?", (id_supplier,))
            supplier = cursor.fetchone()
            conn.close()
            
            if not supplier:
                messagebox.showerror("Error", "Data supplier tidak ditemukan!")
                return
            
            edit_window = tk.Toplevel(self.root)
            edit_window.title("Edit Supplier")
            edit_window.geometry("500x300")
            edit_window.resizable(False, False)
            
            tk.Label(edit_window, text="EDIT DATA SUPPLIER", font=('Arial', 14, 'bold')).pack(pady=10)
            
            form_frame = tk.Frame(edit_window)
            form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            tk.Label(form_frame, text="ID Supplier", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
            id_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            id_entry_edit.insert(0, supplier[0])
            id_entry_edit.config(state='readonly')
            id_entry_edit.grid(row=0, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="Nama Supplier", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
            nama_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            nama_entry_edit.insert(0, supplier[1])
            nama_entry_edit.grid(row=1, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="Kontak", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
            kontak_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            kontak_entry_edit.insert(0, supplier[2] or "")
            kontak_entry_edit.grid(row=2, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="Alamat", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='e')
            alamat_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            alamat_entry_edit.insert(0, supplier[3] or "")
            alamat_entry_edit.grid(row=3, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="Keterangan", font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='e')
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
                
                conn = sqlite3.connect('victory_finance.db')
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE supplier SET nama_supplier=?, kontak=?, alamat=?, keterangan=? WHERE id_supplier=?",
                    (nama, kontak, alamat, keterangan, id_supplier)
                )
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Sukses", "Data supplier berhasil diupdate!")
                edit_window.destroy()
                refresh_table()
            
            button_frame = tk.Frame(edit_window)
            button_frame.pack(pady=10)
            
            tk.Button(button_frame, text="Simpan", font=('Arial', 10, 'bold'),
                     bg='#3498db', fg='white', command=simpan_perubahan).pack(side=tk.LEFT, padx=10)
            tk.Button(button_frame, text="Batal", font=('Arial', 10),
                     command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
        
        # Initial load
        refresh_table()

    def setup_customer_tab(self, parent):
        """Setup tab data customer"""
        # Header
        header = tk.Label(parent, text="DATA CUSTOMER", font=('Arial', 16, 'bold'))
        header.pack(pady=10)
        
        # Form input
        form_frame = tk.Frame(parent)
        form_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(form_frame, text="ID Customer", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        id_entry = tk.Entry(form_frame, font=('Arial', 10))
        id_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Nama Customer", font=('Arial', 10)).grid(row=0, column=2, padx=5, pady=5, sticky='e')
        nama_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        nama_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Kontak", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
        kontak_entry = tk.Entry(form_frame, font=('Arial', 10))
        kontak_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Alamat", font=('Arial', 10)).grid(row=1, column=2, padx=5, pady=5, sticky='e')
        alamat_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        alamat_entry.grid(row=1, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Keterangan", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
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
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            try:
                cursor.execute(
                    "INSERT INTO customer (id_customer, nama_customer, kontak, alamat, keterangan) VALUES (?, ?, ?, ?, ?)",
                    (id_customer, nama, kontak, alamat, keterangan)
                )
                conn.commit()
                messagebox.showinfo("Sukses", "Data customer berhasil ditambahkan!")
                refresh_table()
                # Clear form
                id_entry.delete(0, tk.END)
                nama_entry.delete(0, tk.END)
                kontak_entry.delete(0, tk.END)
                alamat_entry.delete(0, tk.END)
                keterangan_entry.delete(0, tk.END)
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "ID Customer sudah ada!")
            finally:
                conn.close()
        
        tambah_btn = tk.Button(button_frame, text="+ Tambah Customer", font=('Arial', 10, 'bold'),
                              bg='#27ae60', fg='white', command=tambah_customer)
        tambah_btn.pack(side=tk.LEFT, padx=5)
        
        # Search
        search_frame = tk.Frame(parent)
        search_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(search_frame, text="Search:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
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
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            if search_term:
                cursor.execute(
                    "SELECT * FROM customer WHERE id_customer LIKE ? OR nama_customer LIKE ? OR kontak LIKE ? OR alamat LIKE ? OR keterangan LIKE ?",
                    (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%')
                )
            else:
                cursor.execute("SELECT * FROM customer")
            
            rows = cursor.fetchall()
            conn.close()
            
            for i, row in enumerate(rows, 1):
                tree.insert('', tk.END, values=(
                    i, row[0], row[1], row[2], row[3], row[4]
                ))
        
        # Context menu for edit/delete
        context_menu = tk.Menu(tree, tearoff=0)
        context_menu.add_command(label="Edit", command=lambda: edit_customer())
        context_menu.add_command(label="Hapus", command=lambda: hapus_customer())
        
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
                conn = sqlite3.connect('victory_finance.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM customer WHERE id_customer=?", (id_customer,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Sukses", "Data customer berhasil dihapus!")
                refresh_table()
        
        def edit_customer_window(id_customer):
            """Window untuk edit customer"""
            # Get current data
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM customer WHERE id_customer=?", (id_customer,))
            customer = cursor.fetchone()
            conn.close()
            
            if not customer:
                messagebox.showerror("Error", "Data customer tidak ditemukan!")
                return
            
            edit_window = tk.Toplevel(self.root)
            edit_window.title("Edit Customer")
            edit_window.geometry("500x300")
            edit_window.resizable(False, False)
            
            tk.Label(edit_window, text="EDIT DATA CUSTOMER", font=('Arial', 14, 'bold')).pack(pady=10)
            
            form_frame = tk.Frame(edit_window)
            form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            tk.Label(form_frame, text="ID Customer", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
            id_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            id_entry_edit.insert(0, customer[0])
            id_entry_edit.config(state='readonly')
            id_entry_edit.grid(row=0, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="Nama Customer", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
            nama_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            nama_entry_edit.insert(0, customer[1])
            nama_entry_edit.grid(row=1, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="Kontak", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
            kontak_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            kontak_entry_edit.insert(0, customer[2] or "")
            kontak_entry_edit.grid(row=2, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="Alamat", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='e')
            alamat_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            alamat_entry_edit.insert(0, customer[3] or "")
            alamat_entry_edit.grid(row=3, column=1, padx=5, pady=5, sticky='w')
            
            tk.Label(form_frame, text="Keterangan", font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='e')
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
                
                conn = sqlite3.connect('victory_finance.db')
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE customer SET nama_customer=?, kontak=?, alamat=?, keterangan=? WHERE id_customer=?",
                    (nama, kontak, alamat, keterangan, id_customer)
                )
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Sukses", "Data customer berhasil diupdate!")
                edit_window.destroy()
                refresh_table()
            
            button_frame = tk.Frame(edit_window)
            button_frame.pack(pady=10)
            
            tk.Button(button_frame, text="Simpan", font=('Arial', 10, 'bold'),
                     bg='#3498db', fg='white', command=simpan_perubahan).pack(side=tk.LEFT, padx=10)
            tk.Button(button_frame, text="Batal", font=('Arial', 10),
                     command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
        
        # Initial load
        refresh_table()

    def show_transaksi(self):
        """Menampilkan menu transaksi dengan CRUD lengkap dan fitur cetak"""
        self.clear_content_area()
        
        header = tk.Label(self.content_area, text="TRANSAKSI PEMASUKAN DAN PENGELUARAN", 
                         font=('Arial', 18, 'bold'), bg='#f0f0f0')
        header.pack(pady=20)
        
        # Form input
        form_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        form_frame.pack(fill=tk.X, padx=20, pady=10)
        
        # Tanggal
        tk.Label(form_frame, text="Tanggal", font=('Arial', 10), bg='#f0f0f0').grid(row=0, column=0, padx=5, pady=5, sticky='e')
        tanggal_entry = tk.Entry(form_frame, font=('Arial', 10))
        tanggal_entry.insert(0, datetime.datetime.now().strftime('%Y-%m-%d'))
        tanggal_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Jenis Transaksi
        tk.Label(form_frame, text="Jenis", font=('Arial', 10), bg='#f0f0f0').grid(row=0, column=2, padx=5, pady=5, sticky='e')
        jenis_var = tk.StringVar()
        jenis_combo = ttk.Combobox(form_frame, textvariable=jenis_var, values=['pemasukan', 'pengeluaran'], font=('Arial', 10), state='readonly')
        jenis_combo.grid(row=0, column=3, padx=5, pady=5)
        
        # Kategori
        tk.Label(form_frame, text="Kategori", font=('Arial', 10), bg='#f0f0f0').grid(row=1, column=0, padx=5, pady=5, sticky='e')
        kategori_entry = tk.Entry(form_frame, font=('Arial', 10))
        kategori_entry.grid(row=1, column=1, padx=5, pady=5)
        
        # Nominal
        tk.Label(form_frame, text="Nominal", font=('Arial', 10), bg='#f0f0f0').grid(row=1, column=2, padx=5, pady=5, sticky='e')
        nominal_entry = tk.Entry(form_frame, font=('Arial', 10))
        nominal_entry.grid(row=1, column=3, padx=5, pady=5)
        
        # Keterangan
        tk.Label(form_frame, text="Keterangan", font=('Arial', 10), bg='#f0f0f0').grid(row=2, column=0, padx=5, pady=5, sticky='e')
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
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            try:
                cursor.execute(
                    "INSERT INTO transaksi (tanggal, jenis, kategori, nominal, keterangan) VALUES (?, ?, ?, ?, ?)",
                    (tanggal, jenis, kategori, nominal, keterangan)
                )
                conn.commit()
                messagebox.showinfo("Sukses", "Transaksi berhasil ditambahkan!")
                refresh_table()
                # Clear form
                kategori_entry.delete(0, tk.END)
                nominal_entry.delete(0, tk.END)
                keterangan_entry.delete(0, tk.END)
            except Exception as e:
                messagebox.showerror("Error", f"Gagal menambah transaksi: {str(e)}")
            finally:
                conn.close()
        
        tambah_btn = tk.Button(button_frame, text="+ Tambah Transaksi", font=('Arial', 10, 'bold'),
                              bg='#27ae60', fg='white', command=tambah_transaksi)
        tambah_btn.pack(side=tk.LEFT, padx=5)
        
        # Cetak PDF Button
        cetak_pdf_btn = tk.Button(button_frame, text="Cetak PDF", font=('Arial', 10, 'bold'),
                                 bg='#e74c3c', fg='white', command=self.cetak_transaksi_pdf)
        cetak_pdf_btn.pack(side=tk.LEFT, padx=5)
        
        # Print Button
        print_btn = tk.Button(button_frame, text="Print", font=('Arial', 10, 'bold'),
                             bg='#3498db', fg='white', command=self.cetak_transaksi_print)
        print_btn.pack(side=tk.LEFT, padx=5)
        
        # Search
        search_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        search_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(search_frame, text="Search:", font=('Arial', 10), bg='#f0f0f0').pack(side=tk.LEFT, padx=5)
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
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            if search_term:
                cursor.execute(
                    "SELECT * FROM transaksi WHERE tanggal LIKE ? OR jenis LIKE ? OR kategori LIKE ? OR keterangan LIKE ?",
                    (f'%{search_term}%', f'%{search_term}%', f'%{search_term}%', f'%{search_term}%')
                )
            else:
                cursor.execute("SELECT * FROM transaksi ORDER BY tanggal DESC, id DESC")
            
            rows = cursor.fetchall()
            conn.close()
            
            for i, row in enumerate(rows, 1):
                # Format nominal dengan separator ribuan
                nominal_formatted = f"Rp {row[4]:,}"
                tree.insert('', tk.END, values=(
                    i, row[1], row[2], row[3], nominal_formatted, row[5]
                ))
        
        # Context menu for edit/delete
        context_menu = tk.Menu(tree, tearoff=0)
        context_menu.add_command(label="Edit", command=lambda: edit_transaksi())
        context_menu.add_command(label="Hapus", command=lambda: hapus_transaksi())
        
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
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM transaksi WHERE tanggal=? AND jenis=? AND nominal=?", 
                          (values[1], values[2], int(values[4].replace('Rp', '').replace(',', '').strip())))
            transaksi = cursor.fetchone()
            conn.close()
            
            if transaksi:
                edit_transaksi_window(transaksi[0])  # ID transaksi
        
        def hapus_transaksi():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Peringatan", "Pilih transaksi yang akan dihapus!")
                return
            
            item = tree.item(selected)
            values = item['values']
            
            # Get transaction ID from database
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM transaksi WHERE tanggal=? AND jenis=? AND nominal=?", 
                          (values[1], values[2], int(values[4].replace('Rp', '').replace(',', '').strip())))
            transaksi = cursor.fetchone()
            conn.close()
            
            if transaksi and messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus transaksi ini?"):
                conn = sqlite3.connect('victory_finance.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM transaksi WHERE id=?", (transaksi[0],))
                conn.commit()
                conn.close()
                messagebox.showinfo("Sukses", "Transaksi berhasil dihapus!")
                refresh_table()
        
        def edit_transaksi_window(transaksi_id):
            """Window untuk edit transaksi"""
            # Get current data
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM transaksi WHERE id=?", (transaksi_id,))
            transaksi = cursor.fetchone()
            conn.close()
            
            if not transaksi:
                messagebox.showerror("Error", "Data transaksi tidak ditemukan!")
                return
            
            edit_window = tk.Toplevel(self.root)
            edit_window.title("Edit Transaksi")
            edit_window.geometry("500x350")
            edit_window.resizable(False, False)
            
            tk.Label(edit_window, text="EDIT DATA TRANSAKSI", font=('Arial', 14, 'bold')).pack(pady=10)
            
            form_frame = tk.Frame(edit_window)
            form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            # Tanggal
            tk.Label(form_frame, text="Tanggal", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
            tanggal_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            tanggal_entry_edit.insert(0, transaksi[1])
            tanggal_entry_edit.grid(row=0, column=1, padx=5, pady=5, sticky='w')
            
            # Jenis Transaksi
            tk.Label(form_frame, text="Jenis", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
            jenis_var_edit = tk.StringVar(value=transaksi[2])
            jenis_combo_edit = ttk.Combobox(form_frame, textvariable=jenis_var_edit, 
                                           values=['pemasukan', 'pengeluaran'], 
                                           font=('Arial', 10), state='readonly')
            jenis_combo_edit.grid(row=1, column=1, padx=5, pady=5, sticky='w')
            
            # Kategori
            tk.Label(form_frame, text="Kategori", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
            kategori_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            kategori_entry_edit.insert(0, transaksi[3] or "")
            kategori_entry_edit.grid(row=2, column=1, padx=5, pady=5, sticky='w')
            
            # Nominal
            tk.Label(form_frame, text="Nominal", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='e')
            nominal_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            nominal_entry_edit.insert(0, str(transaksi[4]))
            nominal_entry_edit.grid(row=3, column=1, padx=5, pady=5, sticky='w')
            
            # Keterangan
            tk.Label(form_frame, text="Keterangan", font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='e')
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
                
                conn = sqlite3.connect('victory_finance.db')
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE transaksi SET tanggal=?, jenis=?, kategori=?, nominal=?, keterangan=? WHERE id=?",
                    (tanggal, jenis, kategori, nominal, keterangan, transaksi_id)
                )
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Sukses", "Transaksi berhasil diupdate!")
                edit_window.destroy()
                refresh_table()
            
            button_frame = tk.Frame(edit_window)
            button_frame.pack(pady=10)
            
            tk.Button(button_frame, text="Simpan", font=('Arial', 10, 'bold'),
                     bg='#3498db', fg='white', command=simpan_perubahan).pack(side=tk.LEFT, padx=10)
            tk.Button(button_frame, text="Batal", font=('Arial', 10),
                     command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
        
        # Initial load
        refresh_table()

    def cetak_transaksi_pdf(self):
        """Mencetak laporan transaksi ke PDF"""
        try:
            # Get all transactions
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM transaksi ORDER BY tanggal DESC")
            transactions = cursor.fetchall()
            conn.close()
            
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
            messagebox.showinfo("Sukses", f"Laporan transaksi berhasil disimpan sebagai PDF!\n\nFile: {file_path}")
            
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
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM transaksi ORDER BY tanggal DESC")
            transactions = cursor.fetchall()
            conn.close()
            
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
            
            messagebox.showinfo("Sukses", "Laporan transaksi berhasil dikirim ke printer!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mencetak: {str(e)}")

    def show_laporan(self):
        """Menampilkan menu laporan dengan filter dan fitur cetak"""
        self.clear_content_area()
        
        header = tk.Label(self.content_area, text="LAPORAN KEUANGAN", 
                         font=('Arial', 18, 'bold'), bg='#f0f0f0')
        header.pack(pady=20)
        
        # Filter section
        filter_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        filter_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(filter_frame, text="Filter Laporan", font=('Arial', 12, 'bold'), bg='#f0f0f0').grid(row=0, column=0, columnspan=4, pady=5, sticky='w')
        
        # Tanggal Mulai
        tk.Label(filter_frame, text="Mulai Tanggal", font=('Arial', 10), bg='#f0f0f0').grid(row=1, column=0, padx=5, pady=5, sticky='e')
        start_date = tk.Entry(filter_frame, font=('Arial', 10))
        start_date.insert(0, datetime.datetime.now().replace(day=1).strftime('%Y-%m-%d'))  # First day of current month
        start_date.grid(row=1, column=1, padx=5, pady=5)
        
        # Tanggal Sampai
        tk.Label(filter_frame, text="Sampai Tanggal", font=('Arial', 10), bg='#f0f0f0').grid(row=1, column=2, padx=5, pady=5, sticky='e')
        end_date = tk.Entry(filter_frame, font=('Arial', 10))
        end_date.insert(0, datetime.datetime.now().strftime('%Y-%m-%d'))  # Current date
        end_date.grid(row=1, column=3, padx=5, pady=5)
        
        # Button Frame for Filter and Print
        button_filter_frame = tk.Frame(filter_frame, bg='#f0f0f0')
        button_filter_frame.grid(row=2, column=0, columnspan=4, padx=5, pady=5)
        
        def apply_filter():
            refresh_table(start_date.get(), end_date.get())
        
        filter_btn = tk.Button(button_filter_frame, text="Terapkan Filter", font=('Arial', 10, 'bold'),
                              bg='#3498db', fg='white', command=apply_filter)
        filter_btn.pack(side=tk.LEFT, padx=5)
        
        # Cetak PDF Button
        cetak_pdf_btn = tk.Button(button_filter_frame, text="Cetak PDF", font=('Arial', 10, 'bold'),
                                 bg='#e74c3c', fg='white', command=lambda: self.cetak_laporan_pdf(start_date.get(), end_date.get()))
        cetak_pdf_btn.pack(side=tk.LEFT, padx=5)
        
        # Print Button
        print_btn = tk.Button(button_filter_frame, text="Print", font=('Arial', 10, 'bold'),
                             bg='#f39c12', fg='white', command=lambda: self.cetak_laporan_print(start_date.get(), end_date.get()))
        print_btn.pack(side=tk.LEFT, padx=5)
        
        # Summary section
        summary_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        summary_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(summary_frame, text="Ringkasan Laporan", font=('Arial', 12, 'bold'), bg='#f0f0f0').pack(anchor='w')
        
        total_pemasukan_label = tk.Label(summary_frame, text="Total Pemasukan: Rp 0", font=('Arial', 10, 'bold'), 
                                        fg='#27ae60', bg='#f0f0f0')
        total_pemasukan_label.pack(anchor='w', pady=2)
        
        total_pengeluaran_label = tk.Label(summary_frame, text="Total Pengeluaran: Rp 0", font=('Arial', 10, 'bold'), 
                                          fg='#e74c3c', bg='#f0f0f0')
        total_pengeluaran_label.pack(anchor='w', pady=2)
        
        saldo_label = tk.Label(summary_frame, text="Saldo: Rp 0", font=('Arial', 11, 'bold'), 
                              bg='#f0f0f0')
        saldo_label.pack(anchor='w', pady=2)
        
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
        
        def refresh_table(start="", end=""):
            # Clear existing data
            for item in tree.get_children():
                tree.delete(item)
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            query = "SELECT * FROM transaksi WHERE 1=1"
            params = []
            
            if start:
                query += " AND tanggal >= ?"
                params.append(start)
            
            if end:
                query += " AND tanggal <= ?"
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
            
            conn.close()
            
            # Update summary
            total_pemasukan_label.config(text=f"Total Pemasukan: Rp {total_pemasukan:,}")
            total_pengeluaran_label.config(text=f"Total Pengeluaran: Rp {total_pengeluaran:,}")
            saldo = total_pemasukan - total_pengeluaran
            saldo_color = '#27ae60' if saldo >= 0 else '#e74c3c'
            saldo_label.config(text=f"Saldo: Rp {saldo:,}", fg=saldo_color)
        
        # Initial load with current month
        refresh_table(start_date.get(), end_date.get())

    def cetak_laporan_pdf(self, start_date, end_date):
        """Mencetak laporan keuangan ke PDF berdasarkan filter"""
        try:
            # Get filtered transactions
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            query = "SELECT * FROM transaksi WHERE 1=1"
            params = []
            
            if start_date:
                query += " AND tanggal >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND tanggal <= ?"
                params.append(end_date)
            
            query += " ORDER BY tanggal DESC"
            
            cursor.execute(query, params)
            transactions = cursor.fetchall()
            conn.close()
            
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
            messagebox.showinfo("Sukses", f"Laporan keuangan berhasil disimpan sebagai PDF!\n\nFile: {file_path}")
            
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
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            query = "SELECT * FROM transaksi WHERE 1=1"
            params = []
            
            if start_date:
                query += " AND tanggal >= ?"
                params.append(start_date)
            
            if end_date:
                query += " AND tanggal <= ?"
                params.append(end_date)
            
            query += " ORDER BY tanggal DESC"
            
            cursor.execute(query, params)
            transactions = cursor.fetchall()
            conn.close()
            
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
            
            messagebox.showinfo("Sukses", "Laporan keuangan berhasil dikirim ke printer!")
            
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mencetak: {str(e)}")

    def show_manajemen_user(self):
        """Menampilkan menu manajemen user dengan CRUD lengkap"""
        self.clear_content_area()
        
        header = tk.Label(self.content_area, text="MANAJEMEN USER", 
                         font=('Arial', 18, 'bold'), bg='#f0f0f0')
        header.pack(pady=20)
        
        # Only admin can access user management
        if self.current_user['level'] != 'admin':
            tk.Label(self.content_area, text="Hanya administrator yang dapat mengakses fitur ini", 
                    font=('Arial', 12), bg='#f0f0f0', fg='red').pack(expand=True)
            return
        
        # Form input
        form_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        form_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(form_frame, text="Username", font=('Arial', 10), bg='#f0f0f0').grid(row=0, column=0, padx=5, pady=5, sticky='e')
        username_entry = tk.Entry(form_frame, font=('Arial', 10))
        username_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Password", font=('Arial', 10), bg='#f0f0f0').grid(row=0, column=2, padx=5, pady=5, sticky='e')
        password_entry = tk.Entry(form_frame, font=('Arial', 10), show='*')
        password_entry.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Nama Lengkap", font=('Arial', 10), bg='#f0f0f0').grid(row=1, column=0, padx=5, pady=5, sticky='e')
        nama_entry = tk.Entry(form_frame, font=('Arial', 10), width=30)
        nama_entry.grid(row=1, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Level", font=('Arial', 10), bg='#f0f0f0').grid(row=1, column=2, padx=5, pady=5, sticky='e')
        level_var = tk.StringVar()
        level_combo = ttk.Combobox(form_frame, textvariable=level_var, values=['admin', 'user'], font=('Arial', 10), state='readonly')
        level_combo.grid(row=1, column=3, padx=5, pady=5)
        
        # Additional user info
        tk.Label(form_frame, text="Tempat Lahir", font=('Arial', 10), bg='#f0f0f0').grid(row=2, column=0, padx=5, pady=5, sticky='e')
        tempat_lahir_entry = tk.Entry(form_frame, font=('Arial', 10))
        tempat_lahir_entry.grid(row=2, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Tanggal Lahir", font=('Arial', 10), bg='#f0f0f0').grid(row=2, column=2, padx=5, pady=5, sticky='e')
        tgl_lahir_entry = tk.Entry(form_frame, font=('Arial', 10))
        tgl_lahir_entry.grid(row=2, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="Jenis Kelamin", font=('Arial', 10), bg='#f0f0f0').grid(row=3, column=0, padx=5, pady=5, sticky='e')
        jk_var = tk.StringVar()
        jk_combo = ttk.Combobox(form_frame, textvariable=jk_var, values=['Laki-laki', 'Perempuan'], font=('Arial', 10), state='readonly')
        jk_combo.grid(row=3, column=1, padx=5, pady=5)
        
        tk.Label(form_frame, text="Jabatan", font=('Arial', 10), bg='#f0f0f0').grid(row=3, column=2, padx=5, pady=5, sticky='e')
        jabatan_entry = tk.Entry(form_frame, font=('Arial', 10))
        jabatan_entry.grid(row=3, column=3, padx=5, pady=5)
        
        tk.Label(form_frame, text="No. Telepon", font=('Arial', 10), bg='#f0f0f0').grid(row=4, column=0, padx=5, pady=5, sticky='e')
        telp_entry = tk.Entry(form_frame, font=('Arial', 10))
        telp_entry.grid(row=4, column=1, padx=5, pady=5)
        
        # Buttons
        button_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        button_frame.pack(fill=tk.X, padx=20, pady=5)
        
        def tambah_user():
            username = username_entry.get()
            password = password_entry.get()
            nama = nama_entry.get()
            level = level_var.get()
            tempat_lahir = tempat_lahir_entry.get()
            tgl_lahir = tgl_lahir_entry.get()
            jk = jk_var.get()
            jabatan = jabatan_entry.get()
            telp = telp_entry.get()
            
            if not username or not password or not nama or not level:
                messagebox.showerror("Error", "Username, Password, Nama, dan Level harus diisi!")
                return
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            try:
                cursor.execute(
                    "INSERT INTO users (username, password, nama, tempat_lahir, tanggal_lahir, jenis_kelamin, jabatan, no_telp, level) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (username, password, nama, tempat_lahir, tgl_lahir, jk, jabatan, telp, level)
                )
                conn.commit()
                messagebox.showinfo("Sukses", "User berhasil ditambahkan!")
                refresh_table()
                # Clear form
                username_entry.delete(0, tk.END)
                password_entry.delete(0, tk.END)
                nama_entry.delete(0, tk.END)
                level_var.set('')
                tempat_lahir_entry.delete(0, tk.END)
                tgl_lahir_entry.delete(0, tk.END)
                jk_var.set('')
                jabatan_entry.delete(0, tk.END)
                telp_entry.delete(0, tk.END)
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Username sudah ada!")
            finally:
                conn.close()
        
        tambah_btn = tk.Button(button_frame, text="+ Tambah User", font=('Arial', 10, 'bold'),
                              bg='#27ae60', fg='white', command=tambah_user)
        tambah_btn.pack(side=tk.LEFT, padx=5)
        
        # Table
        table_frame = tk.Frame(self.content_area, bg='#f0f0f0')
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        columns = ('NO', 'Username', 'Nama', 'Level', 'Jabatan', 'Telepon')
        tree = ttk.Treeview(table_frame, columns=columns, show='headings')
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        tree.column('Nama', width=150)
        tree.column('Jabatan', width=150)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        def refresh_table():
            # Clear existing data
            for item in tree.get_children():
                tree.delete(item)
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            cursor.execute("SELECT username, nama, level, jabatan, no_telp FROM users")
            rows = cursor.fetchall()
            conn.close()
            
            for i, row in enumerate(rows, 1):
                tree.insert('', tk.END, values=(
                    i, row[0], row[1], row[2], row[3] or '', row[4] or ''
                ))
        
        # Context menu for edit/delete
        context_menu = tk.Menu(tree, tearoff=0)
        context_menu.add_command(label="Edit", command=lambda: edit_user())
        context_menu.add_command(label="Hapus", command=lambda: hapus_user())
        
        def popup_menu(event):
            context_menu.post(event.x_root, event.y_root)
        
        tree.bind('<Button-3>', popup_menu)
        
        def edit_user():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Peringatan", "Pilih user yang akan diedit!")
                return
            
            item = tree.item(selected)
            values = item['values']
            username = values[1]  # username is at index 1
            
            # Open edit window
            edit_user_window(username)
        
        def hapus_user():
            selected = tree.focus()
            if not selected:
                messagebox.showwarning("Peringatan", "Pilih user yang akan dihapus!")
                return
            
            item = tree.item(selected)
            values = item['values']
            username = values[1]  # username is at index 1
            
            # Prevent deleting own account
            if username == self.current_user['username']:
                messagebox.showerror("Error", "Tidak dapat menghapus akun sendiri!")
                return
            
            if messagebox.askyesno("Konfirmasi", f"Apakah Anda yakin ingin menghapus user {username}?"):
                conn = sqlite3.connect('victory_finance.db')
                cursor = conn.cursor()
                cursor.execute("DELETE FROM users WHERE username=?", (username,))
                conn.commit()
                conn.close()
                messagebox.showinfo("Sukses", "User berhasil dihapus!")
                refresh_table()
        
        def edit_user_window(username):
            """Window untuk edit user"""
            # Get current data
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE username=?", (username,))
            user = cursor.fetchone()
            conn.close()
            
            if not user:
                messagebox.showerror("Error", "Data user tidak ditemukan!")
                return
            
            edit_window = tk.Toplevel(self.root)
            edit_window.title("Edit User")
            edit_window.geometry("500x400")
            edit_window.resizable(False, False)
            
            tk.Label(edit_window, text="EDIT DATA USER", font=('Arial', 14, 'bold')).pack(pady=10)
            
            form_frame = tk.Frame(edit_window)
            form_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
            
            # Username (readonly)
            tk.Label(form_frame, text="Username", font=('Arial', 10)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
            username_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            username_entry_edit.insert(0, user[1])
            username_entry_edit.config(state='readonly')
            username_entry_edit.grid(row=0, column=1, padx=5, pady=5, sticky='w')
            
            # Password
            tk.Label(form_frame, text="Password", font=('Arial', 10)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
            password_entry_edit = tk.Entry(form_frame, font=('Arial', 10), show='*')
            password_entry_edit.insert(0, user[2])
            password_entry_edit.grid(row=1, column=1, padx=5, pady=5, sticky='w')
            
            # Nama
            tk.Label(form_frame, text="Nama Lengkap", font=('Arial', 10)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
            nama_entry_edit = tk.Entry(form_frame, font=('Arial', 10), width=30)
            nama_entry_edit.insert(0, user[3])
            nama_entry_edit.grid(row=2, column=1, padx=5, pady=5, sticky='w')
            
            # Level
            tk.Label(form_frame, text="Level", font=('Arial', 10)).grid(row=3, column=0, padx=5, pady=5, sticky='e')
            level_var_edit = tk.StringVar(value=user[9])
            level_combo_edit = ttk.Combobox(form_frame, textvariable=level_var_edit, 
                                           values=['admin', 'user'], 
                                           font=('Arial', 10), state='readonly')
            level_combo_edit.grid(row=3, column=1, padx=5, pady=5, sticky='w')
            
            # Tempat Lahir
            tk.Label(form_frame, text="Tempat Lahir", font=('Arial', 10)).grid(row=4, column=0, padx=5, pady=5, sticky='e')
            tempat_lahir_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            tempat_lahir_entry_edit.insert(0, user[4] or "")
            tempat_lahir_entry_edit.grid(row=4, column=1, padx=5, pady=5, sticky='w')
            
            # Tanggal Lahir
            tk.Label(form_frame, text="Tanggal Lahir", font=('Arial', 10)).grid(row=5, column=0, padx=5, pady=5, sticky='e')
            tgl_lahir_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            tgl_lahir_entry_edit.insert(0, user[5] or "")
            tgl_lahir_entry_edit.grid(row=5, column=1, padx=5, pady=5, sticky='w')
            
            # Jenis Kelamin
            tk.Label(form_frame, text="Jenis Kelamin", font=('Arial', 10)).grid(row=6, column=0, padx=5, pady=5, sticky='e')
            jk_var_edit = tk.StringVar(value=user[6] or "")
            jk_combo_edit = ttk.Combobox(form_frame, textvariable=jk_var_edit, 
                                        values=['Laki-laki', 'Perempuan'], 
                                        font=('Arial', 10), state='readonly')
            jk_combo_edit.grid(row=6, column=1, padx=5, pady=5, sticky='w')
            
            # Jabatan
            tk.Label(form_frame, text="Jabatan", font=('Arial', 10)).grid(row=7, column=0, padx=5, pady=5, sticky='e')
            jabatan_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            jabatan_entry_edit.insert(0, user[7] or "")
            jabatan_entry_edit.grid(row=7, column=1, padx=5, pady=5, sticky='w')
            
            # Telepon
            tk.Label(form_frame, text="No. Telepon", font=('Arial', 10)).grid(row=8, column=0, padx=5, pady=5, sticky='e')
            telp_entry_edit = tk.Entry(form_frame, font=('Arial', 10))
            telp_entry_edit.insert(0, user[8] or "")
            telp_entry_edit.grid(row=8, column=1, padx=5, pady=5, sticky='w')
            
            def simpan_perubahan():
                password = password_entry_edit.get()
                nama = nama_entry_edit.get()
                level = level_var_edit.get()
                tempat_lahir = tempat_lahir_entry_edit.get()
                tgl_lahir = tgl_lahir_entry_edit.get()
                jk = jk_var_edit.get()
                jabatan = jabatan_entry_edit.get()
                telp = telp_entry_edit.get()
                
                if not password or not nama or not level:
                    messagebox.showerror("Error", "Password, Nama, dan Level harus diisi!")
                    return
                
                conn = sqlite3.connect('victory_finance.db')
                cursor = conn.cursor()
                cursor.execute(
                    "UPDATE users SET password=?, nama=?, tempat_lahir=?, tanggal_lahir=?, jenis_kelamin=?, jabatan=?, no_telp=?, level=? WHERE username=?",
                    (password, nama, tempat_lahir, tgl_lahir, jk, jabatan, telp, level, username)
                )
                conn.commit()
                conn.close()
                
                messagebox.showinfo("Sukses", "Data user berhasil diupdate!")
                edit_window.destroy()
                refresh_table()
            
            button_frame = tk.Frame(edit_window)
            button_frame.pack(pady=10)
            
            tk.Button(button_frame, text="Simpan", font=('Arial', 10, 'bold'),
                     bg='#3498db', fg='white', command=simpan_perubahan).pack(side=tk.LEFT, padx=10)
            tk.Button(button_frame, text="Batal", font=('Arial', 10),
                     command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
        
        # Initial load
        refresh_table()

    def show_pengaturan(self):
        """Menampilkan menu pengaturan"""
        self.clear_content_area()
        
        header = tk.Label(self.content_area, text="PENGATURAN", 
                         font=('Arial', 18, 'bold'), bg='#f0f0f0')
        header.pack(pady=20)
        
        # Get current settings
        conn = sqlite3.connect('victory_finance.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM pengaturan WHERE id=1")
        settings = cursor.fetchone()
        conn.close()
        
        settings_frame = tk.Frame(self.content_area, bg='white', relief='sunken', bd=1)
        settings_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Form pengaturan
        form_frame = tk.Frame(settings_frame, bg='white')
        form_frame.pack(expand=True, pady=20)
        
        tk.Label(form_frame, text="Nama CV", font=('Arial', 12), bg='white').grid(row=0, column=0, padx=10, pady=10, sticky='e')
        nama_cv_entry = tk.Entry(form_frame, font=('Arial', 12), width=40)
        nama_cv_entry.insert(0, settings[1] if settings else 'CV Victory Abadi Brothers')
        nama_cv_entry.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(form_frame, text="Alamat", font=('Arial', 12), bg='white').grid(row=1, column=0, padx=10, pady=10, sticky='e')
        alamat_entry = tk.Entry(form_frame, font=('Arial', 12), width=40)
        alamat_entry.insert(0, settings[2] if settings else 'Jl. Merdeka No. 10, Surabaya')
        alamat_entry.grid(row=1, column=1, padx=10, pady=10)
        
        tk.Label(form_frame, text="Telepon", font=('Arial', 12), bg='white').grid(row=2, column=0, padx=10, pady=10, sticky='e')
        telepon_entry = tk.Entry(form_frame, font=('Arial', 12), width=40)
        telepon_entry.insert(0, settings[3] if settings else '087776056107')
        telepon_entry.grid(row=2, column=1, padx=10, pady=10)
        
        tk.Label(form_frame, text="Email", font=('Arial', 12), bg='white').grid(row=3, column=0, padx=10, pady=10, sticky='e')
        email_entry = tk.Entry(form_frame, font=('Arial', 12), width=40)
        email_entry.insert(0, settings[4] if settings else 'victorybrothers@gmail.com')
        email_entry.grid(row=3, column=1, padx=10, pady=10)
        
        def simpan_pengaturan():
            nama_cv = nama_cv_entry.get()
            alamat = alamat_entry.get()
            telepon = telepon_entry.get()
            email = email_entry.get()
            
            conn = sqlite3.connect('victory_finance.db')
            cursor = conn.cursor()
            
            if settings:
                cursor.execute(
                    "UPDATE pengaturan SET nama_cv=?, alamat=?, telepon=?, email=? WHERE id=1",
                    (nama_cv, alamat, telepon, email)
                )
            else:
                cursor.execute(
                    "INSERT INTO pengaturan (nama_cv, alamat, telepon, email) VALUES (?, ?, ?, ?)",
                    (nama_cv, alamat, telepon, email)
                )
            
            conn.commit()
            conn.close()
            messagebox.showinfo("Sukses", "Pengaturan berhasil disimpan!")
        
        button_frame = tk.Frame(settings_frame, bg='white')
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Simpan Pengaturan", font=('Arial', 12, 'bold'),
                 bg='#3498db', fg='white', command=simpan_pengaturan).pack(side=tk.LEFT, padx=10)
        
        # Backup data section
        backup_frame = tk.Frame(settings_frame, bg='white')
        backup_frame.pack(pady=20)
        
        tk.Button(backup_frame, text="Backup Data", font=('Arial', 12),
                 bg='#f39c12', fg='white', command=self.backup_data).pack(pady=10)
    
    def backup_data(self):
        """Backup database to file"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".db",
            filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")]
        )
        
        if file_path:
            try:
                shutil.copy2('victory_finance.db', file_path)
                messagebox.showinfo("Sukses", f"Backup berhasil disimpan di: {file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"Gagal melakukan backup: {str(e)}")
    
    def logout(self):
        """Logout dari aplikasi"""
        if messagebox.askyesno("Konfirmasi", "Apakah Anda yakin ingin keluar dari sistem?"):
            if self.main_frame:
                self.main_frame.destroy()
            self.show_login()

if __name__ == "__main__":
    root = tk.Tk()
    app = FinancialApp(root)
    root.mainloop()