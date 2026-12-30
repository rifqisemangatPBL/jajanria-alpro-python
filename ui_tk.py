"""
ui_tk.py
Antarmuka cadangan (fallback) Tkinter + ttk untuk aplikasi CRUD JajanRia (MySQL).
"""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from ui_helpers import (
    KATEGORI_CHOICES,
    LOGO_PATH,
    STATUS_CHOICES,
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

SEARCH_PLACEHOLDER = "Cari nama jajanan, lokasi, atau catatan..."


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


class JajanRiaTkApp(tk.Tk):
    """Jendela utama aplikasi CRUD JajanRia berbasis Tkinter + ttk."""

    def __init__(self, db: JajanRiaStorage) -> None:
        super().__init__()
        self.db = db
        self.selected_id: int | None = None
        self._search_has_placeholder = True
        self._icon_image: tk.PhotoImage | None = None
        self._logo_image: tk.PhotoImage | None = None

        self.title("JajanRia")
        self.geometry("1200x680")
        self.minsize(980, 580)
        self.configure(bg=TINT_GREEN)

        self._load_brand_assets()
        self._configure_ttk_styles()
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

    def _configure_ttk_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "JajanRia.TCombobox",
            fieldbackground=WHITE,
            background=SOFT_GREEN,
            foreground=DARK_GREEN,
            bordercolor=BORDER_THIN,
            arrowcolor=DARK_GREEN,
            padding=4,
        )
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

    def _make_card(self, parent: tk.Widget) -> tk.Frame:
        return tk.Frame(
            parent,
            bg=WHITE,
            highlightbackground=BORDER_THIN,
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
        fg: str = WHITE,
        border_color: str | None = None,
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
            disabledforeground=BORDER_THIN,
            relief="flat",
            bd=0,
            highlightbackground=border_color or bg,
            highlightthickness=1 if border_color else 0,
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=6,
            state=state,
        )
        btn.bind(
            "<Enter>",
            lambda _e: btn.configure(bg=hover_bg) if str(btn["state"]) == "normal" else None,
        )
        btn.bind("<Leave>", lambda _e: btn.configure(bg=btn._base_bg))
        btn._base_bg = bg  # type: ignore[attr-defined]
        return btn

    def _build_layout(self) -> None:
        # 1. Header Atas: Logo + Judul + Subtitle + 2 Pill Counter
        header = self._make_card(self)
        header.pack(fill="x", padx=16, pady=(10, 8))

        header_left = tk.Frame(header, bg=WHITE)
        header_left.pack(side="left", padx=16, pady=8)

        if self._logo_image is not None:
            tk.Label(
                header_left,
                image=self._logo_image,
                bg=WHITE,
                bd=0,
            ).pack(side="left", padx=(0, 10))

        title_stack = tk.Frame(header_left, bg=WHITE)
        title_stack.pack(side="left")

        tk.Label(
            title_stack,
            text="JajanRia",
            font=("Segoe UI", 17, "bold"),
            fg=PRIMARY_GREEN,
            bg=WHITE,
        ).pack(anchor="w")

        tk.Label(
            title_stack,
            text="Katalog Data Jajanan & Lapak UMKM",
            font=("Segoe UI", 9),
            fg=DARK_GREEN,
            bg=WHITE,
        ).pack(anchor="w")

        header_right = tk.Frame(header, bg=WHITE)
        header_right.pack(side="right", padx=16, pady=8)

        self.pill_total = tk.Label(
            header_right,
            text="0 Jajanan",
            font=("Segoe UI", 10, "bold"),
            fg=DARK_GREEN,
            bg=SOFT_GREEN,
            highlightbackground=BORDER_THIN,
            highlightthickness=1,
            padx=12,
            pady=4,
        )
        self.pill_total.pack(side="left", padx=(0, 8))

        self.pill_tersedia = tk.Label(
            header_right,
            text="0 Tersedia",
            font=("Segoe UI", 10, "bold"),
            fg=PRIMARY_GREEN,
            bg=SOFT_GREEN,
            highlightbackground=BORDER_THIN,
            highlightthickness=1,
            padx=12,
            pady=4,
        )
        self.pill_tersedia.pack(side="left")

        # 2. Area Konten Utama: Form (Kiri) + Toolbar & Tabel (Kanan)
        body = tk.Frame(self, bg=TINT_GREEN)
        body.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        body.grid_columnconfigure(0, weight=0, minsize=380)
        body.grid_columnconfigure(1, weight=1, minsize=540)
        body.grid_rowconfigure(0, weight=1)

        # Panel Kiri: Form CRUD ringkas agar seluruh tombol selalu terlihat tanpa scroll
        form_card = self._make_card(body)
        form_card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        form_card.configure(width=380)
        form_card.grid_propagate(False)

        form_inner = tk.Frame(form_card, bg=WHITE)
        form_inner.pack(fill="both", expand=True, padx=16, pady=12)
        form_inner.grid_columnconfigure(0, weight=1)

        self.form_heading = tk.Label(
            form_inner,
            text="Tambah Data Jajanan",
            font=("Segoe UI", 12, "bold"),
            fg=DARK_GREEN,
            bg=WHITE,
        )
        self.form_heading.grid(row=0, column=0, sticky="w", pady=(0, 8))

        self._make_label(form_inner, "Nama Jajanan *", row=1)
        self.entry_nama = self._make_entry(form_inner)
        self.entry_nama.grid(row=2, column=0, sticky="ew", pady=(0, 8), ipady=4)

        # Baris Kategori & Status berdampingan
        cat_status_row = tk.Frame(form_inner, bg=WHITE)
        cat_status_row.grid(row=3, column=0, sticky="ew", pady=(0, 8))
        cat_status_row.grid_columnconfigure(0, weight=3, uniform="cs")
        cat_status_row.grid_columnconfigure(1, weight=2, uniform="cs")

        tk.Label(
            cat_status_row,
            text="Kategori *",
            font=("Segoe UI", 10, "bold"),
            fg=DARK_GREEN,
            bg=WHITE,
        ).grid(row=0, column=0, sticky="w", padx=(0, 6), pady=(0, 2))

        tk.Label(
            cat_status_row,
            text="Status *",
            font=("Segoe UI", 10, "bold"),
            fg=DARK_GREEN,
            bg=WHITE,
        ).grid(row=0, column=1, sticky="w", padx=(6, 0), pady=(0, 2))

        self.var_kategori = tk.StringVar(value=KATEGORI_CHOICES[0])
        self.combo_kategori = ttk.Combobox(
            cat_status_row,
            textvariable=self.var_kategori,
            values=self.db.get_categories(),
            state="normal",
            style="JajanRia.TCombobox",
            font=("Segoe UI", 10),
        )
        self.combo_kategori.grid(row=1, column=0, sticky="ew", padx=(0, 6))

        self.var_status = tk.StringVar(value=STATUS_CHOICES[0])
        self.combo_status = ttk.Combobox(
            cat_status_row,
            textvariable=self.var_status,
            values=STATUS_CHOICES,
            state="readonly",
            style="JajanRia.TCombobox",
            font=("Segoe UI", 10),
        )
        self.combo_status.grid(row=1, column=1, sticky="ew", padx=(6, 0))

        self._make_label(form_inner, "Harga (Rp) *", row=4)
        self.entry_harga = self._make_entry(form_inner)
        self.entry_harga.grid(row=5, column=0, sticky="ew", pady=(0, 8), ipady=4)

        self._make_label(form_inner, "Lokasi / Lapak UMKM *", row=6)
        self.entry_lokasi = self._make_entry(form_inner)
        self.entry_lokasi.grid(row=7, column=0, sticky="ew", pady=(0, 8), ipady=4)
        _HoverTooltip(self.entry_lokasi, self.entry_lokasi.get)

        self._make_label(form_inner, "Catatan", row=8)
        self.text_catatan = tk.Text(
            form_inner,
            height=2,
            bg=WHITE,
            fg=DARK_GREEN,
            relief="flat",
            highlightbackground=BORDER_THIN,
            highlightthickness=1,
            font=("Segoe UI", 10),
            padx=8,
            pady=5,
        )
        self.text_catatan.grid(row=9, column=0, sticky="ew", pady=(0, 10))

        # Grid Tombol Aksi 2x2: selalu terlihat penuh tanpa scroll
        btn_grid = tk.Frame(form_inner, bg=WHITE)
        btn_grid.grid(row=10, column=0, sticky="ew")
        btn_grid.grid_columnconfigure(0, weight=1, uniform="form_btn")
        btn_grid.grid_columnconfigure(1, weight=1, uniform="form_btn")

        self.btn_add = self._make_button(
            btn_grid,
            text="+ Tambah",
            command=self.handle_create,
            bg=PRIMARY_GREEN,
            hover_bg=DARK_GREEN,
        )
        self.btn_add.grid(row=0, column=0, sticky="ew", padx=(0, 5), pady=(0, 6))

        self.btn_update = self._make_button(
            btn_grid,
            text="Update",
            command=self.handle_update,
            bg=SOFT_GREEN,
            hover_bg=BORDER_THIN,
            fg=DARK_GREEN,
            border_color=BORDER_THIN,
            state="disabled",
        )
        self.btn_update.grid(row=0, column=1, sticky="ew", padx=(5, 0), pady=(0, 6))

        self.btn_delete = self._make_button(
            btn_grid,
            text="Hapus",
            command=self.handle_delete,
            bg=DELETE_BG,
            hover_bg=DELETE_BG,
            fg=DELETE_RED,
            border_color=DELETE_RED,
            state="disabled",
        )
        self.btn_delete.grid(row=1, column=0, sticky="ew", padx=(0, 5))

        self.btn_reset = self._make_button(
            btn_grid,
            text="Bersihkan",
            command=self.reset_form,
            bg=SOFT_GREEN,
            hover_bg=BORDER_THIN,
            fg=DARK_GREEN,
            border_color=BORDER_THIN,
        )
        self.btn_reset.grid(row=1, column=1, sticky="ew", padx=(5, 0))

        # Panel Kanan: Toolbar Cari/Filter + Tabel Data + Footer Petunjuk/Counter
        table_card = self._make_card(body)
        table_card.grid(row=0, column=1, sticky="nsew")

        table_inner = tk.Frame(table_card, bg=WHITE)
        table_inner.pack(fill="both", expand=True, padx=14, pady=12)

        filter_bar = tk.Frame(
            table_inner,
            bg=TINT_GREEN,
            highlightbackground=BORDER_THIN,
            highlightthickness=1,
        )
        filter_bar.pack(fill="x", pady=(0, 10))
        filter_bar.grid_columnconfigure(0, weight=1)

        self.entry_search = tk.Entry(
            filter_bar,
            bg=WHITE,
            fg=DARK_GREEN,
            relief="flat",
            highlightbackground=BORDER_THIN,
            highlightthickness=1,
            font=("Segoe UI", 10),
        )
        self.entry_search.insert(0, SEARCH_PLACEHOLDER)
        self.entry_search.grid(row=0, column=0, sticky="ew", padx=(10, 8), pady=8, ipady=4)
        self.entry_search.bind("<FocusIn>", self._on_search_focus_in)
        self.entry_search.bind("<FocusOut>", self._on_search_focus_out)
        self.entry_search.bind("<KeyRelease>", lambda _e: self.refresh_table())

        self.var_filter_kat = tk.StringVar(value="Semua")
        self.filter_kategori = ttk.Combobox(
            filter_bar,
            textvariable=self.var_filter_kat,
            values=["Semua", *self.db.get_categories()],
            state="readonly",
            style="JajanRia.TCombobox",
            width=15,
            font=("Segoe UI", 10),
        )
        self.filter_kategori.grid(row=0, column=1, padx=(0, 8), pady=8)
        self.filter_kategori.bind("<<ComboboxSelected>>", lambda _e: self.refresh_table())

        self.var_filter_status = tk.StringVar(value="Semua")
        self.filter_status = ttk.Combobox(
            filter_bar,
            textvariable=self.var_filter_status,
            values=["Semua", *STATUS_CHOICES],
            state="readonly",
            style="JajanRia.TCombobox",
            width=11,
            font=("Segoe UI", 10),
        )
        self.filter_status.grid(row=0, column=2, padx=(0, 8), pady=8)
        self.filter_status.bind("<<ComboboxSelected>>", lambda _e: self.refresh_table())

        btn_filter_reset = self._make_button(
            filter_bar,
            text="Reset",
            command=self.reset_filters,
            bg=WHITE,
            hover_bg=SOFT_GREEN,
            fg=DARK_GREEN,
            border_color=BORDER_THIN,
        )
        btn_filter_reset.configure(pady=4, padx=12)
        btn_filter_reset.grid(row=0, column=3, padx=(0, 10), pady=8)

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
        table_footer = tk.Frame(table_inner, bg=WHITE)
        table_footer.pack(fill="x", pady=(8, 0))

        tk.Label(
            table_footer,
            text="Klik baris pada tabel untuk mengubah atau menghapus data.",
            font=("Segoe UI", 9),
            fg=DARK_GREEN,
            bg=WHITE,
        ).pack(side="left")

        self.count_label = tk.Label(
            table_footer,
            text="Menampilkan 0 data",
            font=("Segoe UI", 9, "bold"),
            fg=PRIMARY_GREEN,
            bg=WHITE,
        )
        self.count_label.pack(side="right")

    def _on_search_focus_in(self, _event: object) -> None:
        if self._search_has_placeholder:
            self.entry_search.delete(0, "end")
            self.entry_search.configure(fg=DARK_GREEN)
            self._search_has_placeholder = False

    def _on_search_focus_out(self, _event: object) -> None:
        if not self.entry_search.get().strip():
            self.entry_search.delete(0, "end")
            self.entry_search.insert(0, SEARCH_PLACEHOLDER)
            self._search_has_placeholder = True

    def _get_search_keyword(self) -> str:
        if self._search_has_placeholder:
            return ""
        return self.entry_search.get()

    def _make_label(self, parent: tk.Widget, text: str, row: int) -> None:
        tk.Label(
            parent,
            text=text,
            font=("Segoe UI", 10, "bold"),
            fg=DARK_GREEN,
            bg=WHITE,
        ).grid(row=row, column=0, sticky="w", pady=(0, 2))

    def _make_entry(self, parent: tk.Widget) -> tk.Entry:
        return tk.Entry(
            parent,
            bg=WHITE,
            fg=DARK_GREEN,
            relief="flat",
            highlightbackground=BORDER_THIN,
            highlightthickness=1,
            font=("Segoe UI", 10),
        )

    def _read_form(self) -> tuple[dict | None, str | None]:
        return validate_jajanan_input(
            nama=self.entry_nama.get(),
            kategori=self.var_kategori.get(),
            harga_raw=self.entry_harga.get(),
            lokasi=self.entry_lokasi.get(),
            status=self.var_status.get(),
            catatan=self.text_catatan.get("1.0", "end-1c").strip(),
        )

    def _sync_categories(self, categories: list[str]) -> None:
        """Menyinkronkan opsi kategori form dan filter dengan data JSON terbaru."""
        self.combo_kategori.configure(values=categories)
        filter_values = ["Semua", *categories]
        current_filter = self.var_filter_kat.get()
        self.filter_kategori.configure(values=filter_values)
        if current_filter not in filter_values:
            self.var_filter_kat.set("Semua")

    def refresh_table(self) -> None:
        """Memuat ulang isi tabel, opsi kategori, dan pill counter dari JSON."""
        previous_id = self.selected_id

        try:
            categories = self.db.get_categories()
            self._sync_categories(categories)
            items = self.db.get_all(
                keyword=self._get_search_keyword(),
                kategori=self.var_filter_kat.get(),
                status=self.var_filter_status.get(),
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
        self.entry_search.insert(0, SEARCH_PLACEHOLDER)
        self._search_has_placeholder = True
        self.var_filter_kat.set("Semua")
        self.var_filter_status.set("Semua")
        self.refresh_table()

    def _clear_form_fields_only(self) -> None:
        self.selected_id = None
        self.entry_nama.delete(0, "end")
        self.var_kategori.set(KATEGORI_CHOICES[0])
        self.entry_harga.delete(0, "end")
        self.entry_lokasi.delete(0, "end")
        self.var_status.set(STATUS_CHOICES[0])
        self.text_catatan.delete("1.0", "end")

        self.form_heading.configure(text="Tambah Data Jajanan")
        self.btn_add.configure(state="normal")
        self.btn_update._base_bg = SOFT_GREEN  # type: ignore[attr-defined]
        self.btn_update.configure(state="disabled", bg=SOFT_GREEN, fg=DARK_GREEN)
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

        self.var_kategori.set(item["kategori"] or KATEGORI_CHOICES[0])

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
        self.btn_add.configure(state="disabled")
        self.btn_update._base_bg = PRIMARY_GREEN  # type: ignore[attr-defined]
        self.btn_update.configure(state="normal", bg=PRIMARY_GREEN, fg=WHITE)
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
    """Menjalankan aplikasi Tkinter fallback."""
    app = JajanRiaTkApp(db)
    app.mainloop()
