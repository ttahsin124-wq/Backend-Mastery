# 33 · PDF and watermarking engine

> **In one minute:** Making a PDF is one job, and changing an existing one is another. **ReportLab** draws new pages. **pypdf** reads, joins, stamps and locks existing ones. A watermark is just another PDF page laid over (or under) yours.

<details><summary><b>বাংলায় সহজ করে</b></summary>

**ReportLab** নতুন PDF আঁকে, **pypdf** তৈরি PDF বদলায়। Watermark হলো আরেকটা স্বচ্ছ পাতা, যেটা আসল পাতার উপরে বা নিচে বসানো হয়।

প্রতিটি কপিতে যার কাছে যাচ্ছে তার নাম দিলে, ফাঁস হলে বোঝা যায় কার কপি। কিন্তু watermark প্রমাণ নয়, চেষ্টা করলে মুছে ফেলা যায়। আসল কিনা প্রমাণ করতে লাগে digital signature বা QR দিয়ে যাচাইয়ের পাতা।

PDF বানানো ভারী হিসাবের কাজ, তাই background job এ করো। বাংলা লেখার জন্য আলাদা font আর যুক্তাক্ষর ঠিকমতো বসানোর ব্যবস্থা লাগে।
</details>

## Which tool?

| Need | Tool |
|---|---|
| Draw exactly: certificates, labels, invoices | **ReportLab** |
| Turn HTML + CSS into PDF | **WeasyPrint**, or a real browser through **Playwright** |
| Merge, split, rotate, stamp, encrypt, read text | **pypdf** |
| Read tables and exact positions | **pdfplumber** |
| Text inside scanned pictures | OCR such as Tesseract |

## How a watermark works

```mermaid
flowchart LR
    A[Watermark drawn with ReportLab<br/>one transparent page] --> M[pypdf merges it<br/>into every page]
    B[Original PDF] --> M --> C[Finished PDF]
```

**Visible watermark:** "CONFIDENTIAL" or "Copy for rahim@example.com". Putting the **receiver's name** on each copy is the most useful kind, because a leaked copy shows its origin.

**What a watermark can't do:** it discourages, it doesn't prevent. Someone with the right software can remove it.

| Goal | Right tool |
|---|---|
| "Please don't share" | Watermark |
| Only the right person can open it | Password (AES-256), or access control on the download |
| **Prove that it's real and unchanged** | A **digital signature** (for example with pyHanko), or a code and QR that lead to a verify page on your site |

## In a real backend

- PDF work is **CPU-heavy**. Do it in a background job, or at least in a plain `def` route. Never inside `async def`.
- Work in memory with `BytesIO`, then save to object storage (lesson 20) and give a presigned URL.
- **PDFs from users are dangerous input.** Limit size and page count, set a time limit, and expect broken files.
- **HTML to PDF can cause SSRF.** User text inside the HTML might load internal addresses. Escape it, and block network access.
- **Fonts:** the built-in ones have only Latin letters. For Bangla, register a font file such as Noto Sans Bengali. Bangla also needs **text shaping** to join letters correctly, so check the result with someone who reads it. HTML-based tools usually do this better.

```python
pdfmetrics.registerFont(TTFont("Bangla", "NotoSansBengali-Regular.ttf"))
```

- **Page coordinates** begin at the bottom left, in points (72 points = 1 inch). A4 is about 595 × 842.

## Download endpoint

```python
return Response(pdf, media_type="application/pdf",
                headers={"Content-Disposition": 'attachment; filename="invoice-981.pdf"'})
```

## Example

[`example.py`](example.py) makes a two-page invoice, stamps each page with the receiver's email, locks it with a password, and reads it back to check. The result is saved as `storage/invoice.pdf` in this lesson's folder. Open it with the password `rahim-2026`.

## Exercise

Add a QR code that leads to a verify page (`reportlab.graphics.barcode.qr`).

Tried it yourself? → [Solution](../../solutions/33_qr_code.py)

## Check yourself

1. A customer wants proof that a certificate wasn't edited. Is a watermark enough?
2. Why not create a 200-page PDF inside `async def`?

<details><summary>Answers</summary>

1. No. Use a digital signature or a verify page.
2. It's calculation, so it would freeze every other request in that worker.
</details>

**Next:** [34 · LLM and AI in the backend](../34-llm-and-ai/README.md)
