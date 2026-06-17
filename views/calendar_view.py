"""Calendar view - shows daily transactions and running wallet balance."""
import calendar
from datetime import date, datetime

import customtkinter as ctk

from config import DEFAULT_CURRENCY, MONTH_NAMES_TR


class CalendarView(ctk.CTkFrame):
    """Monthly calendar where each day shows income/expense totals."""

    DAYS_TR = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]

    def __init__(self, master, db, on_refresh):
        super().__init__(master, fg_color="transparent")
        self.db = db
        self.on_refresh = on_refresh

        today = date.today()
        self._year = today.year
        self._month = today.month
        self._today = today

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_summary_bar()
        self._build_calendar_area()
        self._reload()

    # ------------------------------------------------------------------
    # Layout builders
    # ------------------------------------------------------------------
    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        hdr.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            hdr, text="◀", width=36, height=36,
            command=self._prev_month,
        ).grid(row=0, column=0, padx=(0, 8))

        self.month_label = ctk.CTkLabel(
            hdr, text="",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        self.month_label.grid(row=0, column=1)

        ctk.CTkButton(
            hdr, text="▶", width=36, height=36,
            command=self._next_month,
        ).grid(row=0, column=2, padx=(8, 0))

    def _build_summary_bar(self):
        bar = ctk.CTkFrame(self, corner_radius=12)
        bar.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        bar.grid_columnconfigure((0, 1, 2), weight=1)

        self.income_lbl = ctk.CTkLabel(
            bar, text="",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#52C41A",
        )
        self.income_lbl.grid(row=0, column=0, padx=20, pady=12)

        self.expense_lbl = ctk.CTkLabel(
            bar, text="",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#FF4D4F",
        )
        self.expense_lbl.grid(row=0, column=1, padx=20, pady=12)

        self.wallet_lbl = ctk.CTkLabel(
            bar, text="",
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        self.wallet_lbl.grid(row=0, column=2, padx=20, pady=12)

    def _build_calendar_area(self):
        self.cal_frame = ctk.CTkFrame(self, corner_radius=12)
        self.cal_frame.grid(row=2, column=0, sticky="nsew")
        for c in range(7):
            self.cal_frame.grid_columnconfigure(c, weight=1, uniform="col")

        # Day name headers
        for c, day in enumerate(self.DAYS_TR):
            ctk.CTkLabel(
                self.cal_frame,
                text=day,
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color="gray",
            ).grid(row=0, column=c, pady=(12, 6))

    # ------------------------------------------------------------------
    # Data & rendering
    # ------------------------------------------------------------------
    def _reload(self):
        # Update month label
        self.month_label.configure(
            text=f"{MONTH_NAMES_TR[self._month - 1]} {self._year}"
        )

        # Fetch all transactions for this month
        txns = self.db.get_transactions(year=self._year, month=self._month)

        # Aggregate per day
        day_data: dict[int, dict] = {}
        for t in txns:
            d = int(t["transaction_date"].split("-")[2])
            if d not in day_data:
                day_data[d] = {"income": 0.0, "expense": 0.0}
            if t["category_type"] == "income":
                day_data[d]["income"] += t["amount"]
            else:
                day_data[d]["expense"] += t["amount"]

        # Monthly totals
        total_income = sum(v["income"] for v in day_data.values())
        total_expense = sum(v["expense"] for v in day_data.values())
        wallet = total_income - total_expense

        self.income_lbl.configure(text=f"📈 Gelir  {total_income:,.0f} {DEFAULT_CURRENCY}")
        self.expense_lbl.configure(text=f"📉 Gider  {total_expense:,.0f} {DEFAULT_CURRENCY}")
        w_color = "#52C41A" if wallet >= 0 else "#FF4D4F"
        self.wallet_lbl.configure(
            text=f"👜 Cüzdan  {wallet:+,.0f} {DEFAULT_CURRENCY}",
            text_color=w_color,
        )

        # Remove old day cells (keep row 0 = headers)
        for widget in self.cal_frame.winfo_children():
            info = widget.grid_info()
            if info and int(info.get("row", 0)) > 0:
                widget.destroy()

        # Build calendar grid
        cal = calendar.monthcalendar(self._year, self._month)
        for week_idx, week in enumerate(cal):
            row = week_idx + 1
            self.cal_frame.grid_rowconfigure(row, weight=1)
            for col_idx, day_num in enumerate(week):
                self._make_day_cell(row, col_idx, day_num, day_data)

    def _make_day_cell(self, row, col, day_num, day_data):
        is_today = (
            day_num != 0
            and day_num == self._today.day
            and self._month == self._today.month
            and self._year == self._today.year
        )

        # Cell frame
        cell = ctk.CTkFrame(
            self.cal_frame,
            corner_radius=8,
            fg_color=("gray85", "gray20") if is_today else ("gray90", "gray17"),
            border_width=2 if is_today else 0,
            border_color="#1677FF" if is_today else "#1677FF",
        )
        cell.grid(row=row, column=col, padx=3, pady=3, sticky="nsew")
        cell.grid_columnconfigure(0, weight=1)

        if day_num == 0:
            return

        data = day_data.get(day_num, {})

        # Day number
        ctk.CTkLabel(
            cell,
            text=str(day_num),
            font=ctk.CTkFont(size=13, weight="bold" if is_today else "normal"),
            text_color="#1677FF" if is_today else None,
            anchor="w",
        ).grid(row=0, column=0, padx=6, pady=(6, 2), sticky="w")

        if data.get("income", 0) > 0:
            ctk.CTkLabel(
                cell,
                text=f"+{data['income']:,.0f}",
                font=ctk.CTkFont(size=11),
                text_color="#52C41A",
                anchor="w",
            ).grid(row=1, column=0, padx=6, sticky="w")

        if data.get("expense", 0) > 0:
            ctk.CTkLabel(
                cell,
                text=f"-{data['expense']:,.0f}",
                font=ctk.CTkFont(size=11),
                text_color="#FF4D4F",
                anchor="w",
            ).grid(row=2, column=0, padx=6, sticky="w")

        # bottom padding
        ctk.CTkLabel(cell, text="").grid(row=3, pady=(0, 4))

    # ------------------------------------------------------------------
    # Navigation
    # ------------------------------------------------------------------
    def _prev_month(self):
        if self._month == 1:
            self._month = 12
            self._year -= 1
        else:
            self._month -= 1
        self._reload()

    def _next_month(self):
        if self._month == 12:
            self._month = 1
            self._year += 1
        else:
            self._month += 1
        self._reload()
