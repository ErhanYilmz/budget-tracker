"""Transaction management view - add, edit, delete, filter."""
from datetime import date, datetime
from tkinter import messagebox

import customtkinter as ctk
from tkcalendar import DateEntry

from config import DEFAULT_CURRENCY


class TransactionView(ctk.CTkFrame):
    """Lists all transactions and provides a form for CRUD operations."""

    def __init__(self, master, db, on_refresh):
        super().__init__(master, fg_color="transparent")
        self.db = db
        self.on_refresh = on_refresh
        self.editing_id: int | None = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self, text="İşlemler",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 15))

        self._build_form()
        self._build_list()
        self._reload_categories()
        self._reload_list()

    # ------------------------------------------------------------------
    # Form (left side)
    # ------------------------------------------------------------------
    def _build_form(self):
        form = ctk.CTkFrame(self, corner_radius=12)
        form.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        form.grid_columnconfigure(0, weight=1)

        self.form_title = ctk.CTkLabel(
            form, text="Yeni İşlem Ekle",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.form_title.grid(row=0, column=0, padx=18, pady=(18, 12), sticky="w")

        # Type selector
        ctk.CTkLabel(form, text="Tip:").grid(row=1, column=0, padx=18, pady=(8, 2), sticky="w")
        self.type_var = ctk.StringVar(value="expense")
        type_frame = ctk.CTkFrame(form, fg_color="transparent")
        type_frame.grid(row=2, column=0, padx=18, sticky="ew")
        ctk.CTkRadioButton(
            type_frame, text="Gider", variable=self.type_var, value="expense",
            command=self._reload_categories,
        ).pack(side="left", padx=(0, 14))
        ctk.CTkRadioButton(
            type_frame, text="Gelir", variable=self.type_var, value="income",
            command=self._reload_categories,
        ).pack(side="left")

        # Category
        ctk.CTkLabel(form, text="Kategori:").grid(row=3, column=0, padx=18, pady=(12, 2), sticky="w")
        self.category_var = ctk.StringVar()
        self.category_menu = ctk.CTkOptionMenu(form, variable=self.category_var, values=[""])
        self.category_menu.grid(row=4, column=0, padx=18, sticky="ew")

        # Amount
        ctk.CTkLabel(form, text=f"Tutar ({DEFAULT_CURRENCY}):").grid(
            row=5, column=0, padx=18, pady=(12, 2), sticky="w"
        )
        self.amount_entry = ctk.CTkEntry(form, placeholder_text="örn. 250.50")
        self.amount_entry.grid(row=6, column=0, padx=18, sticky="ew")

        # Description
        ctk.CTkLabel(form, text="Açıklama:").grid(row=7, column=0, padx=18, pady=(12, 2), sticky="w")
        self.desc_entry = ctk.CTkEntry(form, placeholder_text="Opsiyonel")
        self.desc_entry.grid(row=8, column=0, padx=18, sticky="ew")

        # Date (uses tkcalendar DateEntry, not customtkinter — embed in a frame)
        ctk.CTkLabel(form, text="Tarih:").grid(row=9, column=0, padx=18, pady=(12, 2), sticky="w")
        self.date_entry = DateEntry(form, date_pattern="yyyy-mm-dd", width=18)
        self.date_entry.grid(row=10, column=0, padx=18, sticky="w")
        self.date_entry.set_date(date.today())

        # Buttons
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.grid(row=11, column=0, padx=18, pady=(20, 18), sticky="ew")
        btn_frame.grid_columnconfigure((0, 1), weight=1)

        self.save_btn = ctk.CTkButton(btn_frame, text="Kaydet", command=self._save)
        self.save_btn.grid(row=0, column=0, padx=(0, 6), sticky="ew")

        self.cancel_btn = ctk.CTkButton(
            btn_frame, text="Temizle", command=self._reset_form,
            fg_color="gray", hover_color="#666666",
        )
        self.cancel_btn.grid(row=0, column=1, padx=(6, 0), sticky="ew")

    # ------------------------------------------------------------------
    # List (right side)
    # ------------------------------------------------------------------
    def _build_list(self):
        wrapper = ctk.CTkFrame(self, corner_radius=12)
        wrapper.grid(row=1, column=1, sticky="nsew")
        wrapper.grid_columnconfigure(0, weight=1)
        wrapper.grid_rowconfigure(2, weight=1)

        # Header + search
        top = ctk.CTkFrame(wrapper, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 6))
        top.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            top, text="Tüm İşlemler",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        self.search_entry = ctk.CTkEntry(top, placeholder_text="Açıklama / kategori ara...")
        self.search_entry.grid(row=0, column=1, sticky="ew", padx=10)
        self.search_entry.bind("<KeyRelease>", lambda _e: self._reload_list())

        # Column headers
        header = ctk.CTkFrame(wrapper, fg_color=("gray85", "gray25"), corner_radius=6)
        header.grid(row=1, column=0, sticky="ew", padx=15, pady=(4, 0))
        header.grid_columnconfigure(2, weight=1)
        for col, txt, width in [
            (0, "Tarih", 100),
            (1, "Kategori", 160),
            (2, "Açıklama", 0),
            (3, "Tutar", 130),
            (4, "İşlem", 100),
        ]:
            ctk.CTkLabel(
                header, text=txt, width=width if width else 200,
                anchor="w", font=ctk.CTkFont(weight="bold"),
            ).grid(row=0, column=col, padx=8, pady=6, sticky="w")

        # Scrollable list
        self.list_frame = ctk.CTkScrollableFrame(wrapper, fg_color="transparent")
        self.list_frame.grid(row=2, column=0, sticky="nsew", padx=15, pady=(0, 15))
        self.list_frame.grid_columnconfigure(2, weight=1)

    # ------------------------------------------------------------------
    # Data binding
    # ------------------------------------------------------------------
    def _reload_categories(self):
        cats = self.db.get_categories(type_filter=self.type_var.get())
        self._cat_lookup = {c["name"]: c["id"] for c in cats}
        names = list(self._cat_lookup.keys()) or ["(önce kategori ekle)"]
        self.category_menu.configure(values=names)
        if names:
            self.category_var.set(names[0])

    def _reload_list(self):
        # Clear
        for child in self.list_frame.winfo_children():
            child.destroy()

        search = self.search_entry.get().strip() if hasattr(self, "search_entry") else ""
        rows = self.db.get_transactions(search=search or None)

        if not rows:
            ctk.CTkLabel(
                self.list_frame, text="Henüz işlem yok.", text_color="gray",
            ).grid(row=0, column=0, columnspan=5, padx=10, pady=20)
            return

        for i, t in enumerate(rows):
            row = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", pady=2)
            row.grid_columnconfigure(2, weight=1)

            ctk.CTkLabel(row, text=t["transaction_date"], width=100, anchor="w").grid(
                row=0, column=0, padx=8
            )
            ctk.CTkLabel(
                row, text=t["category_name"], width=160, anchor="w",
                text_color=t["color"],
            ).grid(row=0, column=1, padx=8)
            ctk.CTkLabel(row, text=t["description"] or "—", anchor="w").grid(
                row=0, column=2, padx=8, sticky="ew"
            )

            sign = "+" if t["category_type"] == "income" else "-"
            color = "#52C41A" if t["category_type"] == "income" else "#FF4D4F"
            ctk.CTkLabel(
                row,
                text=f"{sign}{t['amount']:,.2f} {DEFAULT_CURRENCY}",
                width=130, anchor="e",
                text_color=color,
                font=ctk.CTkFont(weight="bold"),
            ).grid(row=0, column=3, padx=8)

            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.grid(row=0, column=4, padx=4)
            ctk.CTkButton(
                actions, text="✏", width=30, height=24,
                command=lambda tx=t: self._edit(tx),
            ).pack(side="left", padx=2)
            ctk.CTkButton(
                actions, text="🗑", width=30, height=24,
                fg_color="#FF4D4F", hover_color="#CC3D3F",
                command=lambda tid=t["id"]: self._delete(tid),
            ).pack(side="left", padx=2)

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def _save(self):
        try:
            amount = float(self.amount_entry.get().replace(",", "."))
            if amount <= 0:
                raise ValueError("Tutar 0'dan büyük olmalı.")
        except ValueError as e:
            messagebox.showerror("Geçersiz tutar", f"Tutar geçerli bir sayı olmalı.\n{e}")
            return

        cat_name = self.category_var.get()
        if cat_name not in self._cat_lookup:
            messagebox.showerror("Kategori yok", "Geçerli bir kategori seç.")
            return
        category_id = self._cat_lookup[cat_name]
        description = self.desc_entry.get().strip()
        txn_date = self.date_entry.get_date().isoformat()

        if self.editing_id is None:
            self.db.add_transaction(category_id, amount, description, txn_date)
        else:
            self.db.update_transaction(self.editing_id, category_id, amount, description, txn_date)

        self._reset_form()
        self._reload_list()

    def _edit(self, t):
        self.editing_id = t["id"]
        self.form_title.configure(text="İşlemi Düzenle")
        self.type_var.set(t["category_type"])
        self._reload_categories()
        self.category_var.set(t["category_name"])
        self.amount_entry.delete(0, "end")
        self.amount_entry.insert(0, str(t["amount"]))
        self.desc_entry.delete(0, "end")
        self.desc_entry.insert(0, t["description"] or "")
        self.date_entry.set_date(datetime.fromisoformat(t["transaction_date"]).date())

    def _delete(self, txn_id):
        if not messagebox.askyesno("Silme onayı", "Bu işlemi silmek istediğinden emin misin?"):
            return
        self.db.delete_transaction(txn_id)
        self._reset_form()
        self._reload_list()

    def _reset_form(self):
        self.editing_id = None
        self.form_title.configure(text="Yeni İşlem Ekle")
        self.amount_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.date_entry.set_date(date.today())
        self.type_var.set("expense")
        self._reload_categories()
