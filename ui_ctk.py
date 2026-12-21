"""
ui_ctk.py
Antarmuka grafis modern menggunakan CustomTkinter dengan palet hijau-putih
khas JajanRia untuk operasi CRUD murni SQLite.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk

from database import (
    KATEGORI_CHOICES,
    STATUS_CHOICES,
    JajanRiaDatabase,
    format_rupiah,
    validate_jajanan_input,
)

# Palet warna Hijau-Putih khas JajanRia
BG_APP = "#F7FAF8"
BG_CARD = "#FFFFFF"
BG_SUBTLE = "#EAF4EE"
BG_ROW_ALT = "#F4FAF6"
BG_SELECTED = "#D1FAE5"
BORDER_SAGE = "#C8E0D1"
TEXT_DARK = "#123524"
TEXT_MUTED = "#4D6F5D"

ACCENT_PRIMARY = "#16A34A"
ACCENT_PRIMARY_HOVER = "#15803D"
ACCENT_UPDATE = "#0F766E"
ACCENT_UPDATE_HOVER = "#115E59"

SUCCESS_TEXT = "#166534"
SUCCESS_BG = "#DCFCE7"
INFO_TEXT = "#0F766E"
INFO_BG = "#CCFBF1"
DANGER_TEXT = "#DC2626"
DANGER_BG = "#FEE2E2"
DANGER_HOVER = "#B91C1C"

BTN_NEUTRAL = "#E4EFE8"
BTN_NEUTRAL_HOVER = "#CFE2D6"


class JajanRiaCTkApp(ctk.CTk):
    """Jendela utama aplikasi CRUD JajanRia berbasis CustomTkinter."""

    def __init__(self, db: JajanRiaDatabase) -> None:
        super().__init__()
        self.db = db
        self.selected_id: int | None = None

        ctk.set_appearance_mode("light")
        self.title("JajanRia — Manajemen Data Jajanan (CustomTkinter)")
        self.geometry("1200x740")
        self.minsize(1000, 640)
        self.configure(fg_color=BG_APP)

        self._font_title = ("Segoe UI", 22, "bold")
        self._font_sub = ("Segoe UI", 12)
        self._font_section = ("Segoe UI", 15, "bold")
        self._font_label = ("Segoe UI", 12, "bold")
        self._font_body = ("Segoe UI", 12)

        self._configure_treeview_style()
        self._build_layout()
        self.refresh_table()

    def _configure_treeview_style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "JajanRia.Treeview",
            background=BG_CARD,
            foreground=TEXT_DARK,
            fieldbackground=BG_CARD,
            rowheight=32,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "JajanRia.Treeview.Heading",
            background=BG_SUBTLE,
            foreground=TEXT_DARK,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padding=(8, 7),
        )
        style.map(
            "JajanRia.Treeview",
            background=[("selected", BG_SELECTED)],
            foreground=[("selected", TEXT_DARK)],
        )

    def _build_layout(self) -> None:
        # 1. Header JajanRia
        header = ctk.CTkFrame(
            self,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_SAGE,
        )
        header.pack(fill="x", padx=20, pady=(16, 12))

        header_left = ctk.CTkFrame(header, fg_color="transparent")
        header_left.pack(side="left", padx=20, pady=14)

        title_row = ctk.CTkFrame(header_left, fg_color="transparent")
        title_row.pack(anchor="w")

        ctk.CTkLabel(
            title_row,
            text="JajanRia",
            font=self._font_title,
            text_color=ACCENT_PRIMARY,
        ).pack(side="left")
        ctk.CTkLabel(
            title_row,
            text="  |  Katalog Data Jajanan & Lapak UMKM",
            font=("Segoe UI", 17, "bold"),
            text_color=TEXT_DARK,
        ).pack(side="left")

        ctk.CTkLabel(
            header_left,
            text="Aplikasi CRUD SQLite untuk pendataan menu jajanan, harga, lokasi lapak, dan ketersediaan",
            font=self._font_sub,
            text_color=TEXT_MUTED,
        ).pack(anchor="w", pady=(3, 0))

        header_right = ctk.CTkFrame(header, fg_color="transparent")
        header_right.pack(side="right", padx=20, pady=14)

        ctk.CTkLabel(
            header_right,
            text="Mode UI: CustomTkinter (Modern)",
            font=("Segoe UI", 11, "bold"),
            text_color=SUCCESS_TEXT,
            fg_color=SUCCESS_BG,
            corner_radius=8,
            padx=12,
            pady=5,
        ).pack(anchor="e")

        self.summary_label = ctk.CTkLabel(
            header_right,
            text="Total: 0  |  Tersedia: 0  |  Habis: 0",
            font=("Segoe UI", 11, "bold"),
            text_color=TEXT_DARK,
            fg_color=BG_SUBTLE,
            corner_radius=8,
            padx=12,
            pady=4,
        )
        self.summary_label.pack(anchor="e", pady=(6, 0))

        # 2. Area Konten Utama (Kiri: Form Input, Kanan: Pencarian + Tabel)
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        body.grid_columnconfigure(0, weight=0, minsize=365)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        # Panel Kiri: Form Input (Scrollable agar tombol selalu terlihat di layar kecil)
        form_card = ctk.CTkFrame(
            body,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_SAGE,
            width=365,
        )
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        form_card.grid_propagate(False)

        form_inner = ctk.CTkScrollableFrame(
            form_card,
            fg_color="transparent",
            scrollbar_button_color=BORDER_SAGE,
            scrollbar_button_hover_color=TEXT_MUTED,
        )
        form_inner.pack(fill="both", expand=True, padx=10, pady=10)

        self.form_heading = ctk.CTkLabel(
            form_inner,
            text="Tambah Data Jajanan",
            font=self._font_section,
            text_color=TEXT_DARK,
        )
        self.form_heading.pack(anchor="w", padx=6)

        self.selected_badge = ctk.CTkLabel(
            form_inner,
            text="Mode: Tambah Baru",
            font=("Segoe UI", 11, "bold"),
            text_color=SUCCESS_TEXT,
            fg_color=BG_SUBTLE,
            corner_radius=6,
            padx=10,
            pady=3,
        )
        self.selected_badge.pack(anchor="w", padx=6, pady=(4, 12))

        # Nama Jajanan
        self._make_label(form_inner, "Nama Jajanan *")
        self.entry_nama = ctk.CTkEntry(
            form_inner,
            placeholder_text="Contoh: Kopi Susu Gula Aren",
            fg_color=BG_APP,
            border_color=BORDER_SAGE,
            text_color=TEXT_DARK,
            height=34,
        )
        self.entry_nama.pack(fill="x", padx=6, pady=(0, 10))

        # Kategori
        self._make_label(form_inner, "Kategori *")
        self.combo_kategori = ctk.CTkComboBox(
            form_inner,
            values=KATEGORI_CHOICES,
            fg_color=BG_APP,
            border_color=BORDER_SAGE,
            button_color=BORDER_SAGE,
            button_hover_color=BTN_NEUTRAL_HOVER,
            text_color=TEXT_DARK,
            dropdown_fg_color=BG_CARD,
            dropdown_text_color=TEXT_DARK,
            state="readonly",
            height=34,
        )
        self.combo_kategori.set(KATEGORI_CHOICES[0])
        self.combo_kategori.pack(fill="x", padx=6, pady=(0, 10))

        # Harga
        self._make_label(form_inner, "Harga (Rp) *")
        self.entry_harga = ctk.CTkEntry(
            form_inner,
            placeholder_text="Contoh: 15000",
            fg_color=BG_APP,
            border_color=BORDER_SAGE,
            text_color=TEXT_DARK,
            height=34,
        )
        self.entry_harga.pack(fill="x", padx=6, pady=(0, 10))

        # Lokasi / Lapak UMKM
        self._make_label(form_inner, "Lokasi / Lapak UMKM *")
        self.entry_lokasi = ctk.CTkEntry(
            form_inner,
            placeholder_text="Contoh: Warung Bu Tris — Kantin Utama",
            fg_color=BG_APP,
            border_color=BORDER_SAGE,
            text_color=TEXT_DARK,
            height=34,
        )
        self.entry_lokasi.pack(fill="x", padx=6, pady=(0, 10))

        # Status
        self._make_label(form_inner, "Status Ketersediaan *")
        self.combo_status = ctk.CTkComboBox(
            form_inner,
            values=STATUS_CHOICES,
            fg_color=BG_APP,
            border_color=BORDER_SAGE,
            button_color=BORDER_SAGE,
            button_hover_color=BTN_NEUTRAL_HOVER,
            text_color=TEXT_DARK,
            dropdown_fg_color=BG_CARD,
            dropdown_text_color=TEXT_DARK,
            state="readonly",
            height=34,
        )
        self.combo_status.set(STATUS_CHOICES[0])
        self.combo_status.pack(fill="x", padx=6, pady=(0, 10))

        # Catatan
        self._make_label(form_inner, "Catatan (Opsional)")
        self.text_catatan = ctk.CTkTextbox(
            form_inner,
            height=68,
            fg_color=BG_APP,
            border_width=1,
            border_color=BORDER_SAGE,
            text_color=TEXT_DARK,
            font=self._font_body,
        )
        self.text_catatan.pack(fill="x", padx=6, pady=(0, 14))

        # Tombol Aksi Form
        btn_row1 = ctk.CTkFrame(form_inner, fg_color="transparent")
        btn_row1.pack(fill="x", padx=6, pady=(0, 8))
        btn_row1.grid_columnconfigure(0, weight=1)
        btn_row1.grid_columnconfigure(1, weight=1)

        self.btn_add = ctk.CTkButton(
            btn_row1,
            text="Tambah Data",
            command=self.handle_create,
            fg_color=ACCENT_PRIMARY,
            hover_color=ACCENT_PRIMARY_HOVER,
            text_color="#FFFFFF",
            font=("Segoe UI", 12, "bold"),
            height=36,
        )
        self.btn_add.grid(row=0, column=0, sticky="ew", padx=(0, 5))

        self.btn_update = ctk.CTkButton(
            btn_row1,
            text="Simpan Perubahan",
            command=self.handle_update,
            fg_color=ACCENT_UPDATE,
            hover_color=ACCENT_UPDATE_HOVER,
            text_color="#FFFFFF",
            font=("Segoe UI", 12, "bold"),
            height=36,
            state="disabled",
        )
        self.btn_update.grid(row=0, column=1, sticky="ew", padx=(5, 0))

        self.btn_reset = ctk.CTkButton(
            form_inner,
            text="Batal / Reset Form",
            command=self.reset_form,
            fg_color=BTN_NEUTRAL,
            hover_color=BTN_NEUTRAL_HOVER,
            text_color=TEXT_DARK,
            font=("Segoe UI", 12, "bold"),
            height=34,
        )
        self.btn_reset.pack(fill="x", padx=6, pady=(0, 4))

        # Panel Kanan: Filter + Tabel Data + Status Feedback
        table_card = ctk.CTkFrame(
            body,
            fg_color=BG_CARD,
            corner_radius=14,
            border_width=1,
            border_color=BORDER_SAGE,
        )
        table_card.grid(row=0, column=1, sticky="nsew")

        table_inner = ctk.CTkFrame(table_card, fg_color="transparent")
        table_inner.pack(fill="both", expand=True, padx=18, pady=16)

        # Toolbar Pencarian & Filter
        filter_bar = ctk.CTkFrame(
            table_inner,
            fg_color=BG_SUBTLE,
            corner_radius=10,
            border_width=1,
            border_color=BORDER_SAGE,
        )
        filter_bar.pack(fill="x", pady=(0, 12))

        self.entry_search = ctk.CTkEntry(
            filter_bar,
            placeholder_text="Cari nama jajanan, lokasi lapak, atau catatan...",
            fg_color=BG_CARD,
            border_color=BORDER_SAGE,
            text_color=TEXT_DARK,
            height=34,
        )
        self.entry_search.pack(side="left", fill="x", expand=True, padx=(10, 8), pady=10)
        self.entry_search.bind("<KeyRelease>", lambda _e: self.refresh_table())

        self.filter_kategori = ctk.CTkComboBox(
            filter_bar,
            values=["Semua", *KATEGORI_CHOICES],
            command=lambda _v: self.refresh_table(),
            fg_color=BG_CARD,
            border_color=BORDER_SAGE,
            button_color=BORDER_SAGE,
            button_hover_color=BTN_NEUTRAL_HOVER,
            text_color=TEXT_DARK,
            dropdown_fg_color=BG_CARD,
            dropdown_text_color=TEXT_DARK,
            state="readonly",
            width=150,
            height=34,
        )
        self.filter_kategori.set("Semua")
        self.filter_kategori.pack(side="left", padx=(0, 8), pady=10)

        self.filter_status = ctk.CTkComboBox(
            filter_bar,
            values=["Semua", *STATUS_CHOICES],
            command=lambda _v: self.refresh_table(),
            fg_color=BG_CARD,
            border_color=BORDER_SAGE,
            button_color=BORDER_SAGE,
            button_hover_color=BTN_NEUTRAL_HOVER,
            text_color=TEXT_DARK,
            dropdown_fg_color=BG_CARD,
            dropdown_text_color=TEXT_DARK,
            state="readonly",
            width=115,
            height=34,
        )
        self.filter_status.set("Semua")
        self.filter_status.pack(side="left", padx=(0, 8), pady=10)

        ctk.CTkButton(
            filter_bar,
            text="Reset Filter",
            command=self.reset_filters,
            fg_color=BTN_NEUTRAL,
            hover_color=BTN_NEUTRAL_HOVER,
            text_color=TEXT_DARK,
            font=("Segoe UI", 12, "bold"),
            width=90,
            height=34,
        ).pack(side="left", padx=(0, 10), pady=10)

        # Wrapper Treeview
        tree_wrap = tk.Frame(table_inner, bg=BORDER_SAGE, bd=1)
        tree_wrap.pack(fill="both", expand=True)

        columns = ("id", "nama", "kategori", "harga", "lokasi", "status", "catatan")
        self.tree = ttk.Treeview(
            tree_wrap,
            columns=columns,
            show="headings",
            style="JajanRia.Treeview",
            selectmode="browse",
        )

        headings = {
            "id": ("ID", 45, "center"),
            "nama": ("Nama Jajanan", 185, "w"),
            "kategori": ("Kategori", 115, "center"),
            "harga": ("Harga", 95, "e"),
            "lokasi": ("Lokasi / Lapak UMKM", 205, "w"),
            "status": ("Status", 85, "center"),
            "catatan": ("Catatan", 175, "w"),
        }
        for col, (label, width, anchor) in headings.items():
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, anchor=anchor, minwidth=40)

        self.tree.tag_configure("even", background=BG_CARD)
        self.tree.tag_configure("odd", background=BG_ROW_ALT)
        self.tree.tag_configure("habis", foreground=DANGER_TEXT)

        y_scroll = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(tree_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        tree_wrap.grid_rowconfigure(0, weight=1)
        tree_wrap.grid_columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        # Banner Feedback & Footer Aksi Tabel
        table_footer = ctk.CTkFrame(table_inner, fg_color="transparent")
        table_footer.pack(fill="x", pady=(12, 0))

        self.feedback_label = ctk.CTkLabel(
            table_footer,
            text="Tip: Klik satu baris pada tabel untuk mengubah atau menghapus data.",
            font=("Segoe UI", 11),
            text_color=TEXT_MUTED,
            fg_color=BG_SUBTLE,
            corner_radius=8,
            padx=12,
            pady=6,
            anchor="w",
        )
        self.feedback_label.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.btn_delete = ctk.CTkButton(
            table_footer,
            text="Hapus Data Terpilih",
            command=self.handle_delete,
            fg_color=DANGER_TEXT,
            hover_color=DANGER_HOVER,
            text_color="#FFFFFF",
            font=("Segoe UI", 12, "bold"),
            height=34,
            state="disabled",
        )
        self.btn_delete.pack(side="right", padx=(8, 0))

        ctk.CTkButton(
            table_footer,
            text="Muat Ulang",
            command=self.refresh_table,
            fg_color=BTN_NEUTRAL,
            hover_color=BTN_NEUTRAL_HOVER,
            text_color=TEXT_DARK,
            font=("Segoe UI", 12, "bold"),
            height=34,
            width=100,
        ).pack(side="right")

    def _make_label(self, parent: ctk.CTkFrame, text: str) -> None:
        ctk.CTkLabel(
            parent,
            text=text,
            font=self._font_label,
            text_color=TEXT_DARK,
        ).pack(anchor="w", padx=6, pady=(0, 3))

    def _set_feedback(self, message: str, kind: str = "info") -> None:
        """Menampilkan umpan balik visual di footer tabel."""
        styles = {
            "info": (TEXT_MUTED, BG_SUBTLE),
            "success": (SUCCESS_TEXT, SUCCESS_BG),
            "error": (DANGER_TEXT, DANGER_BG),
        }
        fg, bg = styles.get(kind, styles["info"])
        self.feedback_label.configure(text=message, text_color=fg, fg_color=bg)

    def _read_form(self) -> tuple[dict | None, str | None]:
        return validate_jajanan_input(
            nama=self.entry_nama.get(),
            kategori=self.combo_kategori.get(),
            harga_raw=self.entry_harga.get(),
            lokasi=self.entry_lokasi.get(),
            status=self.combo_status.get(),
            catatan=self.text_catatan.get("1.0", "end-1c").strip(),
        )

    def refresh_table(self) -> None:
        """Memuat ulang isi tabel dan ringkasan statistik dari SQLite."""
        previous_id = self.selected_id

        try:
            items = self.db.get_all(
                keyword=self.entry_search.get(),
                kategori=self.filter_kategori.get(),
                status=self.filter_status.get(),
            )
            summary = self.db.get_summary()
        except Exception as exc:
            self._set_feedback(f"Gagal memuat data dari database: {exc}", "error")
            messagebox.showerror("Error Database", f"Gagal memuat data:\n{exc}")
            return

        for row in self.tree.get_children():
            self.tree.delete(row)

        present_ids: set[str] = set()
        for idx, item in enumerate(items):
            iid = str(item["id"])
            present_ids.add(iid)
            tags = ["odd" if idx % 2 else "even"]
            if item["status"] == "Habis":
                tags.append("habis")
            self.tree.insert(
                "",
                "end",
                iid=iid,
                values=(
                    item["id"],
                    item["nama"],
                    item["kategori"],
                    format_rupiah(item["harga"]),
                    item["lokasi"],
                    item["status"],
                    item["catatan"],
                ),
                tags=tuple(tags),
            )

        self.summary_label.configure(
            text=f"Total: {summary['total']}  |  Tersedia: {summary['tersedia']}  |  Habis: {summary['habis']}"
        )

        if previous_id is not None:
            if str(previous_id) in present_ids:
                self.tree.selection_set(str(previous_id))
            else:
                self._clear_form_fields_only()

    def reset_filters(self) -> None:
        self.entry_search.delete(0, "end")
        self.filter_kategori.set("Semua")
        self.filter_status.set("Semua")
        self.refresh_table()
        self._set_feedback("Filter pencarian telah direset.", "info")

    def _clear_form_fields_only(self) -> None:
        self.selected_id = None
        self.entry_nama.delete(0, "end")
        self.combo_kategori.set(KATEGORI_CHOICES[0])
        self.entry_harga.delete(0, "end")
        self.entry_lokasi.delete(0, "end")
        self.combo_status.set(STATUS_CHOICES[0])
        self.text_catatan.delete("1.0", "end")

        self.form_heading.configure(text="Tambah Data Jajanan")
        self.selected_badge.configure(
            text="Mode: Tambah Baru",
            text_color=SUCCESS_TEXT,
            fg_color=BG_SUBTLE,
        )
        self.btn_add.configure(state="normal")
        self.btn_update.configure(state="disabled")
        self.btn_delete.configure(state="disabled")

    def reset_form(self) -> None:
        self._clear_form_fields_only()
        for item in self.tree.selection():
            self.tree.selection_remove(item)
        self._set_feedback("Form siap untuk menambahkan data baru.", "info")

    def on_row_select(self, _event: object) -> None:
        selection = self.tree.selection()
        if not selection:
            return

        try:
            item_id = int(selection[0])
            item = self.db.get_by_id(item_id)
        except Exception as exc:
            self._set_feedback(f"Gagal membaca detail data: {exc}", "error")
            messagebox.showerror("Error Database", f"Gagal membaca data terpilih:\n{exc}")
            return

        if not item:
            self._clear_form_fields_only()
            self._set_feedback("Data yang dipilih sudah tidak tersedia di database.", "error")
            return

        self.selected_id = item_id
        self.entry_nama.delete(0, "end")
        self.entry_nama.insert(0, item["nama"])

        if item["kategori"] in KATEGORI_CHOICES:
            self.combo_kategori.set(item["kategori"])
        else:
            self.combo_kategori.set("Lainnya")

        self.entry_harga.delete(0, "end")
        self.entry_harga.insert(0, str(item["harga"]))

        self.entry_lokasi.delete(0, "end")
        self.entry_lokasi.insert(0, item["lokasi"])

        self.combo_status.set(
            item["status"] if item["status"] in STATUS_CHOICES else STATUS_CHOICES[0]
        )

        self.text_catatan.delete("1.0", "end")
        self.text_catatan.insert("1.0", item["catatan"])

        self.form_heading.configure(text=f"Ubah Data (#{item_id})")
        self.selected_badge.configure(
            text=f"Mode: Edit ID #{item_id}",
            text_color=INFO_TEXT,
            fg_color=INFO_BG,
        )
        self.btn_add.configure(state="disabled")
        self.btn_update.configure(state="normal")
        self.btn_delete.configure(state="normal")
        self._set_feedback(
            f"Mengedit '{item['nama']}' (ID #{item_id}). Klik 'Simpan Perubahan' untuk menyimpan.",
            "info",
        )

    def handle_create(self) -> None:
        data, err = self._read_form()
        if err or data is None:
            self._set_feedback(err or "Input tidak valid.", "error")
            messagebox.showwarning("Validasi Input", err or "Input tidak valid.")
            return

        try:
            new_id = self.db.create(**data)
        except Exception as exc:
            self._set_feedback(f"Gagal menambahkan data: {exc}", "error")
            messagebox.showerror("Error Database", f"Gagal menambahkan data:\n{exc}")
            return

        self.reset_form()
        self.refresh_table()
        msg = f"Data '{data['nama']}' (ID #{new_id}) berhasil ditambahkan."
        self._set_feedback(msg, "success")
        messagebox.showinfo("Berhasil", msg)

    def handle_update(self) -> None:
        if self.selected_id is None:
            self._set_feedback("Pilih baris pada tabel terlebih dahulu sebelum mengubah.", "error")
            messagebox.showwarning("Pilih Data", "Pilih baris pada tabel terlebih dahulu.")
            return

        data, err = self._read_form()
        if err or data is None:
            self._set_feedback(err or "Input tidak valid.", "error")
            messagebox.showwarning("Validasi Input", err or "Input tidak valid.")
            return

        target_id = self.selected_id
        try:
            updated = self.db.update(target_id, **data)
        except Exception as exc:
            self._set_feedback(f"Gagal memperbarui data: {exc}", "error")
            messagebox.showerror("Error Database", f"Gagal memperbarui data:\n{exc}")
            return

        if updated:
            self.reset_form()
            self.refresh_table()
            msg = f"Perubahan untuk '{data['nama']}' (ID #{target_id}) berhasil disimpan."
            self._set_feedback(msg, "success")
            messagebox.showinfo("Berhasil", msg)
        else:
            msg = f"Data ID #{target_id} tidak ditemukan atau gagal diperbarui."
            self._set_feedback(msg, "error")
            messagebox.showerror("Gagal", msg)

    def handle_delete(self) -> None:
        if self.selected_id is None:
            self._set_feedback("Pilih baris yang ingin dihapus terlebih dahulu.", "error")
            messagebox.showwarning("Pilih Data", "Pilih baris yang ingin dihapus terlebih dahulu.")
            return

        target_id = self.selected_id
        try:
            item = self.db.get_by_id(target_id)
        except Exception as exc:
            self._set_feedback(f"Gagal memverifikasi data: {exc}", "error")
            messagebox.showerror("Error Database", f"Gagal membaca data:\n{exc}")
            return

        nama_item = item["nama"] if item else f"ID #{target_id}"
        konfirmasi = messagebox.askyesno(
            "Konfirmasi Hapus",
            f"Apakah Anda yakin ingin menghapus data jajanan:\n\n'{nama_item}' (ID #{target_id})?",
        )
        if not konfirmasi:
            return

        try:
            deleted = self.db.delete(target_id)
        except Exception as exc:
            self._set_feedback(f"Gagal menghapus data: {exc}", "error")
            messagebox.showerror("Error Database", f"Gagal menghapus data:\n{exc}")
            return

        if deleted:
            self.reset_form()
            self.refresh_table()
            msg = f"Data '{nama_item}' (ID #{target_id}) berhasil dihapus."
            self._set_feedback(msg, "success")
            messagebox.showinfo("Terhapus", msg)
        else:
            msg = f"Data '{nama_item}' tidak ditemukan atau gagal dihapus."
            self._set_feedback(msg, "error")
            messagebox.showerror("Gagal", msg)


def run_app(db: JajanRiaDatabase) -> None:
    """Menjalankan aplikasi CustomTkinter."""
    app = JajanRiaCTkApp(db)
    app.mainloop()
