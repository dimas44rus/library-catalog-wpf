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
            "id": f"lifeline-{participant_index}", "parent": "1", "vertex": "1",
            "style": "line;strokeColor=#A6B1BF;dashed=1;html=1;"
        })
        ET.SubElement(line, "mxGeometry", {
            "x": str(center_x), "y": "128", "width": "0", "height": "875",
            "as": "geometry"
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
        "states": [("form", "Заполнение формы", 170, 230),
                   ("validate", "Проверка данных и ISBN", 470, 230),
                   ("save", "Сохранение книги", 800, 230),
                   ("error", "Показать ошибку", 470, 450)],
        "edges": [("form", "validate", "Сохранить"),
                  ("validate", "save", "[корректно]"),
                  ("validate", "error", "[ошибка]"),
                  ("error", "form", "Исправить"),
                  ("save", "final", "Успех")],
    },
    {
        "name": "02 Редактирование книги",
        "states": [("selected", "Книга выбрана", 140, 230),
                   ("editing", "Редактирование данных", 410, 230),
                   ("validate", "Проверка изменений", 680, 230),
                   ("error", "Показать ошибку", 680, 450),
                   ("saved", "Изменения сохранены", 990, 230)],
        "edges": [("selected", "editing", "Изменить"),
                  ("editing", "validate", "Сохранить"),
                  ("validate", "saved", "[корректно]"),
                  ("validate", "error", "[ошибка]"),
                  ("error", "editing", "Исправить"),
                  ("saved", "final", "Успех")],
    },
    {
        "name": "03 Удаление книги",
        "states": [("selected", "Книга выбрана", 130, 230),
                   ("confirm", "Подтверждение удаления", 410, 230),
                   ("deleting", "Удаление записи", 700, 230),
                   ("error", "Показать ошибку", 700, 450),
                   ("deleted", "Книга удалена", 1000, 230)],
        "edges": [("selected", "confirm", "Удалить"),
                  ("confirm", "deleting", "Да"),
                  ("confirm", "final", "Отмена"),
                  ("deleting", "deleted", "Успех"),
                  ("deleting", "error", "Ошибка БД"),
                  ("deleted", "final", "Готово"),
                  ("error", "final", "Закрыть")],
    },
    {
        "name": "04 Просмотр каталога",
        "states": [("opened", "Каталог открыт", 150, 230),
                   ("loading", "Загрузка списка", 460, 230),
                   ("displayed", "Список показан", 810, 230),
                   ("error", "Ошибка загрузки", 460, 450)],
        "edges": [("opened", "loading", "Запросить книги"),
                  ("loading", "displayed", "Данные получены"),
                  ("loading", "error", "Ошибка чтения"),
                  ("error", "loading", "Повторить"),
                  ("displayed", "final", "Завершить")],
    },
    {
        "name": "05 Поиск книги",
        "states": [("criteria", "Ввод условий поиска", 120, 230),
                   ("searching", "Выполнение поиска", 420, 230),
                   ("found", "Результаты найдены", 800, 140),
                   ("empty", "Совпадений нет", 800, 350),
                   ("error", "Показать ошибку", 420, 480)],
        "edges": [("criteria", "searching", "Запустить поиск"),
                  ("searching", "found", "[найдены]"),
                  ("searching", "empty", "[пусто]"),
                  ("searching", "error", "Ошибка"),
                  ("error", "criteria", "Повторить"),
                  ("found", "final", "Готово"),
                  ("empty", "final", "Готово")],
    },
    {
        "name": "06 Просмотр карточки книги",
        "states": [("selected", "Книга выбрана", 150, 230),
                   ("loading", "Загрузка карточки", 460, 230),
                   ("shown", "Карточка показана", 810, 230),
                   ("missing", "Книга не найдена", 460, 450)],
        "edges": [("selected", "loading", "Запросить сведения"),
                  ("loading", "shown", "[найдена]"),
                  ("loading", "missing", "[не найдена]"),
                  ("shown", "final", "Завершить"),
                  ("missing", "final", "Показать сообщение")],
    },
    {
        "name": "07 Бронирование книги",
        "states": [("selected", "Книга выбрана", 120, 230),
                   ("checking", "Проверка наличия", 410, 230),
                   ("creating", "Создание бронирования", 700, 230),
                   ("confirmed", "Бронирование подтверждено", 1010, 230),
                   ("unavailable", "Нет свободных экземпляров", 410, 450)],
        "edges": [("selected", "checking", "Запрос"),
                  ("checking", "creating", "[доступна]"),
                  ("checking", "unavailable", "[нет]"),
                  ("creating", "confirmed", "Создано"),
                  ("confirmed", "final", "Готово"),
                  ("unavailable", "final", "Отказ")],
    },
    {
        "name": "08 Выдача книги",
        "states": [("request", "Запрос на выдачу", 120, 230),
                   ("checking", "Поиск экземпляра", 410, 230),
                   ("registering", "Регистрация выдачи", 700, 230),
                   ("issued", "Книга выдана", 1010, 230),
                   ("unavailable", "Экземпляр недоступен", 410, 450)],
        "edges": [("request", "checking", "Проверить"),
                  ("checking", "registering", "[свободен]"),
                  ("checking", "unavailable", "[занят]"),
                  ("registering", "issued", "Создано"),
                  ("issued", "final", "Готово"),
                  ("unavailable", "final", "Отказ")],
    },
    {
        "name": "09 Возврат книги",
        "states": [("loan", "Активная выдача найдена", 120, 230),
                   ("checking", "Проверка выдачи", 410, 230),
                   ("returning", "Регистрация возврата", 700, 230),
                   ("returned", "Возврат зарегистрирован", 1010, 230),
                   ("error", "Выдача не активна", 410, 450)],
        "edges": [("loan", "checking", "Оформить возврат"),
                  ("checking", "returning", "[активна]"),
                  ("checking", "error", "[закрыта]"),
                  ("returning", "returned", "Сохранить"),
                  ("returned", "final", "Готово"),
                  ("error", "final", "Отказ")],
    },
]


def add_state_page(spec, index):
    page, graph = new_page(spec["name"], f"state-{index:02d}", 1900, 760)
    add_box(graph, "title", f"Диаграмма состояния — {spec['name'][3:]}",
            30, 15, 1000, 40,
            "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;"
            "fontSize=22;fontStyle=1;strokeColor=none;fillColor=none;")
    for state_id, label, x, y in spec["states"]:
        add_box(graph, state_id, label, round(x * 1.5), y, 215, 64)
    add_cell(graph, "initial", "", "ellipse;html=1;aspect=fixed;fillColor=#334155;"
             "strokeColor=#334155;", vertex=True,
             geometry={"x": "55", "y": "237", "width": "22", "height": "22",
                       "as": "geometry"})
    final_x, final_y = 1750, 249
    add_cell(graph, "final", "", "ellipse;html=1;aspect=fixed;fillColor=#FFFFFF;"
             "strokeColor=#334155;strokeWidth=2;", vertex=True,
             geometry={"x": str(final_x), "y": str(final_y), "width": "26",
                       "height": "26", "as": "geometry"})
    add_cell(graph, "final-inner", "", "ellipse;html=1;aspect=fixed;fillColor=#334155;"
             "strokeColor=#334155;", vertex=True,
             geometry={"x": str(final_x + 7), "y": str(final_y + 7), "width": "12",
                       "height": "12", "as": "geometry"})
    state_for_initial = spec["states"][0][0]
    add_edge(graph, "transition-initial", "initial", state_for_initial, "",
             "edgeStyle=orthogonalEdgeStyle;html=1;endArrow=block;endFill=1;"
             "strokeColor=#52657D;")
    for edge_index, (source, target, label) in enumerate(spec["edges"], start=1):
        add_edge(graph, f"transition-{edge_index}", source, target, label)
    add_box(graph, "legend", "Чёрный круг — начальное состояние. Двойной круг — конечное состояние.",
            55, 690, 1250, 42,
            "text;html=1;whiteSpace=wrap;align=left;verticalAlign=middle;"
            "fontSize=12;strokeColor=none;fillColor=none;")
    return page


state_pages = [add_state_page(spec, index)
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
add_edge(graph, "rel-role-user", "role", "user", "1 — 0..*", association_style)
add_edge(graph, "rel-book-copy", "book", "copy", "1 — 0..*", association_style)

add_box(graph, "legend", "Обозначения. «PK» — первичный ключ. «FK» — внешний ключ. «+» — public, «-» — private.",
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
