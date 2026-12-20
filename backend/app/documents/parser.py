from pathlib import Path


def parse_pdf(path: Path) -> str:
    import pymupdf
    doc = pymupdf.open(str(path))
    parts = []
    for page in doc:
        parts.append(page.get_text("text"))
    doc.close()
    return "\n\n".join(parts)


def parse_docx(path: Path) -> str:
    from docx import Document
    doc = Document(str(path))
    parts = [p.text for p in doc.paragraphs if p.text.strip()]
    return "\n\n".join(parts)


def parse_markdown(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def parse_document(path: str | Path) -> dict:
    """PDF/DOCX/MD/TXT → {markdown, metadata}"""
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        text = parse_pdf(path)
    elif suffix == ".docx":
        text = parse_docx(path)
    elif suffix in (".md", ".txt"):
        text = parse_markdown(path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}")

    return {
        "markdown": text,
        "metadata": {
            "filename": path.name,
            "path": str(path),
            "suffix": suffix,
        },
    }