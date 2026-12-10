// Structured, bilingual teaching blocks. Keep block rendering data-safe: content is inserted as text nodes.
const B = (ru, en) => ({ ru, en });
export const curriculum = [
  {
    title: B("От сырого CSV к ответу", "From raw CSV to an answer"), visual: "pipeline",
    goal: B(["Сформулировать вопрос к данным", "Назвать строку, столбец и наблюдение", "Проверить размер и типы до очистки"], ["Frame a question", "Name a row, column and observation", "Inspect shape and types before cleaning"]),
    case: B("Кофейня в Алматы сравнивает продажи баурсаков по дням, чтобы планировать закупки. Одна строка — продажа; количество и день — признаки.", "A café in Almaty compares baursak sales by day to plan orders. One row is a sale; quantity and day are features."),
    terms: [
      ["Dataset", "Набор записей для анализа.", "Таблица с фактами, которые мы собрали.", "Появляются строки наблюдений."],
      ["Observation", "Одна единица, описанная строкой.", "Один заказ или один студент.", "Подсвечивается одна строка."],
      ["Feature", "Измеряемое свойство наблюдения.", "Столбец, который что-то описывает.", "Столбцы получают названия."],
      ["Wrangling", "Подготовка данных к анализу.", "Привести хаос к форме, где можно отвечать.", "Путь raw → clean → insight."],
    ],
    snippets: [
      ["Счёт продаж", "orders = [3, 5, 2, 8, 4]\nprint(\"Всего продано:\", sum(orders))\nprint(\"Среднее за день:\", sum(orders) / len(orders))"],
      ["Проверка вопроса", "sales = {\"баурсак\": 31, \"салат\": 12, \"суп\": 24}\nbusiest = max(sales, key=sales.get)\nprint(busiest, sales[busiest])"],
    ],
    quiz: ["Для чего сначала формулируют вопрос?", "Чтобы выбрать нужные данные и способ проверки", "Чтобы сразу удалить лишние строки"],
    tasks: ["Посчитай сумму и среднее пятидневных продаж.", "Определи, какие поля нужны, чтобы сравнить два филиала.", "Сформулируй вопрос, на который нельзя ответить этими данными."],
    next: B("Дальше — табличные объекты pandas.", "Next: pandas table objects."),
  },
  {
    title: B("Pandas: Series, DataFrame и индексы", "Pandas: Series, DataFrame and indexes"), visual: "table",
    goal: B(["Создать Series и DataFrame", "Выбрать колонку по имени", "Отфильтровать строки условием"], ["Create a Series and DataFrame", "Select a named column", "Filter rows with a condition"]),
    case: B("Ведомость группы: одна строка — студент, столбцы — имя, город и балл. Куратор хочет найти студентов с баллом выше 80.", "A class gradebook has one student per row and columns for name, city and score. An advisor needs scores above 80."),
    terms: [
      ["Series", "Одномерная колонка с метками.", "Один столбец таблицы.", "Выделяется одна колонка."], ["DataFrame", "Двумерная таблица pandas.", "Вся таблица с названиями строк и полей.", "Собираются строки и колонки."], ["Index", "Метки строк для выбора и выравнивания.", "Адрес каждой записи.", "Индексы меняются местами."], ["Boolean mask", "Массив True/False для фильтрации.", "Сито, пропускающее подходящие строки.", "Строки исчезают по условию."],
    ],
    snippets: [["Series", "scores = [78, 92, 85, 67]\npassing = [score for score in scores if score >= 80]\nprint(passing)"], ["Строки и фильтр", "students = [{\"name\": \"Aruzhan\", \"score\": 92}, {\"name\": \"Dias\", \"score\": 78}]\nfor row in students:\n    if row[\"score\"] >= 80:\n        print(row[\"name\"], row[\"score\"])" ]],
    quiz: ["Что вернёт students['score'] в pandas?", "Series с баллами", "Все строки без фильтра"],
    tasks: ["Создай таблицу из имён и оценок.", "Выведи только оценки выше 80.", "Объясни разницу между выбором колонки и строки."], next: B("Теперь загрузим данные из файлов.", "Next: read files into a table."),
  },
  {
    title: B("Читаем CSV, Excel и messy-файлы", "Read CSV, Excel and messy files"), visual: "pipeline",
    goal: B(["Выбрать способ чтения CSV и Excel", "Найти разделитель и кодировку", "Проверить пропущенные или лишние строки"], ["Choose CSV and Excel readers", "Detect delimiters and encoding", "Check missing and extra rows"]),
    case: B("Онлайн-магазин выгружает заказы в CSV, а склад — остатки в Excel. Перед объединением аналитик сверяет число строк, заголовки и форматы дат.", "An online shop exports orders to CSV and warehouse stock to Excel. Before joining them, an analyst checks row counts, headers and date formats."),
    terms: [["Ingestion", "Загрузка данных из источника в программу.", "Перенести таблицу в Python.", "Файл становится таблицей."], ["Delimiter", "Символ, разделяющий поля CSV.", "Запятая или точка с запятой между ячейками.", "Разделители раздвигают столбцы."], ["Encoding", "Правило хранения букв в файле.", "Причина, почему вместо ә появляются кракозябры.", "Байты складываются в буквы."], ["Schema", "Ожидаемые поля и типы данных.", "План формы таблицы.", "Поля выстраиваются в схему."]],
    snippets: [["Проверка CSV-строк", "from io import StringIO\nimport csv\ntext = \"city;orders\\nAlmaty;12\\nAstana;9\"\nrows = list(csv.DictReader(StringIO(text), delimiter=\";\"))\nprint(rows)"], ["Безопасный просмотр", "rows = [{\"date\": \"2026-03-01\", \"amount\": \"1200\"}, {\"date\": \"2026-03-02\", \"amount\": \"900\"}]\nprint(\"rows:\", len(rows))\nprint(\"columns:\", list(rows[0]))\nprint(\"amount type:\", type(rows[0][\"amount\"]).__name__)" ]],
    quiz: ["CSV открылся одним столбцом. Что проверить первым?", "Разделитель полей", "Цвет диаграммы"], tasks: ["Загрузи CSV и выведи первые пять строк.", "Проверь разделитель `,` и `;`.", "Сверь число строк до и после загрузки."], next: B("Сначала найдём дефекты, затем исправим.", "Next: identify data-quality problems."),
  },
  {
    title: B("Cleaning: пропуски, дубликаты и типы", "Cleaning: missing values, duplicates and types"), visual: "missing",
    goal: B(["Посчитать пропуски и дубликаты", "Различать ноль и неизвестное значение", "Выбрать и обосновать обработку выброса"], ["Count missing values and duplicates", "Distinguish zero from unknown", "Choose and justify outlier handling"]),
    case: B("В опросе поездок часть цен пустая, часть записана текстом `1 500 ₸`, один тариф — 150 000 ₸. Нельзя заменять все пропуски нулём.", "A travel survey has blank fares, text values like `1,500 KZT`, and one fare of 150,000 KZT. Missing values are not automatically zero."),
    terms: [["Missing value", "Отсутствующее или неизвестное значение.", "Мы не знаем ответ; это не равно 0.", "Пустая ячейка помечается отдельно."], ["Duplicate", "Повтор записи по выбранному ключу.", "Заказ случайно попал дважды.", "Совпавшие строки накладываются."], ["Type conversion", "Преобразование текста в числовой/датовый тип.", "Сделать `1500` числом, а не надписью.", "Символы превращаются в числовую шкалу."], ["Outlier", "Редкое значение, далеко от основной массы.", "Очень высокий тариф: ошибка или VIP-маршрут?", "Точка оказывается далеко от группы."]],
    snippets: [["Чистка пропусков", "raw = [\"Almaty\", \" Almaty \", None, \"Astana\", \"\"]\nclean = [value.strip().title() for value in raw if value and value.strip()]\nprint(clean)"], ["Дубликаты и выбросы", "fares = [900, 1200, 1200, 1500, 150000]\nunique_fares = sorted(set(fares))\nprint(\"unique:\", unique_fares)\nprint(\"median:\", sorted(fares)[len(fares)//2])" ]],
    quiz: ["Что означает пустая ячейка цены?", "Цена неизвестна; нужно исследовать причину", "Цена точно равна нулю"], tasks: ["Посчитай пропуски в каждом поле.", "Удали дубликаты по ID заказа и сравни количество строк.", "Проверь выброс 150 000 ₸ и напиши, удалять ли его."], next: B("Чистые данные можно преобразовать для ответа.", "Next: transform clean data."),
  },
  {
    title: B("Transform: фильтруем, выбираем, создаём", "Transform: filter, select and create columns"), visual: "transform",
    goal: B(["Отобрать строки по нескольким условиям", "Создать вычисляемый столбец", "Сохранить исходную таблицу для проверки"], ["Filter rows with multiple conditions", "Create a calculated column", "Preserve the source for validation"]),
    case: B("Маркетплейс считает выручку после скидки и сравнивает только заказы Алматы за март.", "A marketplace calculates revenue after discount and compares only March orders in Almaty."),
    terms: [["Filter", "Оставить строки, подходящие условию.", "Сито для нужных заказов.", "Строки просеиваются."], ["Select", "Выбрать нужные поля.", "Оставить колонки для задачи.", "Нужные столбцы выходят вперёд."], ["Derived column", "Поле, вычисленное из других полей.", "Цена после скидки.", "Столбец рассчитывается на каждой строке."], ["Apply", "Применить функцию к элементам или строкам.", "Одинаковое правило для каждого заказа.", "Функция проходит по строкам." ]],
    snippets: [["Доход после скидки", "orders = [{\"price\": 12000, \"discount\": 0.1}, {\"price\": 8000, \"discount\": 0.0}]\nfor order in orders:\n    order[\"net\"] = round(order[\"price\"] * (1 - order[\"discount\"]))\nprint(orders)"], ["Фильтр по городу", "orders = [{\"city\": \"Almaty\", \"amount\": 12000}, {\"city\": \"Astana\", \"amount\": 9000}]\nalmaty = [row for row in orders if row[\"city\"] == \"Almaty\"]\nprint(almaty)" ]],
    quiz: ["Почему лучше не менять исходный столбец?", "Чтобы сравнить результат с оригиналом", "Потому что Python запрещает вычисления"], tasks: ["Отфильтруй заказы суммой больше 10 000 ₸.", "Создай поле `net_price` с учётом скидки.", "Сверь итоговую выручку с исходной."], next: B("Когда строк много — группируем и считаем.", "Next: aggregate groups."),
  },
  {
    title: B("Groupby и агрегация", "Groupby and aggregation"), visual: "groupby",
    goal: B(["Разбить строки на группы", "Посчитать сумму, среднее и количество", "Сравнить итоги с общим итогом"], ["Split rows into groups", "Calculate sum, mean and count", "Reconcile group totals to the grand total"]),
    case: B("Кафе объединяет продажи по филиалу и дню недели, чтобы увидеть, где в пятницу не хватает выпечки.", "A café groups sales by branch and weekday to see where pastries run short on Fridays."),
    terms: [["Groupby", "Разбить таблицу на группы по значению.", "Сложить похожие покупки в стопки.", "Строки собираются в цветные группы."], ["Aggregate", "Свести группу к числу: sum, mean, count.", "Посчитать итог группы.", "Каждая стопка превращается в итог."], ["Group key", "Поле, определяющее группу.", "Город или день недели.", "Одинаковые метки соединяются."], ["Granularity", "Уровень детализации результата.", "Итог на заказ, день или месяц.", "Масштаб сводки меняется." ]],
    snippets: [["Сводка продаж", "sales = [{\"branch\": \"Almaty\", \"day\": \"Fri\", \"amount\": 120000}, {\"branch\": \"Almaty\", \"day\": \"Fri\", \"amount\": 80000}, {\"branch\": \"Astana\", \"day\": \"Fri\", \"amount\": 90000}]\ntotals = {}\nfor row in sales:\n    key = (row[\"branch\"], row[\"day\"])\n    totals[key] = totals.get(key, 0) + row[\"amount\"]\nprint(totals)"], ["Проверка итога", "groups = {\"Food\": [900, 1200], \"Books\": [650, 400]}\nfor name, values in groups.items():\n    print(name, sum(values), round(sum(values) / len(values), 1))\nprint(\"grand total:\", sum(sum(v) for v in groups.values()))" ]],
    quiz: ["Что делает `groupby('city').sum()`?", "Суммирует выбранные меры внутри каждого города", "Сортирует города по алфавиту"], tasks: ["Сгруппируй траты по категории.", "Добавь средний чек и количество заказов.", "Убедись, что суммы групп равны общей сумме."], next: B("Данные из разных файлов соединим по ключу.", "Next: join separate tables by a key."),
  },
  {
    title: B("Merge, join и concatenate", "Merge, join and concatenate"), visual: "join",
    goal: B(["Выбрать общий ключ", "Сравнить left/right/inner join", "Найти несопоставленные записи"], ["Choose a shared key", "Compare left, right and inner joins", "Find unmatched records"]),
    case: B("Реестр студентов и файл оценок связываются по student_id. Имена не годятся как ключ: в одном файле может быть опечатка.", "A student registry and a grade file are linked by student_id. Names are poor keys because they can be misspelled."),
    terms: [["Primary key", "Уникально идентифицирует запись.", "У каждого студента свой ID.", "ID связывается с одной карточкой."], ["Foreign key", "Ссылка на запись в другой таблице.", "Указывает на ID связанной таблицы.", "Нити соединяют соответствующие строки."], ["Merge/join", "Сопоставить строки по ключу.", "Склеить сведения об одном объекте.", "Два набора строк сходятся."], ["Concatenate", "Сложить таблицы друг под другом/рядом.", "Объединить январские и февральские выгрузки.", "Таблицы выстраиваются в стопку." ]],
    snippets: [["Сопоставление по ID", "students = {\"S101\": \"Aruzhan\", \"S102\": \"Dias\"}\ngrades = {\"S101\": 92, \"S103\": 75}\nfor sid, name in students.items():\n    print(sid, name, grades.get(sid, \"нет оценки\"))"], ["Найти потери", "left_ids = {\"S101\", \"S102\", \"S103\"}\nright_ids = {\"S101\", \"S103\", \"S104\"}\nprint(\"unmatched left:\", left_ids - right_ids)\nprint(\"unmatched right:\", right_ids - left_ids)" ]],
    quiz: ["Какой ключ надёжнее для таблицы студентов?", "Уникальный student_id", "Имя и фамилия"], tasks: ["Объедини два файла по ID студента.", "Покажи ID без пары с каждой стороны.", "Объясни, чем `concat` отличается от `merge`."], next: B("Широкую таблицу развернём в длинную.", "Next: reshape wide data into long form."),
  },
  {
    title: B("Reshape: wide ↔ long", "Reshape: wide ↔ long"), visual: "reshape",
    goal: B(["Отличать wide и long", "Применить идею melt и pivot", "Проверить уникальность комбинаций"], ["Distinguish wide and long layouts", "Use the idea of melt and pivot", "Check uniqueness of key combinations"]),
    case: B("Опрос о погоде содержит отдельные колонки температуры за утро, день и вечер. Для графика удобнее колонка `time_of_day` и колонка `temperature`.", "A weather survey has separate morning, afternoon and evening columns. A chart is easier with `time_of_day` and `temperature` columns."),
    terms: [["Wide format", "Много измерений расположено в отдельных колонках.", "Каждый месяц — своя колонка.", "Колонки раздвигаются."], ["Long format", "Измерения записаны отдельными строками.", "Месяц и значение — пара полей.", "Колонки поворачиваются в строки."], ["Melt", "Преобразовать wide в long.", "Собрать колонки в одну колонку-значение.", "Столбцы складываются вниз."], ["Pivot", "Развернуть long в wide.", "Разложить категории по разным столбцам.", "Строки раскрываются в колонки." ]],
    snippets: [["Идея melt", "wide = {\"city\": \"Almaty\", \"Mon\": 12, \"Tue\": 15, \"Wed\": 9}\nlong = [{\"city\": wide[\"city\"], \"day\": day, \"rides\": wide[day]} for day in [\"Mon\", \"Tue\", \"Wed\"]]\nprint(long)"], ["Пивот вручную", "long = [{\"day\": \"Mon\", \"rides\": 12}, {\"day\": \"Tue\", \"rides\": 15}]\nwide = {row[\"day\"]: row[\"rides\"] for row in long}\nprint(wide)" ]],
    quiz: ["Что удобнее для графика по времени суток?", "Long: отдельные поля time и value", "Wide: отдельная колонка для каждого дня"], tasks: ["Разверни колонки Jan/Feb/Mar в строки.", "Преобразуй длинную таблицу обратно через pivot.", "Найди дубли ключа, которые помешают pivot."], next: B("Подготовим визуализацию и проверим, что она говорит.", "Next: visualize and interpret."),
  },
  {
    title: B("Matplotlib, Seaborn и выбор графика", "Matplotlib, Seaborn and chart choice"), visual: "chart",
    goal: B(["Подобрать график под вопрос", "Подписать единицы и период", "Отличать связь от причинности"], ["Match the chart to the question", "Label units and time period", "Distinguish association from causation"]),
    case: B("Город сравнивает время ожидания автобуса и пассажиропоток. Линия покажет изменение во времени, столбцы — сравнение маршрутов.", "A city compares bus wait times and ridership. A line shows change over time; bars compare routes."),
    terms: [["Figure/Axes", "Общий холст и области построения Matplotlib.", "Figure — лист, Axes — график на нём.", "Оси появляются внутри листа."], ["Distribution", "Как значения распределены по диапазону.", "Частые и редкие значения.", "Набор точек строит форму."], ["Correlation", "Насколько две величины меняются вместе.", "Связь не доказывает причину.", "Точки наклоняются облаком."], ["Scale", "Интервал и единицы оси.", "Неправильный масштаб искажает впечатление.", "Ось растягивается и сжимается." ]],
    snippets: [["Выбор графика", "routes = {\"12\": 8, \"25\": 14, \"40\": 11}\nprint(\"longest wait route:\", max(routes, key=routes.get))\nprint(\"average wait:\", sum(routes.values()) / len(routes))"], ["Проверка распределения", "wait_min = [4, 5, 6, 6, 7, 18]\nprint(\"median:\", sorted(wait_min)[len(wait_min)//2])\nprint(\"range:\", min(wait_min), \"to\", max(wait_min))" ]],
    quiz: ["Как показать изменение продаж по дням?", "Линейный график с датой по оси X", "Круговая диаграмма для каждого часа"], tasks: ["Построй bar chart продаж по филиалам.", "Построй line chart посещений по датам.", "Добавь заголовок, единицы и подписи осей."], next: B("Финал: превратим графики в убедительную историю.", "Next: turn charts into a clear story."),
  },
  {
    title: B("Data story и обзор Tableau", "Data story and Tableau overview"), visual: "story",
    goal: B(["Сформулировать подтверждённый insight", "Назвать ограничение данных", "Предложить действие, связанное с выводом"], ["State a supported insight", "Name a data limitation", "Recommend an action tied to evidence"]),
    case: B("Координатор дебатного клуба видит, что регистрации растут после коротких видео. Он показывает недельный тренд, сезонность и не утверждает, что видео единственная причина.", "A debate-club coordinator sees registrations rise after short videos. They show the weekly trend and avoid claiming video is the only cause."),
    terms: [["Insight", "Вывод, поддержанный данными.", "Не догадка, а проверяемое наблюдение.", "Данные подсвечивают вывод."], ["Narrative", "Порядок: вопрос, доказательство, смысл.", "Провести читателя от проблемы к решению.", "Карточки складываются в историю."], ["Dashboard", "Связанный набор визуализаций для решения.", "Одна панель с фильтрами и ответами.", "Графики соединяются фильтром."], ["Limitation", "Что данные не позволяют доказать.", "Честно сказать, чего мы не знаем.", "Часть неизвестного остаётся видимой." ]],
    snippets: [["Формулируем insight", "registrations = {\"Week 1\": 18, \"Week 2\": 26, \"Week 3\": 31}\nbest_week = max(registrations, key=registrations.get)\nprint(f\"Peak sign-ups: {registrations[best_week]} in {best_week}.\")"], ["Подготовка вывода", "waste_kg = {\"Mon\": 12, \"Tue\": 9, \"Wed\": 15, \"Thu\": 8}\nday = max(waste_kg, key=waste_kg.get)\nprint(\"Finding:\", day, waste_kg[day], \"kg\")\nprint(\"Next: check whether the pattern repeats.\")" ]],
    quiz: ["Какой вывод честнее?", "В эту неделю больше регистраций; причина требует проверки", "Видео точно вызвало рост регистраций"], tasks: ["Собери мини-dashboard из двух графиков и фильтра.", "Напиши finding, evidence, limitation и next step.", "Укажи, какое дополнительное поле поможет проверить причинность."], next: B("Ты прошёл путь от таблицы к аргументу. Выбери следующий датасет и начни новый проект.", "You moved from a table to an argument. Choose another dataset and start a new project."),
  },
];

export function localized(value, language = "ru") {
  return value && typeof value === "object" && !Array.isArray(value) ? (value[language] || value.ru || value.en || "") : value;
}

const termsEn = {
  "Dataset": ["A collection of records prepared for analysis.", "A table of facts collected for a question."],
  "Observation": ["One unit represented by a row.", "One order or one student."],
  "Feature": ["A measured property of an observation.", "A column that describes something."],
  "Wrangling": ["Preparing raw data to answer a question.", "Turning messy inputs into a usable shape."],
  "Series": ["A labelled one-dimensional pandas array.", "One named table column."],
  "DataFrame": ["A two-dimensional labelled pandas table.", "The whole spreadsheet-like table."],
  "Index": ["Labels used to select and align rows.", "The address of each record."],
  "Boolean mask": ["A True/False array used to filter rows.", "A sieve that lets matching rows through."],
  "Ingestion": ["Loading data from a source into a program.", "Bringing a file into Python."],
  "Delimiter": ["A character that separates CSV fields.", "The comma or semicolon between cells."],
  "Encoding": ["A rule for representing characters in a file.", "How bytes become readable letters."],
  "Schema": ["The expected fields and data types.", "A plan for the table's shape."],
  "Missing value": ["An absent or unknown value.", "We do not know it; it is not zero."],
  "Duplicate": ["A repeated record under a selected key.", "The same order appears twice."],
  "Type conversion": ["Changing text into a numeric or date type.", "Making 1500 a number instead of a label."],
  "Outlier": ["A rare value far from most observations.", "A fare that may be an error—or a real VIP route."],
  "Filter": ["Keep rows that satisfy a condition.", "A sieve for the orders we need."],
  "Select": ["Choose the fields needed for a task.", "Keep only useful columns."],
  "Derived column": ["A field calculated from other fields.", "The price after discount."],
  "Apply": ["Run a function across elements or rows.", "Use one rule on every order."],
  "Groupby": ["Partition rows by a shared value.", "Put similar purchases into piles."],
  "Aggregate": ["Reduce a group to a measure such as sum or mean.", "Calculate one summary for each pile."],
  "Group key": ["A field that identifies the group.", "City or weekday."],
  "Granularity": ["The detail level represented by a result.", "A total per order, day or month."],
  "Primary key": ["A unique identifier for a record.", "Every student has their own ID."],
  "Foreign key": ["A reference to a record in another table.", "The ID that points to the related table."],
  "Merge/join": ["Match rows across tables using a key.", "Combine facts about the same entity."],
  "Concatenate": ["Stack or append tables with compatible structure.", "Put January and February exports together."],
  "Wide format": ["A layout with separate columns for measurements.", "Each month gets its own column."],
  "Long format": ["A layout where each measurement is a separate row.", "Month and value become a pair of fields."],
  "Melt": ["Reshape wide columns into long rows.", "Collect several columns into one value column."],
  "Pivot": ["Reshape long rows into wide columns.", "Spread categories back into separate columns."],
  "Figure/Axes": ["The Matplotlib canvas and its plotting area.", "Figure is the page; Axes is the chart on it."],
  "Distribution": ["The spread and frequency of values.", "Which values are common or rare."],
  "Correlation": ["How two quantities vary together.", "Association does not prove a cause."],
  "Scale": ["The range and units used on a chart axis.", "A poor scale can distort the impression."],
  "Insight": ["A finding supported by data.", "A checkable observation, not a guess."],
  "Narrative": ["An ordered explanation: question, evidence, meaning.", "Guide the reader from a problem to a decision."],
  "Dashboard": ["A connected set of visualizations for a decision.", "One panel with filters and answers."],
  "Limitation": ["What the available data cannot establish.", "Be honest about what we still do not know."],
};

export function localizedTerm(term, language = "ru") {
  if (language !== "en") return term;
  const translation = termsEn[term[0]];
  return translation ? [term[0], translation[0], translation[1], term[3]] : term;
}

export const glossary = curriculum.flatMap((lesson, lessonIndex) => lesson.terms.map(term => ({
  term: term[0], definition: term[1], simple: term[2], animation: term[3], lessonIndex,
})));

export const tasksEn = [
  ["Calculate the sum and mean of five days of sales.", "Choose fields needed to compare two branches.", "Write a question these data cannot answer."],
  ["Build a table of names and scores.", "Show only scores above 80.", "Explain selecting a column versus selecting a row."],
  ["Load a CSV and show five rows.", "Check comma and semicolon delimiters.", "Compare row counts before and after loading."],
  ["Count missing values in each field.", "Remove duplicate order IDs and compare row counts.", "Decide whether to keep the 150,000 KZT outlier and explain why."],
  ["Filter orders above 10,000 KZT.", "Create a net_price field after discount.", "Compare the result with the original revenue."],
  ["Group expenses by category.", "Add mean transaction and order count.", "Check group sums against the grand total."],
  ["Join student and grade files by ID.", "List IDs without a match on either side.", "Explain the difference between concat and merge."],
  ["Reshape Jan/Feb/Mar columns into rows.", "Pivot the long table back to wide form.", "Find duplicate keys that would prevent pivot."],
  ["Build a bar chart of sales by branch.", "Build a line chart of visits by date.", "Add title, units and axis labels."],
  ["Build two charts around one decision question.", "Write a finding, limitation and recommendation.", "Name one extra field that could help test causality."],
];

export const quizzesEn = [
  ["Why frame the question first?", "To choose useful data and a way to check it", "To delete rows immediately"],
  ["What does students['score'] return in pandas?", "A Series with the scores", "All rows without a filter"],
  ["A CSV opens as one column. What should you check first?", "The field delimiter", "The chart colour"],
  ["What does a blank fare cell mean?", "The value is unknown; investigate why", "The fare is definitely zero"],
  ["Why keep the original column unchanged?", "To compare the result with the source", "Python forbids calculations"],
  ["What does groupby('city').sum() do?", "Sums selected measures within each city", "Sorts city names alphabetically"],
  ["Which key is safer for a student table?", "A unique student_id", "First and last name"],
  ["What layout is easier for a chart by time of day?", "Long: separate time and value fields", "Wide: one column per day"],
  ["How should you show sales changing each day?", "A line chart with date on the x-axis", "A pie chart for every hour"],
  ["Which conclusion is more honest?", "Sign-ups rose this week; the cause needs a check", "The video definitely caused more sign-ups"],
];

export const snippetTitlesEn = [
  ["Count sales", "Frame a question"], ["Series", "Rows and filter"], ["Check CSV rows", "Safe inspection"],
  ["Clean missing values", "Duplicates and outliers"], ["Revenue after discount", "Filter by city"],
  ["Sales summary", "Reconcile the total"], ["Match on ID", "Find unmatched keys"],
  ["The melt idea", "Pivot by hand"], ["Choose a chart", "Check the distribution"],
  ["State the insight", "Prepare the takeaway"],
];

export const hintLevels = [
  ["Сначала запиши вопрос и нужные поля.", "Сделай план: посмотреть → посчитать → объяснить.", "Проверь сумму и среднее на маленьком наборе вручную."],
  ["Разложи таблицу на строки, колонки и индекс.", "Начни с выбора поля по имени, затем добавь условие.", "Сверь длину отфильтрованного списка с условием score ≥ 80."],
  ["Сначала посмотри на заголовки и одну сырую строку.", "Проверь delimiter и encoding до преобразования значений.", "Сравни количество строк в файле и после чтения."],
  ["Считай пропуски до исправлений.", "Найди ключ записи и проверь дубликаты по нему.", "Сравни медиану и выброс; не удаляй без причины."],
  ["Отдели условие фильтра от вычисления новой колонки.", "Для скидки умножь цену на (1 − ставка скидки).", "Сравни сумму net_price с суммой исходной цены."],
  ["Выбери group key до выбора функции агрегации.", "Посчитай sum и count внутри каждой группы.", "Сложи суммы групп и сравни с общей суммой."],
  ["Найди поле, которое одинаково записано в обеих таблицах.", "Сначала сравни множества ключей слева и справа.", "После join проверь число строк и unmatched ключи."],
  ["Назови идентификатор и поля измерений отдельно.", "Melt превращает имена колонок в значения поля-времени.", "Перед pivot проверь, что city + day уникальны."],
  ["Сначала реши: сравниваешь категории или время?", "Подпиши единицы осей и период наблюдений.", "Проверь диапазон оси и поддерживает ли диаграмма вывод."],
  ["Сначала напиши вопрос и один проверяемый факт.", "Добавь график как доказательство, затем назови ограничение.", "Свяжи рекомендацию с наблюдением и укажи следующий тест."],
];

export const hintLevelsEn = [
  ["Write the question and fields you need.", "Plan: inspect → calculate → explain.", "Check the sum and mean by hand on a tiny sample."],
  ["Separate the table into rows, columns and index.", "Select a named field, then add a condition.", "Check the filtered count for score ≥ 80."],
  ["Inspect headers and one raw line first.", "Check delimiter and encoding before converting values.", "Compare file rows with rows after reading."],
  ["Count gaps before changing anything.", "Choose the record key and check duplicates on it.", "Compare the median and outlier; do not delete without a reason."],
  ["Separate the filter condition from the new calculation.", "For a discount, multiply price by (1 − discount rate).", "Compare net-price total with the original price total."],
  ["Choose a group key before an aggregation function.", "Calculate sum and count inside each group.", "Compare the sum of groups with the grand total."],
  ["Find a field recorded the same way in both tables.", "Compare key sets on the left and right first.", "After joining, check row count and unmatched keys."],
  ["Name the identifier separately from measurement fields.", "Melt turns column names into values of a time field.", "Before pivot, check that city + day is unique."],
  ["Decide whether you compare categories or time.", "Label axis units and the observed period.", "Check the axis range and whether the chart supports the claim."],
  ["Write one question and one checkable fact first.", "Add a chart as evidence, then state a limitation.", "Tie the recommendation to the finding and name a next check."],
];
