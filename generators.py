# -*- coding: utf-8 -*-
"""Exercise generators for all 18 topics (pure Python, no Qt - fully testable).
generate(tid) -> dict(question, correct, why, rule, example, skill, difficulty, etype, options)
`correct` may hold alternatives separated by '|'. Recently shown questions are not repeated."""
import random, re
from content import NOUNS, ADJ, VERBS
import lexicon as L
import semantics as SEM
from data_lvtb import LVTB_PREP

G = L.GROUPS
PERSONS = ['es', 'tu', 'viņš/viņa', 'mēs', 'jūs', 'viņi/viņas']
SUBJ = [('Es', 0), ('Tu', 1), ('Viņš', 2), ('Viņa', 2), ('Mēs', 3), ('Jūs', 4), ('Viņi', 5), ('Viņas', 5)]
BUT = ['esmu', 'esi', 'ir', 'esam', 'esat', 'ir']
DATPRON = ['man', 'tev', 'viņam', 'mums', 'jums', 'viņiem']
CASE_I = {'nom': 0, 'gen': 1, 'dat': 2, 'acc': 3, 'loc': 4}
_RECENT = {}

def nf(lemma, case, pl=False): return NOUNS[lemma][3 if pl else 2][CASE_I[case]]
def gender(lemma): return 'f' if NOUNS[lemma][1] == 'sieviešu' else 'm'
def af(adj, lemma, case, pl=False, definite=False):
    g = gender(lemma); a = ADJ[adj]
    if definite: return a[{('m', 0): 'dm', ('m', 1): 'dp', ('f', 0): 'df', ('f', 1): 'dfp'}[(g, int(pl))]][CASE_I[case]]
    return a[{('m', 0): 'm', ('m', 1): 'p', ('f', 0): 'f', ('f', 1): 'fp'}[(g, int(pl))]][CASE_I[case]]
def tail(verb, rng):
    """Complete natural predicate tail for a verb (accusative object, adverbial, ...)."""
    if verb in L.TAILS: return rng.choice(L.TAILS[verb])
    return nf(rng.choice(L.VERB_OBJ[verb]), 'acc')
def imperative(verb): p = VERBS[verb]['present'][4]; return p[:-2] + 'iet'
def cap(s): return s[0].upper() + s[1:]
def ex_of(q, c):
    """Example sentence = question with the blank filled and the (hint) removed."""
    return re.sub(r'\s*\([^()]*\)\s*([.?!]?)\s*$', r'\1', q.replace('___', c)).strip()
def mk(tid, q, c, why, rule, ex, skill, diff=1, etype='text', options=None):
    return {'topic_id': tid, 'etype': etype, 'question': q, 'correct': c, 'why': why, 'rule': rule, 'example': ex, 'skill': skill,
            'difficulty': diff, 'options': options}

PREP_POOL = [('Es eju ___ biroju.', 'uz', 'в'), ('Es saņēmu informāciju ___ klienta.', 'no', 'от'), ('Mēs runājām ___ projektu.', 'par', 'о'),
 ('Es runāju ___ klientu.', 'ar', 'с'), ('Dokumenti ir ___ galda.', 'uz', 'на'), ('Es sēžu ___ galda.', 'pie', 'у, за'),
 ('Mēs sākam sapulci ___ klienta.', 'bez', 'без'), ('Es piezvanīšu ___ sapulces.', 'pēc', 'после'), ('Es atbildēšu ___ sapulces.', 'pirms', 'до'),
 ('Es atgriezos ___ darba.', 'no', 'с, из'), ('Kafija ___ pienu ir garšīga.', 'ar', 'с'), ('Es dzeru tēju ___ cukura.', 'bez', 'без'),
 ('Mēs runājām ___ tālruni.', 'pa', 'по (телефону)'), ('Es šeit strādāju ___ 2020. gada.', 'kopš', 'с (какого времени)'),
 ('Es palikšu birojā ___ sešiem.', 'līdz', 'до'), ('Es ceru ___ labu rezultātu.', 'uz', 'надеяться на'), ('Es gaidu atbildi ___ klienta.', 'no', 'от'),
 ('Es maksāju ___ karti.', 'ar', 'картой, чем'), ('Es interesējos ___ jūsu piedāvājumu.', 'par', 'интересоваться чем'), ('Es rūpējos ___ klientu.', 'par', 'заботиться о'),
 ('Paldies ___ atbildi.', 'par', 'за'), ('Es atvainojos ___ kavēšanos.', 'par', 'за'), ('Es esmu sapulcē ___ klientu.', 'ar', 'с')]
PREP_FRAMES = [('ar', 'acc', 'Es runāju ar ___ ({l}).', 'pers', 'ar + instrumentālis (ед. ч. = форма акузатива)'),
 ('bez', 'gen', 'Mēs sākam sapulci bez ___ ({l}).', 'pers', 'bez + ģenitīvs'), ('no', 'gen', 'Es saņēmu ziņu no ___ ({l}).', 'pers', 'no + ģenitīvs'),
 ('par', 'acc', 'Mēs runājām par ___ ({l}).', ['projekts', 'cena', 'problēma', 'termiņš', 'pasūtījums', 'piedāvājums', 'garantija'], 'par + akuzatīvs'),
 ('uz', 'acc', 'Es eju uz ___ ({l}).', G['place'] + ['sapulce'], 'uz «куда» + akuzatīvs'),
 ('pie', 'gen', 'Es esmu pie ___ ({l}).', G['place'] + ['galds', 'dators'], 'pie + ģenitīvs'),
 ('pēc', 'gen', 'Es piezvanīšu pēc ___ ({l}).', 'event', 'pēc + ģenitīvs'), ('pirms', 'gen', 'Es atbildēšu pirms ___ ({l}).', 'event', 'pirms + ģenitīvs'),
 ('uz', 'gen', 'Fails ir uz ___ ({l}).', ['galds', 'dators'], 'uz «на» (где?) + ģenitīvs')]
LAI_POOL = ['Es pārbaudīju failu, ___ atrastu kļūdu.', 'Es uzrakstīju e-pastu, ___ klients saņemtu informāciju.', 'Es pievienoju tabulu, ___ viss būtu skaidrs.',
 'Mēs atjaunojām mājaslapu, ___ klientiem būtu ērtāk.', 'Es zvanīju piegādātājam, ___ uzzinātu termiņu.', 'Es saglabāju failu, ___ nezaudētu datus.',
 'Es pierakstīju datumu, ___ neaizmirstu.', 'Mēs pārbaudām cenas, ___ tās būtu pareizas.', 'Es pievienoju attēlu, ___ apraksts būtu skaidrāks.',
 'Viņš atnāca agri, ___ sagatavotu telpu.', 'Es izdrukāju dokumentu, ___ varētu to parakstīt.', 'Mēs sagatavojām prezentāciju, ___ klients redzētu piedāvājumu.']
CONJ_POOL = [('Es nosūtīju failu, ___ informācija bija vajadzīga.', 'jo|tāpēc ka', 'iemesls'), ('Es nosūtīšu failu, ___ būs nepieciešams.', 'ja', 'nosacījums'),
 ('Es nosūtīju failu, ___ saņēmu jūsu e-pastu.', 'kad', 'laiks'), ('Informācija ir gatava, ___ fails vēl nav nosūtīts.', 'bet', 'pretstats'),
 ('Es palikšu birojā, ___ pabeigšu darbu.', 'kamēr', 'laiks'), ('Man patīk šis darbs, ___ tas ir daudzveidīgs.', 'jo|tāpēc ka', 'iemesls'),
 ('Es zinu, ___ klientam ir jautājums.', 'ka', 'satura teikums'), ('Es nevaru atbildēt, ___ man nav informācijas.', 'jo|tāpēc ka', 'iemesls'),
 ('Mēs atjaunosim cenas, ___ saņemsim jauno cenrādi.', 'kad', 'laiks'), ('Fails ir gatavs, ___ tabulā vēl ir kļūda.', 'bet', 'pretstats'),
 ('Es strādāju no mājām, ___ šodien ir slikts laiks.', 'jo|tāpēc ka', 'iemesls'), ('Es nosūtīšu rēķinu, ___ saņemšu datus.', 'tiklīdz|kad', 'laiks'),
 ('Es ieradīšos, ___ būs laiks.', 'ja', 'nosacījums')]
REL_POOL = [('Darbinieks, ___ sagatavoja failu, ir birojā.', 'kurš|kas'), ('Dokuments, ___ es nosūtīju, ir pareizs.', 'kuru|ko'),
 ('Uzņēmums, ___ es strādāju, atrodas Rīgā.', 'kurā|kur'), ('Klients, ___ es zvanīju, jau atbildēja.', 'kuram'),
 ('Fails, ___ atrodas serverī, ir jauns.', 'kas|kurš'), ('Vadītājs, ___ es rakstīju e-pastu, vēl neatbild.', 'kuram'),
 ('Darbinieks, ar ___ es runāju, strādā birojā.', 'kuru'), ('Birojs, ___ mēs strādājam, ir jauns.', 'kurā|kur'),
 ('Klients, ___ es gaidu, vēl nav ieradies.', 'kuru|ko'), ('Piegādātājs, no ___ mēs saņēmām preces, atrodas Rīgā.', 'kura'),
 ('Rēķins, ___ mēs saņēmām vakar, ir pareizs.', 'kuru|ko'), ('Kolēģis, ___ ir sagatavojis pārskatu, šodien nestrādā.', 'kurš|kas'),
 ('Veikals, ___ atrodas netālu no biroja, ir atvērts.', 'kas|kurš')]
STYLE_POOL = [('Pieklājīgs lūgums klientam:', ['Lūdzu, atsūtiet failu.', 'Atsūti failu!', 'Man vajag failu tagad.', 'Dod failu!']),
 ('Sākums e-pastam klientam:', ['Labdien!', 'Čau!', 'Ei!', 'Sveikulīt!']), ('E-pasta beigas klientam:', ['Ar cieņu,', 'Atā!', 'Bučas,', 'Nu tad čau,']),
 ('Atvainošanās par kavēšanos:', ['Atvainojiet par kavēšanos.', 'Sorry, nesanāca.', 'Nu kas tad, kavējos.', 'Es nevarēju, tāpēc.']),
 ('Pateicība klientam:', ['Paldies par jūsu atbildi.', 'Ok, paldies.', 'Nu paldies.', 'Kaut kā atbildējāt.']),
 ('Informācija vēl nav gatava:', ['Informācija būs pieejama rīt.', 'Vēl nav, gaidiet.', 'Neesmu to izdarījis.', 'Nezinu.']),
 ('Lūgums precizēt termiņu:', ['Vai varat, lūdzu, precizēt termiņu?', 'Kāds termiņš?!', 'Pasaki termiņu.', 'Termiņš kāds?']),
 ('Apstiprinājums sapulcei:', ['Apstiprinu, ka piedalīšos sapulcē.', 'Būšu.', 'Nu labi, būšu tur.', 'Okei, būšu.']),
 ('Lūgums kolēģim nosūtīt tabulu:', ['Vai vari, lūdzu, nosūtīt tabulu?', 'Sūti tabulu!', 'Man vajag tabulu, ātri.', 'Kur ir tā tabula?!']),
 ('Atbilde klientam par cenu:', ['Cena ir norādīta piedāvājumā.', 'Paskaties pats.', 'Tur viss rakstīts.', 'Nezinu, skaties.']),
 ('Pieklājīgs atteikums piedalīties:', ['Diemžēl es nevarēšu piedalīties.', 'Nē, neiešu.', 'Man nav laika.', 'Nevaru un viss.']),
 ('Atgādinājums par termiņu:', ['Atgādinu, ka termiņš ir rīt.', 'Kur tad ir fails?!', 'Ātrāk!', 'Termiņš beidzies, kāpēc nav?']),
 ('Jautājums par pasūtījuma statusu:', ['Vai varat pateikt, kāds ir pasūtījuma statuss?', 'Kur mans pasūtījums?!', 'Kāpēc tik ilgi?', 'Nu kur tas ir?']),
 ('E-pasta noslēgums klientam:', ['Ja ir jautājumi, lūdzu, sazinieties ar mums.', 'Ja kas, rakstiet.', 'Nu, tas arī viss.', 'Čau!'])]
STYLE_EXTRA = [
 ('Sākums e-pastam no rīta:', ['Labrīt!', 'Čau, kā iet?', 'Ei, klau!', 'Sveikulīt!']),
 ('Sākums e-pastam vakarā klientam:', ['Labvakar!', 'Čau!', 'Nu sveiks!', 'Ei!']),
 ('Pieklājīgs jautājums klientam telefonā:', ['Kā es varu Jums palīdzēt?', 'Ko vajag?', 'Nu, runā!', 'Ko tu gribi?']),
 ('Zvana sākums uzņēmumā:', ['Labdien, runā Ilja no uzņēmuma.', 'Nu, jā?', 'Klausos.', 'Kas tur?']),
 ('Pateicība par ātru atbildi:', ['Paldies par ātro atbildi.', 'Beidzot atbildējāt.', 'Nu ok.', 'Tā jau varēja.']),
 ('Pielikuma pieminēšana e-pastā:', ['Pielikumā atradīsiet piedāvājumu.', 'Skaties pielikumā.', 'Viss tur ir.', 'Atver failu.']),
 ('Atteikums, ja prece nav pieejama:', ['Diemžēl šī prece pašlaik nav pieejama.', 'Nav.', 'Neko nevaru darīt.', 'Nopērc citur.']),
 ('Solījums sazināties vēlāk:', ['Mēs sazināsimies ar Jums tuvākajā laikā.', 'Vēlāk uzzvanīsim.', 'Gaidiet.', 'Kad būs, tad būs.']),
 ('Atvainošanās par neērtībām:', ['Atvainojiet par sagādātajām neērtībām.', 'Nu sorry.', 'Tur nekas liels nav.', 'Tā gadās.']),
 ('Lūgums apstiprināt saņemšanu:', ['Lūdzu, apstipriniet, ka saņēmāt šo e-pastu.', 'Atbildi, ka dabūji.', 'Apstiprini!', 'Vai tu to redzēji?']),
 ('Piekrišana priekšlikumam:', ['Piekrītu Jūsu priekšlikumam.', 'Nu labi.', 'Lai nu ir.', 'Ok, lai būtu.']),
 ('Sanāksmes laika saskaņošana:', ['Kad Jums būtu ērti tikties?', 'Kad tu vari?', 'Nāc, kad gribi.', 'Pasaki laiku.']),
 ('Lūgums atkārtot informāciju:', ['Vai varat, lūdzu, atkārtot šo informāciju?', 'Ko?', 'Nesapratu, atkārto.', 'Vēlreiz!']),
 ('Uzmanīgs jautājums par kļūdu rēķinā:', ['Šķiet, rēķinā ir neprecizitāte. Vai varat to pārbaudīt?', 'Rēķins ir nepareizs!', 'Jūs kļūdījāties.', 'Kas tas par rēķinu?!']),
 ('Pieteikšanās vakancei:', ['Vēlos pieteikties vakancei.', 'Es gribu to darbu.', 'Man vajag darbu.', 'Ņemiet mani.']),
 ('Pateicība par uzaicinājumu uz interviju:', ['Paldies par uzaicinājumu uz interviju.', 'Ok, būšu.', 'Nu labi, atnākšu.', 'Interesanti.']),
 ('Jautājums par termiņu pēc piedāvājuma:', ['Līdz kuram datumam piedāvājums ir spēkā?', 'Cik ilgi tas der?', 'Kad beigsies?', 'Termiņš?']),
 ('Atbilde, ja nav informācijas:', ['Šobrīd man nav šīs informācijas, noskaidrošu un atbildēšu.', 'Nezinu.', 'Tas nav mans darbs.', 'Jautā citam.']),
 ('Lūgums atsūtīt rēķinu:', ['Lūdzu, nosūtiet rēķinu uz šo e-pasta adresi.', 'Sūtiet rēķinu!', 'Man vajag rēķinu tūlīt.', 'Kur ir rēķins?!']),
 ('Atgādinājums par neatbildētu e-pastu:', ['Atgādinu par savu iepriekšējo e-pastu.', 'Kāpēc neatbildat?', 'Atbildiet beidzot.', 'Vai jūs mani ignorējat?']),
 ('Piekrišana pārcelt sapulci:', ['Sapulces pārcelšana man ir pieņemama.', 'Okei, pārceļ.', 'Man vienalga.', 'Dari, kā gribi.']),
 ('Atteikums pieklājīgi:', ['Diemžēl šis piedāvājums mums neder.', 'Nē, tas ir slikts.', 'Tas ir bezjēdzīgi.', 'Nevajag.']),
 ('Informācija par pasūtījumu:', ['Jūsu pasūtījums ir nodots piegādei.', 'Pasūtījums aizgāja.', 'Tas jau ir ceļā, nu.', 'Nu tā, nosūtīts.']),
 ('Lūgums atbildēt līdz noteiktam laikam:', ['Lūdzu, atbildiet līdz piektdienai.', 'Atbildi ātrāk!', 'Gaidu tūlīt.', 'Neievilcini.']),
 ('Pateicība par sadarbību:', ['Paldies par sadarbību.', 'Nu viss, paldies.', 'Ok, čau.', 'Tad jau tiksimies.']),
 ('Oficiāls e-pasta noslēgums:', ['Ar cieņu,', 'Visu labu, čau!', 'Atā!', 'Nu pagaidām!']),
 ('Pieklājīgs jautājums kolēģim:', ['Vai drīkstu pajautāt, kā noritējusi sapulce?', 'Nu, kā tur bija?', 'Ko jūs tur darījāt?', 'Stāsti!']),
 ('Pārskata iesniegšana vadītājam:', ['Pārskats ir sagatavots un pievienots e-pastam.', 'Te ir tas pārskats.', 'Nu, pārskats.', 'Pārskats gatavs, skaties.']),
 ('Atbilde par kļūdu jūsu pusē:', ['Atvainojamies par kļūdu, mēs to izlabosim.', 'Nu kļūda, gadās.', 'Tas nav mūsu vaina.', 'Sakārtosim vēlāk.']),
 ('Lūgums precizēt pasūtījuma adresi:', ['Lūdzu, precizējiet piegādes adresi.', 'Kur sūtīt?', 'Uzrakstiet adresi!', 'Adrese kāda?']),
 ('Sapulces uzsākšana:', ['Labdien, sāksim sapulci.', 'Nu, ko, sākam?', 'Tā, klusu!', 'Nu tad, kas tur.']),
 ('Atbilde klientam, kas jautā par garantiju:', ['Garantijas termiņš ir norādīts līgumā.', 'Tur jau rakstīts.', 'Garantijas nav.', 'Lasi līgumu.']),
 ('Pieklājīgs atgādinājums par maksājumu:', ['Pieklājīgi atgādinām par neapmaksāto rēķinu.', 'Samaksājiet beidzot!', 'Kad būs nauda?', 'Jūs esat parādā.']),
 ('Piedāvājums palīdzēt:', ['Ja nepieciešams, esmu gatavs palīdzēt.', 'Ja gribi, palīdzēšu.', 'Vari jautāt.', 'Nu, ja kas.']),
 ('Atbilde uz pateicību:', ['Lūdzu! Priecājamies palīdzēt.', 'Nav par ko.', 'Nu, ok.', 'Tā jau darbs.']),
]
STYLE_POOL += STYLE_EXTRA
TIMES = {'p': ['Vakar', 'Pagājušajā nedēļā', 'Pirms divām dienām', 'Pērn'], 'n': ['Šobrīd', 'Katru dienu', 'Tagad'], 'f': ['Rīt', 'Nākamajā nedēļā', 'Pēc stundas', 'Nākamgad']}
IMP_PAIRS = [('nosūtīt', ['dokuments', 'rēķins', 'piedāvājums', 'fails', 'pārskats']), ('atsūtīt', ['dokuments', 'fails', 'rēķins', 'piedāvājums', 'pārskats']),
 ('pārbaudīt', ['dokuments', 'rēķins', 'pasūtījums', 'piedāvājums', 'pārskats', 'tabula']), ('sagatavot', ['dokuments', 'piedāvājums', 'pārskats', 'apraksts', 'rēķins']),
 ('izlabot', ['kļūda', 'apraksts', 'dokuments', 'tabula']), ('aizpildīt', ['tabula', 'dokuments']), ('saglabāt', ['fails', 'dokuments']),
 ('pievienot', ['fails', 'attēls', 'dokuments']), ('atjaunot', ['cena', 'katalogs', 'apraksts', 'tabula']), ('izveidot', ['tabula', 'pārskats', 'grafiks'])]
BAD_ADJ = {'kļūda': {'pieejams', 'nepieciešams', 'vajadzīgs', 'kvalitatīvs', 'precīzs', 'pareizs'}, 'problēma': {'pieejams', 'nepieciešams', 'vajadzīgs', 'kvalitatīvs', 'precīzs', 'pareizs'},
 'vakance': {'pareizs', 'precīzs', 'kvalitatīvs'}, 'atlaide': {'pareizs', 'precīzs', 'kvalitatīvs'}, 'garantija': {'pareizs', 'precīzs'}, 'termiņš': {'kvalitatīvs', 'pieejams'},
 'datums': {'kvalitatīvs', 'pieejams'}, 'adrese': {'kvalitatīvs', 'pieejams'}}
def adj_for(r, lemma): return r.choice([a for a in L.ADJ_THING if a not in BAD_ADJ.get(lemma, ())])
IMP_VERBS = ['pārbaudīt','nosūtīt','sagatavot','izveidot','atjaunot','aizpildīt','saglabāt','pievienot','labot','rediģēt','atrast','meklēt','analizēt','apstrādāt','rakstīt']
TENSE = {'p': ('past', 'прошедшее'), 'n': ('present', 'настоящее'), 'f': ('future', 'будущее')}

def _verbs(rng, trans_only=False):
    return rng.choice(sorted(L.VERB_OBJ) if trans_only else sorted(set(L.VERB_OBJ) | set(L.TAILS)))

def g1(r):
    m = r.choice(['acc', 'acc', 'dat', 'loc', 'gen'])
    s, i = r.choice(SUBJ)
    if m == 'acc':
        v = _verbs(r, True); l = r.choice(L.VERB_OBJ[v]); c = nf(l, 'acc'); f = VERBS[v]['present'][i]
        return mk(1, f'{s} {f} ___ ({l}).', c, 'Darbības vārds šeit atbild uz jautājumu ko?', 'Akuzatīvs — ko?', f'{s} {f} {c}.', 'locījums')
    if m == 'dat':
        v = r.choice(L.DAT_VERBS); l = r.choice(G['pers']); c = nf(l, 'dat'); f = VERBS[v]['present'][i]
        return mk(1, f'{s} {f} ___ ({l}).', c, 'Šis darbības vārds prasa jautājumu kam?', 'Datīvs — kam?', f'{s} {f} {c}.', 'locījums')
    if m == 'loc':
        if r.random() < .5:
            l = r.choice(G['place']); f = VERBS['strādāt']['present'][i]; q = f'{s} {f} ___ ({l}).'; ex = f'{s} {f} {nf(l, "loc")}.'
        else:
            l = r.choice(G['place'] + ['sapulce']); f = BUT[i]; q = f'{s} {f} ___ ({l}).'; ex = f'{s} {f} {nf(l, "loc")}.'
        return mk(1, q, nf(l, 'loc'), 'Vietas nozīmē jautājam kur?', 'Lokatīvs — kur?', ex, 'locījums')
    fr = r.choice([('Šis ir ___ apraksts.', ['produkts', 'katalogs', 'projekts', 'uzņēmums', 'pasūtījums', 'veikals', 'piedāvājums']), ('Tā ir ___ adrese.', G['pers'] + G['place']),
                   ('Šis ir ___ rēķins.', ['klients', 'uzņēmums', 'piegādātājs']), ('Es atnāku no ___.', G['place'] + ['sapulce', 'klients']),
                   ('Man nav ___.', G['abs']), ('Mums nav ___.', G['abs'] + ['cena', 'termiņš', 'datums'])])
    l = r.choice(fr[1]); c = nf(l, 'gen')
    return mk(1, fr[0].replace('___', f'___ ({l})', 1), c, 'Šeit vajadzīgs ģenitīvs: kā? / nav ko?', 'Ģenitīvs — kā?', fr[0].replace('___', c), 'locījums')

def g2(r):
    k = r.choice(['nom', 'nom', 'acc', 'accpl', 'nompl', 'dat', 'loc', 'gen'])
    if k in ('nom', 'nompl', 'acc', 'accpl'):
        if k.startswith('acc'):
            v = _verbs(r, True); l = r.choice(L.VERB_OBJ[v]); a = adj_for(r, l); s, i = r.choice(SUBJ); pl = k == 'accpl'
            if pl and NOUNS[l][3][0] in ('', None): pl = False
            f = VERBS[v]['present'][i]; n = nf(l, 'acc', pl); c = af(a, l, 'acc', pl)
            return mk(2, f'{s} {f} ___ {n}. ({a})', c, f'{n} — akuzatīvs, {"daudzskaitlis" if pl else "vienskaitlis"}, {"sieviešu" if gender(l)=="f" else "vīriešu"} dzimte: īpašības vārds saskaņojas.', 'saskaņa', f'{s} {f} {c} {n}.', 'saskaņa')
        l = r.choice(G['thing']); a = adj_for(r, l); pl = k == 'nompl'; g = gender(l)
        dem = ('Tie' if g == 'm' else 'Tās') if pl else ('Šis' if g == 'm' else 'Šī'); n = nf(l, 'nom', pl); c = af(a, l, 'nom', pl)
        return mk(2, f'{dem} ir ___ {n}. ({a})', c, f'{n} — {"daudzskaitlis" if pl else "vienskaitlis"}, {"sieviešu" if g=="f" else "vīriešu"} dzimte, nominatīvs.', 'saskaņa', f'{dem} ir {c} {n}.', 'saskaņa')
    s, i = r.choice(SUBJ)
    if k == 'dat':
        a = r.choice(L.ADJ_PERS); l = r.choice(G['pers']); v = r.choice(L.DAT_VERBS); f = VERBS[v]['present'][i]; n = nf(l, 'dat'); c = af(a, l, 'dat')
        return mk(2, f'{s} {f} ___ {n}. ({a})', c, f'{n} — datīvs: īpašības vārdam jābūt datīvā.', 'saskaņa', f'{s} {f} {c} {n}.', 'saskaņa')
    if k == 'loc':
        a = r.choice(L.ADJ_PERS); l = r.choice(G['place']); f = VERBS['strādāt']['present'][i]; n = nf(l, 'loc'); c = af(a, l, 'loc')
        return mk(2, f'{s} {f} ___ {n}. ({a})', c, f'{n} — lokatīvs: īpašības vārdam jābūt lokatīvā.', 'saskaņa', f'{s} {f} {c} {n}.', 'saskaņa')
    # Frame «nav ___ N»: the adjective can only belong to N. (The old frame «Tā ir ___ N adrese» was ambiguous for feminine N:
    # both «jaunas kompānijas adrese» and «jauna kompānijas adrese» are correct Latvian.)
    a = r.choice(L.ADJ_PERS); l = r.choice(G['pers'] + G['place']); n = nf(l, 'gen'); c = af(a, l, 'gen'); fr = r.choice(['Šodien nav ___ {n}.', 'Mums nav ___ {n}.'])
    return mk(2, fr.format(n=n) + f' ({a})', c, f'{n} — ģenitīvs (pēc nav): īpašības vārdam jābūt ģenitīvā.', 'saskaņa', fr.format(n=n).replace('___', c), 'saskaņa')

CASE_LV = {'Gen': 'ģenitīvs', 'Acc': 'akuzatīvs'}; CASE_LOC = {'Gen': 'ģenitīvā', 'Acc': 'akuzatīvā'}
PREP_CASE = {'bez': 'Gen', 'no': 'Gen', 'pie': 'Gen', 'pēc': 'Gen', 'pirms': 'Gen', 'kopš': 'Gen', 'par': 'Acc', 'pret': 'Acc', 'caur': 'Acc'}

def g3_lvtb(r):
    """A real sentence from the LVTB treebank with the preposition blanked. The three wrong options all govern a DIFFERENT case than the
    noun that stands in the sentence, so they are ungrammatical by case alone and cannot be defended as 'also fine'."""
    sid, text, prep, case, noun = r.choice(LVTB_PREP)
    wrong = r.sample([p for p, c in sorted(PREP_CASE.items()) if c != case], 3); opts = r.sample([prep] + wrong, 4)
    q = text.replace(f' {prep} ', ' ___ ', 1) if f' {prep} ' in text else text
    return mk(3, q + ' (prievārds)', prep, f'«{prep}» + {CASE_LV[case]}: «{noun}» ir {CASE_LOC[case]}.',
              f'{prep} + {CASE_LV[case]} · LVTB (CC BY-SA 4.0)', text, 'prievārds+locījums', 2, 'choice', opts)

def g3(r):
    x = r.random()
    if x < .2: return g3_lvtb(r)
    if x < .4:
        s, p, h = r.choice(PREP_POOL)
        return mk(3, f'{s} ({h})', p, 'Prievārds nosaka nozīmi un locījumu.', f'{p} + locījums', s.replace('___', p), 'prievārds+locījums')
    p, case, tpl, pool, hint, plural = r.choice(SEM.FRAMES)      # typed-slot frames: the blank only receives nouns of a fitting semantic class
    l = r.choice([w for w in pool if NOUNS[w][3][0]] if plural else pool); c = nf(l, case, pl=plural)
    q = tpl.format(l=l)
    return mk(3, q, c, hint + '.', hint, ex_of(q, c), 'prievārds+locījums')

def g4(r):
    v = _verbs(r); s, i = r.choice(SUBJ); t = tail(v, r); c = VERBS[v]['present'][i]
    return mk(4, f'{s} ___ {t}. ({v})', c, f'{s} → {c}.', 'persona + tagadne', f'{s} {c} {t}.', 'konjugācija')

def g5(r):
    k = r.choice('pnf'); w = r.choice(TIMES[k]); v = _verbs(r); s, i = r.choice(SUBJ); t = tail(v, r); key, ru = TENSE[k]; c = VERBS[v][key][i]
    return mk(5, f'{w} {s.lower()} ___ {t}. ({v})', c, f'«{w}» → {ru} laiks: {c}.', f'{w.lower()} + {ru}', f'{w} {s.lower()} {c} {t}.', 'laiks')

def g6(r):
    if r.random() < .25:
        l = r.choice(G['abs'] + ['cena', 'termiņš', 'datums', 'sapulce']); tp = r.choice(['Man nav ___.', 'Mums nav ___.', 'Šodien nav ___.']); c = nf(l, 'gen')
        return mk(6, tp.replace('___', f'___ ({l})'), c, 'Pēc nav lieto ģenitīvu.', 'nav + ģenitīvs', tp.replace('___', c), 'noliegums')
    v = _verbs(r); s, i = r.choice(SUBJ); t = tail(v, r)
    if r.random() < .5:
        w = r.choice(TIMES['p']); c = 'ne' + VERBS[v]['past'][i]; q = f'{w} {s.lower()} ___ {t}. ({v}, noliegums)'; ex = f'{w} {s.lower()} {c} {t}.'
    else:
        c = 'ne' + VERBS[v]['present'][i]; q = f'{s} ___ {t}. ({v}, noliegums)'; ex = f'{s} {c} {t}.'
    return mk(6, q, c, 'Vienkāršā noliegumā darbības vārdam pievieno ne-.', 'ne- + darbības vārds', ex, 'noliegums')

def g7(r):
    k = r.choice(['imp', 'imp', 'can', 'style'])
    if k == 'style':
        q, o = r.choice(STYLE_POOL); return mk(7, q, o[0], 'Pirmais variants ir pieklājīgs, skaidrs un neitrāls.', 'Profesionāls stils: skaidrība + pieklājība', o[0], 'stils', 1, 'choice', r.sample(o, len(o)))
    v, objs = r.choice(IMP_PAIRS); t = nf(r.choice(objs), 'acc') + r.choice(['', '', ' līdz piektdienai', ' šodien', ' līdz rītdienai'])
    if k == 'imp':
        c = imperative(v); return mk(7, f'Lūdzu, ___ {t}. ({v})', c, 'Pieklājīgs lūgums uz «jūs»: pavēles izteiksme daudzskaitlī.', 'jūs + pavēles izteiksme', f'Lūdzu, {c} {t}.', 'stils')
    return mk(7, f'Vai varat ___ {t}? ({v})', v, 'Pēc varat seko nenoteiksme.', 'varēt + nenoteiksme', f'Vai varat {v} {t}?', 'modāls+infinitīvs')

def g8(r):
    k = r.choice(['ja', 'ja', 'ja', 'vajag'])
    v = r.choice(sorted(L.VERB_OBJ) + ['strādāt', 'runāt']); pr = r.randrange(6); p = DATPRON[pr].capitalize()
    if k == 'ja':
        t = r.choice(L.TAILS[v]) if v in L.TAILS else r.choice(L.VERB_OBJ[v])
        if t == 'vakance': pr = 0; p = 'Man'
        obj = t if v in L.TAILS else NOUNS[t][2][0]; c = 'jā' + VERBS[v]['present'][2]; past = r.random() < .4
        q = (f'Vakar {DATPRON[pr]} bija ___ {obj}. ({v})' if past else f'{p} ___ {obj}. ({v})')
        return mk(8, q, c, 'Jā- konstrukcija izmanto 3. personas formu; objekts ir nominatīvā.', 'jā- + 3. persona', ex_of(q, c), 'vajag+ja')
    t = tail(v, r); q = f'{p} vajag ___ {t}. ({v})'
    return mk(8, q, v, 'Pēc vajag seko nenoteiksme.', 'vajag + nenoteiksme', ex_of(q, v), 'vajag')

def g9(r):
    if r.random() < .5:
        pair = r.choice([('varēt', 'varētu', 'iespēja', 'Es varētu palīdzēt.'), ('gribēt', 'gribētu', 'vēlme', 'Es gribētu palīdzēt.'), ('vajadzēt', 'vajadzētu', 'nepieciešamība', 'Man vajadzētu palīdzēt.')])
        pr = ('Man ___ palīdzēt.' if pair[0] == 'vajadzēt' else 'Es ___ palīdzēt.') + f' ({pair[0]})'
        return mk(9, pr, pair[1], f'Forma {pair[1]} izsaka {pair[2]} maigāk/hipotētiski.', f'{pair[0]} + nosacījuma izteiksme', pair[3], 'nosacījums', 2)
    v = r.choice(sorted(L.VERB_OBJ)); t = nf(r.choice(L.VERB_OBJ[v]), 'acc')
    q, why = r.choice([(f'Vai jūs varētu ___ {t}? ({v})', 'Pēc varētu seko nenoteiksme.'), (f'Es gribētu ___ {t}. ({v})', 'Pēc gribētu seko nenoteiksme.'), (f'Man vajadzētu ___ {t}. ({v})', 'Pēc vajadzētu seko nenoteiksme.')])
    return mk(9, q, v, why, 'modālais + nenoteiksme', ex_of(q, v), 'nosacījums', 2)

def _main(r, key):
    v = _verbs(r); s, i = r.choice([('Es', 0), ('Mēs', 3)]); return f'{s} {VERBS[v][key][i]} {tail(v, r)}'
def g10(r):
    if r.random() < .5:
        s = r.choice(LAI_POOL); return mk(10, s, 'lai', 'Teikums izsaka mērķi.', 'lai + mērķis', s.replace('___', 'lai'), 'lai', 2)
    rest = r.choice(['viss būtu skaidrs', 'neaizmirstu', 'ietaupītu laiku', 'izvairītos no kļūdām']); m = _main(r, 'past')
    return mk(10, f'{m}, ___ {rest}.', 'lai', 'Teikums izsaka mērķi.', 'lai + mērķis', f'{m}, lai {rest}.', 'lai', 2)
def g11(r):
    if r.random() < .4:
        s, a, h = r.choice(CONJ_POOL); f = a.split('|')[0]
        return mk(11, f'{s} ({h})', a, f'{f} izsaka: {h}.', f'{f} = {h}', s.replace('___', f), 'saikļi', 2)
    a, h, key, rest = r.choice([('jo|tāpēc ka', 'iemesls', 'past', ['klients to lūdza', 'man bija laiks', 'tas bija nepieciešams']),
        ('kad', 'laiks', 'past', ['saņēmu jūsu e-pastu', 'pabeidzu darbu', 'klients atbildēja', 'sapulce beidzās']),
        ('ja', 'nosacījums', 'future', ['būs nepieciešams', 'klients atbildēs', 'būs laiks', 'piegāde kavēsies']),
        ('bet', 'pretstats', 'past', ['man nepietika laika', 'viņš neatbildēja', 'tas nepalīdzēja'])])
    m = _main(r, key); x = r.choice(rest); f = a.split('|')[0]
    return mk(11, f'{m}, ___ {x}. ({h})', a, f'{f} izsaka: {h}.', f'{f} = {h}', f'{m}, {f} {x}.', 'saikļi', 2)
def g12(r):
    if r.random() < .4:
        s, a = r.choice(REL_POOL); f = a.split('|')[0]
        return mk(12, s, a, 'Vietniekvārda forma atkarīga no tā lomas pakārtotajā teikumā.', f'{f} — funkcija pakārtotajā teikumā', s.replace('___', f), 'att-vietniekvārdi', 2)
    v = r.choice(IMP_VERBS)
    if r.random() < .5:
        l = r.choice(G['pers']); o = nf(r.choice(L.VERB_OBJ[v]), 'acc'); q = f'{cap(l)}, ___ {VERBS[v]["past"][2]} {o}, šodien nestrādā.'; a = 'kurš|kas'
    else:
        l = r.choice(L.VERB_OBJ[v]); pf = af('pareizs', l, 'nom'); q = f'{cap(l)}, ___ es {VERBS[v]["past"][0]}, ir {pf}.'; a = 'kuru|ko'
    f = a.split('|')[0]
    return mk(12, q, a, 'Vietniekvārda forma atkarīga no tā lomas pakārtotajā teikumā.', f'{f} — funkcija pakārtotajā teikumā', q.replace('___', f), 'att-vietniekvārdi', 2)

def g13(r):
    l = r.choice(['klients', 'uzņēmums', 'dokuments', 'piegādātājs', 'rēķins', 'uzdevums', 'darbinieks', 'piegāde', 'ziņa', 'kļūda', 'fails', 'projekts', 'darbs', 'prece', 'sapulce', 'vakance'])
    n = r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 20, 30, 50, 100]); sg, pl = NOUNS[l][2], NOUNS[l][3]
    c = sg[0] if n == 1 else (pl[0] if n <= 9 else pl[1])
    return mk(13, f'{n} ___ ({l})', c, 'Nominatīvā: 1 — vienskaitlis; 2–9 — daudzskaitļa nominatīvs; 10 un vairāk — daudzskaitļa ģenitīvs (citos locījumos viss saskaņojas: ar pieciem klientiem).', '1 / 2–9 / 10+', f'{n} {c}', 'skaitlis', 1)

def g14(r):
    v = r.choice(sorted(L.PARTICIPLES)); ms, fs, ger = L.PARTICIPLES[v]
    if r.random() < .5 and v in L.VERB_OBJ:
        t = nf(r.choice(L.VERB_OBJ[v]), 'acc'); q = f'___ {t}, es pamanīju kļūdu. ({v})'
        return mk(14, q, ger, '-ot forma izsaka vienlaicīgu darbību.', '-ot divdabis', ex_of(q, cap(ger)), 'divdabis', 2)
    l = r.choice(L.VERB_OBJ.get(v) or G['thing']); pl = r.random() < .35 and NOUNS[l][3][0] not in ('', None)
    c = (ms[:-1] + 'i' if gender(l) == 'm' else fs + 's') if pl else (ms if gender(l) == 'm' else fs); n = nf(l, 'nom', pl); cop = 'ir'
    q = f'{cap(n)} {cop} ___. ({v})'
    return mk(14, q, c, f'Divdabim jāsaskan ar {n}: dzimte un skaitlis.', 'pagātnes divdabis -ts/-ta', ex_of(q, c), 'divdabis', 2)

def g15(r):
    v = r.choice(sorted(set(L.PARTICIPLES) & set(L.VERB_OBJ))); l = r.choice(L.VERB_OBJ[v]); ms, fs, _ = L.PARTICIPLES[v]
    pl = r.random() < .35 and NOUNS[l][3][0] not in ('', None); g = gender(l)
    p = (ms[:-1] + 'i' if g == 'm' else fs + 's') if pl else (ms if g == 'm' else fs); k = r.choice('pnf')
    aux = {'p': 'tika', 'n': 'tiek', 'f': 'tiks'}[k]; w = r.choice(TIMES[k]); n = nf(l, 'nom', pl)
    q = f'{w} {n} ___ ({v}).'; c = f'{aux} {p}'
    return mk(15, q, c, f'«{w}» → {TENSE[k][1]}: {aux} + divdabis, kas saskan ar {n}.', 'tiek/tika/tiks + divdabis', ex_of(q, c), 'ciešamā kārta', 2)

def g16(r):
    d = r.random() < .5; hint = 'noteikts, konkrēts' if d else 'nenoteikts'
    if r.random() < .5:
        v = _verbs(r, True); l = r.choice(L.VERB_OBJ[v]); a = adj_for(r, l); s, i = r.choice(SUBJ); f = VERBS[v]['present'][i]; n = nf(l, 'acc'); c = af(a, l, 'acc', False, d)
        q = f'{s} {f} ___ {n}. ({a}; {hint})'; ex = f'{s} {f} {c} {n}.'
    else:
        l = r.choice(G['thing']); a = adj_for(r, l); g = gender(l); n = nf(l, 'nom'); c = af(a, l, 'nom', False, d); dem = 'Šis' if g == 'm' else 'Šī'
        q = f'{dem} ir ___ {n}. ({a}; {hint})'; ex = f'{dem} ir {c} {n}.'
    return mk(16, q, c, 'Noteiktā forma (-ais/-ā/-o) norāda uz konkrētu, jau zināmu objektu.' if d else 'Nenoteiktā forma neapzīmē konkrētu objektu.', 'noteiktā / nenoteiktā forma', ex, 'noteiktā forma', 2)

def g17(r):
    q, o = r.choice(STYLE_POOL); return mk(17, q, o[0], 'Pirmais variants ir pieklājīgs, skaidrs un neitrāls.', 'Profesionāls stils: skaidrība + pieklājība', o[0], 'stils', 1, 'choice', r.sample(o, len(o)))

def g18(r):
    k = r.choice(['neg', 'np', 'np'])
    s, i = r.choice(SUBJ)
    if k == 'neg':
        v = _verbs(r); t = tail(v, r); w = r.choice(TIMES['p'] + TIMES['f']); key = 'past' if w in TIMES['p'] else 'future'; c = 'ne' + VERBS[v][key][i]
        return mk(18, f'{w} {s.lower()} ___ {t}. ({v}, noliegums)', c, 'Laika vārds nosaka laiku, ne- veido noliegumu.', 'laiks + noliegums', f'{w} {s.lower()} {c} {t}.', 'integrēts', 3)
    a = r.choice(L.ADJ_PERS); m = r.choice(['acc', 'dat', 'loc'])
    if m == 'acc':
        v = _verbs(r, True); l = r.choice([x for x in L.VERB_OBJ[v] if x in G['thing']] or G['thing']); f = VERBS[v]['present'][i]
    elif m == 'dat': v = r.choice(L.DAT_VERBS); l = r.choice(G['pers']); f = VERBS[v]['present'][i]
    else: v = 'strādāt'; l = r.choice(G['place']); f = VERBS[v]['present'][i]
    adj = a if m != 'acc' else adj_for(r, l); c = f'{af(adj, l, m)} {nf(l, m)}'
    return mk(18, f'{s} {f} ___ ({adj} {l}).', c, f'Jāizvēlas locījums ({m}) un jāsaskaņo īpašības vārds ar lietvārdu.', 'locījums + saskaņa', f'{s} {f} {c}.', 'integrēts', 3)

GEN = {1: g1, 2: g2, 3: g3, 4: g4, 5: g5, 6: g6, 7: g7, 8: g8, 9: g9, 10: g10, 11: g11, 12: g12, 13: g13, 14: g14, 15: g15, 16: g16, 17: g17, 18: g18}
TOPICS_WITH_GENERATOR = tuple(GEN)

def generate(tid, rng=None, avoid_repeats=True):
    """Return a fresh exercise; the last 10 questions of this topic are not repeated."""
    r = rng or random; recent = _RECENT.setdefault(tid, [])
    for _ in range(40):
        e = GEN[tid](r)
        if not avoid_repeats or (e['question'], e['correct']) not in recent: break
    recent.append((e['question'], e['correct'])); del recent[:-10]
    return e
