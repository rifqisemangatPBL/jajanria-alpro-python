# JajanRia — Aplikasi CRUD Python (Tugas Alpro)

Aplikasi desktop sederhana berbasis Python + SQLite untuk melakukan operasi **CRUD murni (Create, Read, Update, Delete)** terhadap data jajanan dan lapak UMKM JajanRia.

## Struktur Modul

| File | Peran |
|---|---|
| `database.py` | Koneksi SQLite (`jajanria.db`), inisialisasi tabel `jajanan`, data awal, validasi input, dan class `JajanRiaDatabase` untuk operasi CRUD berparameter. |
| `ui_ctk.py` | Antarmuka utama modern berbasis `customtkinter` dengan palet hijau-putih khas JajanRia. |
| `ui_tk.py` | Antarmuka cadangan (*fallback*) berbasis `tkinter` + `ttk` bawaan Python dengan palet hijau-putih dan alur CRUD yang setara. |
| `main.py` | *Entry point* yang mencoba memuat `customtkinter` terlebih dahulu dan otomatis beralih ke `ui_tk.py` jika tidak tersedia. |
| `requirements.txt` | Daftar dependensi (`customtkinter`; `tkinter` & `sqlite3` sudah bawaan Python). |

## Cara Menjalankan

1. Masuk ke folder proyek:
   ```bash
   cd jajanria-alpro-python
   ```
2. *(Opsional)* Pasang `customtkinter` untuk mode tampilan modern:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi:
   ```bash
   python main.py
   ```

## Mekanisme Fallback UI

Saat `python main.py` dijalankan:
- Aplikasi mencoba mengimpor `customtkinter` dan menjalankan `ui_ctk.py` (**Mode UI: CustomTkinter (Modern)**).
- Jika `customtkinter` belum terpasang (`ImportError`) atau gagal diinisialisasi, `main.py` mencatat pesan fallback di konsol dan otomatis menjalankan `ui_tk.py` (**Mode UI: Tkinter / ttk (Fallback)**) sehingga aplikasi tetap dapat digunakan tanpa instalasi tambahan.

## Pemetaan Operasi CRUD

| Operasi | Fitur di Aplikasi | Implementasi di `database.py` |
|---|---|---|
| **Create** | Mengisi form (Nama, Kategori, Harga, Lokasi/Lapak, Status, Catatan) lalu klik **Tambah Data** | `JajanRiaDatabase.create()` (`INSERT INTO jajanan ...`) |
| **Read** | Menampilkan seluruh data di tabel, ringkasan jumlah, serta pencarian & filter Kategori/Status | `JajanRiaDatabase.get_all()`, `get_by_id()`, `get_summary()` (`SELECT ... FROM jajanan`) |
| **Update** | Klik baris pada tabel, ubah data di form, lalu klik **Simpan Perubahan** | `JajanRiaDatabase.update()` (`UPDATE jajanan SET ... WHERE id = ?`) |
| **Delete** | Klik baris pada tabel, klik **Hapus Data Terpilih**, lalu konfirmasi pada dialog | `JajanRiaDatabase.delete()` (`DELETE FROM jajanan WHERE id = ?`) |

## Catatan Perbaikan & Verifikasi Cepat

### Ringkasan Perbaikan
- **Perbaikan Alur Update & State Form:** Panel form kini *scrollable* sehingga tombol **Simpan Perubahan** tidak terpotong di layar beresolusi kecil/DPI tinggi; saat baris dipilih, ID record disimpan dengan aman, tombol **Tambah Data** dinonaktifkan sementara agar tidak terjadi duplikasi data, dan `refresh_table()` menjaga sinkronisasi seleksi dengan tabel.
- **Validasi & Penanganan Error:** Harga harus berupa angka bulat `> 0`, serta seluruh operasi SQLite (`create`, `get_all`, `get_by_id`, `update`, `delete`) dilindungi `try/except` dengan pesan umpan balik di banner footer maupun dialog.
- **Tema Hijau-Putih JajanRia:** Palet warna diperbarui ke putih bersih (`#FFFFFF` / `#F7FAF8`) dan nuansa hijau emerald/mint/sage di `ui_ctk.py`, `ui_tk.py`, serta indikator konsol di `main.py`.

### Cara Tes Cepat CRUD
1. Jalankan aplikasi:
   ```bash
   python main.py
   ```
2. **Create:** Isi Nama, Kategori, Harga (mis. `15000`), Lokasi, Status, lalu klik **Tambah Data** — pastikan data muncul di baris paling atas tabel.
3. **Read (Search & Filter):** Ketik kata kunci di kolom pencarian atau pilih filter Kategori/Status — pastikan tabel tersaring otomatis.
4. **Update:** Klik salah satu baris di tabel hingga badge berubah ke `Mode: Edit ID #<id>`, ubah harga atau status, lalu klik **Simpan Perubahan** — pastikan data di tabel langsung terbarui.
5. **Delete:** Klik baris di tabel, klik **Hapus Data Terpilih**, lalu konfirmasi **Yes** — pastikan baris terhapus dan ringkasan statistik di kanan atas ikut berkurang.
