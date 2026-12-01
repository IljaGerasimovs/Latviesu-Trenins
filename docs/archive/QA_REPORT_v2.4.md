# QA report - v2.4.2

Method: the 2.3.0 package was unpacked, run and audited. Unlike the earlier QA (Qt stubs only) this audit ran the app under real PySide6 (offscreen).

| Check | Result |
|---|---|
| 2.3.0: answer any exercise in the real GUI | **crash** (`UnboundLocalError`) - fixed |
| 2.4.0: GUI smoke (all 18 topics x 25 answers, all 12 screens) | PASS, 0 uncaught exceptions |
| 2.4.0: `unittest discover` | 42 / 42 PASS |
| 2.4.0: `qa_full.py` | 45,153 PASS / 0 FAIL |
| Latvian paradigms (50 nouns / 28 verbs / 13 adjectives) | helpers reproduce the original hand-written tables; known irregular forms asserted |
| Generator oracles (person/tense/case/numeral/passive/definite) | PASS, independent of generator code |
| Variety floor per topic (3000 draws) | PASS (topic 1: ~800 distinct questions; min. topic 17: 14 curated items) |
| DB migration from a 2.3.0 database | PASS |
| Backup never contains the API key; import never overwrites it | PASS |

Limits: Windows desktop was not available; the portable builder (PowerShell) was only checked statically. Latvian examples were checked by paradigm and by rule, not by a native speaker - report any odd sentence and it will be fixed.

## Correction to the 2.4.0 report
The 2.4.0 report said all screens were visited with 0 exceptions. That did not cover the AI-result rendering path, which crashed (`show_ai_result`, NameError). 2.4.1 adds tests for every HTML-rendering path and an AST check for import shadowing; both were confirmed to fail on the 2.4.0 code. 49 tests pass under real PySide6 (offscreen). Not verified: Windows DPAPI call and the PowerShell portable builder.

## 2.4.2
Second independent review (ChatGPT) confirmed 2.4.1 fixes; remaining points addressed: DPAPI fail-closed, show_ai_mistake test, README consistency. Test count 53 (real PySide6 offscreen). Naturalness of generated Latvian still needs a native speaker.
