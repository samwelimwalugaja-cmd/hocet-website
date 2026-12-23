"""Professional A4 invoice/receipt PDF for shop orders (ReportLab)."""

from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.utils import timezone
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

from . import azampay

HOCET = HexColor("#0580c7")
HOCET_DARK = HexColor("#046ea9")
DARK = HexColor("#1a1a1a")
GOLD = HexColor("#f4a623")
MUTED = HexColor("#64748b")
SOFT = HexColor("#f1f5f9")
LINE = HexColor("#e2e8f0")
WHITE = HexColor("#ffffff")
GREEN = HexColor("#15803d")
GREEN_BG = HexColor("#dcfce7")
AMBER = HexColor("#b45309")
AMBER_BG = HexColor("#fef3c7")
RED = HexColor("#b91c1c")
RED_BG = HexColor("#fee2e2")
FOOTER_TEXT = HexColor("#cbd5e1")

PAGE_W, PAGE_H = A4
MARGIN = 36
CONTENT_W = PAGE_W - 2 * MARGIN

COMPANY = {
    "name": "HOCET",
    "legal": "Hananasif Orphanage Centre",
    "tagline": "Care, education and empowerment",
    "phone": "+255 784 396 560",
    "email": "info@hocet.or.tz",
    "address": "Hananasif, Kinondoni, Dar es Salaam",
    "website": "www.hocet.or.tz",
}

STATUS_STYLES = {
    "paid": ("PAID", GREEN, GREEN_BG),
    "pending": ("PENDING", AMBER, AMBER_BG),
    "pending_confirmation": ("AWAITING CONFIRMATION", AMBER, AMBER_BG),
    "failed": ("FAILED", RED, RED_BG),
}


def _safe(text):
    return str(text or "").encode("latin-1", "replace").decode("latin-1")


def _money(value):
    try:
        return f"{int(round(float(value))):,}"
    except (TypeError, ValueError):
        return str(value)


def _text(c, x, y, text, font="Helvetica", size=9, color=DARK):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawString(x, y, _safe(text))


def _text_right(c, x, y, text, font="Helvetica", size=9, color=DARK):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawRightString(x, y, _safe(text))


def _text_center(c, x, y, text, font="Helvetica", size=9, color=DARK):
    c.setFont(font, size)
    c.setFillColor(color)
    c.drawCentredString(x, y, _safe(text))


def _wrap(text, font, size, max_width):
    words = _safe(text).split()
    lines = []
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if stringWidth(candidate, font, size) <= max_width or not line:
            line = candidate
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def _ellipsis(text, font, size, max_width):
    value = _safe(text)
    if stringWidth(value, font, size) <= max_width:
        return value
    while value and stringWidth(value + "...", font, size) > max_width:
        value = value[:-1]
    return value + "..."


def _logo_path():
    candidates = (
        Path(settings.BASE_DIR) / "hocet_white_logo.png",
        Path(settings.BASE_DIR) / "static" / "images" / "logos" / "hocet_white_logo.png",
    )
    for path in candidates:
        if path.exists():
            return path
    return None


def _method_text(order):
    if order.payment_method != "mobile_money":
        return "Card (Visa/MasterCard)"
    provider = ""
    if order.pk:
        try:
            transaction_record = order.latest_transaction
            if transaction_record and transaction_record.provider:
                provider = azampay.provider_label(transaction_record.provider)
        except Exception:  # never let receipt generation fail on a lookup
            provider = ""
    return "Mobile Money" + (f" - {provider}" if provider else "")


def _status_style(order):
    return STATUS_STYLES.get(order.payment_status, ("PENDING", AMBER, AMBER_BG))


def _draw_status_badge(c, x, y, order):
    label, color, background = _status_style(order)
    width = stringWidth(label, "Helvetica-Bold", 8) + 20
    c.setFillColor(background)
    c.roundRect(x, y, width, 17, 8, stroke=0, fill=1)
    c.setFillColor(color)
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(x + width / 2, y + 5.5, label)
    return width


def _header(c):
    height = 118
    c.setFillColor(HOCET)
    c.rect(0, PAGE_H - height, PAGE_W, height, stroke=0, fill=1)
    c.setFillColor(HOCET_DARK)
    c.rect(0, PAGE_H - height, PAGE_W, 4, stroke=0, fill=1)

    logo = _logo_path()
    if logo:
        c.drawImage(
            ImageReader(str(logo)),
            MARGIN,
            PAGE_H - height + 22,
            width=74,
            height=74,
            mask="auto",
        )

    text_x = MARGIN + 88
    _text(c, text_x, PAGE_H - 48, COMPANY["name"], "Helvetica-Bold", 22, WHITE)
    _text(c, text_x, PAGE_H - 63, COMPANY["legal"], "Helvetica", 8.5, WHITE)
    _text(c, text_x, PAGE_H - 76, COMPANY["tagline"], "Helvetica-Oblique", 7.5, WHITE)

    right = PAGE_W - MARGIN
    _text_right(c, right, PAGE_H - 34, COMPANY["website"], "Helvetica-Bold", 9.5, WHITE)
    _text_right(c, right, PAGE_H - 48, COMPANY["phone"], "Helvetica", 8.5, WHITE)
    _text_right(c, right, PAGE_H - 61, COMPANY["email"], "Helvetica", 8.5, WHITE)
    _text_right(c, right, PAGE_H - 74, COMPANY["address"], "Helvetica", 8.5, WHITE)

    return PAGE_H - height - 30


def _parties(c, y, order):
    left_x = MARGIN
    right_x = PAGE_W - MARGIN

    _text(c, left_x, y, "TO", "Helvetica-Bold", 8, MUTED)
    cursor = y - 17
    _text(c, left_x, cursor, order.full_name, "Helvetica-Bold", 12, DARK)
    cursor -= 14
    for line in _wrap(order.address, "Helvetica", 8.5, 270)[:3]:
        _text(c, left_x, cursor, line, "Helvetica", 8.5, MUTED)
        cursor -= 11
    _text(c, left_x, cursor, order.phone, "Helvetica", 8.5, MUTED)
    cursor -= 11
    if order.email:
        _text(c, left_x, cursor, order.email, "Helvetica", 8.5, MUTED)
        cursor -= 11

    _text_right(c, right_x, y, "INVOICE", "Helvetica-Bold", 26, HOCET)
    row_y = y - 20
    rows = [
        ("Invoice No", order.order_number or f"#{order.pk}"),
        ("Date", order.created_at.strftime("%d %b %Y") if order.created_at else "-"),
    ]
    if order.azampay_transaction_id:
        rows.append(("Account No", order.azampay_transaction_id))
    if order.paid_at:
        rows.append(("Paid On", order.paid_at.strftime("%d %b %Y")))
    for label, value in rows:
        _text(c, right_x - 170, row_y, label, "Helvetica", 8.5, MUTED)
        _text_right(c, right_x, row_y, value, "Helvetica-Bold", 9, DARK)
        row_y -= 13

    _draw_status_badge(c, right_x - 170, row_y - 16, order)
    return min(cursor, row_y - 16) - 30


def _items(c, y, order):
    x = MARGIN
    header_h = 24
    col_desc = x + 10
    col_price = x + 330
    col_qty = x + 405
    col_total = x + CONTENT_W - 10

    c.setFillColor(DARK)
    c.rect(x, y - header_h, CONTENT_W, header_h, stroke=0, fill=1)
    header_y = y - 16
    _text(c, col_desc, header_y, "ITEM DESCRIPTION", "Helvetica-Bold", 8, WHITE)
    _text_right(c, col_price, header_y, "PRICE", "Helvetica-Bold", 8, WHITE)
    _text_center(c, col_qty, header_y, "QTY", "Helvetica-Bold", 8, WHITE)
    _text_right(c, col_total, header_y, "TOTAL", "Helvetica-Bold", 8, WHITE)

    row_top = y - header_h
    row_h = 58
    c.setFillColor(WHITE)
    c.rect(x, row_top - row_h, CONTENT_W, row_h, stroke=0, fill=1)
    c.setStrokeColor(LINE)
    c.setLineWidth(1)
    c.line(x, row_top - row_h, x + CONTENT_W, row_top - row_h)

    item_y = row_top - 20
    _text(
        c,
        col_desc,
        item_y,
        _ellipsis(order.product.title, "Helvetica-Bold", 9.5, 250),
        "Helvetica-Bold",
        9.5,
        DARK,
    )
    description = order.product.display_summary or order.product.display_description
    item_y -= 13
    for line in _wrap(description, "Helvetica", 7.8, 250)[:2]:
        _text(c, col_desc, item_y, line, "Helvetica", 7.8, MUTED)
        item_y -= 10

    value_y = row_top - 20
    _text_right(c, col_price, value_y, f"{_money(order.unit_price)} TZS", "Helvetica", 8.5, DARK)
    _text_center(c, col_qty, value_y, str(order.quantity), "Helvetica-Bold", 9, DARK)
    _text_center(
        c, col_qty, value_y - 12, order.get_unit_type_display(), "Helvetica", 7.5, MUTED
    )
    _text_right(
        c, col_total, value_y, f"{_money(order.total_price)} TZS", "Helvetica-Bold", 9, DARK
    )

    return row_top - row_h - 26


def _payment_and_totals(c, y, order):
    box_w = 265
    box_h = 104
    x = MARGIN
    c.setFillColor(SOFT)
    c.roundRect(x, y - box_h, box_w, box_h, 6, stroke=0, fill=1)
    c.setFillColor(HOCET)
    c.roundRect(x, y - box_h, 4, box_h, 2, stroke=0, fill=1)

    px = x + 16
    py = y - 20
    _text(c, px, py, "PAYMENT INFO", "Helvetica-Bold", 9, HOCET)
    py -= 16
    _text(c, px, py, f"Method: {_method_text(order)}", "Helvetica-Bold", 8.5, DARK)
    py -= 13
    _text(c, px, py, "Mobile Money: M-Pesa, Airtel, Tigo", "Helvetica", 8, MUTED)
    py -= 11
    if order.azampay_transaction_id:
        _text(c, px, py, f"Transaction ID: {order.azampay_transaction_id}", "Helvetica", 7.5, MUTED)
        py -= 11
    label, color, _bg = _status_style(order)
    _text(c, px, py, f"Status: {label}", "Helvetica-Bold", 8.5, color)

    right = PAGE_W - MARGIN
    totals_y = y - 16

    def total_row(label, value, font="Helvetica", color=DARK):
        nonlocal totals_y
        _text(c, right - 210, totals_y, label, "Helvetica", 8.5, MUTED)
        _text_right(c, right, totals_y, value, font, 9, color)
        totals_y -= 17

    total_row("Sub Total", f"{_money(order.total_price)} TZS")
    total_row("Tax (VAT)", "0 TZS")

    band_w = 210
    band_h = 30
    band_y = totals_y - 22
    c.setFillColor(HOCET)
    c.roundRect(right - band_w, band_y, band_w, band_h, 5, stroke=0, fill=1)
    _text(c, right - band_w + 12, band_y + 10, "GRAND TOTAL", "Helvetica-Bold", 9, WHITE)
    _text_right(c, right - 12, band_y + 10, f"{_money(order.total_price)} TZS", "Helvetica-Bold", 11, WHITE)

    return y - box_h - 26


def _terms(c, y):
    _text(c, MARGIN, y, "TERMS & CONDITIONS", "Helvetica-Bold", 8, MUTED)
    y -= 13
    terms = (
        "Goods are non-refundable once opened. This receipt confirms your order and payment. "
        "For questions or help contact us at info@hocet.or.tz or +255 784 396 560."
    )
    for line in _wrap(terms, "Helvetica", 7.6, CONTENT_W)[:3]:
        _text(c, MARGIN, y, line, "Helvetica", 7.6, MUTED)
        y -= 9.5
    return y - 16


def _closing(c, y):
    _text(c, MARGIN, y, "Thank you for your business!", "Helvetica-BoldOblique", 13, HOCET)
    _text(c, MARGIN, y - 15, "Thank you for supporting HOCET.", "Helvetica", 8.5, MUTED)

    sign_x = PAGE_W - MARGIN - 180
    _text(c, sign_x, y - 2, "H. Mwalugaja", "Helvetica-Oblique", 17, HOCET_DARK)
    c.setStrokeColor(LINE)
    c.setLineWidth(1)
    c.line(sign_x, y - 11, sign_x + 170, y - 11)
    _text(c, sign_x, y - 23, "Hezekia Mwalugaja", "Helvetica-Bold", 9, DARK)
    _text(c, sign_x, y - 34, "Director, HOCET", "Helvetica", 8, MUTED)


def _footer(c, order):
    c.setFillColor(DARK)
    c.rect(0, 0, PAGE_W, 26, stroke=0, fill=1)
    _text(
        c,
        MARGIN,
        10,
        f"{COMPANY['website']}  -  {COMPANY['email']}  -  {COMPANY['phone']}",
        "Helvetica",
        7.5,
        WHITE,
    )
    generated = timezone.localtime().strftime("%d %b %Y %H:%M")
    _text_right(c, PAGE_W - MARGIN, 10, f"Generated {generated}", "Helvetica", 7.5, FOOTER_TEXT)


def build_receipt_pdf(order):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    c.setTitle(f"HOCET Invoice {order.order_number or order.pk}")
    c.setAuthor(COMPANY["legal"])
    c.setSubject("Shop order invoice")

    y = _header(c)
    y = _parties(c, y, order)
    y = _items(c, y, order)
    y = _payment_and_totals(c, y, order)
    y = _terms(c, y)
    _closing(c, min(y, 140))
    _footer(c, order)

    c.showPage()
    c.save()
    return buffer.getvalue()
