# -*- coding: utf-8 -*-
"""Semantic classes (English names) and typed-slot sentence frames - the guard against nonsense generated sentences.

Every noun has a semantic class (PERSON, BUILDING, VEHICLE, ...). A frame says which classes may fill its blank, so
"Es braucu ar ___" can only receive a VEHICLE and never "ar gaļu". Classes of the extended dictionary come from vocab_x.TAGS_X
(curated in tools/vocab_src.tsv); classes of the original nouns are listed here. Per-frame `only` / `exclude` lists remove the rare
class members that do not fit a particular sentence. All sentences produced by frames were read through by the author; they have NOT been reviewed by a native speaker."""
import content, lexicon  # noqa: F401
from vocab_x import TAGS_X

CORE_CLASS = {}
for _c, _l in {
    'PERSON': 'klients piegādātājs darbinieks vadītājs direktors kolēģis draugs skolotājs students ārsts pircējs pārdevējs',
    'FAMILY': 'tēvs dēls māsa meita māte draudzene',
    'ORGANIZATION': 'uzņēmums',
    'BUILDING': 'birojs veikals noliktava māja istaba',
    'PLACE': 'iela pilsēta vieta',
    'EVENT': 'sapulce saruna pārbaude',
    'DEVICE': 'dators telefons',
}.items():
    for _w in _l.split(): CORE_CLASS[_w] = _c

def cls(lemma):
    """Semantic class of a noun ('' if unknown)."""
    return CORE_CLASS.get(lemma) or TAGS_X.get(lemma, {}).get('cls', '')

def members(classes, only=None, exclude=()):
    """Nouns of the given classes (in dictionary order) that have the full singular paradigm; `only` replaces the class lookup by an explicit list."""
    if only is not None: return [w for w in only if w in content.NOUNS]
    return [w for w in content.NOUNS if cls(w) in classes and w not in exclude]

WEEKDAYS = ['pirmdiena', 'otrdiena', 'trešdiena', 'ceturtdiena', 'piektdiena', 'sestdiena', 'svētdiena']
MONTHS = ['janvāris', 'februāris', 'marts', 'aprīlis', 'maijs', 'jūnijs', 'jūlijs', 'augusts', 'septembris', 'oktobris', 'novembris', 'decembris']
_NOT_TO_GO = ('valsts', 'stāvs', 'ceļš', 'gals', 'ražotājs', 'pagrabs', 'vieta', 'tilts', 'kolektīvs', 'komanda')
_NOT_AFTER = ('filma', 'akcija', 'karš', 'krīze', 'nelaime', 'sankcija', 'avārija')

# (preposition, case, template, member words, rule shown to the learner, plural?)
FRAMES = [
    ('ar', 'acc', 'Es runāju ar ___ ({l}).', members(['PERSON', 'FAMILY']), 'ar + instrumentālis (ед. ч. = форма акузатива)', False),
    ('ar', 'dat', 'Es runāju ar ___ ({l}, daudzskaitlis).', members(['PERSON']), 'ar + daudzskaitļa datīva forma', True),
    ('ar', 'acc', 'Es sazinājos ar ___ ({l}).', members(['PERSON', 'ORGANIZATION']), 'ar + instrumentālis (ед. ч. = форма акузатива)', False),
    ('ar', 'acc', 'Es braucu ar ___ ({l}).', members(['VEHICLE']), 'ar + instrumentālis: «на чём» (ед. ч. = форма акузатива)', False),
    ('ar', 'acc', 'Es strādāju ar ___ ({l}).', members(['DEVICE', 'MATERIAL'], exclude=('lifts',)), 'ar + instrumentālis: «с чем» (ед. ч. = форма акузатива)', False),
    ('ar', 'acc', 'Es dzeru kafiju ar ___ ({l}).', members(0, only=['piens', 'cukurs']), 'ar + instrumentālis (ед. ч. = форма акузатива)', False),
    ('uz', 'acc', 'Es eju uz ___ ({l}).', members(['BUILDING', 'PLACE', 'ORGANIZATION'], exclude=_NOT_TO_GO) + ['sapulce', 'intervija'], 'uz «куда» + akuzatīvs', False),
    ('pie', 'gen', 'Es esmu pie ___ ({l}).', members(['BUILDING', 'PLACE', 'PERSON'], exclude=('valsts', 'stāvs', 'gals', 'vieta')), 'pie + ģenitīvs', False),
    ('no', 'gen', 'Es saņēmu ziņu no ___ ({l}).', members(['PERSON', 'FAMILY', 'ORGANIZATION']), 'no + ģenitīvs', False),
    ('no', 'gen', 'Es atgriezos no ___ ({l}).', members(['BUILDING', 'PLACE', 'ORGANIZATION'], exclude=_NOT_TO_GO), 'no + ģenitīvs', False),
    ('bez', 'gen', 'Es nevaru strādāt bez ___ ({l}).', members(['DEVICE', 'SOFTWARE'], exclude=('lifts', 'ventilators', 'poga', 'izvēlne', 'atjauninājums', 'iestatījums')), 'bez + ģenitīvs', False),
    ('bez', 'gen', 'Es dzeru kafiju bez ___ ({l}).', members(0, only=['piens', 'cukurs']), 'bez + ģenitīvs', False),
    ('bez', 'gen', 'Zupa ir bez ___ ({l}).', members(0, only=['gaļa', 'sāls', 'kartupelis', 'zivs', 'siers']), 'bez + ģenitīvs', False),
    ('bez', 'gen', 'Mēs sākam sapulci bez ___ ({l}).', members(['PERSON']), 'bez + ģenitīvs', False),
    ('pēc', 'gen', 'Es piezvanīšu pēc ___ ({l}).', members(['EVENT'], exclude=_NOT_AFTER) + WEEKDAYS[:5], 'pēc + ģenitīvs', False),
    ('pirms', 'gen', 'Es atbildēšu pirms ___ ({l}).', members(['EVENT'], exclude=_NOT_AFTER) + WEEKDAYS[:5], 'pirms + ģenitīvs', False),
    ('kopš', 'gen', 'Es šeit strādāju kopš ___ ({l}).', WEEKDAYS[:5] + MONTHS, 'kopš + ģenitīvs', False),
    ('dēļ', 'gen', 'Pasākums tika atcelts ___ dēļ. ({l})', members(0, only=['slimība', 'kļūda', 'problēma', 'bojājums', 'defekts', 'lietus', 'vējš', 'sniegs', 'remonts']), 'dēļ + ģenitīvs (prievārds stāv PĒC vārda: «из-за»)', False),
    ('par', 'acc', 'Mēs runājām par ___ ({l}).', members(['ABSTRACT', 'MONEY', 'PROCESS', 'MESSAGE', 'EVENT', 'DOCUMENT'], exclude=('filma', 'akcija')), 'par + akuzatīvs', False),
]
