from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).parent
DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)


def add_cell(parent, cell_id, value="", style="", vertex=False, edge=False,
             source=None, target=None, geometry=None):
    attributes = {"id": cell_id, "parent": "1"}
    if vertex:
        attributes["vertex"] = "1"
    if edge:
        attributes["edge"] = "1"
    if source:
        attributes["source"] = source
    if target:
        attributes["target"] = target
    cell = ET.SubElement(parent, "mxCell", attributes)
    if value:
        cell.set("value", value)
    if style:
        cell.set("style", style)
    if geometry:
        ET.SubElement(cell, "mxGeometry", geometry)
    return cell


def add_box(parent, cell_id, label, x, y, width, height, style=None):
    base_style = (
        "rounded=1;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;"
        "fontSize=14;strokeColor=#54657A;fillColor=#F6F8FB;"
    )
    add_cell(parent, cell_id, label, style or base_style, vertex=True,
             geometry={"x": str(x), "y": str(y), "width": str(width),
                       "height": str(height), "as": "geometry"})


def add_edge(parent, cell_id, source, target, label="", style=None):
    base_style = (
        "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;"
        "jettySize=auto;html=1;endArrow=block;endFill=1;strokeColor=#66768A;"
        "fontSize=12;labelBackgroundColor=#FFFFFF;"
    )
    add_cell(parent, cell_id, label, style or base_style, edge=True,
             source=source, target=target,
             geometry={"relative": "1", "as": "geometry"})


def new_page(name, page_id, width, height):
    diagram = ET.Element("diagram", {"id": page_id, "name": name})
    model = ET.SubElement(diagram, "mxGraphModel", {
        "dx": str(width), "dy": str(height), "grid": "1", "gridSize": "10",
        "guides": "1", "tooltips": "1", "connect": "1", "arrows": "1",
        "fold": "1", "page": "1", "pageScale": "1", "pageWidth": str(width),
        "pageHeight": str(height), "math": "0", "shadow": "0"
    })
    graph_root = ET.SubElement(model, "root")
    ET.SubElement(graph_root, "mxCell", {"id": "0"})
    ET.SubElement(graph_root, "mxCell", {"id": "1", "parent": "0"})
    return diagram, graph_root


def save_multipage(filename, pages):
    root = ET.Element("mxfile", {
        "host": "app.diagrams.net", "agent": "Codex", "version": "32.4.1"
    })
    for page in pages:
        root.append(page)
    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(DOCS / filename, encoding="utf-8", xml_declaration=True)


processes = [
    {
        "name": "01 Добавление книги",
        "actor": "Библиотекарь",
        "actor_name": "Библиотекарь",
        "messages": [
            (0, 1, "1. Вводит данные книги", "call"),
            (1, 2, "2. Команда addBook(data)", "call"),
            (2, 3, "3. Добавить книгу", "call"),
            (3, 4, "4. Проверить ISBN", "call"),
            (4, 5, "5. SELECT по ISBN", "call"),
            (5, 4, "6. Результат поиска", "return"),
            (4, 3, "7. ISBN свободен", "return"),
            (3, 4, "8. Сохранить книгу", "call"),
            (4, 5, "9. INSERT Book", "call"),
            (5, 4, "10. bookId", "return"),
            (4, 3, "11. Книга сохранена", "return"),
            (3, 2, "12. Результат операции", "return"),
            (2, 1, "13. Показать подтверждение", "return"),
        ],
        "note": "При ошибке заполнения данные возвращаются в форму. При занятом ISBN запись не создаётся."
    },
    {
        "name": "02 Редактирование книги",
        "actor": "Библиотекарь",
        "actor_name": "Библиотекарь",
        "messages": [
            (0, 1, "1. Выбирает книгу и команду «Изменить»", "call"),
            (1, 2, "2. Открыть карточку для изменения", "call"),
            (2, 3, "3. Запросить книгу bookId", "call"),
            (3, 4, "4. Найти книгу", "call"),
            (4, 5, "5. SELECT Book", "call"),
            (5, 4, "6. Данные книги", "return"),
            (4, 3, "7. Вернуть карточку", "return"),
            (3, 2, "8. Заполнить форму", "return"),
            (0, 1, "9. Изменяет поля и сохраняет", "call"),
            (1, 2, "10. Передать новые данные", "call"),
            (2, 3, "11. updateBook(bookId, data)", "call"),
            (3, 4, "12. UPDATE Book", "call"),
            (4, 5, "13. UPDATE в базе данных", "call"),
            (5, 4, "14. Подтверждение записи", "return"),
            (4, 3, "15. Изменения сохранены", "return"),
            (3, 2, "16. Результат операции", "return"),
            (2, 1, "17. Показать обновлённую карточку", "return"),
        ],
        "note": "При неверных данных сервис возвращает ошибку валидации, а изменения не сохраняются."
    },
    {
        "name": "03 Удаление книги",
        "actor": "Библиотекарь",
        "actor_name": "Библиотекарь",
        "messages": [
            (0, 1, "1. Выбирает книгу и команду «Удалить»", "call"),
            (1, 2, "2. Запросить подтверждение удаления", "call"),
            (0, 1, "3. Подтверждает удаление", "call"),
            (1, 2, "4. Передать bookId", "call"),
            (2, 3, "5. deleteBook(bookId)", "call"),
            (3, 4, "6. Найти книгу", "call"),
            (4, 5, "7. SELECT Book", "call"),
            (5, 4, "8. Найденная запись", "return"),
            (4, 3, "9. Книга существует", "return"),
            (3, 4, "10. Удалить запись", "call"),
            (4, 5, "11. DELETE Book", "call"),
            (5, 4, "12. Результат удаления", "return"),
            (4, 3, "13. Запись удалена", "return"),
            (3, 2, "14. Результат операции", "return"),
            (2, 1, "15. Обновить каталог", "return"),
        ],
        "note": "Если книгу нельзя удалить из-за связанных записей, база данных возвращает ошибку."
    },
    {
        "name": "04 Просмотр каталога",
        "actor": "Читатель",
        "actor_name": "Читатель",
        "messages": [
            (0, 1, "1. Открывает каталог", "call"),
            (1, 2, "2. Запросить список книг", "call"),
            (2, 3, "3. getCatalog()", "call"),
            (3, 4, "4. findAll()", "call"),
            (4, 5, "5. SELECT Book", "call"),
            (5, 4, "6. Список книг", "return"),
            (4, 3, "7. Результат запроса", "return"),
            (3, 2, "8. Данные каталога", "return"),
            (2, 1, "9. Показать каталог", "return"),
        ],
        "note": "При ошибке чтения данных окно показывает сообщение и позволяет повторить запрос."
    },
    {
        "name": "05 Поиск книги",
        "actor": "Читатель",
        "actor_name": "Читатель",
        "messages": [
            (0, 1, "1. Вводит название, автора или ISBN", "call"),
            (1, 2, "2. Передать критерии поиска", "call"),
            (2, 3, "3. searchBooks(criteria)", "call"),
            (3, 4, "4. search(criteria)", "call"),
            (4, 5, "5. SELECT с условиями поиска", "call"),
            (5, 4, "6. Найденные книги", "return"),
            (4, 3, "7. Результат поиска", "return"),
            (3, 2, "8. Список результатов", "return"),
            (2, 1, "9. Показать результаты", "return"),
        ],
        "note": "Если совпадений нет, окно показывает пустой результат поиска."
    },
    {
        "name": "06 Просмотр карточки книги",
        "actor": "Читатель",
        "actor_name": "Читатель",
        "messages": [
            (0, 1, "1. Выбирает книгу в каталоге", "call"),
            (1, 2, "2. Запросить карточку bookId", "call"),
            (2, 3, "3. getBookDetails(bookId)", "call"),
            (3, 4, "4. findById(bookId)", "call"),
            (4, 5, "5. SELECT Book и данные экземпляров", "call"),
            (5, 4, "6. Карточка книги и наличие", "return"),
            (4, 3, "7. Данные книги", "return"),
            (3, 2, "8. Карточка получена", "return"),
            (2, 1, "9. Показать сведения о книге", "return"),
        ],
        "note": "Если книга удалена или не найдена, окно сообщает об отсутствии записи."
    },
    {
        "name": "07 Бронирование книги",
        "actor": "Читатель",
        "actor_name": "Читатель",
        "messages": [
            (0, 1, "1. Выбирает книгу и команду «Забронировать»", "call"),
            (1, 2, "2. Передать userId и bookId", "call"),
            (2, 3, "3. reserveBook(userId, bookId)", "call"),
            (3, 4, "4. Проверить наличие экземпляра", "call"),
            (4, 5, "5. SELECT доступного экземпляра", "call"),
            (5, 4, "6. Результат проверки", "return"),
            (4, 3, "7. Экземпляр доступен", "return"),
            (3, 4, "8. Сохранить бронирование", "call"),
            (4, 5, "9. INSERT Reservation", "call"),
            (5, 4, "10. reservationId", "return"),
            (4, 3, "11. Бронирование создано", "return"),
            (3, 2, "12. Результат операции", "return"),
            (2, 1, "13. Показать подтверждение", "return"),
        ],
        "note": "Если свободных экземпляров нет, запись о бронировании не создаётся."
    },
    {
        "name": "08 Выдача книги",
        "actor": "Библиотекарь",
        "actor_name": "Библиотекарь",
        "messages": [
            (0, 1, "1. Выбирает читателя и книгу", "call"),
            (1, 2, "2. Передать userId и bookId", "call"),
            (2, 3, "3. issueBook(userId, bookId)", "call"),
            (3, 4, "4. Найти свободный экземпляр", "call"),
            (4, 5, "5. SELECT экземпляра без открытой выдачи", "call"),
            (5, 4, "6. copyId", "return"),
            (4, 3, "7. Экземпляр доступен", "return"),
            (3, 4, "8. Создать запись о выдаче", "call"),
            (4, 5, "9. INSERT Loan", "call"),
            (5, 4, "10. loanId", "return"),
            (4, 3, "11. Выдача зарегистрирована", "return"),
            (3, 2, "12. Данные выдачи", "return"),
            (2, 1, "13. Показать подтверждение", "return"),
        ],
        "note": "Если свободного экземпляра нет, выдача не регистрируется."
    },
    {
        "name": "09 Возврат книги",
        "actor": "Библиотекарь",
        "actor_name": "Библиотекарь",
        "messages": [
            (0, 1, "1. Находит активную выдачу", "call"),
            (1, 2, "2. Передать loanId", "call"),
            (2, 3, "3. returnBook(loanId)", "call"),
            (3, 4, "4. Найти выдачу", "call"),
            (4, 5, "5. SELECT Loan", "call"),
            (5, 4, "6. Данные выдачи", "return"),
            (4, 3, "7. Выдача не закрыта", "return"),
            (3, 4, "8. Установить returnedAt", "call"),
            (4, 5, "9. UPDATE Loan", "call"),
            (5, 4, "10. Результат обновления", "return"),
            (4, 3, "11. Возврат зарегистрирован", "return"),
            (3, 2, "12. Результат операции", "return"),
            (2, 1, "13. Показать подтверждение", "return"),
        ],
        "note": "Доступность экземпляра после возврата определяется отсутствием открытой выдачи."
    },
]


def add_sequence_page(process, index):
    page, graph = new_page(process["name"], f"sequence-{index:02d}", 1700, 1120)
    add_box(graph, "title", f"Диаграмма последовательности — {process['name'][3:]}",
            30, 15, 1600, 40,
            "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;"
            "fontSize=22;fontStyle=1;strokeColor=none;fillColor=none;")

    participant_names = [process["actor_name"], "Окно WPF", "ViewModel",
                         "Сервис предметной области", "Репозиторий", "База данных"]
    xs = [120, 410, 700, 990, 1280, 1570]
    participant_width = 210
    for participant_index, (name, center_x) in enumerate(zip(participant_names, xs)):
        add_box(graph, f"participant-{participant_index}", name,
                center_x - participant_width // 2, 80, participant_width, 48,
                "rounded=0;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;"
                "fontSize=13;fontStyle=1;strokeColor=#54657A;fillColor=#EAF0F7;")
        line = ET.SubElement(graph, "mxCell", {
            "id": f"lifeline-{participant_index}", "parent": "1", "edge": "1",
            "style": (
                "edgeStyle=none;html=1;strokeColor=#8090A4;strokeWidth=1.5;"
                "dashed=1;dashPattern=6 6;startArrow=none;endArrow=none;"
            )
        })
        geometry = ET.SubElement(line, "mxGeometry", {"relative": "1", "as": "geometry"})
        ET.SubElement(geometry, "mxPoint", {
            "x": str(center_x), "y": "128", "as": "sourcePoint"
        })
        ET.SubElement(geometry, "mxPoint", {
            "x": str(center_x), "y": "900", "as": "targetPoint"
        })

    active_end = 170 + 44 * (len(process["messages"]) - 1)
    for participant_index in (1, 2, 3, 4):
        activation = ET.SubElement(graph, "mxCell", {
            "id": f"activation-{participant_index}", "parent": "1", "vertex": "1",
            "style": "rounded=0;whiteSpace=wrap;html=1;fillColor=#DCE8F5;"
                    "strokeColor=#8496AB;opacity=70;"
        })
        ET.SubElement(activation, "mxGeometry", {
            "x": str(xs[participant_index] - 7), "y": "166", "width": "14",
            "height": str(max(90, active_end - 145)), "as": "geometry"
        })

    for message_index, (source, target, label, kind) in enumerate(process["messages"]):
        y = 175 + message_index * 44
        style = (
            "edgeStyle=none;html=1;strokeColor=#52657D;strokeWidth=1.5;"
            "fontSize=12;labelBackgroundColor=#FFFFFF;"
        )
        if kind == "return":
            style += "dashed=1;endArrow=open;endFill=0;"
        else:
            style += "endArrow=block;endFill=1;"
        edge = ET.SubElement(graph, "mxCell", {
            "id": f"message-{message_index + 1}", "parent": "1", "edge": "1",
            "value": label, "style": style
        })
        geometry = ET.SubElement(edge, "mxGeometry", {"relative": "1", "as": "geometry"})
        ET.SubElement(geometry, "mxPoint", {
            "x": str(xs[source]), "y": str(y), "as": "sourcePoint"
        })
        ET.SubElement(geometry, "mxPoint", {
            "x": str(xs[target]), "y": str(y), "as": "targetPoint"
        })

    note_y = min(1030, max(930, 190 + 44 * len(process["messages"])))
    add_box(graph, "process-note", f"Примечание. {process['note']}",
            70, note_y, 1540, 52,
            "shape=note;whiteSpace=wrap;html=1;size=18;align=left;verticalAlign=middle;"
            "spacingLeft=12;fontSize=12;strokeColor=#9DAABA;fillColor=#FFF9E8;")
    return page


sequence_pages = [add_sequence_page(process, index)
                  for index, process in enumerate(processes, start=1)]
save_multipage("sequence-diagrams.drawio", sequence_pages)


state_specs = [
    {
        "name": "01 Добавление книги",
        "nodes": [("login", "Вход в информационную систему", 130, 100, 210, 58),
                  ("form", "Заполнение формы", 410, 100, 190, 58),
                  ("check", "Проверка данных и ISBN", 670, 100, 220, 58),
                  ("save", "Сохранение книги", 1170, 100, 210, 58),
                  ("error", "Показать ошибку", 760, 350, 210, 58)],
        "decisions": [("valid", "Данные корректны?", 950, 92, 78, 78)],
        "bars": [],
        "edges": [("initial", "login", ""), ("login", "form", ""),
                  ("form", "check", "Сохранить"), ("check", "valid", ""),
                  ("valid", "save", "[корректно]"), ("valid", "error", "[ошибка]"),
                  ("error", "form", "Исправить"), ("save", "final", "Успех")],
    },
    {
        "name": "02 Редактирование книги",
        "nodes": [("login", "Вход в информационную систему", 100, 100, 210, 58),
                  ("selected", "Выбор книги", 350, 100, 190, 58),
                  ("editing", "Редактирование данных", 590, 100, 210, 58),
                  ("check", "Проверка изменений", 850, 100, 210, 58),
                  ("saved", "Сохранение изменений", 1330, 100, 220, 58),
                  ("error", "Показать ошибку", 900, 350, 210, 58)],
        "decisions": [("valid", "Данные корректны?", 1120, 92, 78, 78)],
        "bars": [],
        "edges": [("initial", "login", ""), ("login", "selected", ""),
                  ("selected", "editing", "Изменить"), ("editing", "check", "Сохранить"),
                  ("check", "valid", ""), ("valid", "saved", "[корректно]"),
                  ("valid", "error", "[ошибка]"), ("error", "editing", "Исправить"),
                  ("saved", "final", "Успех")],
    },
    {
        "name": "03 Удаление книги",
        "nodes": [("login", "Вход в информационную систему", 80, 100, 210, 58),
                  ("selected", "Выбор книги", 330, 100, 190, 58),
                  ("confirm", "Подтверждение удаления", 570, 100, 220, 58),
                  ("deleting", "Удаление записи", 1000, 100, 210, 58),
                  ("updated", "Обновление каталога", 1390, 100, 210, 58),
                  ("cancel", "Закрыть окно", 740, 360, 190, 58),
                  ("error", "Показать ошибку", 1100, 360, 210, 58)],
        "decisions": [("answer", "Удалять?", 830, 92, 78, 78),
                      ("deleted", "Удалено?", 1250, 92, 78, 78)],
        "bars": [],
        "edges": [("initial", "login", ""), ("login", "selected", ""),
                  ("selected", "confirm", "Удалить"), ("confirm", "answer", ""),
                  ("answer", "deleting", "[да]"), ("answer", "cancel", "[нет]"),
                  ("deleting", "deleted", ""), ("deleted", "updated", "[да]"),
                  ("deleted", "error", "[нет]"), ("updated", "final", "Готово"),
                  ("cancel", "final", "Отмена"), ("error", "final", "Закрыть")],
    },
    {
        "name": "04 Просмотр каталога",
        "nodes": [("login", "Вход в информационную систему", 70, 100, 210, 58),
                  ("open", "Открыть каталог", 320, 100, 190, 58),
                  ("request", "Запросить данные", 560, 100, 190, 58),
                  ("books", "Получить книги", 790, 250, 190, 58),
                  ("availability", "Получить наличие", 1040, 250, 190, 58),
                  ("compose", "Сформировать список", 1330, 100, 210, 58),
                  ("shown", "Показать каталог", 1580, 100, 190, 58)],
        "decisions": [],
        "bars": [("fork", 820, 180, 210, 12), ("join", 1030, 370, 210, 12)],
        "edges": [("initial", "login", ""), ("login", "open", ""),
                  ("open", "request", "Открыть"), ("request", "fork", ""),
                  ("fork", "books", ""), ("fork", "availability", ""),
                  ("books", "join", ""), ("availability", "join", ""),
                  ("join", "compose", ""), ("compose", "shown", ""),
                  ("shown", "final", "Готово")],
    },
    {
        "name": "05 Поиск книги",
        "nodes": [("criteria", "Ввод условий поиска", 100, 100, 210, 58),
                  ("search", "Выполнение поиска", 360, 100, 210, 58),
                  ("found", "Показать результаты", 930, 70, 210, 58),
                  ("empty", "Показать пустой результат", 930, 240, 230, 58),
                  ("error", "Показать ошибку", 930, 410, 210, 58)],
        "decisions": [("result", "Результат?", 650, 92, 78, 78)],
        "bars": [],
        "edges": [("initial", "criteria", ""), ("criteria", "search", "Запустить поиск"),
                  ("search", "result", ""), ("result", "found", "[найдены]"),
                  ("result", "empty", "[пусто]"), ("result", "error", "[ошибка]"),
                  ("found", "final", "Готово"), ("empty", "final", "Готово"),
                  ("error", "final", "Закрыть")],
    },
    {
        "name": "06 Просмотр карточки книги",
        "nodes": [("selected", "Выбор книги", 100, 100, 190, 58),
                  ("request", "Запросить карточку", 350, 100, 210, 58),
                  ("shown", "Показать карточку", 930, 70, 210, 58),
                  ("missing", "Показать сообщение", 930, 260, 220, 58)],
        "decisions": [("exists", "Книга найдена?", 650, 92, 78, 78)],
        "bars": [],
        "edges": [("initial", "selected", ""), ("selected", "request", "Открыть"),
                  ("request", "exists", ""), ("exists", "shown", "[да]"),
                  ("exists", "missing", "[нет]"), ("shown", "final", "Готово"),
                  ("missing", "final", "Завершить")],
    },
    {
        "name": "07 Бронирование книги",
        "nodes": [("selected", "Выбор книги", 80, 100, 190, 58),
                  ("check", "Проверка наличия", 330, 100, 210, 58),
                  ("create", "Создание бронирования", 930, 70, 230, 58),
                  ("confirmed", "Показать подтверждение", 1320, 70, 230, 58),
                  ("unavailable", "Показать отказ", 930, 280, 210, 58)],
        "decisions": [("available", "Экземпляр доступен?", 650, 92, 78, 78)],
        "bars": [],
        "edges": [("initial", "selected", ""), ("selected", "check", "Забронировать"),
                  ("check", "available", ""), ("available", "create", "[да]"),
                  ("available", "unavailable", "[нет]"), ("create", "confirmed", ""),
                  ("confirmed", "final", "Готово"), ("unavailable", "final", "Отказ")],
    },
    {
        "name": "08 Выдача книги",
        "nodes": [("request", "Запрос на выдачу", 80, 100, 210, 58),
                  ("check", "Поиск свободного экземпляра", 330, 100, 240, 58),
                  ("register", "Регистрация выдачи", 930, 70, 210, 58),
                  ("issued", "Показать подтверждение", 1320, 70, 230, 58),
                  ("unavailable", "Показать отказ", 930, 280, 210, 58)],
        "decisions": [("available", "Экземпляр свободен?", 650, 92, 78, 78)],
        "bars": [],
        "edges": [("initial", "request", ""), ("request", "check", "Выдать"),
                  ("check", "available", ""), ("available", "register", "[да]"),
                  ("available", "unavailable", "[нет]"), ("register", "issued", ""),
                  ("issued", "final", "Готово"), ("unavailable", "final", "Отказ")],
    },
    {
        "name": "09 Возврат книги",
        "nodes": [("loan", "Активная выдача", 80, 100, 190, 58),
                  ("check", "Проверка выдачи", 330, 100, 210, 58),
                  ("return", "Регистрация возврата", 930, 70, 220, 58),
                  ("confirmed", "Показать подтверждение", 1320, 70, 230, 58),
                  ("error", "Показать ошибку", 930, 280, 210, 58)],
        "decisions": [("active", "Выдача активна?", 650, 92, 78, 78)],
        "bars": [],
        "edges": [("initial", "loan", ""), ("loan", "check", "Оформить возврат"),
                  ("check", "active", ""), ("active", "return", "[да]"),
                  ("active", "error", "[нет]"), ("return", "confirmed", "Сохранить"),
                  ("confirmed", "final", "Готово"), ("error", "final", "Закрыть")],
    },
]


ACTIVITY_STYLE = (
    "rounded=1;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;"
    "fontSize=14;strokeColor=#54657A;fillColor=#F6F8FB;"
)
DECISION_STYLE = (
    "rhombus;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;"
    "fontSize=12;strokeColor=#54657A;fillColor=#F6F8FB;"
)
CONTROL_STYLE = (
    "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;"
    "html=1;endArrow=block;endFill=1;strokeColor=#52657D;fontSize=12;"
    "labelBackgroundColor=#FFFFFF;"
)


def add_activity_edge(graph, edge_id, source, target, label=""):
    add_edge(graph, edge_id, source, target, label, CONTROL_STYLE)


def add_activity_page(spec, index):
    page, graph = new_page(spec["name"], f"state-{index:02d}", 1900, 900)
    add_box(graph, "title", f"Диаграмма состояния — {spec['name'][3:]}",
            30, 15, 1800, 40,
            "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;"
            "fontSize=22;fontStyle=1;strokeColor=none;fillColor=none;")
    for node_id, label, x, y, width, height in spec["nodes"]:
        add_box(graph, node_id, label, x, y, width, height, ACTIVITY_STYLE)
    for decision_id, label, x, y, width, height in spec["decisions"]:
        add_cell(graph, decision_id, label, DECISION_STYLE, vertex=True,
                 geometry={"x": str(x), "y": str(y), "width": str(width),
                           "height": str(height), "as": "geometry"})
    for bar_id, x, y, width, height in spec["bars"]:
        add_cell(graph, bar_id, "", "shape=rect;html=1;fillColor=#334155;"
                 "strokeColor=#334155;rounded=0;", vertex=True,
                 geometry={"x": str(x), "y": str(y), "width": str(width),
                           "height": str(height), "as": "geometry"})
    add_cell(graph, "initial", "", "ellipse;html=1;aspect=fixed;fillColor=#334155;"
             "strokeColor=#334155;", vertex=True,
             geometry={"x": "35", "y": "118", "width": "22", "height": "22",
                       "as": "geometry"})
    final_x, final_y = 1810, 118
    add_cell(graph, "final", "", "ellipse;html=1;aspect=fixed;fillColor=#FFFFFF;"
             "strokeColor=#334155;strokeWidth=2;", vertex=True,
             geometry={"x": str(final_x), "y": str(final_y), "width": "28",
                       "height": "28", "as": "geometry"})
    add_cell(graph, "final-inner", "", "ellipse;html=1;aspect=fixed;fillColor=#334155;"
             "strokeColor=#334155;", vertex=True,
             geometry={"x": str(final_x + 7), "y": str(final_y + 7), "width": "14",
                       "height": "14", "as": "geometry"})
    for edge_index, (source, target, label) in enumerate(spec["edges"], start=1):
        add_activity_edge(graph, f"transition-{edge_index}", source, target, label)
    add_box(graph, "legend",
            "Чёрный круг — начало. Двойной круг — завершение. Ромб — условие. Полоса — fork/join.",
            35, 820, 1500, 36,
            "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;"
            "fontSize=12;strokeColor=none;fillColor=none;")
    return page


state_pages = [add_activity_page(spec, index)
               for index, spec in enumerate(state_specs, start=1)]
save_multipage("state-diagrams.drawio", state_pages)


def class_label(class_name, attributes, methods, stereotype=None):
    title = f"«{stereotype}»<br>" if stereotype else ""
    title += f"<b>{class_name}</b>"
    attribute_html = "<br>".join(attributes)
    method_html = "<br>".join(methods)
    return f"{title}<hr>{attribute_html}<hr>{method_html}"


page, graph = new_page("Диаграмма классов", "class-diagram", 1700, 1120)
add_box(graph, "title", "Диаграмма классов — WPF-приложение «Библиотечный каталог»",
        35, 18, 1620, 42,
        "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;"
        "fontSize=22;fontStyle=1;strokeColor=none;fillColor=none;")

classes = [
    ("role", class_label("Роль",
                          ["- roleId: int «PK»", "- name: string"],
                          ["+ allows(operation: string): bool", "- normalizeName(): string"],
                          "entity"), 40, 130, 300, 160),
    ("user", class_label("Пользователь",
                          ["- userId: int «PK»", "- roleId: int «FK»", "- fullName: string", "- email: string"],
                          ["+ getDisplayName(): string", "- validateEmail(): bool"], "entity"),
     420, 130, 320, 205),
    ("book", class_label("Книга",
                          ["- bookId: int «PK»", "- ISBN: string", "- title: string", "- author: string", "- publisher: string", "- publishedYear: int"],
                          ["+ updateDetails(data): void", "- validateDetails(): bool"], "entity"),
     820, 130, 350, 235),
    ("copy", class_label("Экземпляр книги",
                          ["- copyId: int «PK»", "- bookId: int «FK»", "- inventoryNumber: string"],
                          ["+ isAvailable(): bool"], "entity"),
     1250, 130, 360, 165),
    ("reservation", class_label("Бронирование",
                                 ["- reservationId: int «PK»", "- userId: int «FK»", "- bookId: int «FK»", "- createdAt: DateTime", "- fulfilledAt: DateTime?"],
                                 ["+ markFulfilled(now): void", "- isOpen(): bool"], "entity"),
     420, 440, 360, 220),
    ("loan", class_label("Выдача",
                          ["- loanId: int «PK»", "- userId: int «FK»", "- copyId: int «FK»", "- issuedAt: DateTime", "- dueAt: DateTime", "- returnedAt: DateTime?"],
                          ["+ markReturned(now): void", "+ isOverdue(now): bool", "- validateReturnDate(): bool"], "entity"),
     900, 440, 370, 245),
    ("catalog-service", class_label("BookCatalogService",
                                     [],
                                     ["+ getCatalog(): List&lt;Book&gt;", "+ searchBooks(criteria): List&lt;Book&gt;", "+ getBookDetails(bookId): Book", "+ addBook(data): int", "+ updateBook(bookId, data): void", "+ deleteBook(bookId): void", "- validateBook(data): void", "- isIsbnUnique(isbn): bool"],
                                     "service"), 35, 760, 500, 245),
    ("reservation-service", class_label("ReservationService",
                                         [],
                                         ["+ reserveBook(userId, bookId): Reservation", "- checkAvailability(bookId): bool"],
                                         "service"), 595, 760, 460, 150),
    ("loan-service", class_label("LoanService",
                                  [],
                                  ["+ issueBook(userId, bookId): Loan", "+ returnBook(loanId): void", "- findAvailableCopy(bookId): BookCopy", "- findOpenLoan(loanId): Loan"],
                                  "service"), 1115, 760, 495, 175),
]

class_style = (
    "swimlane;html=1;whiteSpace=wrap;rounded=0;startSize=30;align=left;"
    "verticalAlign=top;spacingLeft=9;spacingTop=7;fontSize=12;"
    "strokeColor=#52657D;fillColor=#F7F9FC;swimlaneFillColor=#E9EFF6;"
)
for class_id, label, x, y, width, height in classes:
    add_box(graph, class_id, label, x, y, width, height, class_style)

association_style = (
    "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;"
    "html=1;endArrow=none;startArrow=none;strokeColor=#52657D;fontSize=12;"
    "labelBackgroundColor=#FFFFFF;"
)
composition_style = (
    "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;"
    "html=1;endArrow=none;startArrow=diamond;startFill=1;"
    "strokeColor=#52657D;fontSize=12;labelBackgroundColor=#FFFFFF;"
)
aggregation_style = (
    "edgeStyle=orthogonalEdgeStyle;rounded=0;orthogonalLoop=1;jettySize=auto;"
    "html=1;endArrow=none;startArrow=diamond;startFill=0;"
    "strokeColor=#52657D;fontSize=12;labelBackgroundColor=#FFFFFF;"
)
add_edge(graph, "rel-role-user", "role", "user", "1 — 0..*", association_style)
add_edge(graph, "rel-book-copy", "book", "copy", "1 — 0..*", composition_style)

add_box(graph, "legend", "Обозначения. «PK» — первичный ключ. «FK» — внешний ключ. «+» — public, «-» — private. Закрашенный ромб — композиция, незакрашенный ромб — агрегация.",
        35, 1000, 800, 48,
        "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;"
        "fontSize=12;strokeColor=none;fillColor=none;")
add_box(graph, "relationship-note", "Связи по внешним ключам. User.roleId → Role.roleId. BookCopy.bookId → Book.bookId. Reservation.userId/bookId → User/Book. Loan.userId/copyId → User/BookCopy.",
        850, 995, 760, 60,
        "shape=note;whiteSpace=wrap;html=1;align=left;verticalAlign=middle;"
        "fontSize=12;strokeColor=#9DAABA;fillColor=#FFF9E8;")
add_box(graph, "availability-note", "Атрибута «Статус» нет. Экземпляр доступен, если отсутствует выдача с returnedAt = NULL.",
        35, 1060, 1575, 36,
        "shape=note;whiteSpace=wrap;html=1;align=left;verticalAlign=middle;"
        "fontSize=12;strokeColor=#9DAABA;fillColor=#FFF9E8;")
save_multipage("class-diagram.drawio", [page])

print(f"Generated {len(sequence_pages)} sequence diagrams")
print(f"Generated {len(state_pages)} state diagrams")
print("Generated one class diagram")
