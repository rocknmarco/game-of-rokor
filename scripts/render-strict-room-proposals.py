#!/usr/bin/env python
"""Render five strict rooms.json-driven visual proposals.

Every non-background sprite comes from one object in mockup-room.json. Theme
patterns are clipped to that object's original Tobor sprite mask and tile.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFont, ImageOps

LOGICAL_TILE = (16, 12)
DRAW_TILE = (32, 24)
ART_TILE = (64, 48)
ROOM_SIZE = (40, 28)
STATUS_HEIGHT = 24
CANVAS_SIZE = (1280, 696)

THEMES = {
    "hellenic": {
        "title": "Hellenische Ägäis",
        "ground": (244, 229, 181),
        "water": ("#075b83", "#22a9b9", "#b8f4df"),
        "wood": ("#173d2a", "#4f7d3d", "#b0bd66"),
        "wall": ("#77786f", "#d5d3c3", "#fff8e5"),
        "sandwall": ("#8d8067", "#ddcca8", "#fff0c7"),
        "mountain": ("#625f58", "#c9c5b8", "#fff6dd"),
        "path": ("#8d8778", "#d4cdbb", "#f8f0db"),
        "roof": ("#284e68", "#4f8cab", "#d8ebdf"),
        "accent": "#2d7398",
    },
    "roman": {
        "title": "Römische Provinzinsel",
        "ground": (220, 196, 145),
        "water": ("#174f62", "#3f9c9b", "#b8ded0"),
        "wood": ("#172f25", "#385a35", "#8d9b50"),
        "wall": ("#5b3027", "#9f583f", "#d99263"),
        "sandwall": ("#6b5440", "#ae8964", "#dfbd8c"),
        "mountain": ("#5d5143", "#a8906d", "#ddc69d"),
        "path": ("#4e3d34", "#9d7b64", "#dec1a1"),
        "roof": ("#572b24", "#a64e35", "#e18b52"),
        "accent": "#efc169",
    },
    "colonial": {
        "title": "Koloniales Südamerika",
        "ground": (235, 205, 145),
        "water": ("#075f68", "#23b2ac", "#b7f1da"),
        "wood": ("#0f3e2b", "#168057", "#84c45b"),
        "wall": ("#776f61", "#ded8c6", "#fffaf0"),
        "sandwall": ("#876c50", "#d2ad7b", "#f8ddb0"),
        "mountain": ("#675544", "#b8946e", "#e5c796"),
        "path": ("#69594c", "#a99078", "#d4c0a5"),
        "roof": ("#623026", "#b65237", "#ed8a53"),
        "accent": "#16828a",
    },
    "moorish": {
        "title": "Maurisches Andalusien",
        "ground": (225, 190, 123),
        "water": ("#0d5367", "#248f9e", "#9bd9ce"),
        "wood": ("#193c2c", "#4d713f", "#a5a952"),
        "wall": ("#6a482e", "#b47a48", "#e7bd75"),
        "sandwall": ("#705038", "#bd8958", "#e9c282"),
        "mountain": ("#5d4a37", "#a68861", "#d6bd8c"),
        "path": ("#184f5d", "#258b94", "#e2cd80"),
        "roof": ("#123f42", "#257c73", "#8ac0a2"),
        "accent": "#1b7f91",
    },
    "mesoamerican": {
        "title": "Mesoamerikanische Dschungelruine",
        "ground": (197, 178, 119),
        "water": ("#073f49", "#167b78", "#7ec4a8"),
        "wood": ("#082f22", "#13633e", "#58a24c"),
        "wall": ("#3f4935", "#72805a", "#b8b67d"),
        "sandwall": ("#4d5338", "#81845a", "#c8bd7d"),
        "mountain": ("#394235", "#687156", "#a5a47a"),
        "path": ("#3f493b", "#74755a", "#b0aa79"),
        "roof": ("#354436", "#627255", "#9ca16f"),
        "accent": "#16877d",
    },
}

EXACT = {
    "OBJ_START_POSITION": (16, 0),
    "OBJ_BRIDGE": (176, 156),
    "OBJ_ROBOT": (0, 120),
    "OBJ_ISOLATOR": (240, 0),
    "OBJ_WATER_PLANT": (144, 72),
    "OBJ_WALL": (160, 0),
    "OBJ_WALL_NE": (176, 0),
    "OBJ_WALL_SW": (192, 0),
    "OBJ_WALL_SE": (208, 0),
    "OBJ_WALL_NW": (224, 0),
    "OBJ_BANK": (48, 12),
    "OBJ_GOLD": (96, 12),
    "OBJ_NOTICE": (208, 12),
    "OBJ_TREE": (80, 24),
    "OBJ_MOUNTAIN_PATH": (160, 264),
    "OBJ_LAMP": (144, 132),
    "OBJ_STAIRS_UP": (224, 108),
    "OBJ_STAIRS_DOWN": (240, 108),
    "OBJ_GRATE": (240, 84),
    "OBJ_WATER_SHALLOW": (0, 72),
    "OBJ_WATER_DEEP": (16, 72),
    "OBJ_WATER_NW": (80, 72),
    "OBJ_WATER_SW": (96, 72),
    "OBJ_WATER_NE": (112, 72),
    "OBJ_WATER_SE": (128, 72),
    "OBJ_WOOD_PATH": (112, 252),
    "OBJ_PATH": (224, 120),
    "OBJ_SAND_WALL": (32, 120),
    "OBJ_SAND_WALL_NE": (48, 120),
    "OBJ_SAND_WALL_SW": (64, 120),
    "OBJ_SAND_WALL_SE": (80, 120),
    "OBJ_SAND_WALL_NW": (96, 120),
}

ROOF_0_8 = [
    (0, 132), (0, 144), (16, 132), (16, 144), (32, 132),
    (32, 144), (48, 144), (64, 144), (80, 144),
]


def number_after(value: str, marker: str) -> int:
    return int(value[len(marker):])


def number_after_hash(value: str) -> int:
    return int(value.split("#", 1)[1])


def source_for(object_id: str) -> tuple[int, int]:
    if object_id in EXACT:
        return EXACT[object_id]
    if object_id.startswith("OBJ_DOOR#"):
        return number_after_hash(object_id) * 16, 36
    if object_id.startswith("OBJ_KEY#"):
        return number_after_hash(object_id) * 16, 48
    if object_id.startswith("OBJ_ROOF_"):
        index = number_after(object_id, "OBJ_ROOF_")
        if index <= 8:
            return ROOF_0_8[index]
        roof_index = index - 9
        return 208 + (roof_index % 3) * 16, 324 + (roof_index // 3) * 12
    if object_id.startswith("OBJ_SAND#"):
        return number_after_hash(object_id) * 16, 24
    if object_id.startswith("OBJ_SAND_DECO_"):
        return 208 + number_after(object_id, "OBJ_SAND_DECO_") * 16, 132
    if object_id.startswith("OBJ_SAND_PLANT_"):
        return number_after(object_id, "OBJ_SAND_PLANT_") * 16, 168
    if object_id.startswith("OBJ_WOOD_"):
        return number_after(object_id, "OBJ_WOOD_") * 16, 252
    if object_id.startswith("OBJ_MOUNTAIN_"):
        index = number_after(object_id, "OBJ_MOUNTAIN_")
        if index < 4:
            return 176 + index * 16, 264
        if index < 12:
            return 128 + (index - 4) * 16, 288
        return 128 + (index - 12) * 16, 300
    raise ValueError(f"No source tile mapping for {object_id}")


def family_for(object_id: str) -> str:
    if object_id.startswith("OBJ_WATER_"):
        return "water"
    if object_id in {"OBJ_PATH", "OBJ_WOOD_PATH", "OBJ_MOUNTAIN_PATH", "OBJ_BRIDGE"}:
        return "path"
    if object_id.startswith("OBJ_WOOD_") or object_id in {"OBJ_TREE", "OBJ_WATER_PLANT"}:
        return "wood"
    if object_id.startswith("OBJ_WALL"):
        return "wall"
    if object_id.startswith("OBJ_SAND_WALL"):
        return "sandwall"
    if object_id.startswith("OBJ_MOUNTAIN_"):
        return "mountain"
    if object_id.startswith("OBJ_ROOF_"):
        return "roof"
    if object_id.startswith("OBJ_SAND#") or object_id.startswith("OBJ_SAND_DECO_"):
        return "path"
    if object_id.startswith("OBJ_SAND_PLANT_"):
        return "wood"
    return "prop"


def layer_for(object_id: str) -> int:
    if object_id.startswith("OBJ_ROOF_"):
        return 30
    if object_id == "OBJ_BRIDGE":
        return 20
    if (
        object_id.startswith((
            "OBJ_WALL", "OBJ_SAND_WALL", "OBJ_MOUNTAIN_", "OBJ_SAND#",
            "OBJ_SAND_DECO_", "OBJ_WATER_", "OBJ_WOOD_",
        ))
        or object_id in {"OBJ_PATH", "OBJ_MOUNTAIN_PATH"}
    ):
        return 0
    if object_id in {"OBJ_ROBOT"}:
        return 11
    return 10


def themed_sprite(atlas: Image.Image, object_id: str, theme_name: str) -> Image.Image:
    sx, sy = source_for(object_id)
    source = atlas.crop((sx, sy, sx + 16, sy + 12)).convert("RGBA")
    source = source.resize(ART_TILE, Image.Resampling.NEAREST)
    alpha = source.getchannel("A")
    family = family_for(object_id)
    theme = THEMES[theme_name]

    if family == "prop":
        result = ImageEnhance.Color(source).enhance(0.92)
        result = ImageEnhance.Contrast(result).enhance(1.08)
    else:
        dark, mid, light = theme[family]
        gray = ImageOps.grayscale(source)
        result = ImageOps.colorize(gray, dark, light, mid=mid, midpoint=120).convert("RGBA")
        result.putalpha(alpha)

    overlay = Image.new("RGBA", ART_TILE, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    accent = theme["accent"]

    if family in {"wall", "sandwall"}:
        if theme_name == "hellenic":
            draw.rectangle((0, 7, 64, 12), fill=accent)
            for x in range(0, 64, 12):
                draw.line((x, 8, x + 6, 8, x + 6, 11, x + 12, 11), fill="#f6eac7", width=2)
        elif theme_name == "roman":
            for y in range(8, 48, 12):
                draw.line((0, y, 64, y), fill="#e8b07a", width=2)
            for y in range(8, 48, 12):
                offset = 8 if (y // 12) % 2 else 0
                for x in range(offset, 64, 16):
                    draw.line((x, y - 10, x, y), fill="#6d392d", width=2)
        elif theme_name == "colonial":
            draw.rectangle((0, 0, 64, 8), fill="#bb5438")
            draw.rectangle((5, 23, 15, 35), fill=accent)
            draw.rectangle((39, 23, 49, 35), fill=accent)
        elif theme_name == "moorish":
            draw.rectangle((0, 5, 64, 13), fill=accent)
            for x in range(4, 64, 12):
                draw.polygon(((x, 6), (x + 4, 9), (x, 12), (x - 4, 9)), fill="#f0d581")
        else:
            for y in range(9, 48, 14):
                draw.line((0, y, 64, y), fill="#3b513a", width=2)
            draw.polygon(((32, 8), (39, 14), (32, 20), (25, 14)), fill=accent)

    if family == "path":
        if theme_name == "hellenic":
            draw.line((31, 0, 31, 48), fill="#807c70", width=2)
            draw.line((0, 23, 64, 23), fill="#807c70", width=2)
        elif theme_name == "roman":
            for y in range(4, 48, 8):
                for x in range(4 + (y % 16), 64, 12):
                    draw.rectangle((x, y, x + 5, y + 4), fill="#e0bd83")
        elif theme_name == "colonial":
            for y in range(5, 48, 10):
                for x in range(3 + (y % 9), 64, 13):
                    draw.ellipse((x, y, x + 8, y + 5), outline="#69594c", width=1)
        elif theme_name == "moorish":
            for x in range(0, 64, 16):
                draw.polygon(((x + 8, 2), (x + 15, 12), (x + 8, 22), (x + 1, 12)), outline="#eadb92", width=2)
                draw.polygon(((x + 8, 25), (x + 15, 35), (x + 8, 45), (x + 1, 35)), outline="#eadb92", width=2)
        else:
            draw.line((0, 16, 64, 16), fill="#46523e", width=2)
            draw.line((0, 34, 64, 34), fill="#46523e", width=2)
            for x in range(12, 64, 20):
                draw.line((x, 0, x, 48), fill="#46523e", width=2)

    if family == "water":
        for y, shift in ((10, 0), (27, 9), (42, 3)):
            for x in range(-8 + shift, 64, 20):
                draw.arc((x, y - 4, x + 15, y + 5), 190, 345, fill="#d9fff0", width=2)

    if family == "wood":
        leaf = theme["wood"][2]
        for y in range(5, 48, 11):
            for x in range(4 + (y % 7), 64, 13):
                draw.ellipse((x, y, x + 5, y + 4), fill=leaf)

    if family == "mountain":
        for x, y in ((8, 9), (27, 5), (46, 14), (16, 31), (39, 36)):
            draw.line((x, y, x + 8, y + 7, x + 3, y + 13), fill=theme["mountain"][0], width=2)

    if family == "roof":
        if theme_name in {"roman", "colonial"}:
            for y in range(4, 48, 10):
                for x in range(-4 + (y % 8), 64, 12):
                    draw.arc((x, y, x + 12, y + 8), 180, 360, fill=theme["roof"][2], width=2)
        elif theme_name == "hellenic":
            for x in range(0, 64, 12):
                draw.line((x, 0, x, 48), fill="#d9ede2", width=2)
        elif theme_name == "moorish":
            for x in range(4, 64, 12):
                draw.polygon(((x, 4), (x + 5, 10), (x, 16), (x - 5, 10)), outline="#9bd1ad")
        else:
            for y in range(8, 48, 12):
                draw.line((0, y, 64, y), fill="#344738", width=2)

    if overlay.getbbox():
        overlay_alpha = ImageChops.multiply(overlay.getchannel("A"), alpha)
        overlay.putalpha(overlay_alpha)
        result = Image.alpha_composite(result, overlay)

    return result.resize(DRAW_TILE, Image.Resampling.LANCZOS)


def draw_status(canvas: Image.Image, theme_name: str) -> None:
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, CANVAS_SIZE[0], STATUS_HEIGHT), fill="#fffdf2")
    draw.rectangle((0, 0, 250, STATUS_HEIGHT), fill=THEMES[theme_name]["wall"][1])
    draw.rectangle((1030, 0, 1280, STATUS_HEIGHT), fill=THEMES[theme_name]["wall"][1])
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\courbd.ttf", 19)
    except OSError:
        font = ImageFont.load_default()
    title = THEMES[theme_name]["title"]
    draw.text((330, 2), f"{title}   Punkte 00000000   Leben 3", fill="#171714", font=font)


def draw_ground(canvas: Image.Image, theme_name: str) -> None:
    draw = ImageDraw.Draw(canvas)
    ground = THEMES[theme_name]["ground"]
    draw.rectangle((0, STATUS_HEIGHT, 1280, 696), fill=ground)
    # Renderer-base texture only: tonal grain, never plants/rocks/paths.
    darker = tuple(max(0, value - 7) for value in ground)
    lighter = tuple(min(255, value + 8) for value in ground)
    for gy in range(28):
        for gx in range(40):
            x = gx * 32
            y = STATUS_HEIGHT + gy * 24
            if (gx * 17 + gy * 31) % 5 == 0:
                draw.point((x + 7, y + 8), fill=darker)
            if (gx * 11 + gy * 13) % 7 == 0:
                draw.point((x + 22, y + 15), fill=lighter)


def render_theme(atlas: Image.Image, room: dict, theme_name: str) -> Image.Image:
    canvas = Image.new("RGB", CANVAS_SIZE, THEMES[theme_name]["ground"])
    draw_ground(canvas, theme_name)
    draw_status(canvas, theme_name)
    objects = list(enumerate(room["data"]))
    objects.sort(key=lambda item: (layer_for(item[1]["id"]), item[0]))

    cache: dict[tuple[str, str], Image.Image] = {}
    for _, obj in objects:
        object_id = obj["id"]
        key = (theme_name, object_id)
        if key not in cache:
            cache[key] = themed_sprite(atlas, object_id, theme_name)
        sprite = cache[key]
        x = int(obj["x"]) * 32
        y = STATUS_HEIGHT + int(obj["y"]) * 24
        canvas.paste(sprite, (x, y), sprite)
    return canvas


def source_map(room: dict) -> Image.Image:
    colors = {
        "water": "#167f9a", "wood": "#397348", "wall": "#b05d43",
        "sandwall": "#d3a65c", "mountain": "#787878", "path": "#d8c693",
        "roof": "#7b4d9f", "prop": "#e2c348",
    }
    image = Image.new("RGB", CANVAS_SIZE, "#f0dfb3")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1280, 24), fill="#fffdf2")
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 18)
        small = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 10)
    except OSError:
        font = small = ImageFont.load_default()
    draw.text((16, 2), "PROVENIENZ: jede farbige Zelle stammt aus mockup-room.json", fill="#111", font=font)
    for index, obj in enumerate(room["data"]):
        family = family_for(obj["id"])
        x = obj["x"] * 32
        y = STATUS_HEIGHT + obj["y"] * 24
        draw.rectangle((x, y, x + 31, y + 23), fill=colors[family], outline="#202020")
        if index % 17 == 0:
            draw.text((x + 2, y + 5), str(index), fill="#ffffff", font=small)
    for gx in range(41):
        draw.line((gx * 32, STATUS_HEIGHT, gx * 32, 696), fill="#000000", width=1)
    for gy in range(29):
        draw.line((0, STATUS_HEIGHT + gy * 24, 1280, STATUS_HEIGHT + gy * 24), fill="#000000", width=1)
    return image


def comparison(images: dict[str, Image.Image], object_count: int, output: Path) -> None:
    board = Image.new("RGB", (1900, 1410), "#13231f")
    draw = ImageDraw.Draw(board)
    try:
        title_font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 38)
        card_font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 25)
        text_font = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 17)
    except OSError:
        title_font = card_font = text_font = ImageFont.load_default()
    draw.text((45, 30), "5 streng rooms.json-basierte Grafikrichtungen", fill="#fff0c9", font=title_font)
    draw.text((45, 82), f"Identische {object_count} Objekte · identische x/y-Positionen · keine freie Dekoration", fill="#bcd0c5", font=text_font)
    positions = [(40, 125), (650, 125), (1250, 125), (345, 770), (955, 770)]
    for (theme_name, image), (x, y) in zip(images.items(), positions):
        draw.rounded_rectangle((x, y, x + 570, y + 575), radius=17, fill="#22352f", outline="#537667", width=2)
        thumb = image.resize((546, 380), Image.Resampling.LANCZOS)
        board.paste(thumb, (x + 12, y + 12))
        draw.text((x + 18, y + 420), THEMES[theme_name]["title"], fill="#ffd477", font=card_font)
        draw.text((x + 18, y + 465), "Nur Atlasmaterial und Muster wechseln.", fill="#e5eee8", font=text_font)
        draw.text((x + 18, y + 495), "Raumgeometrie und Objektliste bleiben gleich.", fill="#e5eee8", font=text_font)
    board.save(output, optimize=True)


def main(argv: Iterable[str]) -> int:
    args = list(argv)
    if args and args[0] == "--family":
        print(json.dumps([family_for(object_id) for object_id in args[1:]]))
        return 0
    if len(args) != 2:
        print("usage: render-strict-room-proposals.py <fixture.json> <output-dir>", file=sys.stderr)
        return 2
    fixture_path = Path(args[0])
    output_dir = Path(args[1])
    project_root = Path(__file__).resolve().parent.parent
    atlas = Image.open(project_root / "public/games/insel-der-ruinen/tileset-original.png").convert("RGBA")
    fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
    room = fixture["room"]
    output_dir.mkdir(parents=True, exist_ok=True)

    rendered: dict[str, Image.Image] = {}
    for theme_name in THEMES:
        image = render_theme(atlas, room, theme_name)
        image.save(output_dir / f"{theme_name}.png", optimize=True)
        rendered[theme_name] = image
        print(f"rendered {theme_name}.png")

    comparison(rendered, len(room["data"]), output_dir / "00-vergleich-strict.png")
    source_map(room).save(output_dir / "provenance-grid.png", optimize=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
