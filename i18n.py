# -*- coding: utf-8 -*-
"""Interface and teaching language: Russian (source language) and English.

Three layers, each with its own mechanism:

1. Interface strings (buttons, labels, messages): gettext-style. The Russian text stays in the code and is the key:
       from i18n import tr as _
       QPushButton(_('Проверить'))
   In Russian mode `tr` returns the input unchanged, so the refactor cannot change the Russian interface.
   The English catalogue is locales/en.py; a test fails if a wrapped string has no translation.

2. Text with variables (explanations "why is it so", card headings, teacher advice): written as a pair
       L('Падеж: {x}', 'Case: {x}')
   next to each other in the code, so both versions are edited together and cannot drift apart.

3. Long teaching text (textbook): one module per language, theory_ru.py / theory_en.py.

Internally, exercises and the database stay canonical (Russian rule keys, Latvian text): only what the
learner SEES is translated, so the same save file works in both languages.

Native-language hints (`l1()`): comparisons with Russian and "typical mistakes of Russian speakers" are shown to
people whose native language is Russian. The default follows the interface language (ru -> on, en -> off) and the
learner can change it in Settings; other native languages can be added later next to 'ru'.
"""
from __future__ import annotations
import re

LANG = 'ru'
SUPPORTED = ('ru', 'en')
NAMES = {'ru': 'Русский', 'en': 'English'}

_CATALOGUES: dict[str, dict[str, str]] = {}
MISSING: set[str] = set()          # texts asked for but not translated (used by tests)
_L1_OVERRIDE: bool | None = None   # None = follow the interface language


def set_lang(code: str) -> str:
    """Switch the interface language. Unknown codes fall back to Russian."""
    global LANG
    LANG = code if code in SUPPORTED else 'ru'
    return LANG


def lang() -> str:
    return LANG


def set_l1(value) -> None:
    """True / False = explicit choice of the learner; None / '' = automatic."""
    global _L1_OVERRIDE
    _L1_OVERRIDE = None if value in (None, '') else (value in (True, '1', 1))


def l1() -> bool:
    """Show hints for native Russian speakers (comparisons with Russian, typical mistakes of Russian speakers)?"""
    return (LANG == 'ru') if _L1_OVERRIDE is None else _L1_OVERRIDE


def catalogue(code: str | None = None) -> dict[str, str]:
    code = code or LANG
    if code not in _CATALOGUES:
        if code == 'ru':
            _CATALOGUES[code] = {}
        else:
            try:
                mod = __import__(f'locales.{code}', fromlist=['MESSAGES'])
                _CATALOGUES[code] = dict(getattr(mod, 'MESSAGES', {}))
            except ImportError:
                _CATALOGUES[code] = {}
    return _CATALOGUES[code]


def tr(text: str) -> str:
    """Translate one piece of interface text into the current language."""
    if LANG == 'ru' or not text:
        return text
    cat = catalogue()
    hit = cat.get(text)
    if hit is not None:
        return hit
    if text.strip():
        MISSING.add(text)
    return text


def L(ru: str, en: str) -> str:
    """Pick the variant for the current language (both variants sit next to each other in the code)."""
    return en if LANG == 'en' else ru


def has(text: str, code: str | None = None) -> bool:
    return text in catalogue(code)


def reset_missing() -> None:
    MISSING.clear()


# ---------- vocabulary meanings ----------
def gloss(lemma: str, ru: str = '') -> str:
    """Meaning of a word in the current language. The built-in vocabulary has English glosses;
    words added by the user keep the meaning they were saved with."""
    if LANG != 'en':
        return ru
    try:
        from locales.gloss_en import GLOSS
    except ImportError:
        return ru
    return GLOSS.get(lemma) or ru


# ---------- translation hints inside exercise questions ----------
# Exercises are stored with a short Russian hint in brackets ("Es runāju ___ klientu. (с)"): the stored text stays
# as it is (explanations read it); English users see the English hint.
HINTS_EN = {'без': 'without', 'в': 'to, into', 'до': 'until, before', 'на': 'on', 'о': 'about', 'от': 'from', 'после': 'after',
            'с': 'with', 'у, за': 'at, by'}
_CYR = re.compile('[А-Яа-яЁё]')
_HINT = re.compile(r'\(([^()]*)\)')


def localize_question(question: str) -> str:
    if LANG != 'en' or not question or not _CYR.search(question):
        return question
    return _HINT.sub(lambda m: f'({HINTS_EN.get(m.group(1).strip(), m.group(1))})' if _CYR.search(m.group(1)) else m.group(0), question)


# ---------- stored exercise fields in "Latvian terms" mode ----------
# Rule keys and hints stored with the exercises contain a few Russian labels. In Latvian-terms mode (and in English)
# they are shown with Latvian words instead, so no Russian shows up in an English interface.
_LV_TERMS = [('ед. ч. = форма акузатива', 'vsk. = akuzatīva forma'), ('настоящее', 'tagadne'), ('прошедшее', 'pagātne'), ('будущее', 'nākotne'),
             ('куда', 'kurp'), ('где', 'kur')]


def latvianize(text):
    text = str(text or '')
    if LANG != 'en' or not _CYR.search(text):
        return text
    for ru, lv in _LV_TERMS:
        text = text.replace(ru, lv)
    return text


# ---------- topic titles ----------
def _topic_entry(tid):
    try:
        from locales.topics import TOPIC_NAMES
        return TOPIC_NAMES.get(int(tid))
    except (ImportError, TypeError, ValueError):
        return None


def topic_name(tid, lv: str = '') -> str:
    """Title of a topic in the interface language ("Падежи существительных"); falls back to the Latvian title."""
    e = _topic_entry(tid)
    return (e[1] if LANG == 'en' else e[0]) if e else lv


def topic_lv(tid, lv: str = '') -> str:
    """The Latvian title to show next to the local one, or '' when the local title already contains it."""
    e = _topic_entry(tid)
    return lv if (e and e[2]) else ''


def topic_label(tid, lv: str = '') -> str:
    """One-line title: "Падежи существительных (Lietvārdu locījumi)"."""
    name, extra = topic_name(tid, lv), topic_lv(tid, lv)
    return f'{name} ({extra})' if extra and extra != name else name
