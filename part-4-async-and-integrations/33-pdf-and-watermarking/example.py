"""Create a PDF, watermark every page, lock it, and check the result."""

from io import BytesIO
from pathlib import Path

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def create_invoice(number: int, rows: list[tuple[str, int, int]]) -> bytes:
    """Platypus arranges the content and starts new pages by itself."""
    styles = getSampleStyleSheet()
    data = [["Product", "Quantity", "Price", "Total"]]
    for name, quantity, price in rows:
        data.append([name, str(quantity), f"{price / 100:.2f}", f"{quantity * price / 100:.2f}"])
    total = sum(quantity * price for _name, quantity, price in rows)
    data.append(["", "", "Total", f"{total / 100:.2f}"])

    table = Table(data, colWidths=[220, 70, 80, 90], repeatRows=1)  # header on each page
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e5f")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.lightgrey),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ]
        )
    )
    output = BytesIO()
    SimpleDocTemplate(output, pagesize=A4, title=f"Invoice {number}").build(
        [Paragraph(f"Invoice #{number}", styles["Title"]), Spacer(1, 12), table]
    )
    return output.getvalue()


def create_stamp(text: str, width: float, height: float) -> PdfReader:
    output = BytesIO()
    canvas = Canvas(output, pagesize=(width, height))
    canvas.setFont("Helvetica-Bold", 30)
    canvas.setFillColor(colors.grey, alpha=0.2)  # almost transparent
    canvas.translate(width / 2, height / 2)
    canvas.rotate(45)
    canvas.drawCentredString(0, 0, text)
    canvas.save()
    output.seek(0)
    return PdfReader(output)


def watermark(pdf: bytes, text: str, password: str | None = None) -> bytes:
    writer = PdfWriter(clone_from=PdfReader(BytesIO(pdf)))
    for page in writer.pages:
        # Each page can have its own size, so make a fitting stamp for each.
        stamp = create_stamp(text, float(page.mediabox.width), float(page.mediabox.height))
        page.merge_page(stamp.pages[0])
    writer.add_metadata({"/Author": "Tea Shop", "/Subject": text})
    if password:
        writer.encrypt(password, algorithm="AES-256")
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


invoice = create_invoice(
    981, [(f"Tea number {number}", 2, 2000 + number) for number in range(1, 45)]
)
finished = watermark(invoice, "Copy for rahim@example.com", password="rahim-2026")  # noqa: S106

path = Path(__file__).parent / "storage" / "invoice.pdf"
path.parent.mkdir(exist_ok=True)
path.write_bytes(finished)

reader = PdfReader(BytesIO(finished))
assert reader.is_encrypted
assert reader.decrypt("wrong password") == 0
assert reader.decrypt("rahim-2026") != 0
print("pages:", len(reader.pages), "| size:", len(finished), "bytes")
assert len(reader.pages) == 2
for number, page in enumerate(reader.pages, start=1):
    assert "rahim@example.com" in page.extract_text()
    print(f"page {number}: watermark found")
print("saved as", path.name)
