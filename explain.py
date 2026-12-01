# -*- coding: utf-8 -*-
"""Объяснения «почему именно так» (русский и английский; язык берётся из i18n) для любого упражнения (генератор, готовые задания, старые записи в базе).
Чистый Python, без Qt. explain(e) никогда не падает.

explain(e) -> {'rule': правило по-русски, 'why': разбор именно этого примера, 'check': как рассуждать, 'known': bool}
`known` = True, если найден шаблон под это упражнение (иначе показано общее правило темы)."""
import re
from content import NOUNS, VERBS, SEEDS
from i18n import L, lang, gloss
from locales import explain_en as EN

CASE_RU = {
    'nom': ('именительный', 'kas?', 'кто? что?'), 'gen': ('родительный', 'kā?', 'чей? кого? чего?'),
    'dat': ('дательный', 'kam?', 'кому? чему?'), 'acc': ('винительный', 'ko?', 'кого? что?'), 'loc': ('местный', 'kur? kurā?', 'где? в чём?'),
}
LV_CASE = {'nominatīvs': 'nom', 'ģenitīvs': 'gen', 'datīvs': 'dat', 'akuzatīvs': 'acc', 'lokatīvs': 'loc'}
PERSON_RU = {'es': '1-е лицо ед. ч. («я»)', 'tu': '2-е лицо ед. ч. («ты»)', 'viņš': '3-е лицо («он»)', 'viņa': '3-е лицо («она»)',
             'mēs': '1-е лицо мн. ч. («мы»)', 'jūs': '2-е лицо мн. ч. («вы»)', 'viņi': '3-е лицо («они»)', 'viņas': '3-е лицо («они»)'}

# ----- «Как рассуждать» — одна строка-алгоритм на тему -----
HOW_RU = {
    1: 'Найди слово, которое управляет падежом (глагол, предлог, «nav») → задай вопрос (кого? кому? где? чей?) → возьми окончание этого падежа.',
    2: 'Определи род и число существительного → определи его падеж → поставь прилагательное в тот же род, число и падеж.',
    3: 'Сначала значение (куда? откуда? с кем? о чём?), потом падеж, который требует предлог → проверь форму существительного.',
    4: 'Определи лицо и число подлежащего → выбери форму настоящего времени для этого лица.',
    5: 'Найди слово-маркер времени (vakar, rīt, tagad…) → выбери время → образуй форму для нужного лица.',
    6: 'Отрицание глагола — ne- перед нужной формой (время не меняется); после «nav» — родительный падеж.',
    7: 'Кому адресована просьба (tu / jūs)? → для «вы»: lūdzu + повелительное на -iet; после «varat» — инфинитив.',
    8: 'Кому нужно (дательный: man, tev…) → jā- + форма 3-го лица, предмет в именительном; для vajag — инфинитив.',
    9: 'Что выражаем: возможность, желание, совет? → условное наклонение = инфинитив + u (varētu); второй глагол — инфинитив.',
    10: 'Спроси «зачем? с какой целью?» — если это цель, нужен lai; после lai глагол в условном наклонении.',
    11: 'Определи связь частей: причина, условие, время или противопоставление → подбери союз (jo, ja, kad, bet).',
    12: 'Найди слово, к которому относится придаточное → определи роль kurš в придаточном (кто? кого? кому? где?) → поставь форму этого падежа.',
    13: 'Посмотри на число: 1 / 2–9 / 10 и больше → выбери форму: ед. ч. / мн. ч. именительный / мн. ч. родительный.',
    14: 'Определи, о чём причастие: об одновременном действии (-ot) или о предмете (-ts/-ta) → согласуй по роду и числу.',
    15: 'Определи время (tiek / tika / tiks) → добавь причастие -ts/-ta/-ti/-tas в роде и числе подлежащего.',
    16: 'Предмет конкретный и известный? Да → определённая форма (-ais/-ā/-o); нет → обычная; затем согласуй с родом и падежом.',
    17: 'Кому пишешь и зачем? Выбери вариант: вежливый, короткий, ясный, без сленга и давления.',
    18: 'Выдели ключевые слова (время, отрицание, падеж) и собирай форму по шагам: падеж → согласование → время → отрицание.',
}
# Общее правило темы — запасной вариант, если для упражнения нет точного шаблона.
TOPIC_RULE_RU = {
    1: 'Падеж определяется словом, которое им управляет: глагол, предлог или «nav». Вопрос подсказывает падеж: kas? — именительный, kā? — родительный, kam? — дательный, ko? — винительный, kur? — местный.',
    2: 'Прилагательное согласуется с существительным в роде, числе и падеже.',
    3: 'Каждый предлог требует определённого падежа: bez, no, pie, pēc, pirms, uz (где?) — родительный; par, uz (куда?) — винительный; ar — форма винительного (ед. ч.) или дательного (мн. ч.).',
    4: 'Форма глагола в настоящем времени зависит от лица и числа подлежащего.',
    5: 'Время глагола определяется словом-маркером (vakar — прошедшее, tagad — настоящее, rīt — будущее).',
    6: 'Отрицание глагола — приставка ne- перед формой; после «nav» («нет») стоит родительный падеж.',
    7: 'Вежливая просьба: lūdzu + повелительное на -iet (для «вы»); после varat — инфинитив.',
    8: 'Долженствование: jā- + 3-е лицо настоящего времени (man jāpārbauda), либо vajag + инфинитив.',
    9: 'Условное наклонение (инфинитив + u) смягчает высказывание: varētu, gribētu, vajadzētu.',
    10: 'Союз lai («чтобы») вводит цель; после него глагол стоит в условном наклонении.',
    11: 'Союз выбирают по смыслу связи: jo — причина, ja — условие, kad — время, bet — противопоставление.',
    12: 'Форма относительного местоимения kurš зависит от его роли в придаточном предложении, а не от главной части.',
    13: 'С числом 1 — ед. ч.; с 2–9 — мн. ч. именительный; с 10 и больше — мн. ч. родительный.',
    14: 'Причастие на -ot — одновременное действие; причастие на -ts/-ta согласуется с существительным.',
    15: 'Страдательный залог: tikt (tiek / tika / tiks) + причастие в роде и числе подлежащего.',
    16: 'Определённая форма прилагательного (-ais/-ā/-o) указывает на конкретный, уже известный предмет.',
    17: 'В деловой переписке выбирай вежливый, ясный, нейтральный вариант без сленга и давления.',
    18: 'В сложных заданиях проверяй по шагам: падеж, согласование, время, отрицание.',
}

PREP_RU = {
    'ar': ('«с»', 'Предлог ar («с, при помощи») в ед. числе требует формы винительного падежа (ar klientu), во мн. числе — формы дательного (ar klientiem). Такую конструкцию называют «творительным» (instrumentālis), отдельной формы у неё нет.'),
    'bez': ('«без»', 'Предлог bez («без») всегда требует родительного падежа: bez klienta.'),
    'no': ('«от, из»', 'Предлог no («от, из») требует родительного падежа: no klienta, no mājām.'),
    'par': ('«о, про»', 'Предлог par («о, про») требует винительного падежа: par projektu.'),
    'uz': ('«на; в, к (куда?)»', 'Предлог uz имеет два значения: направление «куда?» — винительный (uz biroju), положение «на чём?» — родительный (uz galda).'),
    'pie': ('«у, возле, при»', 'Предлог pie («у, возле, при») требует родительного падежа: pie galda, pie klienta.'),
    'pēc': ('«после»', 'Предлог pēc («после») требует родительного падежа: pēc sapulces.'),
    'pirms': ('«до, перед»', 'Предлог pirms («до, перед») требует родительного падежа: pirms sapulces.'),
    'kopš': ('«с (какого времени)»', 'Предлог kopš («с, с тех пор как») требует родительного падежа: kopš pirmdienas, kopš marta.'),
    'dēļ': ('«из-за»', 'Предлог dēļ («из-за») требует родительного падежа и стоит ПОСЛЕ слова: slimības dēļ, remonta dēļ.'),
    'pa': ('«по»', 'Предлог pa («по») в ед. числе стоит с формой винительного падежа (pa tālruni, pa ielu), во мн. числе — с дательным (pa ielām).'),
    'līdz': ('«до»', 'Предлог līdz («до») со временем и числами стоит с формой дательного падежа: līdz sešiem, līdz piektdienai.'),
    'pret': ('«к, против, по отношению к»', 'Предлог pret требует винительного падежа: attieksme pret valsti, pret spēli.'),
    'caur': ('«через, сквозь»', 'Предлог caur требует винительного падежа: caur pieri.'),
}
CONJ_RU = {
    'jo': ('«потому что»', 'причину', 'Придаточное отвечает на вопрос «почему?».'),
    'tāpēc ka': ('«потому что»', 'причину', 'Придаточное отвечает на вопрос «почему?».'),
    'ja': ('«если»', 'условие', 'Придаточное отвечает на вопрос «при каком условии?». Если условие относится к будущему, глагол стоит в будущем времени (ja būs…).'),
    'kad': ('«когда»', 'время', 'Придаточное отвечает на вопрос «когда?».'),
    'bet': ('«но, а»', 'противопоставление', 'Две части предложения противопоставлены друг другу.'),
    'kamēr': ('«пока»', 'время (одновременность)', 'Два действия происходят одновременно, пока продолжается одно из них.'),
    'ka': ('«что»', 'содержание сказанного или известного', 'Придаточное раскрывает, что именно знаем, говорим или думаем (zinu, ka…).'),
    'tiklīdz': ('«как только»', 'время (сразу после)', 'Второе действие наступает сразу за первым.'),
}
REL_RU = {
    'kurš': ('именительный (кто? что?)', 'в придаточном это тот, кто выполняет действие («кто подготовил?»)'),
    'kas': ('именительный (кто? что?)', 'в придаточном это тот, кто выполняет действие («кто?»); kas — универсальный вариант для людей и предметов'),
    'kuru': ('винительный (кого? что?)', 'в придаточном это прямое дополнение («что я отправил?», «кого жду?»)'),
    'kurā': ('местный (в котором? где?)', 'в придаточном это место («где работаю?» → в котором)'),
    'kuram': ('дательный (кому? которому?)', 'в придаточном это адресат («кому звонил?» → которому)'),
    'kura': ('родительный (которого? от которого?)', 'после предлога no нужен родительный: no kura — «от которого»'),
}
TIME_RU = {'настоящее': 'настоящее', 'прошедшее': 'прошедшее', 'будущее': 'будущее'}
COND_RU = {'varētu': '«мог бы»', 'gribētu': '«хотел бы»', 'vajadzētu': '«следовало бы, надо бы»'}


def _blank_prev(q):
    m = re.search(r'(\S+)\s+___', q or '')
    return m.group(1).strip('.,;:!?') if m else ''

def _hint(q):
    m = re.findall(r'\(([^()]*)\)', q or '')
    return m[-1].strip() if m else ''

def _en(): return lang() == 'en'

def _tbl(ru, en, key):
    """Entry of a bilingual table by the current language."""
    return en[key] if _en() else ru[key]

def _lemma_ru(lemma):
    ru = NOUNS[lemma][0] if lemma in NOUNS else (VERBS[lemma]['ru'] if lemma in VERBS else '')
    return gloss(lemma, ru)

def _with_ru(lemma):
    r = _lemma_ru(lemma)
    return f'{lemma} ({r})' if r else lemma

def _first(c): return str(c or '').split('|')[0].strip()

def _subject(q):
    for tok in re.findall(r'[A-Za-zĀ-žāčēģīķļņšūž]+', q or ''):
        if tok.lower() in PERSON_RU: return tok
    return ''

def _case_of_rule(rule):
    low = (rule or '').lower()
    for k, v in LV_CASE.items():
        if low.startswith(k) or f' {k}' in low or low.startswith(k[:5]): return v
    return None

# ---------- функции по темам: e -> (rule, why) на языке интерфейса ----------
# Правила и поля упражнений в базе всегда русские (это «ключи»); язык вывода выбирает L(ru, en).
def _t1(e):
    q, c, rule = e['question'], _first(e['correct']), e['rule']; case = _case_of_rule(rule)
    if not case: return None
    name, lv_q, ru_q = _tbl(CASE_RU, EN.CASE_EN, case); prev = _blank_prev(q); base = _hint(q); base_ru = _with_ru(base) if base in NOUNS else base
    r = {'acc': L('Винительный падеж (akuzatīvs) отвечает на вопрос ko? — «кого? что?». Это прямое дополнение: то, на что направлено действие.',
                  'The accusative (akuzatīvs) answers the question ko? — “whom? what?”. It is the direct object: what the action is aimed at.'),
         'dat': L('Дательный падеж (datīvs) отвечает на вопрос kam? — «кому? чему?». Его требуют глаголы вроде palīdzēt, zvanīt, atbildēt, rakstīt.',
                  'The dative (datīvs) answers the question kam? — “to whom? to what?”. It is required by verbs such as palīdzēt, zvanīt, atbildēt, rakstīt.'),
         'loc': L('Местный падеж (lokatīvs) отвечает на вопрос kur? / kurā? — «где? в чём?». Он называет место действия.',
                  'The locative (lokatīvs) answers the question kur? / kurā? — “where? in what?”. It names the place of the action.'),
         'gen': L('Родительный падеж (ģenitīvs) отвечает на вопрос kā? — «чей? кого? чего?». Он выражает принадлежность и стоит после «nav» («нет») и многих предлогов.',
                  'The genitive (ģenitīvs) answers the question kā? — “whose? of whom / what?”. It expresses possession and stands after “nav” (“there is no”) and many prepositions.')}[case]
    if case == 'dat': w = L(f'Глагол «{prev}» требует дательного падежа (kam? — кому?).', f'The verb “{prev}” requires the dative (kam? — to whom?).')
    elif case == 'acc': w = L(f'К слову «{prev}» задаём вопрос ko? — кого? что?', f'We ask the question ko? about the word “{prev}” — whom? what?')
    elif case == 'loc': w = L(f'«{prev}» + вопрос kur? — где? Значит, нужна форма местного падежа.', f'“{prev}” + the question kur? — where? So the locative form is needed.')
    else:
        w = {'nav': L('После «nav» («нет») существительное стоит в родительном падеже (чего нет?).', 'After “nav” (“there is no”) the noun stands in the genitive (what is missing?).'),
             'no': L('После предлога no («от, из») стоит родительный падеж.', 'After the preposition no (“from, out of”) the genitive is used.')}.get(prev, L('Здесь выражается принадлежность («чей?») — нужен родительный падеж.', 'Here possession (“whose?”) is expressed — the genitive is needed.'))
    return r, L(f'{w} «{base_ru}» в словарной форме (именительный) → «{c}» ({name} падеж, {lv_q} — {ru_q}).',
                f'{w} “{base_ru}” in the dictionary form (nominative) → “{c}” ({name} case, {lv_q} — {ru_q}).')

def _find_noun(word):
    """Все варианты (лемма, род, мн.ч.?, падеж) для словоформы из словаря существительных."""
    w = (word or '').lower(); hits = []
    for lemma, v in NOUNS.items():
        for pl, forms in ((False, v[2]), (True, v[3])):
            for i, f in enumerate(forms[:5]):
                if f.lower() == w: hits.append((lemma, v[1], pl, ('nom', 'gen', 'dat', 'acc', 'loc')[i]))
    return hits

def _t2(e):
    why = e.get('why') or ''; c = _first(e['correct']); q = e['question']; low = why.lower()
    n = (why.split(' — ')[0] if ' — ' in why else '').strip()
    case = next((v for k, v in LV_CASE.items() if k in low), None); pl = 'daudzskaitlis' in low
    gen = 'f' if 'sieviešu' in low else ('m' if 'vīriešu' in low else '')
    if not gen and n:
        for lemma, g, p, cs in _find_noun(n):
            if p == pl and (case is None or cs == case): gen = 'f' if g == 'sieviešu' else 'm'; break
    parts = []
    if case: parts.append(L(f'{CASE_RU[case][0]} падеж', f'{EN.CASE_EN[case][0]} case'))
    parts.append(L('мн. ч.' if pl else 'ед. ч.', 'plural' if pl else 'singular'))
    if gen: parts.append(L('женский род' if gen == 'f' else 'мужской род', 'feminine' if gen == 'f' else 'masculine'))
    hint = _hint(q)
    base = (L(f' Прилагательное «{hint}» в такой же форме: «{c}».', f' The adjective “{hint}” in the same form: “{c}”.') if hint
            else L(f' Нужная форма: «{c}».', f' The required form: “{c}”.'))
    if not n: n = (re.search(r'___\s+(\S+?)[.?!]', q) or [None, L('существительное', 'noun')])[1]
    nav = L(' После «nav» («нет») существительное стоит в родительном падеже, значит и прилагательное тоже.',
            ' After “nav” (“there is no”) the noun stands in the genitive, so the adjective does too.') if 'pēc nav' in low else ''
    return (L('Прилагательное согласуется с существительным в роде, числе и падеже: у них одинаковые характеристики.',
              'An adjective agrees with its noun in gender, number and case: they have the same characteristics.'),
            L(f'Существительное «{n}»: {", ".join(parts)}.{nav}{base}', f'The noun “{n}”: {", ".join(parts)}.{nav}{base}'))

def _t3(e):
    q, c, rule = e['question'], _first(e['correct']), e['rule']; p = rule.split(' ')[0]
    if p not in PREP_RU: return None
    meaning, info = _tbl(PREP_RU, EN.PREP_EN, p)
    if 'LVTB' in rule:                                           # real corpus sentence: the case of the following noun decides
        from data_lvtb import LVTB_PREP
        w = next((x[4] for x in LVTB_PREP if x[1] == e['example']), '')
        acc = 'akuzatīvs' in rule; cru, cen = ('винительном', 'accusative') if acc else ('родительном', 'genitive')
        return info, L(f'После пропуска стоит «{w}» — слово в {cru} падеже. Предлог «{p}» управляет именно этим падежом: «{p} {w}». Предлоги, требующие другого падежа, здесь грамматически невозможны.',
                       f'The word after the gap is “{w}”, in the {cen}. The preposition “{p}” governs exactly this case: “{p} {w}”. Prepositions that take a different case are grammatically impossible here.')
    if _first(e['correct']) == p and re.search(r'\([^()]*[А-Яа-я][^()]*\)', q):
        return info, L(f'По смыслу нужен предлог {meaning}: «{e["example"]}».', f'The meaning calls for the preposition {meaning}: “{e["example"]}”.')
    base = _hint(q).split(',')[0].strip(); base_ru = _with_ru(base) if base in NOUNS else base
    if rule.startswith('ar + daudz'): how = L('во мн. числе после ar берётся форма дательного падежа', 'in the plural, after ar the dative form is used')
    elif rule.startswith('ar '): how = L('в ед. числе после ar берётся форма винительного падежа', 'in the singular, after ar the accusative form is used')
    elif p == 'uz' and 'куда' in rule: how = L('направление «куда?» → винительный падеж', 'direction “where to?” → accusative')
    elif p == 'uz': how = L('положение «на чём?» → родительный падеж', 'position “on what?” → genitive')
    else:
        g, a = L('родительный падеж', 'genitive'), L('винительный падеж', 'accusative')
        how = {'bez': g, 'no': g, 'par': a, 'pie': g, 'pēc': g, 'pirms': g, 'kopš': g, 'dēļ': g, 'pret': a, 'caur': a, 'pa': a, 'līdz': L('дательный падеж', 'dative')}[p]
    return info, L(f'Предлог «{p}» ({meaning.strip("«»")}): {how}. «{base_ru}» → «{c}».', f'The preposition “{p}” ({meaning.strip("“”")}): {how}. “{base_ru}” → “{c}”.')

def _t4(e):
    q, c = e['question'], _first(e['correct']); s = _subject(q); v = _hint(q)
    if not s or v not in VERBS: return None
    p = _tbl(PERSON_RU, EN.PERSON_EN, s.lower()); third = p.startswith('3')
    extra = (L(' Формы 3-го лица в ед. и мн. числе совпадают.', ' The 3rd person forms in the singular and plural are the same.') if third else '')
    return (L('Форма глагола в настоящем времени зависит от лица и числа подлежащего.', 'The present-tense form of a verb depends on the person and number of the subject.'),
            L(f'Подлежащее «{s}» — {p}. Глагол {_with_ru(v)} в настоящем времени для этого лица: «{c}».{extra}',
              f'The subject “{s}” is {p}. The verb {_with_ru(v)} in the present tense for this person: “{c}”.{extra}'))

def _t5(e):
    q, c, rule = e['question'], _first(e['correct']), e['rule']; v = _hint(q); s = _subject(q)
    m = re.match(r'(.+) \+ (настоящее|прошедшее|будущее)$', rule or '')
    if not m or v not in VERBS: return None
    w, tense = m.group(1), m.group(2); tn = EN.TENSE_EN[tense]
    who = L(f' Подлежащее «{s}» — {PERSON_RU[s.lower()]}.', f' The subject “{s}” is {EN.PERSON_EN[s.lower()]}.') if s else ''
    return (L(f'Время определяется словом-маркером: «{w}» → {tense} время.', f'The tense is set by the marker word: “{w}” → {tn} tense.'),
            L(f'Слово «{w}» указывает на {tense} время, поэтому глагол {_with_ru(v)} стоит в {tense}м времени.{who} Форма: «{c}».'.replace('настоящеем', 'настоящем').replace('прошедшеем', 'прошедшем').replace('будущеем', 'будущем'),
              f'The word “{w}” points to the {tn} tense, so the verb {_with_ru(v)} is in the {tn} tense.{who} Form: “{c}”.'))

def _t6(e):
    q, c, rule = e['question'], _first(e['correct']), e['rule']
    if rule.startswith('nav'):
        base = _hint(q); base_ru = _with_ru(base) if base in NOUNS else base
        return (L('После «nav» («нет») предмет стоит в родительном падеже: чего нет?', 'After “nav” (“there is no”) the thing stands in the genitive: what is missing?'),
                L(f'«Nav» значит «нет, отсутствует» — нужен родительный падеж. «{base_ru}» → «{c}».', f'“Nav” means “there is no, is absent” — the genitive is needed. “{base_ru}” → “{c}”.'))
    pos = c[2:] if c.startswith('ne') else c
    return (L('Отрицание глагола образуется приставкой ne- перед нужной формой; время и лицо остаются прежними.', 'Verb negation is formed with the prefix ne- before the required form; the tense and person stay the same.'),
            L(f'ne- + «{pos}» = «{c}». Время и лицо те же, что в утвердительной форме.', f'ne- + “{pos}” = “{c}”. The tense and person are the same as in the affirmative form.'))

def _t7(e):
    q, c, rule = e['question'], _first(e['correct']), e['rule']
    if rule.startswith('jūs'):
        v = _hint(q); p4 = VERBS[v]['present'][4] if v in VERBS else ''
        base = (L(f' От формы «jūs {p4}» окончание заменяется на -iet: «{c}».', f' From the form “jūs {p4}” the ending is replaced by -iet: “{c}”.') if p4
                else L(f' Форма: «{c}».', f' Form: “{c}”.'))
        return (L('Вежливая просьба на «вы» — повелительное наклонение 2-го лица мн. числа (окончание -iet).', 'A polite request to “you” uses the imperative of the 2nd person plural (ending -iet).'),
                L(f'После «Lūdzu» обращаемся на «Jūs»: нужна форма повелительного наклонения мн. числа.{base}', f'After “Lūdzu” we address the person as “Jūs”: the plural imperative form is needed.{base}'))
    if rule.startswith('varēt'):
        return (L('После varat («вы можете») второй глагол стоит в инфинитиве.', 'After varat (“you can”) the second verb stands in the infinitive.'),
                L(f'«Vai varat …?» — «Можете ли вы …?». Второй глагол не изменяется, он в инфинитиве: «{c}».', f'“Vai varat …?” — “Can you …?”. The second verb does not change; it is in the infinitive: “{c}”.'))
    return _style(e)

def _style(e):
    c = _first(e['correct'])
    return (L('В деловой переписке выбирай вариант вежливый, ясный и нейтральный.', 'In business correspondence choose the polite, clear and neutral option.'),
            L(f'Вариант «{c}» подходит для делового общения: вежливый, ясный, без сленга, грубости и давления. Остальные звучат слишком фамильярно, резко или неуверенно.',
              f'The option “{c}” suits business communication: polite, clear, with no slang, rudeness or pressure. The others sound too familiar, abrupt or unsure.'))

def _t8(e):
    q, c, rule = e['question'], _first(e['correct']), e['rule']
    if rule.startswith('jā'):
        v = _hint(q); p3 = VERBS[v]['present'][2] if v in VERBS else ''
        base = (L(f' Форма 3-го лица «{p3}» → «{c}».', f' The 3rd-person form “{p3}” → “{c}”.') if p3 else L(f' Форма: «{c}».', f' Form: “{c}”.'))
        return (L('Долженствование: jā- + форма 3-го лица настоящего времени. Тот, кому нужно, — в дательном падеже (man, tev, viņam…), предмет — в именительном. В прошедшем: bija jā-, в будущем: būs jā-.',
                  'Obligation: jā- + the 3rd person of the present tense. The person who has to do it is in the dative (man, tev, viņam…), the object is in the nominative. Past: bija jā-, future: būs jā-.'),
                L(f'Конструкция «кому-то надо что-то сделать»: приставка jā- + 3-е лицо.{base} Предмет долженствования остаётся в именительном падеже (не винительном).',
                  f'The construction “someone has to do something”: the prefix jā- + the 3rd person.{base} The object of the obligation stays in the nominative (not the accusative).'))
    return (L('После vajag («нужно») глагол стоит в инфинитиве; кому нужно — дательный падеж (man, tev, viņam…).', 'After vajag (“need”) the verb stands in the infinitive; the person who needs it is in the dative (man, tev, viņam…).'),
            L(f'«Vajag» — безличное слово «нужно». Следующий глагол не изменяется: «{c}».', f'“Vajag” is an impersonal word meaning “it is necessary”. The next verb does not change: “{c}”.'))

def _t9(e):
    c, rule = _first(e['correct']), e['rule']
    if c in COND_RU:
        cd = _tbl(COND_RU, EN.COND_EN, c)
        return (L('Условное наклонение = инфинитив + u (varēt → varētu). Оно смягчает высказывание: просьбу, совет, желание.',
                  'The conditional = infinitive + u (varēt → varētu). It softens a statement: a request, advice, a wish.'),
                L(f'Форма «{c}» — условное наклонение (инфинитив + u), {cd}: звучит мягче и вежливее, чем «прямая» форма.',
                  f'The form “{c}” is the conditional (infinitive + u), {cd}: it sounds softer and more polite than the “direct” form.'))
    return (L('После varētu / gribētu / vajadzētu основной глагол стоит в инфинитиве.', 'After varētu / gribētu / vajadzētu the main verb stands in the infinitive.'),
            L(f'После модальной формы основной глагол не изменяется — это инфинитив: «{c}».', f'After a modal form the main verb does not change — it is the infinitive: “{c}”.'))

def _t10(e):
    c = _first(e['correct'])
    return (L('Союз lai («чтобы») вводит придаточное цели; после него глагол стоит в условном наклонении (atrastu, saņemtu, būtu).',
              'The conjunction lai (“in order to”) introduces a clause of purpose; the verb after it is in the conditional (atrastu, saņemtu, būtu).'),
            L('Придаточное отвечает на вопрос «зачем? с какой целью?». Для цели нужен lai («чтобы»); глагол после него — в условном наклонении.',
              'The clause answers the question “what for? with what purpose?”. Purpose needs lai (“in order to”); the verb after it is in the conditional.'))

def _t11(e):
    rule = e['rule']; f = rule.split(' = ')[0].strip(); alts = [x.strip() for x in str(e['correct']).split('|')]
    info = CONJ_RU.get(f)
    if not info: return None
    ru, kind, hint = _tbl(CONJ_RU, EN.CONJ_EN, f)
    also = (L(f' Допустимо также: {", ".join(a for a in alts if a != f)}.', f' Also acceptable: {", ".join(a for a in alts if a != f)}.') if len(alts) > 1 else '')
    return (L(f'Союз «{f}» — {ru}: вводит {kind}.', f'The conjunction “{f}” ({ru}) expresses {kind}.'),
            L(f'Связь между частями предложения — {kind}. {hint} Подходит союз «{f}» ({ru}).{also}', f'The link between the parts of the sentence is {kind}. {hint} The conjunction “{f}” ({ru}) fits.{also}'))

def _t12(e):
    rule = e['rule']; f = rule.split(' — ')[0].strip(); info = REL_RU.get(f)
    if not info: return None
    case, role = _tbl(REL_RU, EN.REL_EN, f); alts = [x.strip() for x in str(e['correct']).split('|')]
    also = (L(f' Допустимо также: {", ".join(a for a in alts if a != f)}.', f' Also acceptable: {", ".join(a for a in alts if a != f)}.') if len(alts) > 1 else '')
    return (L('Форму kurš выбирают по роли в придаточном предложении, а не по главной части: kurš (кто) / kuru (кого) / kura (чей) / kuram (кому) / kurā (где, в котором).',
              'The form of kurš is chosen by its role in the subordinate clause, not by the main clause: kurš (who) / kuru (whom) / kura (whose) / kuram (to whom) / kurā (where, in which).'),
            f'{f} — {case}: {role}.{also}')

def _t13(e):
    q = e['question']; m = re.match(r'\s*(\d+)\s+___\s*\(([^)]*)\)', q); c = _first(e['correct'])
    if not m: return None
    n, lemma = int(m.group(1)), m.group(2)
    form = L('ед. ч.' if n == 1 else ('мн. ч. именительный' if n <= 9 else 'мн. ч. родительный'), 'singular' if n == 1 else ('plural nominative' if n <= 9 else 'plural genitive'))
    rng = L('1' if n == 1 else ('2–9' if n <= 9 else '10 и больше'), '1' if n == 1 else ('2–9' if n <= 9 else '10 and more'))
    return (L('С числом 1 — ед. число; с числами 2–9 — мн. число именительного падежа; с 10 и больше — мн. число родительного падежа. В других падежах всё согласуется: ar pieciem klientiem.',
              'With the number 1 — the singular; with 2–9 — the plural nominative; with 10 and more — the plural genitive. In the other cases everything agrees: ar pieciem klientiem.'),
            L(f'Число {n} входит в группу «{rng}» → существительное «{_with_ru(lemma)}» стоит в форме «{form}»: «{c}».',
              f'The number {n} belongs to the group “{rng}” → the noun “{_with_ru(lemma)}” stands in the form “{form}”: “{c}”.'))

def _t14(e):
    c, rule, q = _first(e['correct']), e['rule'], e['question']
    if rule.startswith('-ot'):
        return (L('Форма на -ot показывает действие, которое происходит одновременно с главным («проверяя документ, я заметил…»). Образуется от основы настоящего времени + -ot.',
                  'The -ot form shows an action happening at the same time as the main one (“while checking the document, I noticed…”). It is formed from the present-tense stem + -ot.'),
                L(f'«Проверяя / делая что-то, я заметил ошибку» — два действия происходят одновременно, первое выражено формой на -ot: «{c}».',
                  f'“While checking / doing something, I noticed a mistake” — two actions happen at the same time, the first is expressed by the -ot form: “{c}”.'))
    n = q.split(' ')[0].lower(); lemma = next((k for k, v in NOUNS.items() if n in (v[2][0].lower(), v[3][0].lower())), None)
    if lemma:
        masc = NOUNS[lemma][1] == 'vīriešu'; pl = n == NOUNS[lemma][3][0].lower() and n != NOUNS[lemma][2][0].lower()
        gender = L('муж. р.' if masc else 'жен. р.', 'masc.' if masc else 'fem.'); num = L('мн. ч.' if pl else 'ед. ч.', 'pl.' if pl else 'sg.')
        return (L('Страдательное причастие прошедшего времени (-ts / -ta; мн. ч. -ti / -tas) согласуется с существительным в роде и числе.',
                  'The passive past participle (-ts / -ta; pl. -ti / -tas) agrees with the noun in gender and number.'),
                L(f'«{n}» — {gender}, {num} → причастие «{c}».', f'“{n}” — {gender}, {num} → the participle “{c}”.'))
    return (L('Страдательное причастие прошедшего времени согласуется с существительным в роде и числе.', 'The passive past participle agrees with the noun in gender and number.'),
            L(f'Нужная форма: «{c}».', f'The required form: “{c}”.'))

def _t15(e):
    q, c = e['question'], _first(e['correct']); parts = c.split(' ', 1); aux = parts[0]; part = parts[1] if len(parts) > 1 else ''
    tense = {'tika': 'прошедшее', 'tiek': 'настоящее', 'tiks': 'будущее'}.get(aux)
    if not tense: return None
    w = q.split(' ___')[0]; tn = EN.TENSE_EN[tense]
    return (L('Страдательный залог: tikt + причастие. Время показывает tikt (tiek — настоящее, tika — прошедшее, tiks — будущее), причастие согласуется с подлежащим в роде и числе.',
              'Passive voice: tikt + participle. Tikt shows the tense (tiek — present, tika — past, tiks — future); the participle agrees with the subject in gender and number.'),
            L(f'Предмет не действует сам — действие совершается над ним, поэтому нужен страдательный залог. «{w.strip()}» → {tense} время → «{aux}»; причастие «{part}» согласуется с подлежащим.',
              f'The object does not act by itself — the action is done to it, so the passive is needed. “{w.strip()}” → {tn} tense → “{aux}”; the participle “{part}” agrees with the subject.'))

def _t16(e):
    c, q = _first(e['correct']), e['question']; hint = _hint(q)
    if 'konkr' in hint:
        return (L('Определённая форма прилагательного (-ais / -ā; в винительном ед. муж. р. — -o) называет конкретный, уже известный предмет.',
                  'The definite form of the adjective (-ais / -ā; in the masculine singular accusative — -o) names a specific, already known object.'),
                L(f'Здесь предмет конкретный и известный («тот самый») → определённая форма: «{c}».', f'Here the object is specific and known (“that very one”) → the definite form: “{c}”.'))
    return (L('Обычная (неопределённая) форма прилагательного не выделяет конкретный предмет: «какой-то».', 'The ordinary (indefinite) form of the adjective does not single out a specific object: “some”.'),
            L(f'Предмет не определён («какой-то») → обычная форма прилагательного: «{c}».', f'The object is not defined (“some”) → the ordinary form of the adjective: “{c}”.'))

def _t18(e):
    q, c, rule = e['question'], _first(e['correct']), e['rule']
    if rule.startswith('laiks'):
        pos = c[2:] if c.startswith('ne') else c
        return (L('Маркер времени задаёт время глагола, а ne- создаёт отрицание.', 'The time marker sets the tense of the verb, and ne- makes the negation.'),
                L(f'Маркер времени в начале задаёт время, затем к форме «{pos}» добавляется ne-: «{c}».', f'The time marker at the beginning sets the tense, then ne- is added to the form “{pos}”: “{c}”.'))
    m = re.search(r'\((\w+)\)', e.get('why') or ''); case = m.group(1) if m else None
    cn = (L(CASE_RU[case][0] + ' падеж', EN.CASE_EN[case][0] + ' case') if case in CASE_RU else L('нужный падеж', 'the required case'))
    return (L('Сначала определи падеж по глаголу, затем согласуй прилагательное с существительным в роде, числе и падеже.',
              'First determine the case from the verb, then make the adjective agree with the noun in gender, number and case.'),
            L(f'Глагол требует форму: {cn}. Прилагательное и существительное стоят в одном падеже, роде и числе: «{c}».',
              f'The verb requires this form: {cn}. The adjective and the noun stand in the same case, gender and number: “{c}”.'))

TOPIC_FN = {1: _t1, 2: _t2, 3: _t3, 4: _t4, 5: _t5, 6: _t6, 7: _t7, 8: _t8, 9: _t9, 10: _t10, 11: _t11, 12: _t12, 13: _t13, 14: _t14, 15: _t15, 16: _t16, 17: lambda e: _style(e), 18: _t18}

# ---------- готовые задания (по тексту примера) ----------
SEED_RU = {
 'Es runāju ar klientu.': ('Предлог ar («с») + форма винительного (ед. ч.) или дательного (мн. ч.).', 'Runāt ar kādu — «говорить с кем?». В ед. числе после ar берётся форма винительного падежа: klients → klientu (во мн. числе: klientiem).'),
 'Es nosūtīju dokumentu.': ('Винительный падеж (akuzatīvs) отвечает на вопрос ko? — «кого? что?».', 'Nosūtīt ko? — dokumentu. Прямое дополнение стоит в винительном (-s → -u).'),
 'Mēs strādājam uzņēmumā.': ('Местный падеж (lokatīvs): kur? kurā? — «где? в чём?».', 'Strādāt kur? — uzņēmumā. Место действия — местный падеж, окончание -ā (uzņēmums → uzņēmumā).'),
 'Es palīdzēju klientam.': ('Дательный падеж (datīvs): kam? — «кому? чему?».', 'Palīdzēt kam? — klientam. Глагол «помогать» требует дательного (-s → -am).'),
 'Uzņēmums atrodas Rīgā.': ('Именительный падеж (nominatīvs): kas? — «кто? что?». Это словарная форма подлежащего.', 'Uzņēmums — подлежащее (что находится в Rīgā?), поэтому остаётся в именительном падеже.'),
 'Es nosūtīju jaunu dokumentu.': ('Прилагательное согласуется с существительным в роде, числе и падеже.', 'Dokumentu — винительный, ед. ч., муж. р. Значит, и прилагательное в винительном: jauns → jaunu.'),
 'Mēs runājām ar jaunu klientu.': ('Прилагательное согласуется с существительным в роде, числе и падеже.', 'После ar в ед. числе — форма винительного: klientu. Прилагательное — в той же форме: jaunu (не jauns).'),
 'Es redzu svarīgu dokumentu.': ('Оба слова стоят в одном падеже — винительном.', 'Redzēt ko? — dokumentu (винительный, ед. ч., муж. р.). Прилагательное svarīgs согласуется: svarīgu.'),
 'Mēs sākam sapulci bez klienta.': ('Предлог bez («без») требует родительного падежа.', 'Bez kā? — bez klienta. Родительный падеж после bez: klients → klienta (-s → -a).'),
 'Mēs runājām par projektu.': ('Предлог par («о») + винительный падеж.', '«Говорить о чём-то» — runāt par ko? Нужен par + винительный: projekts → projektu.'),
 'Es eju uz biroju.': ('Uz + винительный = направление «куда?».', 'Движение к цели — «куда?» → uz + винительный: uz biroju. Другие предлоги не подходят по смыслу: no — «от», bez — «без», pie — «у».'),
 'Es strādāju no mājām.': ('Лицо подлежащего определяет форму глагола.', 'Strādāju — форма 1-го лица ед. числа («я работаю»); ей соответствует местоимение «es». Для других лиц: tu strādā, mēs strādājam…'),
 'Tu nosūti failu.': ('Форма настоящего времени зависит от лица: tu → 2-е лицо ед. числа.', 'С подлежащим «tu» («ты») глагол nosūtīt в настоящем времени имеет форму nosūti.'),
 'Mēs pārbaudām datus.': ('Форма настоящего времени зависит от лица: mēs → 1-е лицо мн. числа.', 'С подлежащим «mēs» («мы») у глагола pārbaudīt форма настоящего времени — pārbaudām (окончание -ām).'),
 'Vakar es rakstīju e-pastu.': ('Слово «vakar» («вчера») → прошедшее время.', 'Rakstīt в прошедшем времени для «es» — rakstīju («я писал»).'),
 'Rīt es nosūtīšu rēķinu.': ('Слово «rīt» («завтра») → будущее время.', 'Будущее время у глагола nosūtīt для «es» — nosūtīšu («я отправлю»); у будущего времени характерный суффикс -š-.'),
 'Šobrīd viņa strādā.': ('Слово «šobrīd» («сейчас») → настоящее время.', 'Для «viņa» («она») настоящее время глагола strādāt — strādā («работает»).'),
 'Es nesūtu šo failu.': ('Отрицание глагола: приставка ne- перед формой.', 'Sūtu («я отправляю») → nesūtu («я не отправляю»). Время и лицо не меняются.'),
 'Man nav līguma.': ('После «nav» («нет») предмет стоит в родительном падеже.', 'Конструкция «man ir / man nav» («у меня есть / нет»). Līgums → līguma — чего нет? — договора.'),
 'Lūdzu, atsūtiet failu.': ('В деловой переписке выбирай вариант вежливый, ясный и нейтральный.', 'Вариант «Lūdzu, atsūtiet failu.» — вежливый (lūdzu + обращение на «Jūs») и ясный. Остальные звучат слишком фамильярно, резко или неуверенно.'),
 'Vai varat atsūtīt dokumentu?': ('После varat («вы можете») второй глагол стоит в инфинитиве.', '«Vai varat atsūtīt …?» — «Можете ли вы прислать …?». Второй глагол не изменяется. Подходит и nosūtīt.'),
 'Man jāpārbauda dati.': ('Долженствование: jā- + форма 3-го лица. Кому нужно — дательный (man), предмет — именительный (dati).', 'Pārbauda (3-е лицо) → jāpārbauda. «Man jāpārbauda dati» — «Мне нужно проверить данные».'),
 'Man vajag pārbaudīt datus.': ('После vajag («нужно») глагол стоит в инфинитиве; кому нужно — дательный падеж (man).', 'Vajag — безличное слово: «man vajag + инфинитив». Варианты «es vajag» и «jāvajag» неверны.'),
 'Tev jānosūta rēķins.': ('Долженствование: jā- + форма 3-го лица. Предмет остаётся в именительном падеже.', 'Nosūta (3-е лицо) → jānosūta. «Tev jānosūta rēķins» — «Тебе нужно отправить счёт». Rēķins — именительный падеж.'),
 'Es varētu palīdzēt.': ('Условное наклонение = инфинитив + u. Оно смягчает высказывание.', 'Varētu — «мог бы». Звучит мягче и вежливее, чем «es varu» («я могу»).'),
 'Man vajadzētu pārbaudīt šo vēlreiz.': ('Условное наклонение от vajadzēt: vajadzētu — «следовало бы, надо бы».', 'Vajadzētu — мягкий совет или необходимость, мягче, чем vajag («нужно»).'),
 'Es gribētu saņemt informāciju.': ('Gribētu — условное наклонение от gribēt: «хотел бы».', 'Gribētu смягчает просьбу и звучит вежливее, чем gribu («хочу»).'),
 'Es pārbaudīju failu, lai atrastu kļūdu.': ('Союз lai («чтобы») вводит цель; после него — условное наклонение.', 'Придаточное отвечает на вопрос «зачем?»: чтобы найти ошибку → lai atrastu.'),
 'Lai tas būtu skaidrs, pievienoju tabulu.': ('Союз lai («чтобы») вводит цель.', '«Чтобы это было понятно, добавляю таблицу» — цель, поэтому lai + būtu. Jo («потому что»), par (предлог) и kad («когда») по смыслу не подходят.'),
 'Es nosūtīju failu, jo informācija bija vajadzīga.': ('Союз jo («потому что») вводит причину.', 'Вторая часть отвечает на вопрос «почему?» — потому что информация была нужна. Подходят jo и tāpēc ka.'),
 'Ja būs nepieciešams, es pārbaudīšu datus.': ('Союз ja («если») вводит условие.', '«Если понадобится» — условие, поэтому ja («если»).'),
 'Informācija ir gatava, bet fails vēl nav nosūtīts.': ('Союз bet («но, а») выражает противопоставление.', 'Две части предложения противопоставлены: информация готова, но файл не отправлен.'),
 'Darbinieks, kurš sagatavoja failu, ir birojā.': ('Форму kurš выбирают по роли в придаточном предложении.', 'В придаточном darbinieks — тот, кто делает действие («кто подготовил?»), значит именительный: kurš (допустимо и kas).'),
 'Dokumentu, kuru es nosūtīju, pārbaudīja kolēģis.': ('Форму kurš выбирают по роли в придаточном предложении.', 'Es nosūtīju ko? — dokumentu. В придаточном это прямое дополнение → винительный: kuru (допустимо и ko).'),
 'Uzņēmums, kurā es strādāju, atrodas Rīgā.': ('Форму kurš выбирают по роли в придаточном предложении.', 'Strādāt kur? — uzņēmumā. Место → местный падеж: kurā (допустимо и kur).'),
 '1 klients': ('С числом 1 существительное стоит в единственном числе.', 'Число 1 — это один предмет, поэтому «1 klients».'),
 '2 klienti': ('С числами 2–9 существительное стоит во мн. числе именительного падежа.', 'Число 2 входит в группу 2–9 → klienti (мн. ч., именительный).'),
 '5 klienti': ('С числами 2–9 существительное стоит во мн. числе именительного падежа.', 'Число 5 входит в группу 2–9 → klienti. Формы klientu (родительный мн.) и klientus (винительный мн.) здесь не подходят.'),
 '10 klientu': ('С числом 10 и больше существительное стоит во мн. числе родительного падежа.', 'Число 10 — группа «10 и больше» → klientu (мн. ч., родительный).'),
 'pārbaudīts dokuments': ('Причастие на -ts/-ta описывает предмет по результату действия («проверенный»).', 'Pārbaudīts — причастие. Остальные формы: pārbaudīt — инфинитив, pārbaude — существительное «проверка», pārbaudu — «я проверяю».'),
 'Pārbaudot dokumentu, es pamanīju kļūdu.': ('Форма на -ot показывает действие, происходящее одновременно с главным.', '«Проверяя документ, я заметил ошибку» — два действия происходят одновременно, первое выражено формой pārbaudot.'),
 'Dokuments tiek pārbaudīts.': ('Страдательный залог: tikt + причастие.', 'Документ сам не проверяет — его проверяют. Tiek + pārbaudīts (причастие в роде и числе подлежащего).'),
 'Dati tika pārbaudīti vakar.': ('Страдательный залог: tikt + причастие; время показывает tikt.', 'Vakar → прошедшее → tika. Dati — мн. ч., муж. р. → причастие pārbaudīti.'),
 'Jaunais klients jau ir ieradies.': ('Определённая форма прилагательного указывает на конкретный, известный предмет.', 'Клиент конкретный, уже известный («тот самый новый клиент») → jaunais. Jauns klients — «какой-то новый клиент».'),
 'Es gaidu jauno klientu.': ('Определённая форма прилагательного указывает на конкретный, известный предмет.', 'Клиент конкретный и известный → определённая форма. В винительном ед. муж. рода она оканчивается на -o: jauno.'),
 'Lūdzu, atsūtiet informāciju.': ('В деловой переписке выбирай вариант вежливый, ясный и нейтральный.', 'Первый вариант короткий, вежливый и нейтральный. Другие слишком длинные и неуверенные, фамильярные или сленговые.'),
 'Lūdzu, uzrakstiet man, ja būs jautājumi.': ('Вежливая просьба на «вы» — повелительное наклонение на -iet.', 'После «Lūdzu» обращаемся на «Jūs»: uzrakstīt → uzrakstiet. Допустимы и близкие по смыслу rakstiet, atrakstiet.'),
 'Ja informācija būs vajadzīga, es to nosūtīšu.': ('Условие относится к будущему, поэтому и в условии, и в главной части — будущее время.', '«Ja … būs vajadzīga … es nosūtīšu»: обе части о будущем. Допустимо и atsūtīšu.'),
 'Es strādāju šajā uzņēmumā, kurā vadu e‑komercijas projektu.': ('Интегрированное задание: место (местный падеж) + форма глагола для лица.', 'Šajā uzņēmumā — местный падеж («где?»). Kurā — тоже местный («в котором»). С подлежащим «es» глагол vadīt — vadu.'),
}


# Одинаковый текст-пример бывает у готового задания одной темы и у генератора другой темы: разбор берём только при совпадении темы.
SEED_TOPIC = {row[6]: row[0] for row in SEEDS}


def _seed_en():
    return dict(zip(SEED_RU, EN.SEED_EN))


def explain(e):
    """e — dict/sqlite3.Row упражнения. Всегда возвращает словарь с ключами rule, why, check, known (на языке интерфейса)."""
    try: e = dict(e)
    except Exception: e = {}
    en = lang() == 'en'
    tid = int(e.get('topic_id') or 0)
    out = {'rule': (EN.TOPIC_RULE_EN if en else TOPIC_RULE_RU).get(tid, ''), 'why': '', 'check': (EN.HOW_EN if en else HOW_RU).get(tid, ''), 'known': False}
    try:
        ex = (e.get('example') or '').strip()
        if ex in SEED_RU and SEED_TOPIC.get(ex) == tid:
            out['rule'], out['why'] = (_seed_en() if en else SEED_RU)[ex]; out['known'] = True; return out
        fn = TOPIC_FN.get(tid)
        if fn:
            r = fn(e)
            if r: out['rule'], out['why'] = r; out['known'] = True
    except Exception:
        pass
    return out
