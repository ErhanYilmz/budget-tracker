"""Döviz Kurları ekranı — TCMB verisiyle USD, EUR, GBP gösterimi."""
from datetime import datetime
import threading

import customtkinter as ctk

from config import DEFAULT_CURRENCY
from utils.exchange_rates import get_rates, get_last_update, get_tcmb_date


# Döviz sembolleri
SYMBOLS = {"USD": "$", "EUR": "€", "GBP": "£"}
COLORS  = {"USD": "#1677FF", "EUR": "#52C41A", "GBP": "#722ED1"}


class ExchangeView(ctk.CTkFrame):
    """Tam ekran döviz kurları görünümü."""

    def __init__(self, master, db, on_refresh):
        super().__init__(master, fg_color="transparent")
        self.db = db
        self.on_refresh = on_refresh

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_header()
        self._build_cards_area()
        self._build_converter()

        self._load_rates(show_spinner=True)

    # ------------------------------------------------------------------
    # Layout
    # ------------------------------------------------------------------
    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        hdr.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            hdr, text="💱 Döviz Kurları",
            font=ctk.CTkFont(size=24, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        self.status_lbl = ctk.CTkLabel(
            hdr, text="Yükleniyor...", text_color="gray",
            font=ctk.CTkFont(size=12),
        )
        self.status_lbl.grid(row=0, column=1, sticky="w", padx=16)

        self.refresh_btn = ctk.CTkButton(
            hdr, text="🔄 Yenile", width=100, height=32,
            command=lambda: self._load_rates(show_spinner=True),
        )
        self.refresh_btn.grid(row=0, column=2)

    def _build_cards_area(self):
        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.grid(row=1, column=0, sticky="ew", pady=(0, 16))
        self.cards_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Placeholder kartlar (veri gelene kadar)
        for col, code in enumerate(["USD", "EUR", "GBP"]):
            self._make_placeholder_card(col, code)

    def _build_converter(self):
        conv = ctk.CTkFrame(self, corner_radius=12)
        conv.grid(row=2, column=0, sticky="nsew")
        conv.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            conv, text="Döviz Çevirici",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, padx=20, pady=(18, 12), sticky="w")

        form = ctk.CTkFrame(conv, fg_color="transparent")
        form.grid(row=1, column=0, sticky="ew", padx=20)
        form.grid_columnconfigure(1, weight=1)

        # Miktar
        ctk.CTkLabel(form, text="Miktar:").grid(row=0, column=0, sticky="w", padx=(0, 12))
        self.amount_entry = ctk.CTkEntry(form, placeholder_text="örn. 100")
        self.amount_entry.grid(row=0, column=1, sticky="ew", padx=(0, 12))
        self.amount_entry.bind("<KeyRelease>", lambda _e: self._convert())

        # Para birimi seçimi
        ctk.CTkLabel(form, text="Para birimi:").grid(row=0, column=2, sticky="w", padx=(0, 12))
        self.currency_var = ctk.StringVar(value="USD")
        self.currency_menu = ctk.CTkOptionMenu(
            form, values=["USD", "EUR", "GBP"],
            variable=self.currency_var,
            command=lambda _v: self._convert(),
            width=120,
        )
        self.currency_menu.grid(row=0, column=3)

        # Yön seçimi
        self.direction_var = ctk.StringVar(value="to_try")
        dir_frame = ctk.CTkFrame(conv, fg_color="transparent")
        dir_frame.grid(row=2, column=0, sticky="w", padx=20, pady=(10, 0))
        ctk.CTkRadioButton(
            dir_frame, text="→ Türk Lirası'na çevir",
            variable=self.direction_var, value="to_try",
            command=self._convert,
        ).pack(side="left", padx=(0, 20))
        ctk.CTkRadioButton(
            dir_frame, text="← Türk Lirası'ndan çevir",
            variable=self.direction_var, value="from_try",
            command=self._convert,
        ).pack(side="left")

        # Sonuç
        self.result_lbl = ctk.CTkLabel(
            conv, text="",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        self.result_lbl.grid(row=3, column=0, padx=20, pady=(14, 4), sticky="w")

        self.result_detail = ctk.CTkLabel(
            conv, text="", text_color="gray",
            font=ctk.CTkFont(size=12),
        )
        self.result_detail.grid(row=4, column=0, padx=20, pady=(0, 20), sticky="w")

    # ------------------------------------------------------------------
    # Kart oluşturma
    # ------------------------------------------------------------------
    def _make_placeholder_card(self, col, code):
        card = ctk.CTkFrame(self.cards_frame, corner_radius=12, height=170)
        card.grid(row=0, column=col, padx=6, sticky="nsew")
        card.grid_propagate(False)
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card, text=f"{SYMBOLS.get(code, '')} {code}",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS.get(code, "gray"),
        ).grid(row=0, column=0, padx=18, pady=(18, 4), sticky="w")

        ctk.CTkLabel(
            card, text="Yükleniyor...", text_color="gray",
            font=ctk.CTkFont(size=13),
        ).grid(row=1, column=0, padx=18, sticky="w")

    def _rebuild_cards(self, rates: dict):
        for widget in self.cards_frame.winfo_children():
            widget.destroy()

        for col, code in enumerate(["USD", "EUR", "GBP"]):
            data = rates.get(code)
            card = ctk.CTkFrame(self.cards_frame, corner_radius=12, height=170)
            card.grid(row=0, column=col, padx=6, sticky="nsew")
            card.grid_propagate(False)
            card.grid_columnconfigure(0, weight=1)

            color = COLORS.get(code, "gray")
            symbol = SYMBOLS.get(code, "")

            # Başlık
            ctk.CTkLabel(
                card,
                text=f"{symbol} {code}",
                font=ctk.CTkFont(size=18, weight="bold"),
                text_color=color,
            ).grid(row=0, column=0, padx=18, pady=(18, 2), sticky="w")

            if not data:
                ctk.CTkLabel(
                    card, text="Veri alınamadı", text_color="gray",
                ).grid(row=1, column=0, padx=18, sticky="w")
                continue

            name = data.get("name", "")
            ctk.CTkLabel(
                card, text=name, text_color="gray",
                font=ctk.CTkFont(size=12),
            ).grid(row=1, column=0, padx=18, sticky="w")

            # Alış
            ctk.CTkLabel(
                card,
                text=f"Alış:   {data['buying']:,.4f} {DEFAULT_CURRENCY}",
                font=ctk.CTkFont(size=14),
            ).grid(row=2, column=0, padx=18, pady=(10, 2), sticky="w")

            # Satış
            ctk.CTkLabel(
                card,
                text=f"Satış:  {data['selling']:,.4f} {DEFAULT_CURRENCY}",
                font=ctk.CTkFont(size=14),
            ).grid(row=3, column=0, padx=18, pady=(0, 18), sticky="w")

    # ------------------------------------------------------------------
    # Veri yükleme (arka plan thread)
    # ------------------------------------------------------------------
    def _load_rates(self, show_spinner: bool = False):
        if show_spinner:
            self.refresh_btn.configure(state="disabled", text="⏳ Yükleniyor...")
            self.status_lbl.configure(text="TCMB'den çekiliyor...")

        def fetch():
            rates = get_rates(force_refresh=True)
            self.after(0, lambda: self._on_rates_loaded(rates))

        threading.Thread(target=fetch, daemon=True).start()

    def _on_rates_loaded(self, rates: dict):
        self.refresh_btn.configure(state="normal", text="🔄 Yenile")

        if rates:
            update_time = get_last_update()
            tcmb_date   = get_tcmb_date()
            status = f"TCMB • {tcmb_date or ''}"
            if update_time:
                status += f"  •  Son güncelleme: {update_time}"
            self.status_lbl.configure(text=status, text_color="gray")
            self._rebuild_cards(rates)
        else:
            self.status_lbl.configure(text="⚠ Bağlantı kurulamadı", text_color="#FF4D4F")

        self._convert()

    # ------------------------------------------------------------------
    # Çevirici
    # ------------------------------------------------------------------
    def _convert(self):
        raw = self.amount_entry.get().replace(",", ".").strip()
        if not raw:
            self.result_lbl.configure(text="")
            self.result_detail.configure(text="")
            return

        try:
            amount = float(raw)
        except ValueError:
            self.result_lbl.configure(text="Geçersiz miktar", text_color="#FF4D4F")
            self.result_detail.configure(text="")
            return

        rates = get_rates()
        code = self.currency_var.get()
        data = rates.get(code)

        if not data:
            self.result_lbl.configure(text="Kur verisi yok", text_color="gray")
            self.result_detail.configure(text="")
            return

        symbol = SYMBOLS.get(code, code)

        if self.direction_var.get() == "to_try":
            result = amount * data["selling"]
            self.result_lbl.configure(
                text=f"{amount:,.2f} {symbol}  =  {result:,.2f} {DEFAULT_CURRENCY}",
                text_color=COLORS.get(code, "#1677FF"),
            )
            self.result_detail.configure(
                text=f"Satış kuru kullanıldı: 1 {code} = {data['selling']:,.4f} {DEFAULT_CURRENCY}"
            )
        else:
            result = amount / data["buying"]
            self.result_lbl.configure(
                text=f"{amount:,.2f} {DEFAULT_CURRENCY}  =  {result:,.4f} {symbol}",
                text_color=COLORS.get(code, "#1677FF"),
            )
            self.result_detail.configure(
                text=f"Alış kuru kullanıldı: 1 {code} = {data['buying']:,.4f} {DEFAULT_CURRENCY}"
            )
