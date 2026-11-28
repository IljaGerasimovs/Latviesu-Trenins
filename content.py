# -*- coding: utf-8 -*-
TOPICS = [
(1,'Lietvārdu locījumi','Этап 1 · Основа (Pamati)','Seši locījumi un to funkcijas: Nominatīvs, Ģenitīvs, Datīvs, Akuzatīvs, Lokatīvs, Vokatīvs.'),
(2,'Lietvārdu un īpašības vārdu saskaņa','Этап 1 · Основа (Pamati)','Dzimte, skaitlis un locījums: īpašības vārdam jāatbilst lietvārdam.'),
(3,'Prievārdi + locījumi','Этап 1 · Основа (Pamati)','Svarīgākie prievārdi un nozīmes: ar, bez, pie, no, par, uz, starp, zem u.c.'),
(4,'Personas un darbības vārdu konjugācija','Этап 1 · Основа (Pamati)','Es, tu, viņš/viņa, mēs, jūs, viņi/viņas un konjugācijas modeļi.'),
(5,'Tagadne, pagātne, nākotne','Этап 1 · Основа (Pamati)','Laiku izvēle pēc konteksta un laika apstākļa vārdiem.'),
(6,'Noliegums','Этап 1 · Основа (Pamati)','ne- ar darbības vārdiem; nav/nebija un formas pēc tām.'),
(7,'Bāzes darba valoda','Этап 1 · Основа (Pamati)','Neitrālas profesionālas frāzes: lūgums, informācija, faili, rēķini, termiņi.'),
(8,'Vajag un jā-','Этап 2 · От B1 к B2 (No B1 uz B2)','vajag + infinitīvs un jā- + darbības vārda 3. personas forma.'),
(9,'Varēt, gribēt, vajadzēt + nosacījuma izteiksme','Этап 2 · От B1 к B2 (No B1 uz B2)','varu/varētu, gribu/gribētu, vajag/vajadzētu.'),
(10,'Lai','Этап 2 · От B1 к B2 (No B1 uz B2)','Mērķis, pamudinājums un pakārtota konstrukcija ar lai.'),
(11,'Salikti teikumi','Этап 2 · От B1 к B2 (No B1 uz B2)','jo, ja, kad, bet, lai gan, tāpēc ka un cēlonis/nosacījums/laiks/pretstats.'),
(12,'Attieksmes vietniekvārdi','Этап 2 · От B1 к B2 (No B1 uz B2)','kas, kurš, kuru, kuram, kurā un funkcija saistītajā teikumā.'),
(13,'Skaitļa vārdi un saskaņa','Этап 2 · От B1 к B2 (No B1 uz B2)','1, 2–9, 10+; datumi, summas un daudzumi.'),
(14,'Divdabji','Этап 3 · От B2 к C1 (No B2 uz C1)','-ot, -is, -usi, -ts, -ta, -ts... Atpazīšana un pamatlietojums.'),
(15,'Ciešamā kārta','Этап 3 · От B2 к C1 (No B2 uz C1)','tiek/tika/tiks + divdabis un objekta izcelšana.'),
(16,'Noteiktās / nenoteiktās formas','Этап 3 · От B2 к C1 (No B2 uz C1)','jauns klients vs jaunais klients.'),
(17,'Stila un vārdu izvēle','Этап 3 · От B2 к C1 (No B2 uz C1)','Skaidrs, pieklājīgs un profesionāls formulējums.'),
(18,'Integrētā prakse','Этап 3 · От B2 к C1 (No B2 uz C1)','Jauktie uzdevumi: locījums, saskaņa, laiks, noliegums, stils un darba konteksts.'),
]

STAGES = {
 1: ('Этап 1 · Основа (Pamati)', 'Темы 1–7', 'Фундамент: падежи, согласование, предлоги, спряжение, времена, отрицание и базовая рабочая речь. Без этого нельзя строить правильные предложения. Уровень: A2 → B1+.'),
 2: ('Этап 2 · От B1 к B2 (No B1 uz B2)', 'Темы 8–13', 'Конструкции уверенного пользователя: vajag и jā-, модальные глаголы и условное наклонение, lai, сложные предложения, относительные местоимения, числительные. Уровень: B1 → B2.'),
 3: ('Этап 3 · От B2 к C1 (No B2 uz C1)', 'Темы 14–18', 'Продвинутая грамматика и стиль: причастия, страдательный залог, определённые формы прилагательных, стилистика, комплексная практика. Уровень: B2 → C1.'),
}
def stage_short(s): return s.split(' · ')[0]

THEORY = {
1:{'title':'Lietvārdu locījumi','sections':[
('Sistēma','Latviešu valodā lietvārda forma mainās atkarībā no lomas teikumā. Pirms galotnes izvēles nosaki funkciju: kas? kam? ko? kur? utt.'),
('Locījumi','Nominatīvs — kas?; Ģenitīvs — kā? / kam pieder?; Datīvs — kam?; Akuzatīvs — ko?; Lokatīvs — kur?; Vokatīvs — uzruna.'),
('Svarīgs princips','Viena vārda formas jāiemācās kopā ar konstrukciju. Piemēram: klients → klienta → klientam → klientu → klientā.'),
('Kontrasts','uzņēmumam = kam?; uzņēmumu = ko?; uzņēmumā = kur? — nozīmi nosaka teikuma funkcija, nevis pats vārds.') ]},
2:{'title':'Saskaņa','sections':[('Galvenais noteikums','Īpašības vārdam jāatbilst lietvārdam dzimtē, skaitlī un locījumā.'),('Piemērs','jauns klients → jaunam klientam → jaunu klientu → jaunajos klientos.'),('Stratēģija','Vispirms nosaki lietvārda formu, pēc tam pielāgo īpašības vārdu.') ]},
3:{'title':'Prievārdi + locījumi','sections':[('Konstrukcijas','ar — instrumenta/partnera nozīme; bez + Ģenitīvs; pie + Ģenitīvs; no + Ģenitīvs; par + Akuzatīvs; uz + Akuzatīvs virzienā / Ģenitīvs vietas nozīmē atkarībā no konstrukcijas.'),('Kāpēc','Prievārds ir daļa no konstrukcijas: jāmācās nevis tikai prievārds, bet visa vienība — piemēram, runāt ar klientu, bez dokumenta, iet uz biroju.') ]},
4:{'title':'Personas un konjugācija','sections':[('Personas','es, tu, viņš/viņa, mēs, jūs, viņi/viņas.'),('Piemērs','strādāt → es strādāju, tu strādā, mēs strādājam, jūs strādājat, viņi strādā.'),('Stratēģija','Mācies nenoteiksmi kopā ar vismaz 1. un 2. personas tagadnes formām.') ]},
5:{'title':'Laiki','sections':[('Tagadne','Notiekošais vai vispārīgs fakts: Es strādāju uzņēmumā.'),('Pagātne','Notikušais: Vakar es nosūtīju failu.'),('Nākotne','Plānotais/paredzamais: Rīt es nosūtīšu rēķinu.'),('Kāpēc','Laiku nosaka visa teikuma konteksts, ne tikai viens vārds.') ]},
6:{'title':'Noliegums','sections':[('Darbības vārds','ne- + darbības vārds: strādāju → nestrādāju; nosūtu → nenosūtu.'),('Esamība','Man ir līgums → Man nav līguma. Konstrukcija ar nav maina arī lietvārda formu.'),('Pagātne','Man bija laiks → Man nebija laika.') ]},
7:{'title':'Bāzes darba valoda','sections':[('Princips','Profesionāla frāze parasti ir īsa, konkrēta un pieklājīga.'),('Piemēri','Lūdzu, atsūtiet failu. Vai varat pārbaudīt informāciju? Mums nepieciešama papildu informācija.'),('Kļūda','Pārāk sarunvalodīgs vai pārāk sarežģīts formulējums nav automātiski “labāks”.') ]},
8:{'title':'Vajag un jā-','sections':[('vajag','Man vajag pārbaudīt dokumentu. — vajag + infinitīvs.'),('jā-','Man jāpārbauda dokuments. — jā- + 3. personas darbības vārda forma.'),('Kāpēc','Abas konstrukcijas izsaka nepieciešamību, bet gramatiski ir uzbūvētas atšķirīgi.') ]},
9:{'title':'Modālie darbības vārdi + nosacījums','sections':[('Pamats','varu = spēju/iespēju; gribu = vēlmi; vajag = nepieciešamību.'),('Nosacījums','varētu, gribētu, vajadzētu mīkstina izteikumu un der pieklājīgai saziņai.'),('Piemērs','Es varētu palīdzēt. Es gribētu saņemt informāciju. Man vajadzētu pārbaudīt failu.') ]},
10:{'title':'Lai','sections':[('Mērķis','Es pārbaudīju failu, lai atrastu kļūdu.'),('Cits lietojums','Lai tas būtu skaidrs, pievienoju tabulu.'),('Kāpēc','Lai sasaista darbību ar mērķi, vēlmi vai pamudinājumu.') ]},
11:{'title':'Salikti teikumi','sections':[('Cēlonis','jo / tāpēc ka'),('Nosacījums','ja'),('Laiks','kad'),('Pretstats','bet / lai gan'),('Stratēģija','Vispirms nosaki sakarību starp daļām, pēc tam izvēlies saikli.') ]},
12:{'title':'Attieksmes vietniekvārdi','sections':[('kas/kurš','kurš bieži saskaņojas ar konkrētu personu; kas ir vispārīgāks.'),('Funkcija','Darbinieks, kurš sagatavoja failu... / Dokumentu, kuru es nosūtīju...'),('Vieta','Uzņēmums, kurā es strādāju... — lokatīva funkcija.') ]},
13:{'title':'Skaitļa vārdi','sections':[('Skaitīšana','Nominatīvā (skaitīšana): 1 klients; 2–9 klienti; 10+ klientu (daudzskaitļa ģenitīvs): desmit klientu, divdesmit klientu. Citos locījumos skaitļa vārds un lietvārds saskaņojas: ar pieciem klientiem, ar desmit klientiem.'),('Prakse','Datumi, summas un daudzumi jātrenē kā gatavas konstrukcijas.'),('Kāpēc','Skaitļa vārds maina lietvārda skaitlisko formu un dažos modeļos locījumu.') ]},
14:{'title':'Divdabji','sections':[('Atpazīšana','pārbaudīts, sagatavots, pārbaudot — dažādas divdabju formas/lietojums.'),('Mērķis','Sākumā svarīgāk ir atpazīt, ko forma dara teikumā, nevis uzreiz iemācīties visu terminoloģiju.') ]},
15:{'title':'Ciešamā kārta','sections':[('Pamats','Dokuments tiek pārbaudīts. / Dokuments tika pārbaudīts. / Dati tiks pārbaudīti.'),('Kāpēc','Darbības objekts kļūst par teikuma centru; darītāju var nepieminēt.') ]},
16:{'title':'Noteiktā / nenoteiktā forma','sections':[('Nenoteiktā','jauns klients — nav obligāti konkrēti zināms.'),('Noteiktā','jaunais klients — konkrēts/jau zināms objekts.'),('Kontrasts','jauna informācija vs jaunā informācija.') ]},
17:{'title':'Stils un vārdu izvēle','sections':[('Princips','Labāk precīzi un vienkārši nekā gari un miglaini.'),('Piemērs','Lūdzu, atsūtiet informāciju līdz piektdienai.'),('Darba situācija','Izvēlei jāatbilst adresātam: kolēģis, klients, vadītājs, partneris.') ]},
18:{'title':'Integrētā prakse','sections':[('Algoritms','1) izproti nozīmi; 2) atrodi konstrukciju; 3) nosaki vārda lomu; 4) izveido formu; 5) pārbaudi saskaņu, laiku un stilu.'),('Mērķis','Jauktajos uzdevumos vairs nav norādes “šis ir datīvs” — tev pašam tas jāatpazīst.') ]},
}

CASES = ['Nominatīvs','Ģenitīvs','Datīvs','Akuzatīvs','Lokatīvs','Vokatīvs']

# Starter lexicon. It is curated for learning and is NOT a replacement for Tēzaurs.
NOUNS = {
'klients': ('клиент','vīriešu', ['klients','klienta','klientam','klientu','klientā','klient!'], ['klienti','klientu','klientiem','klientus','klientos','klienti!']),
'uzņēmums': ('компания, предприятие','vīriešu', ['uzņēmums','uzņēmuma','uzņēmumam','uzņēmumu','uzņēmumā','uzņēmum!'], ['uzņēmumi','uzņēmumu','uzņēmumiem','uzņēmumus','uzņēmumos','uzņēmumi!']),
'dokuments': ('документ','vīriešu', ['dokuments','dokumenta','dokumentam','dokumentu','dokumentā','dokuments!'], ['dokumenti','dokumentu','dokumentiem','dokumentus','dokumentos','dokumenti!']),
'piegādātājs': ('поставщик','vīriešu', ['piegādātājs','piegādātāja','piegādātājam','piegādātāju','piegādātājā','piegādātāj!'], ['piegādātāji','piegādātāju','piegādātājiem','piegādātājus','piegādātājos','piegādātāji!']),
'rēķins': ('счёт','vīriešu', ['rēķins','rēķina','rēķinam','rēķinu','rēķinā','rēķin!'], ['rēķini','rēķinu','rēķiniem','rēķinus','rēķinos','rēķini!']),
'informācija': ('информация','sieviešu', ['informācija','informācijas','informācijai','informāciju','informācijā','informācija!'], ['informācijas','informāciju','informācijām','informācijas','informācijās','informācijas!']),
'uzdevums': ('задача','vīriešu', ['uzdevums','uzdevuma','uzdevumam','uzdevumu','uzdevumā','uzdevum!'], ['uzdevumi','uzdevumu','uzdevumiem','uzdevumus','uzdevumos','uzdevumi!']),
'darbinieks': ('сотрудник','vīriešu', ['darbinieks','darbinieka','darbiniekam','darbinieku','darbiniekā','darbiniek!'], ['darbinieki','darbinieku','darbiniekiem','darbiniekus','darbiniekos','darbinieki!']),
'piegāde': ('доставка, поставка','sieviešu', ['piegāde','piegādes','piegādei','piegādi','piegādē','piegāde!'], ['piegādes','piegāžu','piegādēm','piegādes','piegādēs','piegādes!']),
'ziņa': ('сообщение','sieviešu', ['ziņa','ziņas','ziņai','ziņu','ziņā','ziņa!'], ['ziņas','ziņu','ziņām','ziņas','ziņās','ziņas!']),
'kļūda': ('ошибка','sieviešu', ['kļūda','kļūdas','kļūdai','kļūdu','kļūdā','kļūda!'], ['kļūdas','kļūdu','kļūdām','kļūdas','kļūdās','kļūdas!']),
'fails': ('файл','vīriešu', ['fails','faila','failam','failu','failā','fail!'], ['faili','failu','failiem','failus','failos','faili!']),
'projekts': ('проект','vīriešu', ['projekts','projekta','projektam','projektu','projektā','projekt!'], ['projekti','projektu','projektiem','projektus','projektos','projekti!']),
'laiks': ('время','vīriešu', ['laiks','laika','laikam','laiku','laikā','laik!'], ['laiki','laiku','laikiem','laikus','laikos','laiki!']),
'darbs': ('работа','vīriešu', ['darbs','darba','darbam','darbu','darbā','darb!'], ['darbi','darbu','darbiem','darbus','darbos','darbi!']),

}

ADJ = {
'jauns': {'ru':'новый','m':['jauns','jauna','jaunam','jaunu','jaunā','jaunais'],'p':['jauni','jaunu','jauniem','jaunus','jaunos','jaunie']},
'labs': {'ru':'хороший','m':['labs','laba','labam','labu','labā','labais'],'p':['labi','labu','labiem','labus','labos','labie']},
'svarīgs': {'ru':'важный','m':['svarīgs','svarīga','svarīgam','svarīgu','svarīgā','svarīgais'],'p':['svarīgi','svarīgu','svarīgiem','svarīgus','svarīgos','svarīgie']},
'papildu': {'ru':'дополнительный','m':['papildu','papildu','papildu','papildu','papildu','papildu'],'p':['papildu']*6},
'konkrēts': {'ru':'конкретный','m':['konkrēts','konkrēta','konkrētam','konkrētu','konkrētā','konkrētais'],'p':['konkrēti','konkrētu','konkrētiem','konkrētus','konkrētos','konkrētie']},
}

VERBS = {
'strādāt': {'ru':'работать','present':['strādāju','strādā','strādā','strādājam','strādājat','strādā'],'past':['strādāju','strādāji','strādāja','strādājām','strādājāt','strādāja'],'future':['strādāšu','strādāsi','strādās','strādāsim','strādāsiet','strādās']},
'nosūtīt': {'ru':'отправлять','present':['nosūtu','nosūti','nosūta','nosūtām','nosūtāt','nosūta'],'past':['nosūtīju','nosūtīji','nosūtīja','nosūtījām','nosūtījāt','nosūtīja'],'future':['nosūtīšu','nosūtīsi','nosūtīs','nosūtīsim','nosūtīsiet','nosūtīs']},
'pārbaudīt': {'ru':'проверять','present':['pārbaudu','pārbaudi','pārbauda','pārbaudām','pārbaudāt','pārbauda'],'past':['pārbaudīju','pārbaudīji','pārbaudīja','pārbaudījām','pārbaudījāt','pārbaudīja'],'future':['pārbaudīšu','pārbaudīsi','pārbaudīs','pārbaudīsim','pārbaudīsiet','pārbaudīs']},
'rakstīt': {'ru':'писать','present':['rakstu','raksti','raksta','rakstām','rakstāt','raksta'],'past':['rakstīju','rakstīji','rakstīja','rakstījām','rakstījāt','rakstīja'],'future':['rakstīšu','rakstīsi','rakstīs','rakstīsim','rakstīsiet','rakstīs']},
'runāt': {'ru':'говорить','present':['runāju','runā','runā','runājam','runājat','runā'],'past':['runāju','runāji','runāja','runājām','runājāt','runāja'],'future':['runāšu','runāsi','runās','runāsim','runāsiet','runās']},
'gaidīt': {'ru':'ждать','present':['gaidu','gaidi','gaida','gaidām','gaidāt','gaida'],'past':['gaidīju','gaidīji','gaidīja','gaidījām','gaidījāt','gaidīja'],'future':['gaidīšu','gaidīsi','gaidīs','gaidīsim','gaidīsiet','gaidīs']},
'vadīt': {'ru':'вести, руководить','present':['vadu','vadi','vada','vadām','vadāt','vada'],'past':['vadīju','vadīji','vadīja','vadījām','vadījāt','vadīja'],'future':['vadīšu','vadīsi','vadīs','vadīsim','vadīsiet','vadīs']},
'atrast': {'ru':'найти','present':['atrodu','atrodi','atrod','atrodam','atrodat','atrod'],'past':['atradu','atradi','atrada','atradām','atradāt','atrada'],'future':['atradīšu','atradīsi','atradīs','atradīsim','atradīsiet','atradīs']},
}

WORK_SITUATIONS = [
('Klientam jānosūta dokuments','Klients lūdz nosūtīt dokumentu vēlreiz. Uzraksti īsu un pieklājīgu atbildi.','Lietot: lūdzu, atsūtiet, dokumentu, vēlreiz.'),
('Problēma ar pasūtījumu','Pasūtījumā ir kļūda. Paskaidro kolēģim, kas noticis un ko darīsi tālāk.','Lietot: pārbaudīt, kļūda, nosūtīt, vajadzētu.'),
('Darbs no mājām','Informē vadītāju, ka šodien strādāsi no mājām.','Lietot: šodien, strādāšu, no mājām, ja nepieciešams.'),
('Lūgums partnerim','Pieklājīgi palūdz piegādātājam atsūtīt rēķinu.','Lietot: lūdzu, atsūtiet, rēķinu.'),
('Termiņa kavējums','Informē klientu, ka atbilde būs pieejama rīt, un norādi iemeslu.','Lietot: atvainojiet, rīt, informācija, nepieciešams.'),
]
INTERVIEW = [
('Pastāstiet par sevi.','5–7 teikumi par pieredzi, prasmēm un interesēm.'),
('Kādi bija jūsu galvenie pienākumi iepriekšējā darbā?','Nosauc 3–5 konkrētus pienākumus un vienu rezultātu.'),
('Kāpēc jūs interesē šis darbs?','2–4 teikumi bez pārmērīgas vispārināšanas.'),
('Kā jūs rīkojaties, ja pamanāt kļūdu?','Apraksti secību: pamanīt → pārbaudīt → izlabot → informēt.'),
('Kā jūs organizējat darbu ar vairākiem uzdevumiem?','Izskaidro prioritizēšanu un termiņus.'),
]

# Exercise seeds: topic, type, template/question, answer, why, rule, example, skill, difficulty
SEEDS = [
(1,'text','Es runāju ar ___ (klients).','klientu','Pēc ar šajā konstrukcijā lieto formu klientu.','ar + forma: ar klientu / ar klientiem.','Es runāju ar klientu.','prievārds+locījums',1),
(1,'text','Es nosūtīju ___ (dokuments).','dokumentu','Nosūtīju ko? — dokumentu.','Akuzatīvs atbild uz ko?','Es nosūtīju dokumentu.','akuzatīvs',1),
(1,'text','Mēs strādājam ___ (uzņēmums).','uzņēmumā','Strādājam kur? — uzņēmumā.','Lokatīvs atbild uz kur?','Mēs strādājam uzņēmumā.','lokatīvs',1),
(1,'text','Es palīdzēju ___ (klients).','klientam','Palīdzēju kam? — klientam.','Datīvs atbild uz kam?','Es palīdzēju klientam.','datīvs',2),
(1,'choice','Izvēlies: ___ atrodas Rīgā.',['Uzņēmums','Uzņēmumu','Uzņēmumam','Uzņēmumā'],'Uzņēmums ir teikuma priekšmets.','Nominatīvs — kas?','Uzņēmums atrodas Rīgā.','nominatīvs',1),
(2,'text','Es nosūtīju ___ (jauns dokuments).','jaunu dokumentu','Ko? — jaunu dokumentu. Abiem vārdiem jābūt akuzatīvā.','Saskaņa pēc locījuma un skaitļa.','Es nosūtīju jaunu dokumentu.','saskaņa',1),
(2,'text','Mēs runājām ar ___ (jauns klients).','jaunu klientu','Pēc ar šeit vienība ir vienskaitļa forma.','Īpašības vārdam jāatbilst lietvārdam.','Mēs runājām ar jaunu klientu.','saskaņa',1),
(2,'text','Es redzu ___ (svarīgs dokuments).','svarīgu dokumentu','Ko? — svarīgu dokumentu.','Akuzatīvs abiem vārdiem.','Es redzu svarīgu dokumentu.','saskaņa',1),
(3,'text','Mēs sākam sapulci ___ klienta. (без)','bez','Bez prasa ģenitīvu: bez klienta.','bez + Ģenitīvs','Mēs sākam sapulci bez klienta.','prievārds+locījums',1),
(3,'text','Mēs runājām ___ projektu.','par','Runāt par kaut ko ir konstrukcija ar par.','par + Akuzatīvs konkrētā nozīmē','Mēs runājām par projektu.','prievārds+locījums',1),
(3,'choice','Es eju ___ biroju.',['uz','no','bez','pie'],'Virziens uz biroju → uz + Akuzatīvs.','uz + Akuzatīvs virziena nozīmē','Es eju uz biroju.','prievārds+locījums',1),
(4,'text','___ strādāju no mājām.','Es','Ar es lieto 1. personas formu strādāju.','Persona + darbības vārda forma.','Es strādāju no mājām.','persona',1),
(4,'text','Tu ___ (nosūtīt) failu.','nosūti','2. persona vienskaitlī tagadnē: nosūti.','tu + tagadne','Tu nosūti failu.','persona',1),
(4,'text','Mēs ___ (pārbaudīt) datus.','pārbaudām','1. persona daudzskaitlī: pārbaudām.','mēs + tagadne','Mēs pārbaudām datus.','persona',1),
(5,'text','Vakar es ___ (rakstīt) e-pastu.','rakstīju','Vakar signalizē par pagātni.','vakar + pagātne','Vakar es rakstīju e-pastu.','laiks',1),
(5,'text','Rīt es ___ (nosūtīt) rēķinu.','nosūtīšu','Rīt signalizē par nākotni.','rīt + nākotne','Rīt es nosūtīšu rēķinu.','laiks',1),
(5,'choice','Šobrīd viņa ___.',['strādāja','strādā','strādās','strādāt'],'Šobrīd → tagadne.','šobrīd + tagadne','Šobrīd viņa strādā.','laiks',1),
(6,'text','Es ___ (sūtīt, noliegums) šo failu.','nesūtu','Vienkāršā tagadnes noliegumā ne- pievieno formai: nesūtu.','ne- + darbības vārds','Es nesūtu šo failu.','noliegums',1),
(6,'text','Man ___ līguma.','nav','Konstrukcija ir man ir / man nav.','nav + lietvārds ģenitīvā','Man nav līguma.','noliegums',1),
(7,'choice','Profesionālāk:',['Atsūti man to fiksi.','Lūdzu, atsūtiet failu.','Dodiet failu tagad!','Vai jūs vispār varat failu?'],'Otrais variants ir neitrāls un pieklājīgs.','Profesionāls stils: skaidrība + pieklājība.','Lūdzu, atsūtiet failu.','stils',1),
(7,'text','Vai varat ___ dokumentu?','atsūtīt|nosūtīt','Pēc varat seko infinitīvs.','varēt + infinitīvs','Vai varat atsūtīt dokumentu?','modāls+infinitīvs',1),
(8,'text','Man ___ dati. (pārbaudīt)','jāpārbauda','Jā- konstrukcija: man jāpārbauda.','jā- + 3. personas darbības vārda forma','Man jāpārbauda dati.','vajag+ja',1),
(8,'choice','Pareizi:',['Man vajag pārbaudu datus.','Man vajag pārbaudīt datus.','Man jāvajag pārbaudīt datus.','Es vajag pārbaudīt datus.'],'vajag + infinitīvs.','vajag + nenoteiksme','Man vajag pārbaudīt datus.','vajag',1),
(8,'text','Tev ___ rēķins. (nosūtīt)','jānosūta','Jā- konstrukcija: tev jānosūta.','jā- + 3. personas forma','Tev jānosūta rēķins.','jā-konstrukcija',1),
(9,'text','Es ___ palīdzēt, ja vajadzēs. (varēt)','varētu','Varētu izsaka hipotētisku/maigu iespēju.','varēt → varētu','Es varētu palīdzēt.','nosacījums',2),
(9,'text','Man ___ pārbaudīt šo vēlreiz. (vajadzēt)','vajadzētu','Vajadzētu ir maigāks ieteikums/nepieciešamība.','vajadzēt → vajadzētu','Man vajadzētu pārbaudīt šo vēlreiz.','nosacījums',2),
(9,'choice','Pieklājīgāk:',['Es gribu jūsu datus.','Es gribētu saņemt jūsu datus.','Dodiet datus.','Man vajag datus tagad.'],'Gribētu mīkstina vēlmi.','gribēt → gribētu','Es gribētu saņemt informāciju.','stils+nosacījums',2),
(10,'text','Es pārbaudīju failu, ___ atrastu kļūdu.','lai','Te ir mērķis: pārbaudīju, lai atrastu.','lai + mērķis','Es pārbaudīju failu, lai atrastu kļūdu.','lai',2),
(10,'choice','Pareizi:',['Lai tas būtu skaidrs, pievienoju tabulu.','Jo tas būtu skaidrs, pievienoju tabulu.','Par tas būtu skaidrs, pievienoju tabulu.','Kad tas būtu skaidrs, pievienoju tabulu.'],'Lai ievada mērķa/paskaidrojuma konstrukciju.','lai konstrukcija','Lai tas būtu skaidrs, pievienoju tabulu.','lai',2),
(11,'text','Es nosūtīju failu, ___ informācija bija vajadzīga.','jo|tāpēc ka','Jo izsaka iemeslu.','jo = iemesls','Es nosūtīju failu, jo informācija bija vajadzīga.','saikļi',2),
(11,'text','___ būs nepieciešams, es pārbaudīšu datus. (nosacījums)','Ja','Ja ievada nosacījumu.','ja = nosacījums','Ja būs nepieciešams, es pārbaudīšu datus.','saikļi',2),
(11,'choice','Pretstatu vislabāk izsaka:',['jo','bet','lai','ja'],'Bet izsaka pretstatu.','bet = pretstats','Informācija ir gatava, bet fails vēl nav nosūtīts.','saikļi',2),
(12,'text','Darbinieks, ___ sagatavoja failu, ir birojā.','kurš|kas','Darbinieks ir darbības veicējs: kurš sagatavoja?','kurš — subjekta funkcija','Darbinieks, kurš sagatavoja failu, ir birojā.','att-vietniekvārdi',2),
(12,'text','Dokumentu, ___ es nosūtīju, pārbaudīja kolēģis.','kuru|ko','Es nosūtīju ko? dokumentu → kuru.','kuru — akuzatīva funkcija','Dokumentu, kuru es nosūtīju, pārbaudīja kolēģis.','att-vietniekvārdi',2),
(12,'text','Uzņēmums, ___ es strādāju, atrodas Rīgā.','kurā|kur','Strādāt kur? uzņēmumā → kurā.','kurā — lokatīva funkcija','Uzņēmums, kurā es strādāju, atrodas Rīgā.','att-vietniekvārdi',2),
(13,'text','1 ___ (klients)','klients','Pēc 1 lieto vienskaitļa formu.','1 + vienskaitlis','1 klients','skaitlis',1),
(13,'text','2 ___ (klients)','klienti','Pēc 2–9 lieto daudzskaitļa nominatīvu.','2–9 + daudzskaitļa nominatīvs','2 klienti','skaitlis',1),
(13,'choice','Kura forma pareiza ar skaitli 5?',['5 klienti','5 klientu','5 klientus','5 klienta'],'Ar skaitļiem 2–9 lieto daudzskaitļa nominatīvu.','2–9 + daudzskaitļa nominatīvs','5 klienti','skaitlis',1),
(13,'choice','Kura forma pareiza ar skaitli 10?',['10 klienti','10 klientu','10 klientus','10 klients'],'Ar skaitli 10 un lielākiem lieto daudzskaitļa ģenitīvu.','10+ + daudzskaitļa ģenitīvs','10 klientu','skaitlis',2),
(14,'choice','Kurš vārds ir divdabis?',['pārbaudīts','pārbaudīt','pārbaude','pārbaudu'],'Pārbaudīts raksturo pabeigtu darbību uz objektu.','divdabis raksturo darbību/rezultātu','pārbaudīts dokuments','divdabis',2),
(14,'text','___ dokumentu, es pamanīju kļūdu.','Pārbaudot','-ot forma šeit izsaka papildu/vienlaicīgu darbību.','-ot konstrukcija','Pārbaudot dokumentu, es pamanīju kļūdu.','divdabis',2),
(15,'choice','Dokuments ___.',['pārbauda','tiek pārbaudīts','pārbaudīt','pārbaudīja'],'Objekts saņem darbību: tiek pārbaudīts.','tiek + divdabis','Dokuments tiek pārbaudīts.','ciešamā kārta',2),
(15,'text','Dati ___ vakar.','tika pārbaudīti','Vakar → pagātne; ciešamā kārta: tika pārbaudīti.','tika + divdabis','Dati tika pārbaudīti vakar.','ciešamā kārta',2),
(16,'choice','Konkrēts, jau zināms objekts:',['jauns klients','jaunais klients','jaunu klients','jaunā klientu'],'Noteiktā forma jaunais norāda uz konkrētu objektu.','noteiktā forma','Jaunais klients jau ir ieradies.','noteiktā forma',2),
(16,'text','Es gaidu ___ klientu.','jauno','Klients ir akuzatīvā; noteiktā forma ir jauno.','noteiktā forma + akuzatīvs','Es gaidu jauno klientu.','noteiktā forma',2),
(17,'choice','Dabiskāk profesionāli:',['Lūdzu, atsūtiet informāciju.','Es ļoti lūdzu Jūs, ja iespējams, varbūt atsūtīt informāciju.','Atsūtiet info ASAP.','Dod informāciju.'],'Pirmais variants ir īss, pieklājīgs un neitrāls.','Profesionāls stils: skaidrība + pieklājība.','Lūdzu, atsūtiet informāciju.','stils',1),
(17,'text','Lūdzu, ___ man, ja būs jautājumi.','uzrakstiet|atrakstiet|rakstiet','Pieklājīgā uzruna uz jūs: uzrakstiet.','jūs + pavēles izteiksme','Lūdzu, uzrakstiet man, ja būs jautājumi.','stils',1),
(18,'text','Ja informācija būs vajadzīga, es to ___.','nosūtīšu|atsūtīšu','Nosacījums attiecas uz nākotni, tāpēc galvenajā teikumā nosūtīšu.','ja + nākotnes konteksts','Ja informācija būs vajadzīga, es to nosūtīšu.','integrēts',3),
(18,'choice','Es strādāju ___ uzņēmumā, kurā ___ e‑komercijas projektu.',['šis; vada','šajā; vadu','šajā; vadīju','šajā; vadāt'],'šajā = lokatīvs; ar es — vadu.','integrēts: vieta + persona','Es strādāju šajā uzņēmumā, kurā vadu e‑komercijas projektu.','integrēts',3),
]

import lexicon  # noqa: E402,F401  (extends NOUNS/ADJ/VERBS in place; v2.4)
