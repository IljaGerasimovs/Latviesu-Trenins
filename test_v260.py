# -*- coding: utf-8 -*-
"""Тесты 2.6.0: проверка обновлений, точка входа exe, файлы упаковки (PyInstaller / Inno Setup / GitHub Actions)."""
import os, re, subprocess, sys, tempfile, unittest
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import updater


def rd(*p): return open(os.path.join(HERE, *p), encoding='utf-8-sig').read()


class Updater(unittest.TestCase):
    def test_version_parsing_and_comparison(self):
        self.assertEqual(updater.parse_version('v2.6.0'), (2, 6, 0)); self.assertEqual(updater.parse_version('2.10-beta1'), (2, 10)); self.assertEqual(updater.parse_version('мусор'), ())
        for a, b in (('v2.6.1', '2.6.0'), ('2.10.0', '2.9.9'), ('3.0', '2.99.9'), ('2.6.0.1', '2.6.0')): self.assertTrue(updater.is_newer(a, b), (a, b))
        for a, b in (('2.6.0', '2.6.0'), ('v2.5.9', '2.6.0'), ('2.6', '2.6.0'), ('', '2.6.0'), ('abc', '2.6.0'), ('2.6.1', 'abc')): self.assertFalse(updater.is_newer(a, b), (a, b))

    def test_check_returns_info_only_for_a_newer_published_release(self):
        rel = lambda **k: (lambda repo: {'tag_name': 'v2.7.0', 'html_url': 'https://github.com/o/r/releases/tag/v2.7.0', 'body': 'Новое: разбор\nвторая строка', **k})
        info = updater.check('2.6.0', 'o/r', rel()); self.assertEqual((info['version'], info['url']), ('2.7.0', 'https://github.com/o/r/releases/tag/v2.7.0')); self.assertIn('разбор', info['notes'])
        self.assertIsNone(updater.check('2.7.0', 'o/r', rel())); self.assertIsNone(updater.check('2.6.0', 'o/r', rel(draft=True))); self.assertIsNone(updater.check('2.6.0', 'o/r', rel(prerelease=True)))
        for bad in (None, {}, [], 'x', {'tag_name': None}): self.assertIsNone(updater.check('2.6.0', 'o/r', lambda r, bad=bad: bad))

    def test_disabled_without_repo_and_with_malformed_repo(self):
        called = []
        for repo in ('', 'no-slash', 'a/b/c', 'o/r; rm -rf', None):
            if repo is None and updater.UPDATE_REPO: continue
            self.assertIsNone(updater.check('2.6.0', repo, lambda r: called.append(r))); 
        self.assertEqual(called, []); self.assertIsNone(updater.fetch_latest('bad repo'))

    def test_link_is_forced_to_the_own_repository(self):
        info = updater.check('2.6.0', 'o/r', lambda r: {'tag_name': 'v9.0.0', 'html_url': 'https://evil.example/download.exe', 'body': ''})
        self.assertEqual(info['url'], 'https://github.com/o/r/releases/latest')

    def test_network_failure_is_silent(self):
        orig = updater.urllib.request.urlopen
        updater.urllib.request.urlopen = lambda *a, **k: (_ for _ in ()).throw(OSError('offline'))
        try: self.assertIsNone(updater.fetch_latest('o/r')); self.assertIsNone(updater.check('2.6.0', 'o/r'))
        finally: updater.urllib.request.urlopen = orig

    def test_manifest_json_source(self):
        ok = lambda u: {'version': '2.7.0', 'url': 'https://example.com/Setup.exe', 'notes': 'новое'}
        info = updater.check_manifest('2.6.0', 'https://example.com/latest.json', ok); self.assertEqual((info['version'], info['url'], info['notes']), ('2.7.0', 'https://example.com/Setup.exe', 'новое'))
        self.assertIsNone(updater.check_manifest('2.7.0', 'https://example.com/latest.json', ok)); self.assertIsNone(updater.check_manifest('2.6.0', 'http://example.com/latest.json', ok)); self.assertIsNone(updater.check_manifest('2.6.0', '', ok))
        self.assertEqual(updater.check_manifest('2.6.0', 'https://e.com/l.json', lambda u: {'version': '3', 'url': 'javascript:alert(1)'})['url'], 'https://e.com/l.json')
        for bad in (None, [], {'version': 'x'}): self.assertIsNone(updater.check_manifest('2.6.0', 'https://e.com/l.json', lambda u, bad=bad: bad))
        self.assertIsNone(updater.fetch_manifest('http://insecure/x'))


class Gui(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import app
        from PySide6.QtWidgets import QApplication
        cls.app = app; cls.qa = QApplication.instance() or QApplication([]); app.DB_PATH = os.path.join(tempfile.mkdtemp(), 'v260.db'); cls.w = app.App(); cls.w.show()

    def test_banner_hidden_by_default_and_shown_for_an_update(self):
        w = self.w; self.assertTrue(w.update_banner.isHidden())
        w.show_update(None); self.assertTrue(w.update_banner.isHidden())
        w.show_update({'version': '9.9.9', 'url': 'https://github.com/o/r/releases/latest', 'notes': '<b>x</b>\nещё'})
        self.assertFalse(w.update_banner.isHidden()); t = w.update_banner.text(); self.assertIn('9.9.9', t); self.assertIn('github.com/o/r', t); self.assertNotIn('<b>x</b>', t.split('<small>')[1]); w.update_banner.hide()

    def test_check_runs_only_when_repo_set_and_enabled(self):
        w = self.w; calls = []; orig = (self.app.updater.UPDATE_REPO, self.app.updater.check_any)
        self.app.updater.check_any = lambda cur, *a, **k: calls.append(cur) or {'version': '9.9.9', 'url': 'https://github.com/o/r/releases/latest', 'notes': ''}
        try:
            self.app.updater.UPDATE_REPO = ''; w.check_updates(); self.assertIsNone(w.upd_worker)
            self.app.updater.UPDATE_REPO = 'o/r'; w.db.set_setting('check_updates', '0'); w.check_updates(); self.assertIsNone(w.upd_worker)
            w.db.set_setting('check_updates', '1'); w.check_updates(); w.upd_worker.wait(3000); self.qa.processEvents(); self.assertTrue(calls and set(calls) == {self.app.APP_VERSION}); self.assertFalse(w.update_banner.isHidden())
        finally: self.app.updater.UPDATE_REPO, self.app.updater.check_any = orig; w.update_banner.hide(); w.upd_worker = None

    def test_setting_is_saved_and_loaded(self):
        w = self.w; orig = self.app.QMessageBox.information; self.app.QMessageBox.information = staticmethod(lambda *a, **k: None)
        try:
            w.updates_check.setChecked(False); w.save_settings(); self.assertEqual(w.db.setting('check_updates', ''), '0'); w.updates_check.setChecked(True); w.load_prefs(); self.assertFalse(w.updates_check.isChecked())
        finally: w.updates_check.setChecked(True); w.save_settings(); self.app.QMessageBox.information = orig

    def test_window_icon_and_resource_path(self):
        self.assertTrue(self.app.resource('assets/icon.png').is_file()); self.assertFalse(self.w.windowIcon().isNull())


class EntryPoint(unittest.TestCase):
    def test_launch_selfcheck_writes_report_and_exits_zero(self):
        d = tempfile.mkdtemp(); rep = os.path.join(d, 'r.txt')
        r = subprocess.run([sys.executable, '-I', os.path.join(HERE, 'launch.py'), f'--selfcheck={rep}'], env={**os.environ, 'APPDATA': d}, capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn('SELFCHECK OK', open(rep, encoding='utf-8').read())


class PackagingFiles(unittest.TestCase):
    def test_version_is_single_sourced(self):
        v = re.search(r"APP_VERSION='([^']+)'", rd('app.py')).group(1); self.assertRegex(v, r'^\d+\.\d+\.\d+$')
        self.assertIn(f"'{v}'", rd('patch_tools', 'make_patch.py')); self.assertIn(f'## {v}', rd('CHANGELOG.md'))
        self.assertIn('APP_VERSION', rd('.github', 'workflows', 'release.yml')); self.assertIn('AppVersion', rd('packaging', 'installer.iss'))

    def test_icon_assets_are_real_images(self):
        try: from PIL import Image
        except ImportError: self.skipTest('Pillow is not installed')
        ico = Image.open(os.path.join(HERE, 'assets', 'icon.ico')); self.assertIn((256, 256), ico.info.get('sizes', {(256, 256)})); self.assertEqual(Image.open(os.path.join(HERE, 'assets', 'icon.png')).size, (256, 256))

    def test_spec_references_existing_files_and_every_module(self):
        spec = rd('packaging', 'latviesu.spec'); compile(spec, 'spec', 'exec')
        for f in ('launch.py', 'assets/icon.png', 'assets/icon.ico'): self.assertIn(f.split('/')[-1], spec); self.assertTrue(os.path.isfile(os.path.join(HERE, f)), f)
        mods = {n[:-3] for n in os.listdir(HERE) if n.endswith('.py') and not n.startswith(('test_', 'qa_', 'make_', 'launch'))}
        self.assertEqual({m for m in mods if f"'{m}'" not in spec}, set(), 'модуль не перечислен в hiddenimports')
        self.assertIn('console=False', spec); self.assertIn("'QtWebEngineCore'", spec)

    def test_installer_script_is_per_user_and_keeps_user_data(self):
        iss = rd('packaging', 'installer.iss')
        for need in ('PrivilegesRequired=lowest', '{autopf}', 'russian', 'LatviesuTrenins.exe', r'..\dist\LatviesuTrenins', 'SetupIconFile', 'AppId={{', 'CloseApplications=yes'): self.assertIn(need, iss, need)
        self.assertNotIn('DeleteDir', iss); self.assertNotIn('APPDATA', iss.replace('%APPDATA%', ''))      # данные пользователя при удалении не трогаем
        self.assertEqual(open(os.path.join(HERE, 'packaging', 'installer.iss'), 'rb').read(3), b'\xef\xbb\xbf')      # BOM: Inno Setup читает кириллицу и š

    def test_workflow_structure(self):
        try: import yaml
        except ImportError: self.skipTest('PyYAML is not installed')
        wf = yaml.safe_load(rd('.github', 'workflows', 'release.yml')); on = wf.get('on', wf.get(True))
        self.assertEqual(on['push']['tags'], ['v*']); self.assertIn('workflow_dispatch', on); self.assertEqual(wf['permissions']['contents'], 'write')
        self.assertEqual(wf['jobs']['build']['needs'], 'test'); self.assertEqual(wf['jobs']['build']['runs-on'], 'windows-latest')
        txt = rd('.github', 'workflows', 'release.yml')
        for need in ('PyInstaller packaging/latviesu.spec', '--selfcheck=', 'ISCC.exe', 'packaging\\installer.iss', 'softprops/action-gh-release', "UPDATE_REPO = ''", 'does not match APP_VERSION', 'SHA256'): self.assertIn(need, txt, need)
        for f in ('requirements.txt', 'requirements-build.txt'): self.assertTrue(os.path.isfile(os.path.join(HERE, f)))
        self.assertIn("UPDATE_REPO = ''", rd('updater.py'))      # строка, которую подменяет workflow, действительно существует

    def test_requirements_are_consistent(self):
        self.assertIn('PySide6==', rd('requirements-build.txt')); self.assertIn('pyinstaller', rd('requirements-build.txt').lower())
        self.assertEqual(re.search(r'PySide6==([\d.]+)', rd('requirements.txt')).group(1), re.search(r'PySide6==([\d.]+)', rd('requirements-build.txt')).group(1))


if __name__ == '__main__': unittest.main()
