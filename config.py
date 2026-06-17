"""
Application configuration and constants.

COMP 204 Programming Studio - Project 3
Personal Budget Tracker
"""

APP_NAME = "Bütçe Takip"
APP_VERSION = "1.0.0"
DB_FILE = "budget.db"
DEFAULT_CURRENCY = "₺"

# (name, type, color)
DEFAULT_CATEGORIES = [
    ("Yiyecek & İçecek", "expense", "#FF6B6B"),
    ("Ulaşım", "expense", "#4ECDC4"),
    ("Kira & Faturalar", "expense", "#45B7D1"),
    ("Eğlence", "expense", "#FFA07A"),
    ("Sağlık", "expense", "#98D8C8"),
    ("Eğitim", "expense", "#F7DC6F"),
    ("Alışveriş", "expense", "#BB8FCE"),
    ("Diğer Gider", "expense", "#95A5A6"),
    ("Maaş", "income", "#52C41A"),
    ("Burs", "income", "#13C2C2"),
    ("Freelance", "income", "#722ED1"),
    ("Diğer Gelir", "income", "#1890FF"),
]

MONTH_NAMES_TR = [
    "Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran",
    "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık",
]
