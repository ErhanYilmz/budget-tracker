"""TCMB döviz kuru çekici.

TCMB günlük XML endpoint'inden USD, EUR ve GBP kurlarını alır.
Hafta içi her gün güncellenir. Hafta sonu/resmi tatillerde
bir önceki işgününün kurları döner.
"""
from datetime import datetime
from typing import Optional
import urllib.request
import xml.etree.ElementTree as ET


TCMB_URL = "https://www.tcmb.gov.tr/kurlar/today.xml"

CURRENCY_NAMES = {
    "USD": "Amerikan Doları",
    "EUR": "Euro",
    "GBP": "İngiliz Sterlini",
}

_cache: dict = {}          # {"rates": {...}, "fetched_at": datetime, "date_str": str}


def get_rates(force_refresh: bool = False) -> dict:
    """Kurları döndürür. Aynı oturum içinde cache'den okur.

    Returns:
        {
            "USD": {"buying": float, "selling": float, "name": str},
            "EUR": {...},
            "GBP": {...},
        }
        Hata durumunda boş dict döner.
    """
    if not force_refresh and _cache.get("rates"):
        return _cache["rates"]

    try:
        with urllib.request.urlopen(TCMB_URL, timeout=6) as resp:
            raw = resp.read()
        root = ET.fromstring(raw)

        rates = {}
        for node in root.findall("Currency"):
            code = node.get("CurrencyCode", "")
            if code not in CURRENCY_NAMES:
                continue

            def _float(tag):
                val = node.findtext(tag) or ""
                val = val.replace(",", ".").strip()
                try:
                    return float(val)
                except ValueError:
                    return None

            buying  = _float("ForexBuying")
            selling = _float("ForexSelling")
            if buying is None or selling is None:
                continue

            rates[code] = {
                "buying":  buying,
                "selling": selling,
                "name":    CURRENCY_NAMES[code],
            }

        date_attr = root.get("Date", "")
        _cache["rates"]      = rates
        _cache["fetched_at"] = datetime.now()
        _cache["date_str"]   = date_attr
        return rates

    except Exception:
        return _cache.get("rates", {})


def get_last_update() -> Optional[str]:
    """Son başarılı çekimin zamanını döndürür, yoksa None."""
    fetched_at = _cache.get("fetched_at")
    if fetched_at:
        return fetched_at.strftime("%H:%M")
    return None


def get_tcmb_date() -> Optional[str]:
    """TCMB XML'indeki tarih damgasını döndürür."""
    return _cache.get("date_str")
