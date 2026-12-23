"""Professional A4 invoice PDF for shop orders (ReportLab)."""

from io import BytesIO
from pathlib import Path

from django.conf import settings
from django.utils import timezone
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas

from apps.core.models import PaymentSettings

from . import azampay

HOCET = HexColor("#0580c7")
HOCET_DARK = HexColor("#046ea9")
HOCET_SOFT = HexColor("#eaf6fd")
DARK = HexColor("#1a1a1a")
MUTED = HexColor("#64748b")
ROW = HexColor("#f7fafc")
LINE = HexColor("#e2e8f0")
WHITE = HexColor("#ffffff")
GREEN = HexColor("#15803d")
GREEN_BG = HexColor("#dcfce7")
AMBER = HexColor("#b45309")
AMBER_BG = HexColor("#fef3c7")
RED = HexColor("#b91c1c")
RED_BG = HexColor("#fee2e2")

PAGE_W, PAGE_H = A4
MARGIN = 40
CONTENT_W = PAGE_W - 2 * MARGIN
RIGHT = PAGE_W - MARGIN

COMPANY = {
    "name": "HOCET",
    "legal": "Hananasif Orphanage Centre Trust Fund",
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
        Path(settings.BASE_DIR) / "hocet_blue_logo.png",
        Path(settings.BASE_DIR) / "static" / "images" / "logos" / "hocet_blue_logo.png",
    )
    for path in candidates:
        if path.exists():
            return path
    return None


def _status_style(order):
    return STATUS_STYLES.get(order.payment_status, ("PENDING", AMBER, AMBER_BG))


def _payment_method_text(order):
    if order.payment_method == "card":
        return "Card (Visa/MasterCard)"
    provider = ""
    if order.pk:
        try:
            transaction_record = order.latest_transaction
            if transaction_record and transaction_record.provider:
                provider = azampay.provider_label(transaction_record.provider)
        except Exception:  # never let invoice generation fail on a lookup
            provider = ""
    return "Mobile Money" + (f" - {provider}" if provider else "")


def _header(c, order):
    top = PAGE_H - MARGIN
    logo = _logo_path()
    if logo:
        c.drawImage(ImageReader(str(logo)), MARGIN, top - 58, width=58, height=58, mask="auto")

    text_x = MARGIN + 72
    _text(c, text_x, top - 18, COMPANY["name"], "Helvetica-Bold", 20, HOCET)
    _text(c, text_x, top - 32, COMPANY["legal"], "Helvetica", 8.5, DARK)
    _text(c, text_x, top - 44, COMPANY["tagline"], "Helvetica-Oblique", 7.5, MUTED)

    _text_right(c, RIGHT, top - 20, "INVOICE", "Helvetica-Bold", 28, HOCET)
    line_y = top - 36
    rows = [
        ("Invoice No", order.order_number or f"#{order.pk}"),
        ("Invoice Date", order.created_at.strftime("%d %b %Y") if order.created_at else "-"),
    ]
    if order.expires_at:
        rows.append(("Due Date", order.expires_at.strftime("%d %b %Y")))
    for label, value in rows:
        _text_right(c, RIGHT, line_y, f"{label} : {value}", "Helvetica", 8.5, DARK)
        line_y -= 13

    label, color, background = _status_style(order)
    badge_w = stringWidth(label, "Helvetica-Bold", 8) + 20
    badge_y = line_y - 13
    c.setFillColor(background)
    c.roundRect(RIGHT - badge_w, badge_y, badge_w, 16, 8, stroke=0, fill=1)
    c.setFillColor(color)
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(RIGHT - badge_w / 2, badge_y + 5, label)

    divider_y = min(top - 58, badge_y) - 16
    c.setStrokeColor(HOCET)
    c.setLineWidth(1.4)
    c.line(MARGIN, divider_y, RIGHT, divider_y)
    return divider_y - 26


def _bill_to(c, y, order):
    box_w = 285
    box_h = 98
    c.setFillColor(HOCET_SOFT)
    c.roundRect(MARGIN, y - box_h, box_w, box_h, 8, stroke=0, fill=1)
    c.setFillColor(HOCET)
    c.roundRect(MARGIN, y - box_h, 4, box_h, 2, stroke=0, fill=1)

    x = MARGIN + 16
    _text(c, x, y - 18, "BILL TO", "Helvetica-Bold", 8, HOCET)
    _text(c, x, y - 34, order.full_name, "Helvetica-Bold", 12, DARK)
    cursor = y - 48
    for line in _wrap(order.address, "Helvetica", 8.5, box_w - 32)[:2]:
        _text(c, x, cursor, line, "Helvetica", 8.5, MUTED)
        cursor -= 11
    if order.email:
        _text(c, x, cursor, order.email, "Helvetica", 8.5, MUTED)
        cursor -= 11
    _text(c, x, cursor, order.phone, "Helvetica", 8.5, MUTED)

    return y - box_h - 28


def _items(c, y, order):
    x = MARGIN
    col_num = x + 10
    col_desc = x + 42
    col_price = x + 330
    col_qty = x + 395
    col_amount = x + CONTENT_W - 10

    header_h = 26
    c.setFillColor(HOCET)
    c.rect(x, y - header_h, CONTENT_W, header_h, stroke=0, fill=1)
    header_y = y - 17
    _text(c, col_num, header_y, "#", "Helvetica-Bold", 8.5, WHITE)
    _text(c, col_desc, header_y, "Description", "Helvetica-Bold", 8.5, WHITE)
    _text_right(c, col_price, header_y, "Price", "Helvetica-Bold", 8.5, WHITE)
    _text_center(c, col_qty, header_y, "Qty.", "Helvetica-Bold", 8.5, WHITE)
    _text_right(c, col_amount, header_y, "Amount", "Helvetica-Bold", 8.5, WHITE)

    row_top = y - header_h
    row_h = 46
    c.setFillColor(ROW)
    c.rect(x, row_top - row_h, CONTENT_W, row_h, stroke=0, fill=1)
    c.setStrokeColor(LINE)
    c.setLineWidth(0.8)
    c.line(x, row_top - row_h, x + CONTENT_W, row_top - row_h)

    item_y = row_top - 18
    _text(c, col_num, item_y, "01", "Helvetica", 9, MUTED)
    _text(
        c,
        col_desc,
        item_y,
        _ellipsis(order.product.title, "Helvetica-Bold", 9.5, 260),
        "Helvetica-Bold",
        9.5,
        DARK,
    )
    description = order.product.display_summary or order.product.display_description
    _text(c, col_desc, item_y - 12, _ellipsis(description, "Helvetica", 7.8, 260), "Helvetica", 7.8, MUTED)
    _text_right(c, col_price, item_y, f"{_money(order.unit_price)} TZS", "Helvetica", 8.5, DARK)
    _text_center(c, col_qty, item_y, str(order.quantity), "Helvetica-Bold", 9, DARK)
    _text_center(c, col_qty, item_y - 12, order.get_unit_type_display(), "Helvetica", 7.5, MUTED)
    _text_right(c, col_amount, item_y, f"{_money(order.total_price)} TZS", "Helvetica-Bold", 9, DARK)

    return row_top - row_h - 28


def _payment_and_totals(c, y, order):
    payment = PaymentSettings.load()
    box_w = 260
    box_h = 116
    x = MARGIN
    c.setFillColor(ROW)
    c.roundRect(x, y - box_h, box_w, box_h, 8, stroke=0, fill=1)

    px = x + 16
    py = y - 18
    _text(c, px, py, "PAYMENT INFO", "Helvetica-Bold", 9, HOCET)
    py -= 16
    rows = [
        ("Account Name", payment.account_name),
        ("Mobile Money", "M-Pesa / Airtel / Tigo"),
        ("Method", _payment_method_text(order)),
    ]
    if order.azampay_transaction_id:
        rows.append(("Transaction", order.azampay_transaction_id))
    for label, value in rows:
        _text(c, px, py, f"{label} : ", "Helvetica", 8.2, MUTED)
        label_width = stringWidth(f"{label} : ", "Helvetica", 8.2)
        _text(c, px + label_width, py, value, "Helvetica-Bold", 8.2, DARK)
        py -= 13

    totals_y = y - 18
    for label, value in (
        ("Subtotal", f"TZS {_money(order.total_price)}"),
        ("Tax (0%)", "TZS 0"),
    ):
        _text(c, RIGHT - 190, totals_y, f"{label} :", "Helvetica", 9, MUTED)
        _text_right(c, RIGHT, totals_y, value, "Helvetica-Bold", 9, DARK)
        totals_y -= 18

    c.setStrokeColor(LINE)
    c.setLineWidth(0.8)
    c.line(RIGHT - 190, totals_y + 6, RIGHT, totals_y + 6)
    _text(c, RIGHT - 190, totals_y - 14, "Total :", "Helvetica-Bold", 11, DARK)
    _text_right(c, RIGHT, totals_y - 14, f"TZS {_money(order.total_price)}", "Helvetica-Bold", 15, HOCET)

    return y - box_h - 24


def _closing(c, order):
    y = 150
    _text(c, MARGIN, y, "TERMS & CONDITIONS", "Helvetica-Bold", 8, MUTED)
    _text(c, MARGIN, y - 14, "Payment is due within 2 days from invoice date.", "Helvetica", 7.8, MUTED)
    _text(c, MARGIN, y - 26, "Goods are non-refundable once opened.", "Helvetica", 7.8, MUTED)

    sign_x = RIGHT - 180
    _text(c, sign_x, y - 2, "H. Mwalugaja", "Helvetica-Oblique", 17, HOCET_DARK)
    c.setStrokeColor(LINE)
    c.setLineWidth(1)
    c.line(sign_x, y - 11, sign_x + 170, y - 11)
    _text(c, sign_x, y - 24, "Hezekia Mwalugaja", "Helvetica-Bold", 9, DARK)
    _text(c, sign_x, y - 35, "Director", "Helvetica", 8, MUTED)


def _footer(c, order):
    height = 42
    c.setFillColor(HOCET)
    c.rect(0, 0, PAGE_W, height, stroke=0, fill=1)
    _text(c, MARGIN, 24, f"{COMPANY['phone']}  |  {COMPANY['email']}", "Helvetica", 8, WHITE)
    _text(c, MARGIN, 12, COMPANY["address"], "Helvetica", 8, WHITE)
    _text_right(c, RIGHT, 18, COMPANY["website"], "Helvetica-Bold", 9, WHITE)


def build_invoice_pdf(order):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    c.setTitle(f"HOCET Invoice {order.order_number or order.pk}")
    c.setAuthor(COMPANY["legal"])
    c.setSubject("Shop order invoice")

    y = _header(c, order)
    y = _bill_to(c, y, order)
    y = _items(c, y, order)
    _payment_and_totals(c, y, order)
    _closing(c, order)
    _footer(c, order)

    c.showPage()
    c.save()
    return buffer.getvalue()
