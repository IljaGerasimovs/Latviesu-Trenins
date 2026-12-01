# -*- coding: utf-8 -*-
"""Extended lexicon (v2.4). Forms come from regular paradigms (+ explicit irregular
genitive plurals) and are verified by test_lexicon.py. Extends content.NOUNS/ADJ/VERBS in place."""
import content

def _m(stem, ru, nom_end='s', person=False):
    nom = stem + nom_end
    return (ru, 'vīriešu', [nom, stem+'a', stem+'am', stem+'u', stem+'ā', stem+'!'],
            [stem+'i', stem+'u', stem+'iem', stem+'us', stem+'os', stem+'i!'])
def _f4(stem, ru):
    return (ru, 'sieviešu', [stem+'a', stem+'as', stem+'ai', stem+'u', stem+'ā', stem+'a!'],
            [stem+'as', stem+'u', stem+'ām', stem+'as', stem+'ās', stem+'as!'])
def _f5(stem, ru, gen_pl):
    return (ru, 'sieviešu', [stem+'e', stem+'es', stem+'ei', stem+'i', stem+'ē', stem+'e!'],
            [stem+'es', gen_pl, stem+'ēm', stem+'es', stem+'ēs', stem+'es!'])

NEW_NOUNS = {
 'galds': _m('gald', 'стол'), 'datums': _m('datum', 'дата'), 'pasūtījums': _m('pasūtījum', 'заказ'),
 'piedāvājums': _m('piedāvājum', 'предложение'), 'apraksts': _m('aprakst', 'описание'), 'pārskats': _m('pārskat', 'отчёт'),
 'e-pasts': _m('e-past', 'электронное письмо'), 'grafiks': _m('grafik', 'график'), 'attēls': _m('attēl', 'изображение'),
 'produkts': _m('produkt', 'продукт, товар'), 'katalogs': _m('katalog', 'каталог'), 'dators': _m('dator', 'компьютер'),
 'birojs': _m('biroj', 'офис'), 'veikals': _m('veikal', 'магазин'), 'termiņš': _m('termiņ', 'срок', 'š'), 'vārds': _m('vārd', 'имя, слово'),
 'vadītājs': _m('vadītāj', 'руководитель', person=True), 'direktors': _m('direktor', 'директор', person=True),
 'kolēģis': ('коллега', 'vīriešu', ['kolēģis','kolēģa','kolēģim','kolēģi','kolēģī','kolēģi!'], ['kolēģi','kolēģu','kolēģiem','kolēģus','kolēģos','kolēģi!']),
 'noliktava': _f4('noliktav', 'склад'), 'programma': _f4('programm', 'программа'), 'tabula': _f4('tabul', 'таблица'),
 'mājaslapa': _f4('mājaslap', 'сайт'), 'saruna': _f4('sarun', 'разговор'), 'problēma': _f4('problēm', 'проблема'),
 'garantija': _f4('garantij', 'гарантия'), 'cena': _f4('cen', 'цена'),
 'prece': _f5('prec', 'товар', 'preču'), 'sapulce': _f5('sapulc', 'собрание', 'sapulču'), 'atbilde': _f5('atbild', 'ответ', 'atbilžu'),
 'vakance': _f5('vakanc', 'вакансия', 'vakanču'), 'vēstule': _f5('vēstul', 'письмо', 'vēstuļu'), 'atlaide': _f5('atlaid', 'скидка', 'atlaižu'),
 'adrese': _f5('adres', 'адрес', 'adrešu'), 'pārbaude': _f5('pārbaud', 'проверка', 'pārbaužu'),
 # everyday / family words (regular paradigms, voc. per e-pupa style)
 'tēvs': _m('tēv', 'отец', person=True), 'dēls': _m('dēl', 'сын', person=True), 'draugs': _m('draug', 'друг', person=True),
 'skolotājs': _m('skolotāj', 'учитель', person=True), 'students': _m('student', 'студент', person=True), 'ārsts': _m('ārst', 'врач', person=True),
 'pircējs': _m('pircēj', 'покупатель', person=True), 'pārdevējs': _m('pārdevēj', 'продавец', person=True),
 'gads': _m('gad', 'год'), 'krēsls': _m('krēsl', 'стул'), 'telefons': _m('telefon', 'телефон'), 'maksājums': _m('maksājum', 'платёж'),
 'līgums': _m('līgum', 'договор'), 'saraksts': _m('sarakst', 'список'),
 'māsa': _f4('mās', 'сестра'), 'meita': _f4('meit', 'дочь'), 'māja': _f4('māj', 'дом'), 'istaba': _f4('istab', 'комната'), 'iela': _f4('iel', 'улица'),
 'diena': _f4('dien', 'день'), 'nedēļa': _f4('nedēļ', 'неделя'), 'nauda': _f4('naud', 'деньги'), 'vieta': _f4('viet', 'место'),
 'pilsēta': _f4('pilsēt', 'город'), 'grāmata': _f4('grāmat', 'книга'),
 'māte': _f5('māt', 'мать', 'māšu'), 'draudzene': _f5('draudzen', 'подруга', 'draudzeņu'),
}
NEW_NOUNS['māte'][2][5] = 'māt!'
for _k, _v in NEW_NOUNS.items(): content.NOUNS.setdefault(_k, _v)
for _k, (_ru, _g, _sg, _pl) in content.NOUNS.items():   # same rule for the original nouns: V. sg. = stem (gald!, klient!)
    if _g == 'vīriešu' and _sg[0][-1] in 'sš' and _sg[0] != _sg[5][:-1] + _sg[0][-1] and _sg[5] == _sg[0] + '!': _sg[5] = _sg[0][:-1] + '!'

GROUPS = {
 'pers': ['klients','piegādātājs','darbinieks','kolēģis','vadītājs','direktors'],
 'place': ['uzņēmums','birojs','veikals','noliktava'],
 'event': ['sapulce','saruna','pārbaude'],
 'abs': ['laiks','informācija','atbilde','problēma'],
 'cont': ['tabula','dokuments','fails','katalogs','programma','mājaslapa'],
 'thing': ['dokuments','fails','rēķins','pasūtījums','piedāvājums','ziņa','vēstule','pārskats','apraksts','tabula','e-pasts','attēls','grafiks',
           'produkts','katalogs','projekts','prece','programma','mājaslapa','cena','garantija','atlaide','vakance','adrese','termiņš','datums'],
}

def _reg(inf, kind):
    if kind == 'a':   s = inf[:-1]; pr = [s+'ju', s, s, s+'jam', s+'jat', s];             pa = [s+'ju', s+'ji', s+'ja', s+'jām', s+'jāt', s+'ja']; fu = [s+'šu', s+'si', s+'s', s+'sim', s+'siet', s+'s']
    elif kind == 'o': s = inf[:-2]; pr = [s+'oju', s+'o', s+'o', s+'ojam', s+'ojat', s+'o']; pa = [s+'oju', s+'oji', s+'oja', s+'ojām', s+'ojāt', s+'oja']; fu = [s+'ošu', s+'osi', s+'os', s+'osim', s+'osiet', s+'os']
    elif kind == 'e': s = inf[:-2]; pr = [s+'ēju', s+'ē', s+'ē', s+'ējam', s+'ējat', s+'ē']; pa = [s+'ēju', s+'ēji', s+'ēja', s+'ējām', s+'ējāt', s+'ēja']; fu = [s+'ēšu', s+'ēsi', s+'ēs', s+'ēsim', s+'ēsiet', s+'ēs']
    else:             s = inf[:-2]; pr = [s+'u', s+'i', s+'a', s+'ām', s+'āt', s+'a'];  pa = [s+'īju', s+'īji', s+'īja', s+'ījām', s+'ījāt', s+'īja']; fu = [s+'īšu', s+'īsi', s+'īs', s+'īsim', s+'īsiet', s+'īs']
    return pr, pa, fu
def _v(inf, ru, kind):
    pr, pa, fu = _reg(inf, kind); return {'ru': ru, 'present': pr, 'past': pa, 'future': fu}
REG = {'a': ['saglabāt','apstrādāt','domāt','maksāt'], 'o': ['sagatavot','izveidot','atjaunot','labot','izlabot','pievienot','plānot','veidot','dzīvot'],
       'e': ['meklēt','rediģēt','analizēt','organizēt'], 'i': ['lasīt','aizpildīt','ievadīt','zvanīt','piezvanīt','nosūtīt','atsūtīt','pārbaudīt','rakstīt','gaidīt','vadīt']}
RU = {'saglabāt':'сохранять','apstrādāt':'обрабатывать','sagatavot':'подготавливать','izveidot':'создавать','atjaunot':'обновлять','labot':'исправлять','izlabot':'исправить','atsūtīt':'прислать','domāt':'думать','maksāt':'платить','dzīvot':'жить',
      'pievienot':'добавлять','plānot':'планировать','veidot':'создавать, формировать','meklēt':'искать','rediģēt':'редактировать','analizēt':'анализировать',
      'organizēt':'организовывать','lasīt':'читать','aizpildīt':'заполнять','ievadīt':'вводить','zvanīt':'звонить','piezvanīt':'позвонить','nosūtīt':'отправлять',
      'pārbaudīt':'проверять','rakstīt':'писать','gaidīt':'ждать','vadīt':'вести, руководить'}
_p = lambda *f: list(f)
NEW_VERBS = {k: _v(k, RU[k], kind) for kind, ks in REG.items() for k in ks}
NEW_VERBS['palīdzēt'] = {'ru':'помогать','present':_p('palīdzu','palīdzi','palīdz','palīdzam','palīdzat','palīdz'),
  'past':_p('palīdzēju','palīdzēji','palīdzēja','palīdzējām','palīdzējāt','palīdzēja'),'future':_p('palīdzēšu','palīdzēsi','palīdzēs','palīdzēsim','palīdzēsiet','palīdzēs')}
NEW_VERBS['atbildēt'] = {'ru':'отвечать','present':_p('atbildu','atbildi','atbild','atbildam','atbildat','atbild'),
  'past':_p('atbildēju','atbildēji','atbildēja','atbildējām','atbildējāt','atbildēja'),'future':_p('atbildēšu','atbildēsi','atbildēs','atbildēsim','atbildēsiet','atbildēs')}
def _e1(inf, ru, p3):   # -ēt verbs with short present (redzu, redzi, redz ...)
    s = inf[:-2]; fu = [s+'ēšu', s+'ēsi', s+'ēs', s+'ēsim', s+'ēsiet', s+'ēs']; pa = [s+'ēju', s+'ēji', s+'ēja', s+'ējām', s+'ējāt', s+'ēja']
    return {'ru': ru, 'present': [p3+'u', p3+'i', p3, p3+'am', p3+'at', p3], 'past': pa, 'future': fu}
for _inf, _ru, _p3 in (('redzēt', 'видеть', 'redz'), ('dzirdēt', 'слышать', 'dzird'), ('gribēt', 'хотеть', 'grib'), ('varēt', 'мочь', 'var')):
    NEW_VERBS[_inf] = _e1(_inf, _ru, _p3)
NEW_VERBS['būt'] = {'ru': 'быть', 'present': _p('esmu','esi','ir','esam','esat','ir'), 'past': _p('biju','biji','bija','bijām','bijāt','bija'), 'future': _p('būšu','būsi','būs','būsim','būsiet','būs')}
NEW_VERBS['iet'] = {'ru': 'идти', 'present': _p('eju','ej','iet','ejam','ejat','iet'), 'past': _p('gāju','gāji','gāja','gājām','gājāt','gāja'), 'future': _p('iešu','iesi','ies','iesim','iesiet','ies')}
NEW_VERBS['zināt'] = {'ru': 'знать', 'present': _p('zinu','zini','zina','zinām','zināt','zina'), 'past': _p('zināju','zināji','zināja','zinājām','zinājāt','zināja'), 'future': _p('zināšu','zināsi','zinās','zināsim','zināsiet','zinās')}
NEW_VERBS['pirkt'] = {'ru': 'покупать', 'present': _p('pērku','pērc','pērk','pērkam','pērkat','pērk'), 'past': _p('pirku','pirki','pirka','pirkām','pirkāt','pirka'), 'future': _p('pirkšu','pirksi','pirks','pirksim','pirksiet','pirks')}
for _k, _v2 in NEW_VERBS.items(): content.VERBS.setdefault(_k, _v2)

# verb -> accusative objects that make a natural sentence
VERB_OBJ = {
 'pārbaudīt':['dokuments','fails','rēķins','pasūtījums','piedāvājums','pārskats','tabula','informācija','cena','e-pasts'],
 'nosūtīt':['dokuments','fails','rēķins','piedāvājums','vēstule','e-pasts','pārskats','ziņa','attēls'],
 'rakstīt':['vēstule','ziņa','apraksts','pārskats','e-pasts'], 'lasīt':['vēstule','ziņa','pārskats','apraksts','e-pasts','dokuments'],
 'sagatavot':['dokuments','piedāvājums','pārskats','apraksts','rēķins','tabula'], 'izveidot':['tabula','mājaslapa','katalogs','pārskats','grafiks','dokuments'],
 'atjaunot':['katalogs','mājaslapa','cena','tabula','apraksts'], 'aizpildīt':['tabula','dokuments','pasūtījums'],
 'saglabāt':['fails','dokuments','tabula','attēls'], 'apstrādāt':['pasūtījums','attēls','informācija','e-pasts'],
 'analizēt':['informācija','pārskats','kļūda','problēma','cena'], 'labot':['kļūda','apraksts','dokuments','tabula'],
 'pievienot':['fails','tabula','attēls','dokuments'], 'rediģēt':['apraksts','attēls','dokuments','tabula'],
 'meklēt':['informācija','dokuments','fails','kļūda','vakance'], 'atrast':['dokuments','fails','kļūda','informācija','vakance'],
 'gaidīt':['atbilde','klients','vēstule','piegādātājs'], 'vadīt':['projekts','sapulce','uzņēmums'], 'plānot':['sapulce','projekts','darbs'],
 'organizēt':['sapulce','darbs'], 'izlabot':['kļūda','apraksts','dokuments','tabula'], 'atsūtīt':['dokuments','fails','rēķins','piedāvājums','pārskats'], 'ievadīt':['cena','informācija','datums','vārds'], 'veidot':['apraksts','katalogs','tabula','mājaslapa','grafiks'],
}
DAT_VERBS = ['zvanīt','piezvanīt','atbildēt','palīdzēt','rakstīt']
TAILS = {'strādāt':['birojā','uzņēmumā','veikalā','noliktavā','no mājām','projektā'],
         'runāt':['ar klientu','ar kolēģi','ar vadītāju','ar direktoru','par projektu','par cenu','par problēmu','par termiņu']}
# verb -> (passive participle m.sg, f.sg, gerund in -ot)
PARTICIPLES = {'pārbaudīt':('pārbaudīts','pārbaudīta','pārbaudot'),'nosūtīt':('nosūtīts','nosūtīta','nosūtot'),'sagatavot':('sagatavots','sagatavota','sagatavojot'),
 'izveidot':('izveidots','izveidota','izveidojot'),'atjaunot':('atjaunots','atjaunota','atjaunojot'),'aizpildīt':('aizpildīts','aizpildīta','aizpildot'),
 'saglabāt':('saglabāts','saglabāta','saglabājot'),'apstrādāt':('apstrādāts','apstrādāta','apstrādājot'),'rakstīt':('rakstīts','rakstīta','rakstot'),
 'lasīt':('lasīts','lasīta','lasot'),'labot':('labots','labota','labojot'),'izlabot':('izlabots','izlabota','izlabojot'),'atsūtīt':('atsūtīts','atsūtīta','atsūtot'),'pievienot':('pievienots','pievienota','pievienojot'),
 'analizēt':('analizēts','analizēta','analizējot'),'rediģēt':('rediģēts','rediģēta','rediģējot')}

def _adj(stem, ru, nom_end='s'):
    s = stem
    return {'ru': ru,
     'm': [s+nom_end, s+'a', s+'am', s+'u', s+'ā', s+'ais'], 'p': [s+'i', s+'u', s+'iem', s+'us', s+'os', s+'ie'],
     'f': [s+'a', s+'as', s+'ai', s+'u', s+'ā', s+'ā'], 'fp': [s+'as', s+'u', s+'ām', s+'as', s+'ās', s+'ās'],
     'dm': [s+'ais', s+'ā', s+'ajam', s+'o', s+'ajā'], 'dp': [s+'ie', s+'o', s+'ajiem', s+'os', s+'ajos'],
     'df': [s+'ā', s+'ās', s+'ajai', s+'o', s+'ajā'], 'dfp': [s+'ās', s+'o', s+'ajām', s+'ās', s+'ajās']}
ADJ_STEMS = {'jauns':('jaun','новый'),'labs':('lab','хороший'),'svarīgs':('svarīg','важный'),'konkrēts':('konkrēt','конкретный'),'liels':('liel','большой'),
 'precīzs':('precīz','точный'),'kvalitatīvs':('kvalitatīv','качественный'),'pieejams':('pieejam','доступный'),'nepieciešams':('nepieciešam','необходимый'),
 'vajadzīgs':('vajadzīg','нужный'),'skaidrs':('skaidr','ясный'),'pareizs':('pareiz','правильный')}
for _k, (_s, _ru) in ADJ_STEMS.items():
    d = _adj(_s, _ru)
    if _k in content.ADJ: content.ADJ[_k].update({x: y for x, y in d.items() if x not in ('ru','m','p')})
    else: content.ADJ[_k] = d
ADJ_THING = ['jauns','labs','svarīgs','liels','precīzs','kvalitatīvs','pieejams','nepieciešams','vajadzīgs','skaidrs','pareizs','konkrēts']
ADJ_PERS = ['jauns','labs','svarīgs','liels']

# --- v2.7.2: extended dictionary (generated by tools/build_vocab.py from Tezaurs morphology, see vocab_x.py). ---
# These words go to the dictionary and word cards only. Exercise generators use the pools above and never touch them.
import vocab_x  # noqa: E402
for _k, _v in vocab_x.NOUNS_X.items(): content.NOUNS.setdefault(_k, _v)
for _k, _v in vocab_x.ADJ_X.items(): content.ADJ.setdefault(_k, _v)
for _k, _v in vocab_x.VERBS_X.items(): content.VERBS.setdefault(_k, _v)
