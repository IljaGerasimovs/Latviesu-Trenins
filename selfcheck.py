# -*- coding: utf-8 -*-
"""Самопроверка программы: python selfcheck.py [--data-copy] [папка_программы]

Запускает настоящее окно программы без экрана (Qt «offscreen») на КОПИИ твоей базы и проходит по всем страницам,
упражнениям, словарю и повторению. Реальные данные в %APPDATA%\\LatviesuTrenins не меняются.
Код возврата: 0 — всё работает, 1 — найдена ошибка, 3 — проверку нельзя выполнить в этом окружении (нет Qt-плагина offscreen).
Запускается из установщика патча и из Diagnose.bat; текст отчёта можно прислать разработчику."""
import os, shutil, sys, tempfile, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _copy_user_data(tmp):
    """Копия базы пользователя во временную папку; возвращает путь, который надо подставить как APPDATA."""
    base = Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else HERE
    real = base / 'data' if (base / 'portable.txt').is_file() else Path(os.environ.get('APPDATA', str(Path.home()))) / 'LatviesuTrenins'
    fake = Path(tmp) / 'LatviesuTrenins'; fake.mkdir(parents=True, exist_ok=True)
    n = 0
    if real.is_dir():
        for f in real.glob('*.sqlite3*'):
            shutil.copyfile(f, fake / f.name); n += 1
    return tmp, n


def run(folder=None, out=print):
    folder = Path(folder or HERE).resolve()
    tmp = tempfile.mkdtemp(prefix='lt_selfcheck_')
    appdata, copied = _copy_user_data(tmp)
    os.environ['APPDATA'] = appdata; os.environ['LATVIESU_DATA'] = str(Path(appdata) / 'LatviesuTrenins'); os.environ['QT_QPA_PLATFORM'] = 'offscreen'
    sys.path.insert(0, str(folder)); os.chdir(folder)
    errors = []; dialogs = []

    def step(name, fn):
        try: fn()
        except Exception: errors.append(f'{name}\n{traceback.format_exc()}')

    try:
        import app as A
        from PySide6.QtWidgets import QApplication, QMessageBox
    except Exception:
        out('ОШИБКА при импорте программы:\n' + traceback.format_exc()); return 1
    for n in ('information', 'warning', 'critical', 'question'):
        setattr(QMessageBox, n, staticmethod(lambda *a, **k: dialogs.append(str(a[2:4])) or QMessageBox.StandardButton.Ok))
    A.sys.excepthook = lambda t, v, tb: errors.append('необработанная ошибка\n' + ''.join(traceback.format_exception(t, v, tb)))
    try:
        qa = QApplication.instance() or QApplication([]); w = A.App()
    except Exception:
        text = traceback.format_exc()
        if 'platform plugin' in text or 'offscreen' in text:
            out('Проверку окна пропускаю: в этой сборке Qt нет режима offscreen.\n' + text[-400:]); return 3
        out('ОШИБКА: программа не смогла создать окно:\n' + text); return 1
    out(f'Версия программы: {A.APP_VERSION}; база скопирована: {"да" if copied else "нет (новая)"}')
    for row in range(w.nav.count()): step(f'страница {row}', lambda row=row: w.nav.setCurrentRow(row))
    for tid in range(1, 19):
        def go(tid=tid):
            w.review_mode = False; w.start_practice(tid)
            if w.current_ex: w.finish_exercise('x'); w.next_task()
            if w.current_ex: w.finish_exercise(str(w.current_ex['correct']).split('|')[0]); w.next_task()
        step(f'практика, тема {tid}', go)
    step('повторение', lambda: (w.nav.setCurrentRow(3), w.start_review()))
    step('ответ в повторении', lambda: w.current_ex and w.finish_exercise('x'))
    for q in ('strādāt', 'klients', 'jauns'):
        def s(q=q): w.dict_search.setText(q); w.search_dictionary()
        step('словарь ' + q, s)
    step('вкладки глагола', lambda: [w.dict_detail.tabs.setCurrentIndex(i) for i in range(w.dict_detail.tabs.count())])
    step('мой учитель', lambda: (w.nav.setCurrentRow(7), w.refresh_teacher()))
    step('статистика', lambda: w.refresh_stats())
    step('журнал ошибок', lambda: w.refresh_mistakes())
    step('обновить всё', lambda: w.refresh_all())
    for theme in ('dark', 'light'): step('тема ' + theme, lambda theme=theme: w.apply_theme(theme))
    try: w.close()
    except Exception: errors.append('закрытие окна\n' + traceback.format_exc())
    shutil.rmtree(tmp, ignore_errors=True)
    if errors:
        out(f'НАЙДЕНО ОШИБОК: {len(errors)}')
        for e in errors[:6]: out('---\n' + e[-1500:])
        return 1
    out('SELFCHECK OK — все страницы, упражнения всех 18 тем, словарь и повторение отработали без ошибок.'); return 0


if __name__ == '__main__':
    try: sys.stdout.reconfigure(errors='replace')
    except Exception: pass
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    sys.exit(run(args[0] if args else None))
