"""
ui_tk.py
Antarmuka cadangan (fallback) menggunakan Tkinter + ttk bawaan Python
dengan palet hijau-putih khas JajanRia dan alur CRUD yang setara dengan ui_ctk.py.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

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

SEARCH_PLACEHOLDER = "Cari nama jajanan, lokasi lapak, atau catatan..."


class JajanRiaTkApp(tk.Tk):
    """Jendela utama aplikasi CRUD JajanRia berbasis Tkinter + ttk."""

    def __init__(self, db: JajanRiaDatabase) -> None:
        super().__init__()
        self.db = db
        self.selected_id: int | None = None
        self._search_has_placeholder = True

        self.title("JajanRia — Manajemen Data Jajanan (Tkinter Fallback)")
        self.geometry("1200x740")
        self.minsize(1000, 640)
        self.configure(bg=BG_APP)

        self._configure_ttk_styles()
        self._build_layout()
        self.refresh_table()

    def _configure_ttk_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "JajanRia.TCombobox",
            fieldbackground=BG_APP,
            background=BG_SUBTLE,
            foreground=TEXT_DARK,
            bordercolor=BORDER_SAGE,
            arrowcolor=TEXT_DARK,
            padding=5,
        )
        style.configure(
            "Filter.TCombobox",
            fieldbackground=BG_CARD,
            background=BG_SUBTLE,
            foreground=TEXT_DARK,
            bordercolor=BORDER_SAGE,
            arrowcolor=TEXT_DARK,
            padding=5,
        )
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

    def _make_card(self, parent: tk.Widget) -> tk.Frame:
        return tk.Frame(
            parent,
            bg=BG_CARD,
            highlightbackground=BORDER_SAGE,
            highlightthickness=1,
            bd=0,
        )

    def _make_button(
        self,
        parent: tk.Widget,
        text: str,
        command: object,
        bg: str,
        hover_bg: str,
        fg: str = "#FFFFFF",
        state: str = "normal",
    ) -> tk.Button:
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=hover_bg,
            activeforeground=fg,
            disabledforeground="#9BB5A6",
            relief="flat",
            bd=0,
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
            padx=12,
            pady=8,
            state=state,
        )
        btn.bind("<Enter>", lambda _e: btn.configure(bg=hover_bg) if str(btn["state"]) == "normal" else None)
        btn.bind("<Leave>", lambda _e: btn.configure(bg=bg))
        return btn

    def _build_layout(self) -> None:
        # 1. Header JajanRia
        header = self._make_card(self)
        header.pack(fill="x", padx=20, pady=(16, 12))

        header_left = tk.Frame(header, bg=BG_CARD)
        header_left.pack(side="left", padx=20, pady=14)

        title_row = tk.Frame(header_left, bg=BG_CARD)
        title_row.pack(anchor="w")

        tk.Label(
            title_row,
            text="JajanRia",
            font=("Segoe UI", 19, "bold"),
            fg=ACCENT_PRIMARY,
            bg=BG_CARD,
        ).pack(side="left")
        tk.Label(
            title_row,
            text="  |  Katalog Data Jajanan & Lapak UMKM",
            font=("Segoe UI", 14, "bold"),
            fg=TEXT_DARK,
            bg=BG_CARD,
        ).pack(side="left")

        tk.Label(
            header_left,
            text="Aplikasi CRUD SQLite untuk pendataan menu jajanan, harga, lokasi lapak, dan ketersediaan",
            font=("Segoe UI", 10),
            fg=TEXT_MUTED,
            bg=BG_CARD,
        ).pack(anchor="w", pady=(3, 0))

        header_right = tk.Frame(header, bg=BG_CARD)
        header_right.pack(side="right", padx=20, pady=14)

        tk.Label(
            header_right,
            text="Mode UI: Tkinter / ttk (Fallback)",
            font=("Segoe UI", 10, "bold"),
            fg=SUCCESS_TEXT,
            bg=SUCCESS_BG,
            padx=12,
            pady=5,
        ).pack(anchor="e")

        self.summary_label = tk.Label(
            header_right,
            text="Total: 0  |  Tersedia: 0  |  Habis: 0",
            font=("Segoe UI", 10, "bold"),
            fg=TEXT_DARK,
            bg=BG_SUBTLE,
            padx=12,
            pady=4,
        )
        self.summary_label.pack(anchor="e", pady=(6, 0))

        # 2. Area Konten Utama
        body = tk.Frame(self, bg=BG_APP)
        body.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        body.grid_columnconfigure(0, weight=0, minsize=365)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        # Panel Kiri: Form Input (dengan Canvas Scrollable agar tombol selalu terlihat)
        form_card = self._make_card(body)
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        form_card.configure(width=365)
        form_card.grid_propagate(False)

        form_canvas = tk.Canvas(form_card, bg=BG_CARD, highlightthickness=0, bd=0)
        form_scroll = ttk.Scrollbar(form_card, orient="vertical", command=form_canvas.yview)
        form_inner = tk.Frame(form_canvas, bg=BG_CARD)

        form_inner.bind(
            "<Configure>",
            lambda _e: form_canvas.configure(scrollregion=form_canvas.bbox("all")),
        )
        form_window = form_canvas.create_window((0, 0), window=form_inner, anchor="nw")
        form_canvas.bind(
            "<Configure>",
            lambda e: form_canvas.itemconfigure(form_window, width=e.width),
        )
        form_canvas.configure(yscrollcommand=form_scroll.set)

        form_canvas.pack(side="left", fill="both", expand=True, padx=(16, 4), pady=14)
        form_scroll.pack(side="right", fill="y", pady=14, padx=(0, 4))

        self.form_heading = tk.Label(
            form_inner,
            text="Tambah Data Jajanan",
            font=("Segoe UI", 13, "bold"),
            fg=TEXT_DARK,
            bg=BG_CARD,
        )
        self.form_heading.pack(anchor="w")

        self.selected_badge = tk.Label(
            form_inner,
            text="Mode: Tambah Baru",
            font=("Segoe UI", 10, "bold"),
            fg=SUCCESS_TEXT,
            bg=BG_SUBTLE,
            padx=10,
            pady=3,
        )
        self.selected_badge.pack(anchor="w", pady=(4, 12))

        # Nama Jajanan
        self._make_label(form_inner, "Nama Jajanan *")
        self.entry_nama = self._make_entry(form_inner)
        self.entry_nama.pack(fill="x", pady=(0, 10), ipady=5)

        # Kategori
        self._make_label(form_inner, "Kategori *")
        self.var_kategori = tk.StringVar(value=KATEGORI_CHOICES[0])
        self.combo_kategori = ttk.Combobox(
            form_inner,
            textvariable=self.var_kategori,
            values=KATEGORI_CHOICES,
            state="readonly",
            style="JajanRia.TCombobox",
            font=("Segoe UI", 10),
        )
        self.combo_kategori.pack(fill="x", pady=(0, 10))

        # Harga
        self._make_label(form_inner, "Harga (Rp) *")
        self.entry_harga = self._make_entry(form_inner)
        self.entry_harga.pack(fill="x", pady=(0, 10), ipady=5)

        # Lokasi / Lapak UMKM
        self._make_label(form_inner, "Lokasi / Lapak UMKM *")
        self.entry_lokasi = self._make_entry(form_inner)
        self.entry_lokasi.pack(fill="x", pady=(0, 10), ipady=5)

        # Status
        self._make_label(form_inner, "Status Ketersediaan *")
        self.var_status = tk.StringVar(value=STATUS_CHOICES[0])
        self.combo_status = ttk.Combobox(
            form_inner,
            textvariable=self.var_status,
            values=STATUS_CHOICES,
            state="readonly",
            style="JajanRia.TCombobox",
            font=("Segoe UI", 10),
        )
        self.combo_status.pack(fill="x", pady=(0, 10))

        # Catatan
        self._make_label(form_inner, "Catatan (Opsional)")
        self.text_catatan = tk.Text(
            form_inner,
            height=4,
            bg=BG_APP,
            fg=TEXT_DARK,
            relief="flat",
            highlightbackground=BORDER_SAGE,
            highlightthickness=1,
            font=("Segoe UI", 10),
            padx=8,
            pady=6,
        )
        self.text_catatan.pack(fill="x", pady=(0, 14))

        # Tombol Aksi Form
        btn_row1 = tk.Frame(form_inner, bg=BG_CARD)
        btn_row1.pack(fill="x", pady=(0, 8))
        btn_row1.grid_columnconfigure(0, weight=1)
        btn_row1.grid_columnconfigure(1, weight=1)

        self.btn_add = self._make_button(
            btn_row1,
            text="Tambah Data",
            command=self.handle_create,
            bg=ACCENT_PRIMARY,
            hover_bg=ACCENT_PRIMARY_HOVER,
        )
        self.btn_add.grid(row=0, column=0, sticky="ew", padx=(0, 5))

        self.btn_update = self._make_button(
            btn_row1,
            text="Simpan Perubahan",
            command=self.handle_update,
            bg=ACCENT_UPDATE,
            hover_bg=ACCENT_UPDATE_HOVER,
            state="disabled",
        )
        self.btn_update.grid(row=0, column=1, sticky="ew", padx=(5, 0))

        self.btn_reset = self._make_button(
            form_inner,
            text="Batal / Reset Form",
            command=self.reset_form,
            bg=BTN_NEUTRAL,
            hover_bg=BTN_NEUTRAL_HOVER,
            fg=TEXT_DARK,
        )
        self.btn_reset.pack(fill="x", pady=(0, 4))

        # Panel Kanan: Pencarian + Tabel + Status Feedback
        table_card = self._make_card(body)
        table_card.grid(row=0, column=1, sticky="nsew")

        table_inner = tk.Frame(table_card, bg=BG_CARD)
        table_inner.pack(fill="both", expand=True, padx=18, pady=16)

        filter_bar = tk.Frame(
            table_inner,
            bg=BG_SUBTLE,
            highlightbackground=BORDER_SAGE,
            highlightthickness=1,
        )
        filter_bar.pack(fill="x", pady=(0, 12))

        self.entry_search = tk.Entry(
            filter_bar,
            bg=BG_CARD,
            fg=TEXT_MUTED,
            relief="flat",
            highlightbackground=BORDER_SAGE,
            highlightthickness=1,
            font=("Segoe UI", 10),
        )
        self.entry_search.insert(0, SEARCH_PLACEHOLDER)
        self.entry_search.pack(side="left", fill="x", expand=True, padx=(10, 8), pady=10, ipady=5)
        self.entry_search.bind("<FocusIn>", self._on_search_focus_in)
        self.entry_search.bind("<FocusOut>", self._on_search_focus_out)
        self.entry_search.bind("<KeyRelease>", lambda _e: self.refresh_table())

        self.var_filter_kat = tk.StringVar(value="Semua")
        self.filter_kategori = ttk.Combobox(
            filter_bar,
            textvariable=self.var_filter_kat,
            values=["Semua", *KATEGORI_CHOICES],
            state="readonly",
            style="Filter.TCombobox",
            width=16,
            font=("Segoe UI", 10),
        )
        self.filter_kategori.pack(side="left", padx=(0, 8), pady=10)
        self.filter_kategori.bind("<<ComboboxSelected>>", lambda _e: self.refresh_table())

        self.var_filter_status = tk.StringVar(value="Semua")
        self.filter_status = ttk.Combobox(
            filter_bar,
            textvariable=self.var_filter_status,
            values=["Semua", *STATUS_CHOICES],
            state="readonly",
            style="Filter.TCombobox",
            width=12,
            font=("Segoe UI", 10),
        )
        self.filter_status.pack(side="left", padx=(0, 8), pady=10)
        self.filter_status.bind("<<ComboboxSelected>>", lambda _e: self.refresh_table())

        btn_filter_reset = self._make_button(
            filter_bar,
            text="Reset Filter",
            command=self.reset_filters,
            bg=BTN_NEUTRAL,
            hover_bg=BTN_NEUTRAL_HOVER,
            fg=TEXT_DARK,
        )
        btn_filter_reset.configure(pady=5, padx=10)
        btn_filter_reset.pack(side="left", padx=(0, 10), pady=10)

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
        table_footer = tk.Frame(table_inner, bg=BG_CARD)
        table_footer.pack(fill="x", pady=(12, 0))

        self.feedback_label = tk.Label(
            table_footer,
            text="Tip: Klik satu baris pada tabel untuk mengubah atau menghapus data.",
            font=("Segoe UI", 10),
            fg=TEXT_MUTED,
            bg=BG_SUBTLE,
            padx=12,
            pady=7,
            anchor="w",
        )
        self.feedback_label.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.btn_delete = self._make_button(
            table_footer,
            text="Hapus Data Terpilih",
            command=self.handle_delete,
            bg=DANGER_TEXT,
            hover_bg=DANGER_HOVER,
            state="disabled",
        )
        self.btn_delete.pack(side="right", padx=(8, 0))

        self._make_button(
            table_footer,
            text="Muat Ulang",
            command=self.refresh_table,
            bg=BTN_NEUTRAL,
            hover_bg=BTN_NEUTRAL_HOVER,
            fg=TEXT_DARK,
        ).pack(side="right")

    def _on_search_focus_in(self, _event: object) -> None:
        if self._search_has_placeholder:
            self.entry_search.delete(0, "end")
            self.entry_search.configure(fg=TEXT_DARK)
            self._search_has_placeholder = False

    def _on_search_focus_out(self, _event: object) -> None:
        if not self.entry_search.get().strip():
            self.entry_search.delete(0, "end")
            self.entry_search.insert(0, SEARCH_PLACEHOLDER)
            self.entry_search.configure(fg=TEXT_MUTED)
            self._search_has_placeholder = True

    def _get_search_keyword(self) -> str:
        if self._search_has_placeholder:
            return ""
        return self.entry_search.get()

    def _make_label(self, parent: tk.Widget, text: str) -> None:
        tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 10, "bold"),
            fg=TEXT_DARK,
            bg=BG_CARD,
        ).pack(anchor="w", pady=(0, 3))

    def _make_entry(self, parent: tk.Widget) -> tk.Entry:
        return tk.Entry(
            parent,
            bg=BG_APP,
            fg=TEXT_DARK,
            relief="flat",
            highlightbackground=BORDER_SAGE,
            highlightthickness=1,
            font=("Segoe UI", 10),
        )

    def _set_feedback(self, message: str, kind: str = "info") -> None:
        """Menampilkan umpan balik visual di footer tabel."""
        styles = {
            "info": (TEXT_MUTED, BG_SUBTLE),
            "success": (SUCCESS_TEXT, SUCCESS_BG),
            "error": (DANGER_TEXT, DANGER_BG),
        }
        fg, bg = styles.get(kind, styles["info"])
        self.feedback_label.configure(text=message, fg=fg, bg=bg)

    def _read_form(self) -> tuple[dict | None, str | None]:
        return validate_jajanan_input(
            nama=self.entry_nama.get(),
            kategori=self.var_kategori.get(),
            harga_raw=self.entry_harga.get(),
            lokasi=self.entry_lokasi.get(),
            status=self.var_status.get(),
            catatan=self.text_catatan.get("1.0", "end-1c").strip(),
        )

    def refresh_table(self) -> None:
        """Memuat ulang isi tabel dan ringkasan statistik dari SQLite."""
        previous_id = self.selected_id

        try:
            items = self.db.get_all(
                keyword=self._get_search_keyword(),
                kategori=self.var_filter_kat.get(),
                status=self.var_filter_status.get(),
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
        self.entry_search.insert(0, SEARCH_PLACEHOLDER)
        self.entry_search.configure(fg=TEXT_MUTED)
        self._search_has_placeholder = True
        self.var_filter_kat.set("Semua")
        self.var_filter_status.set("Semua")
        self.refresh_table()
        self._set_feedback("Filter pencarian telah direset.", "info")

    def _clear_form_fields_only(self) -> None:
        self.selected_id = None
        self.entry_nama.delete(0, "end")
        self.var_kategori.set(KATEGORI_CHOICES[0])
        self.entry_harga.delete(0, "end")
        self.entry_lokasi.delete(0, "end")
        self.var_status.set(STATUS_CHOICES[0])
        self.text_catatan.delete("1.0", "end")

        self.form_heading.configure(text="Tambah Data Jajanan")
        self.selected_badge.configure(
            text="Mode: Tambah Baru",
            fg=SUCCESS_TEXT,
            bg=BG_SUBTLE,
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
            self.var_kategori.set(item["kategori"])
        else:
            self.var_kategori.set("Lainnya")

        self.entry_harga.delete(0, "end")
        self.entry_harga.insert(0, str(item["harga"]))

        self.entry_lokasi.delete(0, "end")
        self.entry_lokasi.insert(0, item["lokasi"])

        self.var_status.set(
            item["status"] if item["status"] in STATUS_CHOICES else STATUS_CHOICES[0]
        )

        self.text_catatan.delete("1.0", "end")
        self.text_catatan.insert("1.0", item["catatan"])

        self.form_heading.configure(text=f"Ubah Data (#{item_id})")
        self.selected_badge.configure(
            text=f"Mode: Edit ID #{item_id}",
            fg=INFO_TEXT,
            bg=INFO_BG,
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
    """Menjalankan aplikasi Tkinter fallback."""
    app = JajanRiaTkApp(db)
    app.mainloop()
