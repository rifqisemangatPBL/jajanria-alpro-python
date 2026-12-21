"""
database.py
Modul koneksi SQLite, inisialisasi tabel, validasi input, dan operasi CRUD murni
untuk aplikasi JajanRia (Tugas Alpro Python).
"""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

DB_PATH = Path(__file__).resolve().parent / "jajanria.db"

KATEGORI_CHOICES = [
    "Makanan Berat",
    "Camilan",
    "Minuman",
    "Kopi",
    "Tradisional",
    "Lainnya",
]

STATUS_CHOICES = [
    "Tersedia",
    "Habis",
]

SEED_DATA = [
    (
        "Ayam Geprek Sambal Korek",
        "Makanan Berat",
        15000,
        "Warung Bu Tris — Kantin Gedung Utama",
        "Tersedia",
        "Ayam krispi dengan sambal korek pedas segar.",
    ),
    (
        "Nasi Goreng Spesial",
        "Makanan Berat",
        13000,
        "Warung Bu Tris — Kantin Gedung Utama",
        "Tersedia",
        "Lengkap dengan telur orak-arik dan kerupuk.",
    ),
    (
        "Mie Aceh Daging Tumis",
        "Makanan Berat",
        22000,
        "Mie Aceh Bang Din — Gerbang Utama",
        "Tersedia",
        "Mie kuning tebal bumbu rempah kuah nyemek.",
    ),
    (
        "Pisang Goreng Madu Wijen",
        "Tradisional",
        10000,
        "Kedai Pisang Madu Bu Siti — Tower A",
        "Tersedia",
        "Isi 3 pcs, balutan madu karamel renyah.",
    ),
    (
        "Kopi Susu Gula Aren",
        "Kopi",
        12000,
        "Kedai Kopi Sudut — Ruko KDA",
        "Tersedia",
        "Espresso double shot, susu segar, gula aren.",
    ),
    (
        "Martabak Manis Cokelat Keju",
        "Camilan",
        20000,
        "Martabak Bangka Mahasiswa — Halte Kampus",
        "Habis",
        "Adonan bersarang tebal taburan cokelat keju.",
    ),
]


def format_rupiah(nominal: int) -> str:
    """Format angka integer menjadi string Rupiah (contoh: Rp 15.000)."""
    return f"Rp {nominal:,}".replace(",", ".")


def validate_jajanan_input(
    nama: str,
    kategori: str,
    harga_raw: str,
    lokasi: str,
    status: str,
    catatan: str = "",
) -> tuple[dict[str, Any] | None, str | None]:
    """
    Validasi input form sebelum Create/Update.
    Mengembalikan (data_bersih, None) jika valid, atau (None, pesan_error) jika tidak valid.
    """
    nama_clean = nama.strip()
    kategori_clean = kategori.strip()
    lokasi_clean = lokasi.strip()
    status_clean = status.strip()
    catatan_clean = catatan.strip()
    harga_str = harga_raw.strip()

    if not nama_clean:
        return None, "Nama jajanan wajib diisi."
    if not kategori_clean:
        return None, "Kategori wajib dipilih."
    if not harga_str:
        return None, "Harga wajib diisi."
    if not lokasi_clean:
        return None, "Lokasi / nama lapak UMKM wajib diisi."
    if status_clean not in STATUS_CHOICES:
        return None, f"Status harus salah satu dari: {', '.join(STATUS_CHOICES)}."

    # Bersihkan pemisah ribuan umum jika pengguna mengetik misal '15.000' atau 'Rp 15000'
    normalized_harga = (
        harga_str.lower()
        .replace("rp", "")
        .replace(".", "")
        .replace(",", "")
        .strip()
    )
    if not normalized_harga.isdigit():
        return None, "Harga harus berupa angka bulat positif (contoh: 15000)."

    harga_int = int(normalized_harga)
    if harga_int <= 0:
        return None, "Harga harus berupa angka bulat lebih dari 0 (contoh: 15000)."

    return {
        "nama": nama_clean,
        "kategori": kategori_clean,
        "harga": harga_int,
        "lokasi": lokasi_clean,
        "status": status_clean,
        "catatan": catatan_clean,
    }, None


class JajanRiaDatabase:
    """Pengelola koneksi SQLite dan operasi CRUD murni untuk tabel jajanan."""

    def __init__(self, db_path: str | Path = DB_PATH) -> None:
        self.db_path = str(db_path)
        self.init_db()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def init_db(self) -> None:
        """Membuat tabel jajanan jika belum ada dan mengisi data awal jika masih kosong."""
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS jajanan (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nama TEXT NOT NULL,
                    kategori TEXT NOT NULL,
                    harga INTEGER NOT NULL,
                    lokasi TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Tersedia',
                    catatan TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            count = conn.execute("SELECT COUNT(*) FROM jajanan").fetchone()[0]
            if count == 0:
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn.executemany(
                    """
                    INSERT INTO jajanan (nama, kategori, harga, lokasi, status, catatan, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    [
                        (nama, kat, harga, lok, st, cat, now, now)
                        for nama, kat, harga, lok, st, cat in SEED_DATA
                    ],
                )
            conn.commit()

    def create(
        self,
        nama: str,
        kategori: str,
        harga: int,
        lokasi: str,
        status: str = "Tersedia",
        catatan: str = "",
    ) -> int:
        """CREATE: Menambahkan data jajanan baru dengan parameterized query."""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO jajanan (nama, kategori, harga, lokasi, status, catatan, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (nama, kategori, harga, lokasi, status, catatan, now, now),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def get_all(
        self,
        keyword: str = "",
        kategori: str = "Semua",
        status: str = "Semua",
    ) -> list[dict[str, Any]]:
        """READ: Mengambil daftar jajanan dengan dukungan pencarian & filter ringan."""
        sql = """
            SELECT id, nama, kategori, harga, lokasi, status, catatan, created_at, updated_at
            FROM jajanan
            WHERE 1=1
        """
        params: list[Any] = []

        kw = keyword.strip()
        if kw:
            like = f"%{kw}%"
            sql += " AND (nama LIKE ? OR lokasi LIKE ? OR catatan LIKE ?)"
            params.extend([like, like, like])

        if kategori and kategori != "Semua":
            sql += " AND kategori = ?"
            params.append(kategori)

        if status and status != "Semua":
            sql += " AND status = ?"
            params.append(status)

        sql += " ORDER BY id DESC"

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()
            return [dict(row) for row in rows]

    def get_by_id(self, item_id: int) -> dict[str, Any] | None:
        """READ (Single): Mengambil satu data jajanan berdasarkan ID."""
        if item_id <= 0:
            return None
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT id, nama, kategori, harga, lokasi, status, catatan, created_at, updated_at
                FROM jajanan
                WHERE id = ?
                """,
                (item_id,),
            ).fetchone()
            return dict(row) if row else None

    def update(
        self,
        item_id: int,
        nama: str,
        kategori: str,
        harga: int,
        lokasi: str,
        status: str,
        catatan: str = "",
    ) -> bool:
        """UPDATE: Memperbarui data jajanan berdasarkan ID."""
        if item_id <= 0:
            return False
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._connect() as conn:
            cursor = conn.execute(
                """
                UPDATE jajanan
                SET nama = ?, kategori = ?, harga = ?, lokasi = ?, status = ?, catatan = ?, updated_at = ?
                WHERE id = ?
                """,
                (nama, kategori, harga, lokasi, status, catatan, now, item_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def delete(self, item_id: int) -> bool:
        """DELETE: Menghapus data jajanan berdasarkan ID."""
        if item_id <= 0:
            return False
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM jajanan WHERE id = ?", (item_id,))
            conn.commit()
            return cursor.rowcount > 0

    def get_summary(self) -> dict[str, int]:
        """Mengambil ringkasan jumlah total, tersedia, dan habis."""
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    SUM(CASE WHEN status = 'Tersedia' THEN 1 ELSE 0 END) AS tersedia,
                    SUM(CASE WHEN status = 'Habis' THEN 1 ELSE 0 END) AS habis
                FROM jajanan
                """
            ).fetchone()
            return {
                "total": int(row["total"] or 0),
                "tersedia": int(row["tersedia"] or 0),
                "habis": int(row["habis"] or 0),
            }
