"""
main.py
Entry point aplikasi CRUD JajanRia (Tugas Alpro Python).
Mencoba menjalankan antarmuka modern CustomTkinter (ui_ctk.py);
jika belum terpasang atau gagal inisialisasi, otomatis fallback ke Tkinter (ui_tk.py).
"""

from __future__ import annotations

from database import JajanRiaDatabase


def main() -> None:
    db = JajanRiaDatabase()
    print("[INFO] Database SQLite JajanRia siap digunakan.")

    try:
        import customtkinter  # noqa: F401
        from ui_ctk import run_app as run_ctk_app

        print("[MODE AKTIF] CustomTkinter — Tema Hijau-Putih JajanRia (ui_ctk.py)")
        run_ctk_app(db)
    except (ImportError, Exception) as exc:
        print(f"[FALLBACK] CustomTkinter tidak tersedia/gagal dimuat ({exc}).")
        print("[MODE AKTIF] Tkinter + ttk Fallback — Tema Hijau-Putih JajanRia (ui_tk.py)")
        from ui_tk import run_app as run_tk_app

        run_tk_app(db)


if __name__ == "__main__":
    main()
