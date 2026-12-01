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


class SourcesWindow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app, tempfile
        from PySide6.QtWidgets import QApplication
        cls.app = app; cls.qa = QApplication.instance() or QApplication([]); app.DB_PATH = os.path.join(tempfile.mkdtemp(), 'v272.db'); cls.w = app.App(); cls.w.show()

    def test_sources_text_names_both_sources_and_the_licence_in_both_languages(self):
        import licenses
        for lang in ('ru', 'en'):
            i18n.set_lang(lang) if hasattr(i18n, 'set_lang') else None
            t = licenses.sources_html(); self.assertIn('LVTB', t); self.assertIn('Tēzaurs', t); self.assertIn('CC BY-SA 4.0', t); self.assertIn('github.com/UniversalDependencies/UD_Latvian-LVTB', t)
        i18n.set_lang('ru') if hasattr(i18n, 'set_lang') else None

    def test_third_party_notices_file(self):
        t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'THIRD_PARTY_NOTICES.md'), encoding='utf-8').read()
        for x in ('LUMII-AILab/Tezaurs', 'PeterisP/morphology', 'UD_Latvian-LVTB', 'CC BY-SA 4.0', 'native speaker'): self.assertIn(x, t)
        self.assertIn('GPL-3.0', t); self.assertNotIn('Apache', t)        # the morphology library is GPL-3.0 (build-time tool only)


class ProjectLicence(unittest.TestCase):
    def test_licence_files_and_mentions(self):
        d = os.path.dirname(os.path.abspath(__file__)); rd = lambda n: open(os.path.join(d, n), encoding='utf-8').read()
        self.assertIn('MIT License', rd('LICENSE')); self.assertIn('Iļja Gerasimovs', rd('LICENSE'))
        self.assertIn('CC BY-SA 4.0', rd('LICENSE-CONTENT.md'))
        for n in ('README.md', 'README_RU.md', 'THIRD_PARTY_NOTICES.md'): self.assertIn('LICENSE', rd(n)); self.assertNotIn('not specified', rd(n))
        import licenses
        for lang in ('ru', 'en'):
            i18n.set_lang(lang); self.assertIn('MIT', licenses.sources_html()); self.assertIn('LGPL-3.0', licenses.sources_html())
        i18n.set_lang('ru')


class FirstOpenScreens(unittest.TestCase):
    """Found on real Windows screenshots: empty panes on first open, a squeezed mistake log, clipped long labels."""
    @classmethod
    def setUpClass(cls):
        import app, tempfile
        from PySide6.QtWidgets import QApplication
        cls.qa = QApplication.instance() or QApplication([]); app.DB_PATH = os.path.join(tempfile.mkdtemp(), 'v272b.db'); cls.w = app.App(); cls.w.resize(1028, 749); cls.w.show()

    def test_learn_and_dictionary_are_prefilled(self):
        w = self.w; w.nav.setCurrentRow(1); self.assertGreaterEqual(w.topic_list.currentRow(), 0); self.assertIn('01.', w.topic_view.toPlainText())
        w.nav.setCurrentRow(4); self.assertGreater(w.dict_table.rowCount(), 100)

    def test_mistake_log_rows_are_not_huge_and_columns_not_squeezed(self):
        w = self.w
        for tid in (3, 5, 17): w.start_practice(tid); w.finish_exercise('x')
        w.nav.setCurrentRow(6); self.qa.processEvents(); t = w.mistake_table
        self.assertGreater(t.rowCount(), 0)
        for r in range(t.rowCount()): self.assertLessEqual(t.rowHeight(r), 96)
        for c in range(t.columnCount()): self.assertGreaterEqual(t.columnWidth(c), 70)

    def test_theme_switch_rerenders_open_word_card(self):
        w = self.w; w.nav.setCurrentRow(4); self.assertGreater(w.dict_table.rowCount(), 0); w.dict_table.selectRow(0); w._dict_row_clicked(0)
        calls = []; orig = w.show_word_row; w.show_word_row = lambda r: (calls.append(r['lemma']), orig(r))
        try: w.apply_theme('dark'); w.apply_theme('light')
        finally: w.show_word_row = orig
        self.assertEqual(len(calls), 2)

    def test_settings_checkbox_labels_wrap(self):
        w = self.w; w.nav.setCurrentRow(11); self.qa.processEvents()
        row = w.updates_check.parentWidget(); self.assertLessEqual(row.sizeHint().width(), 2000)
        from PySide6.QtWidgets import QLabel
        labs = row.findChildren(QLabel); self.assertTrue(labs and labs[0].wordWrap())
        w.updates_check.setChecked(False); self.assertFalse(w.updates_check.isChecked())


if __name__ == '__main__': unittest.main()


class ScreenshotsTool(unittest.TestCase):
    def test_shots_runs_offscreen(self):
        import tempfile, shots
        d = tempfile.mkdtemp(); keep = {k: os.environ.get(k) for k in ('APPDATA', 'LATVIESU_DATA')}; lang = i18n.lang()
        try: log = []; rc = shots.run(d, offscreen=True, out=lambda s='': log.append(s), langs=('en',), themes=('dark',))
        finally:
            i18n.set_lang(lang)
            for k, v in keep.items():
                if v is None: os.environ.pop(k, None)
                else: os.environ[k] = v
        files = sorted(os.listdir(d))
        self.assertEqual(rc, 0, '\n'.join(map(str, log)))
        for n in ('en_dark_page00.png', 'en_dark_ex_lvtb_feedback.png', 'en_dark_ex_topic17_question.png', 'en_dark_word_card.png', 'en_dark_sources.png'):
            self.assertIn(n, files)
