from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent

LOGO_PATH = BASE_DIR / "assets" / "logo_jajanria.png"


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


def format_rupiah(nominal: int) -> str:
    """Format angka menjadi Rupiah."""
    return f"Rp {nominal:,}".replace(",", ".")


def truncate_cell(text: str, max_len: int = 36) -> str:
    """Memotong teks panjang agar tabel tetap rapi."""
    clean = " ".join(str(text).split())

    if len(clean) <= max_len:
        return clean

    return clean[: max_len - 3].rstrip() + "..."


def normalize_status(status: Any) -> str:
    """Menormalisasi status jajanan."""
    cleaned = str(status or "").strip().lower()

    if cleaned == "habis":
        return "Habis"

    if cleaned == "tersedia":
        return "Tersedia"

    return ""


def _parse_positive_int(raw_value: Any) -> int | None:
    """Mengubah input harga menjadi integer positif."""
    text = str(raw_value or "").strip()

    if not text:
        return None

    normalized = (
        text.lower()
        .replace("rp", "")
        .replace(".", "")
        .replace(",", "")
        .replace(" ", "")
        .strip()
    )

    if not normalized.isdigit():
        return None

    value = int(normalized)

    return value if value > 0 else None


def validate_jajanan_input(
    nama: str,
    kategori: str,
    harga_raw: str,
    lokasi: str,
    status: str,
    catatan: str = "",
) -> tuple[dict[str, Any] | None, str | None]:
    """Validasi input sebelum Create dan Update."""

    nama_clean = nama.strip()
    kategori_clean = " ".join(kategori.split())
    lokasi_clean = lokasi.strip()
    status_clean = normalize_status(status)
    catatan_clean = catatan.strip()

    if not nama_clean:
        return None, "Nama jajanan wajib diisi."

    if not kategori_clean:
        return None, "Kategori wajib dipilih atau diisi."

    if not str(harga_raw).strip():
        return None, "Harga wajib diisi."

    if not lokasi_clean:
        return None, "Lokasi / nama lapak UMKM wajib diisi."

    if status_clean not in STATUS_CHOICES:
        return None, (
            "Status harus salah satu dari: "
            f"{', '.join(STATUS_CHOICES)}."
        )

    harga_int = _parse_positive_int(harga_raw)

    if harga_int is None:
        return None, (
            "Harga harus berupa angka bulat lebih dari 0 "
            "(contoh: 15000)."
        )

    return {
        "nama": nama_clean,
        "kategori": kategori_clean,
        "harga": harga_int,
        "lokasi": lokasi_clean,
        "status": status_clean,
        "catatan": catatan_clean,
    }, None