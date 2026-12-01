# -*- coding: utf-8 -*-
"""Карточка слова: понятные таблицы в стиле Letonika/e-pupa (падежи × число, лица × времена, наклонения)."""
import html as _h
from content import NOUNS, ADJ, VERBS
import lexicon as L
from i18n import L as pick, lang, gloss

E = _h.escape
CASE_ROWS = [('Nominatīvs', 'Именительный', 'kas?', 'кто? что?'), ('Ģenitīvs', 'Родительный', 'kā?', 'чей? кого?'), ('Datīvs', 'Дательный', 'kam?', 'кому?'),
             ('Akuzatīvs', 'Винительный', 'ko?', 'кого? что?'), ('Instrumentālis', 'Творительный (с предлогом ar)', 'ar ko?', 'с кем? с чем?'),
             ('Lokatīvs', 'Местный', 'kur? kurā?', 'где? в чём?'), ('Vokatīvs', 'Звательный', '—', 'обращение')]
PERSONS = [('es', 'я'), ('tu', 'ты'), ('viņš, viņa', 'он, она'), ('mēs', 'мы'), ('jūs', 'вы'), ('viņi, viņas', 'они')]
CASE_ROWS_EN = [('Nominatīvs', 'Nominative', 'kas?', 'who? what?'), ('Ģenitīvs', 'Genitive', 'kā?', 'whose? of whom?'), ('Datīvs', 'Dative', 'kam?', 'to whom?'),
                ('Akuzatīvs', 'Accusative', 'ko?', 'whom? what?'), ('Instrumentālis', 'Instrumental (with the preposition ar)', 'ar ko?', 'with whom? with what?'),
                ('Lokatīvs', 'Locative', 'kur? kurā?', 'where? in what?'), ('Vokatīvs', 'Vocative', '—', 'addressing')]
PERSONS_EN = [('es', 'I'), ('tu', 'you'), ('viņš, viņa', 'he, she'), ('mēs', 'we'), ('jūs', 'you (pl. / formal)'), ('viņi, viņas', 'they')]
def case_rows(): return CASE_ROWS_EN if lang() == 'en' else CASE_ROWS
def persons(): return PERSONS_EN if lang() == 'en' else PERSONS
NEED = ['Man', 'Tev', 'Viņam, viņai', 'Mums', 'Jums', 'Viņiem, viņām']
NO_IMP = {'varēt', 'gribēt', 'zināt'}
NO_DEB = {'varēt', 'gribēt', 'zināt', 'redzēt', 'dzirdēt', 'būt'}

def table(head, rows, widths=None):
    h = ''.join(f'<th align="left">{c}</th>' for c in head)
    r = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in rows)
    return f'<table border="1" cellspacing="0" cellpadding="6" width="100%"><tr>{h}</tr>{r}</table>'

def noun_html(lemma):
    ru, g, sg, pl = NOUNS[lemma]
    forms = {c[0]: (sg[i], pl[i]) for i, c in enumerate([x for x in CASE_ROWS if x[0] != 'Instrumentālis'][:5] + [CASE_ROWS[6]])}
    # NOUNS order: nom, gen, dat, acc, loc, voc
    order = ['Nominatīvs', 'Ģenitīvs', 'Datīvs', 'Akuzatīvs', 'Lokatīvs', 'Vokatīvs']
    forms = {o: (sg[i], pl[i]) for i, o in enumerate(order)}
    forms['Instrumentālis'] = ('ar ' + sg[3], ('ar ' + pl[2]) if pl[2] else '')
    rows = [[f'<b>{lv}</b> — {ru_}<br><small>{q} · {qr}</small>', forms[lv][0], forms[lv][1]] for lv, ru_, q, qr in case_rows()]
    return (pick('<h3>Склонение (lietvārda locīšana)</h3>', '<h3>Declension (lietvārda locīšana)</h3>')
            + table(pick(['Падеж (locījums)', 'Единственное (vienskaitlis)', 'Множественное (daudzskaitlis)'], ['Case (locījums)', 'Singular (vienskaitlis)', 'Plural (daudzskaitlis)']), rows)
            + pick('<p><small>Творительный в латышском — это форма с предлогом <b>ar</b>: в ед. ч. она совпадает с винительным, во мн. ч. — с дательным.</small></p>',
                   '<p><small>The instrumental in Latvian is a form with the preposition <b>ar</b>: in the singular it is the same as the accusative, in the plural the same as the dative.</small></p>'))

def adj_html(lemma):
    a = ADJ[lemma]
    if 'f' not in a: return ''
    names = ['Nominatīvs', 'Ģenitīvs', 'Datīvs', 'Akuzatīvs', 'Lokatīvs']
    def block(title, m, f, mp, fp):
        rows = [[names[i], m[i], f[i], mp[i], fp[i]] for i in range(5)]
        return f'<h3>{title}</h3>' + table(pick(['Падеж', 'муж. ед.', 'жен. ед.', 'муж. мн.', 'жен. мн.'], ['Case', 'masc. sg.', 'fem. sg.', 'masc. pl.', 'fem. pl.']), rows)
    return (block(pick('Неопределённая форма (nenoteiktā galotne)', 'Indefinite form (nenoteiktā galotne)'), a['m'], a['f'], a['p'], a['fp'])
            + block(pick('Определённая форма (noteiktā galotne) — «тот самый»', 'Definite form (noteiktā galotne) — “that very one”'), a['dm'], a['df'], a['dp'], a['dfp']))

def verb_paradigm(inf, v):
    """Возвращает список (заголовок, head, rows). Правила проверены тестами."""
    P, Pa, F = v['present'], v['past'], v['future']
    out = [(pick('Nenoteiksme — инфинитив', 'Nenoteiksme — infinitive'), pick(['Форма', 'Отрицательная'], ['Form', 'Negative']), [[inf, 'ne' + inf]]),
           (pick('Īstenības izteiksme — изъявительное', 'Īstenības izteiksme — indicative'),
            pick(['Лицо', 'Tagadne — настоящее', 'Pagātne — прошедшее', 'Nākotne — будущее'], ['Person', 'Tagadne — present', 'Pagātne — past', 'Nākotne — future']),
            [[f'<b>{p[0]}</b> ({p[1]})', P[i], Pa[i], F[i]] for i, p in enumerate(persons())])]
    if inf not in NO_IMP:
        out.append((pick('Pavēles izteiksme — повелительное', 'Pavēles izteiksme — imperative'), pick(['Лицо', 'Единственное', 'Множественное'], ['Person', 'Singular', 'Plural']),
                    [['1. persona', '—', F[3]], ['2. persona', P[1], P[4][:-2] + 'iet'], ['3. persona', 'lai ' + P[2], 'lai ' + P[5]]]))
    out.append((pick('Vēlējuma izteiksme — условное (одинаково для всех лиц)', 'Vēlējuma izteiksme — conditional (the same for all persons)'), pick(['Лицо', 'Forma'], ['Person', 'Forma']), [[f'<b>{p[0]}</b>', inf + 'u'] for p in persons()]))
    if inf not in NO_DEB:
        out.append((pick('Vajadzības izteiksme — долженствование (jā-)', 'Vajadzības izteiksme — obligation (jā-)'), pick(['Кому', 'Tagadne', 'Pagātne', 'Nākotne'], ['Who', 'Tagadne', 'Pagātne', 'Nākotne']),
                    [[n, 'jā' + P[2], 'bija jā' + P[2], 'būs jā' + P[2]] for n in NEED]))
    rep = [['Tagadne', P[3][:-2] + 'ot'], ['Nākotne', inf[:-1] + 'šot']]
    if Pa[0].endswith('ju'): rep.insert(1, ['Pagātne', 'esot ' + Pa[0][:-1] + 'is'])
    out.append((pick('Atstāstījuma izteiksme — пересказ (чужая речь)', 'Atstāstījuma izteiksme — reported speech (other people’s words)'), pick(['Время', 'Forma'], ['Tense', 'Forma']), rep))
    part = []
    if Pa[0].endswith('ju'): part.append([pick('Pagātnes darāmais (действ. прош.)', 'Pagātnes darāmais (active past)'), Pa[0][:-1] + 'is / ' + Pa[0][:-1] + 'usi'])
    part.append([pick('Tagadnes darāmais (действ. наст.)', 'Tagadnes darāmais (active present)'), P[3][:-2] + 'ošs'])
    if inf in L.PARTICIPLES: part.append([pick('Pagātnes ciešamais (страд. прош.)', 'Pagātnes ciešamais (passive past)'), f'{L.PARTICIPLES[inf][0]} / {L.PARTICIPLES[inf][1]}'])
    part.append([pick('Divdabis -ot (одновременное действие)', 'Divdabis -ot (simultaneous action)'), P[3][:-2] + 'ot'])
    out.append((pick('Divdabji — причастия', 'Divdabji — participles'), pick(['Тип', 'Forma'], ['Type', 'Forma']), part))
    return out

# ---------- глагол: группы (вкладки) ----------
VERB_GROUPS = [('main', 'Главное'), ('indic', 'Времена'), ('imp', 'Повелительное'), ('cond', 'Условное'), ('deb', 'Долженствование'), ('rep', 'Пересказ'), ('part', 'Причастия')]
GROUP_OF = {'Nenoteiksme': 'main', 'Īstenības': 'indic', 'Pavēles': 'imp', 'Vēlējuma': 'cond', 'Vajadzības': 'deb', 'Atstāstījuma': 'rep', 'Divdabji': 'part'}
GROUP_TITLE = {'indic': 'Īstenības izteiksme — изъявительное наклонение', 'imp': 'Pavēles izteiksme — повелительное наклонение', 'cond': 'Vēlējuma izteiksme — условное наклонение',
               'deb': 'Vajadzības izteiksme — долженствование', 'rep': 'Atstāstījuma izteiksme — пересказ (чужая речь)', 'part': 'Divdabji — причастия'}
GROUP_INFO = {
    'indic': 'Обычные факты: что делает, делал, будет делать. Форма зависит от лица (кто?) и времени (когда?).',
    'imp': 'Просьба, приказ, совет. Для «ты» — форма без окончания лица, для «вы» — окончание -iet; для третьего лица — lai + форма 3-го лица; «давайте» — форма на -sim.',
    'cond': 'Мягкая просьба, совет, желание: «хотел бы», «мог бы». Образуется так: инфинитив + -u. Форма одна для всех лиц и чисел.',
    'deb': 'Выражает «нужно, надо». Образуется: jā- + форма 3-го лица настоящего времени. Тот, кому нужно, — в дательном падеже (man, tev, viņam…), предмет — в именительном. Для прошлого — bija jā-, для будущего — būs jā-.',
    'rep': 'Передаёт чужие слова, слухи, непроверенную информацию: «говорят, что он работает». Форма на -ot; для прошедшего времени — esot + причастие.',
    'part': 'Причастия нужны для сложных форм, страдательного залога и оборотов: pārbaudīts dokuments, dokuments tiek pārbaudīts, Pārbaudot dokumentu, es pamanīju kļūdu.',
}
NOT_USED = '<p>У этого глагола такая форма не употребляется (или употребляется крайне редко), поэтому таблицы здесь нет.</p>'
VERB_GROUPS_EN = [('main', 'Main'), ('indic', 'Tenses'), ('imp', 'Imperative'), ('cond', 'Conditional'), ('deb', 'Obligation'), ('rep', 'Reported speech'), ('part', 'Participles')]
GROUP_TITLE_EN = {'indic': 'Īstenības izteiksme — indicative', 'imp': 'Pavēles izteiksme — imperative', 'cond': 'Vēlējuma izteiksme — conditional',
                  'deb': 'Vajadzības izteiksme — obligation', 'rep': 'Atstāstījuma izteiksme — reported speech (other people’s words)', 'part': 'Divdabji — participles'}
GROUP_INFO_EN = {
    'indic': 'Ordinary facts: what someone does, did, will do. The form depends on the person (who?) and the tense (when?).',
    'imp': 'A request, an order, advice. For “you” (singular) — the form without a person ending, for “you” (plural / formal) — the ending -iet; for the third person — lai + the 3rd person form; “let’s” — the form in -sim.',
    'cond': 'A soft request, advice, a wish: “would like to”, “could”. Formed like this: infinitive + -u. One form for all persons and numbers.',
    'deb': 'Expresses “need to, must”. Formed like this: jā- + the 3rd person of the present tense. The person who needs to do it is in the dative (man, tev, viņam…), the object is in the nominative. For the past — bija jā-, for the future — būs jā-.',
    'rep': 'Passes on other people’s words, rumours, unverified information: “they say he works”. The form in -ot; for the past tense — esot + participle.',
    'part': 'Participles are needed for compound forms, the passive and phrases: pārbaudīts dokuments, dokuments tiek pārbaudīts, Pārbaudot dokumentu, es pamanīju kļūdu.',
}
NOT_USED_EN = '<p>This verb does not use this form (or uses it extremely rarely), so there is no table here.</p>'
def verb_group_names(): return VERB_GROUPS_EN if lang() == 'en' else VERB_GROUPS
def group_title(): return GROUP_TITLE_EN if lang() == 'en' else GROUP_TITLE
def group_info(): return GROUP_INFO_EN if lang() == 'en' else GROUP_INFO
def not_used(): return NOT_USED_EN if lang() == 'en' else NOT_USED

def _examples_html(examples):
    flag = pick('🇷🇺', '🇬🇧')
    return pick('<h3>Примеры</h3>', '<h3>Examples</h3>') + ''.join(f'<p>🇱🇻 <b>{E(x["lv"])}</b><br>{flag} <i>{E(x["ru"] or "")}</i></p>' for x in examples)


def verb_main_html(inf, v, examples=()):
    """Страница «Главное»: ключевые формы, по которым можно построить остальное."""
    P, Pa, F = v['present'], v['past'], v['future']
    rows = [[pick('Nenoteiksme — инфинитив', 'Nenoteiksme — infinitive'), f'<b>{inf}</b>'], [pick('Tagadne — настоящее, es', 'Tagadne — present, es'), P[0]], [pick('Tagadne — настоящее, viņš / viņa', 'Tagadne — present, viņš / viņa'), P[2]],
            [pick('Pagātne — прошедшее, viņš / viņa', 'Pagātne — past, viņš / viņa'), Pa[2]], [pick('Nākotne — будущее, viņš / viņa', 'Nākotne — future, viņš / viņa'), F[2]]]
    if inf not in NO_IMP: rows.append([pick('Pavēle — повелительное, tu / jūs', 'Pavēle — imperative, tu / jūs'), f'{P[1]}! / {P[4][:-2]}iet!'])
    rows.append([pick('Vēlējuma — условное', 'Vēlējuma — conditional'), inf + 'u'])
    if inf not in NO_DEB: rows.append([pick('Vajadzības — «нужно»', 'Vajadzības — “need to”'), 'jā' + P[2]])
    if inf in L.PARTICIPLES: rows.append([pick('Pagātnes ciešamais divdabis — страдательное причастие', 'Pagātnes ciešamais divdabis — passive participle'), f'{L.PARTICIPLES[inf][0]} / {L.PARTICIPLES[inf][1]}'])
    out = (pick('<h3>Ключевые формы</h3>', '<h3>Key forms</h3>') + table(pick(['Форма', 'Пример'], ['Form', 'Example']), rows)
           + pick('<p><small>Остальные формы смотри на вкладках выше: «Времена» — все лица, «Повелительное», «Условное», «Долженствование», «Пересказ», «Причастия».</small></p>',
                  '<p><small>See the other forms on the tabs above: “Tenses” — all persons, “Imperative”, “Conditional”, “Obligation”, “Reported speech”, “Participles”.</small></p>'))
    if examples: out += _examples_html(examples)
    return out

def group_page(key, inf, v):
    """HTML одной вкладки для локального глагола."""
    para = {GROUP_OF[t.split(' ')[0]]: (t, h, r) for t, h, r in verb_paradigm(inf, v)}
    if key not in para: return f'<h3>{group_title()[key]}</h3>' + not_used()
    t, h, r = para[key]
    return f'<h3>{t}</h3><p>{group_info()[key]}</p>' + table(h, r)

def verb_groups(inf, examples=()):
    """[(key, название вкладки, html)] — каждая группа форм отдельно, а не одна длинная простыня."""
    v = VERBS[inf]
    return [(k, name, verb_main_html(inf, v, examples) if k == 'main' else group_page(k, inf, v)) for k, name in verb_group_names()]

def verb_html(inf):
    """Все группы подряд (для проверок и экспорта). В окне программы показывается по вкладкам."""
    return ''.join(page for _, _, page in verb_groups(inf))

def generic_forms_html(forms):
    if not forms: return ''
    rows = [[E(str(f['form'])), E(str(f['number'] or '')), E(str(f['case_name'] or '')), E(str(f['tense'] or '')), E(str(f['person'] or ''))] for f in forms]
    return pick('<h3>Формы</h3>', '<h3>Forms</h3>') + table(pick(['Форма', 'Число', 'Падеж', 'Время', 'Лицо'], ['Form', 'Number', 'Case', 'Tense', 'Person']), rows)

def card_parts(row, forms=(), examples=()):
    """(head_html, groups | None, foot_html). Для глагола groups — вкладки; для остальных слов всё в head_html."""
    lemma = row['lemma']; meaning = gloss(lemma, str(row['ru'] or ''))
    if lemma in VERBS:      # одна компактная строка: на вкладках остаётся больше места под таблицу
        return (f'<h2>{E(lemma)} <small>— {E(meaning)} · {E(str(row["pos"] or ""))} · {pick("уровень", "level")} {E(str(row["level"] or ""))}</small></h2>', verb_groups(lemma, examples), '')
    head = f'<h2>{E(lemma)}</h2><p><b>{pick("Перевод:", "Meaning:")}</b> {E(meaning)} · <b>{E(str(row["pos"] or ""))}</b>'
    if row['gender']: head += f' · {E(str(row["gender"]))} dzimte'
    head += f' · {pick("уровень", "level")} {E(str(row["level"] or ""))}</p>'
    if lemma in NOUNS: head += noun_html(lemma)
    elif lemma in ADJ and adj_html(lemma): head += adj_html(lemma)
    else: head += generic_forms_html(forms)
    foot = _examples_html(examples) if examples else ''
    return head, None, foot

def card_html(row, forms=(), examples=()):
    head, groups, foot = card_parts(row, forms, examples)
    return head + (''.join(page for _, _, page in groups) if groups else '') + foot

# ---------- Letonika: разбор ответа по тем же вкладкам ----------
LETONIKA_GROUP = {'verb_infinitive': 'main', 'verb_indicative': 'indic', 'verb_imperative': 'imp', 'verb_conditional': 'cond', 'verb_necessity': 'deb', 'verb_reported': 'rep'}

def letonika_section_html(sec):
    kind = sec.get('kind'); rows = sec.get('rows', []); g = lambda r, k: E(str(r.get(k, '')))
    if kind in ('noun', 'noun_diminutive'): return table(['Locījums', 'Vienskaitlis', 'Daudzskaitlis'], [[g(r, 'case'), g(r, 'singular'), g(r, 'plural')] for r in rows])
    if kind == 'verb_infinitive': return f"<p><b>Nenoteiksme:</b> {E(str(sec.get('form', '')))}</p>"
    if kind == 'verb_indicative': return table(['Persona', 'Tagadne', 'Pagātne', 'Nākotne'], [[g(r, 'person'), g(r, 'present'), g(r, 'past'), g(r, 'future')] for r in rows])
    if kind == 'verb_imperative': return table(['Persona', 'Vienskaitlis', 'Daudzskaitlis'], [[g(r, 'person'), g(r, 'singular'), g(r, 'plural')] for r in rows])
    if kind == 'verb_reported': return table(['Persona', 'Tagadne', 'Nākotne'], [[g(r, 'person'), g(r, 'present'), g(r, 'future')] for r in rows])
    if kind in ('verb_conditional', 'verb_necessity'): return table(['Persona', 'Forma'], [[g(r, 'person'), g(r, 'form')] for r in rows])
    if kind == 'raw' and rows:
        w = max(len(x) for x in rows); return table([''] * w, [[E(c) for c in x] + [''] * (w - len(x)) for x in rows])
    return ''

def letonika_groups(data):
    """Для глагола возвращает [(key, вкладка, html)]: таблица Letonika, где она есть, иначе таблица, построенная локально (с пометкой).
    Для не-глаголов возвращает None — тогда страница показывается целиком, без вкладок."""
    secs = data.get('sections', []) or []; lem = (data.get('lemma') or data.get('query') or '').strip().lower()
    is_verb = lem in VERBS or any(str(s.get('kind', '')).startswith('verb_') for s in secs)
    if not is_verb: return None
    by = {}; other = []
    for sec in secs:
        k = LETONIKA_GROUP.get(sec.get('kind'))
        (by.setdefault(k, []) if k else other).append(sec)
    out = []
    for key, name in verb_group_names():
        page = ''
        for sec in by.get(key, []): page += f"<h3>{E(str(sec.get('title', '') or group_title().get(key, '')))}</h3>" + letonika_section_html(sec)
        if page: page = ('' if key == 'main' else f'<p>{group_info()[key]}</p>') + page; page = pick('<p><small>Источник: Letonika.</small></p>', '<p><small>Source: Letonika.</small></p>') + page
        elif lem in VERBS:
            page = (pick('<p><small>Letonika не вернула эту часть таблицы — форма построена программой по правилам (построена локально).</small></p>',
                         '<p><small>Letonika did not return this part of the table — the form was built by the program from the rules (built locally).</small></p>')
                    + (verb_main_html(lem, VERBS[lem]) if key == 'main' else group_page(key, lem, VERBS[lem])))
        else: page = f'<h3>{group_title().get(key, name)}</h3>' + pick('<p>Letonika не вернула эту часть таблицы.</p>', '<p>Letonika did not return this part of the table.</p>')
        out.append((key, name, page))
    if other:
        out.append(('other', pick('Прочее', 'Other'), ''.join(f"<h3>{E(str(s.get('title', '')))}</h3>" + letonika_section_html(s) for s in other)))
    return out
