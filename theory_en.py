# -*- coding: utf-8 -*-
"""Theory textbook by topic (English text + Latvian examples). theory_html(tid) -> HTML for QTextBrowser.
English version of theory_ru.py: same API, same structure (18 topics), Latvian examples unchanged."""
def T(head, rows, note=''):
    h = ''.join(f'<th>{x}</th>' for x in head)
    r = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in rows)
    return f'<table border="1" cellspacing="0" cellpadding="6"><tr>{h}</tr>{r}</table>' + (f'<p><small>{note}</small></p>' if note else '')
def EX(*pairs): return ''.join(f'<p>🇱🇻 <b>{a}</b><br>🇬🇧 <i>{b}</i></p>' for a, b in pairs)
def UL(*items): return '<ul>' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
def OL(*items): return '<ol>' + ''.join(f'<li>{i}</li>' for i in items) + '</ol>'
def S(title, body): return f'<h3>{title}</h3>{body}'
_L1 = [True]      # hints for people whose native language is Russian (comparisons with Russian, “typical mistakes of Russian speakers”)
def X(l1_text, generic=''):
    """Variant for native Russian speakers; for everybody else a neutral variant (or nothing)."""
    return l1_text if _L1[0] else generic
def MIS(*items):
    items = [i for i in items if i]
    return S(X('⚠ Typical mistakes of Russian speakers', '⚠ Common mistakes'), UL(*items)) if items else ''
ALG = lambda *steps: S('🧭 Algorithm: how to solve the task', OL(*steps))

PERS = [('es', 'I'), ('tu', 'you (sing.)'), ('viņš / viņa', 'he / she'), ('mēs', 'we'), ('jūs', 'you (pl. / formal)'), ('viņi / viņas', 'they')]

def t1():
    return (
    '<p>Latvian has <b>six cases</b> (a seventh, the <i>instrumentālis</i>, is sometimes named separately: its form is the same as the accusative in the singular and the same as the dative in the plural; it is needed after the preposition <b>ar</b>). A case is the ending of a word that shows its role in the sentence. Word order is flexible, so it is the ending that tells you who does what and to whom.</p>'
    + S('The six cases and their questions', T(['Case','Question (LV)','Question (EN)','klients','prece','When it is used'], [
        ['Nominatīvs','kas?','who? what?','klients','prece','subject: <i>Klients zvana.</i>'],
        ['Ģenitīvs','kā?','whose? of whom / what?','klienta','preces','possession, after <i>nav, no, bez</i>: <i>Man nav laika.</i>'],
        ['Datīvs','kam?','to whom / what?','klientam','precei','recipient: <i>Es rakstu klientam.</i>'],
        ['Akuzatīvs','ko?','whom? what?','klientu','preci','direct object: <i>Es redzu klientu.</i>'],
        ['Instrumentālis','ar ko?','with whom / what?','ar klientu / ar klientiem','ar preci / ar precēm','after <b>ar</b>: singular like the accusative, plural like the dative'],
        ['Lokatīvs','kur? kurā?','where? in what?','klientā','precē','place: <i>Es strādāju birojā.</i>'],
        ['Vokatīvs','—','addressing someone','klient!','—','rare; for people: <i>Klient!</i>']]))
    + S('Endings (singular)', T(['Type','Nom.','Ģen.','Dat.','Akuz.','Lok.','Example'], [
        ['masc. -s','-s','-a','-am','-u','-ā','klients – klienta – klientam – klientu – klientā'],
        ['fem. -a','-a','-as','-ai','-u','-ā','programma – programmas – programmai – programmu – programmā'],
        ['fem. -e','-e','-es','-ei','-i','-ē','prece – preces – precei – preci – precē']]))
    + S('Endings (plural)', T(['Type','Nom.','Ģen.','Dat.','Akuz.','Lok.','Example'], [
        ['masc. -s','-i','-u','-iem','-us','-os','klienti – klientu – klientiem – klientus – klientos'],
        ['fem. -a','-as','-u','-ām','-as','-ās','programmas – programmu – programmām – programmas – programmās'],
        ['fem. -e','-es','-u*','-ēm','-es','-ēs','preces – preču* – precēm – preces – precēs']], '* In the genitive plural of words in -e the consonant often changes: prece → preču, sapulce → sapulču, atbilde → atbilžu, vēstule → vēstuļu.'))
    + S('Cases in sentences', EX(('Klients nosūta dokumentu.','The client sends a document.'),('Es rakstu klientam e-pastu.','I am writing an email to the client.'),('Es zvanu klientam.','I am calling the client.'),('Es strādāju uzņēmumā.','I work at a company.'),('Es eju uz biroju.','I am going to the office.'),('Man nav laika.','I have no time.'),('Informācija ir tabulā.','The information is in the table.')))
    + S('Verbs with the dative (to whom?)', '<p>Some verbs require the dative: <b>zvanīt klientam</b> (to call a client), <b>palīdzēt klientam</b> (to help a client), <b>atbildēt klientam</b> (to answer a client), <b>rakstīt klientam</b> (to write to a client).' + X(' Russian uses the dative here too (<i>звонить кому?, помогать кому?, отвечать кому?</i>), so the logic is the same — check with the question <i>kam?</i> (to whom?).', ' Check with the question <i>kam?</i> (to whom?).') + '</p>')
    + MIS('Leaving the word in the nominative: <s>Es strādāju uzņēmums</s> → <b>uzņēmumā</b>.','Mixing up the dative and the accusative: <s>Es zvanu klientu</s> → <b>klientam</b>.',X('Carrying over Russian prepositions: “in the office” is simply <b>birojā</b> (locative, no preposition).', 'Adding a preposition: “in the office” is simply <b>birojā</b> (locative, no preposition).'),'Forgetting the consonant change: <s>desmit prečes</s> → <b>desmit preču</b>.')
    + ALG('Find the verb or preposition — it “sets” the case.','Ask the question: ko? kam? kur? kā?','Choose the case from the question.','Identify the word type (-s, -a, -e) and add the ending.','Check for a consonant change (prece → preču).')
    + S('💡 How to memorise', '<p>Learn a noun at once in three forms: <b>klients – klienta – klientam</b> (who? – whose? – to whom?). That way you remember both the declension type and the three most frequent cases.</p>'))

def t2():
    return (
    '<p>An adjective, a demonstrative pronoun and a participle <b>agree with the noun</b> in three features: <b>gender</b> (masculine/feminine), <b>number</b> and <b>case</b>.' + X(' Russian works the same way, but the Latvian endings are different and there is no neuter gender.', ' Latvian has no neuter gender: every noun is masculine or feminine.') + '</p>'
    + S('Adjective endings (jauns – new)', T(['','Nom.','Ģen.','Dat.','Akuz.','Lok.'], [
        ['masc., sing.','jauns','jauna','jaunam','jaunu','jaunā'],['fem., sing.','jauna','jaunas','jaunai','jaunu','jaunā'],
        ['masc., pl.','jauni','jaunu','jauniem','jaunus','jaunos'],['fem., pl.','jaunas','jaunu','jaunām','jaunas','jaunās']]))
    + S('“Adjective + noun” pairs', T(['Case','masc. (klients)','fem. (prece)'], [
        ['Nom. sing.','jauns klients','jauna prece'],['Akuz. sing.','jaunu klientu','jaunu preci'],['Dat. sing.','jaunam klientam','jaunai precei'],
        ['Lok. sing.','jaunā uzņēmumā','jaunā noliktavā'],['Nom. pl.','jauni klienti','jaunas preces'],['Dat. pl.','jauniem klientiem','jaunām precēm']]))
    + S('Demonstratives', T(['','masc.','fem.'], [['this','šis klients','šī prece'],['that','tas klients','tā prece'],['these','šie klienti','šīs preces'],['those','tie klienti','tās preces']]))
    + S('Examples', EX(('Mēs pārdodam kvalitatīvas preces.','We sell quality goods.'),('Es nosūtīju svarīgu dokumentu.','I sent an important document.'),('Mēs strādājam ar lieliem klientiem.','We work with large clients.'),('Tas ir jauns projekts.','This is a new project.')))
    + MIS('Mixing up gender: <s>jauna klients</s> → <b>jauns klients</b>.','Not changing the case of the adjective: <s>Es nosūtīju jauns dokuments</s> → <b>jaunu dokumentu</b>.',X('Expecting a neuter ending — there is none: <i>dokuments</i> and <i>prece</i> are simply masculine and feminine.'),'Confusing <i>šis</i> (masc.) and <i>šī</i> (fem.).')
    + ALG('Determine the gender of the noun (by its ending: -s → masc., -a/-e → fem.).','Determine the number.','Determine the case (from the sentence).','Copy the same “gender + number + case” onto the adjective.'))

def t3():
    return (
    '<p>In Latvian a preposition <b>requires a particular case</b>. ' + X('Many Russian «в/на» turn into different constructions', 'One and the same preposition of your native language (“in / on / to”) turns into different constructions') + ' — look at the meaning: <b>where?</b> (locative, no preposition) or <b>where to?</b> (<b>uz</b> + accusative).</p>'
    + S('Main prepositions', T(['Preposition','Case','Meaning','Example'], [
        ['ar','form of the instrumental (sing. = acc., pl. = dat.)','with','ar klientu, ar klientiem'],['bez','ģenitīvs','without','bez klienta'],['no','ģenitīvs','from, of','no klienta, no biroja'],
        ['pie','ģenitīvs','at, by; to (a person)','pie galda, pie ārsta'],['uz','akuzatīvs (“where to?”)','in, on, to','uz biroju, uz noliktavu'],['uz','ģenitīvs (“on”, where?)','on (a surface)','uz galda, uz datora'],
        ['par','akuzatīvs','about; for (payment)','par projektu, par cenu'],['pēc','ģenitīvs','after','pēc sapulces'],['pirms','ģenitīvs','before (time)','pirms sapulces'],['līdz','datīvs','until, up to','līdz piektdienai, līdz rītdienai']]))
    + S('“In” in Latvian: where and where to', T(['English','Latvian','Analysis'], [
        ['I am in the office','Es esmu <b>birojā</b>.','where? → locative, no preposition'],['I am going to the office','Es eju <b>uz biroju</b>.','where to? → uz + accusative'],
        ['The file is on the desk','Fails ir <b>uz galda</b>.','on a surface → uz + genitive'],['I am going to the doctor','Es eju <b>pie ārsta</b>.','to a person → pie + genitive']]))
    + S('Examples', EX(('Es runāju ar klientu.','I am talking to the client.'),('Es saņēmu informāciju no piegādātāja.','I received the information from the supplier.'),('Mēs runājām par cenu.','We talked about the price.'),('Es piezvanīšu pēc sapulces.','I will call after the meeting.'),('Atbildiet, lūdzu, līdz piektdienai.','Please reply by Friday.')))
    + MIS('<s>ar klients</s> → <b>ar klientu</b> (not the nominative after ar).','<s>Es eju uz birojā</s> → <b>uz biroju</b> (where to?).',X('Adding a preposition where Russian says «в» + prepositional case: <i>в компании</i> (“at the company”) = <b>uzņēmumā</b>.', 'Adding a preposition where a plain locative is needed: “at the company” = <b>uzņēmumā</b>.'),'Confusing <i>uz galda</i> (on the table) and <i>pie galda</i> (at / by the table).')
    + ALG('Determine the meaning: where / where to / where from / with whom / about what / when.','Choose the preposition from the table.','Put the word in the required case.','Check the “preposition + case” pair once more.'))

def t4():
    return (
    '<p>The verb changes by <b>person</b> and number. Personal pronouns are mandatory (<i>es strādāju</i>), and in the 3rd person the singular and plural forms are <b>identical</b>: <i>viņš strādā – viņi strādā</i>.</p>'
    + S('Main patterns of the present tense', T(['Person','strādāt','meklēt','veidot','pārbaudīt','rakstīt'], [
        ['es','strādāju','meklēju','veidoju','pārbaudu','rakstu'],['tu','strādā','meklē','veido','pārbaudi','raksti'],['viņš / viņa','strādā','meklē','veido','pārbauda','raksta'],
        ['mēs','strādājam','meklējam','veidojam','pārbaudām','rakstām'],['jūs','strādājat','meklējat','veidojat','pārbaudāt','rakstāt'],['viņi / viņas','strādā','meklē','veido','pārbauda','raksta']],
        'Pattern 1: -āt / -ēt / -ot (strādāt, meklēt, veidot). Pattern 2: -īt (pārbaudīt, rakstīt, lasīt, sūtīt).'))
    + S('Important irregular verbs', T(['Person','būt (to be)','iet (to go)','varēt (can)','gribēt (to want)'], [
        ['es','esmu','eju','varu','gribu'],['tu','esi','ej','vari','gribi'],['viņš / viņa','ir','iet','var','grib'],['mēs','esam','ejam','varam','gribam'],['jūs','esat','ejat','varat','gribat'],['viņi / viņas','ir','iet','var','grib']]))
    + S('Examples', EX(('Es strādāju uzņēmumā.','I work at a company.'),('Mēs pārbaudām cenas.','We are checking the prices.'),('Jūs meklējat informāciju.','You are looking for information.'),('Viņa raksta e-pastu.','She is writing an email.'),('Klienti gaida atbildi.','The clients are waiting for a reply.')))
    + MIS('<s>Es strādā</s> → <b>Es strādāju</b>.','<s>Mēs strādāju</s> → <b>Mēs strādājam</b> (we — -am, you — -at).','Mixing up <i>jūs</i> (you, formal / plural) and <i>tu</i> (you, informal): with clients and in letters use <b>jūs</b>.','Trying to change the 3rd person for number: there is only one form.')
    + ALG('Determine the person and number of the subject.','Determine the pattern from the infinitive (-āt/-ēt/-ot or -īt).','Add the ending from the table.','If the verb is irregular (būt, iet, varēt) — take the ready-made form.'))

def t5():
    return (
    '<p>Three simple tenses: <b>tagadne</b> (present), <b>pagātne</b> (past), <b>nākotne</b> (future). The future is formed with <b>one word</b> (suffix -š-), with no auxiliary verb.</p>'
    + S('Patterns', T(['Person','strādāt: pres.','past','fut.','pārbaudīt: pres.','past','fut.'], [
        ['es','strādāju','strādāju','strādāšu','pārbaudu','pārbaudīju','pārbaudīšu'],['tu','strādā','strādāji','strādāsi','pārbaudi','pārbaudīji','pārbaudīsi'],
        ['viņš / viņa','strādā','strādāja','strādās','pārbauda','pārbaudīja','pārbaudīs'],['mēs','strādājam','strādājām','strādāsim','pārbaudām','pārbaudījām','pārbaudīsim'],
        ['jūs','strādājat','strādājāt','strādāsiet','pārbaudāt','pārbaudījāt','pārbaudīsiet'],['viņi / viņas','strādā','strādāja','strādās','pārbauda','pārbaudīja','pārbaudīs']],
        'For verbs in -āt/-ēt/-ot the 1st person singular is the same in the present and the past (<i>es strādāju</i>) — the context shows the tense.'))
    + S('Signal words', T(['Past','Present','Future'], [['vakar','tagad, šobrīd','rīt'],['pagājušajā nedēļā','katru dienu','nākamajā nedēļā'],['pirms divām dienām','parasti','pēc stundas'],['pērn','šajā mēnesī','nākamgad']]))
    + S('Examples', EX(('Vakar es pārbaudīju pasūtījumu.','Yesterday I checked the order.'),('Šobrīd es pārbaudu pasūtījumu.','Right now I am checking the order.'),('Rīt es pārbaudīšu pasūtījumu.','Tomorrow I will check the order.')))
    + S('Completed result: <i>esmu + participle</i>', EX(('Es esmu nosūtījis dokumentu.','I (m.) have already sent the document.'),('Es esmu nosūtījusi dokumentu.','I (f.) have already sent the document.'))+'<p>To express “already done”, use <b>esmu</b> + the participle in <b>-is</b> (masc.) / <b>-usi</b> (fem.). The result is often also expressed with a prefix: <i>rakstīt → uzrakstīt, lasīt → izlasīt, sūtīt → nosūtīt / atsūtīt</i>.</p>')
    + MIS('Mixing tenses: <s>Vakar es pārbaudu</s> → <b>pārbaudīju</b>.',X('Forming the future the Russian way (<s>es būšu strādāt</s>) → <b>es strādāšu</b>.'),'Forgetting that <i>mēs / jūs</i> have the long ending in the past: <b>-ām / -āt</b>.')
    + ALG('Find the time word (vakar / šobrīd / rīt).','Choose the tense.','Find the person form in the table.','Check the ending -ām / -āt for mēs / jūs in the past.'))

def t6():
    return (
    '<p>Negation is formed with the prefix <b>ne-</b>, which is written <b>together</b> with the verb: <i>nestrādāju</i>.' + X(' Latvian, like Russian, uses <b>double negation</b>.', ' Latvian requires <b>double negation</b>: if the sentence contains a negative word (neko, nekad, neviens), the verb gets ne- as well.') + '</p>'
    + S('The verb būt in the negative', T(['Person','Present','Past','Future'], [['es','neesmu','nebiju','nebūšu'],['tu','neesi','nebiji','nebūsi'],['viņš / viņa','nav','nebija','nebūs'],['mēs','neesam','nebijām','nebūsim'],['jūs','neesat','nebijāt','nebūsiet'],['viņi / viņas','nav','nebija','nebūs']]))
    + S('The construction “there is no …”: <i>nav</i> + genitive', EX(('Man nav laika.','I have no time.'),('Šodien nav sapulces.','There is no meeting today.'),('Mums nav informācijas.','We have no information.'),('Man nebija atbildes.','I had no answer.'))+'<p>After <b>nav / nebija / nebūs</b> the noun stands in the <b>genitive case</b>.</p>')
    + S('Negative words', T(['Word','Meaning','Example'], [['nekas','nothing','Es neko nezinu.'],['neviens','nobody','Neviens neatbildēja.'],['nekad','never','Es nekad neesmu kavējis.'],['nekur','nowhere','Fails nekur nav.']]))
    + S('Examples', EX(('Es nestrādāju sestdien.','I do not work on Saturday.'),('Viņš neatbildēja uz e-pastu.','He did not reply to the email.'),('Lūdzu, nesūtiet failu vēlreiz.','Please do not send the file again.')))
    + MIS('Writing it separately: <s>ne strādāju</s> → <b>nestrādāju</b>.','Using the nominative after <i>nav</i>: <s>Man nav laiks</s> → <b>laika</b>.','Forgetting the double negation: <s>Es nezinu neko</s> → <b>Es neko nezinu</b>.')
    + ALG('Do you need “not do something” or “there is no something”?','For an action: ne- + verb (in the right tense and person).','For “there is no something”: nav + genitive.','Check the double negation (neko, nekad, neviens).'))

def t7():
    return (
    '<p>Business Latvian means clear, polite and short sentences. Always address a client as <b>jūs</b>. Below are ready-made templates that you can use almost unchanged.</p>'
    + S('Structure of a business email', OL('Greeting: <b>Labdien!</b> / <b>Labdien, Anna!</b> / <b>Cienījamie kolēģi,</b>','Purpose of the email (1 sentence).','Details and request.','Thanks: <b>Paldies par atbildi.</b>','Closing: <b>Ar cieņu,</b> + name.'))
    + S('Phrases by situation', T(['Situation','Phrase','Translation'], [
        ['Request','Lūdzu, nosūtiet dokumentu līdz piektdienai.','Please send the document by Friday.'],['Polite request','Vai jūs varētu atsūtīt rēķinu?','Could you send the invoice?'],
        ['Attachment','Pielikumā atradīsiet piedāvājumu.','You will find the offer attached.'],['Apology','Atvainojiet par kavēšanos.','Sorry for the delay.'],
        ['Confirmation','Apstiprinu, ka esmu saņēmis pasūtījumu.','I confirm that I have received the order.'],['Deadline','Piegāde aizņems divas darba dienas.','Delivery will take two working days.'],
        ['Thanks','Paldies par ātro atbildi.','Thank you for the quick reply.'],['Closing','Ja ir jautājumi, lūdzu, sazinieties ar mums.','If you have any questions, please contact us.']]))
    + S('A short email', '<p><b>Labdien!</b><br>Atsaucoties uz jūsu e-pastu, nosūtu jums piedāvājumu. Lūdzu, apstipriniet to līdz piektdienai.<br>Paldies par sadarbību.<br><b>Ar cieņu,</b><br>Ilya</p><p><i>With reference to your email, I am sending you the offer. Please confirm it by Friday. Thank you for your cooperation. Kind regards, Ilya.</i></p>')
    + MIS('Addressing clients as <i>tu</i>.','Using slang in emails (<i>čau, okei</i>).','Translating word for word “sorry for the inconvenience”: the more natural phrase is <b>Atvainojiet par traucējumu</b>.','Writing long sentences — two short ones are better.')
    + ALG('Who is the addressee? (jūs / tu)','One purpose per email.','Polite form: <b>lūdzu</b> + imperative, or <b>vai varat / vai jūs varētu</b>.','Thanks and a closing phrase.'))

def t8():
    return (
    '<p>Two frequent constructions meaning “need to”: <b>vajag</b> (need, it is necessary) and <b>jā-</b> (obligation, duty). They do not change by person: only the pronoun in the dative changes (<b>man, tev, viņam, mums, jums, viņiem</b>).</p>'
    + S('vajag + infinitive / accusative', EX(('Man vajag nosūtīt dokumentu.','I need to send the document.'),('Mums vajag jaunu programmu.','We need a new program.'),('Tev vajag pārbaudīt cenas.','You need to check the prices.')))
    + S('jā- + 3rd person of the verb', T(['Tense','Construction','Example'], [['present','Man jā + 3rd person','Man <b>jānosūta</b> dokuments.'],['past','Man <b>bija</b> jā-…','Man <b>bija jānosūta</b> dokuments.'],['future','Man <b>būs</b> jā-…','Man <b>būs jānosūta</b> dokuments.'],['negative “not obliged”','Man <b>nav</b> jā-…','Man <b>nav jānosūta</b> dokuments.']])
        + '<p>The verb in the <b>jā-</b> form is the 3rd person of the present tense: <i>pārbaudīt → jāpārbauda, rakstīt → jāraksta, strādāt → jāstrādā</i>. The object stands in the <b>nominative</b>: <i>Man jāpārbauda rēķins.</i></p>')
    + S('vajag or jā-?', T(['','vajag','jā-'], [['meaning','need (a necessity)','must, have to (schedule, rule)'],['followed by','infinitive / acc.','3rd person, object in nom.'],['example','Man vajag laiku.','Man jāpārbauda rēķins.']]))
    + MIS('<s>Man jānosūtu</s> (1st person) / <s>Man jānosūtīt</s> (infinitive) → <b>Man jānosūta</b>.','<s>Man jānosūta dokumentu</s> → <b>dokuments</b> (nominative).','Confusing <i>nav jā-</i> (“not obliged”) with a prohibition.')
    + ALG('Is it a need (vajag) or an obligation (jā-)?','Put the person in the dative (man, tev…).','For jā-: take the 3rd person of the verb and add the prefix jā-.','Choose the tense: bija / (none) / būs.'))

def t9():
    return (
    '<p>The modal verbs <b>varēt</b> (can), <b>gribēt</b> (want) and the impersonal <b>vajadzēt</b> (to be needed) require an <b>infinitive</b> after them. The conditional mood (<i>vēlējuma izteiksme</i>) makes a request or a wish softer.</p>'
    + S('Present and conditional mood', T(['','varēt','gribēt','vajadzēt'], [['real','Es varu palīdzēt.','Es gribu palīdzēt.','Man vajag palīdzēt.'],['conditional (softer)','Es varētu palīdzēt.','Es gribētu palīdzēt.','Man vajadzētu palīdzēt.'],['meaning','could','would like to','ought to / should']])
        + '<p>The conditional mood is formed like this: <b>infinitive + -u</b> (<i>varēt → varētu, gribēt → gribētu, pārbaudīt → pārbaudītu</i>) and it is <b>the same for all persons</b>.</p>')
    + S('Polite requests', EX(('Vai varat nosūtīt dokumentu?','Can you send the document?'),('Vai jūs varētu nosūtīt dokumentu?','Could you send the document? (softer)'),('Es gribētu uzzināt, kad pasūtījums būs gatavs.','I would like to find out when the order will be ready.')))
    + S('Hypothetical condition', EX(('Ja man būtu laiks, es to izdarītu.','If I had time, I would do it.'))+'<p>The conditional mood is used in both parts: <b>ja man būtu … , es … -tu</b>.</p>')
    + MIS('Conjugating the second verb: <s>Es varu nosūtu</s> → <b>Es varu nosūtīt</b>.','Using the “reālais” (real) form instead of politeness: for a request to a client <b>varētu</b> is better.')
    + ALG('Is it a real possibility or a polite / hypothetical expression?','For the real one: varu / gribu + infinitive.','For the polite one: infinitive of the modal + -u (varētu, gribētu).','The main verb is always in the infinitive.'))

def t10():
    return (
    '<p>The word <b>lai</b> is one of the most useful in the language. It appears in three roles: <b>purpose</b> (“in order to”), <b>wish / request</b> and <b>exhortation</b> for the 3rd person.</p>'
    + S('1. Purpose: lai + conditional mood', EX(('Es nosūtu e-pastu, lai klients saņemtu informāciju.','I am sending an email so that the client receives the information.'),('Es strādāju, lai pabeigtu darbu laikā.','I am working in order to finish the work on time.'))+'<p>After <b>lai</b> the verb stands in the <b>conditional mood</b> (infinitive + -u): <i>saņemtu, pabeigtu</i>. <b>An infinitive is not used after lai</b>' + X(' (unlike the Russian «чтобы работать»)', '') + '.</p>')
    + S('2. Wish / request: gribēt, lai …', EX(('Es gribu, lai jūs atsūtītu failu.','I want you to send the file.'),))
    + S('3. Exhortation (3rd person)', EX(('Lai klients atbild līdz piektdienai.','Let the client reply by Friday.'),('Lai veicas!','Good luck!')))
    + MIS('<s>lai strādāt</s> → <b>lai strādātu</b>.','<s>lai klients saņem</s> → <b>lai klients saņemtu</b>.','Forgetting the comma before <b>lai</b>.')
    + ALG('Determine the role of lai: purpose / request / exhortation.','For purpose and request: lai + infinitive + u (conditional).','For exhortation: lai + 3rd person of the present.','Do not forget the comma before lai.'))

def t11():
    return (
    '<p>Complex sentences are joined with conjunctions. <b>A comma is always placed before the conjunction</b>. Word order in Latvian is flexible, but the conjunction sets the meaning of the link.</p>'
    + S('Conjunctions', T(['Meaning','Conjunction','Example'], [
        ['reason','jo, tāpēc ka','Es nosūtīju failu, <b>jo</b> klients to lūdza.'],['result','tāpēc','Klients lūdza failu, <b>tāpēc</b> es to nosūtīju.'],['condition','ja','<b>Ja</b> klients atbildēs, es sagatavošu piedāvājumu.'],
        ['time','kad, kamēr, tiklīdz','Es zvanīju, <b>kad</b> saņēmu e-pastu.'],['contrast','bet, taču','Informācija ir gatava, <b>bet</b> fails vēl nav nosūtīts.'],['concession','lai gan, kaut gan','Es strādāju, <b>lai gan</b> ir svētki.'],
        ['content','ka','Es zinu, <b>ka</b> piegāde kavējas.'],['indirect question','vai','Es nezinu, <b>vai</b> klients atbildēs.'],['purpose','lai','Es pārbaudīju datus, <b>lai</b> izvairītos no kļūdām.']]))
    + S('Important differences', UL('<b>ja</b> = “if”, <b>kad</b> = “when” (do not mix them up!).','After <b>ja</b> in a real condition the future tense can be used: <i>Ja klients atbildēs…</i>.','<b>ka</b> introduces content (“that”), <b>lai</b> — purpose (“in order to”).'))
    + MIS('Skipping the comma: <s>Es zinu ka …</s> → <b>Es zinu, ka …</b>.','Using <i>kad</i> instead of <i>ja</i>: <s>Kad klients neatbildēs…</s> (when) ≠ <b>Ja</b> klients neatbildēs… (if).')
    + ALG('Determine the meaning of the link: reason / condition / time / purpose.','Choose the conjunction.','Put a comma before it.','Check the tense of the verb in each part.'))

def t12():
    return (
    '<p>The relative pronouns <b>kurš / kura</b> (“which, who”) and <b>kas</b> (“who, what, which”) link a subordinate clause. The form <b>kurš / kura</b> changes by gender, number and case and takes the gender and number of the word it refers to.</p>'
    + S('Declension of kurš / kura', T(['','Nom.','Ģen.','Dat.','Akuz.','Lok.'], [['masc., sing.','kurš','kura','kuram','kuru','kurā'],['fem., sing.','kura','kuras','kurai','kuru','kurā'],['masc., pl.','kuri','kuru','kuriem','kurus','kuros'],['fem., pl.','kuras','kuru','kurām','kuras','kurās']]))
    + S('Examples (the case depends on the role in the subordinate clause)', EX(('Darbinieks, kurš sagatavoja failu, ir birojā.','The employee who prepared the file is in the office. (subject → kurš / kas)'),('Dokuments, kuru es nosūtīju, ir pareizs.','The document that I sent is correct. (object → kuru)'),('Klients, kuram es zvanīju, jau atbildēja.','The client whom I called has already replied. (to whom? → kuram)'),('Uzņēmums, kurā es strādāju, atrodas Rīgā.','The company where I work is located in Riga. (where? → kurā)'),('Piegādātājs, no kura mēs saņēmām preces, atrodas Rīgā.','The supplier from whom we received the goods is located in Riga. (no + genitive → kura)')))
    + '<p><b>kas</b> does not change and usually replaces the subject: <i>Fails, kas atrodas serverī, ir jauns.</i> In colloquial speech <i>ko</i> may be used instead of <i>kuru</i> (<i>Dokuments, ko es nosūtīju</i>).</p>'
    + MIS('Wrong gender: <s>meitene, kurš</s> → <b>meitene, kura</b>.','Using <i>kas</i> in every position — <i>kurš</i> is more precise.','Forgetting the commas on both sides of the subordinate clause.')
    + ALG('Find the word that the subordinate clause refers to (gender, number).','Determine the role of the relative word in the subordinate clause (who does? what is done? to whom? where?).','Choose the case by the role.','Take the gender and number of the antecedent word.'))

def t13():
    return (
    '<p>Latvian numerals require the right form of the noun and agree in gender (for 1–9 there are masculine / feminine forms).</p>'
    + S('Numerals', T(['1–5','6–10','11–19','tens'], [['viens / viena','seši / sešas','vienpadsmit','divdesmit'],['divi / divas','septiņi / septiņas','divpadsmit','trīsdesmit'],['trīs','astoņi / astoņas','trīspadsmit','četrdesmit'],['četri / četras','deviņi / deviņas','piecpadsmit','piecdesmit'],['pieci / piecas','desmit','deviņpadsmit','simts (100)']]))
    + S('Form of the noun after a number (in the nominative)', T(['Number','Rule','Masc.','Fem.'], [['1','singular','viens klients','viena prece'],['2–9','plural','pieci klienti','piecas preces'],['10 and more','genitive plural','desmit klientu','desmit preču']])
        + '<p>In the oblique cases the numeral and the noun <b>agree</b>: <i>ar pieciem klientiem, pieciem klientiem</i>.</p>')
    + S('Dates, prices, time', EX(('Sapulce notiks 12. oktobrī.','The meeting will take place on 12 October.'),('Cena ir 25 eiro.','The price is 25 euros.'),('Sapulce sākas pulksten desmitos.','The meeting starts at ten o’clock.'),('Šodien ir 5. oktobris.','Today is 5 October.')))
    + MIS('<s>pieci klientu</s> → <b>pieci klienti</b>; <s>desmit klienti</s> → <b>desmit klientu</b>.','Not changing the numeral for gender: <s>divi preces</s> → <b>divas preces</b>.','Declining <i>eiro</i> — it does not change.')
    + ALG('Determine the number: 1 / 2–9 / 10+.','Choose the form of the noun.','For 1–9 check the gender of the numeral (viens / viena).','In an oblique case make the numeral and the noun agree.'))

def t14():
    return (
    '<p>Participles (<i>divdabji</i>) are verb forms that describe a quality or an accompanying action. In business texts three are needed most often: the passive past (<b>-ts / -ta</b>), the adverbial participle in <b>-ot</b> and the active past in <b>-is / -usi</b>.</p>'
    + S('Main forms', T(['Form','Formation','Example','Meaning'], [
        ['passive past','-ts (m.), -ta (f.)','pārbaudīts / pārbaudīta','checked'],['adverbial participle','-ot','pārbaudot','while checking (simultaneous action)'],
        ['active past','-is (m.), -usi (f.)','nosūtījis / nosūtījusi','having sent'],['active present','-ošs','strādājošs','working']]))
    + S('Agreement of the passive participle', T(['','masc.','fem.'], [['sing.','dokuments ir nosūtīts','vēstule ir nosūtīta'],['pl.','dokumenti ir nosūtīti','vēstules ir nosūtītas']]))
    + S('Examples', EX(('Pārbaudot dokumentu, es pamanīju kļūdu.','While checking the document, I noticed a mistake.'),('Rēķins ir apmaksāts.','The invoice has been paid.'),('Es esmu nosūtījusi piedāvājumu.','I (f.) have sent the offer.')))
    + MIS('Not agreeing in gender: <s>Vēstule ir nosūtīts</s> → <b>nosūtīta</b>.','Using the participle in <i>-ot</i> with different subjects.','Confusing -is (m.) and -usi (f.) in the perfect.')
    + ALG('Decide whether you need a state (-ts/-ta) or a simultaneous action (-ot).','Build the form from the verb.','Make it agree with the noun in gender and number.'))

def t15():
    return (
    '<p>The passive voice is built like this: <b>tikt</b> + passive participle. It is needed when the result or the object matters and the performer does not (typical for business texts).</p>'
    + S('tikt + participle', T(['Tense','Form','Example'], [['present','tiek + participle','Dokuments <b>tiek pārbaudīts</b>.'],['past','tika + participle','Dokuments <b>tika pārbaudīts</b>.'],['future','tiks + participle','Dokuments <b>tiks pārbaudīts</b>.']]))
    + S('Agreement', T(['','masc.','fem.'], [['sing.','rēķins tiek nosūtīts','vēstule tiek nosūtīta'],['pl.','rēķini tiek nosūtīti','vēstules tiek nosūtītas']]))
    + S('Process and result', EX(('Pasūtījums tiek apstrādāts.','The order is being processed (process).'),('Pasūtījums ir apstrādāts.','The order has been processed (result).'),('Pasūtījums tiks nosūtīts rīt.','The order will be sent tomorrow.')))
    + MIS('Using <i>ir</i> for a process: <s>ir pārbaudīts</s> = “has already been checked” (result).','Forgetting agreement: <s>Vēstule tiek nosūtīts</s> → <b>nosūtīta</b>.')
    + ALG('Do you need a process (tiek) or a result (ir)?','Choose tika / tiek / tiks by tense.','Add the participle with the right gender and number.'))

def t16():
    return (
    '<p>Latvian adjectives have an <b>indefinite</b> and a <b>definite</b> form. The definite form points to a specific, already known object: <i>jaunais katalogs</i> — “the new catalogue (that one)”.</p>'
    + S('Comparing the forms', T(['','Indefinite (jauns)','Definite (jaunais)'], [
        ['masc. sing. Nom.','jauns','jaunais'],['masc. sing. Ģen.','jauna','jaunā'],['masc. sing. Dat.','jaunam','jaunajam'],['masc. sing. Akuz.','jaunu','jauno'],['masc. sing. Lok.','jaunā','jaunajā'],
        ['fem. sing. Nom.','jauna','jaunā'],['fem. sing. Akuz.','jaunu','jauno'],['masc. pl. Nom.','jauni','jaunie'],['fem. pl. Nom.','jaunas','jaunās']]))
    + S('When to use the definite form', UL('A specific known object: <i>Es pārbaudīju jauno piedāvājumu.</i>','Names, titles: <i>Latvijas Banka</i>, <i>mūsu jaunais katalogs</i>.','Ordinal numerals and the superlative: <i>otrais, labākais risinājums</i>.'))
    + S('Compare', EX(('Šis produkts ir jauns.','This product is new. (a quality)'),('Šis ir jaunais produkts.','This is the new product. (identification)'),('Mēs meklējam jaunu klientu.','We are looking for a (some) new client.'),('Mēs gaidām jauno klientu.','We are waiting for the (specific) new client.')))
    + MIS('Putting the definite form after <i>ir</i> as a quality: <s>produkts ir jaunais</s> → <b>jauns</b>.','Using the definite form for every new object.')
    + ALG('Is the object known to the listener (specific)?','If yes — the definite form (-ais / -ā / -o).','If it is just a quality — the indefinite form.'))

def t17():
    return (
    '<p>Style is the choice of words and forms that shows respect and precision. For work a <b>neutral-polite</b> style is suitable: clear, short, no slang.</p>'
    + S('Politeness ladder (a request to send a file)', T(['Level','Phrase'], [['colloquial (friends)','Nosūti failu!'],['neutral','Lūdzu, nosūtiet failu.'],['polite','Vai varat nosūtīt failu?'],['very polite','Vai jūs varētu nosūtīt failu?'],['formal','Būtu pateicīgs, ja jūs varētu nosūtīt failu.']]))
    + S('Word-for-word translations and natural variants', T(['What you want to say','Natural Latvian'], [['With reference to your email…','Atsaucoties uz jūsu e-pastu…'],['I apologise','Atvainojiet'],['Yours sincerely','Ar cieņu'],['Thank you for your reply','Paldies par atbildi'],['I look forward to cooperation','Ceru uz sadarbību']]))
    + S('Style checklist', UL('One form of address (jūs).','One message — one purpose.','Polite formulas: lūdzu, paldies, atvainojiet.','No colloquial words in emails to clients.','Short sentences.'))
    + MIS('Mixing <i>tu</i> and <i>jūs</i> in one email.','Using only the imperative without <i>lūdzu</i>.','Making long chains of sentences.')
    + ALG('Whom are you writing to? Choose the level of politeness.','Build the request at the chosen level.',X('Check that there are no word-for-word translations from Russian.', 'Check that there are no word-for-word translations from your native language.'),'Add a greeting and a closing.'))

def t18():
    return (
    '<p>This topic brings all the others together. Real sentences always contain several grammar decisions at once: person, tense, negation, cases, agreement, prepositions, conjunctions and style.</p>'
    + S('Checklist of 8 questions', OL('Who acts? → person and number of the verb.','Which tense? → the time word.','Affirmative or negative? → ne- / nav + genitīvs.','Which cases do the nouns take? → questions kam? ko? kur? kā?','Do the adjectives agree? → gender, number, case.','What do the prepositions require? → the table of prepositions.','Are conjunctions and commas needed? → jo, ja, kad, ka, lai.','Style: is it polite? → lūdzu, jūs.'))
    + S('Analysis of examples', T(['English','Latvian','What was checked'], [
        ['Tomorrow I will check the new catalogue and send the client an offer.','Rīt es pārbaudīšu jauno katalogu un nosūtīšu klientam piedāvājumu.','future, accusative + definite form, dative'],
        ['If the client does not reply, I will have to call him.','Ja klients neatbildēs, man būs jāzvana viņam.','ja + future, negation, jā- + dative'],
        ['I would like to find out when the order will be ready.','Es gribētu uzzināt, kad pasūtījums būs gatavs.','conditional mood, kad, future būs']]))
    + S('Priority of error correction', OL('Errors that hinder understanding (wrong case / tense / person).','Recurring errors (see the error log).','Unnatural wording and word-for-word translations.','Style and politeness.'))
    + MIS('Checking only the grammar, but not the politeness.','Writing at length instead of two short sentences.')
    + ALG('First get the meaning in your own language → split it into simple parts.','Build each part using the checklist.','Join them with conjunctions.','Read it aloud and check the endings.'))

_BUILD = {1: t1, 2: t2, 3: t3, 4: t4, 5: t5, 6: t6, 7: t7, 8: t8, 9: t9, 10: t10, 11: t11, 12: t12, 13: t13, 14: t14, 15: t15, 16: t16, 17: t17, 18: t18}

def theory_html(tid, l1=True):
    _L1[0] = bool(l1)
    return _BUILD[tid]()
