import { curriculum, glossary, localized, localizedTerm, tasksEn, quizzesEn, snippetTitlesEn, hintLevels, hintLevelsEn } from "./curriculum.js";

const view = document.querySelector("#view");
const nav = document.querySelector("#nav");
const mobileNav = document.querySelector("#mobile-nav");
const notice = document.querySelector("#notice");

let token = sessionStorage.getItem("learndata.token");
let user = null;
let version = 0;
let registering = false;
let pyodideLoader = null;
let language = localStorage.getItem("learndata.language") || "ru";
let theme = localStorage.getItem("learndata.theme") || "light";
let learningStats = { total_xp: 0, current_streak: 0, longest_streak: 0, badges: [] };
document.documentElement.lang = language;
document.documentElement.dataset.theme = theme;

const words = {
  ru: { catalog: "Моя тетрадь", teacher: "Преподавателю", signout: "Выйти", register: "Создать аккаунт", login: "Войти", name: "Имя", email: "Email", password: "Пароль", authTitle: "Учись на данных, которые узнаёшь", authSub: "От сырого CSV до истории с данными: короткие уроки, Python в браузере и обратная связь преподавателя.", hero: "От грязного CSV до истории с данными", heroSub: "Практический курс по Python, обработке данных и визуализации на примерах из жизни в Казахстане.", continue: "Продолжить обучение", lessons: "уроков", practices: "практик", minutes: "минут", progress: "Прогресс курса", open: "Открыть курс", teacherTitle: "Панель преподавателя", roster: "Группа", submissions: "Работы на проверку", pending: "Ожидают оценки", enrollments: "Записи на курс", all: "Все", graded: "Проверенные", complete: "Завершено", available: "Доступен", locked: "Сначала пройди предыдущий урок", start: "Начать урок", read: "Разобрать тему", goals: "После урока ты сможешь", life: "Зачем это в жизни", terms: "Словарь терминов", lesson: "Урок", check: "Проверь себя", practice: "Практика", tasks: "Задания", run: "Запустить Python", saveDraft: "Сохранить черновик", saved: "Черновик сохранён на сервере", codeTitle: "Python-песочница", codeHint: "Код выполняется в браузере; можно менять и запускать снова.", next: "Дальше", back: "Назад к карте курса", theme: "Тема", lang: "Язык", search: "Искать урок или термин…", glossary: "Поиск по урокам и словарю", noResults: "Ничего не найдено. Попробуй другое слово.", correct: "Верно — хорошее понимание.", incorrect: "Пока нет. Вернись к объяснению термина и попробуй ещё раз.", first: "Первые шаги", daily: "Серия занятий", badge: "Значки", onboarding1: "Поставь личную цель", onboarding2: "Иди по карте уроков", onboarding3: "Запускай код и отправляй работу преподавателю", nextStep: "Далее", finish: "Начать учиться", skip: "Пропустить", continueLabel: "Продолжить с места остановки", module: "Модуль", keyTakeaway: "Запомни", quizHint: "Выбери один ответ", dataPreview: "Пример данных", glossaryEmpty: "Термины появятся вместе с уроками", hint: "Подсказка", loading: "Загружаем твою тетрадь…", retry: "Повторить" },
  en: { catalog: "My notebook", teacher: "Teacher space", signout: "Sign out", register: "Create account", login: "Sign in", name: "Name", email: "Email", password: "Password", authTitle: "Learn with data you recognize", authSub: "From raw CSV to a data story: short lessons, Python in your browser and teacher feedback.", hero: "From messy CSV to a data story", heroSub: "A practical course in Python, data wrangling and visualization through everyday Kazakhstan examples.", continue: "Continue learning", lessons: "lessons", practices: "practices", minutes: "min", progress: "Course progress", open: "Open course", teacherTitle: "Teacher workspace", roster: "Class roster", submissions: "Submissions to review", pending: "Awaiting review", enrollments: "Enrollments", all: "All", graded: "Graded", complete: "Completed", available: "Available", locked: "Complete the previous lesson first", start: "Start lesson", read: "Explore lesson", goals: "By the end, you can", life: "Why it matters", terms: "Key terms", lesson: "Lesson", check: "Check your understanding", practice: "Practice", tasks: "Tasks", run: "Run Python", saveDraft: "Save draft", saved: "Draft saved to your account", codeTitle: "Python playground", codeHint: "Runs in your browser; edit the code and run it again.", next: "Next", back: "Back to course map", theme: "Theme", lang: "Language", search: "Search lessons or terms…", glossary: "Search lessons and glossary", noResults: "No results. Try another word.", correct: "Correct — you got the idea.", incorrect: "Not yet. Review the term and try again.", first: "First steps", daily: "Learning streak", badge: "Badges", onboarding1: "Set a learning goal", onboarding2: "Follow the lesson map", onboarding3: "Run code and send work for teacher feedback", nextStep: "Next", finish: "Start learning", skip: "Skip", continueLabel: "Continue where you left off", module: "Module", keyTakeaway: "Remember", quizHint: "Choose one answer", dataPreview: "Sample data", glossaryEmpty: "Terms appear with each lesson", hint: "Hint", loading: "Loading your notebook…", retry: "Try again" },
};
const t = key => words[language][key] || words.en[key] || key;
Object.assign(words.ru, { title: "Название", description: "Описание", level: "Уровень", tags: "Теги (по одному в строке)", duration: "Длительность, минут", files: "Файлы материалов (по одному в строке)", difficulty: "Сложность", dataset: "Файл датасета", prerequisite: "Предварительный урок", maxPoints: "Максимум баллов", attempts: "Попытки", answer: "Ответ", notebook: "Ссылка на notebook (необязательно)", score: "Баллы", feedback: "Обратная связь", save: "Сохранить", createCourse: "Создать курс", addLecture: "Добавить урок", addPractice: "Добавить практику", editCourse: "Редактировать курс", editLecture: "Редактировать урок", editPractice: "Редактировать практику" });
Object.assign(words.en, { title: "Title", description: "Description", level: "Level", tags: "Tags (one per line)", duration: "Duration in minutes", files: "Material paths (one per line)", difficulty: "Difficulty", dataset: "Dataset material path", prerequisite: "Prerequisite lecture", maxPoints: "Maximum points", attempts: "Maximum attempts", answer: "Answer", notebook: "Notebook URL (optional)", score: "Score", feedback: "Feedback", save: "Save", createCourse: "Create a course", addLecture: "Add a lesson", addPractice: "Add practice", editCourse: "Edit course", editLecture: "Edit lesson", editPractice: "Edit practice" });

function node(tag, props = {}, ...children) {
  const element = Object.assign(document.createElement(tag), props);
  element.append(...children.flat(Infinity).filter(child => child != null && child !== false));
  return element;
}

const heading = (title, subtitle) => node("section", { className: "hero" },
  node("h1", {}, title), subtitle && node("p", {}, subtitle));
const text = (value, className = "") => node("p", { className }, value);
const link = (label, href, className = "") => node("a", { href, className }, label);

function notify(message = "", error = false) {
  notice.textContent = message;
  notice.className = error ? "error" : "";
}

function clearSession() {
  token = null;
  user = null;
  sessionStorage.removeItem("learndata.token");
}

async function request(path, { method = "GET", data, download = false } = {}) {
  const issuedToken = token;
  const headers = new Headers();
  if (issuedToken) headers.set("Authorization", `Bearer ${issuedToken}`);
  if (data !== undefined) headers.set("Content-Type", "application/json");
  let response;
  try {
    response = await fetch(path, {
      method, headers, body: data === undefined ? undefined : JSON.stringify(data),
      cache: "no-store", redirect: "error",
    });
  } catch {
    throw new Error("Could not reach LearnData. Check your connection and try again.");
  }
  if (response.ok) {
    if (download) return response.blob();
    return response.status === 204 ? null : response.json();
  }
  const result = await response.json().catch(() => ({}));
  if (response.status === 401 && issuedToken && token === issuedToken) {
    clearSession();
    render();
    throw new Error("Your session has expired. Sign in again to continue.");
  }
  const details = Array.isArray(result.details)
    ? result.details.map(item => typeof item === "string" ? item :
      [item.field?.replace(/^body\./, ""), item.message].filter(Boolean).join(": ")).join(" · ")
    : "";
  throw new Error(details || result.message || `Request failed (${response.status}).`);
}

async function list(path, filters = {}) {
  const items = [];
  let skip = 0;
  while (true) {
    const params = new URLSearchParams({ ...filters, skip, limit: 100 });
    const page = await request(`${path}?${params}`);
    items.push(...page.items);
    skip += page.items.length;
    if (!page.items.length || skip >= page.total) return items;
  }
}

async function run(control, action) {
  if (control?.disabled) return;
  const started = version;
  if (control) control.disabled = true;
  notify();
  try {
    await action();
  } catch (error) {
    if (started === version || !user) notify(error.message, true);
  } finally {
    if (control) control.disabled = false;
  }
}

function button(label, action, secondary = false) {
  const control = node("button", { type: "button", className: secondary ? "secondary" : "" }, label);
  control.addEventListener("click", () => run(control, action));
  return control;
}

function form(fields, label, action) {
  const submit = node("button", { type: "submit" }, label);
  const fieldsMarkup = fields.map(([name, title, options = {}]) => {
    const { multiline, choices, ...props } = options;
    const input = node(choices ? "select" : multiline ? "textarea" : "input",
      { name, value: "", ...props },
      choices?.map(choice => node("option", { value: choice }, choice)));
    if (choices && props.value) input.value = props.value;
    return node("label", {}, title, input);
  });
  const result = node("form", {}, fieldsMarkup, submit);
  result.addEventListener("submit", event => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(result));
    run(submit, () => action(data));
  });
  return result;
}

function disclosure(label, content) {
  return node("details", {}, node("summary", {}, label), content);
}

function lessonDisclosure(label, content, lectureId, order) {
  const element = disclosure(label, content);
  element.id = `lesson-panel-${order}`;
  element.addEventListener("toggle", () => {
    if (element.open && !admin()) awardXP(`start:${lectureId}`, "lesson_start").catch(error => notify(error.message, true));
  });
  return element;
}

function animationCard(kind) {
  const labels = {
    pipeline: ["raw", "clean", "transform", "visualize", "story"],
    table: ["Series", "Index", "DataFrame"], transform: ["select", "filter", "new feature"],
    groupby: ["Almaty", "Astana", "Karaganda", "aggregate"], join: ["students", "key", "grades", "joined"],
    missing: ["known", "unknown", "decision", "checked"], reshape: ["wide", "melt", "long", "pivot"],
    chart: ["question", "chart", "evidence", "caption"], story: ["context", "finding", "limit", "next step"],
  }[kind] || ["input", "process", "result"];
  const miniTable = (title, rows) => node("div", { className: "diagram-table" }, node("strong", {}, title), ...rows.map(row => node("span", {}, row)));
  let visual;
  if (kind === "join") visual = node("div", { className: "join-animation" },
    miniTable("students", ["S101 · Aruzhan", "S102 · Dias"]), node("span", { className: "join-key" }, "student_id ↔ student_id"),
    miniTable("grades", ["S101 · 92", "S102 · 78"]), node("span", { className: "join-result" }, "2 matched rows ✓"));
  else if (kind === "groupby") visual = node("div", { className: "groupby-animation" },
    node("div", { className: "source-rows" }, ["Almaty · 120k", "Astana · 90k", "Almaty · 80k", "Karaganda · 40k"].map(row => node("span", {}, row))),
    node("div", { className: "group-buckets" }, ["Almaty → 200k ₸", "Astana → 90k ₸", "Karaganda → 40k ₸"].map(row => node("strong", {}, row))));
  else if (kind === "missing") visual = node("div", { className: "missing-animation" },
    miniTable("before · fare", ["1,200 ₸", "□ missing", "900 ₸"]), node("span", { className: "diagram-arrow" }, "→"),
    miniTable("after · checked", ["1,200 ₸", "? investigate", "900 ₸"]));
  else if (kind === "reshape") visual = node("div", { className: "reshape-animation" },
    miniTable("wide", ["city | Mon | Tue", "Almaty | 12 | 15"]), node("span", { className: "diagram-arrow" }, "⇄ melt / pivot ⇄"),
    miniTable("long", ["city | day | rides", "Almaty | Mon | 12", "Almaty | Tue | 15"]));
  else visual = node("div", { className: "diagram-track" }, labels.map((label, index) => node("div", { className: "diagram-step", "data-step": index },
    node("span", { className: "diagram-icon", ariaHidden: "true" }, ["01", "02", "03", "04", "05"][index] || "•"),
    node("strong", {}, label))));
  return node("div", { className: `animation-card animation-${kind}`, role: "img", ariaLabel: `${kind} data concept diagram` },
    visual,
    text(language === "ru" ? "Схема показывает порядок операций и то, что меняется на каждом шаге." : "Follow the operation order and notice what changes at each step.", "diagram-caption"));
}

function sampleTable(lessonIndex) {
  const samples = [
    [["день", "товар", "штук"], ["Пн", "баурсак", "31"], ["Вт", "суп", "24"]],
    [["студент", "город", "балл"], ["Аружан", "Алматы", "92"], ["Диас", "Астана", "78"]],
    [["файл", "строки", "проверка"], ["orders.csv", "428", "дубликаты"], ["stock.xlsx", "36", "пропуски"]],
    [["заказ", "цена", "статус"], ["A-12", "1 500 ₸", "ok"], ["A-13", "—", "missing"]],
    [["товар", "цена", "скидка"], ["Книга", "5 000 ₸", "10%"], ["Сумка", "12 000 ₸", "5%"]],
    [["филиал", "день", "выручка"], ["Алматы", "Пт", "120 000 ₸"], ["Астана", "Пт", "90 000 ₸"]],
    [["student_id", "имя", "оценка"], ["S101", "Аружан", "92"], ["S102", "Диас", "78"]],
    [["город", "Пн", "Вт"], ["Алматы", "12", "15"], ["Астана", "8", "9"]],
    [["дата", "маршрут", "ожидание"], ["01.03", "12", "8 мин"], ["02.03", "25", "14 мин"]],
    [["неделя", "регистрации", "канал"], ["1", "18", "пост"], ["2", "26", "видео"]],
  ];
  const samplesEn = [
    [["day", "product", "units"], ["Mon", "baursak", "31"], ["Tue", "soup", "24"]],
    [["student", "city", "score"], ["Aruzhan", "Almaty", "92"], ["Dias", "Astana", "78"]],
    [["file", "rows", "check"], ["orders.csv", "428", "duplicates"], ["stock.xlsx", "36", "missing"]],
    [["order", "price", "status"], ["A-12", "1,500 KZT", "ok"], ["A-13", "—", "missing"]],
    [["item", "price", "discount"], ["Book", "5,000 KZT", "10%"], ["Bag", "12,000 KZT", "5%"]],
    [["branch", "day", "revenue"], ["Almaty", "Fri", "120,000 KZT"], ["Astana", "Fri", "90,000 KZT"]],
    [["student_id", "name", "score"], ["S101", "Aruzhan", "92"], ["S102", "Dias", "78"]],
    [["city", "Mon", "Tue"], ["Almaty", "12", "15"], ["Astana", "8", "9"]],
    [["date", "route", "wait"], ["Mar 01", "12", "8 min"], ["Mar 02", "25", "14 min"]],
    [["week", "sign-ups", "channel"], ["1", "18", "post"], ["2", "26", "video"]],
  ];
  const rows = (language === "en" ? samplesEn : samples)[lessonIndex] || samples[0];
  return node("div", { className: "data-preview" }, node("div", { className: "preview-title" }, node("span", {}, t("dataPreview")), node("span", { className: "chip" }, "sample · KZ")),
    node("table", {}, node("thead", {}, node("tr", {}, rows[0].map(value => node("th", {}, value)))),
      node("tbody", {}, rows.slice(1).map(row => node("tr", {}, row.map(value => node("td", {}, value)))))));
}

function quizBlock(lesson, lessonIndex) {
  const [question, correct, wrong] = language === "en" ? quizzesEn[lessonIndex] : lesson.quiz;
  const termA = localizedTerm(lesson.terms[0], language), termB = localizedTerm(lesson.terms[1], language);
  const firstTerm = termA, secondTerm = termB;
  const cards = [
    [question, [correct, wrong], 0],
    [language === "ru" ? `Что означает термин «${firstTerm[0]}»?` : `What does “${firstTerm[0]}” mean?`, [firstTerm[1], secondTerm[1]], 0],
  ];
  return node("div", { className: "quiz-grid" }, cards.map(([prompt, options, answer], index) => {
    const feedback = node("p", { className: "quiz-feedback", ariaLive: "polite" }, "");
    const optionsBox = node("div", { className: "quiz-options" }, options.map((option, optionIndex) => button(option, () => {
      feedback.textContent = optionIndex === answer ? t("correct") : t("incorrect");
      feedback.className = `quiz-feedback ${optionIndex === answer ? "correct" : "incorrect"}`;
    }, true)));
    return node("article", { className: "quiz-card" }, node("span", { className: "meta" }, `${index + 1} / 2`), node("h3", {}, prompt), optionsBox, feedback);
  }));
}

function lessonContent(lecture) {
  const index = lecture.order - 1;
  const lesson = curriculum[index];
  if (!lesson) return node("div", { className: "lesson-content" }, markdown(lecture.content), pythonLab(lecture.title, undefined, `lesson:${lecture.id}`));
  const codeCells = lesson.snippets.map(([title, code], cellIndex) => {
    const visibleTitle = language === "en" ? snippetTitlesEn[index]?.[cellIndex] || title : title;
    return node("section", { className: "code-step" }, node("h4", {}, `${cellIndex + 1}. ${visibleTitle}`), pythonLab(visibleTitle, code, `lesson:${lecture.id}:cell:${cellIndex + 1}`));
  });
  const termCards = lesson.terms.map(rawTerm => {
    const [term, definition, simple, animation] = localizedTerm(rawTerm, language);
    return node("details", { className: "term-card" },
      node("summary", {}, node("span", {}, term), node("span", { className: "term-plus", ariaHidden: "true" }, "+")),
      node("p", {}, definition),
      node("p", { className: "plain-language" }, node("strong", {}, language === "ru" ? "Простыми словами: " : "Simply: "), simple),
      node("div", { className: "term-motion" }, node("span", { className: "motion-dot" }), text(animation)));
  });
  const goals = localized(lesson.goal, language).map(item => node("li", {}, item));
  const tasks = (language === "en" ? tasksEn[index] : lesson.tasks).map(task => node("li", {}, task));
  const hints = (language === "en" ? hintLevelsEn[index] : hintLevels[index]).map((hint, hintIndex) =>
    disclosure(`${t("hint")} ${hintIndex + 1}`, text(hint)));
  const blocks = [
    node("div", { className: "lesson-kicker" }, `${t("module")} ${String(lecture.order).padStart(2, "0")} · 40–60 ${t("minutes")}`),
    node("section", { className: "lesson-section goal-section" }, node("h3", {}, t("goals")), node("ul", {}, goals)),
    node("section", { className: "lesson-section life-case" },
      node("div", { className: "case-art", ariaHidden: "true" }, node("span", {}, "₸"), node("span", {}, "▤"), node("span", {}, "↗")),
      node("div", {}, node("h3", {}, t("life")), text(localized(lesson.case, language)))),
    animationCard(lesson.visual), sampleTable(index),
    node("section", { className: "lesson-section glossary-section" }, node("h3", {}, t("terms")), node("div", { className: "term-grid" }, termCards)),
    node("section", { className: "lesson-section" }, node("h3", {}, language === "ru" ? "Разбираем на Python" : "Walk through it in Python"), codeCells),
    node("section", { className: "lesson-section quiz-section" }, node("h3", {}, t("check")), text(t("quizHint"), "muted"), quizBlock(lesson, index)),
    node("section", { className: "lesson-section" }, node("h3", {}, t("tasks")), node("ol", { className: "task-list" }, tasks), node("div", { className: "progressive-hints" }, hints)),
    node("aside", { className: "takeaway" }, node("strong", {}, t("keyTakeaway")), text(localized(lesson.next, language))),
  ];
  return node("div", { className: "lesson-content" }, blocks);
}

async function awardXP(key, kind) {
  const result = await request("/learning/events", { method: "POST", data: { event_key: key, kind } });
  learningStats = result.stats;
  const xpValue = document.querySelector("#xp-total");
  const streakValue = document.querySelector("#streak-total");
  const badgeValue = document.querySelector("#badge-total");
  if (xpValue) xpValue.textContent = `${learningStats.total_xp} ✦`;
  if (streakValue) streakValue.textContent = `${learningStats.current_streak} 🔥`;
  if (badgeValue) badgeValue.textContent = `${learningStats.badges.length} 🏅`;
  if (result.xp_awarded) notify(`✨ +${result.xp_awarded} XP`);
}

function markdown(source) {
  const root = node("div", { className: "markdown reading" }); let list = null, inCode = false;
  for (const raw of (source || "").split("\n")) {
    const line = raw.trim();
    if (line.startsWith("```")) { inCode = !inCode; continue; }
    if (inCode || !line) { list = null; continue; }
    const match = /^(#{1,3})\s+(.+)$/.exec(line);
    if (match) { list = null; root.append(node(`h${Math.min(4, match[1].length + 1)}`, {}, match[2])); continue; }
    if (/^[-*]\s+/.test(line)) { if (!list) { list = node("ul"); root.append(list); } list.append(node("li", {}, line.replace(/^[-*]\s+/, ""))); continue; }
    list = null; root.append(node("p", {}, line));
  }
  return root;
}

function pythonLab(title, starter = "# Попробуй изменить значения и запусти код ещё раз\nprices = [1200, 1500, 900, 1800]\naverage = sum(prices) / len(prices)\nprint(f\"Средняя цена: {average:.0f} ₸\")", eventKey = "playground") {
  const editor = node("textarea", { className: "code-editor", spellcheck: false, ariaLabel: `${title} Python editor` }, starter);
  const output = node("pre", { className: "code-output", ariaLive: "polite" }, t("codeHint"));
  const runButton = node("button", { type: "button" }, `▶ ${t("run")}`);
  const saveButton = node("button", { type: "button", className: "secondary" }, t("saveDraft"));
  const loadButton = node("button", { type: "button", className: "secondary" }, language === "ru" ? "Загрузить черновик" : "Load saved draft");
  saveButton.addEventListener("click", () => run(saveButton, async () => {
    await request(`/learning/drafts/${encodeURIComponent(eventKey)}`, { method: "PUT", data: { code: editor.value } });
    output.textContent = t("saved");
  }));
  loadButton.addEventListener("click", () => run(loadButton, async () => {
    const draft = await request(`/learning/drafts/${encodeURIComponent(eventKey)}`);
    if (draft.code) { editor.value = draft.code; output.textContent = language === "ru" ? "Черновик загружен." : "Draft loaded."; }
    else output.textContent = language === "ru" ? "Сохранённого черновика пока нет." : "No saved draft yet.";
  }));
  runButton.addEventListener("click", async () => {
    runButton.disabled = true; output.textContent = "Loading Python runtime…";
    try {
      await request(`/learning/drafts/${encodeURIComponent(eventKey)}`, { method: "PUT", data: { code: editor.value } });
      if (!pyodideLoader) pyodideLoader = new Promise((resolve, reject) => {
        if (window.loadPyodide) return resolve();
        const script = document.createElement("script"); script.src = "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js";
        script.onload = resolve; script.onerror = () => reject(new Error("Could not load Python. Check your internet connection.")); document.head.append(script);
      }).then(() => window.loadPyodide({ indexURL: "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/" }));
      const runtime = await pyodideLoader, capture = [];
      if (/\b(import pandas|from pandas)\b/.test(editor.value)) await runtime.loadPackage("pandas");
      runtime.setStdout({ batched: value => capture.push(value) }); await runtime.runPythonAsync(editor.value);
      output.textContent = capture.join("\n") || "Code ran successfully (no printed output).";
      await awardXP(`python:${eventKey}`, "python_run");
    } catch (error) { output.textContent = error.message; } finally { runButton.disabled = false; }
  });
  return node("div", { className: "python-lab" }, node("div", { className: "lab-head" }, node("strong", {}, t("codeTitle")), text(t("codeHint"), "muted")), editor, node("div", { className: "actions" }, loadButton, saveButton, runButton), output);
}

function lessonDiagram(lecture) {
  const labels = (lecture.topics || []).slice(0, 3).map(word => word.replaceAll("-", " "));
  const steps = labels.length ? labels : ["raw data", "analysis", "insight"];
  return node("div", { className: "concept-map", ariaLabel: "Animated concept illustration" },
    steps.map((label, index) => node("div", { className: "concept-node" }, node("span", {}, ["◉", "▦", "✦"][index] || "●"), node("strong", {}, label))),
    text("Data becomes useful when each step has a clear purpose.", "muted"));
}

function authView() {
  const fields = [
    ["email", t("email"), { type: "email", required: true, maxLength: 120, autocomplete: "username" }],
    ["password", t("password"), { type: "password", required: true, minLength: registering ? 8 : 1,
      maxLength: 128, autocomplete: registering ? "new-password" : "current-password" }],
  ];
  if (registering) fields.unshift(["name", t("name"), { required: true, minLength: 2, maxLength: 60, autocomplete: "name" }]);
  return node("div", { className: "auth" },
    heading(t("authTitle"), t("authSub")),
    node("section", { className: "card stack" },
      node("h2", {}, registering ? t("register") : t("login")),
      form(fields, registering ? t("register") : t("login"), async data => {
        if (registering) {
          await request("/auth/register", { method: "POST", data });
          registering = false;
          delete data.name;
          try {
            await signIn(data);
          } catch (error) {
            render();
            throw new Error(`Account created. Sign in to continue. ${error.message}`);
          }
        } else {
          await signIn(data);
        }
      }),
      node("div", {}, button(registering ? (language === "ru" ? "Назад ко входу" : "Back to sign in") : t("register"), () => {
        registering = !registering;
        render();
      }, true))));
}

function showOnboarding() {
  if (localStorage.getItem("learndata.onboarding.done") === "1") return;
  const dialog = node("dialog", { className: "onboarding-dialog", ariaLabel: "LearnData onboarding" });
  const steps = [t("onboarding1"), t("onboarding2"), t("onboarding3")];
  let current = 0;
  const body = node("div", { className: "onboarding-body" });
  const progress = node("div", { className: "onboarding-dots", ariaHidden: "true" });
  const action = node("button", { type: "button" }, t("nextStep"));
  const skip = button(t("skip"), () => { localStorage.setItem("learndata.onboarding.done", "1"); dialog.close(); }, true);
  function paint() {
    const description = text(current === 0 ? (language === "ru" ? "Выбери, чему хочешь научиться в первую очередь." : "Choose what you want to learn first.") : current === 1 ? (language === "ru" ? "Короткие модули выстроены от основ Python до понятной истории с данными." : "Short modules take you from Python basics to a clear data story.") : (language === "ru" ? "Запускай код прямо в браузере, а практику отправляй преподавателю." : "Run code in the browser and send your work to a teacher."));
    const content = [node("span", { className: "onboarding-illustration", ariaHidden: "true" }, ["◎", "⌁", "▶"][current]),
      node("p", { className: "eyebrow" }, `${current + 1} / 3`), node("h2", {}, steps[current]),
      description];
    if (current === 0) {
      const goal = node("select", { ariaLabel: language === "ru" ? "Учебная цель" : "Learning goal" },
        node("option", { value: "python" }, language === "ru" ? "Освоить Python" : "Learn Python"),
        node("option", { value: "portfolio" }, language === "ru" ? "Собрать проект в портфолио" : "Build a portfolio project"),
        node("option", { value: "visualization" }, language === "ru" ? "Научиться рассказывать через графики" : "Tell stories with charts"));
      goal.value = localStorage.getItem("learndata.goal") || "python";
      goal.addEventListener("change", () => localStorage.setItem("learndata.goal", goal.value));
      content.push(node("label", {}, language === "ru" ? "Моя цель" : "My goal", goal));
    }
    body.replaceChildren(...content);
    progress.replaceChildren(...steps.map((_, index) => node("span", { className: index === current ? "onboarding-dot active" : "onboarding-dot" })));
    action.textContent = current === 2 ? t("finish") : t("nextStep");
  }
  action.addEventListener("click", () => {
    if (current < 2) { current += 1; paint(); }
    else { localStorage.setItem("learndata.onboarding.done", "1"); dialog.close(); }
  });
  dialog.append(node("div", { className: "onboarding-top" }, link("LearnData", "#catalog"), button("×", () => { localStorage.setItem("learndata.onboarding.done", "1"); dialog.close(); }, true)), body, progress, node("div", { className: "actions" }, skip, action));
  dialog.addEventListener("close", () => dialog.remove());
  document.body.append(dialog); paint(); dialog.showModal(); action.focus();
}

async function signIn(data) {
  const result = await request("/auth/login", { method: "POST", data });
  token = result.access_token;
  try {
    user = await request("/auth/me");
  } catch (error) {
    clearSession();
    throw error;
  }
  sessionStorage.setItem("learndata.token", token);
  await render();
  if (localStorage.getItem("learndata.onboarding.done") !== "1") showOnboarding();
}

const admin = () => user?.role === "admin";
const lines = value => value.split("\n").map(line => line.trim()).filter(Boolean);
const titleField = maxLength => ["title", t("title"), { required: true, minLength: 3, maxLength }];
const numeric = (value, min, max, step = "1") => ({ type: "number", value, min, max, step, required: true });

function mutation(path, method, message) {
  return async data => {
    const account = user;
    await request(path, { method, data });
    if (user !== account) return;
    await render(message);
  };
}

function lifecycle(record, path) {
  const next = { draft: "publish", published: "archive" }[record.status];
  return next && button(next === "publish" ? "Publish" : "Archive",
    () => mutation(`${path}/${next}`, "POST", `Updated ${record.title}.`)(), true);
}

function courseEditor(course = {}) {
  const save = mutation(course.id ? `/courses/${course.id}` : "/courses",
    course.id ? "PATCH" : "POST", course.id ? "Course updated." : "Draft course created.");
  const title = titleField(100);
  title[2].value = course.title || "";
  return form([
    title,
    ["description", t("description"), { multiline: true, maxLength: 1000, value: course.description || "" }],
    ["level", t("level"), { choices: ["beginner", "intermediate", "advanced"], value: course.level || "beginner" }],
    ["tags", t("tags"), { multiline: true, value: course.tags?.join("\n") || "" }],
  ], t("save"), data => save({ ...data, tags: lines(data.tags) }));
}

async function catalog() {
  const [courses, enrollments] = await Promise.all([
    list("/courses", admin() ? {} : { status: "published" }),
    list("/enrollments", { student_id: user.student_id }),
  ]);
  const enrolled = new Map(enrollments.map(entry => [entry.course_id, entry]));
  const shown = new Set(courses.map(course => course.id));
  const past = await Promise.all(enrollments.filter(entry => !shown.has(entry.course_id))
    .map(async entry => request(`/courses/${entry.course_id}`)));
  const allCourses = [...courses, ...past];
  const progressByCourse = new Map(await Promise.all(enrollments.map(async entry => [entry.course_id, await request(`/enrollments/${entry.id}/progress`)])));
  const lecturesByCourse = new Map(await Promise.all(enrollments.map(async entry => [entry.course_id, await list(`/courses/${entry.course_id}/lectures`, { status: "published" })])));
  const searchInput = node("input", { type: "search", placeholder: t("search"), ariaLabel: t("glossary"), className: "global-search" });
  const searchResults = node("div", { className: "search-results", ariaLive: "polite" });
  searchInput.addEventListener("input", () => {
    const query = searchInput.value.trim().toLowerCase();
    if (!query) { searchResults.replaceChildren(); return; }
    const hits = [];
    curriculum.forEach((lesson, lessonIndex) => {
      const lessonTitle = localized(lesson.title, language);
      if (lessonTitle.toLowerCase().includes(query)) hits.push({ title: lessonTitle, detail: `${t("lesson")} ${lessonIndex + 1}`, lessonIndex });
    });
    glossary.filter(item => `${item.term} ${item.definition} ${item.simple}`.toLowerCase().includes(query)
      || localizedTerm(curriculum[item.lessonIndex]?.terms.find(term => term[0] === item.term), language)?.slice(0, 3).join(" ").toLowerCase().includes(query)
      || localized(curriculum[item.lessonIndex]?.title, language).toLowerCase().includes(query))
      .forEach(item => {
        const raw = curriculum[item.lessonIndex]?.terms.find(term => term[0] === item.term);
        hits.push({ title: item.term, detail: localizedTerm(raw, language)?.[1] || item.definition, lessonIndex: item.lessonIndex });
      });
    searchResults.replaceChildren(...(hits.slice(0, 8).map(hit => link(`${hit.title} · ${hit.detail}`, `#course/${allCourses[0]?.id}/lesson/${hit.lessonIndex + 1}`, "search-result"))));
    if (!hits.length) searchResults.append(text(t("noResults"), "muted"));
  });
  return [
    node("section", { className: "notebook-hero" }, node("div", { className: "hero-copy" }, node("span", { className: "eyebrow" }, "LEARNDATA · FIELD NOTEBOOK"),
      node("h1", {}, t("hero")), text(t("heroSub")),
      node("div", { className: "hero-metrics" }, node("span", {}, `10 ${t("lessons")}`), node("span", {}, "·"), node("span", {}, `10 ${t("practices")}`), node("span", {}, "·"), node("span", {}, "40–60 min"))),
      node("div", { className: "hero-illustration", role: "img", ariaLabel: "Illustrated data notebook: raw CSV becomes a chart" }, node("div", { className: "paper-mini" }, node("span", {}, "raw.csv"), node("span", {}, "01  02  03"), node("span", {}, "≈ 1,500 ₸")), node("span", { className: "hero-arrow" }, "→"), node("div", { className: "chart-mini" }, node("span", {}, "▂"), node("span", {}, "▅"), node("span", {}, "▇")))),
    node("section", { className: "stats-grid" },
      node("article", { className: "stat-card" }, text("XP", "meta"), node("strong", { id: "xp-total" }, `${learningStats.total_xp} ✦`), text(language === "ru" ? "Синхронизировано с аккаунтом" : "Synced to your account", "muted")),
      node("article", { className: "stat-card" }, text(t("daily"), "meta"), node("strong", { id: "streak-total" }, `${learningStats.current_streak} 🔥`), text(language === "ru" ? `Рекорд: ${learningStats.longest_streak} дн.` : `Best: ${learningStats.longest_streak} days`, "muted")),
      node("article", { className: "stat-card" }, text(t("badge"), "meta"), node("strong", { id: "badge-total" }, `${learningStats.badges.length} 🏅`), text(language === "ru" ? "За занятия, код и практику" : "For lessons, code and practice", "muted"))),
    node("section", { className: "search-shell" }, node("h2", {}, t("glossary")), searchInput, searchResults),
    admin() && node("div", { className: "card" }, disclosure("Create a course", courseEditor())),
    node("section", { className: "course-shelf section" }, node("div", { className: "section-heading" }, node("div", {}, node("span", { className: "eyebrow" }, language === "ru" ? "ТВОЯ ПРОГРАММА" : "YOUR PROGRAM"), node("h2", {}, language === "ru" ? "Практический курс" : "The field course"))),
      allCourses.map(course => {
        const enrollment = enrolled.get(course.id), progress = progressByCourse.get(course.id);
        const percent = progress?.overall_percent || 0;
        const next = progress?.lectures?.next_lecture;
        const completedIds = new Set(enrollment?.completed_lecture_ids || []);
        const started = (lecturesByCourse.get(course.id) || []).find(item => learningStats.started_lessons?.includes(item.id) && !completedIds.has(item.id));
        const resume = started || next;
        return node("article", { className: "course-card" }, node("div", { className: "course-cover" }, node("span", { className: "course-icon" }, "▤"), node("span", { className: "chip" }, language === "ru" ? "Начальный" : "Beginner")),
          node("div", { className: "course-card-body" }, node("h3", {}, language === "ru" ? "Обработка данных и визуализация" : course.title),
            text(language === "ru" ? "Python · pandas · визуализация · data storytelling" : course.description),
            node("div", { className: "course-facts" }, `${language === "ru" ? "10 основных + 3 дополнительных урока" : "10 core + 3 extension lessons"} · ${course.practice_count} ${t("practices")} · 8–10 h`),
            enrollment ? node("div", { className: "course-progress" }, node("div", { className: "progress-label" }, text(t("progress")), node("strong", {}, `${percent}%`)), node("progress", { value: percent, max: 100, ariaLabel: t("progress") })) : null,
            link(enrollment ? `${resume ? t("continue") : t("open")} →` : (language === "ru" ? "Записаться →" : "Enroll →"), enrollment ? (resume ? `#course/${course.id}/lesson/${resume.order}` : `#course/${course.id}`) : `#course/${course.id}`, "button course-cta")));
      }), allCourses.length === 0 ? node("div", { className: "empty-state" }, node("span", {}, "▤"), node("h3", {}, language === "ru" ? "Курсов пока нет" : "No courses yet"), text(language === "ru" ? "Как только преподаватель опубликует курс, он появится здесь." : "Published courses from your teacher will show up here.")) : null),
  ];
}

async function download(path, file) {
  const blob = await request(path, { download: true });
  const url = URL.createObjectURL(blob);
  const anchor = node("a", { href: url, download: file.split("/").at(-1) });
  document.body.append(anchor);
  anchor.click();
  anchor.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function materialViewer(path, file) {
  const filename = file.split("/").at(-1);
  const extension = filename.split(".").at(-1)?.toLowerCase();
  const holder = node("div", { className: "material-viewer" });
  const openButton = button(`${language === "ru" ? "Открыть материал" : "Open material"} · ${filename}`, async () => {
    const blob = await request(path, { download: true });
    const url = URL.createObjectURL(blob);
    const preview = extension === "pdf"
      ? node("iframe", { title: filename, className: "document-frame", src: url })
      : ["png", "jpg", "jpeg", "webp", "gif"].includes(extension)
        ? node("img", { src: url, alt: language === "ru" ? `Иллюстрация: ${filename}` : `Course image: ${filename}`, className: "document-image" })
        : null;
    if (!preview) { await download(path, file); return; }
    const old = holder.querySelector("iframe, img");
    if (old?.src?.startsWith("blob:")) URL.revokeObjectURL(old.src);
    holder.replaceChildren(openButton, preview);
  }, true);
  holder.append(openButton);
  return holder;
}

function lectureEditor(path, lecture = {}) {
  const title = titleField(120);
  title[2].value = lecture.title || "";
  const save = mutation(lecture.id ? `${path}/${lecture.id}` : path, lecture.id ? "PATCH" : "POST", "Lecture saved.");
  const editor = form([
    title,
    ["content", "Lecture text", { multiline: true, maxLength: 50000, value: lecture.content || "" }],
    ["duration_minutes", "Duration in minutes", numeric(lecture.duration_minutes || 30, 1, 480)],
    ["files", "Material paths (one per line)", { multiline: true, value: lecture.files?.join("\n") || "" }],
  ], "Save lecture", data => save({ ...data, duration_minutes: Number(data.duration_minutes), files: lines(data.files) }));
  const content = editor.elements.content;
  const preview = node("div", { className: "rich-preview", ariaLabel: "Lesson preview" }, markdown(content.value));
  const tools = node("div", { className: "editor-tools", ariaLabel: "Formatting tools" },
    ...[["H2", "## ", ""], ["Bold", "**", "**"], ["Code", "`", "`"], ["Callout", "\n> Важно: ", ""]].map(([label, before, after]) => button(label, () => {
      const start = content.selectionStart, end = content.selectionEnd;
      const selected = content.value.slice(start, end) || (label === "H2" ? "Новый раздел" : "текст");
      content.setRangeText(`${before}${selected}${after}`, start, end, "select"); content.dispatchEvent(new Event("input", { bubbles: true })); content.focus();
    }, true)));
  content.before(tools);
  content.after(node("span", { className: "preview-label" }, language === "ru" ? "Предпросмотр" : "Preview"), preview);
  content.addEventListener("input", () => preview.replaceChildren(markdown(content.value)));
  editor.classList.add("rich-editor-form");
  return editor;
}

function practiceEditor(path, lectures, practice = {}) {
  const title = titleField(120);
  title[2].value = practice.title || "";
  const save = mutation(practice.id ? `${path}/${practice.id}` : path, practice.id ? "PATCH" : "POST", "Practice saved.");
  const editor = form([
    title,
    ["description", "Description", { multiline: true, maxLength: 2000, value: practice.description || "" }],
    ["difficulty", "Difficulty", { choices: ["easy", "medium", "hard"], value: practice.difficulty || "easy" }],
    ["tasks", "Tasks (one per line)", { multiline: true, required: true, value: practice.tasks?.join("\n") || "" }],
    ["dataset", "Dataset material path", { maxLength: 200, value: practice.dataset || "" }],
    ["lecture_id", "Prerequisite lecture", { choices: [""] }],
    ["max_points", "Maximum points", numeric(practice.max_points || 10, 1, 100)],
    ["max_attempts", "Maximum attempts", numeric(practice.max_attempts || 3, 1, 10)],
  ], "Save practice", data => save({
    ...data, tasks: lines(data.tasks), dataset: data.dataset || null, lecture_id: Number(data.lecture_id) || null,
    max_points: Number(data.max_points), max_attempts: Number(data.max_attempts),
  }));
  const select = editor.elements.lecture_id;
  select.replaceChildren(node("option", { value: "" }, "None"),
    ...lectures.map(lecture => node("option", { value: lecture.id }, lecture.title)));
  select.value = practice.lecture_id || "";
  return editor;
}

function submissionCard(record, allowGrade = false, studentName = "") {
  const filename = record.notebook_url;
  let notebook;
  if (filename && /^https?:\/\//i.test(filename)) {
    notebook = node("a", { href: filename, target: "_blank", rel: "noopener noreferrer" }, "Open notebook");
  }
  return node("article", { className: "item" },
    node("h3", {}, `${record.practice_title || "Practice"} · attempt ${record.attempt}`),
    text(allowGrade ? `${studentName || `Student #${record.student_id}`} · ${record.status}` : record.status, "meta"),
    text(record.answer, "reading"), notebook,
    record.score != null ? text(`Score ${record.score} / ${record.max_points ?? "—"}`) : null,
    record.feedback && text(record.feedback),
    allowGrade && disclosure(record.status === "graded" ? "Change grade" : "Grade submission", form([
      ["score", "Points", numeric(record.score ?? "", 0, record.max_points ?? 100, ".01")],
      ["feedback", "Feedback · what worked and one next step", { multiline: true, maxLength: 1000, value: record.feedback || "" }],
    ], "Save grade", data => mutation(`/submissions/${record.id}/grade`, "PATCH", "Grade saved.")({
      score: Number(data.score), feedback: data.feedback || null,
    }))));
}

function submissionQueue(records, studentNames) {
  const listBox = node("div", { className: "stack" });
  const tabs = node("div", { className: "filter-tabs", role: "group", ariaLabel: t("submissions") });
  const filters = ["all", "submitted", "graded"];
  let active = "submitted";
  function paint() {
    const shown = active === "all" ? records : records.filter(item => item.status === active);
    listBox.replaceChildren(...(shown.length ? shown.map(record => submissionCard(record, true, studentNames.get(record.student_id))) : [text(language === "ru" ? "В этом списке пока нет работ." : "No submissions in this view yet.", "muted")]));
    [...tabs.children].forEach((tab, index) => { tab.classList.toggle("selected", filters[index] === active); });
  }
  for (const filter of filters) {
    const label = filter === "all" ? t("all") : filter === "submitted" ? (language === "ru" ? "Ожидают" : "Pending") : t("graded");
    tabs.append(button(label, () => { active = filter; paint(); }, true));
  }
  paint();
  return node("div", { className: "teacher-queue" }, tabs, listBox);
}

function section(title, content) {
  return node("section", { className: "section stack" }, node("h2", {}, title), content);
}

async function courseView(id) {
  const path = `/courses/${id}`;
  const filters = admin() ? {} : { status: "published" };
  const [course, lectures, practices, enrollments] = await Promise.all([
    request(path), list(`${path}/lectures`, filters), list(`${path}/practices`, filters),
    list("/enrollments", { course_id: id, student_id: user.student_id }),
  ]);
  const enrollment = enrollments[0];
  const enrollmentPath = enrollment && `/enrollments/${enrollment.id}`;
  const [progress, submissions, leaderboard] = await Promise.all([
    enrollment ? request(`${enrollmentPath}/progress`) : null,
    enrollment ? list(`${enrollmentPath}/submissions`) : [],
    request(`${path}/leaderboard`),
  ]);
  const active = enrollment?.status === "active";
  const progressPanel = progress ? node("div", { className: "card" },
    node("h2", {}, t("progress")),
    node("progress", { value: progress.overall_percent, max: 100, ariaLabel: "Course progress" }),
    text(language === "ru" ? `${progress.overall_percent}% · уроки ${progress.lectures.completed}/${progress.lectures.total} · практики с оценкой ${progress.practices.graded}/${progress.practices.total}` : `${progress.overall_percent}% · lessons ${progress.lectures.completed}/${progress.lectures.total} · graded practices ${progress.practices.graded}/${progress.practices.total}`),
    progress.blockers.length && active ? node("ul", {}, progress.blockers.map(item => node("li", {}, item))) : null,
    enrollment.status === "completed" ? text(`${t("complete")} · ${language === "ru" ? "Итоговая оценка" : "Final grade"} ${enrollment.final_grade ?? "—"} · ${language === "ru" ? "баллы" : "score"} ${enrollment.final_score ?? "—"}`) : null,
    node("div", { className: "actions" },
      progress.ready_to_complete && button(language === "ru" ? "Завершить курс" : "Complete course", () => mutation(`${enrollmentPath}/complete`, "POST", language === "ru" ? "Курс завершён." : "Course completed.")()),
      active && button("Withdraw", async () => {
        if (confirm("Withdraw and remove your submissions for this course?")) {
          await mutation(enrollmentPath, "DELETE", "You withdrew from the course.")();
        }
      }, true))) : course.status === "published" ? button("Enroll", () => mutation("/enrollments", "POST", "Enrollment saved.")({
        course_id: id, student_id: user.student_id,
      })) : null;

  return [
    node("section", { className: "course-hero" }, node("div", { className: "course-copy" },
      node("span", { className: "eyebrow" }, language === "ru" ? "ПОЛЕВОЙ УЧЕБНИК · DATA SCIENCE" : "DATA SCIENCE FIELD NOTEBOOK"),
      node("h1", {}, language === "ru" ? "Data Wrangling + Python + Visualization" : course.title),
      text(language === "ru" ? "Собери данные, найди в них закономерность и расскажи о ней. Путь построен вокруг реальных задач, а не длинных лекций." : course.description),
      node("div", { className: "course-meta" }, node("span", { className: "chip" }, language === "ru" ? "Начальный" : "Beginner"), node("span", { className: "chip" }, language === "ru" ? "10 основных · 3 дополнительных" : "10 core · 3 extensions"), node("span", { className: "chip" }, `${course.practice_count} ${t("practices")}`), node("span", { className: "chip" }, `40–60 ${t("minutes")}`))),
      node("div", { className: "course-art", role: "img", ariaLabel: "Illustrated data notebook" }, node("span", {}, "CSV"), node("span", {}, "→"), node("span", {}, "Python"), node("span", {}, "→"), node("span", {}, "Insight"))),
    progressPanel,
    admin() && node("div", { className: "card section stack" },
      node("div", { className: "actions" }, text(course.status, "meta"), lifecycle(course, path)),
      course.status !== "archived" && disclosure("Edit course", courseEditor(course))),
    section(language === "ru" ? "Карта курса" : "Course map", [
      admin() && course.status !== "archived" && disclosure("Add a lecture", lectureEditor(`${path}/lectures`)),
      node("div", { className: "lesson-path" }, lectures.length ? lectures.map(lecture => {
        const lecturePath = `${path}/lectures/${lecture.id}`;
        const completed = enrollment?.completed_lecture_ids.includes(lecture.id);
        const inProgress = !completed && learningStats.started_lessons?.includes(lecture.id);
        const available = !completed && !inProgress && progress?.lectures.next_lecture?.id === lecture.id;
        const locked = !admin() && !completed && !inProgress && !available;
        const state = completed ? "completed" : inProgress ? "in-progress" : available ? "available" : "locked";
        const stateLabel = completed ? t("complete") : locked ? t("locked") : inProgress ? (language === "ru" ? "В процессе" : "In progress") : t("available");
        return node("article", { className: `item path-item path-item-${state}` },
          node("div", { className: `path-row path-${state}` }, node("span", { className: "path-number", ariaHidden: "true" }, completed ? "✓" : String(lecture.order).padStart(2, "0")),
            node("div", { className: "path-title" }, node("span", { className: "meta" }, `${t("lesson")} ${lecture.order} · ${lecture.duration_minutes} ${t("minutes")}`), node("h3", {}, localized(curriculum[lecture.order - 1]?.title, language) || lecture.title)),
            node("span", { className: `status-pill status-${state}` }, stateLabel)),
          lessonDisclosure(`${t("read")} · ${language === "ru" ? "цели, кейс, термины, схема, Python и проверка" : "goals, case, terms, diagram, Python and quiz"}`,
            lessonContent(lecture), lecture.id, lecture.order),
          lecture.files.map((file, fileIndex) => materialViewer(`${lecturePath}/files/${fileIndex}`, file)),
      active && progress.lectures.next_lecture?.id === lecture.id && button(language === "ru" ? "Завершить урок · +20 XP" : "Mark complete · +20 XP",
            async () => { await mutation(`${enrollmentPath}/lectures/${lecture.id}/complete`, "POST", language === "ru" ? "Урок завершён." : "Lesson completed.")(); await awardXP(`complete:${lecture.id}`, "lesson_complete"); }),
          admin() && lifecycle(lecture, lecturePath),
          admin() && lecture.status !== "archived" && disclosure("Edit lecture", lectureEditor(`${path}/lectures`, lecture)));
      }) : text("No lectures to show.")),
    ]),
    section(t("practice"), [
      admin() && course.status !== "archived" && disclosure("Add a practice", practiceEditor(`${path}/practices`, lectures)),
      practices.length ? practices.map(practice => {
        const practicePath = `${path}/practices/${practice.id}`;
        const attempts = submissions.filter(record => record.practice_id === practice.id);
        const ready = !practice.lecture_id || enrollment?.completed_lecture_ids.includes(practice.lecture_id);
        return node("article", { className: "item" },
          node("h3", {}, practice.title),
          text(`${practice.difficulty} · ${practice.max_points} points · ${practice.status}`, "meta"),
          text(practice.description),
          node("ol", {}, practice.tasks.map(task => node("li", {}, task))),
          active && practice.status === "published" && ready && pythonLab(practice.title,
            practice.title.toLowerCase().includes("merge") ? "# Combine two small tables\nstudents = {\"Aruzhan\": 92, \"Dias\": 78}\nattendance = {\"Aruzhan\": 0.95, \"Dias\": 0.80}\nfor name, score in students.items():\n    print(name, score, attendance[name])" : undefined, `practice:${practice.id}`),
          practice.dataset?.startsWith("materials/") ?
            button("Download dataset", () => download(`${practicePath}/dataset`, practice.dataset), true)
            : practice.dataset && text(`Dataset: ${practice.dataset}`),
          active && practice.status === "published" ? text(`${attempts.length} of ${practice.max_attempts} attempts used`) : null,
          active && practice.status === "published" && !ready ? text("Complete the prerequisite lecture first.") : null,
          active && practice.status === "published" && ready && attempts.length < practice.max_attempts &&
            disclosure("Submit practice", form([
              ["answer", "Answer", { multiline: true, required: true, maxLength: 10000 }],
              ["notebook_url", "Notebook URL (optional)", { type: "url", maxLength: 500 }],
            ], "Submit for teacher review", async data => {
              await mutation(`${enrollmentPath}/submissions`, "POST", "Submission saved for teacher review.")({
                practice_id: practice.id, answer: data.answer, notebook_url: data.notebook_url || null,
              });
              await awardXP(`submit:${practice.id}:${attempts.length + 1}`, "practice_submit");
            })),
          admin() && lifecycle(practice, practicePath),
          admin() && practice.status !== "archived" &&
            disclosure("Edit practice", practiceEditor(`${path}/practices`, lectures, practice)));
      }) : text("No practices to show."),
    ]),
    enrollment && section(language === "ru" ? "Мои работы" : "Your submissions", submissions.length ? submissions.map(record => submissionCard(record)) : text("Пока нет отправленных работ.")),
    section(language === "ru" ? "Рейтинг группы" : "Class leaderboard", leaderboard.length ? node("ol", { className: "card" },
      leaderboard.map(entry => node("li", {}, `${entry.student_name} · ${entry.earned_points} points · ${entry.status}`)))
      : text("No learners ranked yet.")),
  ];
}

async function render(message = "") {
  const current = ++version;
  notify(message);
  nav.replaceChildren();
  mobileNav.replaceChildren();
  document.documentElement.lang = language;
  document.documentElement.dataset.theme = theme;
  const langButton = button(language === "ru" ? "EN" : "RU", () => {
    language = language === "ru" ? "en" : "ru";
    localStorage.setItem("learndata.language", language); render();
  }, true);
  langButton.setAttribute("aria-label", `${t("lang")}: ${language === "ru" ? "English" : "Русский"}`);
  const themeButton = button(theme === "light" ? "☾" : "☀", () => {
    theme = theme === "light" ? "dark" : "light";
    localStorage.setItem("learndata.theme", theme); document.documentElement.dataset.theme = theme;
  }, true);
  themeButton.setAttribute("aria-label", `${t("theme")}: ${theme === "light" ? "dark" : "light"}`);
  nav.append(langButton, themeButton);
  if (!user) {
    mobileNav.hidden = true;
    view.replaceChildren(authView());
    return;
  }
  nav.append(link(t("catalog"), "#catalog"));
  if (admin()) nav.append(link(t("teacher"), "#grading"));
  nav.append(node("span", { className: "user-chip" }, user.email), button(t("signout"), () => {
    clearSession();
    render();
  }, true));
  mobileNav.hidden = false;
  const mobileItem = (icon, label, href) => node("a", { href, className: "mobile-tab" }, node("span", { ariaHidden: "true" }, icon), node("small", {}, label));
  mobileNav.append(mobileItem("⌂", t("catalog"), "#catalog"),
    admin() ? mobileItem("▤", t("teacher"), "#grading") : null);
  view.replaceChildren(node("div", { className: "loading-skeleton", ariaLabel: t("loading") }, node("span"), node("span"), node("span")));
  try {
    learningStats = await request("/learning/stats");
    const route = location.hash.slice(1);
    const course = /^course\/(\d+)(?:\/lesson\/(\d+))?$/.exec(route);
    let content;
    if (course) {
      content = await courseView(Number(course[1]));
      if (course[2]) requestAnimationFrame(() => {
        const details = view.querySelector(`#lesson-panel-${Number(course[2])}`);
        if (details) { details.open = true; details.scrollIntoView({ behavior: "smooth", block: "start" }); }
      });
    } else if (route === "grading" && admin()) {
      const [records, students, enrollments] = await Promise.all([list("/submissions"), list("/students"), list("/enrollments")]);
      const studentNames = new Map(students.map(student => [student.id, student.name]));
      const gradedRecords = records.filter(record => record.status === "graded");
      const meanScore = gradedRecords.length ? (gradedRecords.reduce((sum, record) => sum + record.score, 0) / gradedRecords.length).toFixed(1) : "—";
      content = [heading(t("teacherTitle"), language === "ru" ? "Проверяй работы, ставь баллы и возвращай точную обратную связь." : "Review work, award points and return specific feedback."),
        node("section", { className: "stats-grid" },
          node("article", { className: "stat-card" }, text(t("roster"), "meta"), node("strong", {}, String(students.length))),
          node("article", { className: "stat-card" }, text(t("enrollments"), "meta"), node("strong", {}, String(enrollments.length))),
          node("article", { className: "stat-card" }, text(t("pending"), "meta"), node("strong", {}, String(records.filter(record => record.status === "submitted").length))),
          node("article", { className: "stat-card" }, text(language === "ru" ? "Средний балл" : "Average score", "meta"), node("strong", {}, meanScore))),
        section(t("roster"), students.length ? node("div", { className: "roster-grid" }, students.map(student => {
          const enrollment = enrollments.find(item => item.student_id === student.id);
          return node("article", { className: "item" }, node("strong", {}, student.name), text(student.email, "muted"),
            text(enrollment ? `${enrollment.status} · ${enrollment.completed_lecture_ids.length} lessons completed` : "Not enrolled yet", "meta"));
        })) : text("No learners yet. Students appear here after registration.")),
        section(t("submissions"), records.length ? submissionQueue(records, studentNames) : node("div", { className: "empty-state" }, node("span", {}, "✎"), node("h3", {}, language === "ru" ? "Пока нечего проверять" : "Nothing to grade yet"), text(language === "ru" ? "Работы появятся здесь после отправки практики учениками." : "Student submissions will appear here.")))];
    } else {
      content = await catalog();
    }
    if (current === version) view.replaceChildren(...content.filter(Boolean));
  } catch (error) {
    if (current !== version) return;
    notify(error.message, true);
    view.replaceChildren(button("Retry", () => render(), true));
  }
}

window.addEventListener("hashchange", () => render());
if (token) {
  try {
    user = await request("/auth/me");
    render();
    if (localStorage.getItem("learndata.onboarding.done") !== "1") showOnboarding();
  } catch (error) {
    clearSession();
    render();
    notify(error.message, true);
  }
} else {
  render();
}
