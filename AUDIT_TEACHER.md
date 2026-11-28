# QA report — Latviešu treniņš v2.3.0 / Mans skolotājs

## Scope

Проверены новый offline-модуль `teacher.py`, его интеграция в `app.py`, существующие Letonika parser tests, SQLite, SRS, упражнения и portable-builder контур.

## Teacher module

- 18 unit/integration tests — PASS.
- 12,000 синтетических попыток с намеренно «грязными» значениями — PASS.
- Проверены окна 1/7/14/30/60/365 дней.
- Проверена детерминированность анализа.
- Проверены границы mastery/confidence: 0–100% / 0–100%.
- Проверено ограничение ежедневного плана: не более 15 минут.
- Проверены пустая история, малый объём данных, устойчивые ошибки, улучшение, ухудшение, идеальная история, просроченные SRS-карточки.
- Проверены timezone-aware timestamps, Unicode и нестроковые исторические ответы.
- Проверен rule-specific advice для падежей.

## Regression

- `qa_full.py`: **22,647 PASS / 0 FAIL / 0 issues**.
- `unittest discover`: **18 PASS / 0 FAIL** в тестах Letonika + teacher.
- Existing Letonika parser: 2/2 PASS.
- Existing 100-exercise audit remains covered by `qa_full.py`.
- Existing generator property smoke: 22,500 PASS.

## Bugs discovered during teacher QA and fixed

1. SQL alias collision: `attempts.correct` скрывал `exercises.correct`, из-за чего повторяющийся паттерн мог не определяться. Fixed with `e.correct AS exercise_correct`.
2. Empty-history plan could still recommend mixed practice. Fixed: no data => no personalised plan.
3. Perfect history could appear as a weak point simply because a rule had many attempts. Fixed: weakness filters require accuracy below 85%.
4. Robustness for non-string historical answers. Fixed by string-safe normalization.
5. Robustness for timezone-aware timestamps. Fixed by normalising aware datetimes before comparison.

## UI/UX integration checks

- Added navigation item `🧠 Мой учитель`.
- Added period selector: 14 / 30 / 60 days.
- Added refresh action.
- Added `Начать рекомендованную тренировку` action.
- Added `Перейти к повторению` action.
- Added summary/diagnosis, pattern table, knowledge map and daily plan.
- Theme remains palette-aware; no hardcoded white/black UI colors.

## Remaining environment limitation

Qt GUI was not physically clicked through on Windows in this environment because the available runtime does not provide a working PySide6 desktop session. The Python/SQLite/business-logic QA is therefore automated; the final Windows GUI smoke test still belongs to the target machine.
