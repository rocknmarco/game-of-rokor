from __future__ import annotations

import html
import re
from pathlib import Path

from PIL import Image as PILImage
from pypdf import PdfReader
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "artwork" / "chatgpt-image-prompts.md"
OUTPUT = ROOT / "artwork" / "Insel-der-Ruinen_ChatGPT-Bildprompts.pdf"

IMAGES = {
    "layout": Path(r"C:\Users\User\AppData\Roaming\Hermes\composer-images\composer_2026-08-03_21-02-18-945_486bfb.png"),
    "quality": Path(r"C:\Users\User\AppData\Roaming\Hermes\composer-images\composer_2026-08-03_20-42-07-868_0919b3.png"),
    "robot3": Path(r"C:\Users\User\AppData\Roaming\Hermes\composer-images\composer_2026-08-03_20-41-04-393_68ac98.png"),
    "classic": Path(r"C:\Users\User\AppData\Roaming\Hermes\composer-images\composer_2026-08-03_20-40-11-748_6bc3f7.png"),
}

PAGE = landscape(A4)
PAGE_W, PAGE_H = PAGE
MARGIN = 13 * mm
NAVY = colors.HexColor("#142536")
TEAL = colors.HexColor("#197C7A")
GOLD = colors.HexColor("#D6A84B")
SAND = colors.HexColor("#F4E9D2")
INK = colors.HexColor("#21303C")
MUTED = colors.HexColor("#60717D")
PALE = colors.HexColor("#F5F7F8")
BORDER = colors.HexColor("#D6DEE3")


def register_fonts() -> None:
    font_dir = Path(r"C:\Windows\Fonts")
    faces = {
        "DocSans": font_dir / "arial.ttf",
        "DocSans-Bold": font_dir / "arialbd.ttf",
        "DocSans-Italic": font_dir / "ariali.ttf",
        "DocMono": font_dir / "consola.ttf",
    }
    for name, path in faces.items():
        if path.exists():
            pdfmetrics.registerFont(TTFont(name, str(path)))


def extract(markdown: str):
    common = re.search(
        r"## Gemeinsamer Präzisionsblock.*?```text\n(.*?)\n```",
        markdown,
        re.S,
    ).group(1)
    styles = re.findall(r"# Stil (\d+) – (.*?)\n\n```text\n(.*?)\n```", markdown, re.S)
    corrections = re.findall(r"## Korrekturprompt: (.*?)\n\n```text\n(.*?)\n```", markdown, re.S)
    reality = re.search(r"## Wichtiger Realitätscheck\n\n(.*)$", markdown, re.S).group(1).strip()
    return common, styles, corrections, reality


def rich(text: str) -> str:
    return html.escape(text).replace("\n", "<br/>")


def fit_image(path: Path, max_w: float, max_h: float) -> Image:
    with PILImage.open(path) as source:
        width, height = source.size
    scale = min(max_w / width, max_h / height)
    return Image(str(path), width=width * scale, height=height * scale)


def image_card(path: Path, role: str, caption: str, width=91 * mm, height=46 * mm):
    image = fit_image(path, width, height)
    role_p = Paragraph(role, STYLES["card_role"])
    caption_p = Paragraph(caption, STYLES["card_caption"])
    table = Table([[role_p], [image], [caption_p]], colWidths=[width + 5 * mm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("BACKGROUND", (0, 1), (-1, -1), colors.white),
                ("BOX", (0, 0), (-1, -1), 0.8, BORDER),
                ("LEFTPADDING", (0, 0), (-1, -1), 2.5 * mm),
                ("RIGHTPADDING", (0, 0), (-1, -1), 2.5 * mm),
                ("TOPPADDING", (0, 0), (-1, -1), 2 * mm),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2 * mm),
                ("ALIGN", (0, 1), (0, 1), "CENTER"),
            ]
        )
    )
    return table


def prompt_box(text: str, accent=TEAL, font_size=7.6, leading=9.5):
    style = ParagraphStyle(
        "prompt_dynamic",
        parent=STYLES["prompt"],
        fontSize=font_size,
        leading=leading,
    )
    para = Paragraph(rich(text), style)
    box = Table([[para]], colWidths=[PAGE_W - 2 * MARGIN])
    box.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), PALE),
                ("BOX", (0, 0), (-1, -1), 0.8, BORDER),
                ("LINEBEFORE", (0, 0), (0, -1), 4, accent),
                ("LEFTPADDING", (0, 0), (-1, -1), 5 * mm),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4 * mm),
                ("TOPPADDING", (0, 0), (-1, -1), 3.5 * mm),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5 * mm),
            ]
        )
    )
    return box


def title(text: str, kicker: str | None = None):
    result = []
    if kicker:
        result.append(Paragraph(kicker.upper(), STYLES["kicker"]))
        result.append(Spacer(1, 1.5 * mm))
    result.append(Paragraph(text, STYLES["h1"]))
    result.append(Spacer(1, 4 * mm))
    return result


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, 9 * mm, PAGE_W - MARGIN, 9 * mm)
    canvas.setFont("DocSans", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN, 5.5 * mm, "Insel der Ruinen · ChatGPT-Bildprompts")
    canvas.drawRightString(PAGE_W - MARGIN, 5.5 * mm, f"Seite {doc.page}")
    canvas.restoreState()


def build_styles():
    base = getSampleStyleSheet()
    return {
        "cover_kicker": ParagraphStyle("cover_kicker", fontName="DocSans-Bold", fontSize=10, leading=12, textColor=GOLD, alignment=TA_CENTER, spaceAfter=4),
        "cover_title": ParagraphStyle("cover_title", fontName="DocSans-Bold", fontSize=28, leading=31, textColor=NAVY, alignment=TA_CENTER),
        "cover_sub": ParagraphStyle("cover_sub", fontName="DocSans", fontSize=12, leading=16, textColor=MUTED, alignment=TA_CENTER),
        "kicker": ParagraphStyle("kicker", fontName="DocSans-Bold", fontSize=7.5, leading=9, textColor=TEAL, tracking=1.2),
        "h1": ParagraphStyle("h1", fontName="DocSans-Bold", fontSize=20, leading=23, textColor=NAVY),
        "h2": ParagraphStyle("h2", fontName="DocSans-Bold", fontSize=12, leading=15, textColor=NAVY, spaceBefore=3, spaceAfter=4),
        "body": ParagraphStyle("body", fontName="DocSans", fontSize=9.2, leading=12.2, textColor=INK),
        "small": ParagraphStyle("small", fontName="DocSans", fontSize=8, leading=10.5, textColor=MUTED),
        "prompt": ParagraphStyle("prompt", fontName="DocMono", fontSize=7.6, leading=9.5, textColor=INK, splitLongWords=True),
        "card_role": ParagraphStyle("card_role", fontName="DocSans-Bold", fontSize=8, leading=10, textColor=colors.white),
        "card_caption": ParagraphStyle("card_caption", fontName="DocSans", fontSize=7.6, leading=9.5, textColor=INK),
        "callout": ParagraphStyle("callout", fontName="DocSans-Bold", fontSize=10, leading=13, textColor=NAVY),
    }


register_fonts()
STYLES = build_styles()


def build_pdf() -> None:
    markdown = SOURCE.read_text(encoding="utf-8")
    common, art_styles, corrections, reality = extract(markdown)
    for path in IMAGES.values():
        if not path.exists():
            raise FileNotFoundError(path)

    doc = BaseDocTemplate(
        str(OUTPUT),
        pagesize=PAGE,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=11 * mm,
        bottomMargin=13 * mm,
        title="Insel der Ruinen – ChatGPT-Bildprompts",
        author="Hermes Agent",
        subject="Layout-gesperrte Prompts für fünf hochwertige Grafikrichtungen",
    )
    frame = Frame(MARGIN, 12 * mm, PAGE_W - 2 * MARGIN, PAGE_H - 24 * mm, id="main")
    doc.addPageTemplates([PageTemplate(id="content", frames=[frame], onPage=on_page)])

    story = []

    # Cover
    story += [Spacer(1, 5 * mm), Paragraph("PROMPT- UND REFERENZPAKET", STYLES["cover_kicker"])]
    story += [Paragraph("Insel der Ruinen", STYLES["cover_title"]), Spacer(1, 2 * mm)]
    story += [Paragraph("Fünf hochwertige ChatGPT-Bildrichtungen bei unveränderlichem Room-Layout", STYLES["cover_sub"]), Spacer(1, 5 * mm)]
    cover_image = fit_image(IMAGES["quality"], 250 * mm, 102 * mm)
    cover_table = Table([[cover_image]], colWidths=[260 * mm])
    cover_table.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), NAVY), ("BOX", (0, 0), (-1, -1), 1.2, NAVY), ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("TOPPADDING", (0, 0), (-1, -1), 2.5 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5 * mm)]))
    story += [cover_table, Spacer(1, 5 * mm)]
    story += [Paragraph("Geometrie aus Bild 1 · Qualität aus Bild 2 · Spiel-Lesbarkeit aus Bild 3", STYLES["callout"]), Spacer(1, 2 * mm)]
    story += [Paragraph("Alle Prompts sind als auswählbarer Text eingebettet und können direkt in ChatGPT kopiert werden.", STYLES["small"]), PageBreak()]

    # Upload matrix
    story += title("Diese vier Bilder hochladen", "Schritt 1 · Referenzen richtig zuweisen")
    cards = [
        image_card(IMAGES["layout"], "BILD 1 · LAYOUT IST UNVERÄNDERLICH", "Steuert ausschließlich Raumaufteilung, belegte Zellen, Küste, Wald, Wege, Mauern, Felsen, Brücke und Props."),
        image_card(IMAGES["quality"], "BILD 2 · QUALITÄT UND MATERIAL", "Steuert Licht, Materialtiefe, organische Kanten, Wasser, Vegetation, Ruinen und Kontaktschatten – nicht die Komposition."),
        image_card(IMAGES["robot3"], "BILD 3 · SPIEL-LESBARKEIT", "Steuert Kontrast, klare Wege, Objekt-Silhouetten und Retro-Spielcharakter – nicht die Raumbelegung."),
        image_card(IMAGES["classic"], "BILD 4 · OPTIONAL: KLASSISCHES TOBOR", "Hilft bei Maßstab, HUD, Objektbedeutung und klassischer Rasterlesbarkeit."),
    ]
    matrix = Table([[cards[0], cards[1]], [cards[2], cards[3]]], colWidths=[132 * mm, 132 * mm], rowHeights=[78 * mm, 78 * mm], hAlign="CENTER")
    matrix.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 2 * mm), ("RIGHTPADDING", (0, 0), (-1, -1), 2 * mm), ("TOPPADDING", (0, 0), (-1, -1), 1.5 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5 * mm)]))
    story += [matrix, PageBreak()]

    # Layout guide
    story += title("Bild 1: Nur Geometrie – nicht als Grafikvorbild", "Unveränderliche Raumbelegung")
    layout_image = fit_image(IMAGES["layout"], 260 * mm, 119 * mm)
    story += [Table([[layout_image]], colWidths=[270 * mm], style=[("ALIGN", (0, 0), (-1, -1), "CENTER"), ("BOX", (0, 0), (-1, -1), 0.8, BORDER)]), Spacer(1, 3 * mm)]
    story += [Paragraph("<b>Unverändert bleiben:</b> oberer Waldgürtel mit mittlerer Öffnung, linke und rechte Waldmasse, zentrale Wegkreuzung, unregelmäßige Küste, beide Brückenspuren, Felsfeld, alle drei Ruinengruppen, Türen und sämtliche Props. <b>Ersetzt werden:</b> Kreiswälder, Dreiecksberge, sterile Rechteckmauern, sichtbare Rasterlinien und flache Materialien.", STYLES["body"]), PageBreak()]

    # Quality reference
    story += title("Bild 2: Qualitätsziel – keine Kompositionsvorlage", "Material, Licht und Atmosphäre")
    q_img = fit_image(IMAGES["quality"], 183 * mm, 122 * mm)
    q_notes = Paragraph(
        "<b>Übernehmen:</b><br/>"
        "• warmes gerichtetes Sonnenlicht<br/>"
        "• mehrschichtige Vegetation<br/>"
        "• türkisfarbenes Wasser mit Tiefe<br/>"
        "• schmale, organische Uferschaumkante<br/>"
        "• plastische Kalksteinfelsen<br/>"
        "• verwitterte Einzelsteine und Dachkappen<br/>"
        "• weiche, enge Kontaktschatten<br/>"
        "• klare Detailhierarchie<br/><br/>"
        "<b>Nicht übernehmen:</b> zusätzliche Blumen, Steine, Pflanzen, Wege oder Ruinenpositionen.",
        STYLES["body"],
    )
    ref_table = Table([[q_img, q_notes]], colWidths=[190 * mm, 76 * mm], hAlign="CENTER")
    ref_table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.8, BORDER), ("BACKGROUND", (1, 0), (1, 0), SAND), ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm), ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm), ("TOPPADDING", (0, 0), (-1, -1), 3 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 3 * mm)]))
    story += [ref_table, PageBreak()]

    # Robot reference
    story += title("Bild 3: Spiel-Lesbarkeit und Retro-Energie", "Game of Robot 3")
    r_img = fit_image(IMAGES["robot3"], 175 * mm, 112 * mm)
    r_notes = Paragraph(
        "<b>Übernehmen:</b><br/>"
        "• starke Trennung von Wasser, Boden und Wald<br/>"
        "• organische Küsten- und Waldkanten<br/>"
        "• klar verbundene Wege<br/>"
        "• kräftige Akzentfarben<br/>"
        "• sofort erkennbare Spielobjekte<br/>"
        "• kompakte, rastertaugliche Formen<br/><br/>"
        "<b>Modernisieren:</b><br/>"
        "Materialtiefe, Licht, Schatten, Spritevarianten und Kantenbehandlung.",
        STYLES["body"],
    )
    story += [Table([[r_img, r_notes]], colWidths=[183 * mm, 83 * mm], hAlign="CENTER", style=[("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOX", (0, 0), (-1, -1), 0.8, BORDER), ("BACKGROUND", (1, 0), (1, 0), colors.HexColor("#EAF2F1")), ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm), ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm), ("TOPPADDING", (0, 0), (-1, -1), 3 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 3 * mm)]), PageBreak()]

    # Master prompt
    story += title("Gemeinsamer Präzisionsblock", "Schritt 2 · Vor jeden Stilprompt setzen")
    story += [Paragraph("Dieser Block sperrt Kamera, Raumgeometrie, Objektpositionen und leere Flächen. Anschließend genau einen Stilprompt ergänzen.", STYLES["body"]), Spacer(1, 3 * mm), prompt_box(common, GOLD, font_size=7.2, leading=8.8), PageBreak()]

    # Art styles
    image_by_style = {"1": "quality", "2": "robot3", "3": "layout", "4": "quality", "5": "quality"}
    accent_by_style = {
        "1": colors.HexColor("#D6A84B"),
        "2": colors.HexColor("#D95C45"),
        "3": colors.HexColor("#578CA7"),
        "4": colors.HexColor("#30A89D"),
        "5": colors.HexColor("#3F7357"),
    }
    for number, heading, prompt in art_styles:
        story += title(heading, f"Stil {number} · Mit dem Präzisionsblock kombinieren")
        thumb = fit_image(IMAGES[image_by_style[number]], 72 * mm, 39 * mm)
        note_text = {
            "1": "<b>Empfohlener erster Versuch.</b><br/>Am nächsten an der hochwertigen Inselreferenz.",
            "2": "Kräftige, handgepixelte Neuinterpretation mit Robot-3-Lesbarkeit.",
            "3": "Modernes 3D als vorgerenderte, performante 2D-Atlasgrafik.",
            "4": "Putz, Korallenstein, Terrakotta und tropische Farben – ohne neue Architektur.",
            "5": "Wilder und geheimnisvoller, aber weiterhin hell und spielerisch lesbar.",
        }[number]
        intro = Table([[thumb, Paragraph(note_text, STYLES["body"])]], colWidths=[78 * mm, 188 * mm])
        intro.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("BOX", (0, 0), (-1, -1), 0.8, BORDER), ("BACKGROUND", (1, 0), (1, 0), colors.white), ("LEFTPADDING", (0, 0), (-1, -1), 3 * mm), ("RIGHTPADDING", (0, 0), (-1, -1), 3 * mm), ("TOPPADDING", (0, 0), (-1, -1), 2.5 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5 * mm)]))
        story += [intro, Spacer(1, 3 * mm), prompt_box(prompt, accent_by_style[number], font_size=7.7, leading=9.5), PageBreak()]

    # Corrections
    story += title("Korrekturprompts", "Wenn ChatGPT vom Auftrag abweicht")
    story += [Paragraph("Nur den passenden Korrekturblock als nächste Nachricht senden. Nicht gleichzeitig mehrere Probleme vermischen.", STYLES["body"]), Spacer(1, 3 * mm)]
    for index, (heading, prompt) in enumerate(corrections):
        block = KeepTogether([
            Paragraph(heading, STYLES["h2"]),
            prompt_box(prompt, colors.HexColor("#B85C5C"), font_size=7.5, leading=9.2),
            Spacer(1, 3 * mm),
        ])
        story.append(block)
        if index == 1:
            story.append(PageBreak())
            story += title("Weitere Korrekturprompts", "Dekoration, Kamera und echte Stilunterschiede")

    story.append(PageBreak())

    # Final workflow
    story += title("Empfohlener Ablauf", "Kompakt und zuverlässig")
    steps = [
        ("1", "Neuen Chat öffnen", "Für jede Stilrichtung einen frischen Chat verwenden, damit keine vorherige Variante die Geometrie verfälscht."),
        ("2", "Bilder in Rollen hochladen", "Bild 1 = Layout, Bild 2 = Qualität, Bild 3 = Lesbarkeit, Bild 4 optional = Tobor-Maßstab."),
        ("3", "Präzisionsblock senden", "Den vollständigen gemeinsamen Block plus genau einen Stilprompt in derselben Nachricht senden."),
        ("4", "Nur ein Bild erzeugen", "Keine Collage. Vollständiger breiter Raum, unveränderte Kamera, unverändertes HUD."),
        ("5", "Geometrie zuerst prüfen", "Küste, Waldgrenzen, Wege, Brücke, Felsen, Mauern, Türen und Props mit Bild 1 vergleichen."),
        ("6", "Gezielt korrigieren", "Bei Abweichungen genau einen passenden Korrekturprompt verwenden; nicht allgemein „mach schöner“ schreiben."),
    ]
    rows = []
    for number, head, body in steps:
        badge = Paragraph(f"<font color='#FFFFFF'><b>{number}</b></font>", ParagraphStyle("badge", parent=STYLES["body"], alignment=TA_CENTER))
        rows.append([badge, Paragraph(f"<b>{head}</b><br/>{body}", STYLES["body"])])
    workflow = Table(rows, colWidths=[13 * mm, 252 * mm], rowHeights=[20 * mm] * len(rows))
    workflow.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, -1), TEAL), ("BACKGROUND", (1, 0), (1, -1), PALE), ("GRID", (0, 0), (-1, -1), 0.6, BORDER), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("LEFTPADDING", (1, 0), (1, -1), 4 * mm), ("RIGHTPADDING", (1, 0), (1, -1), 4 * mm)]))
    story += [workflow, Spacer(1, 4 * mm), Table([[Paragraph("<b>Realitätscheck:</b> " + rich(reality.replace("**", "")), STYLES["body"])]], colWidths=[265 * mm], style=[("BACKGROUND", (0, 0), (-1, -1), SAND), ("BOX", (0, 0), (-1, -1), 0.8, GOLD), ("LEFTPADDING", (0, 0), (-1, -1), 4 * mm), ("RIGHTPADDING", (0, 0), (-1, -1), 4 * mm), ("TOPPADDING", (0, 0), (-1, -1), 3 * mm), ("BOTTOMPADDING", (0, 0), (-1, -1), 3 * mm)])]

    doc.build(story)
    reader = PdfReader(str(OUTPUT))
    if len(reader.pages) < 10:
        raise RuntimeError(f"Unexpected page count: {len(reader.pages)}")
    print(f"created {OUTPUT} ({len(reader.pages)} pages)")


if __name__ == "__main__":
    build_pdf()
