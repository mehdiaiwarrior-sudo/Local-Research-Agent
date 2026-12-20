from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_text(text: str, chunk_size: int = 900, overlap: int = 120) -> list[dict]:
    """تکه‌سازی متن به قطعات ~۹۰۰ کاراکتری با هم‌پوشانی."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    pieces = splitter.split_text(text)
    return [
        {"text": p.strip(), "heading": ""}
        for p in pieces
        if p.strip()
    ]