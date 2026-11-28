# -*- coding: utf-8 -*-
"""Regression tests for v2.4.0: real Qt (offscreen) smoke test + Latvian content oracles.
Skipped automatically when PySide6 is not installed."""
import json, os, re, sys, tempfile, unittest, collections
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import PySide6  # noqa
    HAVE_QT = True
except Exception:
    HAVE_QT = False

@unittest.skipUnless(HAVE_QT, 'PySide6 not installed')
class GuiAndContent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app
        from PySide6.QtWidgets import QApplication
        cls.app = app
        cls.qa = QApplication.instance() or QApplication([])
        cls.tmp = tempfile.mkdtemp()
        app.DB_PATH = os.path.join(cls.tmp, 't.db')
        cls.w = app.App()

    def test_finish_exercise_no_crash_all_topics(self):
        w = self.w
        for tid in range(1, 19):
            for k in range(25):
                w.start_practice(tid)
                if not w.current_ex: continue
                ans = w.current_ex['correct'].split('|')[0] if k % 2 == 0 else 'xxx'
                w.finish_exercise(ans)   # used to raise UnboundLocalError ('html' shadowed)
        n = w.db.conn.execute('SELECT COUNT(*) FROM attempts').fetchone()[0]
        self.assertGreater(n, 300)

    def test_every_seed_is_answerable(self):
        for row in self.app.App._prepared_seeds(self.w):
            tid, typ, q, correct, *_rest, opts = row
            self.assertTrue(correct.strip(), q)
            if typ == 'choice':
                self.assertIn(correct, json.loads(opts), q)

    def test_answer_alternatives(self):
        ok = self.app.answer_ok
        self.assertTrue(ok(' Kas ', 'kurš|kas')); self.assertTrue(ok('kurš', 'kurš|kas'))
        self.assertFalse(ok('kuru', 'kurš|kas')); self.assertFalse(ok('', 'kurš|kas'))

    def test_generated_items_flow_through_the_real_app(self):
        # generator -> start_practice -> DB record -> feedback, for choice and text items, every topic
        w = self.w
        for tid in range(1, 19):
            for _ in range(15):
                e = w._generator_exercise(tid)
                self.assertTrue(e['question'] and e['correct'])
                if e['etype'] == 'choice': self.assertIn(e['correct'], json.loads(e['options_json']))
        w.generator_check.setChecked(True)
        for _ in range(60):
            w.start_practice(None); self.assertIsNotNone(w.current_ex)

    def test_backup_never_contains_api_key(self):
        db = self.w.db; db.set_setting('openai_api_key', 'sk-SECRET-123')
        p = os.path.join(self.tmp, 'b.json'); db.export_all(p)
        self.assertNotIn('sk-SECRET-123', open(p, encoding='utf-8').read())
        data = json.load(open(p, encoding='utf-8')); data['settings'].append({'key': 'openai_api_key', 'value': 'sk-EVIL'})
        json.dump(data, open(p, 'w', encoding='utf-8')); db.import_progress(p)
        self.assertEqual(db.setting('openai_api_key', ''), 'sk-SECRET-123')

if __name__ == '__main__':
    unittest.main()
