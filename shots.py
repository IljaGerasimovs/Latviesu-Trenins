# -*- coding: utf-8 -*-
"""Скриншоты всех страниц для проверки внешнего вида: LatviesuTrenins.exe --screenshots=ПАПКА

Запускает настоящее окно (на Windows — родная платформа Qt, не offscreen) на ЧИСТОЙ временной базе и сохраняет PNG:
каждая страница × (русский/английский интерфейс) × (светлая/тёмная тема), плюс задание из LVTB, задание темы 17,
карточка нового слова и окно «Источники и лицензии». Данные пользователя не трогаются.
Используется в GitHub Actions (шаг «Screenshots»); код возврата 0 — всё сохранено."""
import os, sys, tempfile, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
NEW_WORD = 'klēpjdators'


def run(outdir, offscreen=False, out=print, langs=('ru', 'en'), themes=('light', 'dark')):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    import faulthandler
    logf = open(outdir / 'log.txt', 'w', encoding='utf-8', buffering=1)
    _out = out; out = lambda s='': (_out(s) if sys.stdout else None, logf.write(str(s) + '\n'))     # у exe без консоли stdout пуст — пишем и в файл
    faulthandler.dump_traceback_later(420, exit=True, file=logf)       # сторожевой таймер: при зависании сбросить стек в log.txt и выйти
    tmp = tempfile.mkdtemp(prefix='lt_shots_')
    os.environ['APPDATA'] = tmp; os.environ['LATVIESU_DATA'] = str(Path(tmp) / 'LatviesuTrenins')
    if offscreen: os.environ['QT_QPA_PLATFORM'] = 'offscreen'
    errors = []; saved = []
    import app as A
    from PySide6.QtWidgets import QApplication, QMessageBox
    import i18n, licenses, generators
    for n in ('information', 'warning', 'critical', 'question'):
        setattr(QMessageBox, n, staticmethod(lambda *a, **k: QMessageBox.StandardButton.Ok))
    qa = QApplication.instance() or QApplication([]); w = A.App()
    w.resize(1180, 820); w.show()

    def snap(name, widget=None):
        logf.write(f'snap {name}\n')
        for _ in range(4): qa.processEvents()
        p = outdir / f'{name}.png'
        ok = (widget or w).grab().save(str(p))
        if ok: saved.append(p.name)
        else: errors.append(f'не сохранён {p.name}')

    def step(name, fn):
        try: fn()
        except Exception: errors.append(f'{name}\n{traceback.format_exc()}')

    def set_lang(code):
        i = w.lang_combo.findData(code)
        w.lang_combo.blockSignals(True); w.lang_combo.setCurrentIndex(i); w.lang_combo.blockSignals(False); w.on_lang_combo()

    out(f'Платформа Qt: {qa.platformName()}; версия программы: {A.APP_VERSION}')
    for lang in langs:
        step(f'язык {lang}', lambda lang=lang: set_lang(lang))
        for theme in themes:
            tag = f'{lang}_{theme}'
            step(f'тема {tag}', lambda theme=theme: w.apply_theme(theme))
            for row in range(w.nav.count()):
                step(f'{tag} стр {row}', lambda row=row, tag=tag: (w.nav.setCurrentRow(row), snap(f'{tag}_page{row:02d}')))
            def lvtb(tag=tag):
                w.nav.setCurrentRow(2); w.generator_check.setChecked(True)
                for _ in range(400):
                    w.review_mode = False; w.start_practice(3)
                    if w.current_ex and 'LVTB' in str(w.current_ex['rule']): break
                else: errors.append('задание LVTB не выпало за 400 попыток')
                snap(f'{tag}_ex_lvtb_question')
                w.finish_exercise('x'); snap(f'{tag}_ex_lvtb_feedback')
            step(f'{tag} lvtb', lvtb)
            def t17(tag=tag):
                w.nav.setCurrentRow(2); w.review_mode = False; w.start_practice(17); snap(f'{tag}_ex_topic17_question')
                w.finish_exercise('x'); snap(f'{tag}_ex_topic17_feedback')
            step(f'{tag} topic17', t17)
            def word(tag=tag):
                w.nav.setCurrentRow(4)
                r = w.db.conn.execute('SELECT * FROM words WHERE lemma=?', (NEW_WORD,)).fetchone()
                if not r: errors.append(f'слово {NEW_WORD} не найдено в базе'); return
                w.show_word_row(r); snap(f'{tag}_word_card')
            step(f'{tag} word', word)
            def src(tag=tag):
                box = QMessageBox(w); box.setWindowTitle(i18n.tr('Источники и лицензии')); box.setTextFormat(A.Qt.TextFormat.RichText)
                box.setText(licenses.sources_html()); box.setModal(False); box.show(); snap(f'{tag}_sources', box); box.close()
            step(f'{tag} sources', src)
    faulthandler.cancel_dump_traceback_later()
    out(f'Сохранено файлов: {len(saved)} в {outdir}')
    for e in errors: out('ОШИБКА: ' + e)
    return 1 if errors else 0
