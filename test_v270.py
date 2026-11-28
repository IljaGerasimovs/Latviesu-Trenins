# -*- coding: utf-8 -*-
"""Tests of version 2.7.0: English edition (explanations, word cards, textbook, native-language hints)."""
import hashlib, json, os, re, sys, unittest

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i18n, explain, wordview, content, theory_ru, theory_en

CYR = re.compile(r'[А-Яа-яЁё]')
TAG = re.compile(r'<[^>]+>')


def jload(name):
    return json.load(open(os.path.join(HERE, 'tests_data', name), encoding='utf-8'))


def word_cards():
    out = {}
    for l, v in content.NOUNS.items(): out[l] = wordview.card_html({'lemma': l, 'ru': v[0], 'pos': 'lietvārds', 'gender': v[1], 'level': 'B1'}, [], [{'lv': 'Es redzu.', 'ru': 'Я вижу.'}])
    for l, v in content.ADJ.items(): out[l] = wordview.card_html({'lemma': l, 'ru': v['ru'], 'pos': 'īpašības vārds', 'gender': '', 'level': 'B1'}, [], [])
    for l, v in content.VERBS.items(): out[l] = wordview.card_html({'lemma': l, 'ru': v['ru'], 'pos': 'darbības vārds', 'gender': '', 'level': 'B1'}, [], [{'lv': 'Es strādāju.', 'ru': 'Я работаю.'}])
    return out


class Base(unittest.TestCase):
    def tearDown(self):
        i18n.set_lang('ru'); i18n.set_l1(None)


class RussianEditionIsUnchanged(Base):
    def test_explain_matches_golden(self):
        i18n.set_lang('ru'); bad = []
        for case in jload('explain_golden_ru.json'):
            if explain.explain(case['e']) != case['out']: bad.append(case['e'].get('question'))
        self.assertEqual(bad, [], f'{len(bad)} explanations changed in Russian mode')

    def test_word_cards_match_golden(self):
        i18n.set_lang('ru'); g = jload('wordview_golden_ru.json'); o = word_cards()
        self.assertEqual([k for k in g if k in o and hashlib.sha256(o[k].encode()).hexdigest() != g[k]], [])

    def test_russian_textbook_with_hints_has_mistakes_sections(self):
        i18n.set_lang('ru')
        self.assertTrue(any('Типичные ошибки' in theory_ru.theory_html(t, l1=True) for t in range(1, 19)))


class EnglishEdition(Base):
    def test_explanations_have_no_cyrillic(self):
        i18n.set_lang('en'); bad = []
        for case in jload('explain_golden_ru.json'):
            r = explain.explain(case['e']); txt = ' '.join(str(v) for v in r.values())
            if CYR.search(txt): bad.append((case['e'].get('question'), CYR.findall(txt)[:5]))
        self.assertEqual(bad, [], bad[:5])

    def test_word_cards_have_no_russian_except_user_examples(self):
        i18n.set_lang('en'); bad = []
        for k, h in word_cards().items():
            h = h.replace('Я вижу.', '').replace('Я работаю.', '')
            if CYR.search(TAG.sub(' ', h)): bad.append(k)
        self.assertEqual(bad, [])

    def test_gloss_covers_builtin_vocabulary(self):
        from locales.gloss_en import GLOSS
        lemmas = set(content.NOUNS) | set(content.ADJ) | set(content.VERBS)
        self.assertEqual(sorted(lemmas - set(GLOSS)), [])
        self.assertFalse([k for k, v in GLOSS.items() if CYR.search(v)])

    def test_user_word_keeps_its_own_meaning(self):
        i18n.set_lang('en'); self.assertEqual(i18n.gloss('mans_vārds_nav_sistēmā', 'мой смысл'), 'мой смысл')

    def test_question_hint_is_localized_but_stored_text_is_not(self):
        q = 'Es runāju ___ klientu. (с)'
        i18n.set_lang('ru'); self.assertEqual(i18n.localize_question(q), q)
        i18n.set_lang('en'); self.assertEqual(i18n.localize_question(q), 'Es runāju ___ klientu. (with)')

    def test_latvianize_removes_russian_labels(self):
        i18n.set_lang('en'); self.assertFalse(CYR.search(i18n.latvianize('rīt + будущее; куда')))
        i18n.set_lang('ru'); self.assertEqual(i18n.latvianize('rīt + будущее'), 'rīt + будущее')


class Textbook(Base):
    def test_every_topic_exists_in_both_languages(self):
        for t in range(1, 19):
            for mod in (theory_ru, theory_en):
                for l1 in (True, False):
                    h = mod.theory_html(t, l1=l1)
                    self.assertGreater(len(TAG.sub('', h)), 300, (mod.__name__, t, l1))

    def test_english_textbook_is_english(self):
        # with hints off there must be no Russian at all; with hints on, Russian words appear only inside the L1 blocks
        for t in range(1, 19):
            self.assertEqual(CYR.findall(TAG.sub(' ', theory_en.theory_html(t, l1=False))), [], t)

    def test_hints_for_russian_speakers_are_removable(self):
        for mod in (theory_ru, theory_en):
            on = ''.join(mod.theory_html(t, l1=True) for t in range(1, 19)); off = ''.join(mod.theory_html(t, l1=False) for t in range(1, 19))
            self.assertLess(len(off), len(on), mod.__name__)
        off_ru = ''.join(theory_ru.theory_html(t, l1=False) for t in range(1, 19))
        self.assertNotIn('Типичные ошибки русскоговорящих', off_ru)

    def test_generic_textbook_has_no_comparisons_with_russian(self):
        off = ''.join(theory_en.theory_html(t, l1=False) for t in range(1, 19))
        self.assertNotRegex(off, r'(?i)russian speakers|in russian')

    def test_l1_default_follows_interface_language_and_can_be_overridden(self):
        i18n.set_lang('ru'); self.assertTrue(i18n.l1())
        i18n.set_lang('en'); self.assertFalse(i18n.l1())
        i18n.set_l1('1'); self.assertTrue(i18n.l1()); i18n.set_l1(False); self.assertFalse(i18n.l1())
        i18n.set_lang('ru'); i18n.set_l1(None); self.assertTrue(i18n.l1())


class SourceRegression(unittest.TestCase):
    def test_no_call_of_the_unused_marker(self):
        """The translation draft once turned a dialog filter variable `_unused` into a call: export/import buttons crashed."""
        for f in ('app.py',):
            src = open(os.path.join(HERE, f), encoding='utf-8').read()
            self.assertNotRegex(src, r'_unused\s*\(', f); self.assertNotRegex(src, r'\b_unused\s*=', f)

    def test_new_packaging_pieces(self):
        spec = open(os.path.join(HERE, 'packaging', 'latviesu.spec'), encoding='utf-8').read()
        for m in ('i18n', 'theory_en', 'locales.en', 'locales.gloss_en', 'locales.explain_en'): self.assertIn(f"'{m}'", spec, m)
        bat = open(os.path.join(HERE, 'packaging', 'Build_Installer.bat'), 'rb').read()
        self.assertGreater(len(bat), 500); self.assertIn(b'\r\n', bat); self.assertIn(b'PyInstaller', bat); self.assertIn(b'ISCC', bat)


class TopicTitlesAndContrast(Base):
    def test_every_topic_has_names_in_both_languages(self):
        from content import TOPICS
        from locales.topics import TOPIC_NAMES
        self.assertEqual(sorted(TOPIC_NAMES), [t[0] for t in TOPICS])
        for tid, lv, *_ in TOPICS:
            ru, en, show = TOPIC_NAMES[tid]
            self.assertTrue(CYR.search(ru) or 'jā' in ru or 'Lai' in ru, ru)
            self.assertFalse(CYR.search(en), en)
            i18n.set_lang('ru'); self.assertTrue(i18n.topic_label(tid, lv).startswith(ru))
            i18n.set_lang('en'); lab = i18n.topic_label(tid, lv); self.assertFalse(CYR.search(lab), lab)
            self.assertEqual(lv in lab, show or lv in en, (tid, lab))

    def test_label_formats(self):
        i18n.set_lang('ru'); self.assertEqual(i18n.topic_label(1, 'Lietvārdu locījumi'), 'Падежи существительных (Lietvārdu locījumi)')
        i18n.set_lang('en'); self.assertEqual(i18n.topic_label(1, 'Lietvārdu locījumi'), 'Noun cases (Lietvārdu locījumi)')
        self.assertEqual(i18n.topic_label(10, 'Lai'), 'Lai: purpose, wish, command')       # the Latvian word is already in the name
        self.assertEqual(i18n.topic_label(99, 'Nezināma'), 'Nezināma')                      # unknown topic: falls back to the stored title

    def test_secondary_text_is_readable(self):
        def lum(c):
            r = [(v / 255 / 12.92 if v / 255 <= 0.03928 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c]
            return .2126 * r[0] + .7152 * r[1] + .0722 * r[2]
        def ratio(a, b):
            hi, lo = sorted([lum(a), lum(b)], reverse=True); return (hi + .05) / (lo + .05)
        import app
        self.assertGreaterEqual(ratio(app.MUTED_LIGHT, (239, 239, 239)), 7)            # light theme window background
        self.assertGreaterEqual(ratio(app.MUTED_DARK, (32, 33, 36)), 7)                # dark theme window background
        src = open(os.path.join(HERE, 'app.py'), encoding='utf-8').read()
        self.assertIsNone(re.search(r"(?<![-\w])color:\s*palette\(mid\)", src)); self.assertNotIn('color:gray', src)

    def test_topic_list_in_the_window(self):
        from PySide6.QtWidgets import QApplication
        from PySide6.QtCore import Qt
        import tempfile, app
        qa = QApplication.instance() or QApplication([])
        app.DB_PATH = os.path.join(tempfile.mkdtemp(), 's.db'); w = app.App()
        try:
            self.assertEqual([w.topic_list.item(i).data(Qt.UserRole) for i in range(w.topic_list.count())], list(range(1, 19)))
            w.topic_list.setCurrentRow(2); self.assertIn('Предлоги и падежи', w.topic_view.toPlainText()); self.assertIn('Prievārdi + locījumi', w.topic_view.toPlainText())
            self.assertIn('Prievārdi + locījumi', w.topic_list.item(2).data(Qt.UserRole + 1))
            self.assertIn('Предлоги и падежи (Prievārdi + locījumi)', w.topic_combo.itemText(3))
        finally:
            w.close()


class PortableMode(unittest.TestCase):
    def test_data_dir_rules(self):
        import app, tempfile, pathlib
        old = os.environ.get('LATVIESU_DATA')
        try:
            os.environ['LATVIESU_DATA'] = '/some/where'; self.assertEqual(str(app.data_dir()), '/some/where')
            del os.environ['LATVIESU_DATA']
            marker = pathlib.Path(app.__file__).resolve().parent / 'portable.txt'
            self.assertFalse(marker.exists())
            self.assertEqual(app.data_dir().name, 'LatviesuTrenins')
            try:
                marker.write_text('x'); self.assertEqual(app.data_dir(), marker.parent / 'data')
            finally:
                marker.unlink(missing_ok=True)
        finally:
            if old is not None: os.environ['LATVIESU_DATA'] = old

    def test_selfcheck_never_touches_real_data(self):
        src = open(os.path.join(HERE, 'selfcheck.py'), encoding='utf-8').read()
        self.assertIn("os.environ['LATVIESU_DATA']", src)

    def test_portable_files(self):
        bat = open(os.path.join(HERE, 'packaging', 'Build_Portable_Exe.bat'), 'rb').read()
        self.assertIn(b'\r\n', bat); self.assertIn(b'portable.txt', bat); self.assertNotIn(b'ISCC', bat)
        wf = open(os.path.join(HERE, '.github', 'workflows', 'release.yml'), encoding='utf-8').read()
        self.assertIn('portable.txt', wf)


if __name__ == '__main__':
    unittest.main()
