from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt


ROOT = Path(__file__).parent
DOCS = ROOT / "docs"


TXT_REPORT = """ОТЧЁТ О ПРОДЕЛАННОЙ РАБОТЕ
по репозиторию library-catalog-wpf

Авторы: Кудряшов Артем, Сироткин Дмитрий
Преподаватель: Титов Михаил Александрович
Учебное заведение: Колледж ТОП
Город: Кострома

1. Исходное состояние репозитория

В репозитории library-catalog-wpf размещены материалы практического задания № 2 по WPF-приложению «Библиотечный каталог». В составе проекта находятся исходники Draw.io, PDF- и графические представления диаграмм, README.md и Python-скрипты пересборки. Исходных файлов WPF-приложения с расширениями .cs, .xaml, .csproj и .sln в проверенном дереве нет, поэтому отчёт описывает подготовленные проектные материалы и архитектурную модель.

До доработки в репозитории были представлены диаграмма вариантов использования, диаграмма классов, девять диаграмм последовательности и девять диаграмм состояний. В исходном комплекте отсутствовали отдельные ER-диаграмма и диаграмма развёртывания.

2. Исправление диаграмм состояний

Девять сценариев сохранены: добавление, редактирование и удаление книги, просмотр каталога, поиск, просмотр карточки, бронирование, выдача и возврат. Каждый сценарий перестроен сверху вниз. Основные состояния теперь образуют вертикальный маршрут, а ветвления вынесены в отдельные направляющие.

В ромбах оставлены только графические обозначения условия. Исходы «да», «нет», «корректно», «ошибка», «найдены» и другие варианты подписаны на переходах. Для возврата после ошибки проложены отдельные маршруты. В сценарии просмотра каталога показаны fork/join для параллельной загрузки списка книг и сведений о наличии.

3. Проверка диаграмм последовательности

Проверено соответствие девяти диаграмм последовательности тем же девяти сценариям. На каждой диаграмме выделены библиотекарь или читатель, окно WPF, ViewModel, сервис предметной области, репозиторий и база данных. Линии жизни участников идут пунктиром, вызовы направлены к получателю, ответы показаны обратными пунктирными сообщениями. Нумерация сообщений отражает порядок действий пользователя, валидации и операций с данными.

4. Добавленные диаграммы

Добавлена ER-диаграмма. В ней показаны сущности Role, User, Book, BookCopy, Reservation и Loan, первичные и внешние ключи, а также связи один-ко-многим.

Добавлена диаграмма развёртывания. Она показывает рабочую станцию пользователя, WPF-клиент LibraryCatalog.exe, слои MVVM и сервисов, репозиторий, сервер данных и базу библиотечного каталога. В примечании отмечено, что конкретная СУБД и сетевые параметры в репозитории не заданы.

5. Подготовленные файлы

Редактируемые исходники находятся в папках diagrams и docs. Многостраничные исходники расположены в docs/state-diagrams.drawio и docs/sequence-diagrams.drawio. Для новых ER- и deployment-диаграмм добавлены исходники Draw.io, PNG-превью и PDF-файлы. Скрипт build_project_diagrams.py пересобирает вертикальные диаграммы состояний, ER-диаграмму и диаграмму развёртывания. Скрипт render_diagrams.py формирует SVG-версии для проверки и экспорта.

6. Отчётность

Подготовлен настоящий текстовый отчёт о проделанной работе. Также создан Word-документ «Отчёт о курсовой работе», содержащий титульный лист и первый раздел с анализом предметной области, ролями пользователей, требованиями, сценариями, моделью данных и архитектурой.

7. Итог

Комплект диаграмм приведён к единому набору из девяти сценариев. Замечания по вертикальному расположению диаграмм состояний, пустым ромбам и подписям условий на переходах учтены. ER-диаграмма и диаграмма развёртывания добавлены. Изменения, исходники отчётов и Word-документ подготовлены для коммита в репозиторий library-catalog-wpf.
"""


def set_cell_text(cell, text: str, bold: bool = False) -> None:
    cell.text = ""
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def shade_cell(cell, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    properties.append(shading)


def add_page_number(paragraph) -> None:
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    field_begin = OxmlElement("w:fldChar")
    field_begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = "PAGE"
    field_end = OxmlElement("w:fldChar")
    field_end.set(qn("w:fldCharType"), "end")
    run._r.append(field_begin)
    run._r.append(instruction)
    run._r.append(field_end)


def configure_document(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)
    styles = document.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)
    normal.paragraph_format.first_line_indent = Cm(1.25)
    normal.paragraph_format.line_spacing = 1.5
    for name, size in (("Title", 20), ("Heading 1", 16), ("Heading 2", 14)):
        style = styles[name]
        style.font.name = "Times New Roman"
        style.font.size = Pt(size)
        style.font.bold = True
    add_page_number(section.footer.paragraphs[0])


def add_body(document: Document, text: str) -> None:
    paragraph = document.add_paragraph(text)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def add_bullet(document: Document, text: str) -> None:
    paragraph = document.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.left_indent = Cm(1.25)
    paragraph.paragraph_format.first_line_indent = Cm(0)
    paragraph.add_run(text)


def add_picture(document: Document, name: str, caption: str, width: float = 6.2) -> None:
    path = DOCS / name
    if not path.exists():
        return
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(path), width=Inches(width))
    caption_paragraph = document.add_paragraph(caption)
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph.runs[0].italic = True
    caption_paragraph.runs[0].font.size = Pt(11)


def make_docx() -> Path:
    document = Document()
    configure_document(document)

    cover = document.add_paragraph()
    cover.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cover.paragraph_format.space_before = Cm(1)
    cover.add_run("КОЛЛЕДЖ ТОП\n").bold = True
    cover.add_run("г. Кострома\n\n")
    cover.add_run("ОТЧЁТ О КУРСОВОЙ РАБОТЕ\n").bold = True
    cover.add_run("по теме\n")
    cover.add_run("«Разработка и документирование WPF-приложения\n«Библиотечный каталог»»\n\n").bold = True
    cover.add_run("Раздел 1. Анализ предметной области и постановка задачи\n\n")
    cover.add_run("Выполнили:\nКудряшов Артем\nСироткин Дмитрий\n\n")
    cover.add_run("Преподаватель:\nТитов Михаил Александрович\n\n\n")
    cover.add_run("Кострома, 2026")
    document.add_page_break()

    document.add_heading("Содержание", level=1)
    for item in [
        "1. Анализ предметной области и постановка задачи",
        "1.1. Назначение системы",
        "1.2. Пользователи и границы системы",
        "1.3. Функциональные требования",
        "1.4. Сценарии использования",
        "1.5. Информационная модель",
        "1.6. Архитектура решения",
        "1.7. Вывод по разделу",
    ]:
        p = document.add_paragraph(item)
        p.paragraph_format.first_line_indent = Cm(0)
    document.add_page_break()

    document.add_heading("1. Анализ предметной области и постановка задачи", level=1)
    add_body(document, "Первый раздел посвящён анализу предметной области библиотеки и формированию требований к проектной модели WPF-приложения «Библиотечный каталог». В репозитории подготовлены редактируемые диаграммы Draw.io и их печатные представления. Они фиксируют состав сущностей, роли пользователей, последовательности операций и размещение компонентов.")

    document.add_heading("1.1. Назначение системы", level=2)
    add_body(document, "Система предназначена для хранения библиографических сведений, учёта физических экземпляров и поддержки операций обслуживания читателей. Каталог должен позволять находить книгу по условиям поиска, открывать карточку издания, оформлять бронирование, выдавать экземпляр и регистрировать его возврат. Библиотекарь дополнительно управляет записями книг и контролирует корректность ISBN.")
    add_body(document, "Цель проектирования состоит в том, чтобы описать устойчивые пользовательские сценарии и связи данных до реализации интерфейса и прикладных сервисов. Диаграммы задают единый словарь предметной области и помогают согласовать будущие классы, операции репозитория и структуру базы данных.")

    document.add_heading("1.2. Пользователи и границы системы", level=2)
    add_body(document, "В проектной модели выделены две основные роли. Читатель просматривает каталог, ищет книги, открывает карточки, бронирует доступные издания, получает книгу и возвращает её. Библиотекарь выполняет операции читателя и управляет записями каталога: добавляет, редактирует и удаляет книги.")
    add_bullet(document, "Пользовательский интерфейс представлен окном WPF и командами ViewModel.")
    add_bullet(document, "Прикладные операции вынесены в BookCatalogService, ReservationService и LoanService.")
    add_bullet(document, "Хранение и запросы к данным выполняются через репозиторий и базу библиотечного каталога.")
    add_bullet(document, "СУБД, сетевой адрес и конкретная технология доступа к данным в репозитории не зафиксированы, поэтому они относятся к следующему этапу реализации.")

    document.add_heading("1.3. Функциональные требования", level=2)
    table = document.add_table(rows=1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    headers = ["№", "Требование", "Роль", "Сценарий"]
    for cell, header in zip(table.rows[0].cells, headers):
        set_cell_text(cell, header, bold=True)
        shade_cell(cell, "D9EAF7")
    rows = [
        ("1", "Добавить книгу после проверки обязательных полей и уникальности ISBN", "Библиотекарь", "Добавление книги"),
        ("2", "Изменить данные выбранной книги и сохранить корректные значения", "Библиотекарь", "Редактирование книги"),
        ("3", "Удалить запись только после подтверждения пользователя", "Библиотекарь", "Удаление книги"),
        ("4", "Загрузить каталог и сведения о наличии экземпляров", "Читатель, библиотекарь", "Просмотр каталога"),
        ("5", "Найти книги по заданным условиям и показать результат", "Читатель, библиотекарь", "Поиск книги"),
        ("6", "Открыть карточку книги или сообщение об отсутствии записи", "Читатель, библиотекарь", "Просмотр карточки"),
        ("7", "Создать бронирование при наличии доступного экземпляра", "Читатель", "Бронирование книги"),
        ("8", "Оформить выдачу свободного экземпляра", "Библиотекарь", "Выдача книги"),
        ("9", "Зарегистрировать возврат активной выдачи", "Библиотекарь", "Возврат книги"),
    ]
    for row in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, row):
            set_cell_text(cell, value)
    document.add_page_break()

    document.add_heading("1.4. Сценарии использования", level=2)
    add_body(document, "В комплекте проекта каждому сценарию соответствует диаграмма последовательности и диаграмма состояний. Такое соответствие позволяет рассматривать один поток с двух сторон. Диаграмма последовательности фиксирует сообщения между участниками, а диаграмма состояний показывает жизненный цикл операции, проверки и альтернативные исходы.")
    add_body(document, "После доработки диаграммы состояний имеют вертикальную компоновку. Условия не размещаются внутри ромбов. На переходах указаны исходы ветвления, например [да], [нет], [корректно], [ошибка], [найдены] и [пусто]. В сценарии просмотра каталога параллельные действия получения книг и проверки наличия соединены fork/join.")
    add_picture(document, "state-diagrams-preview.png", "Рисунок 1 — обновлённая диаграмма состояний для сценария добавления книги")
    add_body(document, "Для каждого сценария предусмотрено завершение успешного пути. При ошибке ввода или отсутствии требуемого объекта предусмотрен отдельный переход к сообщению пользователю. При отмене операции поток завершается без изменения каталога.")

    document.add_heading("1.5. Информационная модель", level=2)
    add_body(document, "Информационная модель содержит шесть основных сущностей. Role описывает набор прав, User хранит сведения о читателе или библиотекаре, Book содержит библиографическое описание, а BookCopy — физический экземпляр с инвентарным номером. Reservation связывает пользователя с книгой до выдачи. Loan фиксирует выдачу экземпляра, срок возврата и фактическую дату возврата.")
    add_picture(document, "er-diagram.png", "Рисунок 2 — ER-диаграмма библиотечного каталога")
    add_body(document, "Связи между сущностями имеют тип один-ко-многим. Одна роль может быть назначена нескольким пользователям, книга может иметь несколько экземпляров, а пользователь может создавать несколько бронирований и получать несколько выдач. Внешние ключи Reservation и Loan связывают операции с пользователем и объектами каталога.")

    document.add_heading("1.6. Архитектура решения", level=2)
    add_body(document, "Проектная архитектура разделена на пользовательский интерфейс, ViewModel, прикладные сервисы, репозиторий и хранилище данных. Такое разделение соответствует подходу MVVM и уменьшает зависимость представлений от деталей хранения. BookCatalogService отвечает за операции каталога и проверку ISBN, ReservationService — за доступность и бронирование, LoanService — за выдачу и возврат.")
    add_picture(document, "deployment-diagram.png", "Рисунок 3 — диаграмма развёртывания проектного варианта")
    add_body(document, "Диаграмма развёртывания показывает рабочую станцию с WPF-клиентом и отдельный узел хранения. Конкретная СУБД и сетевые параметры в исходном репозитории не заданы, поэтому схема фиксирует логическое размещение компонентов и границы ответственности.")

    document.add_heading("1.7. Вывод по разделу", level=2)
    add_body(document, "В первом разделе определены участники и границы приложения, сформулированы функциональные требования и согласованы девять пользовательских сценариев. Исправленные диаграммы состояний описывают вертикальные маршруты и альтернативные переходы без подписей внутри ромбов. ER-диаграмма задаёт структуру данных, а диаграмма развёртывания связывает WPF-клиент с сервисами, репозиторием и базой каталога. Полученный комплект может использоваться как основа для реализации классов, окон и операций хранения в следующем разделе курсовой работы.")

    output = DOCS / "Отчет_о_курсовой_работе_раздел_1.docx"
    document.core_properties.title = "Отчёт о курсовой работе — раздел 1"
    document.core_properties.author = "Кудряшов Артем, Сироткин Дмитрий"
    document.core_properties.subject = "Библиотечный каталог"
    document.save(output)
    return output


if __name__ == "__main__":
    (DOCS / "Отчет_о_проделанной_работе.txt").write_text(TXT_REPORT, encoding="utf-8")
    print(make_docx())
