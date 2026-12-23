# Практическое задание №2

## WPF-приложение «Библиотечный каталог»

### Диаграмма Use Case

Диаграмма описывает взаимодействие читателя и библиотекаря с каталогом. Исходная диаграмма сохранена без изменений.

![Диаграмма Use Case приложения «Библиотечный каталог»](docs/use-case-diagram.png)

Редактируемый исходник находится в [use-case-diagram.drawio](docs/use-case-diagram.drawio), версия для печати — в [use-case-diagram.pdf](docs/use-case-diagram.pdf).

### Диаграмма классов

![Диаграмма классов библиотеки](docs/class-diagram.png)

Исходник Draw.io находится в [class-diagram.drawio](docs/class-diagram.drawio). Также доступны [PDF](docs/class-diagram.pdf) и [SVG](docs/class-diagram.svg).

### Диаграммы последовательности

Подготовлены сценарии добавления, редактирования и удаления книги, просмотра каталога и карточки, поиска, бронирования, выдачи и возврата.

![Диаграмма последовательности для добавления книги](docs/sequence-diagrams-preview.png)

Все девять сценариев собраны в [sequence-diagrams.drawio](docs/sequence-diagrams.drawio) и [sequence-diagrams.pdf](docs/sequence-diagrams.pdf). Отдельные исходники Draw.io находятся в [diagrams](diagrams/).

### Диаграммы состояний

Диаграммы показывают состояния объектов и переходы в тех же девяти сценариях.

![Диаграмма состояний для добавления книги](docs/state-diagrams-preview.png)

Все сценарии собраны в [state-diagrams.drawio](docs/state-diagrams.drawio) и [state-diagrams.pdf](docs/state-diagrams.pdf). Отдельные исходники Draw.io находятся в [diagrams](diagrams/).

### Пересборка исходников

Сначала создаются общие исходники диаграмм, затем они разделяются на отдельные диаграммы по сценариям.

```powershell
py _build_diagrams.py
py build_library_diagrams.py
```
