# -*- coding: utf-8 -*-
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from letonika_api import parse_letonika_html

def _table(rows, cols=3):
    return '<table><tr><th></th><th>Vienskaitlis</th><th>Daudzskaitlis</th></tr>' + ''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a,b,c in rows) + '</table>'

def _build_noun_fixture():
    cases=[('Nominatīvs','noteikums','noteikumi'),('Ģenitīvs','noteikuma','noteikumu'),('Datīvs','noteikumam','noteikumiem'),('Akuzatīvs','noteikumu','noteikumus'),('Lokatīvs','noteikumā','noteikumos'),('Vokatīvs','noteikum','noteikumi')]
    d=[('Nominatīvs','noteikumiņš','noteikumiņi'),('Ģenitīvs','noteikumiņa','noteikumiņu'),('Datīvs','noteikumiņam','noteikumiņiem'),('Akuzatīvs','noteikumiņu','noteikumiņus'),('Lokatīvs','noteikumiņā','noteikumiņos'),('Vokatīvs','noteikumiņ','noteikumiņi')]
    html='<p>noteikumus - lietvārds; pamatforma: noteikums; vīriešu dzimte; daudzskaitlis; akuzatīvs;</p>'+_table(cases)+_table(d)
    return parse_letonika_html(html,'noteikumus','x')

def _verb_table(rows):
    return '<table>' + ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</table>'

def _build_verb_fixture():
    ind=[('Es','runāju','runāju','runāšu'),('Tu','runā','runāji','runāsi'),('Viņš; viņa','runā','runāja','runās'),('Mēs','runājam','runājām','runāsim'),('Jūs','runājat','runājāt','runāsiet; runāsit'),('Viņi; viņas','runā','runāja','runās')]
    rep=[('Es','runājot','runāšot'),('Tu','runājot','runāšot'),('Viņš; viņa','runājot','runāšot'),('Mēs','runājot','runāšot'),('Jūs','runājot','runāšot'),('Viņi; viņas','runājot','runāšot')]
    cond=[('Es','runātu'),('Tu','runātu'),('Viņš; viņa','runātu'),('Mēs','runātu'),('Jūs','runātu'),('Viņi; viņas','runātu')]
    need=[('Man','jārunā'),('Tev','jārunā'),('Viņam; viņai','jārunā'),('Mums','jārunā'),('Jums','jārunā'),('Viņiem; viņām','jārunā')]
    imp=[('1. persona','-','runāsim'),('2. persona','runā','runājiet'),('3. persona','lai runā','lai runā')]
    html='<p>runāt - darbības vārds; pamatforma: runāt; nenoteiksme;</p>'+_verb_table(ind)+_verb_table(imp)+_verb_table(rep)+_verb_table(cond)+_verb_table(need)
    return parse_letonika_html(html,'runāt','x')

class TestLetonikaParser(unittest.TestCase):
    def test_noun_and_diminutive(self):
        x=_build_noun_fixture()
        self.assertEqual(x['lemma'],'noteikums')
        self.assertEqual([s['kind'] for s in x['sections']],['noun','noun_diminutive'])
        self.assertEqual(x['sections'][0]['rows'][2]['singular'],'noteikumam')
        self.assertEqual(x['sections'][1]['rows'][0]['plural'],'noteikumiņi')

    def test_verb_sections(self):
        x=_build_verb_fixture()
        kinds=[s['kind'] for s in x['sections']]
        for expected in ['verb_infinitive','verb_indicative','verb_imperative','verb_reported','verb_conditional','verb_necessity']:
            self.assertIn(expected,kinds)
        i=next(s for s in x['sections'] if s['kind']=='verb_indicative')
        self.assertEqual(i['rows'][4]['future'],'runāsiet; runāsit')

if __name__=='__main__':
    unittest.main(verbosity=2)
