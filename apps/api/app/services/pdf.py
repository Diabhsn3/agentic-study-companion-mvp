from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas


def generate_exam_pdf(exam: dict, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(out_path), pagesize=letter)
    width, height = letter

    def header(page_num: int):
        c.setFont("Helvetica-Bold", 14)
        c.drawString(1 * inch, height - 0.75 * inch, exam.get("title", "Mock Exam"))
        c.setFont("Helvetica", 10)
        c.drawRightString(width - 1 * inch, height - 0.75 * inch, f"Page {page_num}")
        c.line(1 * inch, height - 0.85 * inch, width - 1 * inch, height - 0.85 * inch)

    y = height - 1.2 * inch
    page = 1
    header(page)

    c.setFont("Helvetica", 10)
    c.drawString(1 * inch, y, f"Time: {exam.get('time_minutes', '')} minutes")
    y -= 0.2 * inch
    c.drawString(1 * inch, y, f"Total Points: {exam.get('total_points', '')}")
    y -= 0.3 * inch

    instructions = exam.get("instructions", "")
    for line in wrap_text(instructions, 90):
        c.drawString(1 * inch, y, line)
        y -= 0.18 * inch

    y -= 0.1 * inch

    for section in exam.get("sections", []):
        y, page = ensure_space(c, y, height, header, page)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(1 * inch, y, f"{section.get('name', 'Section')} ({section.get('points', '')} pts)")
        y -= 0.25 * inch
        for q in section.get("questions", []):
            y, page = ensure_space(c, y, height, header, page)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(1 * inch, y, f"{q.get('id', '')} [{q.get('points', '')} pts] {q.get('type', '')}")
            y -= 0.18 * inch
            c.setFont("Helvetica", 10)
            for line in wrap_text(q.get("prompt", ""), 95):
                c.drawString(1 * inch, y, line)
                y -= 0.16 * inch
            if q.get("type") == "MCQ":
                choices = q.get("choices", [])
                for idx, choice in enumerate(choices):
                    for line in wrap_text(f"{chr(65+idx)}. {choice}", 95):
                        c.drawString(1.2 * inch, y, line)
                        y -= 0.16 * inch
            y -= 0.08 * inch

    y, page = ensure_space(c, y, height, header, page)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(1 * inch, y, "Answer Key & Rubric")
    y -= 0.25 * inch
    for section in exam.get("sections", []):
        for q in section.get("questions", []):
            y, page = ensure_space(c, y, height, header, page)
            c.setFont("Helvetica-Bold", 10)
            c.drawString(1 * inch, y, f"{q.get('id', '')} Answer: {q.get('answer', '')}")
            y -= 0.18 * inch
            c.setFont("Helvetica", 10)
            for line in wrap_text("; ".join(q.get("rubric", [])), 95):
                c.drawString(1.2 * inch, y, line)
                y -= 0.16 * inch
            y -= 0.06 * inch

    c.showPage()
    c.save()


def ensure_space(c, y, height, header_fn, page_num):
    if y < 1.2 * inch:
        c.showPage()
        page_num += 1
        header_fn(page_num)
        return height - 1.2 * inch, page_num
    return y, page_num


def wrap_text(text: str, width: int) -> list[str]:
    words = text.split()
    lines = []
    line = []
    for word in words:
        if sum(len(w) for w in line) + len(line) + len(word) > width:
            lines.append(" ".join(line))
            line = [word]
        else:
            line.append(word)
    if line:
        lines.append(" ".join(line))
    return lines
