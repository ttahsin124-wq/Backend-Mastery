"""PDF and watermarking engine (lesson 33)."""

from datetime import datetime
from io import BytesIO

from pypdf import PdfReader, PdfWriter
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas

INK = HexColor("#16323d")
ACCENT = HexColor("#b5792a")


def _fitting_size(text: str, font: str, size: float, width: float) -> float:
    """Long names get smaller letters instead of leaving the page."""
    return min(size, size * width / max(stringWidth(text, font, size), 1))


def draw_certificate(
    *, student: str, course: str, organisation: str, message: str, issued: datetime, verify_url: str
) -> bytes:
    output = BytesIO()
    width, height = landscape(A4)
    middle, usable = width / 2, width - 160
    canvas = Canvas(output, pagesize=(width, height))
    canvas.setTitle(f"Certificate for {student}")

    canvas.setStrokeColor(ACCENT)
    canvas.setLineWidth(3)
    canvas.rect(28, 28, width - 56, height - 56)

    def line(text: str, y: float, font: str, size: float, color: HexColor = INK) -> None:
        canvas.setFillColor(color)
        canvas.setFont(font, _fitting_size(text, font, size, usable))
        canvas.drawCentredString(middle, y, text)

    line(organisation, height - 90, "Helvetica", 16, ACCENT)
    line("Certificate of Completion", height - 145, "Times-Bold", 38)
    line("This certificate is given to", height - 195, "Helvetica", 14)
    line(student, height - 245, "Times-BoldItalic", 36)
    line("for completing the course", height - 285, "Helvetica", 14)
    line(course, height - 320, "Helvetica-Bold", 20)

    for number, part in enumerate(simpleSplit(message, "Helvetica-Oblique", 12, 460)[:3]):
        line(part, height - 360 - number * 17, "Helvetica-Oblique", 12)

    canvas.setFillColor(INK)
    canvas.setFont("Helvetica", 11)
    canvas.drawString(60, 62, f"Issued on {issued:%d %B %Y}")

    code = QrCodeWidget(verify_url, barLevel="M")
    left, bottom, right, top = code.getBounds()
    size = 84
    scale = [size / (right - left), 0, 0, size / (top - bottom), 0, 0]
    drawing = Drawing(size, size, transform=scale)
    drawing.add(code)
    renderPDF.draw(drawing, canvas, width - size - 48, 58)
    canvas.setFont("Helvetica", 8)
    canvas.drawCentredString(width - 48 - size / 2, 48, "Scan to verify")

    canvas.save()
    return output.getvalue()


def add_watermark(pdf: bytes, text: str) -> bytes:
    writer = PdfWriter(clone_from=PdfReader(BytesIO(pdf)))
    for page in writer.pages:
        width, height = float(page.mediabox.width), float(page.mediabox.height)
        output = BytesIO()
        canvas = Canvas(output, pagesize=(width, height))
        canvas.setFillColor(INK, alpha=0.07)
        canvas.setFont("Helvetica-Bold", _fitting_size(text, "Helvetica-Bold", 60, width * 0.8))
        canvas.translate(width / 2, height / 2)
        canvas.rotate(30)
        canvas.drawCentredString(0, 0, text)
        canvas.save()
        page.merge_page(PdfReader(output).pages[0], over=False)  # under the text
    result = BytesIO()
    writer.write(result)
    return result.getvalue()
