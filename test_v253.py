# -*- coding: utf-8 -*-
"""Тесты версии 2.7.0: «почему правильно», вкладки глагола, журнал ошибок, установщик патча."""
import glob, importlib.util, os, random, re, shutil, stat, subprocess, sys, tempfile, unittest, zipfile
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import content, explain, generators, wordview, letonika_api as LA
from content import VERBS, NOUNS, SEEDS
from test_v250 import HARD


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


class Explanations(unittest.TestCase):
    def test_every_generated_exercise_has_a_specific_russian_explanation(self):
        random.seed(2); bad = []
        for tid in range(1, 19):
            for _ in range(150):
                e = dict(generators.generate(tid)); e['topic_id'] = tid; r = explain.explain(e); txt = (r['why'] + ' ' + r['rule']).lower()
                toks = [t for t in re.split(r'\s+', str(e['correct']).split('|')[0].strip().lower()) if t]
                probs = []
                if not r['known']: probs.append('unknown')
                if not r['why'] or not r['rule'] or not r['check']: probs.append('empty')
                if any(t not in txt for t in toks): probs.append('answer not mentioned')
                if re.search(r'None|\{|\}|\.\.|  | ,|\( ', r['why'] + r['rule']): probs.append('format')
                if not re.search('[А-Яа-я]', r['why']): probs.append('not russian')
                if probs: bad.append((tid, probs, e['question'], e['correct']))
        self.assertEqual(bad[:5], [])

    def test_every_seed_exercise_has_its_own_explanation(self):
        self.assertEqual({r[6] for r in SEEDS}, set(explain.SEED_RU))
        for r in SEEDS:
            x = explain.explain({'topic_id': r[0], 'example': r[6], 'question': r[2], 'correct': '', 'rule': r[5], 'why': r[4]})
            self.assertTrue(x['known'] and x['why'] and x['rule'], r[6])

    def test_same_example_text_in_another_topic_does_not_borrow_a_seed_explanation(self):
        e = {'topic_id': 4, 'example': 'Mēs strādājam uzņēmumā.', 'question': 'Mēs ___ uzņēmumā. (strādāt)', 'correct': 'strādājam', 'rule': 'persona + tagadne', 'why': 'Mēs → strādājam.'}
        x = explain.explain(e); self.assertIn('Подлежащее', x['why']); self.assertNotIn('Местный', x['rule'])

    def test_explain_never_raises(self):
        for e in (None, {}, {'topic_id': 99}, {'topic_id': 2, 'question': None, 'correct': None, 'why': None, 'rule': None, 'example': None},
                  {'topic_id': 13, 'question': 'x', 'correct': '', 'rule': '', 'why': '', 'example': ''}, 'garbage', 5):
            x = explain.explain(e); self.assertEqual(set(x), {'rule', 'why', 'check', 'known'})

    def test_adjective_agreement_explains_the_right_noun_and_gender(self):
        e = {'topic_id': 2, 'question': 'Šī ir ___ tabula. (jauns)', 'correct': 'jauna', 'why': 'tabula — vienskaitlis, sieviešu dzimte, nominatīvs.', 'rule': 'saskaņa', 'example': 'Šī ir jauna tabula.'}
        x = explain.explain(e); self.assertIn('«tabula»', x['why']); self.assertIn('женский род', x['why']); self.assertNotIn('..', x['why'])

    def test_genitive_adjective_exercise_is_unambiguous(self):
        # the old frame «Tā ir ___ kompānijas adrese» accepted only one of two correct answers
        random.seed(4)
        for _ in range(1500):
            e = generators.generate(2)
            self.assertIsNone(re.search(r'___ \w+ adrese\.', e['question']), e['question'])
            if 'nav ___' in e['question']: self.assertTrue(e['question'].split('___')[1].strip().split('.')[0].strip())
        qs = {generators.generate(2)['question'] for _ in range(1500)}; self.assertTrue(any('nav ___' in q for q in qs))


class VerbTabs(unittest.TestCase):
    def test_every_verb_has_seven_separate_groups(self):
        keys = [k for k, _ in wordview.VERB_GROUPS]; self.assertEqual(keys, ['main', 'indic', 'imp', 'cond', 'deb', 'rep', 'part'])
        for inf in VERBS:
            g = wordview.verb_groups(inf); self.assertEqual([k for k, _, _ in g], keys, inf)
            pages = {k: h for k, _, h in g}
            for key, title in (('indic', 'Īstenības'), ('imp', 'Pavēles'), ('cond', 'Vēlējuma'), ('deb', 'Vajadzības'), ('rep', 'Atstāstījuma'), ('part', 'Divdabji')):
                self.assertIn(title, pages[key], inf)
                for other, h in pages.items():
                    if other != key: self.assertNotIn(f'{title} izteiksme', h, (inf, key, other)) if key != 'part' else None   # каждое наклонение — только на своей вкладке
            self.assertNotRegex(wordview.verb_html(inf), r'None|\bjāir\b')

    def test_forms_not_used_by_a_verb_are_explained_not_hidden(self):
        self.assertIn('не употребляется', {k: h for k, _, h in wordview.verb_groups('varēt')}['imp'])
        self.assertIn('не употребляется', {k: h for k, _, h in wordview.verb_groups('būt')}['deb'])
        self.assertNotIn('не употребляется', {k: h for k, _, h in wordview.verb_groups('strādāt')}['imp'])

    def test_main_page_lists_key_forms_and_debitive_lists_every_person(self):
        pages = {k: h for k, _, h in wordview.verb_groups('strādāt')}
        for s in ('strādāt', 'strādāju', 'strādāja', 'strādās', 'strādā!', 'strādājiet!', 'strādātu', 'jāstrādā'): self.assertIn(s, pages['main'])
        for s in ('Man', 'Tev', 'Viņam', 'Mums', 'Jums', 'Viņiem', 'bija jāstrādā', 'būs jāstrādā'): self.assertIn(s, pages['deb'])

    def test_card_parts_noun_has_no_tabs(self):
        row = {'lemma': 'tēvs', 'ru': 'отец', 'pos': 'lietvārds', 'gender': 'vīriešu', 'level': 'A1'}
        head, groups, foot = wordview.card_parts(row); self.assertIsNone(groups); self.assertIn('Datīvs', head)
        row = {'lemma': 'strādāt', 'ru': 'работать', 'pos': 'darbības vārds', 'gender': None, 'level': 'A2'}
        head, groups, foot = wordview.card_parts(row); self.assertEqual(len(groups), 7); self.assertTrue(head.startswith('<h2>strādāt'))

    def test_letonika_groups_put_each_section_on_its_own_tab_and_fill_gaps(self):
        g = wordview.letonika_groups(LA.parse_letonika_html(HARD, 'strādāt')); self.assertEqual([k for k, _, _ in g][:7], ['main', 'indic', 'imp', 'cond', 'deb', 'rep', 'part'])
        pages = {k: h for k, _, h in g}; self.assertIn('Letonika', pages['indic']); self.assertIn('strādājiet', pages['imp'])
        g = wordview.letonika_groups({'query': 'strādāt', 'lemma': 'strādāt', 'sections': [{'title': 'Vajadzības izteiksme', 'kind': 'verb_necessity', 'rows': [{'person': 'Man', 'form': 'jāstrādā'}]}]})
        pages = {k: h for k, _, h in g}; self.assertIn('Letonika', pages['deb']); self.assertIn('построена локально', pages['indic']); self.assertIn('Īstenības', pages['indic'])
        self.assertIsNone(wordview.letonika_groups({'query': 'tēvs', 'lemma': 'tēvs', 'sections': [{'kind': 'noun', 'rows': []}]}))


class Gui(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app
        from PySide6.QtWidgets import QApplication
        cls.app = app; cls.qa = QApplication.instance() or QApplication([])
        app.DB_PATH = os.path.join(tempfile.mkdtemp(), 'v253.db'); cls.w = app.App(); cls.w.show(); cls.qa.processEvents()

    def _solve(self, correct):
        w = self.w; w.start_practice(None); w.current_ex['correct'] = correct if False else w.current_ex['correct']
        return str(w.current_ex['correct']).split('|')[0]

    def test_correct_answer_shows_why_and_setting_hides_it(self):
        w = self.w; w.ru_checkbox.setChecked(True); w.explain_ok_check.setChecked(True)
        for tid in (1, 2, 3, 5, 8, 12, 13, 15):
            w.start_practice(tid); w.finish_exercise(str(w.current_ex['correct']).split('|')[0]); t = w.feedback.toPlainText()
            self.assertIn('✅ Правильно', t); self.assertIn('Почему это правильно', t); self.assertIn('Правило', t); self.assertIn('Как рассуждать', t); self.assertNotIn('Ошибка сохранена', t)
        w.explain_ok_check.setChecked(False); w.start_practice(1); w.finish_exercise(str(w.current_ex['correct']).split('|')[0])
        self.assertNotIn('Почему это правильно', w.feedback.toPlainText()); self.assertIn('Молодец', w.feedback.toPlainText())
        w.start_practice(1); w.finish_exercise('zzz'); t = w.feedback.toPlainText(); self.assertIn('Почему так', t); self.assertIn('Ошибка сохранена', t)      # ошибка — разбор всегда
        w.explain_ok_check.setChecked(True)

    def test_latvian_mode_still_works(self):
        w = self.w; w.ru_checkbox.setChecked(False)
        try:
            w.start_practice(1); w.finish_exercise(str(w.current_ex['correct']).split('|')[0]); self.assertIn('Kāpēc?', w.feedback.toPlainText())
            w.start_practice(1); w.finish_exercise('zzz'); t = w.feedback.toPlainText(); self.assertIn('Darbību secība', t); self.assertIn('Kļūda saglabāta', t)
        finally: w.ru_checkbox.setChecked(True)

    def test_preferences_are_loaded_at_start_and_saved(self):
        w = self.w; shown = []; orig = self.app.QMessageBox.information
        self.app.QMessageBox.information = staticmethod(lambda *a, **k: shown.append(a[2]))
        try:
            w.explain_ok_check.setChecked(False); w.ru_checkbox.setChecked(False); w.save_settings()
            self.assertEqual((w.db.setting('explain_ok', ''), w.db.setting('ru_mode', '')), ('0', '0'))
            w.explain_ok_check.setChecked(True); w.ru_checkbox.setChecked(True); w.load_prefs(); self.assertFalse(w.explain_ok_check.isChecked()); self.assertFalse(w.ru_checkbox.isChecked())
        finally:
            w.explain_ok_check.setChecked(True); w.ru_checkbox.setChecked(True); w.save_settings(); self.app.QMessageBox.information = orig

    def test_dictionary_shows_verb_tabs_and_remembers_the_chosen_tab(self):
        w = self.w; w.nav.setCurrentRow(4); tb = w.dict_detail; tb._last_key = 'main'
        w.dict_search.setText('strādāt'); w.search_dictionary(); self.assertFalse(tb.tabs.isHidden()); self.assertEqual(tb.tabs.count(), 7)
        self.assertEqual([tb.tabs.tabText(i) for i in range(7)], [n for _, n in wordview.VERB_GROUPS]); self.assertIn('Ключевые формы', tb.toPlainText())
        tb.tabs.setCurrentIndex(3); self.assertIn('Vēlējuma', tb.toPlainText()); self.assertNotIn('Īstenības', tb.toPlainText())      # одна группа на экране
        w.dict_search.setText('pārbaudīt'); w.search_dictionary(); self.assertEqual(tb.tabs.currentIndex(), 3); self.assertIn('pārbaudītu', tb.toPlainText())
        for k in ('Īstenības', 'Pavēles', 'Vajadzības', 'Atstāstījuma', 'Divdabji'): self.assertIn(k, tb.all_text())
        w.dict_search.setText('tēvs'); w.search_dictionary(); self.assertTrue(tb.tabs.isHidden()); self.assertIn('tēvam', tb.toPlainText())
        w.show_online_word('xyz', []); self.assertTrue(tb.tabs.isHidden())

    def test_all_local_verbs_open_in_tabs_without_errors(self):
        w = self.w; w.nav.setCurrentRow(4)
        for r in w.db.conn.execute('SELECT * FROM words').fetchall():
            w.show_word_row(r); tb = w.dict_detail
            if r['lemma'] in VERBS:
                self.assertEqual(tb.tabs.count(), 7, r['lemma'])
                for i in range(7): tb.tabs.setCurrentIndex(i); self.assertNotIn('None', tb.toPlainText())
            else: self.assertTrue(tb.tabs.isHidden(), r['lemma'])

    def test_letonika_result_uses_tabs_for_verbs(self):
        w = self.w; w.nav.setCurrentRow(5); tb = w.forms_result
        w.show_letonika_result(LA.parse_letonika_html(HARD, 'strādāt')); self.assertFalse(tb.tabs.isHidden()); t = tb.all_text()
        for s in ('Īstenības', 'Atstāstījuma', 'Vēlējuma', 'Vajadzības', 'strādājiet'): self.assertIn(s, t)
        w.show_letonika_result({'query': 'strādāt', 'lemma': 'strādāt', 'part_of_speech': 'darbības vārds', 'sections': [{'title': 'Vajadzības izteiksme', 'kind': 'verb_necessity', 'rows': [{'person': 'Man', 'form': 'jāstrādā'}]}]})
        t = tb.all_text(); self.assertIn('построена локально', t); self.assertIn('Atstāstījuma', t)
        w.show_letonika_result({'query': 'tēvs', 'lemma': 'tēvs', 'part_of_speech': 'lietvārds', 'sections': []}); self.assertTrue(tb.tabs.isHidden()); self.assertIn('tēvam', tb.toPlainText())

    def test_crash_logger_writes_the_log_and_shows_one_dialog_per_distinct_error(self):
        A = self.app; shown = []; orig = (A.QMessageBox.critical, sys.excepthook); A.QMessageBox.critical = staticmethod(lambda *a, **k: shown.append(a[2]))
        A._ERR_SEEN.clear()
        try:
            A.install_crash_logger()
            for _ in range(3): sys.excepthook(ValueError, ValueError('boom 253'), None)
            sys.excepthook(KeyError, KeyError('other 253'), None)
            self.assertEqual(len(shown), 2); self.assertIn('boom 253', open(A.ERROR_LOG, encoding='utf-8').read()); self.assertIn('boom 253', shown[0])
        finally: A.QMessageBox.critical, sys.excepthook = orig; A._ERR_SEEN.clear()

    def test_exception_inside_a_button_handler_reaches_the_logger(self):
        A = self.app; shown = []; orig = (A.QMessageBox.critical, sys.excepthook); A.QMessageBox.critical = staticmethod(lambda *a, **k: shown.append(a[2])); A._ERR_SEEN.clear()
        try:
            A.install_crash_logger(); b = A.QPushButton('x')
            def boom(): raise RuntimeError('slot failure 253')
            b.clicked.connect(boom); b.click(); self.assertEqual(len(shown), 1); self.assertIn('slot failure 253', shown[0])
        finally: A.QMessageBox.critical, sys.excepthook = orig; A._ERR_SEEN.clear()

    def test_closing_with_a_hung_online_request_does_not_block(self):
        from PySide6.QtCore import QThread
        class Hung(QThread):
            def run(self):
                while not self.isInterruptionRequested(): self.msleep(20)
        w = self.w; t = Hung(); t.start(); w.worker = t
        class Ev:
            accepted = None
            def accept(s): s.accepted = True
            def ignore(s): s.accepted = False
        orig = w.db.conn; w.db.conn = type('C', (), {'close': lambda s: None})()
        try: ev = Ev(); w.closeEvent(ev); self.assertTrue(ev.accepted); self.assertFalse(t.isRunning())
        finally: w.db.conn = orig; w.worker = None

    def test_selfcheck_passes_on_a_copy_of_the_data(self):
        import selfcheck
        d = tempfile.mkdtemp(); out = []
        os.makedirs(os.path.join(d, 'LatviesuTrenins')); shutil.copyfile(self.app.DB_PATH, os.path.join(d, 'LatviesuTrenins', 'latviesu_trenins.sqlite3'))
        r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'selfcheck.py')], env={**os.environ, 'APPDATA': d}, capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn('SELFCHECK OK', r.stdout)

    def test_selfcheck_detects_a_broken_program(self):
        d = tempfile.mkdtemp(); prog = os.path.join(d, 'prog'); shutil.copytree(HERE, prog, ignore=shutil.ignore_patterns('__pycache__', '_backup*', 'test_*', 'qa_*'))
        src = open(os.path.join(prog, 'app.py'), encoding='utf-8').read(); self.assertIn("def refresh_stats(self):", src)
        open(os.path.join(prog, 'app.py'), 'w', encoding='utf-8').write(src.replace("def refresh_stats(self):", "def refresh_stats(self):\n        raise RuntimeError('injected failure')", 1))
        r = subprocess.run([sys.executable, '-I', os.path.join(prog, 'selfcheck.py'), prog], env={**os.environ, 'APPDATA': d}, capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 1, r.stdout); self.assertIn('injected failure', r.stdout)


class PatchInstallerBehaviour(unittest.TestCase):
    """Запускаем настоящий apply_patch.py на поддельной портативной папке (runtime\\python.exe — обёртка над python3)."""
    @classmethod
    def setUpClass(cls):
        cls.mp = load(os.path.join(HERE, 'patch_tools', 'make_patch.py'), 'make_patch')
        cls.tmp = tempfile.mkdtemp(); cls.patch = cls.mp.build(os.path.join(cls.tmp, 'patch.zip'))

    def _extract(self, mutate=None):
        d = tempfile.mkdtemp(dir=self.tmp); zipfile.ZipFile(self.patch).extractall(d)
        if mutate: mutate(d)
        return d

    def _fake_portable(self, outer=True):
        """outer/ (исходники: старый app.py) + outer/portable/ (старый app.py, runtime/python.exe-обёртка, python313._pth без '..')."""
        root = tempfile.mkdtemp(dir=self.tmp); base = os.path.join(root, 'proj'); port = os.path.join(base, 'portable'); os.makedirs(os.path.join(port, 'runtime'))
        old = "APP_VERSION='2.5.2'\nprint('old app')\n"
        for f in ((base, port) if outer else (port,)): open(os.path.join(f, 'app.py'), 'w').write(old); open(os.path.join(f, 'content.py'), 'w').write('# old\n')
        exe = os.path.join(port, 'runtime', 'python.exe'); open(exe, 'w').write(f'#!/bin/sh\nexec "{sys.executable}" "$@"\n'); os.chmod(exe, 0o755)
        open(os.path.join(port, 'runtime', 'python313._pth'), 'w').write('python313.zip\r\n.\r\nLib\\site-packages\r\nimport site\r\n')
        return root, base, port

    def _run(self, patch_dir, target):
        return subprocess.run([sys.executable, '-I', os.path.join(patch_dir, 'apply_patch.py'), target], capture_output=True, text=True, timeout=900, env={**os.environ, 'APPDATA': tempfile.mkdtemp(dir=self.tmp)})

    def test_dragging_the_outer_folder_patches_the_portable_copy_too(self):
        d = self._extract(); root, base, port = self._fake_portable()
        r = self._run(d, base); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn('PATCH APPLIED', r.stdout)
        for f in (base, port):
            self.assertIn("APP_VERSION='2.7.1'", open(os.path.join(f, 'app.py'), encoding='utf-8').read(), f); self.assertTrue(os.path.isfile(os.path.join(f, 'explain.py'))); self.assertTrue(os.path.isfile(os.path.join(f, 'selfcheck.py')))
            self.assertTrue(os.path.isfile(os.path.join(f, 'locales', 'en.py')), f)
            self.assertTrue(glob.glob(os.path.join(f, '_backup_before_patch_*', 'app.py')))
        self.assertTrue(os.path.isfile(os.path.join(port, 'LatviesuTrenins.bat'))); self.assertTrue(os.path.isfile(os.path.join(port, 'Diagnose.bat'))); self.assertFalse(os.path.exists(os.path.join(base, 'Diagnose.bat')))
        self.assertIn('\r\n..\r\n', open(os.path.join(port, 'runtime', 'python313._pth'), newline='').read()); self.assertTrue(os.path.isfile(os.path.join(d, 'patch_log.txt')))

    def test_patched_program_really_speaks_english(self):
        """Каталог переводов должен не просто лежать рядом, а загружаться из пропатченной папки."""
        d = self._extract(); root, base, port = self._fake_portable(outer=False)
        r = self._run(d, port); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        code = ("import sys; sys.path.insert(0, r'%s'); import i18n; i18n.set_lang('en');"
                " assert i18n.tr('Проверить') == 'Check', i18n.tr('Проверить');"
                " assert i18n.tr('🏠 Главная') == '🏠 Home'; print('EN OK')") % port
        r2 = subprocess.run([sys.executable, '-I', '-c', code], capture_output=True, text=True, timeout=120)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr); self.assertIn('EN OK', r2.stdout)

    def test_pointing_at_the_portable_folder_directly_and_running_twice(self):
        d = self._extract(); root, base, port = self._fake_portable(outer=False)
        for _ in range(2):
            r = self._run(d, port + os.sep); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(open(os.path.join(port, 'runtime', 'python313._pth'), newline='').read().count('..'), 1)       # '..' добавляется один раз

    def test_failed_check_rolls_everything_back(self):
        def break_app(d):
            p = os.path.join(d, 'files', 'app.py'); s = open(p, encoding='utf-8').read(); open(p, 'w', encoding='utf-8').write(s.replace("def refresh_stats(self):", "def refresh_stats(self):\n        raise RuntimeError('broken patch')", 1))
        d = self._extract(break_app); root, base, port = self._fake_portable(outer=False)
        r = self._run(d, port); self.assertNotEqual(r.returncode, 0); self.assertIn('возвращаю старые файлы', r.stdout); self.assertNotIn('PATCH APPLIED', r.stdout)
        self.assertIn("APP_VERSION='2.5.2'", open(os.path.join(port, 'app.py'), encoding='utf-8').read()); self.assertEqual(open(os.path.join(port, 'content.py')).read(), '# old\n')
        self.assertFalse(os.path.exists(os.path.join(port, 'explain.py'))); self.assertNotIn('..', open(os.path.join(port, 'runtime', 'python313._pth'), newline='').read().replace('...', ''))

    def test_clear_errors_for_wrong_folder_and_missing_files(self):
        d = self._extract(); r = self._run(d, tempfile.mkdtemp(dir=self.tmp)); self.assertNotEqual(r.returncode, 0); self.assertIn('не найден файл app.py', r.stdout)
        r = self._run(d, os.path.join(self.tmp, 'nope')); self.assertNotEqual(r.returncode, 0); self.assertIn('не найдена', r.stdout)
        d2 = self._extract(lambda x: shutil.rmtree(os.path.join(x, 'files'))); r = self._run(d2, self.tmp); self.assertNotEqual(r.returncode, 0); self.assertIn('нет папки files', r.stdout)

    def test_subfolder_layout_from_zip_is_found(self):
        d = self._extract(); root, base, port = self._fake_portable(outer=False)
        r = self._run(d, root); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("APP_VERSION='2.7.1'", open(os.path.join(port, 'app.py'), encoding='utf-8').read())

    def test_relative_target_path_works(self):
        d = self._extract(); root, base, port = self._fake_portable(outer=False)
        r = subprocess.run([sys.executable, '-I', os.path.join(d, 'apply_patch.py'), 'proj/portable'], cwd=root, capture_output=True, text=True, timeout=900, env={**os.environ, 'APPDATA': tempfile.mkdtemp(dir=self.tmp)})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertNotIn('пропущена', r.stdout); self.assertIn("APP_VERSION='2.7.1'", open(os.path.join(port, 'app.py'), encoding='utf-8').read())

    def test_a_check_that_cannot_even_start_is_a_failure_not_a_skip(self):
        d = self._extract(lambda x: os.remove(os.path.join(x, 'files', 'selfcheck.py'))); root, base, port = self._fake_portable(outer=False)
        r = self._run(d, port); self.assertNotEqual(r.returncode, 0); self.assertIn('возвращаю старые файлы', r.stdout)
        self.assertIn("APP_VERSION='2.5.2'", open(os.path.join(port, 'app.py'), encoding='utf-8').read())


class PatchFiles(unittest.TestCase):
    def test_bat_files_are_ascii_crlf_and_free_of_paren_blocks_around_paths(self):
        mp = load(os.path.join(HERE, 'patch_tools', 'make_patch.py'), 'mp2')
        for name, raw in (('Apply_Patch.bat', open(os.path.join(HERE, 'patch_tools', 'Apply_Patch.bat'), 'rb').read()), ('launcher', mp.LAUNCHER.encode('ascii')), ('diagnose', mp.DIAGNOSE.encode('ascii'))):
            raw.decode('ascii'); self.assertNotIn(b'\n', raw.replace(b'\r\n', b''), name)
        bat = open(os.path.join(HERE, 'patch_tools', 'Apply_Patch.bat'), encoding='ascii').read()
        for need in ('%~dp0', 'files\\app.py', 'apply_patch.py', 'runtime\\python.exe', 'goto no_python', 'pause'): self.assertIn(need, bat)
        self.assertNotRegex(bat, r'(?m)^\s*(if|for)\b[^\r\n]*\(\s*$')      # блок в скобках, в котором могли бы лежать пути со скобками
        self.assertIn('"%TARGET%"', bat); self.assertIn('set "TARGET=%TARGET:"=%"', bat)

    def test_launcher_in_builder_and_patch_are_identical_and_cover_new_modules(self):
        mp = load(os.path.join(HERE, 'patch_tools', 'make_patch.py'), 'mp3'); ps = open(os.path.join(HERE, 'make_portable_windows.ps1'), encoding='utf-8').read()
        for here_name, text in (('$bat', mp.LAUNCHER), ('$diag', mp.DIAGNOSE)):
            m = re.search(re.escape(here_name) + r" = @'\n(.*?)\n'@", ps, re.S); self.assertIsNotNone(m, here_name); self.assertEqual(m.group(1).replace('\r\n', '\n'), text.replace('\r\n', '\n').rstrip('\n'))
        self.assertIn('explain', mp.LAUNCHER); self.assertIn(' app,', mp.LAUNCHER); self.assertIn("Diagnose.bat", ps)

    def test_patch_zip_contains_every_local_module(self):
        mp = load(os.path.join(HERE, 'patch_tools', 'make_patch.py'), 'mp4'); z = zipfile.ZipFile(mp.build(os.path.join(tempfile.mkdtemp(), 'p.zip'))); names = set(z.namelist())
        local = {os.path.basename(p)[:-3] for p in glob.glob(os.path.join(HERE, '*.py')) if not os.path.basename(p).startswith(('test_', 'qa_', 'make_'))}
        self.assertEqual({n[6:-3] for n in names if n.startswith('files/') and n.endswith('.py') and '/' not in n[6:]}, local); self.assertTrue({'explain', 'selfcheck', 'i18n'} <= local)
        # пакеты (locales/ с переводами) должны ехать в патче целиком — иначе английский интерфейс не найдёт каталог
        for pkg in sorted(p for p in os.listdir(HERE) if os.path.isdir(os.path.join(HERE, p)) and os.path.exists(os.path.join(HERE, p, '__init__.py'))):
            for f in sorted(glob.glob(os.path.join(HERE, pkg, '**', '*.py'), recursive=True)):
                self.assertIn('files/' + os.path.relpath(f, HERE).replace(os.sep, '/'), names)
        self.assertIn('files/locales/en.py', names)
        for need in ('Apply_Patch.bat', 'apply_patch.py', 'README_PATCH.txt', 'files/LatviesuTrenins.bat', 'files/Diagnose.bat', 'VERSION.txt'): self.assertIn(need, names)
        self.assertEqual(z.read('VERSION.txt').decode(), '2.7.1'); self.assertIn('2.7.1', z.read('README_PATCH.txt').decode('utf-8-sig')); self.assertLess(sum(i.compress_size for i in z.infolist()), 400_000)


if __name__ == '__main__': unittest.main()
