<div align="center">

# Latviešu treniņš

**An offline Latvian trainer for Windows that explains your mistake instead of just saying "wrong".**

Grammar-first, made for adults who already speak some Latvian (about A2 → C1) and want to use it at work:
e-commerce, websites, spreadsheets, emails, interviews.

[![Latest release](https://img.shields.io/github/v/release/IljaGerasimovs/Latviesu-Trenins?include_prereleases&label=release)](../../releases/latest)
[![Build](https://github.com/IljaGerasimovs/Latviesu-Trenins/actions/workflows/release.yml/badge.svg)](../../actions/workflows/release.yml)
![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11%20x64-0078d4)
![Offline](https://img.shields.io/badge/works-offline-2e7d32)
![UI](https://img.shields.io/badge/interface-English%20%7C%20Русский-8e24aa)
[![Licence](https://img.shields.io/badge/licence-MIT%20%2B%20CC%20BY--SA%204.0-blue)](#licence-and-credits)

[**Download**](../../releases/latest) · [What it does](#what-it-does) · [Install](#install) · [Feedback](#feedback-and-contributing) · [🇷🇺 По-русски](#по-русски)

<br>

| Textbook before every topic | An explanation after every mistake |
|:--:|:--:|
| ![Textbook](docs/screenshots/learn.png) | ![Exercise with an explanation](docs/screenshots/practice.png) |
| **Dictionary with all word forms** | **Dark theme** |
| ![Dictionary](docs/screenshots/dictionary.png) | ![Dark theme](docs/screenshots/dark.png) |

*Real screenshots of the Windows build (made automatically by the build).*

</div>

## Why this trainer

Most apps tell you *that* you were wrong. This one tells you **why**, using the rule behind the task:

> **Task:** Viņa ___ kosmētikas nevar iedomāties savu ikdienu. *(prievārds)*
> **Your answer:** par  **Correct:** bez
> **Why it is so:** the word after the gap is *kosmētikas*, in the genitive. The preposition *bez* governs exactly this case; prepositions that take a different case are grammatically impossible here.
> **Rule:** the preposition *bez* ("without") always requires the genitive: *bez klienta*.
> **How to reason:** first the meaning (where to? where from? with whom?), then the case the preposition requires, then check the form of the noun.

The same "Your version / Better / Why" format is used everywhere, and the program remembers your mistakes and brings them back at the right time.

## What it does

- **18 topics in 3 stages** — foundations (noun cases, agreement, prepositions, conjugation, tenses, negation, basic work language) → B1 to B2 (*vajag* and *jā-*, modal verbs and the conditional, *lai*, complex sentences, relative pronouns, numerals) → B2 to C1 (participles, passive voice, definite/indefinite forms, style and word choice, and more).
- **A textbook before every topic** — the rule, tables, examples with translation, typical mistakes and a step-by-step algorithm.
- **Hundreds of exercise variants** in most topics: fixed tasks plus a generator built from the dictionary and the rules, so tasks do not repeat. Prepositions use **typed frames** (a noun is only put into a frame where it makes sense, so you do not get "*bez lifts*") and **64 real sentences from the Latvian treebank LVTB**.
- **Every mistake is explained**: your answer, the correct answer, *why*, the rule, how to reason, and the whole correct sentence. Explanations also appear after correct answers, so you cannot just guess.
- **Dictionary of about 1,900 words**: everyday life (home, food, family, health, weather, city, feelings) plus work, e-commerce, office, IT and logistics, each with meaning (Russian/English), level and **every form** (declension, conjugation, tenses, imperative, conditional, participles). The extended part is generated from the Tēzaurs morphology and cross-checked against LVTB, not typed by hand.
- **Spaced repetition** of your mistakes, mistake log, statistics per topic and per skill with grades A–E.
- **"My teacher"** — offline analysis of your error patterns: knowledge map, recurring mistakes, recommendations and a 15-minute plan for today. Nothing leaves your computer.
- **Work situations and interview practice** for the e-commerce / office context, with a ready-made prompt you can paste into any chat assistant for a free check.
- **Light and dark theme, Russian or English interface**, backup and restore of your progress (JSON), import of your own words (CSV).

### Privacy and offline use

The program works **fully offline** and has **no telemetry, no account and no AI service**. Your progress lives in one local database. Optional internet features run only when you press a button (word analysis through the Tēzaurs morphology API, links to Tēzaurs and Letonika). At start-up it makes one ordinary request to this repository's *Releases* page to see whether a new version exists; you can switch that off in *Settings*.

### Who it is for

For learners who can already put a sentence together and want it to be **correct** and **natural** at work. It is not a beginner course (no alphabet or "hello" lessons) and not a conversation partner.

## Install

Go to **[Releases](../../releases/latest)** and take one of:

| File | When to use it |
|---|---|
| `LatviesuTrenins-portable-<version>.zip` | Unzip anywhere (a USB stick is fine) and run `LatviesuTrenins.exe`. Progress is stored in the `data` folder next to it. Delete the folder and everything is gone. |
| `LatviesuTrenins-Setup-<version>.exe` | Normal installer, no administrator rights needed. Progress is stored in `%APPDATA%\LatviesuTrenins` and stays when you uninstall. |

Requirements: Windows 10/11, 64-bit. No Python needed. `SHA256SUMS.txt` is attached to every release.

> **SmartScreen warning.** The program is not code-signed yet (a certificate costs money), so Windows may say "unknown publisher": click **More info → Run anyway**. You can verify the download with `SHA256SUMS.txt`, and the whole source code is here.

First start: choose the interface language (English or Russian), open **Learn**, read the first topic, then press **Practice**. The *Mistakes* and *Review* pages fill up as you go.

## Status

The current version is on the [Releases page](../../releases/latest) (see [CHANGELOG](CHANGELOG.md); the first public release was 2.7.2). Tested automatically (hundreds of unit tests, a self-check of the built exe, screenshots of every page on a real Windows runner), but:

- **The Latvian examples and the English/Russian wording have not been reviewed by a native speaker.** Corrections are very welcome, see below.
- There is no human click-through log on every Windows version yet.
- Windows only. No mobile version.

Deliberately **not** included: AI integration (no keys, no accounts), speech (the free Latvian voices have wrong stress), gamification.

## Feedback and contributing

- **Found a Latvian mistake or an unnatural sentence?** That is the most valuable report. Open an [issue](../../issues/new/choose) with the template *Language correction*: topic, the text, what is wrong, what it should be (a source if you have one).
- **Bug or idea?** Open an issue with the *Bug report* template (attach `error.log` from `%APPDATA%\LatviesuTrenins` or the `data` folder if there is one).
- **Code or content pull requests** are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).

<details>
<summary><b>For developers</b></summary>

```bash
pip install -r requirements.txt        # PySide6
python app.py                          # run from source
QT_QPA_PLATFORM=offscreen python -m unittest discover -s . -p "test_*.py"   # tests
python launch.py --selfcheck=report.txt          # opens every page and every exercise
python launch.py --screenshots=shots             # screenshots of the real window
```

- Python 3.13, PySide6, SQLite. UI strings use the Russian text as the key (`from i18n import tr as _`); the English catalogue is `locales/en.py`; text with variables uses `L(ru, en)`; the textbooks are `theory_ru.py` / `theory_en.py`. Exercises and the database stay canonical (Russian rule text) and are translated when shown.
- Regression guard for the Russian edition: golden files in `tests_data/`.
- Exercise generators: `generators.py`; semantic classes and typed frames: `semantics.py`; the extended dictionary is generated by `tools/build_vocab.py` (see `tools/morph/README.txt`).
- Releases are built by GitHub Actions (`.github/workflows/release.yml`): tests → PyInstaller → self-check of the built exe → screenshots → Inno Setup → portable zip. Details: [PUBLISHING_RU.md](PUBLISHING_RU.md); manual checklist: [TESTING_RU.md](TESTING_RU.md); history: [CHANGELOG.md](CHANGELOG.md).

</details>

## Licence and credits

- **Program code — MIT** ([LICENSE](LICENSE)). **Texts and data — CC BY-SA 4.0** ([LICENSE-CONTENT.md](LICENSE-CONTENT.md)). You may use, change and share them freely **with attribution**. © 2026 Iļja Gerasimovs.
- **Tēzaurs** (LUMII AiLab, Institute of Mathematics and Computer Science, University of Latvia, CC BY-SA 4.0) — the data behind the extended dictionary.
- **Latvian Treebank LVTB** (Universal Dependencies, University of Latvia, CC BY-SA 4.0) — real example sentences and cross-checking of the forms.
- **Qt / PySide6** (LGPL-3.0), Python, PyInstaller, Inno Setup are bundled in the Windows build.
- Full list with what was changed: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and *Settings → Sources and licences* in the program. Tēzaurs and Letonika are independent services; this project is not affiliated with them.

---

## По-русски

**Офлайн-тренажёр латышского для Windows, который объясняет ошибку, а не просто пишет «неверно».**
Для взрослых, которые уже говорят по-латышски (примерно A2 → C1) и хотят пользоваться языком на работе: интернет-магазин, сайты, таблицы, письма, собеседования.

### Почему этот тренажёр
После ошибки видно: **твой ответ → правильный ответ → почему → правило → как рассуждать → фраза целиком**. Тот же формат «Твой вариант / Лучше / Почему» везде. Ошибки запоминаются и возвращаются в нужное время.

### Что внутри
- **18 тем в 3 этапа**: основа (падежи, согласование, предлоги, спряжение, времена, отрицание, базовый рабочий язык) → B1–B2 (*vajag* и *jā-*, модальные глаголы и условное наклонение, *lai*, сложные предложения, относительные местоимения, числительные) → B2–C1 (причастия, страдательный залог, определённые/неопределённые формы, стиль и подбор слов и др.).
- **Учебник перед каждой темой**: правило, таблицы, примеры с переводом, типичные ошибки, алгоритм решения.
- **Сотни вариантов заданий** и генератор из словаря и правил; в предлогах — «типизированные рамки» (без бессмыслицы вроде *bez lifts*) и **64 настоящих предложения из латышского трибанка LVTB**.
- **Словарь примерно на 1900 слов** (быт: дом, еда, семья, здоровье, погода, город, чувства; плюс работа, интернет-магазин, офис, IT, логистика): перевод на русский и английский, уровень и **все формы**. Расширенная часть сгенерирована морфологией Tēzaurs и сверена с LVTB.
- **Интервальное повторение** ошибок, журнал ошибок, статистика по темам и навыкам, оценки A–E.
- **«Мой учитель»** — офлайн-анализ твоих ошибок: карта знаний, повторяющиеся ошибки, рекомендации, план на 15 минут. Ничего не уходит с компьютера.
- **Рабочие ситуации и собеседование** с готовым запросом, который можно вставить в любой чат для бесплатной проверки.
- **Светлая и тёмная тема, русский или английский интерфейс**, резервная копия прогресса (JSON), импорт своих слов (CSV).

### Приватность
Работает **полностью офлайн**: без телеметрии, без аккаунта, **без ИИ-сервисов**. Интернет — только по твоей кнопке (онлайн-разбор слова, ссылки на Tēzaurs и Letonika) и одна обычная проверка новой версии при запуске (отключается в «Настройках»).

### Установка
Скачай со страницы **[Releases](../../releases/latest)**:
- `LatviesuTrenins-portable-<версия>.zip` — распакуй куда угодно (хоть на флешку), запусти `LatviesuTrenins.exe`; прогресс лежит в папке `data` рядом.
- `LatviesuTrenins-Setup-<версия>.exe` — обычный установщик без прав администратора; прогресс в `%APPDATA%\LatviesuTrenins`.

Windows 10/11 x64, Python не нужен. Программа пока без цифровой подписи (сертификат платный): если SmartScreen предупреждает — «Подробнее → Выполнить в любом случае». Контрольные суммы — в `SHA256SUMS.txt` у каждого релиза.

### Статус
Актуальная версия — на странице [Releases](../../releases/latest) (изменения — в [CHANGELOG](CHANGELOG.md); первый публичный релиз был 2.7.2). Автоматически проверен (сотни тестов, самопроверка собранного exe, скриншоты всех страниц на настоящем Windows), **но латышские примеры и формулировки не проверял носитель языка** — исправления очень приветствуются (шаблон «Language correction» в [issues](../../issues/new/choose)). Только Windows, мобильной версии нет. Сознательно не делаем: ИИ-интеграцию, озвучку (бесплатные латышские голоса ставят неверные ударения), игровую мотивацию.

### Лицензия и источники
Код — MIT, тексты и данные — CC BY-SA 4.0, свободно использовать с указанием авторства. © 2026 Iļja Gerasimovs. Источники: Tēzaurs (LUMII AiLab), латышский трибанк LVTB (Universal Dependencies), Qt/PySide6 и другие — полный список в [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) и в «Настройки → Источники и лицензии». Подробнее для пользователей и разработчиков: [README_RU.md](README_RU.md).
