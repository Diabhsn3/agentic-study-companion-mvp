from pathlib import Path
import pdfplumber
from pptx import Presentation


def extract_text_from_pdf(path: Path) -> str:
    texts = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            texts.append(page.extract_text() or "")
    return "\n".join(texts).strip()


def extract_text_from_ppt(path: Path) -> str:
    prs = Presentation(str(path))
    texts = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                texts.append(shape.text)
    return "\n".join(texts).strip()


def extract_text_from_txt(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore").strip()


def extract_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return extract_text_from_pdf(path)
    if suffix in {".ppt", ".pptx"}:
        return extract_text_from_ppt(path)
    if suffix in {".txt", ".md"}:
        return extract_text_from_txt(path)
    raise ValueError(f"Unsupported file type: {suffix}")
