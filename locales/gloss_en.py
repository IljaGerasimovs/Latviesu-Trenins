# -*- coding: utf-8 -*-
"""English meanings of the built-in vocabulary (lemma -> gloss). The Russian meanings live in content.py / lexicon.py.
Words the user adds or imports keep whatever meaning they were saved with."""

GLOSS = {
    # nouns
    'klients': 'client', 'uzņēmums': 'company, enterprise', 'dokuments': 'document', 'piegādātājs': 'supplier', 'rēķins': 'invoice, bill',
    'informācija': 'information', 'uzdevums': 'task', 'darbinieks': 'employee', 'piegāde': 'delivery, supply', 'ziņa': 'message, news',
    'kļūda': 'mistake, error', 'fails': 'file', 'projekts': 'project', 'laiks': 'time', 'darbs': 'work', 'galds': 'table, desk',
    'datums': 'date', 'pasūtījums': 'order', 'piedāvājums': 'offer', 'apraksts': 'description', 'pārskats': 'report', 'e-pasts': 'email',
    'grafiks': 'schedule, chart', 'attēls': 'image', 'produkts': 'product', 'katalogs': 'catalogue', 'dators': 'computer', 'birojs': 'office',
    'veikals': 'shop', 'termiņš': 'deadline', 'vārds': 'name, word', 'vadītājs': 'manager', 'direktors': 'director', 'kolēģis': 'colleague',
    'noliktava': 'warehouse', 'programma': 'program', 'tabula': 'table', 'mājaslapa': 'website', 'saruna': 'conversation', 'problēma': 'problem',
    'garantija': 'warranty, guarantee', 'cena': 'price', 'prece': 'goods, item', 'sapulce': 'meeting', 'atbilde': 'answer, reply',
    'vakance': 'vacancy', 'vēstule': 'letter', 'atlaide': 'discount', 'adrese': 'address', 'pārbaude': 'check', 'tēvs': 'father', 'dēls': 'son',
    'draugs': 'friend', 'skolotājs': 'teacher', 'students': 'student', 'ārsts': 'doctor', 'pircējs': 'buyer, customer', 'pārdevējs': 'seller',
    'gads': 'year', 'krēsls': 'chair', 'telefons': 'phone', 'maksājums': 'payment', 'līgums': 'contract', 'saraksts': 'list', 'māsa': 'sister',
    'meita': 'daughter', 'māja': 'house', 'istaba': 'room', 'iela': 'street', 'diena': 'day', 'nedēļa': 'week', 'nauda': 'money',
    'vieta': 'place', 'pilsēta': 'city', 'grāmata': 'book', 'māte': 'mother', 'draudzene': 'friend (female)',
    # adjectives
    'jauns': 'new', 'labs': 'good', 'svarīgs': 'important', 'papildu': 'additional', 'konkrēts': 'specific', 'liels': 'big, large',
    'precīzs': 'precise, exact', 'kvalitatīvs': 'high-quality', 'pieejams': 'available', 'nepieciešams': 'necessary', 'vajadzīgs': 'needed',
    'skaidrs': 'clear', 'pareizs': 'correct',
    # verbs
    'strādāt': 'to work', 'nosūtīt': 'to send', 'pārbaudīt': 'to check', 'rakstīt': 'to write', 'runāt': 'to speak', 'gaidīt': 'to wait',
    'vadīt': 'to lead, to manage', 'atrast': 'to find', 'saglabāt': 'to save', 'apstrādāt': 'to process', 'domāt': 'to think', 'maksāt': 'to pay',
    'sagatavot': 'to prepare', 'izveidot': 'to create', 'atjaunot': 'to update', 'labot': 'to correct, to fix', 'izlabot': 'to correct, to fix (completely)',
    'pievienot': 'to add', 'plānot': 'to plan', 'veidot': 'to create, to form', 'dzīvot': 'to live', 'meklēt': 'to look for', 'rediģēt': 'to edit',
    'analizēt': 'to analyse', 'organizēt': 'to organise', 'lasīt': 'to read', 'aizpildīt': 'to fill in', 'ievadīt': 'to enter', 'zvanīt': 'to call',
    'piezvanīt': 'to call (once)', 'atsūtīt': 'to send over', 'palīdzēt': 'to help', 'atbildēt': 'to answer', 'redzēt': 'to see', 'dzirdēt': 'to hear',
    'gribēt': 'to want', 'varēt': 'can, to be able', 'būt': 'to be', 'iet': 'to go', 'zināt': 'to know', 'pirkt': 'to buy',
}

from vocab_x import GLOSS_X  # noqa: E402  (extended dictionary, v2.7.2)
for _k, _v in GLOSS_X.items(): GLOSS.setdefault(_k, _v)
