from pathlib import Path

import fitz
from PIL import Image, ImageDraw, ImageOps

root = Path(__file__).resolve().parents[1]
pdf_path = root / "artwork" / "Insel-der-Ruinen_ChatGPT-Bildprompts.pdf"
out_dir = root / "artwork" / "pdf-validation"
out_dir.mkdir(parents=True, exist_ok=True)

doc = fitz.open(pdf_path)
assert len(doc) == 14, len(doc)
full_text = "\n".join(page.get_text() for page in doc)
required = [
    "ABSOLUTE GEOMETRY LOCK",
    "Sonnige mediterrane Inselruinen",
    "Game of Robot 3 als hochwertiges 32-Bit-Remake",
    "Modernes vorgerendertes 3D-Diorama",
    "Koloniale tropische Abenteuerinsel",
    "Wilde verlorene Insel, realistisch gemalte Ruinen",
    "Layout ist verändert worden",
    "Es sieht wieder flach oder prozedural aus",
    "ChatGPT hat freie Dekoration erfunden",
    "Bild ist zu isometrisch oder beschnitten",
    "Es ist nur eine Farbvariante",
]
missing = [item for item in required if item not in full_text]
assert not missing, missing

thumbs = []
for index, page in enumerate(doc):
    pix = page.get_pixmap(matrix=fitz.Matrix(1.35, 1.35), alpha=False)
    path = out_dir / f"page-{index + 1:02}.png"
    pix.save(path)
    image = Image.open(path).convert("RGB")
    thumb = image.copy()
    thumb.thumbnail((440, 315), Image.Resampling.LANCZOS)
    card = Image.new("RGB", (464, 352), "#e7ecef")
    card.paste(thumb, ((464 - thumb.width) // 2, 24))
    draw = ImageDraw.Draw(card)
    draw.text((12, 6), f"Seite {index + 1}", fill="#142536")
    card = ImageOps.expand(card, border=2, fill="#94a3ad")
    thumbs.append(card)

cols = 3
rows = (len(thumbs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * 468, rows * 356), "#cfd8dd")
for index, thumb in enumerate(thumbs):
    sheet.paste(thumb, ((index % cols) * 468, (index // cols) * 356))
sheet_path = out_dir / "contact-sheet.png"
sheet.save(sheet_path)
print(f"rendered {len(doc)} pages; contact sheet: {sheet_path}")
