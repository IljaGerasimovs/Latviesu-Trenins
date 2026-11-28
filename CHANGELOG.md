# Changelog

## 2.7.1 — topic titles and contrast
- **Topic titles in the interface language** (`locales/topics.py`, `i18n.topic_name/topic_lv/topic_label`): "Падежи существительных (Lietvārdu locījumi)" / "Noun cases (Lietvārdu locījumi)". The topic list in *Learn* shows two lines (title, then the Latvian term and stage); home tiles, practice, statistics, mistakes, teacher and the textbook heading use the same names. Topics 8 (*Vajag and jā-*) and 10 (*Lai*) are Latvian words and are not repeated in brackets. The database keeps the Latvian titles.
- **Readable secondary text**: subtitles, hints in the work/interview pages and input placeholders are dark grey (`#333333`, contrast about 11:1) in the light theme and light grey in the dark theme (before: `palette(mid)`, about 2.3:1). `.muted` class in the textbook CSS.
- Home page scrolls instead of squeezing; topic tiles in two columns; long labels wrap; statistics table: the topic column stretches, the table is read-only; mistakes table: wider topic column.

## 2.7.0 — English edition (one build, two languages)
- **Interface language** (Settings → «Язык интерфейса»): Russian or English; the first start asks which one. One program, one save file: exercises and the database stay canonical (Russian rule keys, Latvian text), only what is *shown* is translated, so progress works in both languages.
- **Three i18n layers** (`i18n.py`): `tr as _` for interface strings (Russian text is the key; Russian mode returns it unchanged), `L(ru, en)` for text with variables, `theory_ru.py` / `theory_en.py` for the textbook. English catalogue: `locales/en.py`; vocabulary glosses `locales/gloss_en.py`; explanation tables `locales/explain_en.py`. A test fails if a wrapped string has no English version.
- **Native-language hints** (`i18n.l1()`, Settings → «Подсказки для русскоговорящих»): comparisons with Russian and «Типичные ошибки русскоговорящих» are tagged in the textbook (`X(...)`, `MIS(...)`) and hidden when off. Default: on in Russian, off in English; can be switched independently. Other native-language packs can be added next to `'ru'`.
- **Regression guarantees for the Russian edition**: golden files `tests_data/explain_golden_ru.json` (828 explanations) and `tests_data/wordview_golden_ru.json` (134 word cards) — Russian output is byte-identical to 2.6.0; the English output of explanations/word cards contains no Cyrillic except words the user saved himself.
- **No GitHub needed for updates**: `UPDATE_URL` in `updater.py` may point to a JSON file `{"version","url","notes"}` on any https site/cloud; `packaging/Build_Installer.bat` builds the Setup.exe locally (tests → PyInstaller → self-check → Inno Setup).
- **Portable mode**: a `portable.txt` file next to the exe makes the program keep its data in `data\\` next to it (`app.data_dir()`; `LATVIESU_DATA` overrides; self-check never touches real data). `packaging/Build_Portable_Exe.bat` builds the portable zip without Inno Setup; the GitHub workflow also ships it. Verified on a Linux PyInstaller build (self-check OK, data goes to `data/`); not on Windows.
- Fixed in the merged translation draft: export/import/CSV buttons crashed (`_unused('…')` was called as a function and `p,_unused=QFileDialog…`).
- Not verified: everything on Windows (PyInstaller, Inno Setup, Make_Portable, Apply_Patch, first-run language dialog); English wording has not been reviewed by a native speaker.

## 2.6.0 — установщик для других пользователей (техническая часть)
- **Single-file installer pipeline**: `packaging/latviesu.spec` (PyInstaller, onedir, no console, unused Qt modules excluded, ~190 MB unpacked), `packaging/installer.iss` (Inno Setup: per-user install without admin rights, Start-menu + optional desktop shortcut, Russian/English wizard, user data in %APPDATA% is never touched by install/uninstall/update), `.github/workflows/release.yml` (on `git tag vX.Y.Z`: run tests on Linux → build on Windows → smoke-test the built exe → installer + portable zip + SHA256SUMS attached to a GitHub Release; the tag must match APP_VERSION).
- **`launch.py`** — entry point of the exe; `LatviesuTrenins.exe --selfcheck=report.txt` runs the same self-check as Diagnose.bat inside the frozen build (used by the workflow as a smoke test; verified here on a Linux PyInstaller build: exit code 0).
- **Update check** (`updater.py`): at start the program asks the public GitHub Releases API for the latest version and shows a banner with a download link; nothing about the user is sent; links are forced to the project's own repo; silent on any error; can be switched off in Settings. Disabled until `UPDATE_REPO` is set — the workflow fills it with the repository name automatically.
- Window/installer icon (`assets/`). Tests: `test_v260.py` (updater, banner, settings, entry point, packaging files).
- Not verified: the Windows parts (PyInstaller on Windows, Inno Setup compile, GitHub runner) — first run on GitHub may need small fixes from the Actions log.

## 2.5.3 — «почему правильно», вкладки глагола, надёжный патч
- **Why-it's-correct feedback** (`explain.py`): after *every* answer the program explains the example itself in Russian — «Почему это правильно / Почему так», «Правило», «Как рассуждать», «Правильная фраза целиком». Covers all 49 ready-made tasks and all 18 generators (checked on 2 700 generated tasks: every explanation is specific, mentions the correct form, no formatting artefacts). Settings → «Показывать разбор и после правильного ответа» can switch it off for correct answers; after a mistake it is always shown. Latvian mode keeps the original short fields.
- **Verb forms are no longer one long pile**: dictionary card and «Формы слова → Letonika» use tabs — Главное (key forms) · Времена · Повелительное · Условное · Долженствование · Пересказ · Причастия. Each mood has a one-line rule; forms a verb does not have (e.g. imperative of varēt) are explained instead of silently missing. The chosen tab is remembered when you open the next verb. Letonika results go to the same tabs; missing parts are filled locally and marked.
- **Content bug fixed (topic 2)**: «Tā ir ___ kompānijas adrese. (jauns)» has two correct answers in Latvian but only one was accepted. The genitive agreement task now uses «Šodien nav ___ N» / «Mums nav ___ N».
- **Patch installer rewritten** (`apply_patch.py` + thin `Apply_Patch.bat`): finds the real program folder even if the outer project folder is dragged (the old installer then patched the *source* copy and the portable app stayed old); backs up; fixes `_pth`; imports all modules and runs `selfcheck.py` on a COPY of the user's database; on any failure restores the old files automatically. Writes `patch_log.txt`. Tested here on a fake portable layout (outer folder, direct folder, trailing slash, repeat run, rollback, wrong folder, missing files).
- **Diagnostics**: `Diagnose.bat` / `selfcheck.py` (opens the real window offscreen on a copy of the data, walks all pages, 18 topics, dictionary, review) and `error.log` — every exception, including those inside button handlers (previously silent under `pythonw`), is logged and shown once in a dialog with the text. Startup errors are shown instead of a silent exit.
- **Window can be closed while an online request hangs** (used to refuse with «дождись завершения»); smaller minimum window size (940×600); stale answer buttons are removed immediately.
- Settings are now loaded at start (Russian/Latvian explanations were reset until the settings page was opened).
- Launcher/builder: `explain.py`, `selfcheck.py`, `Diagnose.bat`; launcher self-test also imports `app`. Patch module list is derived from the folder (a forgotten module is no longer possible).
- Tests: 111 unit/GUI tests (+28) and qa_full 45 159 checks; upgrade check from the databases of 2.4.0–2.5.1 passes.

## 2.5.2
- **Fixed:** in «Практика» the text of the previous answer stayed in the input field when the next task started. Now the field and the feedback are cleared on every new task (new task button, next card, review cards). Regression test fails on 2.5.1.
- **Patch installer** (`patch_tools/`): `make_patch.py` builds a ~200 KB patch zip with `Apply_Patch.bat`; it updates any folder containing app.py (the 600 MB portable build does not have to be downloaded again), keeps a backup of the old files, makes sure the embedded Python can import the modules, and runs a self-test.

## 2.5.1
- **Reset statistics**: Settings → «🗑 Сбросить статистику…». Asks for confirmation, writes a JSON backup next to the database first, then deletes answers, mistakes/review cards and generated exercises. Dictionary, own words and settings (theme) are kept.

## 2.5.0 — textbook, dark theme, dictionary & review fixes (user feedback)
- **AI/API removed from the UI for now** (settings, buttons). Free path instead: "📋 Скопировать запрос" in Рабочие ситуации / Собеседование, and "📋 Скопировать ошибку для разбора в чат" after a wrong answer (`prompts.py`, includes level, answer format and your recent mistakes). `services.py` / `secret_store.py` stay for the future.
- **Dark theme**: toggle button under the menu + Settings (system / light / dark), saved; HTML pages follow the theme.
- **Full textbook** before every topic (`theory_ru.py`, 18 chapters, Russian explanations + Latvian examples with translations, tables, typical mistakes, step-by-step algorithm).
- **Stages renamed**: «Этап 1 · Основа (Pamati)», «Этап 2 · От B1 к B2 (No B1 uz B2)», «Этап 3 · От B2 к C1 (No B2 uz C1)» + an explanation block on the home page.
- **Letonika verbs**: parser rewritten (nested tables, comma person labels, missing end tags, combined indicative+imperative table, extra tables shown as-is). If Letonika still returns only part of the moods, the rest is built locally for known verbs (clearly marked). New button to save the raw Letonika response for diagnostics.
- **Dictionary**: Letonika/e-pupa-style cards (cases x number with questions in Russian, instrumental row, full verb paradigm: indicative, imperative, conditional, debitive, reported, participles; adjectives with definite forms). Exact match is shown first. Online errors are explained in plain Russian instead of a raw "404". Lexicon grew to 77 nouns / 41 verbs (family, home, work words: tēvs, māte, māsa, ...).
- **"Начать повторение" fixed**: it filled the Practice page but never switched to it; now it switches, continues through all due cards, and says so when nothing is due.
- Fixed: participle forms (strādājis, not strādāis), no debitive for "būt".
- Tests: 79 unit/GUI tests (+22) and qa_full 45,157 checks. The portable builder now copies the new modules (caught by an existing test).

## 2.4.3 — portable builder fixes (found on the first real Windows run)
- **`Expand-Archive : .whl is not a supported archive file format`** - Windows PowerShell's `Expand-Archive` only accepts `.zip`. Wheels are now extracted with the embedded Python's `zipfile` (also overwrites files shared between the PySide6 wheels, and is much faster).
- The embedded runtime's `python313._pth` now lists `..`: with a `._pth` file Python does not add the script folder to the import path, so `app.py` (one level above `runtime\`) could not have imported `content`, `generators`, ... - would have been the next failure.
- `LatviesuTrenins.bat` runs an import self-test with a visible console first and only then starts the window; on failure it shows the error and waits.
- New tests: wheels never go to Expand-Archive, `..` present in `_pth`, every imported local module is copied by the builder (this class of omission broke 2.4.0 once already), launcher self-test present.

## 2.4.2 — final hardening after second independent review
- **DPAPI fails closed:** if Windows encryption is available but fails, the key is NOT stored (previously plain-text fallback); the user gets a message. A failed migration of an old plaintext key never crashes a read.
- New tests: failed encryption stores nothing (DB + GUI), `show_ai_mistake` (button "Разобрать эту ошибку AI") and the teacher page render, natural-wording filters.
- Wording (reviewer's naturalness notes): requests are now "Lūdzu, izlabojiet kļūdu." style (no "labojiet man ..."; izlabot/atsūtīt added); odd adjective+noun pairs (precīza kļūda, pareiza vakance...) are filtered; job-search sentences use "Man".
- README: one consistent statement about key storage. Added `FIRST_RUN_CHECKLIST_RU.md`.
- Still open (needs a native speaker): linguistic naturalness review of the generated sentences.

## 2.4.1 — hotfix after independent review
- **Crash fixed:** `show_ai_result()` (AI check result) raised `NameError` in 2.4.0: `esc = lambda x: html.escape(...)` referred to the module `html`, but the same function assigned a local `html = ...`. pyflakes cannot see this inside a lambda and no test called the function. Local variables in `show_ai_result`, `show_topic`, `show_word_row` renamed to `doc`.
- New regression tests: an AST test that fails if ANY function assigns a name that is also a module import, and a GUI test that renders every HTML path (AI result on all screens, all topic pages, 60 dictionary cards, wrong-answer feedback). Both verified to FAIL on 2.4.0 code and PASS now.
- **API key encryption:** new `secret_store.py` - on Windows the key is stored with DPAPI (bound to the Windows user; `dpapi1:` prefix); an existing plaintext key is migrated on first read. On other systems it stays plain. Backups still never contain the key. NOTE: the DPAPI call itself could not be run on Linux; the logic around it is tested with a stand-in.
- Vocative of masculine -s/-š nouns is now the primary form from the Latviešu valodas aģentūra dictionary (galds -> **gald!**, klients -> klient!). Old vocative rows are re-seeded automatically.
- Topic 13 wording: the rule is stated for the nominative (counting); other cases agree (ar pieciem klientiem).
- Honest scope notes: topic 17 has 14 curated style scenarios (not hundreds); numerals/relative clauses/style items are curated pools plus compositions, not unlimited.

## 2.4.0 — content & stability release
**Critical fix**
- `finish_exercise` crashed on EVERY answer (`UnboundLocalError`: local variable `html` shadowed the `html` module), so no feedback was ever shown. Found by a real (offscreen) Qt test; the old stub-based QA could not see it.
- Generated exercises are stored as plain dicts (`sqlite3.Row` has no `.get`) - fixed.
- Portable builder did not copy `teacher.py`, so the portable build could not start. Fixed (also copies `generators.py`, `lexicon.py`).

**Original complaint solved: tiny, repeating exercise pool**
- New `generators.py`: generators for ALL 18 topics (previously 9). Topic 1 went from 4 repeating sentences to ~800 distinct ones; every topic now has dozens to thousands of variants; the last 10 questions of a topic are never repeated; "all topics" mode also uses generators.
- New `lexicon.py`: vocabulary grew 15 -> 50 nouns, 8 -> 28 verbs, 5 -> 13 adjectives (full singular/plural/definite paradigms, verb tenses, natural verb+object pairs, participles). Paradigm helpers are verified against the hand-written original tables.
- Choice exercises are now generated too (topics 7, 17).

**Content errors fixed**
- Topic 6 generator asked "Es ___" but the stored answer used a random person (correct only 16% of the time).
- Topic 8: "Man ___ pārbaudīt datus" -> "Man jāpārbauda pārbaudīt datus". Reworded with the noun in the nominative.
- Topic 9: "Es ___ palīdzēt" had two valid answers; every item now names the verb in brackets.
- Topic 11: past main clause + future condition fixed; hints (iemesls/laiks/...) remove ambiguity.
- Topic 13: numerals taught "5+ -> nominative plural"; correct rule is 2-9 nominative plural, 10+ genitive plural (desmit klientu). Theory, seeds and generator fixed.
- Answers may list valid alternatives (`a|b`): bez/no/pie-type items, kurš|kas, kuru|ko, atsūtīt|nosūtīt, jo|tāpēc ka ...
- "ar": rule now states instrumental = accusative form in the singular, dative form in the plural (generator includes plural items).

**Security / data**
- The OpenAI API key is never written to backup JSON and is never overwritten on import.
- Old seed rows and buggy generated rows from previous versions are retired automatically on first start.

**Tests**: 42 unit/integration tests (incl. real-Qt offscreen smoke tests) + `qa_full.py` 45,153 checks, all passing.

## 2.1.1 — audit build
- Исправлена жизненная модель фоновых HTTP-потоков.
- Исправлен AI callback для рабочих ситуаций и добавлен `show_ai_mistake`.
- Поиск словаря теперь видит словоформы локальной базы.
- Исправлены генераторные объяснения темы 1.
- Убран ошибочный стартовый лемматический элемент `faila`.
- Улучшен dark/light UX и адаптивный размер окна.
- Исправлена отображаемая оценка до первой попытки.
- Морфологический результат отображается таблицей, когда API возвращает записи.
- Добавлены smoke/regression tests и UI/UX audit report.


## 2.0.0
- Реализованы все основные запланированные модули приложения.
- Добавлены Tēzaurs dictionary API и Latvian morphology API.
- Добавлена полноценная AI-проверка свободного текста через Responses API.
- Добавлен генератор упражнений.
- Улучшены ошибки/повторение/статистика/резервное копирование.
- Добавлен portable build без системной установки Python.
- Добавлен пользовательский Letonika connector: запрос страницы, парсинг таблиц склонения и показ парадигмы внутри приложения.

## 2.1.0
- Full Letonika verb-table normalization: indicative, imperative, reported, conditional, necessity and infinitive forms.
- Letonika noun and diminutive paradigms rendered in the app UI.
- Added short-lived Letonika cache and retry on a user-triggered request.
- Improved network retries for morphology/Tēzaurs/OpenAI calls.
- Backup import now restores words, forms, examples, mistakes, attempts, AI checks and user words.
- Updated default AI model setting to gpt-6-luna; model remains user-configurable.

## QA hardening — 2026-10-03
- Full regression/property QA pass completed.
- Unicode-aware local search fixed.
- Backup/import collision and rollback handling hardened.
- AI-check import deduplicated.
- Generator semantic pools improved.
- `vajadzētu` generator grammar corrected.
- Generated exercise duplicates reduced.
- AI feedback append logic hardened.
- `dokuments` vocative corrected.

## 2.3.0
- Добавлен офлайн-модуль «Мой учитель».
- Поиск устойчивых паттернов ошибок по правилам, навыкам, темам и повторяющимся ответам.
- Карта знаний с оценкой освоения и уверенностью.
- Анализ динамики, темпа и повторов.
- Персональный 15-минутный план.
- Рекомендованная тренировка прямо из модуля.
- Добавлены 15 unit/integration тестов teacher engine.
