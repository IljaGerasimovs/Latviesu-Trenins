# -*- mode: python ; coding: utf-8 -*-
# PyInstaller: python -m PyInstaller packaging/latviesu.spec --noconfirm --clean   ->  dist/LatviesuTrenins/LatviesuTrenins.exe
import sys
from pathlib import Path

ROOT = Path(SPECPATH).parent

# Qt-модули, которые программе не нужны: без них сборка в несколько раз меньше.
UNUSED_QT = ['Qt3DAnimation', 'Qt3DCore', 'Qt3DExtras', 'Qt3DInput', 'Qt3DLogic', 'Qt3DRender', 'QtBluetooth', 'QtCharts', 'QtDataVisualization',
             'QtDesigner', 'QtHelp', 'QtLocation', 'QtMultimedia', 'QtMultimediaWidgets', 'QtNfc', 'QtOpenGL', 'QtOpenGLWidgets', 'QtPdf', 'QtPdfWidgets',
             'QtPositioning', 'QtQml', 'QtQuick', 'QtQuick3D', 'QtQuickControls2', 'QtQuickWidgets', 'QtRemoteObjects', 'QtScxml', 'QtSensors',
             'QtSerialBus', 'QtSerialPort', 'QtSpatialAudio', 'QtSql', 'QtStateMachine', 'QtSvg', 'QtSvgWidgets', 'QtTest', 'QtTextToSpeech',
             'QtWebChannel', 'QtWebEngineCore', 'QtWebEngineQuick', 'QtWebEngineWidgets', 'QtWebSockets', 'QtWebView', 'QtXml']
excludes = [f'PySide6.{m}' for m in UNUSED_QT] + ['tkinter', 'matplotlib', 'numpy', 'PIL', 'IPython']

a = Analysis(
    [str(ROOT / 'launch.py')],
    pathex=[str(ROOT)],
    datas=[(str(ROOT / 'assets' / 'icon.png'), 'assets'), (str(ROOT / 'assets' / 'icon.ico'), 'assets')],
    hiddenimports=['app', 'selfcheck', 'shots', 'updater', 'content', 'database', 'explain', 'generators', 'letonika_api', 'lexicon', 'vocab_x', 'semantics', 'data_lvtb', 'licenses', 'prompts', 'secret_store', 'services', 'teacher', 'theory_ru', 'theory_en', 'i18n', 'wordview', 'locales', 'locales.en', 'locales.gloss_en', 'locales.explain_en', 'locales.topics'],
    excludes=excludes,
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name='LatviesuTrenins',
    console=False,                      # без чёрного окна
    icon=str(ROOT / 'assets' / 'icon.ico') if sys.platform == 'win32' else None,
    upx=False,
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='LatviesuTrenins')
