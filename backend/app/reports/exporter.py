import io
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt

# ---------- DOCX (بدون تغییر) ----------
def _add_inline_formatting(paragraph, text: str) -> None:
    pattern = r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[[^\]]+\]\([^)]+\))"
    parts = re.split(pattern, text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            run = paragraph.add_run(part[2:-2]); run.bold = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = paragraph.add_run(part[1:-1]); run.italic = True
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            run = paragraph.add_run(part[1:-1]); run.font.name = "Courier New"
        elif part.startswith("[") and "](" in part:
            m = re.match(r"\[([^\]]+)\]\([^)]+\)", part)
            if m: paragraph.add_run(m.group(1))
        else:
            paragraph.add_run(part)

def export_docx(md_text: str) -> bytes:
    doc = Document()
    lines = md_text.split("\n"); i = 0
    in_code = False; buf = []
    while i < len(lines):
        line = lines[i]; s = line.strip()
        if s.startswith("```"):
            if not in_code: in_code = True; buf = []
            else:
                p = doc.add_paragraph("\n".join(buf))
                for r in p.runs: r.font.name = "Courier New"; r.font.size = Pt(10)
                in_code = False; buf = []
            i += 1; continue
        if in_code: buf.append(line); i += 1; continue
        if not s: i += 1; continue
        if s.startswith("### "): doc.add_heading(s[4:], level=3)
        elif s.startswith("## "): doc.add_heading(s[3:], level=2)
        elif s.startswith("# "): doc.add_heading(s[2:], level=1)
        elif s.startswith("- ") or s.startswith("* "):
            p = doc.add_paragraph(style="List Bullet"); _add_inline_formatting(p, s[2:])
        elif re.match(r"^\d+\.\s", s):
            p = doc.add_paragraph(style="List Number")
            _add_inline_formatting(p, re.sub(r"^\d+\.\s", "", s))
        elif s.startswith("> "):
            p = doc.add_paragraph(style="Quote"); _add_inline_formatting(p, s[2:])
        elif s in ("---", "***", "___"): doc.add_paragraph("─" * 40)
        else:
            p = doc.add_paragraph(); _add_inline_formatting(p, s)
        i += 1
    if in_code and buf:
        p = doc.add_paragraph("\n".join(buf))
        for r in p.runs: r.font.name = "Courier New"; r.font.size = Pt(10)
    b = io.BytesIO(); doc.save(b); return b.getvalue()

# ---------- PDF با فونت وزیر + RTL ----------
_PERSIAN_FONT_REGISTERED = False
_PERSIAN_FONT_NAME = None

def _ensure_persian_font() -> str | None:
    global _PERSIAN_FONT_REGISTERED, _PERSIAN_FONT_NAME
    if _PERSIAN_FONT_REGISTERED:
        return _PERSIAN_FONT_NAME
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    candidates = [
        ("Vazir", "data/fonts/Vazirmatn-Regular.ttf"),
        ("Vazir", "data/fonts/Vazir.ttf"),
        ("PersianFont", "C:/Windows/Fonts/tahoma.ttf"),
    ]
    for name, path in candidates:
        try:
            if not Path(path).exists():
                continue
            pdfmetrics.registerFont(TTFont(name, path))
            _PERSIAN_FONT_REGISTERED = True
            _PERSIAN_FONT_NAME = name
            return name
        except Exception:
            continue
    _PERSIAN_FONT_REGISTERED = True
    _PERSIAN_FONT_NAME = None
    return None

def _rtl(text: str) -> str:
    """Reshape Persian/Arabic text for correct RTL rendering."""
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(text))
    except Exception:
        return text

def export_pdf(md_text: str) -> bytes:
    import markdown as md_lib
    from xhtml2pdf import pisa

    font = _ensure_persian_font()
    body_font = f"'{font}', Helvetica, Arial, sans-serif" if font else "Helvetica, Arial, sans-serif"

    # Reshape Persian text before markdown conversion
    md_processed = _rtl(md_text)

    html_body = md_lib.markdown(
        md_processed,
        extensions=["extra", "tables", "fenced_code", "sane_lists"],
    )

    css = f"""
    <style>
        @page {{ margin: 2cm; }}
        body {{ font-family: {body_font}; font-size: 11pt; line-height: 1.5; color: #222; direction: rtl; text-align: right; }}
        h1, h2, h3 {{ color: #059669; font-family: {body_font}; }}
        h1 {{ font-size: 20pt; margin-top: 16pt; margin-bottom: 8pt; }}
        h2 {{ font-size: 16pt; margin-top: 14pt; margin-bottom: 6pt; }}
        h3 {{ font-size: 13pt; margin-top: 12pt; margin-bottom: 4pt; }}
        p {{ margin: 6pt 0; }}
        code {{ background: #f0f0f0; padding: 2pt 4pt; font-family: Courier; font-size: 10pt; direction: ltr; }}
        pre {{ background: #f0f0f0; padding: 8pt; font-family: Courier; font-size: 10pt; direction: ltr; text-align: left; }}
        blockquote {{ border-left: 3pt solid #059669; padding-left: 10pt; color: #666; margin: 6pt 0; }}
        ul, ol {{ margin: 6pt 0; padding-right: 20pt; padding-left: 0; }}
        li {{ margin: 2pt 0; }}
        table {{ margin: 8pt 0; }}
        th, td {{ border: 1pt solid #ccc; padding: 4pt 8pt; }}
        th {{ background: #f0f0f0; }}
        a {{ color: #059669; }}
    </style>
    """

    full_html = f"""
    <html>
    <head><meta charset='utf-8'>{css}</head>
    <body>
        <pdf:language name="persian"/>
        {html_body}
    </body>
    </html>
    """

    result = io.BytesIO()
    pisa.CreatePDF(io.StringIO(full_html), dest=result, encoding="utf-8")
    return result.getvalue()