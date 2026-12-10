# LearnData · Product & learning design spec

## 1. Product vision

**Promise:** move from an unfamiliar, messy dataset to a useful, defensible data story in one focused 40–60 minute session. LearnData teaches by alternating explanation, example, action and feedback. The student always knows what the next step is and why it matters.

**Audience:** first- and second-year students beginning analytics or data science. The examples use familiar contexts—campus surveys, KZT prices, public transport, cafés and e-commerce—without assuming prior Python knowledge.

**Product principles:**

1. Every concept answers a human question before introducing syntax.
2. A diagram changes when the underlying data operation changes; decoration does not substitute for explanation.
3. Small runnable experiments precede a larger assignment.
4. Progress and feedback belong to the learner's account and follow them between devices.
5. The notebook visual language makes the page feel like a well-organized field notebook: paper, ruled lines, ink, margin marks and restrained annotations.

The current implementation keeps FastAPI, PostgreSQL and native ES modules. This avoids introducing a build pipeline into a small course project while the interface and content model are being validated. The renderer uses DOM text nodes for authored content; the curriculum is a structured JavaScript module rather than HTML strings. A later move to React is justified only if separate product surfaces, offline editing or a larger component team make the extra toolchain worthwhile.

## 2. Information architecture

```text
LearnData
├── My notebook
│   ├── Personal dashboard (XP, streak, badges, resume)
│   ├── Course catalogue
│   ├── Search (lessons + glossary)
│   └── Course path
│       ├── Lesson
│       │   ├── Goals
│       │   ├── Life case + sample data
│       │   ├── Animated concept
│       │   ├── Glossary
│       │   ├── Walkthrough + Python lab
│       │   ├── Knowledge check
│       │   └── Practice + submission status
│       └── Progress + leaderboard
└── Teacher space
    ├── Class roster + participation
    ├── Pending submissions
    ├── Rubric, score and feedback
    └── Course / lesson editor with preview
```

### Student flow

1. Create an account or sign in.
2. Three-step onboarding: set a learning goal → understand the course map → run a first Python cell.
3. Enroll, see the next available lesson and open the course map.
4. Read one short section, inspect a familiar example, inspect the small sample table and expand glossary terms.
5. Edit and run Python; the draft is saved to the account.
6. Answer two checks, open progressive hints, submit practice and see its status.
7. Receive teacher feedback, XP and streak updates; resume from the last started lesson.

### Teacher flow

1. Register a teacher account and assign the existing `admin` role using the operator CLI; the product label is “Teacher”.
2. Review class participation and the pending queue.
3. Open a student's answer, apply the score rubric, leave one specific strength and one next step.
4. Create/edit a lesson with formatting controls and rendered preview; publish only after checking learner view.

## 3. Design system

### Visual language

The page is a ruled field notebook, not a literal spiral-bound prop. Warm paper is the canvas, fine blue-grey rules provide rhythm, a muted red left margin carries the notebook cue, and dark ink handles long reading. The single-stroke line illustrations use data symbols rather than stock photography. Small local sample tables provide concrete evidence next to each case.

| Token | Light | Dark | Use |
|---|---|---|---|
| Paper | `#FBFAF5` | `#111827` | Page background |
| Paper inset | `#F3F0E6` | `#1A2435` | Cases, diagrams, covers |
| Ink | `#202A3C` | `#ECF0F6` | Body copy |
| Muted ink | `#647085` | `#A2AEC0` | Metadata, hints |
| Notebook blue | `#304B7E` | `#9CB6E8` | Links, primary actions |
| Learning green | `#137A67` | `#65C6A9` | Success, progress |
| Margin rule | `#EDC9C4` | `#805C63` | Notebook margin |

**Typography:** DM Sans for interface and explanations; Newsreader for lesson and section titles; DM Mono for code, labels and data. System fallbacks preserve legibility offline.

**Spacing scale:** 4, 8, 12, 16, 24, 32, 48, 64 px. **Radii:** 10, 16, 24 px. **Elevation:** one low shadow for cards and one larger shadow for overlays; avoid stacking shadows. **Controls:** minimum 42 px touch height, visible focus ring, clear disabled state, text label on primary actions.

**Components:** notebook hero, metric card, course card, status chip, timeline node, ruled content page, concept diagram, sample-data table, glossary disclosure, code editor/output, quiz card, feedback panel, PDF/image viewer, onboarding dialog and mobile bottom tab bar.

### Theme, layout and responsive behavior

- Light and dark themes use the same semantic tokens; the user preference is saved locally.
- Desktop: compact top bar, readable course column, two-column goal/case areas and side-by-side quizzes.
- Tablet: single course column, two-column glossary and sample table overflow when needed.
- Mobile: one-column lesson, full-width code controls, horizontally scrollable data preview and fixed bottom navigation with safe-area padding.
- Reduced-motion preference collapses decorative transition duration and disables looping emphasis.

## 4. Key screen wireframes

### Landing / catalogue

```text
┌ LearnData ───────── My notebook  Teacher  RU/EN  Theme ┐
│ [paper hero] From messy CSV to a data story             │
│ Python · 10 lessons · 10 practices · 40–60 min          │
│ [small dataset → chart illustration]                    │
├ XP      streak      badges                               ┤
│ [Search lesson or term …]                                │
│ [Course cover] description / progress / Continue →      │
└─────────────────────────────────────────────────────────┘
```

The first meaningful action is “Continue learning”. The course card carries progress, level, lesson/practice count and time estimate. Search results open the matching lesson or glossary term.

### Course path

```text
Course title + outcome + Beginner · 10 lessons · 10 practices
Progress 32%  ━━━━━━━────────  3 lessons complete
01 ✓ Intro and data question                      Completed
02 ✓ Pandas tables                                Completed
03 ● Reading real files                           In progress
04 ○ Cleaning                                     Locked
...
```

The timeline makes prerequisites and the next action visible. Completed, available, in-progress and locked states have distinct icon, text and shape; color is supplemental.

### Lesson page

```text
Lesson / duration / progress
Goals (3)                 Life case + KZT sample table
Animated operation diagram (pipeline / join / groupby…)
Key terms → definition → plain-language analogy → motion
Short walkthrough → editable Python cell → Run / Save
Knowledge check 1                     Knowledge check 2
Practice tasks + dataset preview + progressive hints
Submit → pending → teacher feedback → next lesson
```

### Practice + Python lab

The task statement stays above the editor. A small sample dataset and expected shape are visible before code. Editor and output are visually separate; errors appear in the output panel. “Save draft” persists by learner and lesson. Submission supports answer text and notebook URL, then shows queued/graded state and returned feedback.

### Teacher grading

Class metrics → roster cards → submission queue. Each submission shows the learner name, attempt, assignment, answer, score scale, feedback field, and current status. The rubric prompt asks: what worked, what needs evidence, and one useful next step. A class filter and pending/graded tabs are the next improvements after the current single queue.

## 5. Lesson block schema

`frontend/curriculum.js` is the initial structured-content source. It intentionally keeps content as data and inserts it through DOM text nodes. A future database-backed editor can store the same shape as JSONB.

```json
{
  "id": "cleaning-missing-values",
  "title": {"ru": "Пропуски и типы", "en": "Missing values and types"},
  "durationMinutes": 50,
  "goals": {"ru": ["Посчитать пропуски", "Выбрать тип", "Обосновать обработку"], "en": ["Count gaps", "Choose a type", "Explain the treatment"]},
  "case": {"context": "Almaty transport fare survey", "sampleRows": []},
  "terms": [{"term": "Missing value", "definition": "...", "plainLanguage": "...", "animation": "missing"}],
  "blocks": [
    {"type": "diagram", "variant": "missing"},
    {"type": "table", "rows": []},
    {"type": "code", "language": "python", "starter": "...", "draftKey": "..."},
    {"type": "quiz", "kind": "multiple_choice", "choices": [], "answer": 0},
    {"type": "practice", "tasks": [], "hints": ["...", "..."]}
  ],
  "takeaway": {"ru": "...", "en": "..."},
  "nextLessonId": "transform-filter-create"
}
```

Block types: `text`, `callout`, `term`, `diagram`, `table`, `image`, `code`, `quiz`, `practice`, `reflection`, `next`. All user-authored text must render as text, not executable markup. Image blocks require alt text and a caption; quiz feedback requires a live region; code blocks require a label and saved draft key.

## 6. Core 10-module curriculum

Each module is scoped for a 40–60 minute session. Every one has measurable outcomes, a local-life case, four terms, a concept animation, two runnable snippets, two quick checks and three practice tasks.

| # | Module | Case / data | Diagram | Practice outcome |
|---:|---|---|---|---|
| 1 | Data wrangling + Python | Café sales in KZT | Raw → clean → transform → visualize → story | State a question and inspect a dataset |
| 2 | Pandas basics | Student scores and cities | Series → index → DataFrame | Select columns and filter rows |
| 3 | Read CSV, Excel and messy files | Shop orders + stock workbook | File → schema → validation | Read sample rows and detect delimiter |
| 4 | Cleaning | Transport fare survey | Missing → decision → checked | Count gaps, deduplicate, inspect outlier |
| 5 | Transform | Marketplace discount orders | Select → filter → derived column | Compute net price and validate totals |
| 6 | Groupby and aggregation | Café branch sales | Rows → category buckets → totals | Compare count, mean and sum |
| 7 | Merge / join / concatenate | Student registry + marks | Two tables → shared key → joined table | Find unmatched IDs and explain join type |
| 8 | Reshape | Weekly city travel survey | Wide → melt → long → pivot | Reshape and verify key uniqueness |
| 9 | Matplotlib + Seaborn | Bus wait times by route | Question → chart → evidence | Select chart, label units, avoid causal claim |
| 10 | Data story + Tableau | Debate registrations / food waste | Context → finding → limitation → action | Build a dashboard and evidence-led story |

The current seed course retains existing Assignment 5–8 resources and adds the richer learning layer. The ten core blocks are served in Russian with English technical vocabulary; the interface controls are bilingual. Fully translated lesson copy and teacher-authored content blocks are the next editorial milestone.

## 7. Animation inventory

| Animation | What moves | Teaching purpose |
|---|---|---|
| Data pipeline | A highlighted stage advances across five labelled transformations | Distinguish raw input from a communicated insight |
| Join / merge | Two row sets travel toward a shared-key match; unmatched records remain visible | Show key-based matching and why some rows disappear |
| Groupby + aggregate | Individual rows sort into labelled buckets, then reduce to totals | Separate grouping from the aggregation operation |
| Missing-value handling | A blank cell is identified, a strategy is selected and a validation count updates | Make the decision explicit; show that a blank is not zero |
| Wide ↔ long | Columns fold into category/value rows; pivot reverses the mapping | Explain the change in shape and grain |
| Filter / derive | A boolean mask dims excluded rows; a computed column fills cell-by-cell | Connect code to row-level effects |
| Chart choice | Same values switch between bar, line and distribution views | Tie chart choice to question, not style |

Use SVG or CSS with labelled stages, keyboard-readable captions and a static reduced-motion version. Animation must not rely on color alone.

## 8. Four-week MVP v2 roadmap

| Week | Deliverable | Acceptance check |
|---|---|---|
| 1 | Notebook shell, tokens, light/dark, RU/EN controls, mobile navigation, responsive course card and timeline | Core screens work from 360 px through desktop; keyboard focus is visible |
| 2 | Structured 10-lesson curriculum, glossary search, concept diagrams, sample tables, 2 checks and 3 tasks per lesson | A beginner can explain each core term using the lesson without opening a PDF |
| 3 | Pyodide runner, per-account draft save, image/PDF viewer, three-step onboarding, server XP/streak/badges | Draft reloads on a second session; repeated event does not award duplicate XP |
| 4 | Teacher rich editor/preview, roster metrics, pending/graded views, feedback rubric, error/empty/loading states, accessibility review | Student submits; teacher grades; student sees score/feedback and server progress updates |

### v3

- Teacher-authored structured blocks stored in PostgreSQL; lesson version history and preview-as-student.
- Assignment rubric dimensions and reusable feedback comments; class exports and filters.
- Per-lesson image/caption asset management and offline-friendly cached reference sheets.
- More assessment formats, code test cases, hint sequencing and course recommendations based on observed gaps.
- Streak reminders and cohort analytics only after consent and privacy review.

## 9. Success criteria

**End-to-end:** a new student can register, finish onboarding, enroll, complete one lesson, run and save Python, pass two checks, submit an assignment, receive a grade and see server-synced XP/progress without leaving LearnData.

**Learning:** in a 5-question pre/post check, the learner improves by at least 2 answers; after the lesson, they can define a target term in their own words and predict a small code result. Track by concept, not just course completion.

**Usability:** 80% of first-time test participants find “continue”, run a cell and submit without moderator help; median time to first successful run under 5 minutes; keyboard-only completion of lesson and practice; no horizontal page overflow at 360 px.

**Teacher usefulness:** median grading time under 3 minutes per short assignment; feedback includes a specific strength and actionable next step; class roster clearly identifies work awaiting review.

**Accessibility and resilience:** 4.5:1 contrast for normal text, headings and landmarks, labelled form controls, keyboard operable disclosures and quiz, reduced-motion option, useful empty/error states, and no loss of saved draft on a failed run.

**Honest current boundary:** the present MVP has account-synced XP/streak and drafts, server enrollment/lecture completion, PDF/image viewers and a formatting-toolbar-plus-preview editor. It does not yet store the structured curriculum in the database, provide versioned authoring, support full translation of every prose block or expose rubric dimensions as separate grade fields. Those remain explicit v2/v3 work, not hidden behind a polished screen.
