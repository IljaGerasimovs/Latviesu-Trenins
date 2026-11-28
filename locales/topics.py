# -*- coding: utf-8 -*-
"""Topic titles for the interface: tid -> (Russian, English, show the Latvian title in brackets?).
The database and the textbook keep the Latvian titles (content.TOPICS); only the display is translated.
Topics 8 and 10 are Latvian words themselves, so their Latvian title is already the start of the name."""
TOPIC_NAMES = {
    1: ('Падежи существительных', 'Noun cases', True),
    2: ('Согласование существительных и прилагательных', 'Noun–adjective agreement', True),
    3: ('Предлоги и падежи', 'Prepositions and cases', True),
    4: ('Лица и спряжение глаголов', 'Persons and verb conjugation', True),
    5: ('Настоящее, прошедшее, будущее', 'Present, past, future', True),
    6: ('Отрицание', 'Negation', True),
    7: ('Базовый рабочий язык', 'Basic work language', True),
    8: ('Vajag и jā-: долженствование', 'Vajag and jā-: necessity', False),
    9: ('Мочь, хотеть, быть нужным + условное наклонение', 'Can, want, need + the conditional', True),
    10: ('Lai: цель, желание, приказ', 'Lai: purpose, wish, command', False),
    11: ('Сложные предложения', 'Complex sentences', True),
    12: ('Относительные местоимения', 'Relative pronouns', True),
    13: ('Числительные и согласование', 'Numerals and agreement', True),
    14: ('Причастия', 'Participles', True),
    15: ('Страдательный залог', 'Passive voice', True),
    16: ('Определённые и неопределённые формы', 'Definite and indefinite forms', True),
    17: ('Стиль и выбор слов', 'Style and word choice', True),
    18: ('Комплексная практика', 'Integrated practice', True),
}
