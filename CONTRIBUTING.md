# Contributing

Thank you for helping. The most useful contribution is a **correction of the Latvian text**: nobody who speaks Latvian natively has reviewed it yet.

## Language corrections
Open an issue with the *Language correction* template, or send a pull request that changes the text directly.
Texts live in `content.py` (topics and exercises), `theory_ru.py` / `theory_en.py` (textbooks), `generators.py` and `semantics.py` (generated tasks), `data_lvtb.py` (real sentences, do not change the wording), `locales/` (English wording). Content is under CC BY-SA 4.0 (see `LICENSE-CONTENT.md`); by sending a change you agree to that licence.

## Code
```bash
pip install -r requirements.txt
QT_QPA_PLATFORM=offscreen python -m unittest discover -s . -p "test_*.py"
```
- All tests must pass; the Russian golden files in `tests_data/` must stay unchanged unless you change the Russian text on purpose.
- UI strings: Russian text is the key (`_('...')`), the English translation goes into `locales/en.py`. Text with variables: `L(ru, en)`.
- Keep the program offline-first: no new network calls without a button the user presses, no telemetry, no AI keys.
- Code is under the MIT licence (`LICENSE`).
