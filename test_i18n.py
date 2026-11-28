# -*- coding: utf-8 -*-
"""Interface language tests (Russian / English).

Guard rails:
  * Russian mode must stay byte-identical to the pre-i18n behaviour;
  * every string wrapped in _() must have an English translation;
  * the window must build, switch language and answer tasks in English.

The teaching content (textbook, explanations, dictionary cards) is translated in
a later step; until then the checks below cover the interface itself.
"""
import ast, os, re, sys, tempfile, unittest

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import i18n

try:
    import PySide6  # noqa
    HAVE_QT = True
except Exception:
    HAVE_QT = False

CYR = re.compile(r'[А-Яа-яЁё]')


class Catalogue(unittest.TestCase):
    def tearDown(self):
        i18n.set_lang('ru')

    def test_russian_mode_returns_text_unchanged(self):
        i18n.set_lang('ru')
        for s in ('Проверить', '🏠 Главная', '', 'Latviešu treniņš'):
            self.assertEqual(i18n.tr(s), s)

    def test_unknown_language_falls_back_to_russian(self):
        self.assertEqual(i18n.set_lang('klingon'), 'ru')

    def test_every_wrapped_string_is_translated(self):
        tree = ast.parse(open(os.path.join(HERE, 'app.py'), encoding='utf-8').read())
        cat = i18n.catalogue('en')
        missing = []
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == '_':
                if len(n.args) == 1 and isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                    key = n.args[0].value
                    if key not in cat:
                        missing.append((n.lineno, key))
        self.assertEqual(missing, [], f'untranslated interface strings: {missing}')

    def test_translation_keeps_placeholders(self):
        cat = i18n.catalogue('en')
        ph = re.compile(r'\{(\w+)\}')
        for ru, en in cat.items():
            self.assertEqual(sorted(set(ph.findall(ru))), sorted(set(ph.findall(en))), ru[:60])

    def test_english_catalogue_has_no_cyrillic_leftovers(self):
        bad = [en for en in i18n.catalogue('en').values() if CYR.search(en)]
        self.assertEqual(bad, [])


@unittest.skipUnless(HAVE_QT, 'PySide6 not installed')
class EnglishWindow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app
        from PySide6.QtWidgets import QApplication
        cls.app = app
        cls.qa = QApplication.instance() or QApplication([])
        app.DB_PATH = os.path.join(tempfile.mkdtemp(), 'i18n.db')
        i18n.set_lang('ru')
        cls.w = app.App()
        cls.addClassCleanup(i18n.set_lang, 'ru')

    def tearDown(self):
        i18n.set_lang('ru')
        if self.w.db.setting('ui_lang', 'ru') != 'ru':
            self.w.lang_combo.setCurrentIndex(max(0, self.w.lang_combo.findData('ru')))
        i18n.reset_missing()

    def _switch(self, code):
        self.w.lang_combo.setCurrentIndex(max(0, self.w.lang_combo.findData(code)))
        self.qa.processEvents()

    def test_menu_is_english(self):
        self._switch('en')
        items = [self.w.nav.item(i).text() for i in range(self.w.nav.count())]
        self.assertEqual(items[0], '🏠 Home')
        self.assertEqual(items[-1], '⚙ Settings')
        self.assertFalse([t for t in items if CYR.search(t)], items)

    def test_settings_page_is_english(self):
        self._switch('en')
        from PySide6.QtWidgets import QPushButton, QCheckBox, QLabel, QGroupBox
        page = self.w.pages.widget(11)
        texts = [b.text() for b in page.findChildren(QPushButton)]
        texts += [c.text() for c in page.findChildren(QCheckBox)]
        texts += [g.title() for g in page.findChildren(QGroupBox)]
        texts += [l.text() for l in page.findChildren(QLabel)]
        self.assertIn('Save', texts)
        self.assertIn('🗑 Reset statistics…', texts)
        self.assertFalse([t for t in texts if CYR.search(t)], [t for t in texts if CYR.search(t)])

    def test_all_pages_open_in_english(self):
        self._switch('en')
        for row in range(self.w.nav.count()):
            self.w.nav.setCurrentRow(row)
            self.qa.processEvents()
        self.assertEqual(i18n.MISSING, set(), i18n.MISSING)

    def test_practice_feedback_in_english(self):
        self._switch('en')
        self.w.start_practice(1)
        self.w.finish_exercise(str(self.w.current_ex['correct']).split('|')[0])
        self.assertIn('✅ Correct', self.w.feedback.toPlainText())
        self.w.start_practice(1)
        self.w.finish_exercise('zzz')
        text = self.w.feedback.toPlainText()
        self.assertIn('❌ Wrong', text)
        self.assertIn('The mistake was saved for spaced repetition.', text)

    def test_switch_back_to_russian_restores_menu(self):
        self._switch('en')
        self._switch('ru')
        self.assertEqual(self.w.nav.item(0).text(), '🏠 Главная')
        self.assertEqual(self.w.db.setting('ui_lang', ''), 'ru')

    def test_language_is_saved_and_page_is_kept(self):
        self.w.nav.setCurrentRow(10)
        self._switch('en')
        self.assertEqual(self.w.db.setting('ui_lang', ''), 'en')
        self.assertEqual(self.w.nav.currentRow(), 10)
        self.assertEqual(self.w.nav.item(10).text(), '📊 Statistics')


if __name__ == '__main__':
    unittest.main()
