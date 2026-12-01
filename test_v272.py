# -*- coding: utf-8 -*-
import os, sys, unittest, random
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content, generators, semantics, vocab_x, data_lvtb, i18n


class ExtendedDictionary(unittest.TestCase):
    def test_sizes_and_merge(self):
        self.assertGreater(len(vocab_x.NOUNS_X), 300); self.assertGreater(len(vocab_x.VERBS_X), 120); self.assertGreater(len(vocab_x.ADJ_X), 50)
        for k in list(vocab_x.NOUNS_X) + list(vocab_x.VERBS_X) + list(vocab_x.ADJ_X):
            self.assertTrue(k in content.NOUNS or k in content.VERBS or k in content.ADJ, k)

    def test_every_word_has_english_gloss_and_class(self):
        from locales.gloss_en import GLOSS
        for k, t in vocab_x.TAGS_X.items():
            self.assertTrue(GLOSS.get(k), k); self.assertTrue(t['cls'] and t['dom'], k)
            if t['pos'] != 'v': self.assertTrue(t['cls'].isupper() and t['cls'].isascii(), k)       # class names are English identifiers

    def test_noun_tables(self):
        for k, (ru, g, sg, pl) in vocab_x.NOUNS_X.items():
            self.assertIn(g, ('vīriešu', 'sieviešu')); self.assertEqual((len(sg), len(pl)), (6, 6), k)
            self.assertGreaterEqual(len(set(sg[:5])), 4, k); self.assertTrue(sg[5].endswith('!'), k)

    def test_verb_and_adjective_tables(self):
        for k, v in vocab_x.VERBS_X.items():
            for t in ('present', 'past', 'future'): self.assertEqual(len(v[t]), 6, k); self.assertTrue(all(v[t]), k)
        for k, a in vocab_x.ADJ_X.items():
            self.assertEqual([len(a[x]) for x in ('m', 'p', 'f', 'fp', 'dm', 'dp', 'df', 'dfp')], [6, 6, 6, 6, 5, 5, 5, 5], k)

    def test_manual_corrections_present(self):
        self.assertEqual(vocab_x.VERBS_X['aiziet']['present'][2], 'aiziet'); self.assertEqual(vocab_x.VERBS_X['sēdēt']['present'][0], 'sēžu')

    def test_word_cards_render(self):
        import wordview
        for k in vocab_x.NOUNS_X: self.assertIn(k, wordview.noun_html(k))
        for k in vocab_x.VERBS_X: wordview.verb_html(k)
        for k in vocab_x.ADJ_X: wordview.adj_html(k)


class TypedFrames(unittest.TestCase):
    def test_classes_fit_frames(self):
        allowed_ar_vehicle = set(semantics.members(['VEHICLE']))
        frame = [f for f in semantics.FRAMES if 'braucu' in f[2]][0]
        self.assertEqual(set(frame[3]), allowed_ar_vehicle)
        for f in semantics.FRAMES:
            self.assertTrue(f[3], f[2])
            for w in f[3]: self.assertIn(w, content.NOUNS, (f[2], w))

    def test_no_known_nonsense_pairs(self):
        bad = {'braucu': {'gaļa', 'piens', 'dators'}, 'eju uz': {'piens', 'gaļa', 'lietus', 'valsts', 'vieta'}, 'dzeru kafiju': {'gaļa', 'banka', 'klients'}}
        for f in semantics.FRAMES:
            for key, words in bad.items():
                if key in f[2]: self.assertFalse(words & set(f[3]), f[2])

    def test_topic3_has_many_distinct_tasks_and_valid_answers(self):
        r = random.Random(3); seen = set()
        for _ in range(3000):
            e = generators.generate(3, r, False); seen.add((e['question'], e['correct']))
            self.assertIn('___', e['question']); self.assertNotIn('___', e['example'])
        self.assertGreater(len(seen), 450)


class LvtbSentences(unittest.TestCase):
    def test_items(self):
        self.assertGreaterEqual(len(data_lvtb.LVTB_PREP), 60)
        ids = [x[0] for x in data_lvtb.LVTB_PREP]; self.assertEqual(len(ids), len(set(ids)))
        for sid, text, prep, case, noun in data_lvtb.LVTB_PREP:
            self.assertIn(f' {prep} ', text, sid); self.assertEqual(generators.PREP_CASE[prep], case, sid); self.assertIn(noun, text, sid)

    def test_distractors_always_govern_another_case(self):
        r = random.Random(7)
        for _ in range(500):
            e = generators.g3_lvtb(r); opts = e['options']
            self.assertEqual(len(set(opts)), 4); self.assertIn(e['correct'], opts)
            case = generators.PREP_CASE[e['correct']]
            for o in opts:
                if o != e['correct']: self.assertNotEqual(generators.PREP_CASE[o], case)
            self.assertIn('LVTB', e['rule'])

    def test_licence_header(self):
        src = open(os.path.join(os.path.dirname(data_lvtb.__file__), 'data_lvtb.py'), encoding='utf-8').read()
        self.assertIn('CC BY-SA 4.0', src); self.assertIn('UD_Latvian-LVTB', src)


class StyleTopic(unittest.TestCase):
    def test_more_style_tasks(self):
        self.assertGreaterEqual(len(generators.STYLE_POOL), 45)
        for q, o in generators.STYLE_POOL: self.assertEqual(len(o), 4); self.assertEqual(len(set(o)), 4, q)
        self.assertEqual(len({q for q, o in generators.STYLE_POOL}), len(generators.STYLE_POOL))


class DoubtListAndSources(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app, tempfile
        from PySide6.QtWidgets import QApplication
        cls.app = app; cls.qa = QApplication.instance() or QApplication([]); app.DB_PATH = os.path.join(tempfile.mkdtemp(), 'v272.db'); cls.w = app.App(); cls.w.show()

    def test_doubt_is_stored_locally_deduplicated_and_copyable(self):
        w = self.w; e = generators.generate(3, random.Random(1), False); e = dict(e); e['id'] = -1
        self.assertEqual(w.db.list_doubts(), []); w.mark_doubt(e, 'xx'); w.mark_doubt(e, 'yy')
        items = w.db.list_doubts(); self.assertEqual(len(items), 1); self.assertEqual(items[0]['topic_id'], 3); self.assertIn('1', w.doubt_label.text())
        w.copy_doubts(); txt = self.qa.clipboard().text(); self.assertIn(e['question'].split('(')[0].strip()[:10], txt); self.assertIn('2.7.2', txt)
        orig = self.app.QMessageBox.question; self.app.QMessageBox.question = staticmethod(lambda *a, **k: self.app.QMessageBox.StandardButton.Yes)
        try: w.clear_doubts()
        finally: self.app.QMessageBox.question = orig
        self.assertEqual(w.db.list_doubts(), []); self.assertFalse(w.doubt_copy.isEnabled())

    def test_every_answered_task_offers_the_doubt_button(self):
        w = self.w; w.topic_combo.setCurrentIndex(max(0, w.topic_combo.findData(3))); w.new_task()
        w.finish_exercise('x') if w.current_ex and w.current_ex.get('etype') == 'choice' else w.submit_answer()
        labels = [w.answer_box.itemAt(i).widget().text() for i in range(w.answer_box.count()) if w.answer_box.itemAt(i).widget()]
        self.assertTrue(any('⚑' in t for t in labels), labels)

    def test_sources_text_names_both_sources_and_the_licence_in_both_languages(self):
        import licenses
        for lang in ('ru', 'en'):
            i18n.set_lang(lang) if hasattr(i18n, 'set_lang') else None
            t = licenses.sources_html(); self.assertIn('LVTB', t); self.assertIn('Tēzaurs', t); self.assertIn('CC BY-SA 4.0', t); self.assertIn('github.com/UniversalDependencies/UD_Latvian-LVTB', t)
        i18n.set_lang('ru') if hasattr(i18n, 'set_lang') else None

    def test_third_party_notices_file(self):
        t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'THIRD_PARTY_NOTICES.md'), encoding='utf-8').read()
        for x in ('LUMII-AILab/Tezaurs', 'PeterisP/morphology', 'UD_Latvian-LVTB', 'CC BY-SA 4.0', 'native speaker'): self.assertIn(x, t)


if __name__ == '__main__': unittest.main()
