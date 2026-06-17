"""PDF report generator using reportlab with Turkish character support."""
import os
import sys
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
)

from config import DEFAULT_CURRENCY, MONTH_NAMES_TR


def _register_turkish_font():
    """Register a TTF font that supports Turkish characters."""
    # Common font paths on Windows
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
        r"C:\Windows\Fonts\tahoma.ttf",
        r"C:\Windows\Fonts\verdana.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
    ]
    candidates_bold = [
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
        r"C:\Windows\Fonts\tahomabd.ttf",
        r"C:\Windows\Fonts\verdanab.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
    ]

    font_name = "TurkishFont"
    font_bold = "TurkishFont-Bold"

    for path, path_bold in zip(candidates, candidates_bold):
        if os.path.exists(path):
            pdfmetrics.registerFont(TTFont(font_name, path))
            if os.path.exists(path_bold):
                pdfmetrics.registerFont(TTFont(font_bold, path_bold))
            else:
                pdfmetrics.registerFont(TTFont(font_bold, path))
            return font_name, font_bold

    # Fallback to Helvetica if no Windows font found
    return "Helvetica", "Helvetica-Bold"


def _hex_to_color(hex_str: str) -> colors.Color:
    try:
        return colors.HexColor(hex_str)
    except Exception:
        return colors.HexColor("#888888")


def generate_monthly_report(db, year: int, month: int, out_path: Path) -> None:
    """Generate a PDF monthly report and save it to out_path."""

    FONT, FONT_BOLD = _register_turkish_font()

    doc = SimpleDocTemplate(
        str(out_path), pagesize=A4,
        leftMargin=2 * cm, rightMargin=2 * cm,
        topMargin=2 * cm, bottomMargin=2 * cm,
    )

    title_style = ParagraphStyle(
        "Title", fontName=FONT_BOLD,
        fontSize=22, leading=28, alignment=0, spaceAfter=10,
    )
    subtitle_style = ParagraphStyle(
        "Subtitle", fontName=FONT,
        fontSize=11, textColor=colors.grey, spaceAfter=18,
    )
    h2_style = ParagraphStyle(
        "H2", fontName=FONT_BOLD,
        fontSize=14, spaceBefore=12, spaceAfter=8,
    )
    normal_style = ParagraphStyle(
        "Normal2", fontName=FONT, fontSize=10,
    )

    story = []

    # Title
    story.append(Paragraph("Aylık Bütçe Raporu", title_style))
    story.append(
        Paragraph(
            f"{MONTH_NAMES_TR[month - 1]} {year} &nbsp;&middot;&nbsp; "
            f"Oluşturulma: {datetime.now().strftime('%d.%m.%Y %H:%M')}",
            subtitle_style,
        )
    )

    # Summary
    summary = db.get_monthly_summary(year, month)
    income = summary["income"]
    expense = summary["expense"]
    balance = income - expense

    story.append(Paragraph("Özet", h2_style))
    summary_data = [
        ["", "Tutar"],
        ["Toplam Gelir", f"{income:,.2f} {DEFAULT_CURRENCY}"],
        ["Toplam Gider", f"{expense:,.2f} {DEFAULT_CURRENCY}"],
        ["Net Durum", f"{balance:,.2f} {DEFAULT_CURRENCY}"],
    ]
    summary_tbl = Table(summary_data, colWidths=[6 * cm, 5 * cm])
    summary_tbl.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3768")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, -1), FONT),
            ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
            ("ALIGN", (1, 0), (1, -1), "RIGHT"),
            ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.grey),
            ("BOX", (0, 0), (-1, -1), 0.5, colors.grey),
            ("TEXTCOLOR", (1, 1), (1, 1), colors.HexColor("#52C41A")),
            ("TEXTCOLOR", (1, 2), (1, 2), colors.HexColor("#FF4D4F")),
            ("FONTNAME", (1, 3), (1, 3), FONT_BOLD),
            ("PADDING", (0, 0), (-1, -1), 8),
        ])
    )
    story.append(summary_tbl)
    story.append(Spacer(1, 0.6 * cm))

    # Expense breakdown
    expense_breakdown = db.get_category_breakdown(year, month, "expense")
    if expense_breakdown:
        story.append(Paragraph("Gider Kategorileri", h2_style))
        data = [["Kategori", "Tutar", "Pay (%)"]]
        total = sum(b["total"] for b in expense_breakdown)
        for b in expense_breakdown:
            pct = (b["total"] / total * 100) if total else 0
            data.append([b["name"], f"{b['total']:,.2f} {DEFAULT_CURRENCY}", f"{pct:.1f}%"])
        tbl = Table(data, colWidths=[7 * cm, 5 * cm, 4 * cm])
        tbl.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#9D1A20")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), FONT),
                ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
                ("PADDING", (0, 0), (-1, -1), 6),
            ])
        )
        story.append(tbl)
        story.append(Spacer(1, 0.4 * cm))

    # Transactions
    txns = db.get_transactions(year=year, month=month)
    if txns:
        story.append(PageBreak())
        story.append(Paragraph("Tüm İşlemler", h2_style))
        data = [["Tarih", "Kategori", "Açıklama", "Tutar"]]
        for t in txns:
            sign = "+" if t["category_type"] == "income" else "-"
            data.append([
                t["transaction_date"],
                t["category_name"],
                (t["description"] or "")[:42],
                f"{sign}{t['amount']:,.2f} {DEFAULT_CURRENCY}",
            ])
        tbl = Table(data, colWidths=[2.5 * cm, 4 * cm, 6 * cm, 3.5 * cm])
        tbl.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F3768")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, -1), FONT),
                ("FONTNAME", (0, 0), (-1, 0), FONT_BOLD),
                ("ALIGN", (3, 0), (3, -1), "RIGHT"),
                ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.grey),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("PADDING", (0, 0), (-1, -1), 4),
            ])
        )
        story.append(tbl)

    doc.build(story)