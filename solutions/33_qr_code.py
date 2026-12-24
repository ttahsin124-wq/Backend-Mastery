"""Lesson 33: put a QR code for a verify page on a PDF."""

from io import BytesIO

from pypdf import PdfReader
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.graphics.shapes import Drawing
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas


def draw_qr(canvas: Canvas, text: str, x: float, y: float, size: float) -> None:
    code = QrCodeWidget(text, barLevel="M")  # M: still readable when a little damaged
    left, bottom, right, top = code.getBounds()
    # The code has its own size, so scale it to the size we want.
    scale = [size / (right - left), 0, 0, size / (top - bottom), 0, 0]
    drawing = Drawing(size, size, transform=scale)
    drawing.add(code)
    renderPDF.draw(drawing, canvas, x, y)


output = BytesIO()
canvas = Canvas(output, pagesize=A4)
canvas.drawString(72, 770, "Invoice #981")
draw_qr(canvas, "https://shop.example.com/verify/9f3c", x=72, y=640, size=100)
canvas.drawString(72, 625, "Scan to verify")
canvas.save()

page = PdfReader(output).pages[0]
assert "Scan to verify" in page.extract_text()
assert page.get_contents().get_data().count(b" re") > 100  # the small squares were drawn
print("QR code drawn. Save the bytes to a file and scan it with your phone!")
# The link needs a random code (lesson 10), not the invoice number, which can be guessed.
