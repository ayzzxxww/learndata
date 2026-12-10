from app import repositories as repo
from app.database import transactional
from app.schemas.course import CourseCreate
from app.schemas.lecture import LectureCreate
from app.schemas.practice import PracticeCreate
from app.schemas.student import StudentCreate
from app.services import course_service, lecture_service, practice_service, student_service, enrollment_service

L = "materials/lectures/"
D = "materials/datasets/"
N = "materials/notebooks/"

COURSE = {
    "title": "Data Wrangling and Visualization",
    "description": (
        "From raw data to dashboards: Python for data science, data ingestion and "
        "integration, cleaning, visualization with Matplotlib, Seaborn and Tableau, "
        "Power BI, feature engineering and data storytelling."
    ),
    "level": "beginner",
    "tags": ["python", "pandas", "data-wrangling", "visualization", "tableau", "power-bi"],
}

LECTURES = [
    {   # 1
        "title": "Week 1: Introduction to Data Wrangling and Python for Data Science",
        "topics": ["python", "data-wrangling", "workflow"],
        "duration_minutes": 50,
        "files": [L + "Week 1_ Introduction to Data Wrangling and Python for Data Science.pdf"],
        "content": "# Introduction\n\n- What data wrangling is\n- Python for data science: Jupyter, NumPy, pandas\n- The data analysis workflow",
    },
    {   # 2
        "title": "Week 2: Python for Data Science and pandas Basics",
        "topics": ["python", "numpy", "pandas"],
        "duration_minutes": 50,
        "files": [L + "Week 2_ Introduction to Data Wrangling and Python for Data Science.pdf", L + "Week 2_ Pandas_pres.pdf", D + "assignment_part1.ipynb", D + "assignment_part2.ipynb"],
        "content": "# Python and pandas basics\n\n- NumPy arrays\n- pandas Series and DataFrames\n- Selecting and indexing data",
    },
    {   # 3
        "title": "Week 3: Python for Data Science, Part 3",
        "topics": ["python", "pandas", "fundamentals"],
        "duration_minutes": 50,
        "files": [L + "Week 3_ Introduction to Data Wrangling and Python for Data Science.pdf", D + "assignment_2.ipynb"],
        "content": "# Python for Data Science, part 3\n\n- Working with DataFrames\n- Basic operations on data\n- Preparing for data ingestion",
    },
    {   # 4
        "title": "Week 4: Data Ingestion with pandas and Data Integration",
        "topics": ["data-ingestion", "file-formats", "merge", "joins"],
        "duration_minutes": 100,
        "files": [L + "Week 4_ Data Ingestion With Pandas.pdf", L + "Week 4_ Data Integration .pdf", D + "assignment_3.ipynb", N + "mark-a3.csv", N + "student-a3.csv"],
        "content": "# Ingestion and integration\n\n- Reading CSV, JSON, Excel and SQL data\n- Combining datasets with concat, merge and join",
    },
    {   # 5
        "title": "Week 5: Data Cleaning, Processing, Manipulation and Advanced Wrangling",
        "topics": ["cleaning", "missing-data", "groupby", "transformation"],
        "duration_minutes": 100,
        "files": [L + "Week 5_ Data Cleaning, Processing, Manipulation  Advanced Wrangling.pdf", D + "assignment_4.ipynb", N + "train-a4.csv", N + "data_description-a4.txt"],
        "content": "# Cleaning and advanced wrangling\n\n- Missing values and duplicates\n- Filtering, grouping and aggregation\n- Reshaping and type conversion",
    },
    {   # 6
        "title": "Week 6: Visualizing Data Using Matplotlib",
        "topics": ["matplotlib", "charts"],
        "duration_minutes": 50,
        "files": [L + "Week 6_ Visualizing Data Using Matplotlib.pptx", D + "assignment_5_6.ipynb"],
        "content": "# Matplotlib\n\n- Figure and Axes\n- Line, bar, scatter and histogram\n- Titles, labels and legends",
    },
    {   # 7
        "title": "Week 8: Data Visualization",
        "topics": ["visualization", "eda", "chart-selection"],
        "duration_minutes": 50,
        "files": [L + "Week 8_ Data Visualization.pptx.pdf", D + "assignment_7.ipynb"],
        "content": "# Data Visualization\n\n- Exploratory data analysis\n- Choosing the right chart\n- Good and misleading visualizations",
    },
    {   # 8
        "title": "Week 9: Data Visualization with Seaborn",
        "topics": ["seaborn", "distributions", "correlation"],
        "duration_minutes": 50,
        "files": [L + "Week 9_ Data Visualization_ Seaborn.pptx.pdf", D + "assignment_8.ipynb", N + "student_survey_messy-a8.csv"],
        "content": "# Seaborn\n\n- Statistical plots\n- Distributions and relationships\n- Themes and palettes",
    },
    {   # 9
        "title": "Week 10: Data Visualization with Tableau",
        "topics": ["tableau", "dashboards"],
        "duration_minutes": 50,
        "files": [L + "Week 10_ Data Visualization_ Tableau.pptx", ],
        "content": "# Tableau\n\n- Connecting data and building sheets\n- Filters and dashboard layout",
    },
    {   # 10 - no file yet
        "title": "Designing Dashboards in Power BI",
        "topics": ["power-bi", "dashboards"],
        "duration_minutes": 50,
        "files": [],
        "content": "# Power BI\n\n- Power Query and the data model\n- Visuals, slicers and basic DAX measures",
    },
    {   # 11 - no file yet
        "title": "Feature Engineering and ML Data Preparation",
        "topics": ["feature-engineering", "machine-learning"],
        "duration_minutes": 100,
        "files": [],
        "content": "# Feature engineering\n\n- Creating and selecting features\n- Train/test split, scaling and encoding",
    },
    {   # 12 - no file yet
        "title": "Working with Time-Series and Unstructured Data",
        "topics": ["time-series", "text-data"],
        "duration_minutes": 50,
        "files": [],
        "content": "# Time-series and unstructured data\n\n- Datetime handling, resampling, rolling windows\n- Basic text processing",
    },
    {   # 13 - no file yet
        "title": "Data Storytelling and Data-Driven Communication, Endterm",
        "topics": ["storytelling", "communication", "endterm"],
        "duration_minutes": 50,
        "files": [],
        "content": "# Data storytelling\n\n- Structuring a data story\n- Communicating insights\n- Endterm briefing",
    },
]

# Course-ready lesson scripts: every lesson has outcomes, plain-language terms,
# a real-world example and an executable Python cell for the in-browser lab.
LESSON_CONTENT = [
    """# 1 · Data work starts with a question
## What you will learn
Explain the data workflow, distinguish a row from a feature, and inspect a small table before changing it.
## In plain language
A dataset is a collection of observations. A row is one observation; a column is one property. Data wrangling means making raw data consistent enough to answer a question. A reproducible workflow keeps the original file safe and records each transformation.
## Everyday example
A café owner wants to know which breakfast sells out first. Receipts are the raw observations; product, time and quantity are features. First inspect the receipts, then clean names, summarize sales and communicate the result.
## Try it
```python
orders = [3, 5, 2, 8, 4]
print("Total items sold:", sum(orders))
print("Average per day:", sum(orders) / len(orders))
```
## Remember
Start with a question, inspect the data, make one change at a time, then check the result. Never assume that a spreadsheet is clean just because it opens.""",
    """# 2 · Python, lists and pandas tables
## What you will learn
Recognize variables, lists, a pandas Series and a DataFrame; select rows and columns.
## Terms, simply
A variable is a named box. A list is an ordered set of values. A DataFrame is like a smart spreadsheet: it has labelled rows and columns and can filter, summarize and join data.
## Everyday example
A class gradebook stores one student per row. The `score` column is a Series; the whole gradebook is a DataFrame. You can select one student's row or the score column without editing the original file.
## Try it
```python
scores = [78, 92, 85, 67]
print("Students:", len(scores))
print("Best score:", max(scores))
print("Passing:", [score for score in scores if score >= 70])
```
In the next notebook step, import pandas as `pd` and build `pd.DataFrame({"score": scores})`.""",
    """# 3 · Filtering, sorting and summaries
## What you will learn
Use conditions to find records, sort values, and calculate a useful summary.
## Terms, simply
A filter keeps rows that meet a condition. Sorting changes their order. Aggregation compresses many observations into a sum, mean, count or median. A summary is only useful when it answers a clear question.
## Everyday example
A campus café checks which menu items sell more than 20 portions per day, then sorts the result from most popular to least popular before ordering ingredients.
## Try it
```python
sales = [{"item": "baursak", "qty": 31}, {"item": "salad", "qty": 12}, {"item": "soup", "qty": 24}]
popular = sorted([row for row in sales if row["qty"] >= 20], key=lambda row: row["qty"], reverse=True)
for row in popular:
    print(row["item"], row["qty"])
```
Check the number of rows before and after every filter so you notice accidental data loss.""",
    """# 4 · Load files and combine tables
## What you will learn
Choose a file reader and understand `concat`, `merge` and join keys.
## Terms, simply
Ingestion is bringing data into a program. `concat` stacks similar tables. `merge` matches rows using a shared key, like student ID. A key should identify the same entity in both tables; names can be misspelled, IDs are safer.
## Everyday example
The registrar has one file of students and another of grades. Merge them by student ID to see each person's results. If a student appears twice, investigate the duplicate rather than silently dropping it.
## Try it
```python
students = {"S101": "Aruzhan", "S102": "Dias"}
grades = {"S101": 92, "S102": 78}
for student_id, name in students.items():
    print(name, grades.get(student_id, "grade missing"))
```
When using pandas, inspect `merge(..., indicator=True)` to find unmatched rows.""",
    """# 5 · Clean data without hiding problems
## What you will learn
Find missing values, duplicates, inconsistent text and incorrect data types.
## Terms, simply
Missing data is unknown, not automatically zero. A duplicate is a repeated record, not always an error. Type conversion turns text such as `"1200"` into a number so arithmetic works. Imputation fills a gap with a reasoned estimate.
## Everyday example
A survey has ages `19`, `20`, blank and `"twenty"`. Count missing values, inspect unusual entries, and document how you handle them. Do not replace all blanks with zero: that would mean every unknown respondent is newborn.
## Try it
```python
raw = ["  Almaty ", "Almaty", "Astana", "", None]
clean = [value.strip().title() for value in raw if value and value.strip()]
print(clean)
print("Unique cities:", sorted(set(clean)))
```
Keep a before/after row count and explain each cleaning choice.""",
    """# 6 · Tell a picture with Matplotlib
## What you will learn
Choose line, bar, scatter or histogram charts and label them so another person can read them.
## Terms, simply
An `Axes` is the plotting area; a `Figure` is the whole canvas. A bar chart compares categories, a line chart shows change over time, a histogram shows a distribution, and a scatter plot compares two numeric variables.
## Everyday example
Daily temperature is a line; students per major is a bar chart; exam score spread is a histogram. Choosing the wrong chart can hide the pattern.
## Try it
```python
days = ["Mon", "Tue", "Wed", "Thu"]
visitors = [42, 55, 38, 71]
print("Busiest day:", days[visitors.index(max(visitors))])
```
In a notebook, create `plt.bar(days, visitors)`, add a title and axis labels, then call `plt.show()`.""",
    """# 7 · Explore data and check chart claims
## What you will learn
Use exploratory data analysis (EDA) to spot patterns, outliers and misleading scales.
## Terms, simply
EDA is a first investigation, not proof of a cause. An outlier is a value far from the rest and may be an error or an important rare event. A truncated axis can make a small difference look huge.
## Everyday example
Compare commute times for two routes. Show the full scale and the number of observations. One late bus can move the average; the median may better describe a typical ride.
## Try it
```python
minutes = [18, 20, 21, 22, 65]
ordered = sorted(minutes)
print("Median commute:", ordered[len(ordered)//2])
print("Range:", min(minutes), "to", max(minutes))
```
Ask what is counted, what is missing and whether the chart supports the headline.""",
    """# 8 · Seaborn: distributions and relationships
## What you will learn
Interpret a distribution plot, box plot and correlation heatmap without claiming causation.
## Terms, simply
A distribution shows how values are spread. A box plot highlights the median and quartiles. Correlation describes how two numeric variables move together; it does not show that one causes the other.
## Everyday example
Study hours and exam marks may rise together, but prior knowledge, sleep and course difficulty also matter. The chart suggests a question for further study, not a guaranteed effect.
## Try it
```python
hours = [1, 2, 2, 3, 4]
marks = [55, 62, 68, 76, 85]
mean_hours = sum(hours) / len(hours)
mean_marks = sum(marks) / len(marks)
print("Mean study hours:", mean_hours, "· mean mark:", mean_marks)
```
In a notebook, compare `sns.histplot`, `sns.boxplot` and `sns.scatterplot` for the same question.""",
    """# 9 · Tableau: build a clear dashboard
## What you will learn
Connect a table, build a worksheet, add filters and arrange a dashboard around one audience question.
## Terms, simply
A dimension describes a group, such as city. A measure is a number to summarize, such as orders. A filter narrows the view. A dashboard combines views while preserving a clear reading order.
## Everyday example
A student club tracks sign-ups by event and week. Put total sign-ups first, trend second and event comparison third; let a coordinator filter by semester.
## Try it
```python
signups = {"Debate": 34, "Robotics": 27, "Volunteering": 41}
for event, count in sorted(signups.items(), key=lambda pair: pair[1], reverse=True):
    print(f"{event}: {count} students")
```
Before adding a chart, write the question it should answer.""",
    """# 10 · Power BI and data models
## What you will learn
Load and transform data, connect tables, create a measure and use a slicer.
## Terms, simply
Power Query prepares data. A data model connects tables through keys. A measure calculates a value for the current filter context. A slicer lets a reader select a subset, such as one month.
## Everyday example
A shop keeps products and orders in separate tables. Connect them with `product_id`; then a measure can calculate sales by category without copying product names into every order.
## Try it
```python
orders = [{"category": "Food", "amount": 900}, {"category": "Books", "amount": 650}, {"category": "Food", "amount": 450}]
totals = {}
for order in orders:
    totals[order["category"]] = totals.get(order["category"], 0) + order["amount"]
print(totals)
```
Validate totals before and after filtering. A slicer should change every related visual consistently.""",
    """# 11 · Create useful features
## What you will learn
Build features from existing columns and prevent leakage from future information.
## Terms, simply
A feature is an input used to describe or predict an outcome. Feature engineering creates useful representations, such as weekday from a timestamp. Leakage happens when a model receives information that would not be known at prediction time.
## Everyday example
To estimate delivery time when an order is placed, distance and hour may be fair features. Actual arrival time is the answer and cannot be an input; using it would make the prediction meaningless.
## Try it
```python
orders = [{"items": 2, "distance_km": 3}, {"items": 5, "distance_km": 8}]
for order in orders:
    order["items_per_km"] = round(order["items"] / order["distance_km"], 2)
    print(order)
```
Write down when each feature becomes available and why it helps.""",
    """# 12 · Time series and text
## What you will learn
Recognize time-based data, resample measurements and prepare text for simple counts.
## Terms, simply
A time series has observations ordered by time. Resampling groups them into a new interval, such as daily to monthly. A rolling average smooths short-term noise. Text cleaning standardizes case and punctuation before counting words.
## Everyday example
A library tracks daily visits. Monthly totals help with staffing, while a rolling average reveals a longer trend. A feedback survey can be summarized by recurring words, while still preserving the original comments for context.
## Try it
```python
daily_visits = [20, 25, 18, 40, 22, 24, 30]
for start in range(len(daily_visits) - 2):
    window = daily_visits[start:start+3]
    print("3-day average:", round(sum(window) / 3, 1))
```
Check that timestamps use one timezone and have no accidental gaps.""",
    """# 13 · Data storytelling project
## What you will learn
Turn analysis into a short, honest explanation with evidence and a next step.
## Terms, simply
An insight is a supported finding, not a guess. A narrative gives the reader context, evidence and implication. A limitation tells what the data cannot establish. A recommendation connects evidence to an action.
## Everyday example
For campus food waste, state the question, show waste by weekday, explain the strongest pattern, note that one month may not represent the semester, and propose a small trial.
## Try it
```python
waste_kg = {"Mon": 12, "Tue": 9, "Wed": 15, "Thu": 8, "Fri": 6}
worst_day = max(waste_kg, key=waste_kg.get)
print(f"The largest measured waste was {waste_kg[worst_day]} kg on {worst_day}.")
print("Next step: check whether the pattern repeats next week.")
```
## Capstone
Use one supplied dataset, clean it, create two appropriate charts and write a 150-word finding with one limitation and one practical recommendation.""",
]
LECTURES = [{**lecture, "content": LESSON_CONTENT[index]} for index, lecture in enumerate(LECTURES)]

# Which lecture each practice belongs to is a first guess: check the "lecture" numbers.
PRACTICES = [
    {
        "title": "NumPy Lab", "lecture": 2, "difficulty": "easy", "max_points": 10,
        "notebook": D + "assignment_part1.ipynb",
        "tasks": ["Complete all exercises in assignment_part1.ipynb", "Run all cells without errors"],
    },
    {
        "title": "Pandas Lab", "lecture": 3, "difficulty": "easy", "max_points": 10,
        "notebook": D + "assignment_2.ipynb",
        "tasks": ["Complete all exercises in assignment_2.ipynb", "Run all cells without errors"],
    },
    {
        "title": "Homework 2", "lecture": 4, "difficulty": "medium", "max_points": 10,
        "notebook": D + "assignment_3.ipynb",
        "tasks": ["Complete all tasks in assignment_3.ipynb", "Use the student and mark datasets"],
    },
    {
        "title": "Assignment 3", "lecture": 5, "difficulty": "medium", "max_points": 10,
        "notebook": D + "assignment_4.ipynb",
        "tasks": ["Complete all tasks in assignment_4.ipynb", "Explain your cleaning decisions"],
    },
    {
        "title": "Assignment 4", "lecture": 8, "difficulty": "hard", "max_points": 10,
        "notebook": D + "assignment_8.ipynb",
        "tasks": ["Complete all tasks in assignment_8.ipynb", "Describe the insights from your charts"],
    },
    {
        "title": "CSV Quality Check", "lecture": 5, "difficulty": "easy", "max_points": 10,
        "notebook": D + "assignment_4.ipynb",
        "tasks": ["Report missing values and duplicate rows", "Standardize inconsistent city names", "Explain one cleaning choice and its risk"],
    },
    {
        "title": "Choose the Right Chart", "lecture": 6, "difficulty": "easy", "max_points": 10,
        "notebook": D + "assignment_5_6.ipynb",
        "tasks": ["Choose a chart for a category comparison and justify it", "Add a title, units and readable labels", "Write one sentence describing the visible result"],
    },
    {
        "title": "Campus Survey Story", "lecture": 8, "difficulty": "medium", "max_points": 15,
        "notebook": D + "assignment_8.ipynb",
        "tasks": ["Inspect the messy survey data and document the cleaning", "Compare at least two student groups", "Create two charts and state one limitation"],
    },
    {
        "title": "Join Students and Grades", "lecture": 4, "difficulty": "medium", "max_points": 15,
        "notebook": D + "assignment_3.ipynb",
        "tasks": ["Join the student and marks tables using the ID key", "List unmatched records before resolving them", "Check the final row count and explain it"],
    },
    {
        "title": "Data Story Capstone", "lecture": 13, "difficulty": "hard", "max_points": 25,
        "notebook": D + "assignment_7.ipynb",
        "tasks": ["Choose a real question and suitable dataset", "Clean and summarize the data in Python", "Create two labelled charts", "Write a finding, limitation and actionable recommendation"],
    },
    {
        "title": "Ask a Data Question", "lecture": 1, "difficulty": "easy", "max_points": 10,
        "notebook": D + "assignment_part1.ipynb",
        "tasks": ["Write one answerable question about café sales", "List the required rows and fields", "Name one limitation of the available data"],
    },
    {
        "title": "Read a Messy CSV", "lecture": 3, "difficulty": "easy", "max_points": 10,
        "notebook": D + "assignment_part2.ipynb",
        "tasks": ["Load the supplied table", "Check delimiter, encoding, row count and column names", "Show five sample records and flag one quality issue"],
    },
    {
        "title": "Cleaning Decisions", "lecture": 4, "difficulty": "medium", "max_points": 15,
        "notebook": D + "assignment_4.ipynb",
        "tasks": ["Count missing values and duplicate IDs", "Convert one text number safely", "Justify whether to keep or remove an outlier"],
    },
    {
        "title": "Transform Order Data", "lecture": 5, "difficulty": "easy", "max_points": 10,
        "notebook": D + "assignment_3.ipynb",
        "tasks": ["Select only fields required for revenue", "Filter orders above 10,000 KZT", "Create and validate a net-price column"],
    },
    {
        "title": "Groupby Café Sales", "lecture": 6, "difficulty": "medium", "max_points": 15,
        "notebook": D + "assignment_5_6.ipynb",
        "tasks": ["Group sales by branch and weekday", "Calculate sum, mean and count", "Check group totals against total revenue"],
    },
    {
        "title": "Join Key Audit", "lecture": 7, "difficulty": "medium", "max_points": 15,
        "notebook": D + "assignment_3.ipynb",
        "tasks": ["Join student and grade tables on student_id", "List keys without a match", "Explain whether left or inner join fits the question"],
    },
    {
        "title": "Reshape Weather Data", "lecture": 8, "difficulty": "medium", "max_points": 15,
        "notebook": D + "assignment_8.ipynb",
        "tasks": ["Convert morning/day/evening columns to long form", "Pivot the result back to wide form", "Check duplicate city-time combinations"],
    },
    {
        "title": "Visualize Transit Delays", "lecture": 9, "difficulty": "medium", "max_points": 15,
        "notebook": D + "assignment_5_6.ipynb",
        "tasks": ["Choose a chart for delay by date and one for route comparison", "Label minutes, dates and routes", "Write one evidence-based finding without causal language"],
    },
    {
        "title": "Build a Data Story", "lecture": 10, "difficulty": "hard", "max_points": 20,
        "notebook": D + "assignment_7.ipynb",
        "tasks": ["Build a dashboard around one decision question", "State a finding and supporting evidence", "Name one limitation and recommend a next action"],
    },
]

SEED_STUDENTS = [
    {"name": "Alex Johnson", "email": "alex@example.com"},
    {"name": "Sam Lee", "email": "sam@example.com"},
    {"name": "Aruzhan Sadykova", "email": "demo.aruzhan@example.com"},
    {"name": "Dias Bekov", "email": "demo.dias@example.com"},
    {"name": "Amina Nurpeisova", "email": "demo.amina@example.com"},
    {"name": "Timur Aliev", "email": "demo.timur@example.com"},
    {"name": "Madina Ospanova", "email": "demo.madina@example.com"},
    {"name": "Nursultan Zhaksylyk", "email": "demo.nursultan@example.com"},
    {"name": "Dana Omarova", "email": "demo.dana@example.com"},
    {"name": "Erlan Tolegen", "email": "demo.erlan@example.com"},
]


@transactional
def seed_database() -> None:
    """Load and safely extend the demo course on fresh or already seeded databases."""
    course = next((item for item in repo.courses.all() if item["title"].lower() == COURSE["title"].lower()), None)
    if course is None:
        course = course_service.create_course(CourseCreate(**COURSE).model_dump())
    else:
        course = course_service.update_course(course["id"], {
            "description": COURSE["description"], "tags": COURSE["tags"], "level": COURSE["level"]
        })

    lectures = []
    for position, lec in enumerate(LECTURES, start=1):
        existing = next((item for item in repo.lectures.all()
                         if item["course_id"] == course["id"] and item["title"] == lec["title"]), None)
        payload = LectureCreate(order=position, **lec).model_dump()
        if existing:
            created = lecture_service.update_lecture(course["id"], existing["id"], payload)
            if created["status"] != "published":
                created = lecture_service.publish_lecture(course["id"], created["id"])
        else:
            created = lecture_service.create_lecture(course["id"], payload)
            created = lecture_service.publish_lecture(course["id"], created["id"])
        lectures.append(created)

    for pr in PRACTICES:
        payload = PracticeCreate(
            title=pr["title"],
            description=f"Use the supplied notebook as a starting point. Work in {pr['notebook']}; explain your choices in your submission.",
            difficulty=pr["difficulty"], max_points=pr["max_points"], tasks=pr["tasks"],
            dataset=pr["notebook"], lecture_id=lectures[pr["lecture"] - 1]["id"], max_attempts=3,
        ).model_dump()
        existing = next((item for item in repo.practices.all()
                         if item["course_id"] == course["id"] and item["title"].lower() == pr["title"].lower()), None)
        if existing:
            created = practice_service.update_practice(course["id"], existing["id"], payload)
            if created["status"] != "published":
                practice_service.publish_practice(course["id"], created["id"])
        else:
            created = practice_service.create_practice(course["id"], payload)
            practice_service.publish_practice(course["id"], created["id"])

    if course["status"] != "published":
        course_service.publish_course(course["id"])

    known_students = {student["email"].lower(): student for student in repo.students.all()}
    students = []
    for student in SEED_STUDENTS:
        record = known_students.get(student["email"].lower())
        if record is None:
            record = student_service.create_student(StudentCreate(**student).model_dump())
        students.append(record)

    existing_enrollments = {(enrollment["student_id"], enrollment["course_id"])
                             for enrollment in repo.enrollments.all()}
    for student in students:
        key = (student["id"], course["id"])
        if key not in existing_enrollments:
            enrollment_service.enroll({"student_id": student["id"], "course_id": course["id"]})

if __name__ == "__main__":
    seed_database()
