from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).parent
DOCS = ROOT / "docs"
DIAGRAMS = ROOT / "diagrams"
DIAGRAMS.mkdir(exist_ok=True)


SEQUENCE_FILES = [
    "sequence-01-add-book",
    "sequence-02-edit-book",
    "sequence-03-delete-book",
    "sequence-04-view-catalog",
    "sequence-05-search-book",
    "sequence-06-view-book-card",
    "sequence-07-reserve-book",
    "sequence-08-issue-book",
    "sequence-09-return-book",
]

STATE_FILES = [
    "state-01-add-book",
    "state-02-edit-book",
    "state-03-delete-book",
    "state-04-view-catalog",
    "state-05-search-book",
    "state-06-view-book-card",
    "state-07-reserve-book",
    "state-08-issue-book",
    "state-09-return-book",
]


def write_xml(root: ET.Element, output: Path) -> None:
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(output, encoding="utf-8", xml_declaration=True)


def make_single_page(source: Path, page_index: int) -> tuple[ET.Element, ET.Element]:
    source_root = ET.parse(source).getroot()
    page = deepcopy(source_root.findall("diagram")[page_index])
    output_root = ET.Element(
        "mxfile",
        {"host": "app.diagrams.net", "agent": "Codex", "version": "32.4.1"},
    )
    output_root.append(page)
    return output_root, page


def add_subtitle(page: ET.Element, text: str) -> None:
    graph = page.find("mxGraphModel")
    root = graph.find("root")
    subtitle = ET.Element(
        "mxCell",
        {
            "id": "subtitle",
            "parent": "1",
            "vertex": "1",
            "value": text,
            "style": (
                "text;html=1;strokeColor=none;fillColor=none;align=left;"
                "verticalAlign=top;whiteSpace=nowrap;fontFamily=Arial;"
                "fontSize=12;fontColor=#475569;"
            ),
        },
    )
    ET.SubElement(
        subtitle,
        "mxGeometry",
        {"x": "30", "y": "58", "width": "1300", "height": "20", "as": "geometry"},
    )
    root.insert(2, subtitle)


def update_sequence_participants(page: ET.Element) -> None:
    labels = {
        "participant-1": "CatalogWindow",
        "participant-2": "CatalogViewModel",
        "participant-3": "BookCatalogService",
        "participant-4": "BookRepository",
        "participant-5": "Database",
    }
    for cell in page.iter("mxCell"):
        cell_id = cell.get("id")
        if cell_id in labels:
            cell.set("value", labels[cell_id])
        style = cell.get("style", "")
        if cell_id and cell_id.startswith("participant-"):
            cell.set("style", style + "fontFamily=Arial;")


def add_relation(
    root: ET.Element,
    relation_id: str,
    source: str,
    target: str,
    label: str,
    ports: tuple[float, float, float, float],
    waypoints: tuple[tuple[int, int], ...] = (),
    start_arrow: str = "none",
    start_fill: int | None = None,
) -> None:
    relation = next(
        (cell for cell in root.iter("mxCell") if cell.get("id") == relation_id),
        None,
    )
    if relation is None:
        relation = ET.SubElement(root, "mxCell")

    relation.attrib.update(
        {
            "id": relation_id,
            "parent": "1",
            "edge": "1",
            "source": source,
            "target": target,
            "value": label,
            "style": (
                "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;"
                f"jettySize=auto;html=1;endArrow=none;startArrow={start_arrow};"
                "strokeColor=#52657D;fontFamily=Arial;fontSize=12;"
                "labelBackgroundColor=#FFFFFF;"
                f"exitX={ports[0]};exitY={ports[1]};"
                f"entryX={ports[2]};entryY={ports[3]};"
                + (f"startFill={start_fill};" if start_fill is not None else "")
            ),
        }
    )
    geometry = relation.find("mxGeometry")
    if geometry is not None:
        relation.remove(geometry)
    geometry = ET.SubElement(relation, "mxGeometry", {"relative": "1", "as": "geometry"})
    if waypoints:
        points = ET.SubElement(geometry, "Array", {"as": "points"})
        for x, y in waypoints:
            ET.SubElement(points, "mxPoint", {"x": str(x), "y": str(y)})


def build_class_diagram() -> None:
    source_root = ET.parse(DOCS / "class-diagram.drawio").getroot()
    page = deepcopy(source_root.find("diagram"))
    graph = page.find("mxGraphModel")
    root = graph.find("root")
    relations = [
        ("rel-role-user", "role", "user", "1 — 0..*", (1, 0.5, 0, 0.5), ()),
        # A Book owns its physical copies. A filled diamond is a UML composition.
        ("rel-book-copy", "book", "copy", "1 — 0..*", (1, 0.5, 0, 0.5), (), "diamond", 1),
        # Reservations and loans can be represented independently, so their
        # connection to the user is a shared aggregation with an open diamond.
        ("rel-user-reservation", "user", "reservation", "1 — 0..*", (0.5, 1, 0.5, 0), (), "diamond", 0),
        (
            "rel-book-reservation",
            "book",
            "reservation",
            "1 — 0..*",
            (0.3, 1, 1, 0),
            ((925, 400), (780, 400)),
        ),
        (
            "rel-user-loan",
            "user",
            "loan",
            "1 — 0..*",
            (1, 0.5, 0, 1),
            ((810, 232), (810, 710), (900, 710)),
            "diamond",
            0,
        ),
        (
            "rel-copy-loan",
            "copy",
            "loan",
            "1 — 0..*",
            (0, 1, 1, 0.5),
            ((1250, 380), (1300, 380), (1300, 562)),
        ),
    ]
    for relation in relations:
        add_relation(root, *relation)

    output_root = ET.Element(
        "mxfile",
        {"host": "app.diagrams.net", "agent": "Codex", "version": "32.4.1"},
    )
    output_root.append(page)
    write_xml(output_root, DOCS / "class-diagram.drawio")
    write_xml(output_root, DIAGRAMS / "class-diagram-library.drawio")


def build_sequence_diagrams() -> None:
    source = DOCS / "sequence-diagrams.drawio"
    pages = ET.parse(source).getroot().findall("diagram")
    for index, filename in enumerate(SEQUENCE_FILES):
        output_root, page = make_single_page(source, index)
        scenario = page.get("name", "").split(" ", 1)[-1]
        add_subtitle(
            page,
            f"Предварительная проектная модель. Сценарий «{scenario}» для WPF-приложения «Библиотечный каталог».",
        )
        update_sequence_participants(page)
        page.set("name", scenario)
        write_xml(output_root, DIAGRAMS / f"{filename}.drawio")


def build_state_diagrams() -> None:
    source = DOCS / "state-diagrams.drawio"
    pages = ET.parse(source).getroot().findall("diagram")
    for index, filename in enumerate(STATE_FILES):
        output_root, page = make_single_page(source, index)
        scenario = page.get("name", "").split(" ", 1)[-1]
        add_subtitle(
            page,
            f"Состояния и переходы объекта в сценарии «{scenario}».",
        )
        page.set("name", scenario)
        write_xml(output_root, DIAGRAMS / f"{filename}.drawio")


if __name__ == "__main__":
    build_class_diagram()
    build_sequence_diagrams()
    build_state_diagrams()
    print("Generated 1 class diagram, 9 sequence diagrams and 9 state diagrams in diagrams/.")
