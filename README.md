# 💰 Bütçe Takip — Personal Budget Tracker

> COMP 204 Programming Studio — Project 3
> MEF University, Spring 2026

Python, customtkinter, SQLite, matplotlib ve reportlab ile geliştirilmiş, üç farklı kullanıcının (gelir, gider, hedef takibi) ihtiyaçlarını karşılayan masaüstü bütçe yönetim uygulaması.

---

## Özellikler

- **Gösterge Paneli:** Aylık gelir / gider / net durum kartları, en çok harcanan kategoriler (yüzde barıyla), son işlemler.
- **İşlem Yönetimi:** Gelir veya gider ekleme, düzenleme, silme; tarih, kategori, açıklama desteği; canlı arama.
- **Kategori Yönetimi:** Önceden tanımlı 12 kategori + özel kategori ekleme, renk seçici, gelir/gider ayrımı.
- **Bütçe Hedefleri:** Kategori bazında aylık limit; canlı ilerleme barı; limit aşılırsa uyarı.
- **Grafikler:** Aylık gider dağılımı (pasta grafik) + yıllık gelir/gider trendi (çizgi grafik).
- **PDF Rapor:** Seçili ay için profesyonel PDF rapor (özet + kategori dağılımı + tüm işlemler).
- **Tema Seçici:** Sistem / Açık / Koyu tema.

---

## Kurulum

Python 3.10+ gerekir.

```bash
# 1) Sanal ortam (önerilen)
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# 2) Bağımlılıklar
pip install -r requirements.txt
```

---

## Çalıştırma

```bash
python main.py
```

İlk çalıştırmada `budget.db` adında bir SQLite veritabanı dosyası proje köküne otomatik oluşturulur ve 12 varsayılan kategori ile doldurulur.

---

## Mimari

Klasik **MVC (Model-View-Controller)** yaklaşımı:

```
budget_tracker/
├── main.py                  # Giriş noktası
├── config.py                # Sabitler ve varsayılan değerler
├── database/
│   └── db_manager.py        # SQLite tüm CRUD ve aggregate sorguları
├── models/
│   ├── transaction.py       # İşlem dataclass'ı
│   ├── category.py          # Kategori dataclass'ı
│   └── budget_goal.py       # Hedef dataclass'ı
├── views/
│   ├── main_window.py       # Ana pencere + sol menü
│   ├── dashboard_view.py    # Gösterge paneli
│   ├── transaction_view.py  # İşlem CRUD ekranı
│   ├── chart_view.py        # matplotlib grafikleri
│   ├── goal_view.py         # Hedef yönetimi
│   ├── category_view.py     # Kategori yönetimi
│   └── report_view.py       # PDF rapor ekranı
├── utils/
│   └── pdf_generator.py     # reportlab ile PDF üretimi
└── docs/
    ├── PROJECT_PROPOSAL.md  # Proje önerisi (teslim için)
    ├── DIVISION_OF_WORK.md  # Takım iş bölümü
    ├── WEEKLY_PLAN.md       # Haftalık plan
    └── REPORT_TEMPLATE.md   # Final raporu iskeleti
```

---

## Ekran Akışı

1. **Gösterge Paneli** → Açılışta mevcut ayın özetini görürsün.
2. **İşlemler** → Sol panelden yeni gelir/gider gir, sağdaki listede ara.
3. **Grafikler** → Yıl ve ay seç, pasta + trend grafiği güncellensin.
4. **Hedefler** → Kategoriye bütçe limiti koy, ilerleme barını izle.
5. **PDF Rapor** → Ay seç, "PDF Olarak İndir" → istediğin yere kaydet.

---

## Veritabanı Şeması

```sql
categories(id, name, type[income|expense], color, created_at)
transactions(id, category_id → categories, amount, description, transaction_date, created_at)
budget_goals(id, category_id → categories, monthly_limit, year, month, created_at)
```

Foreign key'ler aktif. `transactions.transaction_date` ve `category_id` üzerinde indeks var.

---

## Geliştirme Notları

- **GUI Framework:** customtkinter — Tkinter üzerine modern bir tema katmanı. Kurulumu pip ile, görüntü kalitesi PyQt seviyesinde.
- **Tarih seçici:** `tkcalendar.DateEntry` (customtkinter'da yerleşik tarih seçici yok).
- **Grafikler:** `matplotlib.backends.backend_tkagg.FigureCanvasTkAgg` ile Tkinter penceresine gömülü.
- **PDF:** `reportlab.platypus` — Türkçe karakter desteği için varsayılan font yeterli; gerekirse TTF font (`pdfmetrics.registerFont`) eklenebilir.

---

## Yol Haritası (4 Hafta)

Detaylar için: [`docs/WEEKLY_PLAN.md`](docs/WEEKLY_PLAN.md)

| Hafta | Hedef |
|-------|-------|
| 1 | Şema, MVC iskelet, ana pencere + dashboard |
| 2 | İşlem ve kategori CRUD ekranları, formlar |
| 3 | Grafikler, hedefler, PDF rapor |
| 4 | Cila, test, raporlama, video kaydı |

İş bölümü için: [`docs/DIVISION_OF_WORK.md`](docs/DIVISION_OF_WORK.md)

---

## Lisans

Bu proje akademik bir ödev olarak hazırlanmıştır.

## AI Kullanım Beyanı

Projenin başlangıç iskeleti ve mimari tasarımı, fikirler için Claude (Anthropic) AI asistanından destek alınarak hazırlanmıştır. Tüm üretilen kod ekip tarafından incelenmiş, anlaşılmış ve özelleştirilmiştir. Her ekip üyesi, sorumlu olduğu modülün çalışma prensibini açıklayabilecek seviyededir.
