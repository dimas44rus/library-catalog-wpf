from copy import deepcopy
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).parent
DOCS = ROOT / "docs"
DIAGRAMS = ROOT / "diagrams"
DOCS.mkdir(exist_ok=True)
DIAGRAMS.mkdir(exist_ok=True)


ACTIVITY_STYLE = (
    "rounded=1;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;"
    "fontSize=14;strokeColor=#54657A;fillColor=#F6F8FB;"
)
DECISION_STYLE = (
    "rhombus;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;"
    "fontSize=12;strokeColor=#54657A;fillColor=#F6F8FB;"
)
EDGE_STYLE = (
    "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;"
    "html=1;endArrow=block;endFill=1;strokeColor=#52657D;fontSize=12;"
    "labelBackgroundColor=#FFFFFF;"
)


STATE_SPECS = [
    {
        "id": "state-01",
        "name": "Добавление книги",
        "height": 980,
        "boxes": [
            ("login", "Вход в информационную систему", 390, 145, 240, 64),
            ("form", "Заполнение формы", 390, 265, 240, 64),
            ("check", "Проверка данных и ISBN", 380, 385, 260, 64),
            ("save", "Сохранение книги", 390, 655, 240, 64),
            ("error", "Показать ошибку", 700, 655, 240, 64),
        ],
        "decisions": [("valid", 471, 510, 78, 78)],
        "bars": [],
        "finals": [("final-success", 496, 800)],
        "edges": [
            ("initial", "login", ""),
            ("login", "form", ""),
            ("form", "check", "Сохранить"),
            ("check", "valid", ""),
            ("valid", "save", "[корректно]"),
            ("valid", "error", "[ошибка]", ((660, 549), (820, 549)), (1, 0.5, 0.5, 0)),
            ("error", "form", "Исправить", ((660, 687), (660, 297)), (0, 0.5, 1, 0.5)),
            ("save", "final-success", "Успех"),
        ],
    },
    {
        "id": "state-02",
        "name": "Редактирование книги",
        "height": 1060,
        "boxes": [
            ("login", "Вход в информационную систему", 390, 135, 240, 64),
            ("selected", "Выбор книги", 390, 250, 240, 64),
            ("editing", "Редактирование данных", 390, 365, 240, 64),
            ("check", "Проверка изменений", 390, 480, 240, 64),
            ("saved", "Сохранение изменений", 390, 755, 240, 64),
            ("error", "Показать ошибку", 700, 755, 240, 64),
        ],
        "decisions": [("valid", 471, 605, 78, 78)],
        "bars": [],
        "finals": [("final-success", 496, 900)],
        "edges": [
            ("initial", "login", ""),
            ("login", "selected", ""),
            ("selected", "editing", "Изменить"),
            ("editing", "check", "Сохранить"),
            ("check", "valid", ""),
            ("valid", "saved", "[корректно]"),
            ("valid", "error", "[ошибка]", ((660, 644), (820, 644)), (1, 0.5, 0.5, 0)),
            ("error", "editing", "Исправить", ((660, 787), (660, 397)), (0, 0.5, 1, 0.5)),
            ("saved", "final-success", "Успех"),
        ],
    },
    {
        "id": "state-03",
        "name": "Удаление книги",
        "height": 1190,
        "boxes": [
            ("login", "Вход в информационную систему", 390, 135, 240, 64),
            ("selected", "Выбор книги", 390, 250, 240, 64),
            ("confirm", "Подтверждение удаления", 390, 365, 240, 64),
            ("deleting", "Удаление записи", 390, 640, 240, 64),
            ("updated", "Обновление каталога", 390, 900, 240, 64),
            ("cancel", "Закрыть окно", 50, 645, 250, 64),
            ("error", "Показать ошибку", 760, 900, 240, 64),
        ],
        "decisions": [("answer", 471, 500, 78, 78), ("deleted", 471, 755, 78, 78)],
        "bars": [],
        "finals": [("final-cancel", 163, 785), ("final-success", 496, 1050), ("final-error", 866, 1050)],
        "edges": [
            ("initial", "login", ""),
            ("login", "selected", ""),
            ("selected", "confirm", "Удалить"),
            ("confirm", "answer", ""),
            ("answer", "deleting", "[да]"),
            ("answer", "cancel", "[нет]", ((330, 539), (175, 539)), (0, 0.5, 0.5, 0)),
            ("cancel", "final-cancel", "Отмена"),
            ("deleting", "deleted", ""),
            ("deleted", "updated", "[да]"),
            ("deleted", "error", "[нет]", ((650, 794), (650, 932), (880, 932)), (1, 0.5, 0.5, 0)),
            ("updated", "final-success", "Готово"),
            ("error", "final-error", "Закрыть"),
        ],
    },
    {
        "id": "state-04",
        "name": "Просмотр каталога",
        "height": 1170,
        "boxes": [
            ("login", "Вход в информационную систему", 390, 135, 240, 64),
            ("open", "Открыть каталог", 390, 250, 240, 64),
            ("request", "Запросить данные", 390, 365, 240, 64),
            ("books", "Получить книги", 100, 620, 240, 64),
            ("availability", "Получить наличие", 660, 620, 240, 64),
            ("compose", "Сформировать список", 390, 835, 240, 64),
            ("shown", "Показать каталог", 390, 945, 240, 64),
        ],
        "decisions": [],
        "bars": [("fork", 285, 500, 450, 12), ("join", 285, 750, 450, 12)],
        "finals": [("final-success", 496, 1060)],
        "edges": [
            ("initial", "login", ""),
            ("login", "open", ""),
            ("open", "request", "Открыть"),
            ("request", "fork", ""),
            ("fork", "books", "", ((395, 512), (395, 575), (220, 575)), (0.25, 1, 0.5, 0)),
            ("fork", "availability", "", ((625, 512), (625, 575), (780, 575)), (0.75, 1, 0.5, 0)),
            ("books", "join", "", ((220, 684), (220, 720), (395, 720)), (0.5, 1, 0.25, 0)),
            ("availability", "join", "", ((780, 684), (780, 720), (625, 720)), (0.5, 1, 0.75, 0)),
            ("join", "compose", ""),
            ("compose", "shown", ""),
            ("shown", "final-success", "Готово"),
        ],
    },
    {
        "id": "state-05",
        "name": "Поиск книги",
        "height": 1040,
        "boxes": [
            ("criteria", "Ввод условий поиска", 390, 135, 240, 64),
            ("search", "Выполнение поиска", 390, 260, 240, 64),
            ("found", "Показать результаты", 700, 520, 230, 64),
            ("empty", "Показать пустой результат", 700, 675, 230, 64),
            ("error", "Показать ошибку", 700, 830, 230, 64),
        ],
        "decisions": [("result", 471, 385, 78, 78)],
        "bars": [],
        "finals": [("final-found", 804, 610), ("final-empty", 804, 765), ("final-error", 804, 920)],
        "edges": [
            ("initial", "criteria", ""),
            ("criteria", "search", "Запустить поиск"),
            ("search", "result", ""),
            ("result", "found", "[найдены]", ((640, 424), (640, 500), (815, 500)), (1, 0.5, 0.5, 0)),
            ("result", "empty", "[пусто]", ((510, 483), (510, 625), (960, 625), (960, 655), (815, 655)), (0.5, 1, 0.5, 0)),
            ("result", "error", "[ошибка]", ((570, 424), (1080, 424), (1080, 810), (815, 810)), (1, 0.5, 0.5, 0)),
            ("found", "final-found", "Готово"),
            ("empty", "final-empty", "Готово"),
            ("error", "final-error", "Закрыть"),
        ],
    },
    {
        "id": "state-06",
        "name": "Просмотр карточки книги",
        "height": 930,
        "boxes": [
            ("selected", "Выбор книги", 390, 135, 240, 64),
            ("request", "Запросить карточку", 390, 260, 240, 64),
            ("shown", "Показать карточку", 700, 520, 230, 64),
            ("missing", "Показать сообщение", 700, 700, 230, 64),
        ],
        "decisions": [("exists", 471, 385, 78, 78)],
        "bars": [],
        "finals": [("final-found", 804, 610), ("final-missing", 804, 790)],
        "edges": [
            ("initial", "selected", ""),
            ("selected", "request", "Открыть"),
            ("request", "exists", ""),
            ("exists", "shown", "[да]", ((640, 424), (640, 500), (815, 500)), (1, 0.5, 0.5, 0)),
            ("exists", "missing", "[нет]", ((570, 424), (1000, 424), (1000, 680), (815, 680)), (1, 0.5, 0.5, 0)),
            ("shown", "final-found", "Готово"),
            ("missing", "final-missing", "Завершить"),
        ],
    },
    {
        "id": "state-07",
        "name": "Бронирование книги",
        "height": 1100,
        "boxes": [
            ("selected", "Выбор книги", 390, 135, 240, 64),
            ("check", "Проверка наличия", 390, 260, 240, 64),
            ("create", "Создание бронирования", 700, 520, 250, 64),
            ("confirmed", "Показать подтверждение", 700, 635, 250, 64),
            ("unavailable", "Показать отказ", 700, 835, 250, 64),
        ],
        "decisions": [("available", 471, 385, 78, 78)],
        "bars": [],
        "finals": [("final-success", 806, 745), ("final-unavailable", 806, 945)],
        "edges": [
            ("initial", "selected", ""),
            ("selected", "check", "Забронировать"),
            ("check", "available", ""),
            ("available", "create", "[да]", ((640, 424), (640, 500), (825, 500)), (1, 0.5, 0.5, 0)),
            ("available", "unavailable", "[нет]", ((570, 424), (1030, 424), (1030, 815), (825, 815)), (1, 0.5, 0.5, 0)),
            ("create", "confirmed", ""),
            ("confirmed", "final-success", "Готово"),
            ("unavailable", "final-unavailable", "Отказ"),
        ],
    },
    {
        "id": "state-08",
        "name": "Выдача книги",
        "height": 1100,
        "boxes": [
            ("request", "Запрос на выдачу", 390, 135, 240, 64),
            ("check", "Поиск свободного экземпляра", 375, 260, 270, 64),
            ("register", "Регистрация выдачи", 700, 520, 250, 64),
            ("issued", "Показать подтверждение", 700, 635, 250, 64),
            ("unavailable", "Показать отказ", 700, 835, 250, 64),
        ],
        "decisions": [("available", 471, 385, 78, 78)],
        "bars": [],
        "finals": [("final-success", 806, 745), ("final-unavailable", 806, 945)],
        "edges": [
            ("initial", "request", ""),
            ("request", "check", "Выдать"),
            ("check", "available", ""),
            ("available", "register", "[да]", ((640, 424), (640, 500), (825, 500)), (1, 0.5, 0.5, 0)),
            ("available", "unavailable", "[нет]", ((570, 424), (1030, 424), (1030, 815), (825, 815)), (1, 0.5, 0.5, 0)),
            ("register", "issued", ""),
            ("issued", "final-success", "Готово"),
            ("unavailable", "final-unavailable", "Отказ"),
        ],
    },
    {
        "id": "state-09",
        "name": "Возврат книги",
        "height": 1100,
        "boxes": [
            ("loan", "Активная выдача", 390, 135, 240, 64),
            ("check", "Проверка выдачи", 390, 260, 240, 64),
            ("return", "Регистрация возврата", 700, 520, 250, 64),
            ("confirmed", "Показать подтверждение", 700, 635, 250, 64),
            ("error", "Показать ошибку", 700, 835, 250, 64),
        ],
        "decisions": [("active", 471, 385, 78, 78)],
        "bars": [],
        "finals": [("final-success", 806, 745), ("final-error", 806, 945)],
        "edges": [
            ("initial", "loan", ""),
            ("loan", "check", "Оформить возврат"),
            ("check", "active", ""),
            ("active", "return", "[да]", ((640, 424), (640, 500), (825, 500)), (1, 0.5, 0.5, 0)),
            ("active", "error", "[нет]", ((570, 424), (1030, 424), (1030, 815), (825, 815)), (1, 0.5, 0.5, 0)),
            ("return", "confirmed", "Сохранить"),
            ("confirmed", "final-success", "Готово"),
            ("error", "final-error", "Закрыть"),
        ],
    },
]


def new_page(name: str, page_id: str, width: int, height: int) -> tuple[ET.Element, ET.Element]:
    diagram = ET.Element("diagram", {"id": page_id, "name": name})
    model = ET.SubElement(
        diagram,
        "mxGraphModel",
        {
            "dx": str(width),
            "dy": str(height),
            "grid": "1",
            "gridSize": "10",
            "guides": "1",
            "tooltips": "1",
            "connect": "1",
            "arrows": "1",
            "fold": "1",
            "page": "1",
            "pageScale": "1",
            "pageWidth": str(width),
            "pageHeight": str(height),
            "math": "0",
            "shadow": "0",
        },
    )
    graph_root = ET.SubElement(model, "root")
    ET.SubElement(graph_root, "mxCell", {"id": "0"})
    ET.SubElement(graph_root, "mxCell", {"id": "1", "parent": "0"})
    return diagram, graph_root


def add_vertex(parent: ET.Element, cell_id: str, value: str, style: str,
               x: int, y: int, width: int, height: int) -> ET.Element:
    cell = ET.SubElement(
        parent,
        "mxCell",
        {"id": cell_id, "parent": "1", "vertex": "1", "value": value, "style": style},
    )
    ET.SubElement(
        cell,
        "mxGeometry",
        {"x": str(x), "y": str(y), "width": str(width), "height": str(height), "as": "geometry"},
    )
    return cell


def add_edge(parent: ET.Element, edge_id: str, source: str, target: str,
             label: str = "", points: tuple[tuple[int, int], ...] = (),
             ports: tuple[float, float, float, float] | None = None,
             directed: bool = True) -> None:
    style = EDGE_STYLE if directed else (
        "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;"
        "html=1;endArrow=none;startArrow=none;strokeColor=#52657D;fontSize=12;"
        "labelBackgroundColor=#FFFFFF;"
    )
    if ports:
        style += (
            f"exitX={ports[0]};exitY={ports[1]};"
            f"entryX={ports[2]};entryY={ports[3]};"
        )
    attrs = {"id": edge_id, "parent": "1", "edge": "1", "source": source,
             "target": target, "style": style}
    if label:
        attrs["value"] = label
    cell = ET.SubElement(parent, "mxCell", attrs)
    geometry = ET.SubElement(cell, "mxGeometry", {"relative": "1", "as": "geometry"})
    if points:
        array = ET.SubElement(geometry, "Array", {"as": "points"})
        for x, y in points:
            ET.SubElement(array, "mxPoint", {"x": str(x), "y": str(y)})


def add_title(parent: ET.Element, title: str, subtitle: str, width: int) -> None:
    add_vertex(
        parent,
        "title",
        title,
        "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;"
        "fontSize=22;fontStyle=1;strokeColor=none;fillColor=none;",
        30,
        15,
        width - 60,
        40,
    )
    add_vertex(
        parent,
        "subtitle",
        subtitle,
        "text;html=1;strokeColor=none;fillColor=none;align=left;"
        "verticalAlign=top;whiteSpace=wrap;fontFamily=Arial;fontSize=12;fontColor=#475569;",
        30,
        58,
        width - 60,
        24,
    )


def add_final(parent: ET.Element, final_id: str, x: int, y: int) -> None:
    add_vertex(
        parent,
        final_id,
        "",
        "ellipse;html=1;aspect=fixed;fillColor=#FFFFFF;strokeColor=#334155;strokeWidth=2;",
        x,
        y,
        28,
        28,
    )
    add_vertex(
        parent,
        f"{final_id}-inner",
        "",
        "ellipse;html=1;aspect=fixed;fillColor=#334155;strokeColor=#334155;",
        x + 7,
        y + 7,
        14,
        14,
    )


def state_page(spec: dict) -> ET.Element:
    width = 1200
    height = spec["height"]
    diagram, graph = new_page(spec["name"], spec["id"], width, height)
    add_title(
        graph,
        f"Диаграмма состояний — {spec['name']}",
        "Вертикальный сценарий. Условия указаны на переходах между состояниями.",
        width,
    )
    add_vertex(
        graph,
        "initial",
        "",
        "ellipse;html=1;aspect=fixed;fillColor=#334155;strokeColor=#334155;",
        499,
        95,
        22,
        22,
    )
    for cell_id, label, x, y, box_width, box_height in spec["boxes"]:
        add_vertex(graph, cell_id, label, ACTIVITY_STYLE, x, y, box_width, box_height)
    for cell_id, x, y, box_width, box_height in spec["decisions"]:
        add_vertex(graph, cell_id, "", DECISION_STYLE, x, y, box_width, box_height)
    for cell_id, x, y, bar_width, bar_height in spec["bars"]:
        add_vertex(
            graph,
            cell_id,
            "",
            "shape=rect;html=1;fillColor=#334155;strokeColor=#334155;rounded=0;",
            x,
            y,
            bar_width,
            bar_height,
        )
    for cell_id, x, y in spec["finals"]:
        add_final(graph, cell_id, x, y)
    for index, edge in enumerate(spec["edges"], start=1):
        source, target, label = edge[:3]
        points = edge[3] if len(edge) > 3 else ()
        ports = edge[4] if len(edge) > 4 else None
        add_edge(graph, f"transition-{index}", source, target, label, points, ports)
    add_vertex(
        graph,
        "legend",
        "Чёрный круг — начало. Двойной круг — завершение. Пустой ромб — условие перехода.",
        "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;"
        "fontSize=12;strokeColor=none;fillColor=none;",
        35,
        height - 55,
        width - 70,
        30,
    )
    return diagram


def write_drawio(path: Path, pages: list[ET.Element]) -> None:
    root = ET.Element(
        "mxfile",
        {"host": "app.diagrams.net", "agent": "Codex", "version": "32.4.1"},
    )
    for page in pages:
        root.append(deepcopy(page))
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(path, encoding="utf-8", xml_declaration=True)


def build_state_diagrams() -> None:
    pages = [state_page(spec) for spec in STATE_SPECS]
    write_drawio(DOCS / "state-diagrams.drawio", pages)
    for page in pages:
        page_spec = next(spec for spec in STATE_SPECS if spec["id"] == page.get("id"))
        filename = f"state-{page_spec['id'][-2:]}-" + {
            "Добавление книги": "add-book",
            "Редактирование книги": "edit-book",
            "Удаление книги": "delete-book",
            "Просмотр каталога": "view-catalog",
            "Поиск книги": "search-book",
            "Просмотр карточки книги": "view-book-card",
            "Бронирование книги": "reserve-book",
            "Выдача книги": "issue-book",
            "Возврат книги": "return-book",
        }[page_spec["name"]]
        write_drawio(DIAGRAMS / f"{filename}.drawio", [page])


def build_er_diagram() -> None:
    width, height = 1260, 850
    page, graph = new_page("ER-диаграмма", "er-library", width, height)
    add_title(
        graph,
        "ER-диаграмма — Библиотечный каталог",
        "Логическая структура данных, согласованная с диаграммой классов проекта.",
        width,
    )
    entities = [
        ("role", "<b>ROLE</b><hr>PK roleId: int<br>name: string", 60, 150, 250, 165),
        ("user", "<b>USER</b><hr>PK userId: int<br>FK roleId: int<br>fullName: string<br>email: string", 440, 150, 300, 190),
        ("book", "<b>BOOK</b><hr>PK bookId: int<br>ISBN: string<br>title: string<br>author: string<br>publisher: string<br>publishedYear: int", 900, 150, 300, 220),
        ("reservation", "<b>RESERVATION</b><hr>PK reservationId: int<br>FK userId: int<br>FK bookId: int<br>createdAt: DateTime<br>fulfilledAt: DateTime?", 60, 500, 300, 210),
        ("loan", "<b>LOAN</b><hr>PK loanId: int<br>FK userId: int<br>FK copyId: int<br>issuedAt: DateTime<br>dueAt: DateTime<br>returnedAt: DateTime?", 440, 500, 300, 220),
        ("copy", "<b>BOOK_COPY</b><hr>PK copyId: int<br>FK bookId: int<br>inventoryNumber: string", 900, 500, 300, 165),
    ]
    entity_style = (
        "rounded=0;whiteSpace=wrap;html=1;align=left;verticalAlign=top;"
        "spacing=12;fontSize=13;strokeColor=#54657A;fillColor=#EAF0F7;"
    )
    for entity_id, label, x, y, box_width, box_height in entities:
        add_vertex(graph, entity_id, label, entity_style, x, y, box_width, box_height)
    relations = [
        ("role-user", "role", "user", "1 : N", (), (1, 0.5, 0, 0.5)),
        ("user-reservation", "user", "reservation", "1 : N", ((350, 245), (350, 430), (210, 430)), (0, 0.5, 1, 0.5)),
        ("book-reservation", "book", "reservation", "1 : N", ((820, 260), (820, 450), (360, 450)), (0, 0.5, 1, 0.5)),
        ("user-loan", "user", "loan", "1 : N", (), (0.5, 1, 0.5, 0)),
        ("book-copy", "book", "copy", "1 : N", (), (0.5, 1, 0.5, 0)),
        ("copy-loan", "copy", "loan", "1 : N", (), (0, 0.5, 1, 0.5)),
    ]
    for relation_id, source, target, label, points, ports in relations:
        add_edge(graph, relation_id, source, target, label, points, ports, directed=False)
    add_vertex(
        graph,
        "note",
        "PK — первичный ключ. FK — внешний ключ. ? — необязательное значение. ISBN и inventoryNumber проверяются на уникальность в проектной модели.",
        "shape=note;whiteSpace=wrap;html=1;size=18;align=left;verticalAlign=middle;"
        "spacingLeft=12;fontSize=12;strokeColor=#9DAABA;fillColor=#FFF9E8;",
        60,
        755,
        1140,
        52,
    )
    write_drawio(DOCS / "er-diagram.drawio", [page])
    write_drawio(DIAGRAMS / "er-diagram-library.drawio", [page])


def build_deployment_diagram() -> None:
    width, height = 1260, 820
    page, graph = new_page("Диаграмма развёртывания", "deployment-library", width, height)
    add_title(
        graph,
        "Диаграмма развёртывания — Библиотечный каталог",
        "Логическая схема размещения WPF-клиента и базы данных.",
        width,
    )
    actor_style = (
        "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;"
        "outlineConnect=0;strokeColor=#54657A;fillColor=#F6F8FB;fontSize=13;"
    )
    node_style = (
        "shape=rect3d;whiteSpace=wrap;html=1;align=center;verticalAlign=top;"
        "spacingTop=12;fontSize=14;strokeColor=#54657A;fillColor=#EAF0F7;"
    )
    component_style = (
        "rounded=1;whiteSpace=wrap;html=1;align=left;verticalAlign=top;"
        "spacing=12;fontSize=13;strokeColor=#54657A;fillColor=#F6F8FB;"
    )
    add_vertex(graph, "actor", "Пользователь", actor_style, 70, 360, 130, 110)
    add_vertex(graph, "workstation", "«device»<br><b>Рабочая станция</b><br>Windows", node_style, 250, 165, 470, 535)
    add_vertex(
        graph,
        "application",
        "«executionEnvironment» .NET / WPF<br><hr><b>LibraryCatalog.exe</b><br><br>Presentation: CatalogWindow<br>ViewModel: MVVM<br>Services: BookCatalogService,<br>ReservationService, LoanService<br>Data access: repository",
        component_style,
        295,
        285,
        380,
        335,
    )
    add_vertex(graph, "database-server", "«device»<br><b>Сервер данных</b>", node_style, 880, 260, 300, 330)
    add_vertex(
        graph,
        "database",
        "«database»<br><b>Библиотечный каталог</b><br>Role, User, Book,<br>BookCopy, Reservation, Loan",
        component_style,
        915,
        385,
        230,
        135,
    )
    add_edge(graph, "uses-app", "actor", "application", "работает с", (), (1, 0.5, 0, 0.5), directed=False)
    add_edge(
        graph,
        "data-access",
        "application",
        "database",
        "доступ к данным",
        ((755, 452), (835, 452)),
        (1, 0.5, 0, 0.5),
        directed=False,
    )
    add_vertex(
        graph,
        "note",
        "Схема отражает проектный вариант. Конкретная СУБД и параметры сети в репозитории не заданы.",
        "shape=note;whiteSpace=wrap;html=1;size=18;align=left;verticalAlign=middle;"
        "spacingLeft=12;fontSize=12;strokeColor=#9DAABA;fillColor=#FFF9E8;",
        250,
        735,
        930,
        52,
    )
    write_drawio(DOCS / "deployment-diagram.drawio", [page])
    write_drawio(DIAGRAMS / "deployment-diagram-library.drawio", [page])


if __name__ == "__main__":
    build_state_diagrams()
    build_er_diagram()
    build_deployment_diagram()
    print("Generated 9 vertical state diagrams, an ER diagram and a deployment diagram.")
