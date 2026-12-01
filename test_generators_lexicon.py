# -*- coding: utf-8 -*-
"""Pure-Python tests (no Qt): lexicon paradigms, generator correctness oracles, variety, no immediate repeats."""
import random, re, sys, os, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content, lexicon as L, generators as G
from content import NOUNS, VERBS, ADJ

class Lexicon(unittest.TestCase):
    def test_helpers_reproduce_handwritten_originals(self):
        for k in ['strādāt', 'runāt', 'nosūtīt', 'pārbaudīt', 'rakstīt', 'gaidīt', 'vadīt']:
            kind = 'a' if k in ('strādāt', 'runāt') else 'i'; pr, pa, fu = L._reg(k, kind); o = VERBS[k]
            self.assertEqual((pr, pa, fu), (o['present'], o['past'], o['future']), k)
        for k in ['klients', 'uzņēmums', 'dokuments', 'rēķins', 'fails', 'projekts', 'darbs', 'laiks']:
            st = NOUNS[k][2][1][:-1]; self.assertEqual(L._m(st, 'x')[2][:5], NOUNS[k][2][:5], k); self.assertEqual(L._m(st, 'x')[3][:5], NOUNS[k][3][:5], k)
    def test_known_forms(self):  # hand-checked against Latvian grammar
        pl = lambda k, i: NOUNS[k][3][i]; sg = lambda k, i: NOUNS[k][2][i]
        self.assertEqual([pl('sapulce', 1), pl('prece', 1), pl('atbilde', 1), pl('vēstule', 1), pl('vakance', 1)], ['sapulču', 'preču', 'atbilžu', 'vēstuļu', 'vakanču'])
        self.assertEqual([sg('termiņš', 3), sg('programma', 4), pl('piedāvājums', 2), sg('cena', 2), sg('kolēģis', 3)], ['termiņu', 'programmā', 'piedāvājumiem', 'cenai', 'kolēģi'])
        self.assertEqual(VERBS['sagatavot']['future'][0], 'sagatavošu'); self.assertEqual(VERBS['meklēt']['past'][3], 'meklējām')
        self.assertEqual(VERBS['lasīt']['present'][4], 'lasāt'); self.assertEqual(G.imperative('lasīt'), 'lasiet'); self.assertEqual(G.imperative('meklēt'), 'meklējiet')
        self.assertEqual(G.imperative('strādāt'), 'strādājiet'); self.assertEqual(G.imperative('nosūtīt'), 'nosūtiet')
        a = ADJ['jauns']; self.assertEqual((a['dm'][3], a['df'][1], a['dp'][2], a['dfp'][4], a['fp'][2]), ('jauno', 'jaunās', 'jaunajiem', 'jaunajās', 'jaunām'))
    def test_every_noun_has_unique_core_forms_and_sizes(self):
        for k, (ru, g, sg, pl) in NOUNS.items():
            self.assertEqual((len(sg), len(pl)), (6, 6), k); import vocab_x; self.assertGreaterEqual(len(set(sg[:5])), 4 if k in vocab_x.NOUNS_X else 5, k); self.assertTrue(ru and g in ('vīriešu', 'sieviešu'))
    def test_vocabulary_grew(self):
        self.assertGreaterEqual((len(NOUNS), len(VERBS), len(ADJ)), (45, 25, 12))
    def test_all_verb_objects_exist(self):
        for v, objs in L.VERB_OBJ.items():
            self.assertIn(v, VERBS, v)
            for o in objs: self.assertIn(o, NOUNS, (v, o))
        for v in L.PARTICIPLES: self.assertIn(v, VERBS)
        for grp in L.GROUPS.values():
            for o in grp: self.assertIn(o, NOUNS, o)

class Generators(unittest.TestCase):
    N = 600
    def gen(self, t, n=None): r = random.Random(100 + t); return [G.generate(t, r, avoid_repeats=False) for _ in range(n or self.N)]
    def test_every_topic_valid_and_answerable(self):
        for t in range(1, 19):
            for e in self.gen(t, 400):
                self.assertEqual(e['topic_id'], t)
                for f in ('question', 'correct', 'why', 'rule', 'example'): self.assertTrue(str(e[f]).strip(), (t, f, e))
                self.assertIn('___', e['question']) if e['etype'] == 'text' else self.assertIn(e['correct'], e['options'])
                self.assertTrue(t == 13 or e['example'].rstrip()[-1] in '.?!,', e['example'])
                self.assertNotIn('___', e['example']); self.assertNotIn('(', e['example'].split()[-1])
    def test_example_contains_a_correct_answer(self):
        for t in range(1, 19):
            for e in self.gen(t, 300): self.assertTrue(any(a.strip().lower() in e['example'].lower() for a in e['correct'].split('|')), e)
    def test_topic1_cases_oracle(self):
        for e in self.gen(1):
            l = re.search(r'\(([\w-]+)\)', e['question']).group(1)
            self.assertIn(e['correct'], NOUNS[l][2][:5])
    def test_topic4_5_6_person_matches_form(self):
        P = {'es': 0, 'tu': 1, 'viņš': 2, 'viņa': 2, 'mēs': 3, 'jūs': 4, 'viņi': 5, 'viņas': 5}
        for t, key in ((4, 'present'), (5, None), (6, None)):
            for e in self.gen(t):
                if ' nav ' in e['question']: continue
                m = re.search(r'\((\w+)(?:, noliegums)?\)\.?$', e['question']); v = m.group(1)
                toks = re.sub(r'[^\wāčēģīķļņšūž ]', '', e['question'].split(' ___')[0].lower()).split(); idx = P[toks[-1]]
                forms = [f for k in ('present', 'past', 'future') for f in [VERBS[v][k][idx]]]
                base = e['correct'][2:] if e['correct'].startswith('ne') and 'noliegums' in e['question'] else e['correct']
                self.assertIn(base, forms, e)
    def test_topic5_tense_word_matches_tense(self):
        for e in self.gen(5):
            w = e['question'].split(' ___')[0]; v = re.search(r'\((\w+)\)$', e['question']).group(1)
            idx = [i for i, s in enumerate(('es', 'tu', 'viņš', 'viņa', 'mēs', 'jūs', 'viņi', 'viņas')) if w.lower().endswith(s)][0]; idx = [0, 1, 2, 2, 3, 4, 5, 5][idx]
            key = 'past' if w.startswith(tuple(G.TIMES['p'])) else 'future' if w.startswith(tuple(G.TIMES['f'])) else 'present'
            self.assertEqual(e['correct'], VERBS[v][key][idx], e)
    def test_topic8_ja_uses_third_person(self):
        for e in self.gen(8):
            v = re.search(r'\((\w+)\)$', e['question']).group(1)
            self.assertIn(e['correct'], ('jā' + VERBS[v]['present'][2], v))
    def test_topic9_conditional_forms(self):
        ok = {'varēt': 'varētu', 'gribēt': 'gribētu', 'vajadzēt': 'vajadzētu'}
        for e in self.gen(9):
            v = re.search(r'\((\w+)\)$', e['question']).group(1); self.assertEqual(e['correct'], ok.get(v, v))
    def test_topic11_hint_and_tense_logic(self):
        for e in self.gen(11):
            self.assertRegex(e['question'], r'\((iemesls|nosacījums|laiks|pretstats|satura teikums)\)$')
            if e['correct'] == 'ja': self.assertNotRegex(e['question'].split(',')[0], r'\b(\w+ēju|\w+īju|\w+ājām|\w+ījām|\w+ojām)\b|pārbaudījām')
    def test_topic13_numerals(self):
        for e in self.gen(13):
            m = re.match(r'(\d+) ___ \((\w+)\)$', e['question']); n, l = int(m.group(1)), m.group(2)
            self.assertEqual(e['correct'], NOUNS[l][2][0] if n == 1 else NOUNS[l][3][0] if n <= 9 else NOUNS[l][3][1])
        got = {(e['question'], e['correct']) for e in self.gen(13, 3000)}
        self.assertIn(('10 ___ (klients)', 'klientu'), got); self.assertNotIn(('10 ___ (klients)', 'klienti'), got); self.assertIn(('5 ___ (klients)', 'klienti'), got)
    def test_topic14_15_agreement(self):
        for e in self.gen(15):
            m = re.match(r'(.+?) (\w+) ___ \((\w+)\)\.$', e['question'])
            self.assertTrue(e['correct'].split()[0] in ('tiek', 'tika', 'tiks'))
        for e in self.gen(14):
            if 'ir ___' in e['question']:
                l = e['question'].split()[0].lower(); lemma = [k for k, v in NOUNS.items() if l in (v[2][0], v[3][0])][0]; pl = l == NOUNS[lemma][3][0] and l != NOUNS[lemma][2][0]
                fem = NOUNS[lemma][1] == 'sieviešu'; end = e['correct'][-2:]
                self.assertEqual(e['correct'][-1], {(0, 0): 's', (0, 1): 'i', (1, 0): 'a', (1, 1): 's'}[(int(fem), int(pl))], e)
    def test_topic16_definite_forms(self):
        for e in self.gen(16):
            d = 'nenoteikts' not in e['question']; self.assertEqual(e['correct'].endswith(('ais', 'ajā', 'o', 'ie')) or e['question'].startswith('Šī') and e['correct'].endswith('ā'), d, e)
    def test_variety_floor(self):
        floors = {1: 400, 2: 400, 3: 40, 4: 400, 5: 400, 6: 400, 7: 120, 8: 400, 9: 150, 10: 100, 11: 100, 12: 80, 13: 150, 14: 150, 15: 400, 16: 400, 17: 12, 18: 400}
        for t, f in floors.items():
            d = len({e['question'] for e in self.gen(t, 3000)}); self.assertGreaterEqual(d, f, f'topic {t}: {d}')
    def test_no_immediate_repeats(self):
        r = random.Random(5); G._RECENT.clear()
        for t in (1, 4, 13, 17):
            qs = [G.generate(t, r)['question'] for _ in range(30)]
            self.assertEqual(len(qs[-8:]), len(set(qs[-8:])), (t, qs[-8:]))
    def test_topic7_requests_are_natural(self):
        for e in self.gen(7, 600):
            if e['etype'] == 'text':
                self.assertNotIn(' man ', e['question']); v = re.search(r'\((\w+)\)$', e['question']).group(1)
                self.assertIn(v, dict(G.IMP_PAIRS)); self.assertNotEqual(v, 'labot')       # izlabot, not "labojiet man kļūdu"
    def test_adjective_noun_combinations_filtered(self):
        for t in (2, 16, 18):
            for e in self.gen(t, 1500):
                for lemma, bad in G.BAD_ADJ.items():
                    if lemma in NOUNS and any(f' {n}' in e['question'] for n in (NOUNS[lemma][2][0], NOUNS[lemma][2][3])) and ('(' in e['question']):
                        adj = re.search(r'\((\w+)[;)]', e['question'].split('. (')[-1] if '. (' in e['question'] else e['question'].split(' (')[-1])
                        if adj and adj.group(1) in ADJ: self.assertNotIn(adj.group(1), bad, e['question'])
    def test_job_search_sentences_use_man(self):
        for e in self.gen(8, 1500):
            if 'vakance' in e['example']: self.assertTrue(e['question'].startswith(('Man ', 'Vakar man')), e['question'])
    def test_choice_items(self):
        for t in (7, 17):
            for e in self.gen(t, 300):
                if e['etype'] == 'choice': self.assertEqual(len(set(e['options'])), len(e['options'])); self.assertIn(e['correct'], e['options'])

if __name__ == '__main__':
    unittest.main()
