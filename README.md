# Latviešu treniņš

**An offline Latvian trainer for Windows that explains your mistake instead of just saying "wrong".**
Grammar-first, built for adult learners who already speak some Latvian (about A2 → C1) and want to use it at work: e-commerce, websites, spreadsheets, emails, interviews.

🇷🇺 Русская версия — [ниже](#по-русски). Interface and textbook are available in **English** and **Russian**; switch in *Settings*.

| Textbook for every topic | Exercise with an explanation |
|---|---|
| ![Learn](docs/screenshots/learn.png) | ![Practice](docs/screenshots/practice.png) |
| **Dictionary with word forms** | **Dark theme** |
| ![Dictionary](docs/screenshots/dictionary.png) | ![Dark theme](docs/screenshots/dark.png) |

## Download

Go to **[Releases](../../releases/latest)** and take one of:

- `LatviesuTrenins-portable-<version>.zip` — unzip anywhere (a USB stick is fine) and run `LatviesuTrenins.exe`. Your progress is stored in the `data` folder next to it. Delete the folder and everything is gone.
- `LatviesuTrenins-Setup-<version>.exe` — normal installer; progress is stored in `%APPDATA%\LatviesuTrenins`.

Windows 10/11, 64-bit. No Python needed. The program is not code-signed yet, so Windows SmartScreen may say "unknown publisher": *More info → Run anyway*.

## What it does

- **18 topics in 3 stages** — foundations (cases, agreement, prepositions, conjugation, tenses, negation, basic work language) → B1 to B2 (*vajag* and *jā-*, modal verbs, conditional, *lai*, complex sentences, relative pronouns, numerals) → B2 to C1 (participles, passive, definite adjectives, style, integrated practice).
- **A textbook before every topic** — the rule, tables, examples with translation, typical mistakes and a step-by-step algorithm.
- **Hundreds of exercise variants** in most topics: fixed tasks plus a generator built from the dictionary and the rules, so tasks do not repeat.
- **Every mistake is explained**: your answer, the correct answer, *why*, the rule, how to reason, and the whole correct sentence. Explanations are also shown after correct answers, so you cannot just guess.
- **Spaced repetition** of your mistakes, a mistake log, statistics per topic and per skill.
- **"My teacher"** — offline analysis of your error patterns (knowledge map, recurring mistakes, recommendations). It works without AI or any online service; nothing about your learning is sent anywhere.
- **Dictionary** with lemmas, meanings, word forms and examples; verbs are grouped by form (tenses, imperative, conditional, obligation, reported speech, participles). Add your own words, import CSV, export JSON.
- **Work situations and interview practice** for the e-commerce / office context.
- **Light and dark theme**, backup and restore of progress.
- **Works fully offline.** The optional online features (word analysis through the Tēzaurs morphology API, links to Tēzaurs and Letonika) are only used when you ask for them.

### Two editions of the hints

The program has one build and two teaching languages. For **native Russian speakers** the textbook also shows comparisons with Russian and "typical mistakes of Russian speakers"; in the English edition these blocks are hidden by default and can be switched on or off in *Settings* regardless of the interface language. Other native-language packs can be added later.

## For developers

```bash
pip install -r requirements.txt        # PySide6
python app.py                          # run from source
QT_QPA_PLATFORM=offscreen python -m unittest discover -s . -p "test_*.py"   # tests
```

- UI strings use the Russian text as the key (`from i18n import tr as _`), the English catalogue is `locales/en.py`; text with variables uses `L(ru, en)`; the textbooks are `theory_ru.py` / `theory_en.py`. Exercises and the database stay canonical (Russian rule keys, Latvian text), only what is *shown* is translated. Details: `i18n.py`.
- Regression guard for the Russian edition: golden files in `tests_data/`.
- Releases are built by GitHub Actions (`.github/workflows/release.yml`): tests → PyInstaller → self-check of the built exe → Inno Setup → portable zip. Local builds without GitHub: `packaging/Build_Portable_Exe.bat`, `packaging/Build_Installer.bat`. See `PUBLISHING_RU.md`.
- Python 3.13, PySide6, SQLite.

## Status and credits

Version 2.7.2. Latvian examples and English/Russian wording have not been reviewed by a native Latvian or English speaker yet; corrections are welcome (open an issue).
Tēzaurs and Letonika are independent services; this project is not affiliated with them.

### Sources and licences
Word forms of the extended dictionary are generated with the Tēzaurs morphology (LUMII AiLab, CC BY-SA 4.0) and cross-checked against the Latvian UD treebank LVTB (CC BY-SA 4.0), which also supplies 64 example sentences. Details, attribution and what was changed: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) and Settings → «Источники и лицензии».
**Licence:** program code — MIT (`LICENSE`); texts and data — CC BY-SA 4.0 (`LICENSE-CONTENT.md`). Free to use, change and share with attribution. © 2026 Iļja Gerasimovs.

---

## По-русски

**Офлайн-тренажёр латышского для Windows, который объясняет ошибку, а не просто пишет «неверно».**
Сделан для взрослых, которые уже говорят по-латышски (примерно A2 → C1) и хотят пользоваться языком на работе: интернет-магазин, сайты, таблицы, письма, собеседования.

**Скачать:** [Releases](../../releases/latest). Портативная версия `LatviesuTrenins-portable-….zip`: распаковал куда угодно (хоть на флешку), запустил `LatviesuTrenins.exe`, прогресс лежит в папке `data` рядом. Или установщик `LatviesuTrenins-Setup-….exe`. Windows 10/11 x64, Python не нужен. Программа пока без цифровой подписи: если SmartScreen предупреждает, нажми «Подробнее → Выполнить в любом случае».

**Что внутри:** 18 тем в 3 этапа; учебник перед каждой темой; упражнения (в большинстве тем сотни вариантов) и генератор заданий; после ошибки: твой ответ, правильный ответ, почему, правило, как рассуждать и фраза целиком; интервальное повторение ошибок; офлайн-модуль «Мой учитель» (без ИИ и интернета); словарь с формами слов; рабочие ситуации и собеседования; светлая и тёмная тема; резервная копия прогресса.

**Язык:** интерфейс и учебник на русском или английском, переключается в Настройках. Подсказки для русскоговорящих («типичные ошибки», сравнения с русским) включаются отдельной галочкой: в русской версии они включены по умолчанию, в английской выключены.
