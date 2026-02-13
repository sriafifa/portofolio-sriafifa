import os
import shutil
import sqlite3

# Sesuaikan jika path image_sources perlu diubah
image_sources = [
    r"C:\Users\HP\Pictures\cv.victory abadi brothers\420.000.webp",
    r"C:\Users\HP\Pictures\cv.victory abadi brothers\blender sharp Em-120-wh 504.webp",
    r"C:\Users\HP\Pictures\cv.victory abadi brothers\492.00.webp",
    r"C:\Users\HP\Pictures\cv.victory abadi brothers\hand mixer miyako hm-620 360.000.webp",
    r"C:\Users\HP\Pictures\cv.victory abadi brothers\headset komputer gaming 300.00.webp",
    r"C:\Users\HP\Pictures\cv.victory abadi brothers\lampu led ezviz smart buld L1 210.000.webp",
    r"C:\Users\HP\Pictures\cv.victory abadi brothers\laptop Notebook asus A516jao - Vips356 9.600.webp",
    r"C:\Users\HP\Pictures\cv.victory abadi brothers\mesin laminnating  hot and cold A4 330.000.webp",
    r"C:\Users\HP\Pictures\cv.victory abadi brothers\printer labell  1.020.webp",
    r"C:\Users\HP\Pictures\cv.victory abadi brothers\webcam 210.webp"
]

kodes = ['EL001','EL002','EL003','EL004','EL005','EL006','EL007','EL008','EL009','EL010']
image_dir = 'product_images'

os.makedirs(image_dir, exist_ok=True)

conn = sqlite3.connect('victory_finance.db')
cursor = conn.cursor()

copied = []
missing = []
failed = []
skipped = []

for kode, src in zip(kodes, image_sources):
    cursor.execute("SELECT gambar_path FROM barang WHERE kode_barang=?", (kode,))
    row = cursor.fetchone()
    if row and row[0]:
        skipped.append((kode, row[0]))
        continue

    if os.path.exists(src):
        _, ext = os.path.splitext(src)
        dest = os.path.join(image_dir, f"{kode}{ext}")
        try:
            shutil.copy2(src, dest)
            cursor.execute("UPDATE barang SET gambar_path=? WHERE kode_barang=?", (dest, kode))
            copied.append((kode, src, dest))
        except Exception as e:
            failed.append((kode, src, str(e)))
    else:
        missing.append((kode, src))

conn.commit()
conn.close()

print("=== Ringkasan update gambar ===")
print(f"Berhasil disalin: {len(copied)}")
for c in copied:
    print(f"  {c[0]}: {c[1]} -> {c[2]}")
print(f"Tidak ditemukan: {len(missing)}")
for m in missing:
    print(f"  {m[0]}: {m[1]}")
print(f"Gagal disalin: {len(failed)}")
for f in failed:
    print(f"  {f[0]}: {f[1]} -> {f[2]}")
print(f"Sudah ada path (skip): {len(skipped)}")
for s in skipped:
    print(f"  {s[0]}: {s[1]}")
