"""
ui_ctk.py
Antarmuka grafis CustomTkinter untuk aplikasi CRUD JajanRia (NySQL).
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk

from ui_helpers import (
    KATEGORI_CHOICES,
    LOGO_PATH,
    STATUS_CHOICES,
    JajanRiaStorage,
    format_rupiah,
    normalize_status,
    truncate_cell,
    validate_jajanan_input,
)

from storage_mysql import JajanRiaStorage

# Palet Warna JajanRia (Base #2E8B3D)
PRIMARY_GREEN = "#2E8B3D"
DARK_GREEN = "#1F632A"
SOFT_GREEN = "#EBF6ED"
TINT_GREEN = "#F7FBF8"
WHITE = "#FFFFFF"
BORDER_THIN = "#DCE7DE"
DELETE_RED = "#C62828"
DELETE_BG = "#FDECEC"


class _HoverTooltip:
    """Tooltip ringan untuk menampilkan teks penuh saat kursor diarahkan ke input."""

    def __init__(self, widget: tk.Widget, text_getter: object) -> None:
        self._widget = widget
        self._text_getter = text_getter
        self._tip_window: tk.Toplevel | None = None
        widget.bind("<Enter>", self._show, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<Destroy>", self._hide, add="+")

    def _show(self, _event: object = None) -> None:
        text = str(self._text_getter()).strip()
        if len(text) <= 28 or self._tip_window is not None:
            return
        x = self._widget.winfo_rootx() + 12
        y = self._widget.winfo_rooty() + self._widget.winfo_height() + 4
        tw = tk.Toplevel(self._widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(
            tw,
            text=text,
            bg=WHITE,
            fg=DARK_GREEN,
            relief="solid",
            bd=1,
            highlightbackground=BORDER_THIN,
            font=("Segoe UI", 9),
            padx=8,
            pady=4,
            wraplength=320,
            justify="left",
        )
        lbl.pack()
        self._tip_window = tw

    def _hide(self, _event: object = None) -> None:
        if self._tip_window is not None:
            try:
                self._tip_window.destroy()
            except Exception:
                pass
            self._tip_window = None


class JajanRiaCTkApp(ctk.CTk):
    """Jendela utama aplikasi CRUD JajanRia berbasis CustomTkinter."""

    def __init__(self, db: JajanRiaStorage) -> None:
        super().__init__()
        self.db = db
        self.selected_id: int | None = None
        self._icon_image: tk.PhotoImage | None = None
        self._logo_image: tk.PhotoImage | None = None

        ctk.set_appearance_mode("light")
        self.title("JajanRia")
        self.geometry("1200x680")
        self.minsize(980, 580)
        self.configure(fg_color=TINT_GREEN)

        self._font_title = ("Segoe UI", 20, "bold")
        self._font_subtitle = ("Segoe UI", 11)
        self._font_section = ("Segoe UI", 14, "bold")
        self._font_label = ("Segoe UI", 12, "bold")
        self._font_body = ("Segoe UI", 12)

        self._load_brand_assets()
        self._configure_treeview_style()
        self._build_layout()
        self.refresh_table()

    def _load_brand_assets(self) -> None:
        if not LOGO_PATH.exists():
            return
        try:
            self._icon_image = tk.PhotoImage(file=str(LOGO_PATH))
            self._logo_image = self._icon_image.subsample(8, 8)
            self.iconphoto(True, self._icon_image)
        except Exception:
            self._icon_image = None
            self._logo_image = None

    def _configure_treeview_style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "JajanRia.Treeview",
            background=WHITE,
            foreground=DARK_GREEN,
            fieldbackground=WHITE,
            rowheight=28,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "JajanRia.Treeview.Heading",
            background=SOFT_GREEN,
            foreground=DARK_GREEN,
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padding=(8, 6),
        )
        style.map(
            "JajanRia.Treeview",
            background=[("selected", SOFT_GREEN)],
            foreground=[("selected", DARK_GREEN)],
        )

    def _build_layout(self) -> None:
        # 1. Header Atas: Logo + Judul + Subtitle + 2 Pill Counter
        header = ctk.CTkFrame(
            self,
            fg_color=WHITE,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_THIN,
        )
        header.pack(fill="x", padx=16, pady=(10, 8))

        header_left = ctk.CTkFrame(header, fg_color="transparent")
        header_left.pack(side="left", padx=16, pady=8)

        if self._logo_image is not None:
            tk.Label(
                header_left,
                image=self._logo_image,
                bg=WHITE,
                bd=0,
            ).pack(side="left", padx=(0, 10))

        title_stack = ctk.CTkFrame(header_left, fg_color="transparent")
        title_stack.pack(side="left")

        ctk.CTkLabel(
            title_stack,
            text="JajanRia",
            font=self._font_title,
            text_color=PRIMARY_GREEN,
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_stack,
            text="Katalog Data Jajanan & Lapak UMKM",
            font=self._font_subtitle,
            text_color=DARK_GREEN,
        ).pack(anchor="w")

        header_right = ctk.CTkFrame(header, fg_color="transparent")
        header_right.pack(side="right", padx=16, pady=8)

        self.pill_total = ctk.CTkLabel(
            header_right,
            text="0 Jajanan",
            font=("Segoe UI", 12, "bold"),
            text_color=DARK_GREEN,
            fg_color=SOFT_GREEN,
            corner_radius=14,
            padx=12,
            pady=5,
        )
        self.pill_total.pack(side="left", padx=(0, 8))

        self.pill_tersedia = ctk.CTkLabel(
            header_right,
            text="0 Tersedia",
            font=("Segoe UI", 12, "bold"),
            text_color=PRIMARY_GREEN,
            fg_color=SOFT_GREEN,
            corner_radius=14,
            padx=12,
            pady=5,
        )
        self.pill_tersedia.pack(side="left")

        # 2. Area Konten Utama: Form (Kiri) + Toolbar & Tabel (Kanan)
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        body.grid_columnconfigure(0, weight=0, minsize=380)
        body.grid_columnconfigure(1, weight=1, minsize=540)
        body.grid_rowconfigure(0, weight=1)

        # Panel Kiri: Form CRUD ringkas agar seluruh tombol selalu terlihat tanpa scroll
        form_card = ctk.CTkFrame(
            body,
            fg_color=WHITE,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_THIN,
            width=380,
        )
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        form_card.grid_propagate(False)

        form_inner = ctk.CTkFrame(form_card, fg_color="transparent")
        form_inner.pack(fill="both", expand=True, padx=16, pady=12)
        form_inner.grid_columnconfigure(0, weight=1)

        self.form_heading = ctk.CTkLabel(
            form_inner,
            text="Tambah Data Jajanan",
            font=self._font_section,
            text_color=DARK_GREEN,
        )
        self.form_heading.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self._make_label(form_inner, "Nama Jajanan *", row=1)
        self.entry_nama = ctk.CTkEntry(
            form_inner,
            placeholder_text="Contoh: Kopi Susu Gula Aren",
            fg_color=WHITE,
            border_color=BORDER_THIN,
            text_color=DARK_GREEN,
            height=32,
        )
        self.entry_nama.grid(row=2, column=0, sticky="ew", pady=(0, 8))

        # Baris Kategori & Status berdampingan agar hemat tinggi & tetap lega
        cat_status_row = ctk.CTkFrame(form_inner, fg_color="transparent")
        cat_status_row.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        cat_status_row.grid_columnconfigure(0, weight=3, uniform="cs")
        cat_status_row.grid_columnconfigure(1, weight=2, uniform="cs")

        ctk.CTkLabel(
            cat_status_row,
            text="Kategori *",
            font=self._font_label,
            text_color=DARK_GREEN,
        ).grid(row=0, column=0, sticky="w", padx=(0, 6), pady=(0, 2))

        ctk.CTkLabel(
            cat_status_row,
            text="Status *",
            font=self._font_label,
            text_color=DARK_GREEN,
        ).grid(row=0, column=1, sticky="w", padx=(6, 0), pady=(0, 2))

        self.combo_kategori = ctk.CTkComboBox(
            cat_status_row,
            values=self.db.get_categories(),
            fg_color=WHITE,
            border_color=BORDER_THIN,
            button_color=SOFT_GREEN,
            button_hover_color=BORDER_THIN,
            text_color=DARK_GREEN,
            dropdown_fg_color=WHITE,
            dropdown_text_color=DARK_GREEN,
            state="normal",
            height=32,
            width=10,
        )
        self.combo_kategori.set(KATEGORI_CHOICES[0])
        self.combo_kategori.grid(row=1, column=0, sticky="ew", padx=(0, 6))

        self.combo_status = ctk.CTkComboBox(
            cat_status_row,
            values=STATUS_CHOICES,
            fg_color=WHITE,
            border_color=BORDER_THIN,
            button_color=SOFT_GREEN,
            button_hover_color=BORDER_THIN,
            text_color=DARK_GREEN,
            dropdown_fg_color=WHITE,
            dropdown_text_color=DARK_GREEN,
            state="readonly",
            height=32,
            width=10,
        )
        self.combo_status.set(STATUS_CHOICES[0])
        self.combo_status.grid(row=1, column=1, sticky="ew", padx=(6, 0))

        self._make_label(form_inner, "Harga (Rp) *", row=4)
        self.entry_harga = ctk.CTkEntry(
            form_inner,
            placeholder_text="Contoh: 15000",
            fg_color=WHITE,
            border_color=BORDER_THIN,
            text_color=DARK_GREEN,
            height=32,
        )
        self.entry_harga.grid(row=5, column=0, sticky="ew", pady=(0, 8))

        self._make_label(form_inner, "Lokasi / Lapak UMKM *", row=6)
        self.entry_lokasi = ctk.CTkEntry(
            form_inner,
            placeholder_text="Contoh: Warung Bu Tris — Kantin Utama",
            fg_color=WHITE,
            border_color=BORDER_THIN,
            text_color=DARK_GREEN,
            height=32,
        )
        self.entry_lokasi.grid(row=7, column=0, sticky="ew", pady=(0, 8))
        _HoverTooltip(self.entry_lokasi, self.entry_lokasi.get)

        self._make_label(form_inner, "Catatan", row=8)
        self.text_catatan = ctk.CTkTextbox(
            form_inner,
            height=48,
            fg_color=WHITE,
            border_width=1,
            border_color=BORDER_THIN,
            text_color=DARK_GREEN,
            font=self._font_body,
        )
        self.text_catatan.grid(row=9, column=0, sticky="ew", pady=(0, 10))

        # Grid Tombol Aksi 2x2: selalu terlihat penuh tanpa scroll
        btn_grid = ctk.CTkFrame(form_inner, fg_color="transparent")
        btn_grid.grid(row=10, column=0, sticky="ew")
        btn_grid.grid_columnconfigure(0, weight=1, uniform="form_btn")
        btn_grid.grid_columnconfigure(1, weight=1, uniform="form_btn")

        self.btn_add = ctk.CTkButton(
            btn_grid,
            text="+ Tambah",
            command=self.handle_create,
            fg_color=PRIMARY_GREEN,
            hover_color=DARK_GREEN,
            text_color=WHITE,
            font=("Segoe UI", 12, "bold"),
            height=34,
            width=10,
        )
        self.btn_add.grid(row=0, column=0, sticky="ew", padx=(0, 5), pady=(0, 6))

        self.btn_update = ctk.CTkButton(
            btn_grid,
            text="Update",
            command=self.handle_update,
            fg_color=SOFT_GREEN,
            hover_color=BORDER_THIN,
            text_color=DARK_GREEN,
            border_width=1,
            border_color=BORDER_THIN,
            font=("Segoe UI", 12, "bold"),
            height=34,
            width=10,
            state="disabled",
        )
        self.btn_update.grid(row=0, column=1, sticky="ew", padx=(5, 0), pady=(0, 6))

        self.btn_delete = ctk.CTkButton(
            btn_grid,
            text="Hapus",
            command=self.handle_delete,
            fg_color=DELETE_BG,
            hover_color=DELETE_BG,
            text_color=DELETE_RED,
            border_width=1,
            border_color=DELETE_RED,
            font=("Segoe UI", 12, "bold"),
            height=34,
            width=10,
            state="disabled",
        )
        self.btn_delete.grid(row=1, column=0, sticky="ew", padx=(0, 5))

        self.btn_reset = ctk.CTkButton(
            btn_grid,
            text="Bersihkan",
            command=self.reset_form,
            fg_color=SOFT_GREEN,
            hover_color=BORDER_THIN,
            text_color=DARK_GREEN,
            border_width=1,
            border_color=BORDER_THIN,
            font=("Segoe UI", 12, "bold"),
            height=34,
            width=10,
        )
        self.btn_reset.grid(row=1, column=1, sticky="ew", padx=(5, 0))

        # Panel Kanan: Toolbar Cari/Filter + Tabel Data + Footer Petunjuk/Counter
        table_card = ctk.CTkFrame(
            body,
            fg_color=WHITE,
            corner_radius=12,
            border_width=1,
            border_color=BORDER_THIN,
        )
        table_card.grid(row=0, column=1, sticky="nsew")

        table_inner = ctk.CTkFrame(table_card, fg_color="transparent")
        table_inner.pack(fill="both", expand=True, padx=14, pady=12)

        filter_bar = ctk.CTkFrame(
            table_inner,
            fg_color=TINT_GREEN,
            corner_radius=10,
            border_width=1,
            border_color=BORDER_THIN,
        )
        filter_bar.pack(fill="x", pady=(0, 10))
        filter_bar.grid_columnconfigure(0, weight=1)

        self.entry_search = ctk.CTkEntry(
            filter_bar,
            placeholder_text="Cari nama jajanan, lokasi, atau catatan...",
            fg_color=WHITE,
            border_color=BORDER_THIN,
            text_color=DARK_GREEN,
            height=32,
        )
        self.entry_search.grid(row=0, column=0, sticky="ew", padx=(10, 8), pady=8)
        self.entry_search.bind("<KeyRelease>", lambda _e: self.refresh_table())

        self.filter_kategori = ctk.CTkComboBox(
            filter_bar,
            values=["Semua", *self.db.get_categories()],
            command=lambda _v: self.refresh_table(),
            fg_color=WHITE,
            border_color=BORDER_THIN,
            button_color=SOFT_GREEN,
            button_hover_color=BORDER_THIN,
            text_color=DARK_GREEN,
            dropdown_fg_color=WHITE,
            dropdown_text_color=DARK_GREEN,
            state="readonly",
            width=140,
            height=32,
        )
        self.filter_kategori.set("Semua")
        self.filter_kategori.grid(row=0, column=1, padx=(0, 8), pady=8)

        self.filter_status = ctk.CTkComboBox(
            filter_bar,
            values=["Semua", *STATUS_CHOICES],
            command=lambda _v: self.refresh_table(),
            fg_color=WHITE,
            border_color=BORDER_THIN,
            button_color=SOFT_GREEN,
            button_hover_color=BORDER_THIN,
            text_color=DARK_GREEN,
            dropdown_fg_color=WHITE,
            dropdown_text_color=DARK_GREEN,
            state="readonly",
            width=110,
            height=32,
        )
        self.filter_status.set("Semua")
        self.filter_status.grid(row=0, column=2, padx=(0, 8), pady=8)

        ctk.CTkButton(
            filter_bar,
            text="Reset",
            command=self.reset_filters,
            fg_color=WHITE,
            hover_color=SOFT_GREEN,
            text_color=DARK_GREEN,
            border_width=1,
            border_color=BORDER_THIN,
            font=("Segoe UI", 12, "bold"),
            width=72,
            height=32,
        ).grid(row=0, column=3, padx=(0, 10), pady=8)

        tree_wrap = tk.Frame(table_inner, bg=BORDER_THIN, bd=1)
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
            "id": ("ID", 44, "center", 40),
            "nama": ("Nama Jajanan", 180, "w", 130),
            "kategori": ("Kategori", 110, "center", 90),
            "harga": ("Harga", 95, "e", 80),
            "lokasi": ("Lokasi / Lapak UMKM", 200, "w", 150),
            "status": ("Status", 85, "center", 75),
            "catatan": ("Catatan", 180, "w", 130),
        }
        for col, (label, width, anchor, minw) in headings.items():
            self.tree.heading(col, text=label)
            self.tree.column(col, width=width, anchor=anchor, minwidth=minw)

        self.tree.tag_configure("even", background=WHITE)
        self.tree.tag_configure("odd", background=TINT_GREEN)
        self.tree.tag_configure("habis", foreground=DELETE_RED)

        y_scroll = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(tree_wrap, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        tree_wrap.grid_rowconfigure(0, weight=1)
        tree_wrap.grid_columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        # Footer Tabel: Petunjuk klik baris + Counter Menampilkan X data
        table_footer = ctk.CTkFrame(table_inner, fg_color="transparent")
        table_footer.pack(fill="x", pady=(8, 0))

        ctk.CTkLabel(
            table_footer,
            text="Klik baris pada tabel untuk mengubah atau menghapus data.",
            font=("Segoe UI", 11),
            text_color=DARK_GREEN,
        ).pack(side="left")

        self.count_label = ctk.CTkLabel(
            table_footer,
            text="Menampilkan 0 data",
            font=("Segoe UI", 11, "bold"),
            text_color=PRIMARY_GREEN,
        )
        self.count_label.pack(side="right")

    def _make_label(self, parent: ctk.CTkFrame, text: str, row: int) -> None:
        ctk.CTkLabel(
            parent,
            text=text,
            font=self._font_label,
            text_color=DARK_GREEN,
        ).grid(row=row, column=0, sticky="w", pady=(0, 2))

    def _read_form(self) -> tuple[dict | None, str | None]:
        return validate_jajanan_input(
            nama=self.entry_nama.get(),
            kategori=self.combo_kategori.get(),
            harga_raw=self.entry_harga.get(),
            lokasi=self.entry_lokasi.get(),
            status=self.combo_status.get(),
            catatan=self.text_catatan.get("1.0", "end-1c").strip(),
        )

    def _sync_categories(self, categories: list[str]) -> None:
        """Menyinkronkan opsi kategori form dan filter dengan data JSON terbaru."""
        current_form_kat = self.combo_kategori.get()
        self.combo_kategori.configure(values=categories)
        if current_form_kat:
            self.combo_kategori.set(current_form_kat)

        filter_values = ["Semua", *categories]
        current_filter = self.filter_kategori.get()
        self.filter_kategori.configure(values=filter_values)
        if current_filter in filter_values:
            self.filter_kategori.set(current_filter)
        else:
            self.filter_kategori.set("Semua")

    def refresh_table(self) -> None:
        """Memuat ulang isi tabel, opsi kategori, dan pill counter dari JSON."""
        previous_id = self.selected_id

        try:
            categories = self.db.get_categories()
            self._sync_categories(categories)
            items = self.db.get_all(
                keyword=self.entry_search.get(),
                kategori=self.filter_kategori.get(),
                status=self.filter_status.get(),
            )
            summary = self.db.get_summary()
        except Exception as exc:
            messagebox.showerror("Error Database", f"Gagal memuat data:\n{exc}")
            return

        for row in self.tree.get_children():
            self.tree.delete(row)

        present_ids: set[str] = set()
        for idx, item in enumerate(items):
            iid = str(item["id"])
            present_ids.add(iid)
            tags = ["odd" if idx % 2 else "even"]
            if normalize_status(item.get("status", "")) == "Habis":
                tags.append("habis")
            self.tree.insert(
                "",
                "end",
                iid=iid,
                values=(
                    item["id"],
                    truncate_cell(item["nama"], 30),
                    item["kategori"],
                    format_rupiah(item["harga"]),
                    truncate_cell(item["lokasi"], 34),
                    item["status"],
                    truncate_cell(item["catatan"], 36),
                ),
                tags=tuple(tags),
            )

        self.pill_total.configure(text=f"{summary['total']} Jajanan")
        self.pill_tersedia.configure(text=f"{summary['tersedia']} Tersedia")
        self.count_label.configure(text=f"Menampilkan {len(items)} data")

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

    def _clear_form_fields_only(self) -> None:
        self.selected_id = None
        self.entry_nama.delete(0, "end")
        self.combo_kategori.set(KATEGORI_CHOICES[0])
        self.entry_harga.delete(0, "end")
        self.entry_lokasi.delete(0, "end")
        self.combo_status.set(STATUS_CHOICES[0])
        self.text_catatan.delete("1.0", "end")

        self.form_heading.configure(text="Tambah Data Jajanan")
        self.btn_add.configure(state="normal")
        self.btn_update.configure(
            state="disabled",
            fg_color=SOFT_GREEN,
            text_color=DARK_GREEN,
            border_color=BORDER_THIN,
        )
        self.btn_delete.configure(state="disabled")

    def reset_form(self) -> None:
        self._clear_form_fields_only()
        for item in self.tree.selection():
            self.tree.selection_remove(item)

    def on_row_select(self, _event: object) -> None:
        selection = self.tree.selection()
        if not selection:
            return

        try:
            item_id = int(selection[0])
            item = self.db.get_by_id(item_id)
        except Exception as exc:
            messagebox.showerror("Error Database", f"Gagal membaca data terpilih:\n{exc}")
            return

        if not item:
            self._clear_form_fields_only()
            return

        self.selected_id = item_id
        self.entry_nama.delete(0, "end")
        self.entry_nama.insert(0, item["nama"])

        self.combo_kategori.set(item["kategori"] or KATEGORI_CHOICES[0])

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
        self.btn_add.configure(state="disabled")
        self.btn_update.configure(
            state="normal",
            fg_color=PRIMARY_GREEN,
            text_color=WHITE,
            border_color=PRIMARY_GREEN,
        )
        self.btn_delete.configure(state="normal")

    def handle_create(self) -> None:
        data, err = self._read_form()
        if err or data is None:
            messagebox.showwarning("Validasi Input", err or "Input tidak valid.")
            return

        try:
            new_id = self.db.create(**data)
        except Exception as exc:
            messagebox.showerror("Error Database", f"Gagal menambahkan data:\n{exc}")
            return

        self.reset_form()
        self.refresh_table()
        messagebox.showinfo(
            "Berhasil",
            f"Data '{data['nama']}' (ID #{new_id}) berhasil ditambahkan.",
        )

    def handle_update(self) -> None:
        if self.selected_id is None:
            messagebox.showwarning("Pilih Data", "Pilih baris pada tabel terlebih dahulu.")
            return

        data, err = self._read_form()
        if err or data is None:
            messagebox.showwarning("Validasi Input", err or "Input tidak valid.")
            return

        target_id = self.selected_id
        try:
            updated = self.db.update(target_id, **data)
        except Exception as exc:
            messagebox.showerror("Error Database", f"Gagal memperbarui data:\n{exc}")
            return

        if updated:
            self.reset_form()
            self.refresh_table()
            messagebox.showinfo(
                "Berhasil",
                f"Perubahan untuk '{data['nama']}' (ID #{target_id}) berhasil disimpan.",
            )
        else:
            messagebox.showerror(
                "Gagal",
                f"Data ID #{target_id} tidak ditemukan atau gagal diperbarui.",
            )

    def handle_delete(self) -> None:
        if self.selected_id is None:
            messagebox.showwarning("Pilih Data", "Pilih baris yang ingin dihapus terlebih dahulu.")
            return

        target_id = self.selected_id
        try:
            item = self.db.get_by_id(target_id)
        except Exception as exc:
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
            messagebox.showerror("Error Database", f"Gagal menghapus data:\n{exc}")
            return

        if deleted:
            self.reset_form()
            self.refresh_table()
            messagebox.showinfo(
                "Terhapus",
                f"Data '{nama_item}' (ID #{target_id}) berhasil dihapus.",
            )
        else:
            messagebox.showerror(
                "Gagal",
                f"Data '{nama_item}' tidak ditemukan atau gagal dihapus.",
            )


def run_app(db: JajanRiaStorage) -> None:
    """Menjalankan aplikasi CustomTkinter."""
    app = JajanRiaCTkApp(db)
    app.mainloop()
