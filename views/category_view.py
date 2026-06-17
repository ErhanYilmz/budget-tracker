"""Category management view."""
from tkinter import colorchooser, messagebox

import customtkinter as ctk


class CategoryView(ctk.CTkFrame):
    """Manage income/expense categories."""

    def __init__(self, master, db, on_refresh):
        super().__init__(master, fg_color="transparent")
        self.db = db
        self.on_refresh = on_refresh
        self.selected_color = "#888888"

        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            self, text="Kategoriler",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        self._build_form()
        self._build_list()
        self._reload()

    def _build_form(self):
        form = ctk.CTkFrame(self, corner_radius=12)
        form.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        form.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            form, text="Yeni Kategori",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, padx=18, pady=(18, 12), sticky="w")

        ctk.CTkLabel(form, text="Ad:").grid(row=1, column=0, padx=18, pady=(8, 2), sticky="w")
        self.name_entry = ctk.CTkEntry(form, placeholder_text="örn. Kahve")
        self.name_entry.grid(row=2, column=0, padx=18, sticky="ew")

        ctk.CTkLabel(form, text="Tip:").grid(row=3, column=0, padx=18, pady=(12, 2), sticky="w")
        self.type_var = ctk.StringVar(value="expense")
        type_frame = ctk.CTkFrame(form, fg_color="transparent")
        type_frame.grid(row=4, column=0, padx=18, sticky="ew")
        ctk.CTkRadioButton(type_frame, text="Gider", variable=self.type_var, value="expense").pack(
            side="left", padx=(0, 14)
        )
        ctk.CTkRadioButton(type_frame, text="Gelir", variable=self.type_var, value="income").pack(
            side="left"
        )

        ctk.CTkLabel(form, text="Renk:").grid(row=5, column=0, padx=18, pady=(12, 2), sticky="w")
        color_frame = ctk.CTkFrame(form, fg_color="transparent")
        color_frame.grid(row=6, column=0, padx=18, sticky="ew")
        self.color_preview = ctk.CTkFrame(color_frame, width=40, height=28, fg_color=self.selected_color)
        self.color_preview.pack(side="left", padx=(0, 10))
        self.color_preview.pack_propagate(False)
        ctk.CTkButton(color_frame, text="Renk Seç", width=100, command=self._pick_color).pack(side="left")

        ctk.CTkButton(form, text="Ekle", command=self._save).grid(
            row=7, column=0, padx=18, pady=(20, 18), sticky="ew"
        )

    def _build_list(self):
        wrapper = ctk.CTkFrame(self, corner_radius=12)
        wrapper.grid(row=1, column=1, sticky="nsew")
        wrapper.grid_columnconfigure(0, weight=1)
        wrapper.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            wrapper, text="Mevcut Kategoriler",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, padx=15, pady=(15, 6), sticky="w")

        self.list_frame = ctk.CTkScrollableFrame(wrapper, fg_color="transparent")
        self.list_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        self.list_frame.grid_columnconfigure(0, weight=1)

    def _reload(self):
        for child in self.list_frame.winfo_children():
            child.destroy()

        cats = self.db.get_categories()
        if not cats:
            ctk.CTkLabel(self.list_frame, text="Kategori yok.", text_color="gray").grid(
                row=0, column=0, padx=10, pady=20
            )
            return

        income = [c for c in cats if c["type"] == "income"]
        expense = [c for c in cats if c["type"] == "expense"]

        self._render_section("Gelir Kategorileri", income, 0)
        self._render_section("Gider Kategorileri", expense, len(income) + 2)

    def _render_section(self, title, items, start_row):
        ctk.CTkLabel(
            self.list_frame, text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="gray",
        ).grid(row=start_row, column=0, sticky="w", padx=4, pady=(8, 4))

        for i, c in enumerate(items, start=start_row + 1):
            row = ctk.CTkFrame(self.list_frame, fg_color="transparent")
            row.grid(row=i, column=0, sticky="ew", pady=2)
            row.grid_columnconfigure(1, weight=1)

            ctk.CTkLabel(row, text="●", text_color=c["color"], font=ctk.CTkFont(size=18)).grid(
                row=0, column=0, padx=(0, 8)
            )
            ctk.CTkLabel(row, text=c["name"], anchor="w").grid(row=0, column=1, sticky="w")
            ctk.CTkButton(
                row, text="Sil", width=60, height=24,
                fg_color="#FF4D4F", hover_color="#CC3D3F",
                command=lambda cid=c["id"]: self._delete(cid),
            ).grid(row=0, column=2, padx=8)

    def _pick_color(self):
        color = colorchooser.askcolor(initialcolor=self.selected_color)[1]
        if color:
            self.selected_color = color
            self.color_preview.configure(fg_color=color)

    def _save(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showerror("Eksik", "Kategori adı boş olamaz.")
            return
        try:
            self.db.add_category(name, self.type_var.get(), self.selected_color)
        except Exception as e:
            messagebox.showerror("Hata", str(e))
            return

        self.name_entry.delete(0, "end")
        self._reload()

    def _delete(self, cid):
        if not messagebox.askyesno("Silme onayı", "Bu kategoriyi silmek istediğinden emin misin?"):
            return
        try:
            self.db.delete_category(cid)
        except ValueError as e:
            messagebox.showerror("Silinemiyor", str(e))
            return
        self._reload()
