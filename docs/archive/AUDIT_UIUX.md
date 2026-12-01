# Audit — Latviešu treniņš 2.1

## Static/logic verification
- Python syntax: PASS (`python -m compileall -q .`).
- Letonika parser regression tests: PASS (2 tests).
- Starter content validation: PASS (18 topics, 48 seeded exercises).
- Generator smoke test: PASS (900 generated exercises across supported generator topics).
- SQLite smoke test: PASS (seed, inflected-form search, SRS, backup round-trip).
- Undefined `App` method reference: none after review; `Worker.fn` is an instance attribute, not a missing method.

## UI/UX fixes made
- Initial window now adapts to the available screen instead of forcing 1450×920.
- Main widgets no longer force white/black colors, so Windows light/dark palette is respected better.
- Navigation items have larger click targets and selected-state styling.
- Dictionary/form search can be submitted with Enter.
- Error journal uses stretch columns for long questions/explanations and wrapped text.
- Links inside dictionary and morphology panels open in the default browser.
- Topic grades show `—` before the first attempt instead of a misleading E.
- Home stats distinguish “карточки ошибок” from “к повторению сейчас”.
- Online requests are prevented from stacking; worker lifetime is cleaned up after completion.
- AI result text is HTML-escaped before insertion into rich-text panels.
- Morphology analysis is presented as a readable table when possible, with raw JSON available as fallback.

## Known environment limitation
The current build environment does not have PySide6 and has no outbound package-install network, so the actual Qt window cannot be launched here. The Windows portable builder was checked statically; Python 3.13.16 embedded and PySide6 6.11.2 are real Windows-compatible releases.

## External verification
Letonika’s current `runāt` and `noteikumus` pages expose the exact indicative, imperative, reported, conditional, necessity, noun-case and diminutive tables expected by the parser. Tēzaurs/AiLab’s current morphology service documents `/analyze_lvs` and `/inflect_general_lvs` for analysis and inflection.

## Final verification
Last control run: PASS — `python -m compileall -q .`, `python -m unittest discover -v`, content validation, generator smoke test and SQLite smoke test. No undefined `App` method calls remain.
