"""Report view - generate monthly PDF reports."""
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from config import DEFAULT_CURRENCY, MONTH_NAMES_TR
from utils.pdf_generator import generate_monthly_report


class ReportView(ctk.CTkFrame):
    """Lets the user pick a month/year and export a PDF report."""

    def __init__(self, master, db, on_refresh):
        super().__init__(master, fg_color="transparent")
        self.db = db
        self.on_refresh = on_refresh

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            self, text="Aylık PDF Rapor",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 12))

        # Filter bar
        filter_card = ctk.CTkFrame(self, corner_radius=12)
        filter_card.grid(row=1, column=0, sticky="ew", pady=(0, 12))

        now = datetime.now()
        ctk.CTkLabel(filter_card, text="Ay:").grid(row=0, column=0, padx=(15, 6), pady=15, sticky="w")
        self.month_var = ctk.StringVar(value=MONTH_NAMES_TR[now.month - 1])
        ctk.CTkOptionMenu(
            filter_card, values=MONTH_NAMES_TR, variable=self.month_var,
            command=lambda _v: self._refresh_preview(),
        ).grid(row=0, column=1, padx=6, pady=15)

        ctk.CTkLabel(filter_card, text="Yıl:").grid(row=0, column=2, padx=(20, 6), pady=15, sticky="w")
        years = [str(y) for y in range(now.year - 4, now.year + 1)]
        self.year_var = ctk.StringVar(value=str(now.year))
        ctk.CTkOptionMenu(
            filter_card, values=years, variable=self.year_var,
            command=lambda _v: self._refresh_preview(),
        ).grid(row=0, column=3, padx=6, pady=15)

        ctk.CTkButton(
            filter_card, text="📥 PDF Olarak İndir",
            command=self._export, height=36,
        ).grid(row=0, column=4, padx=(20, 15), pady=15)

        # Preview area
        self.preview = ctk.CTkFrame(self, corner_radius=12)
        self.preview.grid(row=2, column=0, sticky="nsew")
        self.preview.grid_columnconfigure(0, weight=1)

        self._refresh_preview()

    def _selected_year_month(self):
        year = int(self.year_var.get())
        month = MONTH_NAMES_TR.index(self.month_var.get()) + 1
        return year, month

    def _refresh_preview(self):
        for child in self.preview.winfo_children():
            child.destroy()

        year, month = self._selected_year_month()
        summary = self.db.get_monthly_summary(year, month)
        breakdown_exp = self.db.get_category_breakdown(year, month, "expense")
        breakdown_inc = self.db.get_category_breakdown(year, month, "income")

        ctk.CTkLabel(
            self.preview,
            text=f"{MONTH_NAMES_TR[month - 1]} {year} — Önizleme",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        balance = summary["income"] - summary["expense"]
        info = (
            f"Toplam Gelir:  {summary['income']:,.2f} {DEFAULT_CURRENCY}\n"
            f"Toplam Gider:  {summary['expense']:,.2f} {DEFAULT_CURRENCY}\n"
            f"Net Durum:     {balance:,.2f} {DEFAULT_CURRENCY}"
        )
        ctk.CTkLabel(
            self.preview, text=info, justify="left",
            font=ctk.CTkFont(family="Courier", size=14),
        ).grid(row=1, column=0, padx=20, pady=10, sticky="w")

        ctk.CTkLabel(
            self.preview, text=f"Gider Kategorileri: {len(breakdown_exp)}",
            text_color="gray",
        ).grid(row=2, column=0, padx=20, pady=(10, 0), sticky="w")

        ctk.CTkLabel(
            self.preview, text=f"Gelir Kategorileri: {len(breakdown_inc)}",
            text_color="gray",
        ).grid(row=3, column=0, padx=20, pady=(0, 20), sticky="w")

    def _export(self):
        year, month = self._selected_year_month()
        default_name = f"butce_raporu_{year}_{month:02d}.pdf"
        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            initialfile=default_name,
            filetypes=[("PDF dosyaları", "*.pdf")],
        )
        if not path:
            return

        try:
            generate_monthly_report(self.db, year, month, Path(path))
        except Exception as e:
            messagebox.showerror("PDF oluşturulamadı", str(e))
            return

        messagebox.showinfo(
            "Başarılı",
            f"Rapor kaydedildi:\n{path}",
        )
