from __future__ import annotations

from html import unescape
from pathlib import Path
import re
import xml.etree.ElementTree as ET

try:
    import cairosvg
except OSError:
    cairosvg = None
try:
    from PIL import Image
except ImportError:
    Image = None


ROOT = Path(__file__).parent
DOCS = ROOT / "docs"


def number(value: str | None, default: float = 0) -> float:
    try:
        return float(value or default)
    except ValueError:
        return default


def text_value(value: str | None) -> str:
    value = unescape(value or "")
    value = re.sub(r"<br\s*/?>", "\n", value, flags=re.I)
    value = re.sub(r"<hr\s*/?>", "\n", value, flags=re.I)
    value = re.sub(r"<[^>]+>", "", value)
    return value.strip()


def style_value(style: str, key: str, default: str = "") -> str:
    match = re.search(rf"(?:^|;){re.escape(key)}=([^;]+)", style)
    return match.group(1) if match else default


def geometry(cell: ET.Element) -> tuple[float, float, float, float]:
    geo = cell.find("mxGeometry")
    if geo is None:
        return 0, 0, 0, 0
    return (
        number(geo.get("x")),
        number(geo.get("y")),
        number(geo.get("width")),
        number(geo.get("height")),
    )


def esc(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def svg_text(x: float, y: float, value: str, size: float, bold: bool = False,
             anchor: str = "middle", color: str = "#111827") -> str:
    lines = value.splitlines() or [""]
    line_height = size * 1.25
    start_y = y - (len(lines) - 1) * line_height / 2
    weight = "font-weight=\"700\"" if bold else ""
    parts = []
    for index, line in enumerate(lines):
        parts.append(
            f'<text x="{x:.1f}" y="{start_y + index * line_height:.1f}" '
            f'font-family="Arial, sans-serif" font-size="{size:.1f}" {weight} '
            f'text-anchor="{anchor}" fill="{color}">{esc(line)}</text>'
        )
    return "".join(parts)


def edge_points(cell: ET.Element, boxes: dict[str, tuple[float, float, float, float]]) -> list[tuple[float, float]]:
    source = cell.get("source")
    target = cell.get("target")
    sx, sy, sw, sh = boxes.get(source or "", (0, 0, 0, 0))
    tx, ty, tw, th = boxes.get(target or "", (0, 0, 0, 0))
    points = [(sx + sw / 2, sy + sh / 2)]
    geo = cell.find("mxGeometry")
    if geo is not None:
        array = geo.find("Array")
        if array is not None:
            points.extend((number(p.get("x")), number(p.get("y"))) for p in array.findall("mxPoint"))
    points.append((tx + tw / 2, ty + th / 2))
    return points


def draw_page(page: ET.Element) -> str:
    model = page.find("mxGraphModel")
    width = number(model.get("pageWidth"), 1200)
    height = number(model.get("pageHeight"), 900)
    cells = list(model.find("root"))
    boxes = {cell.get("id"): geometry(cell) for cell in cells if cell.get("vertex") == "1"}
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height:.0f}" viewBox="0 0 {width:.0f} {height:.0f}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#52657D"/></marker></defs>',
    ]
    for cell in cells:
        if cell.get("edge") != "1":
            continue
        points = edge_points(cell, boxes)
        path = "M " + " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        dashed = " stroke-dasharray=\"6 6\"" if "dashed=1" in cell.get("style", "") else ""
        marker = " marker-end=\"url(#arrow)\"" if "endArrow=none" not in cell.get("style", "") else ""
        out.append(f'<polyline points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in points)}" fill="none" stroke="#52657D" stroke-width="2"{dashed}{marker}/>')
        label = text_value(cell.get("value"))
        if label:
            lx, ly = points[len(points) // 2]
            out.append(svg_text(lx, ly - 8, label, 14, anchor="middle", color="#111827"))
    for cell in cells:
        if cell.get("vertex") != "1":
            continue
        x, y, w, h = boxes.get(cell.get("id"), (0, 0, 0, 0))
        style = cell.get("style", "")
        label = text_value(cell.get("value"))
        if cell.get("id") in {"0", "1"}:
            continue
        if "rhombus" in style:
            points = f"{x + w / 2},{y} {x + w},{y + h / 2} {x + w / 2},{y + h} {x},{y + h / 2}"
            out.append(f'<polygon points="{points}" fill="#F6F8FB" stroke="#54657A" stroke-width="2"/>')
        elif "ellipse" in style:
            fill = style_value(style, "fillColor", "#F6F8FB")
            stroke = style_value(style, "strokeColor", "#54657A")
            stroke_width = style_value(style, "strokeWidth", "2")
            out.append(f'<ellipse cx="{x + w / 2}" cy="{y + h / 2}" rx="{w / 2}" ry="{h / 2}" fill="{fill}" stroke="{stroke}" stroke-width="{stroke_width}"/>')
        elif "shape=rect" in style and w <= 500 and h <= 20:
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#334155"/>')
        elif "shape=note" in style:
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#FFF9E8" stroke="#9DAABA" stroke-width="2"/>')
        elif "shape=umlActor" in style:
            out.append(f'<circle cx="{x + w / 2}" cy="{y + 24}" r="12" fill="#EAF0F7" stroke="#54657A" stroke-width="2"/><path d="M {x + w / 2} {y + 36} L {x + w / 2} {y + 76} M {x + 25} {y + 50} L {x + w - 25} {y + 50} M {x + w / 2} {y + 76} L {x + 30} {y + 100} M {x + w / 2} {y + 76} L {x + w - 30} {y + 100}" stroke="#54657A" stroke-width="2" fill="none"/>')
        else:
            fill = style_value(style, "fillColor", "#F6F8FB")
            stroke = style_value(style, "strokeColor", "#54657A")
            radius = "0" if "rounded=0" in style else "10"
            out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
        if label:
            font_size = 14 if cell.get("id") not in {"title", "subtitle", "legend", "note"} else (24 if cell.get("id") == "title" else 13)
            bold = cell.get("id") == "title" or "<b>" in (cell.get("value") or "")
            out.append(svg_text(x + w / 2, y + h / 2, label, font_size, bold=bold))
    out.append("</svg>")
    return "".join(out)


def render_file(source: Path, output_stem: Path, multipage_pdf: bool = False) -> None:
    root = ET.parse(source).getroot()
    images = []
    for index, page in enumerate(root.findall("diagram")):
        svg = draw_page(page)
        svg_path = output_stem.with_name(f"{output_stem.name}-{index + 1}.svg")
        svg_path.write_text(svg, encoding="utf-8")
        if cairosvg is not None and Image is not None:
            png = cairosvg.svg2png(bytestring=svg.encode("utf-8"), output_width=1600)
            image_path = output_stem.with_name(f"{output_stem.name}-{index + 1}.png")
            image_path.write_bytes(png)
            images.append(Image.open(image_path).convert("RGB"))
    if not images:
        return
    images[0].save(output_stem.with_suffix(".png"))
    pdf_path = output_stem.with_suffix(".pdf")
    if multipage_pdf and len(images) > 1:
        images[0].save(pdf_path, save_all=True, append_images=images[1:], resolution=120)
    else:
        images[0].save(pdf_path, resolution=120)
    for index in range(len(images)):
        images[index].close()


if __name__ == "__main__":
    render_file(DOCS / "state-diagrams.drawio", DOCS / "state-diagrams", multipage_pdf=True)
    render_file(DOCS / "er-diagram.drawio", DOCS / "er-diagram")
    render_file(DOCS / "deployment-diagram.drawio", DOCS / "deployment-diagram")
