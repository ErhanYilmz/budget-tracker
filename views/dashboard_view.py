"""Dashboard view - landing page with summary cards and recent activity."""
import threading
from datetime import datetime

import customtkinter as ctk

from config import DEFAULT_CURRENCY, MONTH_NAMES_TR
from utils.exchange_rates import get_rates, get_last_update

_EX_COLORS  = {"USD": "#1677FF", "EUR": "#52C41A", "GBP": "#722ED1"}
_EX_SYMBOLS = {"USD": "$", "EUR": "€", "GBP": "£"}


class DashboardView(ctk.CTkFrame):
    """Shows monthly totals, top categories, recent transactions and exchange rates."""

    def __init__(self, master, db, on_refresh):
        super().__init__(master, fg_color="transparent")
        self.db = db
        self.on_refresh = on_refresh

        self.grid_columnconfigure((0, 1, 2), weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.grid_rowconfigure(4, weight=1)

        now = datetime.now()
        title_txt = f"Gösterge Paneli — {MONTH_NAMES_TR[now.month - 1]} {now.year}"
        ctk.CTkLabel(
            self, text=title_txt,
            font=ctk.CTkFont(size=24, weight="bold"),
        ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 18))

        # Summary cards
        summary = self.db.get_monthly_summary(now.year, now.month)
        income, expense = summary["income"], summary["expense"]
        balance = income - expense

        self._make_card(1, 0, "Bu Ayki Gelir", income, "#52C41A")
        self._make_card(1, 1, "Bu Ayki Gider", expense, "#FF4D4F")
        self._make_card(
            1, 2, "Net Durum", balance,
            "#52C41A" if balance >= 0 else "#FF4D4F",
        )

        # Top spending categories
        self._build_top_categories(row=2, year=now.year, month=now.month)

        # Exchange rate mini-widget
        self._build_exchange_widget(row=3)

        # Recent transactions
        self._build_recent(row=4, year=now.year, month=now.month)

    # ------------------------------------------------------------------
    def _make_card(self, row, col, title, amount, color):
        card = ctk.CTkFrame(self, height=110, corner_radius=12)
        card.grid(row=row, column=col, padx=8, pady=5, sticky="nsew")
        card.grid_propagate(False)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card, text=title, text_color="gray",
            font=ctk.CTkFont(size=13),
        ).grid(row=0, column=0, padx=18, pady=(15, 5), sticky="w")

        ctk.CTkLabel(
            card,
            text=f"{amount:,.2f} {DEFAULT_CURRENCY}",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=color,
        ).grid(row=1, column=0, padx=18, pady=(0, 15), sticky="w")

    # ------------------------------------------------------------------
    def _build_exchange_widget(self, row):
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.grid(row=row, column=0, columnspan=3, sticky="ew", pady=(8, 8))
        frame.grid_columnconfigure((1, 2, 3), weight=1)

        ctk.CTkLabel(
            frame, text="💱 Güncel Kurlar",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).grid(row=0, column=0, padx=15, pady=(12, 12), sticky="w")

        # Her döviz için yer tutucu label'lar oluştur
        self._ex_labels = {}
        for col, code in enumerate(["USD", "EUR", "GBP"], start=1):
            cell = ctk.CTkFrame(frame, fg_color="transparent")
            cell.grid(row=0, column=col, padx=8, pady=8, sticky="ew")

            color = _EX_COLORS[code]
            symbol = _EX_SYMBOLS[code]

            ctk.CTkLabel(
                cell,
                text=f"{symbol} {code}",
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=color,
            ).pack(side="left", padx=(0, 6))

            lbl = ctk.CTkLabel(
                cell, text="...",
                font=ctk.CTkFont(size=13),
                text_color="gray",
            )
            lbl.pack(side="left")
            self._ex_labels[code] = lbl

        self._ex_status = ctk.CTkLabel(
            frame, text="", text_color="gray",
            font=ctk.CTkFont(size=11),
        )
        self._ex_status.grid(row=1, column=0, columnspan=4, padx=15, pady=(0, 8), sticky="w")

        # Arka planda kur çek
        threading.Thread(target=self._fetch_rates, daemon=True).start()

    def _fetch_rates(self):
        rates = get_rates()
        self.after(0, lambda: self._update_ex_labels(rates))

    def _update_ex_labels(self, rates: dict):
        if not rates:
            for lbl in self._ex_labels.values():
                lbl.configure(text="—", text_color="gray")
            self._ex_status.configure(text="⚠ Kur verisi alınamadı")
            return

        for code, lbl in self._ex_labels.items():
            data = rates.get(code)
            if data:
                lbl.configure(
                    text=f"Alış {data['buying']:,.2f}  •  Satış {data['selling']:,.2f} ₺",
                    text_color="gray",
                )
            else:
                lbl.configure(text="—")

        update_time = get_last_update()
        self._ex_status.configure(
            text=f"Kaynak: TCMB{('  •  ' + update_time) if update_time else ''}"
        )

    # ------------------------------------------------------------------
    def _build_top_categories(self, row, year, month):
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.grid(row=row, column=0, columnspan=3, sticky="nsew", pady=(18, 8))
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frame, text="Bu Ay En Çok Harcanan Kategoriler",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, padx=15, pady=(15, 10), sticky="w")

        breakdown = self.db.get_category_breakdown(year, month, "expense")
        if not breakdown:
            ctk.CTkLabel(
                frame,
                text="Henüz işlem yok. Soldaki 'İşlemler' menüsünden ilk işlemini ekle.",
                text_color="gray",
            ).grid(row=1, column=0, padx=15, pady=(0, 18), sticky="w")
            return

        total = sum(item["total"] for item in breakdown) or 1
        for i, item in enumerate(breakdown[:6], start=1):
            row_frame = ctk.CTkFrame(frame, fg_color="transparent")
            row_frame.grid(row=i, column=0, sticky="ew", padx=15, pady=4)
            row_frame.grid_columnconfigure(2, weight=1)

            ctk.CTkLabel(
                row_frame, text="●", text_color=item["color"],
                font=ctk.CTkFont(size=18),
            ).grid(row=0, column=0, padx=(0, 8))

            ctk.CTkLabel(row_frame, text=item["name"], width=180, anchor="w").grid(
                row=0, column=1, sticky="w"
            )

            pct = item["total"] / total
            bar = ctk.CTkProgressBar(row_frame, height=10, corner_radius=4)
            bar.set(pct)
            bar.grid(row=0, column=2, sticky="ew", padx=10)

            ctk.CTkLabel(
                row_frame,
                text=f"{item['total']:,.2f} {DEFAULT_CURRENCY}",
                font=ctk.CTkFont(weight="bold"),
                width=140, anchor="e",
            ).grid(row=0, column=3)

    def _build_recent(self, row, year, month):
        frame = ctk.CTkFrame(self, corner_radius=12)
        frame.grid(row=row, column=0, columnspan=3, sticky="nsew", pady=8)
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frame, text="Son İşlemler",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, padx=15, pady=(15, 10), sticky="w")

        recent = self.db.get_transactions(year=year, month=month)[:6]
        if not recent:
            ctk.CTkLabel(
                frame, text="Henüz işlem eklenmemiş.", text_color="gray",
            ).grid(row=1, column=0, padx=15, pady=(0, 18), sticky="w")
            return

        for i, t in enumerate(recent, start=1):
            row_frame = ctk.CTkFrame(frame, fg_color="transparent")
            row_frame.grid(row=i, column=0, sticky="ew", padx=15, pady=4)
            row_frame.grid_columnconfigure(3, weight=1)

            ctk.CTkLabel(
                row_frame, text=t["transaction_date"], width=100, anchor="w",
            ).grid(row=0, column=0)
            ctk.CTkLabel(
                row_frame, text=t["category_name"], width=160, anchor="w",
                text_color=t["color"],
            ).grid(row=0, column=1, padx=(10, 0))
            ctk.CTkLabel(
                row_frame, text=t["description"] or "—", anchor="w",
            ).grid(row=0, column=2, padx=10, sticky="w")
            ctk.CTkLabel(row_frame, text="").grid(row=0, column=3, sticky="ew")

            sign = "+" if t["category_type"] == "income" else "-"
            color = "#52C41A" if t["category_type"] == "income" else "#FF4D4F"
            ctk.CTkLabel(
                row_frame,
                text=f"{sign}{t['amount']:,.2f} {DEFAULT_CURRENCY}",
                text_color=color,
                font=ctk.CTkFont(weight="bold"),
            ).grid(row=0, column=4)
