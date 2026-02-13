import os
import shutil
import sqlite3
import argparse

# Script: assign_images_folder.py
# Fungsinya: menyalin semua gambar dari folder sumber ke product_images, lalu mencocokkan file
# dengan kode barang berdasarkan keyword sederhana dan mengupdate kolom gambar_path di DB.

DEFAULT_SRC = r"C:\Users\HP\Pictures\cv.victory abadi brothers"
IMAGE_DIR = 'product_images'
VALID_EXT = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}

# Mapping sederhana: kode barang -> list of keywords yang mungkin ada di nama file
KEYWORD_MAP = {
    'EL001': ['camera', 'dome', 'hiksvision', '420'],
    'EL002': ['blender', 'sharp', 'em-120'],
    'EL003': ['dispenser', 'water', '492', '492.00'],
    'EL004': ['hand', 'mixer', 'miyako', 'hm-620', '360'],
    'EL005': ['headset', 'gaming', 'chg66', 'headset komputer', '300'],
    'EL006': ['lampu', 'ezviz', 'bulb', 'l1', '210'],
    'EL007': ['asus', 'laptop', 'a516', 'm415', '960'],
    'EL008': ['lamin', 'laminating', 'mesin laminating', '330'],
    'EL009': ['printer', 'thermal', 'blueprint', 'labell', '1020', '1.020'],
    'EL010': ['webcam', 'alvarus', '210']
}


def main(src_folder):
    src_folder = os.path.abspath(src_folder)
    if not os.path.isdir(src_folder):
        print(f"Folder sumber tidak ditemukan: {src_folder}")
        return

    os.makedirs(IMAGE_DIR, exist_ok=True)

    # Baca file-file gambar di folder sumber
    files = [f for f in os.listdir(src_folder) if os.path.splitext(f)[1].lower() in VALID_EXT]
    files = sorted(files)

    if not files:
        print(f"Tidak ditemukan file gambar di {src_folder}")
        return

    # Ambil data barang yang ada di DB
    conn = sqlite3.connect('victory_finance.db')
    cursor = conn.cursor()
    cursor.execute("SELECT kode_barang, gambar_path FROM barang")
    barang_rows = cursor.fetchall()
    kode_to_existing = {r[0]: r[1] for r in barang_rows}

    assigned = {}
    copied = []
    failed = []
    skipped_existing = []

    # Untuk cepat, kita coba cocokkan file berdasarkan keyword map
    for kode in KEYWORD_MAP.keys():
        if kode not in kode_to_existing:
            continue
        if kode_to_existing[kode]:
            skipped_existing.append(kode)

    # Iterate files and try to match to an unassigned kode
    for fname in files:
        low = fname.lower()
        matched_code = None
        for kode, keys in KEYWORD_MAP.items():
            # skip if already has gambar_path
            if kode in kode_to_existing and kode_to_existing[kode]:
                continue
            for k in keys:
                if k in low:
                    matched_code = kode
                    break
            if matched_code:
                break

        src = os.path.join(src_folder, fname)
        ext = os.path.splitext(fname)[1]
        # if matched, copy and update DB
        if matched_code:
            dest_name = f"{matched_code}{ext}"
            dest = os.path.join(IMAGE_DIR, dest_name)
            try:
                shutil.copy2(src, dest)
                cursor.execute("UPDATE barang SET gambar_path=? WHERE kode_barang=?", (dest, matched_code))
                assigned[matched_code] = dest
                copied.append((fname, matched_code))
            except Exception as e:
                failed.append((fname, str(e)))
        else:
            # tidak cocok dengan keyword manapun -> salin saja ke folder product_images tanpa update DB
            dest = os.path.join(IMAGE_DIR, fname)
            try:
                shutil.copy2(src, dest)
                copied.append((fname, None))
            except Exception as e:
                failed.append((fname, str(e)))

    conn.commit()
    conn.close()

    # Ringkasan
    print('=== Ringkasan assign_images_folder ===')
    print(f'Total file sumber: {len(files)}')
    print(f'Berhasil disalin: {len(copied)}')
    for c in copied:
        if c[1]:
            print(f'  {c[0]} -> kode {c[1]}')
        else:
            print(f'  {c[0]} -> disalin (tidak diassign)')
    print(f'Gagal disalin: {len(failed)}')
    for f in failed:
        print(f'  {f[0]} -> {f[1]}')
    print(f'Skipped (sudah ada gambar): {len(skipped_existing)}')
    if skipped_existing:
        print(' ', ', '.join(skipped_existing))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Assign images from folder into product_images and update DB')
    parser.add_argument('--src', default=DEFAULT_SRC, help='Folder sumber gambar (default sudah diisi)')
    args = parser.parse_args()
    main(args.src)
