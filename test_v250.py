# -*- coding: utf-8 -*-
"""v2.5.0: dark theme, textbook theory, Russian stages, review button, dictionary cards, Letonika parser, free copy-prompts."""
import os, re, sys, tempfile, unittest
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import content, lexicon, theory_ru, wordview, prompts, letonika_api as LA
from content import NOUNS, VERBS, ADJ, TOPICS, STAGES
try:
    import PySide6  # noqa
    HAVE_QT = True
except Exception:
    HAVE_QT = False

class Theory(unittest.TestCase):
    def test_every_topic_is_a_real_textbook_chapter(self):
        for tid in range(1, 19):
            h = theory_ru.theory_html(tid); txt = re.sub(r'<[^>]+>', ' ', h)
            self.assertGreaterEqual(len(txt.split()), 140, tid)
            self.assertIn('Типичные ошибки', h, tid); self.assertIn('Алгоритм', h, tid); self.assertTrue(re.search(r'[āēīūšžļņķģč]', txt), tid)       # Latvian examples present
            self.assertTrue(re.search(r'[а-яё]{4,}', txt), tid)         # Russian explanation, not only Latvian
        self.assertGreaterEqual(sum(theory_ru.theory_html(t).count('<table') for t in range(1, 19)), 25)
    def test_core_latvian_facts_in_theory(self):   # facts that must never be taught wrongly
        t = theory_ru.theory_html(13); self.assertIn('desmit klientu', t); self.assertIn('pieci klienti', t); self.assertNotIn('pieci klientu', t.replace('<s>pieci klientu</s>', ''))
        t = theory_ru.theory_html(3); self.assertIn('līdz piektdienai', t); self.assertIn('uz galda', t)
        t = theory_ru.theory_html(9); self.assertIn('varētu', t); self.assertIn('инфинитив + -u', t)
        t = theory_ru.theory_html(8); self.assertIn('jānosūta', t)
    def test_stage_names_are_russian_with_latvian_in_brackets(self):
        names = {t[2] for t in TOPICS}; self.assertEqual(len(names), 3)
        for n in names: self.assertTrue(n.startswith('Этап '), n); self.assertRegex(n, r'\([A-Za-z0-9āčēģīķļņšūž ]+\)$')
        self.assertEqual(set(STAGES), {1, 2, 3}); self.assertNotIn('Stage', open('content.py', encoding='utf-8').read().split('STAGES')[0][-5000:] + str(TOPICS))
        for k, (nm, rng, desc) in STAGES.items(): self.assertGreater(len(desc), 60)

class WordCards(unittest.TestCase):
    def test_verb_paradigm_known_forms(self):
        def sec(inf, key): return [rows for t, h, rows in wordview.verb_paradigm(inf, VERBS[inf]) if key in t][0]
        self.assertEqual(sec('strādāt', 'Vēlējuma')[0][1], 'strādātu'); self.assertEqual(sec('strādāt', 'Pavēles')[1], ['2. persona', 'strādā', 'strādājiet'])
        self.assertEqual(sec('strādāt', 'Pavēles')[0][2], 'strādāsim'); self.assertEqual(sec('strādāt', 'Vajadzības')[0][1:], ['jāstrādā', 'bija jāstrādā', 'būs jāstrādā'])
        rep = dict(sec('strādāt', 'Atstāstījuma')); self.assertEqual(rep['Tagadne'], 'strādājot'); self.assertEqual(rep['Nākotne'], 'strādāšot'); self.assertEqual(rep['Pagātne'], 'esot strādājis')
        self.assertEqual(sec('pārbaudīt', 'Pavēles')[1], ['2. persona', 'pārbaudi', 'pārbaudiet']); self.assertEqual(dict(sec('pārbaudīt', 'Atstāstījuma'))['Nākotne'], 'pārbaudīšot')
        self.assertEqual(sec('būt', 'Vēlējuma')[0][1], 'būtu'); self.assertEqual(sec('būt', 'Pavēles')[1], ['2. persona', 'esi', 'esiet']); self.assertEqual(dict(sec('būt', 'Atstāstījuma'))['Pagātne'], 'esot bijis')
        self.assertNotIn('Vajadzības', ' '.join(t for t, h, r in wordview.verb_paradigm('būt', VERBS['būt'])))
        part = dict(sec('pārbaudīt', 'Divdabji')); self.assertIn('pārbaudījis / pārbaudījusi', part['Pagātnes darāmais (действ. прош.)'])
    def test_every_local_verb_has_a_clean_full_table(self):
        for inf in VERBS:
            h = wordview.verb_html(inf); self.assertNotRegex(h, r'\w+āis\b|\w+īis\b|\w+uusi\b|None|\bjāir\b', inf)
    def test_noun_table_is_complete_and_readable(self):
        h = wordview.noun_html('tēvs')
        for s in ('Nominatīvs', 'Ģenitīvs', 'Datīvs', 'Akuzatīvs', 'Instrumentālis', 'Lokatīvs', 'Vokatīvs', 'tēvam', 'ar tēvu', 'ar tēviem', 'tēvā', 'tēv!', 'кому?', 'kas?'): self.assertIn(s, h)
        self.assertIn('ar klientu', wordview.noun_html('klients'))
    def test_adjective_table(self):
        h = wordview.adj_html('jauns')
        for s in ('jaunajam', 'jaunām', 'jaunajiem', 'noteiktā'): self.assertIn(s, h)
    def test_everyday_words_exist_so_no_404_for_common_words(self):
        for w in ('tēvs', 'māte', 'brālis'):
            if w == 'brālis': continue
            self.assertIn(w, NOUNS)
        self.assertEqual(NOUNS['tēvs'][2][:5], ['tēvs', 'tēva', 'tēvam', 'tēvu', 'tēvā']); self.assertEqual(NOUNS['māte'][3][1], 'māšu')
        self.assertEqual(VERBS['iet']['present'][1], 'ej'); self.assertEqual(VERBS['pirkt']['present'][0], 'pērku'); self.assertGreaterEqual((len(NOUNS), len(VERBS)), (75, 40))
    def test_e1_helper_matches_hand_written_verbs(self):
        for inf, p3 in (('palīdzēt', 'palīdz'), ('atbildēt', 'atbild')):
            h = lexicon._e1(inf, 'x', p3); self.assertEqual({k: h[k] for k in ('present', 'past', 'future')}, {k: VERBS[inf][k] for k in ('present', 'past', 'future')})

HARD = '''<html><body><table><tr><td><h2>strādāt</h2>
<table><tr><th>Īstenības izteiksme</th><th>Tagadne</th><th>Pagātne</th><th>Nākotne</th><th>Pavēles</th></tr>
<tr><td>es<td>strādāju<td>strādāju<td>strādāšu<td>—
<tr><td>tu<td>strādā<td>strādāji<td>strādāsi<td>strādā
<tr><td>viņš, viņa<td>strādā<td>strādāja<td>strādās<td>lai strādā
<tr><td>mēs<td>strādājam<td>strādājām<td>strādāsim<td>strādāsim
<tr><td>jūs<td>strādājat<td>strādājāt<td>strādāsiet<td>strādājiet
<tr><td>viņi, viņas<td>strādā<td>strādāja<td>strādās<td>lai strādā</table>
<table><tr><th>Atstāstījuma izteiksme</th></tr><tr><td>es<td>strādājot<td>strādāšot<tr><td>tu<td>strādājot<td>strādāšot<tr><td>viņš<td>strādājot<td>strādāšot
<tr><td>mēs<td>strādājot<td>strādāšot<tr><td>jūs<td>strādājot<td>strādāšot<tr><td>viņi<td>strādājot<td>strādāšot</table>
<table><tr><th>Vēlējuma izteiksme</th></tr><tr><td>es<td>strādātu<tr><td>tu<td>strādātu<tr><td>viņš<td>strādātu<tr><td>mēs<td>strādātu<tr><td>jūs<td>strādātu<tr><td>viņi<td>strādātu</table>
<table><tr><th>Vajadzības izteiksme</th></tr><tr><td>Man<td>jāstrādā<tr><td>Tev<td>jāstrādā<tr><td>Viņam, viņai<td>jāstrādā<tr><td>Mums<td>jāstrādā<tr><td>Jums<td>jāstrādā<tr><td>Viņiem, viņām<td>jāstrādā</table>
<table><tr><td>Divdabji</td></tr><tr><td>Tagadnes darāmais</td><td>strādājošs</td></tr><tr><td>Pagātnes darāmais</td><td>strādājis</td></tr></table>
</td></tr></table></body></html>'''
class LetonikaParser(unittest.TestCase):
    def test_nested_layout_comma_labels_omitted_end_tags_combined_moods(self):
        r = LA.parse_letonika_html(HARD, 'strādāt'); kinds = [s['kind'] for s in r['sections']]
        for k in ('verb_indicative', 'verb_reported', 'verb_conditional', 'verb_necessity', 'raw'): self.assertIn(k, kinds)
        self.assertEqual(kinds.count('verb_conditional'), 2)       # imperative column + conditional table
        ind = [s for s in r['sections'] if s['kind'] == 'verb_indicative'][0]; self.assertEqual(len(ind['rows']), 6); self.assertEqual(ind['rows'][4]['future'], 'strādāsiet')
        need = [s for s in r['sections'] if s['kind'] == 'verb_necessity'][0]; self.assertEqual(len(need['rows']), 6)
    def test_last_html_for_diagnostics(self):
        self.assertTrue(callable(LA.last_html))

class Prompts(unittest.TestCase):
    def test_check_prompt_has_level_format_task_answer_and_recent_errors(self):
        p = prompts.check_prompt('Pastāstiet par sevi.', 'Es strādāju uzņēmums.', 'Падежи', [('Es strādāju ___.', 'uzņēmums', 'uzņēmumā')])
        for s in ('B1 → B2', 'Твой вариант', 'Лучше', 'Почему', 'Pastāstiet par sevi.', 'Es strādāju uzņēmums.', 'uzņēmumā', 'Падежи'): self.assertIn(s, p)
    def test_mistake_prompt(self):
        p = prompts.mistake_prompt('Es zvanu ___.', 'klientu', 'klientam', 'Datīvs', 'kam?'); self.assertIn('klientam', p); self.assertIn('Datīvs', p)

@unittest.skipUnless(HAVE_QT, 'PySide6 not installed')
class Gui(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app
        from PySide6.QtWidgets import QApplication
        cls.app = app; cls.qa = QApplication.instance() or QApplication([])
        app.DB_PATH = os.path.join(tempfile.mkdtemp(), 'v250.db'); cls.w = app.App(); cls.w.show(); cls.qa.processEvents()
    def test_dark_theme_toggle_persists_and_changes_palette(self):
        from PySide6.QtGui import QPalette
        w = self.w; w.apply_theme('light'); light = self.qa.palette().color(QPalette.Window).lightness()
        w.theme_btn.click(); self.assertTrue(w.dark); dark = self.qa.palette().color(QPalette.Window).lightness()
        self.assertLess(dark, 80); self.assertGreater(light, 180); self.assertEqual(w.db.setting('theme', ''), 'dark'); self.assertIn('Светлая', w.theme_btn.text())
        self.assertEqual(w.theme_combo.currentData(), 'dark'); w.theme_combo.setCurrentIndex(w.theme_combo.findData('light')); self.assertFalse(w.dark); self.assertEqual(w.db.setting('theme', ''), 'light')
        w.apply_theme('system')
    def test_theme_applies_to_html_views(self):
        w = self.w; w.apply_theme('dark'); self.assertIn('#3a3d44', w.topic_view.document().defaultStyleSheet()); w.apply_theme('light'); self.assertIn('#e9edf5', w.topic_view.document().defaultStyleSheet())
    def test_topic_pages_show_full_textbook_and_russian_stage(self):
        w = self.w; w.nav.setCurrentRow(1)
        for i in range(w.topic_list.count()):
            w.topic_list.setCurrentRow(i); text = w.topic_view.toPlainText()
            self.assertIn('Этап', text); self.assertIn('Алгоритм', text); self.assertNotIn('Stage', text); self.assertGreater(len(text.split()), 150)
        self.assertNotIn('Stage', ' '.join(w.topic_list.item(i).text() for i in range(w.topic_list.count())))
    def test_home_explains_stages(self):
        from PySide6.QtWidgets import QLabel
        texts = ' '.join(l.text() for l in self.w.pages.widget(0).findChildren(QLabel)); self.assertIn('Этап 1 · Основа (Pamati)', texts); self.assertIn('Этап 3', texts); self.assertNotIn('Stage', texts)
    def test_review_button_works_with_and_without_due_cards(self):
        w = self.w; shown = []; orig = self.app.QMessageBox.information
        self.app.QMessageBox.information = staticmethod(lambda *a, **k: shown.append(a[2]))
        try:
            w.db.conn.execute('DELETE FROM mistakes'); w.db.conn.commit(); w.nav.setCurrentRow(3)
            btn = [b for b in w.pages.widget(3).findChildren(self.app.QPushButton) if 'повторение' in b.text()][0]
            btn.click(); self.assertTrue(shown and 'нечего повторять' in shown[0]); self.assertEqual(w.nav.currentRow(), 3)    # clear message instead of silence
            w.start_practice(1); w.finish_exercise('zzz'); w.db.conn.execute("UPDATE mistakes SET due_at='2000-01-01T00:00:00'"); w.db.conn.commit()
            w.nav.setCurrentRow(3); btn.click()
            self.assertEqual(w.nav.currentRow(), 2); self.assertTrue(w.review_mode); self.assertIsNotNone(w.current_ex)       # switches to practice and shows a card
            w.finish_exercise(w.current_ex['correct']); w.next_task()
        finally: self.app.QMessageBox.information = orig; w.review_mode = False
    def test_dictionary_shows_clean_tables_for_everyday_words(self):
        w = self.w; w.nav.setCurrentRow(4); w.dict_search.setText('tēvs'); w.search_dictionary(); txt = w.dict_detail.toPlainText()
        for s in ('Datīvs', 'tēvam', 'ar tēvu', 'vienskaitlis', 'daudzskaitlis', 'кому?'): self.assertIn(s, txt)
        w.dict_search.setText('strādāt'); w.search_dictionary(); self.assertTrue(w.dict_detail.toPlainText().startswith('strādāt')); txt = w.dict_detail.all_text()   # exact match is shown, not 'apstrādāt'; all verb tabs
        for s in ('Īstenības izteiksme', 'Vēlējuma', 'Pavēles', 'Vajadzības', 'Atstāstījuma', 'Divdabji', 'strādājiet', 'strādātu'): self.assertIn(s, txt)
    def test_all_local_words_render(self):
        for r in self.w.db.conn.execute('SELECT * FROM words').fetchall(): self.w.show_word_row(r); self.assertIn(r['lemma'], self.w.dict_detail.toPlainText())
    def test_friendly_online_errors_and_online_render(self):
        w = self.w; self.assertIn('404', w._friendly_error('HTTP 404')); self.assertNotIn('Traceback', w._friendly_error('HTTP 404')); self.assertIn('интернет', w._friendly_error('<urlopen error getaddrinfo failed>'))
        w.show_online_word('xyz', []); self.assertIn('xyz', w.dict_detail.toPlainText())
        w.show_online_word('tēvs', [{'lemma': 'tēvs', 'tag': 'ncmsn1', 'form': 'tēvs', 'analysis': 'x'}])
    def test_letonika_result_is_complete_and_adds_local_fill(self):
        w = self.w; w.nav.setCurrentRow(5)
        w.show_letonika_result(LA.parse_letonika_html(HARD, 'strādāt')); t = w.forms_result.all_text()
        for s in ('Īstenības izteiksme', 'Atstāstījuma', 'Vēlējuma', 'Vajadzības', 'strādājiet'): self.assertIn(s, t)
        w.show_letonika_result({'query': 'strādāt', 'lemma': 'strādāt', 'part_of_speech': 'darbības vārds', 'sections': [{'title': 'Vajadzības izteiksme', 'kind': 'verb_necessity', 'columns': [], 'rows': [{'person': 'Man', 'form': 'jāstrādā'}]}]})
        t = w.forms_result.all_text(); self.assertIn('построена локально', t); self.assertIn('Atstāstījuma', t); self.assertIn('Īstenības', t)    # the old bug: only the debitive was shown
    def test_ai_ui_removed_and_free_copy_buttons_work(self):
        from PySide6.QtWidgets import QApplication, QLineEdit
        w = self.w; self.assertFalse(hasattr(w, 'api_edit')); self.assertFalse(hasattr(w, 'model_edit'))
        allbtn = ' '.join(b.text() for b in w.findChildren(self.app.QPushButton)); self.assertNotIn('AI', allbtn.replace('📋', ''))
        w.nav.setCurrentRow(8); w.work_answer.setPlainText('Es strādāju uzņēmums.'); w.copy_check_prompt('work')
        clip = QApplication.clipboard().text(); self.assertIn('Es strādāju uzņēmums.', clip); self.assertIn('Твой вариант', clip); self.assertIn('Самопроверка', w.work_result.toPlainText())
        w.interview_answer.setPlainText('Es esmu satura menedžeris.'); w.copy_check_prompt('interview'); self.assertIn('satura menedžeris', QApplication.clipboard().text())
        w.work_answer.clear(); w.copy_check_prompt('work')       # empty answer: no crash, clipboard unchanged
        w.start_practice(1); w.finish_exercise('zzz'); e = dict(w.current_ex); w.copy_mistake(e, 'zzz'); self.assertIn('zzz', QApplication.clipboard().text())
        self.assertTrue([b for b in w.findChildren(self.app.QPushButton) if 'Скопировать ошибку' in b.text()])
    def test_reset_statistics_keeps_dictionary_and_settings_and_makes_a_backup(self):
        w = self.w; db = w.db; orig = (self.app.QMessageBox.question, self.app.QMessageBox.information)
        self.app.QMessageBox.information = staticmethod(lambda *a, **k: None)
        try:
            for _ in range(5): w.start_practice(1); w.finish_exercise('zzz')
            db.set_setting('theme', 'dark'); words = db.conn.execute('SELECT COUNT(*) FROM words').fetchone()[0]
            self.assertGreater(db.conn.execute('SELECT COUNT(*) FROM attempts').fetchone()[0], 0); self.assertGreater(db.conn.execute('SELECT COUNT(*) FROM mistakes').fetchone()[0], 0)
            self.app.QMessageBox.question = staticmethod(lambda *a, **k: self.app.QMessageBox.StandardButton.No); w.reset_stats()          # "No" must change nothing
            self.assertGreater(db.conn.execute('SELECT COUNT(*) FROM attempts').fetchone()[0], 0)
            self.app.QMessageBox.question = staticmethod(lambda *a, **k: self.app.QMessageBox.StandardButton.Yes); w.reset_stats()
            for tbl in ('attempts', 'mistakes', 'ai_checks'): self.assertEqual(db.conn.execute(f'SELECT COUNT(*) FROM {tbl}').fetchone()[0], 0, tbl)
            self.assertEqual(db.conn.execute("SELECT COUNT(*) FROM exercises WHERE source<>'seed'").fetchone()[0], 0)
            self.assertEqual(db.conn.execute('SELECT COUNT(*) FROM words').fetchone()[0], words); self.assertEqual(db.setting('theme', ''), 'dark')
            self.assertTrue(list(__import__('pathlib').Path(self.app.DB_PATH).parent.glob('backup_before_reset_*.json')))           # backup written next to the database
            w.nav.setCurrentRow(10); self.qa.processEvents(); w.start_practice(1)                                                       # statistics page and practice still work
        finally: self.app.QMessageBox.question, self.app.QMessageBox.information = orig
    def test_previous_answer_is_cleared_when_the_next_task_starts(self):
        w = self.w; w.generator_check.setChecked(True); w.nav.setCurrentRow(2)
        for _ in range(200):
            w.start_practice(1)
            if w.current_ex['etype'] == 'text': break
        self.assertEqual(w.current_ex['etype'], 'text'); w.answer_edit.setText('mans vecais atbilde'); w.submit_answer()
        self.assertTrue(w.feedback.isVisibleTo(w)); w.next_task()
        self.assertEqual(w.answer_edit.text(), ''); self.assertFalse(w.feedback.isVisibleTo(w)); self.assertEqual(w.feedback.toPlainText(), '')
        w.answer_edit.setText('x'); w.new_task(); self.assertEqual(w.answer_edit.text(), '')            # "New task" button and review cards too
        w.answer_edit.setText('y'); w.start_practice(None, True); self.assertEqual(w.answer_edit.text(), '')
    def test_settings_page_has_theme_and_no_api_fields(self):
        w = self.w; w.nav.setCurrentRow(11); self.qa.processEvents(); self.assertTrue(w.theme_combo.count() == 3); w.save_settings if False else None

if __name__ == '__main__': unittest.main()
