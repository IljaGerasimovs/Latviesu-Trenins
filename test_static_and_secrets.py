# -*- coding: utf-8 -*-
"""Static checks that do not need Qt. They catch the bug class that crashed v2.3/2.4.0:
a function assigns a name that is also a module-level import (e.g. `html = ...` + `html.escape`)."""
import ast, base64, os, sys, unittest, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)

class ImportShadowing(unittest.TestCase):
    def test_no_function_shadows_a_module_import(self):
        for path in sorted(glob.glob(os.path.join(HERE, '*.py'))):
            if os.path.basename(path).startswith(('test_', 'qa_')): continue
            tree = ast.parse(open(path, encoding='utf-8').read())
            mods = {a.asname or a.name.split('.')[0] for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
            for f in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
                glob_names = {x for n in ast.walk(f) if isinstance(n, ast.Global) for x in n.names}
                assigned = ({n.id for n in ast.walk(f) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)} | {a.arg for a in f.args.args}) - glob_names
                self.assertFalse(assigned & mods, f'{os.path.basename(path)}:{f.lineno} {f.name}() shadows import(s) {sorted(assigned & mods)}')

    def test_everything_compiles(self):
        for path in glob.glob(os.path.join(HERE, '*.py')): compile(open(path, encoding='utf-8').read(), path, 'exec')

class PortableBuilder(unittest.TestCase):
    ps = open(os.path.join(HERE, 'make_portable_windows.ps1'), encoding='utf-8-sig').read().replace('\r\n', '\n')
    def test_wheels_are_not_given_to_expand_archive(self):          # real failure on Windows: "only .zip is supported"
        for line in self.ps.splitlines():
            if 'Expand-Archive' in line and not line.lstrip().startswith('#'): self.assertNotIn('heel', line, line)
        self.assertIn('Expand-Wheel $wheel $site', self.ps); self.assertIn('Expand-Wheel $certWheel $site', self.ps)
    def test_runtime_can_import_modules_one_level_up(self):         # embedded Python ignores the script dir when a ._pth file exists
        self.assertIn('\n.\n..\nLib\\site-packages\n', self.ps)
    def test_every_local_module_is_copied_into_the_portable_folder(self):
        local = {os.path.basename(p)[:-3] for p in glob.glob(os.path.join(HERE, '*.py')) if not os.path.basename(p).startswith(('test_', 'qa_'))}
        used = set()
        for mod in local:
            tree = ast.parse(open(os.path.join(HERE, mod + '.py'), encoding='utf-8').read())
            for n in ast.walk(tree):
                names = [a.name.split('.')[0] for a in n.names] if isinstance(n, ast.Import) else [n.module.split('.')[0]] if isinstance(n, ast.ImportFrom) and n.module else []
                used |= {x for x in names if x in local}
        for mod in used | {'app'}: self.assertIn(f"'{mod}.py'", self.ps, f'{mod}.py is imported but not copied by the portable builder')
    def test_launcher_runs_import_selftest(self):
        self.assertIn('runtime\\python.exe -c "import PySide6.QtWidgets', self.ps); self.assertIn('start "" runtime\\pythonw.exe app.py', self.ps)

# Тесты установщика патча (поведение на поддельной портативной папке, .bat, список модулей) — в test_v253.py.

class Vocative(unittest.TestCase):
    def test_masculine_s_nouns_vocative_is_stem(self):   # e-pupa (Latviešu valodas aģentūra): galds -> V. gald!
        import content, lexicon  # noqa
        for k, (ru, g, sg, pl) in content.NOUNS.items():
            if g == 'vīriešu' and sg[0][-1] in 'sš': self.assertEqual(sg[5], sg[0][:-1] + '!', k)
        self.assertEqual(content.NOUNS['galds'][2][5], 'gald!'); self.assertEqual(content.NOUNS['galds'][3][5], 'galdi!')

class SecretStore(unittest.TestCase):
    fake = staticmethod(lambda data, enc: bytes(b ^ 0x5A for b in data))   # reversible stand-in for DPAPI
    def test_roundtrip_and_prefix(self):
        import secret_store as S
        p = S.protect('sk-test-123', _impl=self.fake); self.assertTrue(p.startswith('dpapi1:')); self.assertNotIn('sk-test', p)
        self.assertTrue(S.is_protected(p)); self.assertEqual(S.unprotect(p, _impl=self.fake), 'sk-test-123')
    def test_plain_fallbacks_and_failures(self):
        import secret_store as S
        if not S.available():
            self.assertEqual(S.protect('abc'), 'abc'); self.assertEqual(S.unprotect('abc'), 'abc'); self.assertEqual(S.unprotect('dpapi1:AAAA'), '')
        boom = lambda d, e: (_ for _ in ()).throw(OSError('x'))
        with self.assertRaises(S.SecretStoreError): S.protect('abc', _impl=boom)          # fail closed: never fall back to plain text
        self.assertEqual(S.unprotect('dpapi1:' + base64.b64encode(b'zz').decode(), _impl=boom), '')
        self.assertEqual(S.protect(''), ''); self.assertEqual(S.unprotect(''), '')
    def test_database_stores_key_protected_and_migrates_plaintext(self):
        import tempfile, secret_store as S
        from database import DB
        orig = (S.available, S._dpapi); S.available = lambda: True; S._dpapi = self.fake
        try:
            db = DB(os.path.join(tempfile.mkdtemp(), 'k.db')); db.set_secret('openai_api_key', 'sk-ABC')
            raw = db.setting('openai_api_key', ''); self.assertTrue(raw.startswith('dpapi1:')); self.assertNotIn('sk-ABC', raw)
            self.assertEqual(db.get_secret('openai_api_key'), 'sk-ABC')
            db.set_setting('openai_api_key', 'sk-OLD-PLAIN')                      # a v2.3/2.4.0 database
            self.assertEqual(db.get_secret('openai_api_key'), 'sk-OLD-PLAIN'); self.assertTrue(db.setting('openai_api_key', '').startswith('dpapi1:'))
            self.assertEqual(db.get_secret('missing', 'dflt'), 'dflt')
            S._dpapi = lambda d, e: (_ for _ in ()).throw(OSError('dpapi down'))        # encryption broken: nothing may be stored in plain text
            before = db.setting('openai_api_key', '')
            with self.assertRaises(S.SecretStoreError): db.set_secret('openai_api_key', 'sk-NEW-SECRET')
            self.assertEqual(db.setting('openai_api_key', ''), before); self.assertNotIn('sk-NEW-SECRET', before)
            db.set_setting('openai_api_key', 'sk-PLAIN2'); self.assertEqual(db.get_secret('openai_api_key'), 'sk-PLAIN2')   # failed migration does not crash a read
            S._dpapi = self.fake
            p = os.path.join(tempfile.mkdtemp(), 'b.json'); db.export_all(p); self.assertNotIn('sk-OLD-PLAIN', open(p, encoding='utf-8').read())
        finally: S.available, S._dpapi = orig

if __name__ == '__main__': unittest.main()
