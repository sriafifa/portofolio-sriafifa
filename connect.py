import mysql.connector
from mysql.connector import Error

def test_connection():
    print("🔍 Testing MySQL Connection to Laragon...")
    
    # Coba beberapa konfigurasi Laragon
    configs = [
        {
            'host': 'localhost',
            'user': 'root',
            'password': '',
            'port': 3306
        },
        {
            'host': '127.0.0.1', 
            'user': 'root',
            'password': 'root',
            'port': 3306
        },
        {
            'host': 'localhost',
            'user': 'root',
            'password': 'root', 
            'port': 3306
        }
    ]
    
    for i, config in enumerate(configs, 1):
        print(f"\n🔧 Mencoba konfigurasi {i}:")
        print(f"   Host: {config['host']}")
        print(f"   User: {config['user']}")
        print(f"   Password: {'***' if config['password'] else '(kosong)'}")
        print(f"   Port: {config['port']}")
        
        try:
            # Test koneksi basic
            connection = mysql.connector.connect(**config)
            
            if connection.is_connected():
                print("   ✅ BERHASIL TERHUBUNG!")
                
                # Test create database
                cursor = connection.cursor()
                cursor.execute("CREATE DATABASE IF NOT EXISTS victory_finance")
                print("   ✅ Database 'victory_finance' berhasil dibuat/tersedia")
                
                # Show all databases
                cursor.execute("SHOW DATABASES")
                databases = cursor.fetchall()
                print("   📊 Databases yang tersedia:")
                for db in databases:
                    print(f"      - {db[0]}")
                
                cursor.close()
                connection.close()
                return config  # Return config yang berhasil
                
        except Error as e:
            print(f"   ❌ GAGAL: {e}")
    
    print("\n❌ SEMUA KONFIGURASI GAGAL!")
    return None

def test_with_database():
    print("\n🔍 Testing dengan database 'victory_finance'...")
    
    configs = [
        {
            'host': 'localhost',
            'user': 'root',
            'password': '',
            'database': 'victory_finance',
            'port': 3306
        },
        {
            'host': '127.0.0.1',
            'user': 'root', 
            'password': 'root',
            'database': 'victory_finance',
            'port': 3306
        }
    ]
    
    for config in configs:
        try:
            connection = mysql.connector.connect(**config)
            if connection.is_connected():
                print(f"✅ BERHASIL terhubung ke database '{config['database']}'!")
                
                cursor = connection.cursor()
                
                # Test create table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS test_table (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        name VARCHAR(100),
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                print("✅ Test table berhasil dibuat!")
                
                cursor.close()
                connection.close()
                return config
                
        except Error as e:
            print(f"❌ Gagal: {e}")
    
    return None

if __name__ == "__main__":
    print("=" * 50)
    print("TEST KONEKSI MYSQL LARAGON")
    print("=" * 50)
    
    # Test 1: Basic connection
    working_config = test_connection()
    
    if working_config:
        print(f"\n🎉 KONFIGURASI YANG BERHASIL:")
        for key, value in working_config.items():
            print(f"   {key}: {value}")
        
        # Test 2: Dengan database
        db_config = test_with_database()
        
        if db_config:
            print(f"\n🚀 SEMUA TEST BERHASIL!")
            print("Anda bisa menggunakan konfigurasi ini:")
            print(f"host='{db_config['host']}'")
            print(f"user='{db_config['user']}'") 
            print(f"password='{db_config['password']}'")
            print(f"database='{db_config['database']}'")
            print(f"port={db_config['port']}")
        else:
            print("\n⚠️  Bisa konek MySQL tapi ada masalah dengan database")
    else:
        print("\n💥 TIDAK BISA TERHUBUNG KE MYSQL!")
        print("\n🔧 SOLUSI:")
        print("1. Pastikan Laragon sedang running")
        print("2. Klik 'Start All' di Laragon")
        print("3. Cek di System Tray - Laragon harus hijau")
        print("4. Coba restart Laragon sebagai Administrator")
        print("5. Cek port MySQL di Laragon Preferences")