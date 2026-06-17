"""Recurring transactions view - manage automatic monthly transactions."""
from datetime import date
from tkinter import messagebox

import customtkinter as ctk

from config import DEFAULT_CURRENCY


class RecurringView(ctk.CTkFrame):
    """Lets users define recurring transactions that auto-apply each month."""

    def __init__(self, master, db, on_refresh):
        super().__init__(master, fg_color="transparent")
        self.db = db
        self.on_refresh = on_refresh
        self.editing_id = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self, text="🔁 Tekrarlayan İşlemler",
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
            form, text="Yeni Tekrarlayan İşlem",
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
        self.amount_entry = ctk.CTkEntry(form, placeholder_text="örn. 2500.00")
        self.amount_entry.grid(row=6, column=0, padx=18, sticky="ew")

        # Description
        ctk.CTkLabel(form, text="Açıklama:").grid(row=7, column=0, padx=18, pady=(12, 2), sticky="w")
        self.desc_entry = ctk.CTkEntry(form, placeholder_text="örn. Aylık kira")
        self.desc_entry.grid(row=8, column=0, padx=18, sticky="ew")

        # Day of month
        ctk.CTkLabel(form, text="Ayın kaçında tekrarlasın?:").grid(
            row=9, column=0, padx=18, pady=(12, 2), sticky="w"
        )
        self.day_entry = ctk.CTkEntry(form, placeholder_text="örn. 1")
        self.day_entry.grid(row=10, column=0, padx=18, sticky="ew")

        # Info label
        ctk.CTkLabel(
            form,
            text="💡 Kaydet butonuna basınca bu ay için\nişlem otomatik eklenir.",
            text_color="gray",
            font=ctk.CTkFont(size=12),
            justify="left",
        ).grid(row=11, column=0, padx=18, pady=(10, 0), sticky="w")

        # Buttons
        btn_frame = ctk.CTkFrame(form, fg_color="transparent")
        btn_frame.grid(row=12, column=0, padx=18, pady=(16, 18), sticky="ew")
        btn_frame.grid_columnconfigure((0, 1), weight=1)

        self.save_btn = ctk.CTkButton(btn_frame, text="Kaydet", command=self._save)
        self.save_btn.grid(row=0, column=0, padx=(0, 6), sticky="ew")

        ctk.CTkButton(
            btn_frame, text="Temizle", command=self._reset_form,
            fg_color="gray", hover_color="#666666",
        ).grid(row=0, column=1, padx=(6, 0), sticky="ew")

    # ------------------------------------------------------------------
    # List (right side)
    # ------------------------------------------------------------------
    def _build_list(self):
        wrapper = ctk.CTkFrame(self, corner_radius=12)
        wrapper.grid(row=1, column=1, sticky="nsew")
        wrapper.grid_columnconfigure(0, weight=1)
        wrapper.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            wrapper, text="Kayıtlı Tekrarlayan İşlemler",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, padx=15, pady=(15, 10), sticky="w")

        self.list_frame = ctk.CTkScrollableFrame(wrapper, fg_color="transparent")
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        self.list_frame.grid_columnconfigure(0, weight=1)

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
        for child in self.list_frame.winfo_children():
            child.destroy()

        rows = self.db.get_recurring_transactions()

        if not rows:
            ctk.CTkLabel(
                self.list_frame,
                text="Henüz tekrarlayan işlem yok.\nSoldan yeni bir tane ekle.",
                text_color="gray",
                justify="left",
            ).grid(row=0, column=0, padx=10, pady=20, sticky="w")
            return

        for i, r in enumerate(rows):
            card = ctk.CTkFrame(self.list_frame, corner_radius=10)
            card.grid(row=i, column=0, sticky="ew", pady=6)
            card.grid_columnconfigure(1, weight=1)

            sign = "+" if r["category_type"] == "income" else "-"
            color = "#52C41A" if r["category_type"] == "income" else "#FF4D4F"

            ctk.CTkLabel(
                card,
                text=f"{sign}{r['amount']:,.2f} {DEFAULT_CURRENCY}",
                font=ctk.CTkFont(size=18, weight="bold"),
                text_color=color,
            ).grid(row=0, column=0, padx=15, pady=(12, 2), sticky="w")

            ctk.CTkLabel(
                card,
                text=r["description"] or r["category_name"],
                font=ctk.CTkFont(size=13),
            ).grid(row=1, column=0, padx=15, pady=(0, 2), sticky="w")

            ctk.CTkLabel(
                card,
                text=f"📅 Her ayın {r['day_of_month']}'inde  •  🏷️ {r['category_name']}",
                text_color="gray",
                font=ctk.CTkFont(size=12),
            ).grid(row=2, column=0, padx=15, pady=(0, 12), sticky="w")

            btn_frame = ctk.CTkFrame(card, fg_color="transparent")
            btn_frame.grid(row=0, column=1, rowspan=3, padx=12, pady=8, sticky="e")

            ctk.CTkButton(
                btn_frame, text="✅ Uygula",
                width=90, height=30,
                fg_color="#1677FF", hover_color="#0958D9",
                command=lambda rec=r: self._apply(rec),
            ).pack(pady=3)

            ctk.CTkButton(
                btn_frame, text="✏ Düzenle",
                width=90, height=30,
                fg_color="gray", hover_color="#555555",
                command=lambda rec=r: self._edit(rec),
            ).pack(pady=3)

            ctk.CTkButton(
                btn_frame, text="🗑 Sil",
                width=90, height=30,
                fg_color="#FF4D4F", hover_color="#CC3D3F",
                command=lambda rid=r["id"]: self._delete(rid),
            ).pack(pady=3)

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def _save(self):
        try:
            amount = float(self.amount_entry.get().replace(",", "."))
            if amount <= 0:
                raise ValueError("Tutar 0'dan büyük olmalı.")
        except ValueError:
            messagebox.showerror("Geçersiz tutar", "Geçerli bir tutar girin.")
            return

        try:
            day = int(self.day_entry.get())
            if not 1 <= day <= 28:
                raise ValueError
        except ValueError:
            messagebox.showerror("Geçersiz gün", "Gün 1 ile 28 arasında olmalı.")
            return

        cat_name = self.category_var.get()
        if cat_name not in self._cat_lookup:
            messagebox.showerror("Kategori yok", "Geçerli bir kategori seç.")
            return

        category_id = self._cat_lookup[cat_name]
        description = self.desc_entry.get().strip()

        if self.editing_id is None:
            self.db.add_recurring_transaction(category_id, amount, description, day)
        else:
            self.db.update_recurring_transaction(self.editing_id, category_id, amount, description, day)

        self._reset_form()
        self._reload_list()

    def _apply(self, rec):
        """Add this recurring transaction as a real transaction for today's month."""
        today = date.today()
        try:
            day = min(rec["day_of_month"], 28)
            txn_date = date(today.year, today.month, day).isoformat()
        except ValueError:
            txn_date = today.isoformat()

        self.db.add_transaction(rec["category_id"], rec["amount"], rec["description"], txn_date)
        messagebox.showinfo(
            "Uygulandı",
            f"'{rec['description'] or rec['category_name']}' işlemi {txn_date} tarihiyle eklendi."
        )
        self.on_refresh()

    def _edit(self, rec):
        self.editing_id = rec["id"]
        self.form_title.configure(text="Tekrarlayan İşlemi Düzenle")
        self.type_var.set(rec["category_type"])
        self._reload_categories()
        self.category_var.set(rec["category_name"])
        self.amount_entry.delete(0, "end")
        self.amount_entry.insert(0, str(rec["amount"]))
        self.desc_entry.delete(0, "end")
        self.desc_entry.insert(0, rec["description"] or "")
        self.day_entry.delete(0, "end")
        self.day_entry.insert(0, str(rec["day_of_month"]))

    def _delete(self, rec_id):
        if not messagebox.askyesno("Silme onayı", "Bu tekrarlayan işlemi silmek istediğinden emin misin?"):
            return
        self.db.delete_recurring_transaction(rec_id)
        self._reload_list()

    def _reset_form(self):
        self.editing_id = None
        self.form_title.configure(text="Yeni Tekrarlayan İşlem")
        self.amount_entry.delete(0, "end")
        self.desc_entry.delete(0, "end")
        self.day_entry.delete(0, "end")
        self.type_var.set("expense")
        self._reload_categories()