from pathlib import Path
from html import escape

import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle,
    HRFlowable, KeepTogether
)

ROOT = Path(__file__).resolve().parent
FONT = ROOT / "assets" / "Lalezar-Regular.ttf"
OUTPUT = ROOT / "report.pdf"

# Check the worked example before creating the report.
TEXT_HEX = "48454C4C4F"
KEY_HEX = "434154"
EXPECTED_HEX = "12FC9447151618EC"
actual_hex = format(int(TEXT_HEX, 16) * int(KEY_HEX, 16), "X")
if actual_hex != EXPECTED_HEX:
    raise ValueError(f"Worked example mismatch: expected {EXPECTED_HEX}, got {actual_hex}")

pdfmetrics.registerFont(TTFont("Lalezar", str(FONT)))
pdfmetrics.registerFont(TTFont("DejaVuSans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuMono", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"))

NAVY = colors.HexColor("#263B5A")
INK = colors.HexColor("#242B35")
MUTED = colors.HexColor("#667085")
PALE = colors.HexColor("#F3F5F8")
BORDER = colors.HexColor("#D9E0E8")

def rtl(text):
    return get_display(arabic_reshaper.reshape(text))

title = ParagraphStyle(
    "TitleFa", fontName="Lalezar", fontSize=25, leading=37,
    alignment=TA_CENTER, textColor=NAVY, spaceAfter=8
)
subtitle = ParagraphStyle(
    "SubtitleFa", fontName="Lalezar", fontSize=15, leading=25,
    alignment=TA_CENTER, textColor=MUTED
)
heading = ParagraphStyle(
    "HeadingFa", fontName="Lalezar", fontSize=17, leading=27,
    alignment=TA_RIGHT, textColor=NAVY, spaceBefore=5, spaceAfter=7
)
body = ParagraphStyle(
    "BodyFa", fontName="DejaVuSans", fontSize=10.8, leading=21,
    alignment=TA_RIGHT, textColor=INK, spaceAfter=8, wordWrap="RTL"
)
small = ParagraphStyle(
    "SmallFa", fontName="DejaVuSans", fontSize=9.5, leading=17,
    alignment=TA_RIGHT, textColor=MUTED, wordWrap="RTL"
)
center = ParagraphStyle(
    "CenterFa", fontName="DejaVuSans", fontSize=10.8, leading=20,
    alignment=TA_CENTER, textColor=INK, wordWrap="RTL"
)
code_style = ParagraphStyle(
    "Code", fontName="DejaVuMono", fontSize=10, leading=17,
    alignment=TA_CENTER, textColor=INK
)

def fa(text, style=body):
    return Paragraph(rtl(text), style)

def code(text):
    safe = escape(text).replace("\n", "<br/>")
    return Paragraph(safe, code_style)

def labeled_code(label, value):
    # Shape Persian separately from the left-to-right hexadecimal value.
    row = Table([[code(value), fa(label, center)]], colWidths=[100 * mm, 65 * mm])
    row.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return panel(row)

def panel(flowable):
    table = Table([[flowable]], colWidths=[165 * mm])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), PALE),
        ("BOX", (0, 0), (-1, -1), 0.7, BORDER),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))
    return table

def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(22 * mm, 15 * mm, 188 * mm, 15 * mm)
    canvas.setFont("DejaVuMono", 8)
    canvas.setFillColor(MUTED)
    canvas.drawCentredString(A4[0] / 2, 9 * mm, str(doc.page))
    canvas.restoreState()

doc = SimpleDocTemplate(
    str(OUTPUT), pagesize=A4,
    rightMargin=22 * mm, leftMargin=22 * mm,
    topMargin=19 * mm, bottomMargin=23 * mm,
    title="گزارش پروژه الگوریتم هگزادسیمال",
    author="گروه درس مبانی کامپیوتر"
)

story = []

# Cover
story += [
    Spacer(1, 24 * mm),
    fa("گزارش پروژه", title),
    fa("طراحی یک الگوریتم ساده بر پایهٔ هگزادسیمال", subtitle),
    Spacer(1, 10 * mm),
    HRFlowable(width="42%", thickness=1.2, color=NAVY, hAlign="CENTER"),
    Spacer(1, 13 * mm),
    fa("اعضای گروه", heading),
]

members = [
    ["شروین اخوان"],
    ["طاها محمودی"],
    ["محمدرضا علائی"],
    ["پویا طحان"],
    ["علی سعیدی"],
]
member_rows = [[fa(row[0], center)] for row in members]
member_table = Table(member_rows, colWidths=[150 * mm])
member_table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), PALE),
    ("BOX", (0, 0), (-1, -1), 0.7, BORDER),
    ("INNERGRID", (0, 0), (-1, -1), 0.35, BORDER),
    ("TOPPADDING", (0, 0), (-1, -1), 5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
]))
story += [
    member_table,
    Spacer(1, 8 * mm),
    panel(fa("نام استاد: شعیب فرج", center)),
    Spacer(1, 3 * mm),
    panel(fa("نام درس: مبانی کامپیوتر", center)),
    Spacer(1, 17 * mm),
    fa("این گزارش برای توضیح مراحل طراحی و اجرای یک الگوریتم آموزشی تهیه شده است.", small),
    PageBreak(),
]

# Page 2
story += [
    fa("۱. مقدمه", heading),
    fa("در این پروژه یک الگوریتم ساده طراحی شده است که در آن متن ورودی و یک کلید به نمایش هگزادسیمال تبدیل می‌شوند. سپس دو مقدار هگزادسیمال به‌عنوان عدد در مبنای ۱۶ در یکدیگر ضرب می‌شوند و حاصل به بلوک‌های ۸ رقمی تقسیم می‌شود."),
    fa("هدف پروژه، تمرین تبدیل داده به نمایش هگزادسیمال، انجام ضرب در مبنای ۱۶ و مرتب‌سازی خروجی در بلوک‌های هم‌اندازه است."),
    fa("۲. آشنایی با مبنای ۱۶", heading),
    fa("در سیستم هگزادسیمال از ۱۶ نماد استفاده می‌شود: ارقام ۰ تا ۹ و حروف A تا F. در این سیستم، A برابر ۱۰، B برابر ۱۱، C برابر ۱۲، D برابر ۱۳، E برابر ۱۴ و F برابر ۱۵ است."),
    fa("در این الگوریتم، مقدارهای هگزادسیمال متن و کلید به هم متصل می‌شوند و هر رشته به‌صورت یک عدد در مبنای ۱۶ در نظر گرفته می‌شود."),
    fa("۳. مراحل الگوریتم", heading),
]
steps = [
    "۱) دریافت متن ورودی از کاربر.",
    "۲) تبدیل هر نویسهٔ متن به مقدار هگزادسیمال متناظر و اتصال مقدارها به یکدیگر.",
    "۳) دریافت کلید و تبدیل نویسه‌های آن به مقدار هگزادسیمال به همان روش.",
    "۴) در نظر گرفتن رشتهٔ هگزادسیمال متن و کلید به‌عنوان دو عدد در مبنای ۱۶.",
    "۵) ضرب دو عدد در مبنای ۱۶ و نوشتن حاصل به‌صورت هگزادسیمال.",
    "۶) تقسیم خروجی از سمت چپ به بلوک‌های ۸ رقمی.",
    "۷) اگر بلوک پایانی کمتر از ۸ رقم داشت، از سمت چپ با صفر تکمیل می‌شود.",
    "۸) نمایش بلوک‌های نهایی به‌عنوان خروجی الگوریتم.",
]
for item in steps:
    story.append(fa(item))

story += [
    PageBreak(),
    fa("۴. مثال عملی با متن HELLO و کلید CAT", heading),
    fa("ابتدا متن ورودی را به مقدار هگزادسیمال تبدیل می‌کنیم:"),
    panel(code("HELLO  ->  48454C4C4F")),
    Spacer(1, 3 * mm),
    fa("سپس کلید را نیز به هگزادسیمال تبدیل می‌کنیم:"),
    panel(code("CAT    ->  434154")),
    Spacer(1, 3 * mm),
    fa("اکنون دو مقدار هگزادسیمال را به‌عنوان دو عدد در مبنای ۱۶ در یکدیگر ضرب می‌کنیم:"),
    panel(code("48454C4C4F x 434154")),
    Spacer(1, 2 * mm),
    panel(code("12FC9447151618EC")),
    Spacer(1, 4 * mm),
    fa("حاصل ۱۶ رقم دارد؛ بنابراین آن را از سمت چپ به دو بلوک ۸ رقمی تقسیم می‌کنیم:"),
    labeled_code("بلوک اول", "12FC9447"),
    Spacer(1, 2 * mm),
    labeled_code("بلوک دوم", "151618EC"),
    Spacer(1, 3 * mm),
    fa("پس خروجی نهایی این مثال شامل دو بلوک بالا است."),
    fa("۵. شبه‌کد", heading),
    panel(code(
        "INPUT text, key\n"
        "textHex = convert_to_hex(text)\n"
        "keyHex  = convert_to_hex(key)\n"
        "result  = HEX_MULTIPLY(textHex, keyHex)\n"
        "blocks  = split_from_left(result, 8)\n"
        "if last block has fewer than 8 digits:\n"
        "    pad its left side with zeros\n"
        "OUTPUT blocks"
    )),
    fa("۶. نتیجه‌گیری", heading),
    fa("در این پروژه، یک روش آموزشی برای تبدیل متن و کلید به نمایش هگزادسیمال، ضرب آن‌ها در مبنای ۱۶ و تقسیم نتیجه به بلوک‌های ۸ رقمی ارائه شد."),
    fa("این روش صرفاً برای تمرین و یادگیری طراحی شده است و یک روش رمزنگاری امن برای محافظت از اطلاعات واقعی محسوب نمی‌شود."),
    Spacer(1, 5 * mm),
    HRFlowable(width="100%", thickness=0.6, color=BORDER),
    Spacer(1, 3 * mm),
    fa("پایان گزارش", center),
]

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(f"Created {OUTPUT}")
