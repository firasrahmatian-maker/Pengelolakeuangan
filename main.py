import json
import os
from datetime import datetime

DATA_FILE = 'data.json'

saldo = 0
transaksi = []

def simpan_data():
    try:
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump({'saldo': saldo, 'transaksi': transaksi}, f, ensure_ascii=False, indent=2)
    except IOError:
        print("Gagal menyimpan data.")


def muat_data():
    global saldo, transaksi
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                saldo = data.get('saldo', 0)
                transaksi = data.get('transaksi', [])
        except (json.JSONDecodeError, IOError):
            print("Gagal memuat data. Memulai dengan saldo 0 dan riwayat kosong.")


def tambah_pemasukan():
    global saldo, transaksi
    try:
        jumlah = float(input("Masukkan jumlah pemasukan: "))
        if jumlah <= 0:
            print("Jumlah harus lebih dari 0.")
            return
    except ValueError:
        print("Input tidak valid. Masukkan angka.")
        return
    keterangan = input("Keterangan (opsional): ").strip()
    saldo += jumlah
    transaksi.append({'type': 'pemasukan', 'jumlah': jumlah, 'keterangan': keterangan, 'waktu': datetime.now().isoformat()})
    simpan_data()
    print(f"Pemasukan sebesar {jumlah:.2f} berhasil ditambahkan. Saldo sekarang: {saldo:.2f}")


def tambah_pengeluaran():
    global saldo, transaksi
    try:
        jumlah = float(input("Masukkan jumlah pengeluaran: "))
        if jumlah <= 0:
            print("Jumlah harus lebih dari 0.")
            return
    except ValueError:
        print("Input tidak valid. Masukkan angka.")
        return
    if jumlah > saldo:
        print("Saldo tidak cukup.")
        return
    keterangan = input("Keterangan (opsional): ").strip()
    saldo -= jumlah
    transaksi.append({'type': 'pengeluaran', 'jumlah': jumlah, 'keterangan': keterangan, 'waktu': datetime.now().isoformat()})
    simpan_data()
    print(f"Pengeluaran sebesar {jumlah:.2f} berhasil dicatat. Saldo sekarang: {saldo:.2f}")


def lihat_saldo():
    print(f"Saldo saat ini: {saldo:.2f}")

def laporan():
    def _parse_date(s):
        try:
            return datetime.fromisoformat(s).date()
        except Exception:
            return None

    print("=== Laporan Rekap ===")
    print("Filter:")
    print("  1. Semua transaksi")
    print("  2. Harian (YYYY-MM-DD)")
    print("  3. Bulanan (YYYY-MM)")
    print("  4. Rentang tanggal (YYYY-MM-DD)")
    opsi = input("Pilih filter (1-4, enter=1): ").strip() or "1"

    filtered = transaksi
    if opsi == "2":
        tanggal = input("Masukkan tanggal (YYYY-MM-DD): ").strip()
        d = _parse_date(tanggal)
        if d:
            filtered = [t for t in transaksi if _parse_date(t.get('waktu','')) == d]
        else:
            print("Format tanggal tidak valid. Menampilkan semua transaksi.")
    elif opsi == "3":
        bulan = input("Masukkan bulan (YYYY-MM): ").strip()
        try:
            y, m = map(int, bulan.split("-"))
            filtered = [t for t in transaksi if datetime.fromisoformat(t.get('waktu','')).year == y and datetime.fromisoformat(t.get('waktu','')).month == m]
        except Exception:
            print("Format bulan tidak valid. Menampilkan semua transaksi.")
    elif opsi == "4":
        start = input("Tanggal mulai (YYYY-MM-DD): ").strip()
        end = input("Tanggal akhir  (YYYY-MM-DD): ").strip()
        d0 = _parse_date(start)
        d1 = _parse_date(end)
        if d0 and d1:
            if d1 < d0:
                print("Tanggal akhir lebih awal dari tanggal mulai. Menampilkan semua transaksi.")
            else:
                filtered = [t for t in transaksi if d0 <= _parse_date(t.get('waktu','')) <= d1]
        else:
            print("Format tanggal tidak valid. Menampilkan semua transaksi.")

    total_pemasukan = sum(t['jumlah'] for t in filtered if t['type'] == 'pemasukan')
    total_pengeluaran = sum(t['jumlah'] for t in filtered if t['type'] == 'pengeluaran')

    print("=== Hasil Laporan ===")
    print(f"Total pemasukan : {total_pemasukan:.2f}")
    print(f"Total pengeluaran: {total_pengeluaran:.2f}")
    print(f"Saldo saat ini   : {saldo:.2f}")

    if not filtered:
        print('\nTidak ada transaksi yang sesuai filter.')
        return

    # Pilih berapa transaksi yang ditampilkan
    pilihan_jumlah = input("Tampilkan berapa transaksi terakhir? (angka) atau ketik 'all' untuk semua (enter=10): ").strip()
    if pilihan_jumlah.lower() == 'all':
        to_show = list(reversed(filtered))
    else:
        try:
            n = int(pilihan_jumlah) if pilihan_jumlah else 10
            to_show = list(reversed(filtered))[:max(1, n)]
        except ValueError:
            print("Input tidak valid, menampilkan 10 transaksi terakhir.")
            to_show = list(reversed(filtered))[:10]

    print('\nRiwayat transaksi (terbaru):')
    for t in to_show:
        waktu = t.get('waktu', '-')
        jenis = "Masuk" if t['type'] == 'pemasukan' else "Keluar"
        keterangan = t.get('keterangan', '')
        print(f"{waktu} | {jenis:8} | {t['jumlah']:.2f} | {keterangan}")


def menu():
    print("=== Aplikasi Pengelola Uang Saku ===")
    print("1. Tambah pemasukan")
    print("2. Tambah pengeluaran")
    print("3. Lihat saldo")
    print("4. Laporan")
    print("5. Keluar")

muat_data()

while True:
    menu()
    pilihan = input("Pilih menu: ")

    if pilihan == "1":
        tambah_pemasukan()
    elif pilihan == "2":
        tambah_pengeluaran()
    elif pilihan == "3":
        lihat_saldo()
    elif pilihan == "4":
        laporan()
    elif pilihan == "5":
        print("Terima kasih!")
        break
    else:
        print("Pilihan tidak valid")