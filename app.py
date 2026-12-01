# -*- coding: utf-8 -*-
"""Latviešu treniņš 2.0 — полноценный офлайн-first тренажёр латышского языка.
PySide6 + SQLite. Online: Tēzaurs morphology API, Letonika. AI-проверка через API временно отключена (бесплатные запросы для чата: prompts.py).
"""
import faulthandler, html, json, os, random, re, sys, time, traceback, urllib.parse
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal, QUrl, QSettings, QTimer
from PySide6.QtGui import QIcon, QDesktopServices, QPalette, QColor, QFont, QFontMetrics
from PySide6.QtCore import QSize
from PySide6.QtWidgets import (
    QApplication, QComboBox, QFileDialog, QFormLayout, QFrame, QGridLayout,
    QGroupBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMainWindow, QMessageBox, QPlainTextEdit, QProgressBar,
    QPushButton, QScrollArea, QSplitter, QStackedWidget, QTableWidget,
    QTableWidgetItem, QTextBrowser, QVBoxLayout, QWidget, QCheckBox, QSpinBox,
    QDoubleSpinBox, QTabBar, QStyledItemDelegate, QStyle, QStyleOptionViewItem
)

HERE=Path(__file__).resolve().parent
def resource(rel):
    """Путь к файлу ресурсов: рядом с кодом или внутри собранного exe (PyInstaller)."""
    return Path(getattr(sys,'_MEIPASS',HERE))/rel
def data_dir():
    """Папка с данными пользователя. Портативный режим: если рядом с программой лежит файл portable.txt, всё хранится в папке data рядом
    (можно носить на флешке). LATVIESU_DATA задаёт папку явно (так делает самопроверка). Иначе, как раньше, %APPDATA%\\LatviesuTrenins."""
    env=os.getenv('LATVIESU_DATA')
    if env: return Path(env)
    base=Path(sys.executable).resolve().parent if getattr(sys,'frozen',False) else Path(__file__).resolve().parent
    if (base/'portable.txt').is_file(): return base/'data'
    return Path(os.getenv('APPDATA',str(Path.home()))) / 'LatviesuTrenins'
APP_DIR=data_dir()
APP_DIR.mkdir(parents=True,exist_ok=True)
DB_PATH=APP_DIR/'latviesu_trenins.sqlite3'

# Local source modules are next to this file in the project.
sys.path.insert(0,str(HERE))
from content import TOPICS, THEORY, NOUNS, ADJ, VERBS, WORK_SITUATIONS, INTERVIEW, SEEDS, CASES, STAGES, stage_short
import theory_ru, theory_en, prompts, wordview, explain, updater, licenses
import i18n
from i18n import tr as _
from database import DB
from teacher import TeacherEngine
from services import morpho_analyze, morpho_inflect, tezaurs_word, tezaurs_examples, HttpError, fetch_letonika
from letonika_api import last_html

APP_VERSION='2.7.2'

ERROR_LOG=APP_DIR/'error.log'
_ERR_SEEN=set()
def log_error(text):
    """Дописывает ошибку в error.log рядом с базой. Никогда не падает."""
    try:
        with open(ERROR_LOG,'a',encoding='utf-8') as f: f.write(f'\n[{datetime.now():%Y-%m-%d %H:%M:%S}] версия {APP_VERSION}\n{text}\n')
    except Exception: pass

def install_crash_logger():
    """Без консоли (pythonw) ошибки в обработчиках кнопок раньше пропадали молча — «кнопка ничего не делает».
    Теперь каждая ошибка пишется в error.log и один раз показывается окном с текстом (одинаковые окна не повторяются)."""
    def hook(etype,value,tb):
        text=''.join(traceback.format_exception(etype,value,tb)); log_error(text)
        key=text.strip().splitlines()[-1] if text.strip() else ''
        if key in _ERR_SEEN or len(_ERR_SEEN)>=5: return
        _ERR_SEEN.add(key)
        try:
            if QApplication.instance(): QMessageBox.critical(None,_('Ошибка в программе'),_('Что-то пошло не так. Прогресс не потерян, программа продолжит работать.\n\nТекст ошибки (его можно прислать разработчику):\n{text}\nПолный журнал: {log}').format(text=text[-1500:],log=ERROR_LOG))
        except Exception: pass
    sys.excepthook=hook
    try: faulthandler.enable(open(APP_DIR/'crash_native.log','a'))       # аварийное завершение Qt/Python без исключения
    except Exception: pass
PERSONS=['es','tu','viņš/viņa','mēs','jūs','viņi/viņas']

# Curated correction for choice questions. The content list is intentionally easy to read;
# this map tells the trainer which option is correct.
CHOICE_CORRECT={
'Izvēlies: ___ atrodas Rīgā.':'Uzņēmums',
'Profesionālāk:':'Lūdzu, atsūtiet failu.',
'Pareizi:':['Man vajag pārbaudīt datus.'] [0],
'Pieklājīgāk:':'Es gribētu saņemt jūsu datus.',
'Pretstatu vislabāk izsaka:':'bet',
'Pareizi:':['Lai tas būtu skaidrs, pievienoju tabulu.'][0],
'Dabiskāk profesionāli:':'Lūdzu, atsūtiet informāciju.',
'Konkrēts, jau zināms objekts:':'jaunais klients',
'Kurš vārds ir divdabis?':'pārbaudīts',
'Dokuments ___.':'tiek pārbaudīts',
'Es eju ___ biroju.':'uz',
'Šobrīd viņa ___.':'strādā',
'5 klienti' : '5 klienti',
}
# Exact questions not covered by short prefix keys.
CHOICE_EXACT={
'Izvēlies: ___ atrodas Rīgā.':'Uzņēmums',
'Es eju ___ biroju.':'uz',
'Šobrīd viņa ___.':'strādā',
'Profesionālāk:':'Lūdzu, atsūtiet failu.',
'Pareizi:':'',
'Pieklājīgāk:':'Es gribētu saņemt jūsu datus.',
'Pretstatu vislabāk izsaka:':'bet',
'Kurš vārds ir divdabis?':'pārbaudīts',
'Dokuments ___.':'tiek pārbaudīts',
'Konkrēts, jau zināms objekts:':'jaunais klients',
'Dabiskāk profesionāli:':'Lūdzu, atsūtiet informāciju.',
}

def norm(s): return ' '.join((s or '').strip().lower().split())
def answer_options(c): return [x.strip() for x in str(c).split('|') if x.strip()] or ['']
def answer_ok(ans,c): return norm(ans) in [norm(x) for x in answer_options(c)]


def grade_from(pct, attempts=None):
    if attempts == 0: return '—'
    if pct>=95:return 'A'
    if pct>=85:return 'B'
    if pct>=75:return 'C'
    if pct>=65:return 'D'
    return 'E'

def open_url(url): QDesktopServices.openUrl(QUrl(url))

MUTED_LIGHT=(51,51,51)      # вторичный текст в светлой теме: тёмно-серый (контраст ~11:1 вместо ~2,3:1 у palette(mid))
MUTED_DARK=(196,199,204)    # то же в тёмной теме


def muted_css(dark): return 'rgb(%d,%d,%d)'%(MUTED_DARK if dark else MUTED_LIGHT)


class TopicDelegate(QStyledItemDelegate):
    """Тема в списке: сверху название на языке интерфейса, ниже мелко латышское название и этап."""
    def __init__(self,parent,dark_getter): super().__init__(parent); self._dark=dark_getter
    def sizeHint(self,option,index):
        f=QFont(option.font); fm=QFontMetrics(f); return QSize(120,fm.height()*2+16)
    def paint(self,painter,option,index):
        opt=QStyleOptionViewItem(option); self.initStyleOption(opt,index); main=opt.text; sub=index.data(Qt.UserRole+1) or ''; opt.text=''
        style=opt.widget.style() if opt.widget else QApplication.style(); style.drawControl(QStyle.CE_ItemViewItem,opt,painter,opt.widget)
        selected=bool(opt.state & QStyle.State_Selected); r=opt.rect.adjusted(8,4,-6,-4)
        painter.save(); f1=QFont(opt.font); f2=QFont(opt.font); f2.setPointSizeF(max(7.0,f1.pointSizeF()*0.85)) if f1.pointSizeF()>0 else None
        col=opt.palette.highlightedText().color() if selected else opt.palette.text().color()
        painter.setPen(col); painter.setFont(f1); h1=QFontMetrics(f1).height()
        painter.drawText(r.adjusted(0,0,0,0),Qt.AlignLeft|Qt.AlignTop,QFontMetrics(f1).elidedText(main,Qt.ElideRight,r.width()))
        painter.setFont(f2); painter.setPen(col if selected else QColor(*(MUTED_DARK if self._dark() else MUTED_LIGHT)))
        painter.drawText(r.adjusted(0,h1+1,0,0),Qt.AlignLeft|Qt.AlignTop,QFontMetrics(f2).elidedText(sub,Qt.ElideRight,r.width()))
        painter.restore()

def dark_palette():
    p=QPalette(); c=QColor
    roles={QPalette.Window:(32,33,36),QPalette.WindowText:(232,234,237),QPalette.Base:(24,25,28),QPalette.AlternateBase:(40,42,46),
           QPalette.ToolTipBase:(50,52,56),QPalette.ToolTipText:(232,234,237),QPalette.Text:(232,234,237),QPalette.Button:(48,50,54),
           QPalette.ButtonText:(232,234,237),QPalette.BrightText:(255,90,90),QPalette.Link:(110,170,255),QPalette.Highlight:(76,125,220),
           QPalette.HighlightedText:(255,255,255),QPalette.PlaceholderText:(172,176,182),QPalette.Mid:(95,99,106),QPalette.Light:(70,73,78),
           QPalette.Dark:(20,21,23),QPalette.Midlight:(60,63,68),QPalette.Shadow:(0,0,0)}
    for r,v in roles.items(): p.setColor(r,c(*v))
    for r in (QPalette.Text,QPalette.WindowText,QPalette.ButtonText): p.setColor(QPalette.Disabled,r,c(120,124,130))
    return p

def doc_css(dark):
    if dark: return 'h2,h3{color:#8ab4f8} th{background-color:#3a3d44;color:#e8eaed} td{color:#e8eaed} a{color:#8ab4f8} .muted{color:#c4c7cc} table{border-color:#6b7078}'
    return 'h2,h3{color:#1a4d8f} th{background-color:#e9edf5} a{color:#1a5fb4} .muted{color:#333333} table{border-color:#9aa3b2}'

def theory_page(tid):
    """Textbook page in the interface language; comparisons with Russian only for people who asked for them (i18n.l1())."""
    mod=theory_en if i18n.lang()=='en' else theory_ru
    return mod.theory_html(tid,l1=i18n.l1())


class TabbedBrowser(QWidget):
    """QTextBrowser с панелью вкладок. Обычные страницы показываются без вкладок; глагол — по одной группе форм на вкладку
    (Главное / Времена / Повелительное / …), чтобы все спряжения не лежали одной длинной кучей."""
    def __init__(self,parent=None):
        super().__init__(parent); lay=QVBoxLayout(self); lay.setContentsMargins(0,0,0,0); lay.setSpacing(4)
        self.tabs=QTabBar(); self.tabs.setExpanding(False); self.tabs.setUsesScrollButtons(True); self.tabs.setDrawBase(True); self.tabs.setVisible(False)
        self.view=QTextBrowser(); self.view.setOpenExternalLinks(True)
        lay.addWidget(self.tabs); lay.addWidget(self.view,1)
        self._head=''; self._foot=''; self._pages=[]; self._last_key='main'
        self.tabs.currentChanged.connect(self._show_tab)
    # --- совместимость с QTextBrowser ---
    def setOpenExternalLinks(self,v): self.view.setOpenExternalLinks(v)
    def document(self): return self.view.document()
    def toPlainText(self): return self.view.toPlainText()        # то, что видно сейчас (активная вкладка)
    def toHtml(self): return self.view.toHtml()
    def clear(self): self.setHtml('')
    def setHtml(self,h):
        self._pages=[]; self._head=self._foot=''
        self.tabs.blockSignals(True)
        while self.tabs.count(): self.tabs.removeTab(0)
        self.tabs.blockSignals(False); self.tabs.setVisible(False); self.view.setHtml(h)
    # --- вкладки ---
    def set_groups(self,head,pages,foot=''):
        """pages — [(key, название, html)]. Выбранная вкладка сохраняется при переходе к другому слову."""
        self._head,self._foot,self._pages=head,foot,list(pages)
        self.tabs.blockSignals(True)
        while self.tabs.count(): self.tabs.removeTab(0)
        for _unused,name,_unused in self._pages: self.tabs.addTab(name)
        keys=[k for k,_unused,_unused in self._pages]; idx=keys.index(self._last_key) if self._last_key in keys else 0
        self.tabs.setCurrentIndex(idx); self.tabs.blockSignals(False); self.tabs.setVisible(True); self._show_tab(idx)
    def _show_tab(self,i):
        if 0<=i<len(self._pages):
            self._last_key=self._pages[i][0]; self.view.setHtml(self._head+self._pages[i][2]+self._foot)
    def all_text(self):
        """Текст всех вкладок (для проверок)."""
        from PySide6.QtGui import QTextDocument
        d=QTextDocument(); d.setHtml(self._head+''.join(p for _unused,_unused,p in self._pages)+self._foot if self._pages else self.view.toHtml()); return d.toPlainText()

class Worker(QThread):
    done=Signal(object)
    failed=Signal(str)
    def __init__(self,parent,fn,*args,**kwargs): super().__init__(parent); self.fn=fn; self.args=args; self.kwargs=kwargs
    def run(self):
        try:self.done.emit(self.fn(*self.args,**self.kwargs))
        except Exception as e:self.failed.emit(str(e))

class App(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle(f'Latviešu treniņš {APP_VERSION}'); self.upd_worker=None
        try: self.setWindowIcon(QIcon(str(resource('assets/icon.png'))))
        except Exception: pass
        screen=QApplication.primaryScreen().availableGeometry()
        self.resize(min(1280, screen.width()-80), min(820, screen.height()-80))
        self.setMinimumSize(940,600)
        self.db=DB(DB_PATH); self.db.seed_topics(TOPICS,THEORY); self.db.seed_exercises(self._prepared_seeds()); self.db.seed_words(NOUNS,ADJ,VERBS)
        self.current_ex=None; self.exercise_started=None; self.worker=None; self.review_mode=False; self.dark=False
        self.theme=self.db.setting('theme','system')
        i18n.set_lang(self.db.setting('ui_lang','ru')); i18n.set_l1(self.db.setting('l1_ru',''))
        self.ru_mode=True
        self.teacher=TeacherEngine(self.db)
        self.setStyleSheet(self.styles())
        self.build()
        self.apply_theme(self.theme)
        self.load_prefs(); self.nav.setCurrentRow(0); self.refresh_all()
        QTimer.singleShot(2000,self.check_updates)

    def _prepared_seeds(self):
        out=[]
        for row in SEEDS:
            tid,typ,q,payload,why,rule,example,skill,diff=row
            if typ=='choice':
                opts=list(payload)
                correct=None
                # Questions are curated; choose the correct option by topic and exact wording.
                rules={
                    (1,'Izvēlies: ___ atrodas Rīgā.'):'Uzņēmums',
                    (3,'Es eju ___ biroju.'):'uz',
                    (5,'Šobrīd viņa ___.'):'strādā',
                    (7,'Profesionālāk:'):'Lūdzu, atsūtiet failu.',
                    (8,'Pareizi:'):'Man vajag pārbaudīt datus.',
                    (9,'Pieklājīgāk:'):'Es gribētu saņemt jūsu datus.',
                    (10,'Pareizi:'):'Lai tas būtu skaidrs, pievienoju tabulu.',
                    (11,'Pretstatu vislabāk izsaka:'):'bet',
                    (13,'Kura forma pareiza ar skaitli 5?'):'5 klienti',
                    (13,'Kura forma pareiza ar skaitli 10?'):'10 klientu',
                    (14,'Kurš vārds ir divdabis?'):'pārbaudīts',
                    (15,'Dokuments ___.'):'tiek pārbaudīts',
                    (16,'Konkrēts, jau zināms objekts:'):'jaunais klients',
                    (17,'Dabiskāk profesionāli:'):'Lūdzu, atsūtiet informāciju.',
                    (18,'Es strādāju ___ uzņēmumā, kurā ___ e‑komercijas projektu.'):'šajā; vadu',
                }
                correct=rules.get((tid,q))
                if correct is None:
                    raise ValueError(f'Choice exercise has no registered correct answer: topic={tid}, question={q!r}')
                if correct not in opts:
                    raise ValueError(f'Registered correct answer is not in options: topic={tid}, question={q!r}')
                out.append((tid,typ,q,correct,why,rule,example,skill,diff,json.dumps(opts,ensure_ascii=False)))
            else:
                out.append((tid,typ,q,payload,why,rule,example,skill,diff,None))
        return out

    def styles(self):
        return '''
        QWidget{font-size:14px}
        QLabel[class="subtitle"]{color:__MUTED__}
        QPushButton{padding:8px 12px;border:1px solid palette(mid);border-radius:6px}
        QPushButton:hover{border:1px solid palette(highlight)}
        QLineEdit,QPlainTextEdit,QComboBox{padding:6px;border:1px solid palette(mid);border-radius:5px}
        QListWidget,QTextBrowser,QPlainTextEdit,QLineEdit,QComboBox,QTableWidget{background:palette(base);color:palette(text)}
        QListWidget{border:1px solid palette(mid);border-radius:6px}
        QListWidget::item{padding:8px 6px}
        QListWidget::item:selected{background:palette(highlight);color:palette(highlighted-text)}
        QTextBrowser{border:1px solid palette(mid);border-radius:6px;padding:6px}
        QGroupBox{font-weight:600;border:1px solid palette(mid);border-radius:8px;margin-top:10px;padding-top:12px}
        QGroupBox::title{subcontrol-origin:margin;left:10px;padding:0 4px}
        QTableWidget{gridline-color:palette(mid);alternate-background-color:palette(alternate-base)}
        QHeaderView::section{padding:7px;font-weight:600}
        .title{font-size:28px;font-weight:700}
        '''.replace('__MUTED__',muted_css(self.dark))

    def build(self):
        central=QWidget(); root=QHBoxLayout(central); self.setCentralWidget(central)
        self.nav=QListWidget(); self.nav.setFixedWidth(245)
        nav=[_('🏠 Главная'),_('📚 Обучение'),_('🎯 Практика'),_('🔄 Повторение'),_('📖 Словарь'),_('🔤 Формы слова'),_('❌ Ошибки'),_('🧠 Мой учитель'),_('💼 Рабочие ситуации'),_('🗣 Собеседование'),_('📊 Статистика'),_('⚙ Настройки')]
        self.nav.addItems(nav); self.nav.currentRowChanged.connect(self.switch_page)
        self.pages=QStackedWidget()
        builders=[self.page_home,self.page_learning,self.page_practice,self.page_review,self.page_dictionary,self.page_forms,self.page_mistakes,self.page_teacher,self.page_work,self.page_interview,self.page_stats,self.page_settings]
        for fn in builders:self.pages.addWidget(fn())
        left=QWidget(); lv=QVBoxLayout(left); lv.setContentsMargins(0,0,0,0); lv.addWidget(self.nav,1)
        self.theme_btn=QPushButton(_('🌙 Тёмная тема')); self.theme_btn.clicked.connect(self.toggle_theme); lv.addWidget(self.theme_btn)
        left.setFixedWidth(245); root.addWidget(left); root.addWidget(self.pages,1)

    def apply_theme(self,name=None):
        name=name or self.theme; app=QApplication.instance()
        dark = name=='dark' or (name=='system' and app.styleHints().colorScheme()==Qt.ColorScheme.Dark)
        app.setStyle('Fusion'); pal=dark_palette() if dark else app.style().standardPalette()
        if not dark: pal.setColor(QPalette.PlaceholderText,QColor(*MUTED_LIGHT))      # подсказки в полях ввода: тёмно-серые, читаемые на белом
        app.setPalette(pal)
        self.theme=name; self.dark=dark; css=doc_css(dark)
        self.setStyleSheet(''); self.setStyleSheet(self.styles())      # force re-polish: QSS-styled widgets cache the old palette
        for b in self.findChildren(QTextBrowser): b.document().setDefaultStyleSheet(css)
        if hasattr(self,'theme_btn'): self.theme_btn.setText(_('☀ Светлая тема') if dark else _('🌙 Тёмная тема'))
        if hasattr(self,'theme_combo'):
            self.theme_combo.blockSignals(True); self.theme_combo.setCurrentIndex(max(0,self.theme_combo.findData(name))); self.theme_combo.blockSignals(False)
        if hasattr(self,'topic_list') and self.topic_list.currentItem(): self.show_topic(self.topic_list.currentItem())

    def refresh_topic_page(self):
        if hasattr(self,'topic_list') and self.topic_list.currentItem(): self.show_topic(self.topic_list.currentItem())

    def ask_first_language(self):
        """Первый запуск: один раз спросить язык. Тем, у кого уже есть история занятий, русский включается без вопроса."""
        if self.db.setting('ui_lang',''): return
        if self.db.stats()['attempts']>0: self.db.set_setting('ui_lang','ru'); return
        box=QMessageBox(self); box.setWindowTitle('Latviešu treniņš'); box.setText('Choose the language of the program / Выберите язык программы')
        en=box.addButton('English',QMessageBox.ButtonRole.AcceptRole); ru=box.addButton('Русский',QMessageBox.ButtonRole.AcceptRole); box.exec()
        code='ru' if box.clickedButton() is ru else 'en'
        self.lang_combo.setCurrentIndex(max(0,self.lang_combo.findData(code)))        # вызовет on_lang_combo, если язык поменялся
        self.db.set_setting('ui_lang',code)

    def toggle_theme(self):
        new='light' if self.dark else 'dark'; self.db.set_setting('theme',new); self.apply_theme(new)

    def on_lang_combo(self):
        code=self.lang_combo.currentData()
        if not code or code==i18n.lang(): return
        i18n.set_lang(code); self.db.set_setting('ui_lang',code)
        if self.db.setting('l1_ru','')=='': i18n.set_l1(None)       # автоматически: русский интерфейс — подсказки включены, английский — выключены
        page=max(0,self.nav.currentRow())
        self.nav.currentRowChanged.disconnect()
        self.build(); self.apply_theme(self.theme); self.load_prefs(); self.refresh_all()
        self.nav.setCurrentRow(page)

    def on_theme_combo(self):
        v=self.theme_combo.currentData()
        if v: self.db.set_setting('theme',v); self.apply_theme(v)

    def head(self,title,subtitle=''):
        w=QWidget(); l=QVBoxLayout(w); h=QLabel(title); h.setProperty('class','title'); l.addWidget(h)
        if subtitle:s=QLabel(subtitle); s.setProperty('class','subtitle'); s.setWordWrap(True); l.addWidget(s)
        return w

    def page_home(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.head('Latviešu treniņš',_('Тренажёр, который объясняет ошибку, а не просто сообщает “неправильно”.')))
        self.update_banner=QLabel(); self.update_banner.setTextFormat(Qt.RichText); self.update_banner.setOpenExternalLinks(True); self.update_banner.setWordWrap(True); self.update_banner.setStyleSheet('padding:10px;border:1px solid palette(highlight);border-radius:8px'); self.update_banner.hide(); l.addWidget(self.update_banner)
        self.home_stats=QLabel(); self.home_stats.setStyleSheet('padding:15px;border:1px solid palette(mid);border-radius:8px;font-size:16px'); l.addWidget(self.home_stats)
        grid=QGridLayout()
        for i,(tid,n,s,d) in enumerate(TOPICS):
            lvt=i18n.topic_lv(tid,n); b=QPushButton(f'{tid:02d}. {i18n.topic_name(tid,n)}\n'+(f'{lvt} · ' if lvt else '')+stage_short(_(s))); b.setMinimumHeight(62); b.clicked.connect(lambda _,x=tid:self.open_topic_by_id(x)); grid.addWidget(b,i//2,i%2)
        g=QGroupBox(_('Все темы')); gl=QVBoxLayout(g); gl.addLayout(grid); l.addWidget(g)
        sbox=QGroupBox(_('Этапы обучения — что это такое?')); sl=QVBoxLayout(sbox)
        for k,(nm,rng,desc) in STAGES.items():
            lab=QLabel(f'<b>{_(nm)}</b> — {_(rng)}<br>{_(desc)}'); lab.setTextFormat(Qt.RichText); lab.setWordWrap(True); sl.addWidget(lab)
        l.addWidget(sbox)
        box=QGroupBox(_('Как учимся')); bl=QVBoxLayout(box); bl.addWidget(self._wrapped(_('Теория → упражнение → проверка → “почему?” → похожее задание → интервальное повторение.')))
        bl.addWidget(self._wrapped(_('Можно работать полностью офлайн. При наличии интернета доступны Tēzaurs, морфологический API и Letonika. Свободные ответы можно бесплатно проверить в чате: кнопка «📋 Скопировать запрос».')))
        l.addWidget(box); l.addStretch()
        sc=QScrollArea(); sc.setWidgetResizable(True); sc.setFrameShape(QFrame.NoFrame); sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff); sc.setWidget(w); return sc      # на невысоком окне главная прокручивается, а не сжимается

    @staticmethod
    def _wrapped(text):
        lab=QLabel(text); lab.setWordWrap(True); return lab

    def open_topic_by_id(self,tid):
        self.nav.setCurrentRow(1); self.topic_list.setCurrentRow(tid-1); self.show_topic(self.topic_list.currentItem())

    def check_updates(self):
        """Фоновая проверка новой версии (GitHub Releases). Не блокирует окно; при любой ошибке молчит."""
        if not (updater.UPDATE_REPO or updater.UPDATE_URL) or self.db.setting('check_updates','1')!='1': return
        if self.upd_worker is not None and self.upd_worker.isRunning(): return
        w=Worker(self,updater.check_any,APP_VERSION); self.upd_worker=w; w.done.connect(self.show_update); w.start()

    def show_update(self,info):
        if not info: return
        notes=html.escape(info['notes'].strip().splitlines()[0]) if info.get('notes','').strip() else ''
        self.update_banner.setText(_('<b>Доступна новая версия {v}</b> (у тебя {cur}). <a href="{url}">Скачать</a>').format(v=html.escape(info['version']),cur=APP_VERSION,url=html.escape(info['url'],quote=True))+(f"<br><small>{notes}</small>" if notes else '')); self.update_banner.show()

    def refresh_home(self):
        s=self.db.stats(); self.home_stats.setText(_('Попыток: {attempts}   Правильно: {correct}   Точность: {accuracy:.1f}%   Карточек ошибок: {mistakes}   К повторению сейчас: {due}').format(**s)); self.home_stats.setWordWrap(True)

    def page_learning(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.head(_('Обучение'),_('Учебник по каждой теме: правило, таблицы, примеры с переводом, типичные ошибки и алгоритм решения. Темы сгруппированы по этапам (см. «Главная»).')))
        sp=QSplitter(Qt.Horizontal); self.topic_list=QListWidget();
        self.topic_list.setItemDelegate(TopicDelegate(self.topic_list,lambda:self.dark)); self.topic_list.setUniformItemSizes(True)
        for tid,n,s,d in TOPICS:
            it=QListWidgetItem(f'{tid:02d}. {i18n.topic_name(tid,n)}'); it.setData(Qt.UserRole,tid)
            lvt=i18n.topic_lv(tid,n); it.setData(Qt.UserRole+1,(f'{lvt} · ' if lvt else '')+stage_short(_(s))); it.setToolTip(f'{tid:02d}. {i18n.topic_label(tid,n)}\n{_(s)}'); self.topic_list.addItem(it)
        self.topic_list.currentItemChanged.connect(lambda cur,prev:self.show_topic(cur)); sp.addWidget(self.topic_list)
        self.topic_view=QTextBrowser(); self.topic_view.setOpenExternalLinks(True); sp.addWidget(self.topic_view); sp.setSizes([390,900]); l.addWidget(sp,1)
        row=QHBoxLayout(); b=QPushButton(_('🎯 Практика темы')); b.clicked.connect(self.practice_topic_from_learning); row.addWidget(b)
        l.addLayout(row); return w

    def show_topic(self,item):
        if not item:return
        tid=int(item.data(Qt.UserRole)); data=THEORY[tid]
        ts=[r for r in self.db.topic_stats() if r['id']==tid][0]; pct=(ts['correct']/ts['attempts']*100 if ts['attempts'] else 0); grade=grade_from(pct,ts['attempts'])
        stage=_(next(x[2] for x in TOPICS if x[0]==tid))
        lvt=i18n.topic_lv(tid,data["title"]); doc=f'<h2>{tid:02d}. {html.escape(i18n.topic_name(tid,data["title"]))}</h2>'+(f'<p class="muted">{html.escape(lvt)}</p>' if lvt else '')+f'<p><b>{stage}</b></p>'+theory_page(tid)
        doc+=_('<hr><p><b>Твоя статистика:</b> {n} попыток, {pct:.1f}% → оценка <b>{grade}</b>.</p>').format(n=ts["attempts"],pct=pct,grade=grade)
        self.topic_view.document().setDefaultStyleSheet(doc_css(self.dark)); self.topic_view.setHtml(doc)

    def practice_topic_from_learning(self):
        if self.topic_list.currentItem():
            tid=int(self.topic_list.currentItem().data(Qt.UserRole)); self.nav.setCurrentRow(2); self.topic_combo.setCurrentIndex(tid); self.start_practice(tid)

    def page_practice(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.head(_('Практика'),_('Есть фиксированные задания и генератор дополнительных вариантов из словаря и правил.')))
        top=QHBoxLayout(); self.topic_combo=QComboBox(); self.topic_combo.addItem(_('Все темы'),None)
        for tid,n,s,d in TOPICS:self.topic_combo.addItem(f'{tid:02d}. {i18n.topic_label(tid,n)}',tid)
        top.addWidget(self.topic_combo); b=QPushButton(_('Новое задание')); b.clicked.connect(self.new_task); top.addWidget(b)
        self.generator_check=QCheckBox(_('Использовать генератор')); self.generator_check.setChecked(True); top.addWidget(self.generator_check); l.addLayout(top)
        self.practice_title=QLabel(''); self.practice_title.setStyleSheet('font-size:18px;font-weight:600'); l.addWidget(self.practice_title)
        self.question=QLabel(_('Нажми «Новое задание».')); self.question.setWordWrap(True); self.question.setStyleSheet('font-size:22px;padding:16px;border:1px solid palette(mid);border-radius:8px'); l.addWidget(self.question)
        self.answer_edit=QLineEdit(); self.answer_edit.returnPressed.connect(self.submit_answer); self.answer_edit.setPlaceholderText(_('Введи ответ…')); self.answer_edit.setVisible(False); l.addWidget(self.answer_edit)
        self.answer_box=QVBoxLayout(); l.addLayout(self.answer_box)
        self.submit_btn=QPushButton(_('Проверить')); self.submit_btn.clicked.connect(self.submit_answer); self.submit_btn.setVisible(False); l.addWidget(self.submit_btn)
        self.feedback=QTextBrowser(); self.feedback.setOpenExternalLinks(True); self.feedback.setMinimumHeight(250); self.feedback.setVisible(False); l.addWidget(self.feedback,1)
        return w

    def clear_answer_box(self):
        while self.answer_box.count():
            it=self.answer_box.takeAt(0)
            if it.widget(): wd=it.widget(); wd.hide(); wd.setParent(None); wd.deleteLater()      # сразу убрать с экрана, не дожидаясь отложенного удаления

    def _generator_exercise(self,tid):
        # All 18 topics have a generator (see generators.py); it avoids repeating recent questions.
        import generators
        e=generators.generate(tid)
        ex=self.make_gen(tid,e['etype'],e['question'],e['correct'],e['why'],e['rule'],e['example'],e['skill'],e['difficulty'])
        ex['options_json']=json.dumps(e['options'],ensure_ascii=False) if e.get('options') else None
        return ex

    def make_gen(self,tid,typ,q,correct,why,rule,example,skill,diff):
        opts=None
        ex={'id':-random.randint(100000,999999),'topic_id':tid,'etype':typ,'question':q,'correct':correct,'options_json':opts,'why':why,'rule':rule,'example':example,'skill':skill,'difficulty':diff}
        return ex

    def start_practice(self,tid=None,due=False):
        if due:
            due_rows=self.db.due_exercises(50)
            self.current_ex=random.choice(due_rows) if due_rows else None
            if not due_rows: self.review_mode=False
        else:
            self.current_ex=None
            import generators
            gt=tid if tid else random.randint(1,18)
            if self.generator_check.isChecked() and gt in generators.TOPICS_WITH_GENERATOR and random.random()<0.85: self.current_ex=self._generator_exercise(gt)
            if not self.current_ex:
                self.current_ex=self.db.conn.execute('SELECT * FROM exercises '+('WHERE topic_id=? ' if tid else '')+'ORDER BY RANDOM() LIMIT 1', ((tid,) if tid else ())).fetchone()
        self.feedback.setVisible(False); self.feedback.clear(); self.feedback_base_html=''; self.answer_edit.clear(); self.answer_edit.setVisible(False); self.submit_btn.setVisible(False); self.clear_answer_box()
        if not self.current_ex:
            self.question.setText(_('Повторение завершено: на сейчас всё. Загляни позже или нажми «Новое задание».') if due else _('Пока нет заданий для этого режима.')); return
        self.exercise_started=time.monotonic(); self.practice_title.setText(_('Тема: {name}').format(name=next(i18n.topic_label(i,n) for i,n,s,d in TOPICS if i==self.current_ex["topic_id"])))
        self.question.setText(i18n.localize_question(self.current_ex['question']))
        if self.current_ex['etype']=='choice':
            opts=json.loads(self.current_ex['options_json'] or '[]')
            for o in opts:
                b=QPushButton(o); b.clicked.connect(lambda _,x=o:self.finish_exercise(x)); self.answer_box.addWidget(b)
        else:
            self.answer_edit.setVisible(True); self.submit_btn.setVisible(True); self.answer_edit.setFocus()

    def submit_answer(self):
        self.finish_exercise(self.answer_edit.text())

    def finish_exercise(self,answer):
        if not self.current_ex:return
        e=dict(self.current_ex); ok=answer_ok(answer,e['correct']); duration=int((time.monotonic()-self.exercise_started)*1000) if self.exercise_started else 0
        self._record(e,ok,answer,duration)
        self.answer_edit.setVisible(False); self.submit_btn.setVisible(False); self.clear_answer_box()
        title=_('✅ Правильно') if ok else _('❌ Ошибка')
        ans_h=html.escape(str(answer or '—')); corr_h=html.escape(' / '.join(answer_options(e['correct'])))
        out=f'<h2>{title}</h2><p><b>{_("Твой ответ:")}</b> {ans_h}</p><p><b>{_("Правильный ответ:")}</b> {corr_h}</p><hr>'
        saved=(_('Ошибка сохранена в интервальное повторение.') if self.ru_checkbox.isChecked() else 'Kļūda saglabāta intervālajai atkārtošanai.')
        if not ok:
            out+=self.explanation_html(e,False)+f'<p>{saved}</p>'
            cp=QPushButton(_('📋 Скопировать ошибку для разбора в чат')); cp.clicked.connect(lambda:self.copy_mistake(e,answer)); self.answer_box.addWidget(cp)
        else:
            if self.explain_ok_check.isChecked(): out+=self.explanation_html(e,True)
            out+=_('<p><b>Молодец.</b> Следующая проверка этого навыка будет реже, пока ответы остаются правильными.</p>')
        dq=QPushButton(_('⚑ Сомневаюсь в этом задании')); dq.setToolTip(_('Запомнить задание в списке сомнительных (только на этом компьютере, ничего никуда не отправляется)')); dq.clicked.connect(lambda:self.mark_doubt(e,answer,dq)); self.answer_box.addWidget(dq)
        nxt=QPushButton(_('Следующая карточка повторения') if self.review_mode else _('Следующее задание')); nxt.clicked.connect(self.next_task); self.answer_box.addWidget(nxt)
        self.feedback_base_html=out
        self.feedback.setHtml(out); self.feedback.setVisible(True); self.refresh_all()

    def explanation_html(self,e,ok):
        """Блок «почему так»: после ошибки всегда, после правильного ответа — если включено в настройках.
        На языке интерфейса — разбор именно этого примера (explain.py); в латышском режиме — поля упражнения (latvianize убирает русские метки)."""
        esc=lambda v:html.escape(str(v or ''))
        if self.ru_checkbox.isChecked():
            x=explain.explain(e)
            out=f'<h3>{_("Почему это правильно") if ok else _("Почему так")}</h3><p>{esc(x["why"] or i18n.latvianize(e.get("why")))}</p>'
            out+=f'<h3>{_("Правило")}</h3><p>{esc(x["rule"] or i18n.latvianize(e.get("rule")))}</p>'
            if x['check']: out+=f'<h3>{_("Как рассуждать")}</h3><p>{esc(x["check"])}</p>'
            if e.get('example'): out+=f'<h3>{_("Правильная фраза целиком")}</h3><p>{esc(e["example"])}</p>'
            return out
        out=f'<h3>Kāpēc?</h3><p>{esc(i18n.latvianize(e.get("why")))}</p><h3>Noteikums</h3><p>{esc(i18n.latvianize(e.get("rule")))}</p><h3>Piemērs</h3><p>{esc(e.get("example"))}</p>'
        if not ok: out+='<h3>Darbību secība</h3><p>1) Nosaki nozīmi → 2) atrodi konstrukciju → 3) uzdod jautājumu → 4) izveido formu → 5) pārbaudi teikumu.</p>'
        return out

    def _record(self,e,ok,ans,duration):
        # Generated questions are recorded in a synthetic row in memory; to keep history persistent,
        # insert them into exercises on first attempt.
        if e['id']<0:
            # Reuse an identical generated item instead of growing the DB with duplicates.
            existing=self.db.conn.execute(
                "SELECT * FROM exercises WHERE source='generated' AND topic_id=? AND question=? AND correct=? LIMIT 1",
                (e['topic_id'],e['question'],e['correct'])
            ).fetchone()
            if existing:
                e=dict(existing); self.current_ex=e
            else:
                self.db.conn.execute('INSERT INTO exercises(topic_id,etype,question,correct,options_json,why,rule,example,skill,difficulty,source) VALUES(?,?,?,?,?,?,?,?,?,?,?)',
                    (e['topic_id'],e['etype'],e['question'],e['correct'],e.get('options_json'),e['why'],e['rule'],e['example'],e['skill'],e.get('difficulty',1),'generated'))
                e=dict(e); e['id']=self.db.conn.execute('SELECT last_insert_rowid() x').fetchone()['x']; self.current_ex=e; self.db.conn.commit()
        self.db.record_attempt(e,ok,ans,duration)

    def new_task(self):
        self.review_mode=False; self.start_practice(self.topic_combo.currentData())

    def next_task(self):
        if self.review_mode: self.start_practice(None,True)
        else: self.start_practice(self.topic_combo.currentData())

    def mark_doubt(self,e,answer,button=None):
        q=i18n.localize_question(e['question']); new=self.db.add_doubt(int(e.get('topic_id') or 0),q,' / '.join(answer_options(e['correct'])),str(answer or ''))
        if button is not None: button.setEnabled(False); button.setText(_('⚑ Задание отмечено'))
        self.statusBar().showMessage(_('Задание добавлено в список сомнительных (Настройки → Сомнительные задания).') if new else _('Это задание уже в списке сомнительных.'),6000)
        if hasattr(self,'doubt_label'): self.refresh_doubts()

    def refresh_doubts(self):
        n=len(self.db.list_doubts()); self.doubt_label.setText(_('Отмечено заданий: {n}').format(n=n)); self.doubt_copy.setEnabled(n>0); self.doubt_clear.setEnabled(n>0)

    def copy_doubts(self):
        QApplication.clipboard().setText(prompts.doubt_text(APP_VERSION,self.db.list_doubts())); self.statusBar().showMessage(_('Список скопирован — покажи его человеку, который знает латышский, или вставь в чат.'),7000)

    def clear_doubts(self):
        if QMessageBox.question(self,_('Очистить список'),_('Удалить все отметки «сомневаюсь»?'))==QMessageBox.StandardButton.Yes: self.db.clear_doubts(); self.refresh_doubts()

    def show_sources(self):
        box=QMessageBox(self); box.setWindowTitle(_('Источники и лицензии')); box.setTextFormat(Qt.TextFormat.RichText); box.setText(licenses.sources_html()); box.exec()

    def copy_mistake(self,e,answer):
        x=explain.explain(e); QApplication.clipboard().setText(prompts.mistake_prompt(i18n.localize_question(e['question']),answer,' / '.join(answer_options(e['correct'])),x['rule'] or e['rule'],x['why'] or e['why']))
        self.statusBar().showMessage(_('Скопировано — вставь в чат (ChatGPT, Claude, Gemini) и отправь.'),7000)

    def _worker_finished(self,worker):
        if self.worker is worker:
            self.worker=None
        worker.deleteLater()

    def _friendly_error(self,err):
        s=str(err); low=s.lower()
        if '404' in s: return _('Сервис не нашёл эту статью (ошибка 404). Это не поломка программы: слова может не быть в онлайн-базе или она хранится под другой формой.')
        if any(x in low for x in ('timed out','urlopen','getaddrinfo','connection','network')): return _('Нет связи с сервисом. Проверь интернет — локальный словарь работает и без него.')
        return _('Не удалось получить данные: ')+s

    def run_online(self,fn,callback,silent=False,target=None):
        if self.worker and self.worker.isRunning():
            if not silent: QMessageBox.information(self,_('Запрос уже выполняется'),_('Дождись завершения текущего онлайн-запроса.'))
            return False
        worker=Worker(self,fn); self.worker=worker
        worker.done.connect(callback)
        worker.finished.connect(lambda w=worker:self._worker_finished(w))
        def failed(e):
            msg=html.escape(self._friendly_error(e)); detail=f'<p><small>{html.escape(str(e))}</small></p>'
            if target is not None: target.setHtml(f'{_("<h3>Онлайн-запрос не удался</h3><p>")}{msg}</p>'+detail)
            elif silent: self.dict_detail.setHtml(f'{_("<h3>Онлайн-запрос не удался</h3><p>")}{msg}</p>'+self._links_html(self.dict_search.text().strip())+detail)
            else: QMessageBox.warning(self,_('Онлайн-ошибка'),self._friendly_error(e))
        worker.failed.connect(failed)
        worker.start(); return True

    def page_review(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.head(_('Повторение'),_('Правильный ответ увеличивает интервал повторения, а новая ошибка сокращает его.')))
        self.review_info=QLabel(); self.review_info.setWordWrap(True); l.addWidget(self.review_info)
        b=QPushButton(_('Начать повторение')); b.clicked.connect(self.start_review); l.addWidget(b)
        l.addWidget(QLabel(_('Правило: правильный ответ увеличивает интервал, ошибка возвращает карточку раньше. Карточки создаются из твоих ошибок в практике.')))
        l.addStretch(); return w

    def start_review(self):
        if not self.db.due_exercises(1):
            QMessageBox.information(self,_('Повторение'),_('Сейчас нечего повторять.\nКарточки появляются, когда ты ошибаешься в «Практике», и возвращаются через интервал. Сделай несколько заданий — и приходи сюда.')); return
        self.review_mode=True; self.nav.setCurrentRow(2); self.start_practice(None,True)

    def refresh_review(self):
        s=self.db.stats(); self.review_info.setText(_('Всего карточек ошибок: {n}\nСейчас уже пора: {due}').format(n=s['mistakes'],due=s['due']))

    def page_dictionary(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.head(_('Словарь'),_('Локальная рабочая лексика + онлайн Tēzaurs. Поиск работает и по переводу.')))
        top=QHBoxLayout(); self.dict_search=QLineEdit(); self.dict_search.setPlaceholderText(_('например: klientiem / uzņēmumā / документ')); self.dict_search.returnPressed.connect(self.search_dictionary); top.addWidget(self.dict_search); b=QPushButton(_('Найти')); b.clicked.connect(self.search_dictionary); top.addWidget(b); l.addLayout(top)
        buttons=QHBoxLayout();
        for txt,fn in [(_('Добавить слово'),'add_word_dialog'),(_('Импорт CSV'),'import_csv'),(_('Экспорт JSON'),'export_all')]:
            b=QPushButton(txt); b.clicked.connect(getattr(self,fn)); buttons.addWidget(b)
        l.addLayout(buttons)
        self.dict_table=QTableWidget(0,5); self.dict_table.setHorizontalHeaderLabels([_('Лемма'),_('Перевод'),'POS',_('Род'),_('Источник')]); self.dict_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); self.dict_table.setMaximumHeight(130); l.addWidget(self.dict_table)
        self.dict_detail=TabbedBrowser(); l.addWidget(self.dict_detail,1)
        self.dict_table.cellClicked.connect(lambda row,col:self._dict_row_clicked(row))
        return w

    def search_dictionary(self):
        q=self.dict_search.text().strip(); self.dict_table.setRowCount(0)
        rows=self.db.all_words(q)
        for r in rows:
            i=self.dict_table.rowCount(); self.dict_table.insertRow(i)
            for c,v in enumerate([r['lemma'],i18n.gloss(r['lemma'],r['ru']),r['pos'],r['gender'],r['source']]):self.dict_table.setItem(i,c,QTableWidgetItem(str(v or '')))
        if rows:
            best=next((k for k,r in enumerate(rows) if r['lemma'].casefold()==q.casefold()),0)      # exact match first
            self.dict_table.selectRow(best); self.show_word_row(rows[best])
        else:
            self.dict_detail.setHtml(_('<h3>Локально не найдено</h3><p>Ниже можно проверить онлайн через Tēzaurs или морфологический анализ.</p>'))
            self.online_word(q)

    def _dict_row_clicked(self,row):
        if 0 <= row < self.dict_table.rowCount():
            lemma=self.dict_table.item(row,0).text(); rr=self.db.conn.execute('SELECT * FROM words WHERE lemma=?',(lemma,)).fetchone()
            if rr:self.show_word_row(rr)

    def show_word_row(self,r):
        head,groups,foot=wordview.card_parts(r,self.db.forms_for(r['id']),self.db.examples_for(r['id'])); foot+=self._links_html(r['lemma'])
        self.dict_detail.document().setDefaultStyleSheet(doc_css(self.dark))
        if groups: self.dict_detail.set_groups(head,groups,foot)
        else: self.dict_detail.setHtml(head+foot)

    def _links_html(self,q):
        enc=urllib.parse.quote(q or '',safe='')
        return f'<p>🔗 <a href="https://tezaurs.lv/{enc}">Tēzaurs</a> · <a href="https://www.letonika.lv/groups/default.aspx?r=1100&q={enc}&title={enc}/0&g=5">Letonika</a></p>' 

    def online_word(self,q):
        if not q:return
        self.dict_detail.setHtml(_('<h3>«{word}» нет в локальном словаре</h3><p>Ищу онлайн (морфологический анализ)…</p>').format(word=html.escape(q))+self._links_html(q))
        self.run_online(lambda:morpho_analyze(q,True,True), lambda data:self.show_online_word(q,data), silent=True)

    def show_online_word(self,q,data):
        table=self._morphology_table_html(data)
        body=table or _('<p>Сервис не вернул таблицу форм для этого слова.</p>')
        self.dict_detail.setHtml(f'{_("<h3>Онлайн: ")}{html.escape(q)}{_("</h3><p>Результат морфологического анализа (формы слова и признаки):</p>")}{body}'+self._links_html(q)+_('<p><small>Чтобы увидеть полную парадигму, открой «Формы слова» → «Построить парадигму» или «Letonika».</small></p>'))

    def page_forms(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.head(_('Формы слова'),_('Онлайн-анализ принимает словоформу и может показать лемму и признаки; по лемме можно сгенерировать парадигму.')))
        row=QHBoxLayout(); self.form_input=QLineEdit(); self.form_input.setPlaceholderText(_('например: uzņēmumiem / klientu / runāšu')); self.form_input.returnPressed.connect(self.analyze_form); row.addWidget(self.form_input)
        b=QPushButton(_('🔎 Анализ формы')); b.clicked.connect(self.analyze_form); row.addWidget(b); b2=QPushButton(_('📋 Построить парадигму')); b2.clicked.connect(self.inflect_form); row.addWidget(b2); b3=QPushButton(_('🟦 Letonika: таблица')); b3.clicked.connect(self.letonika_form); row.addWidget(b3); l.addLayout(row)
        diag=QPushButton(_('💾 Сохранить ответ Letonika в файл (для диагностики)')); diag.clicked.connect(self.save_letonika_html); l.addWidget(diag)
        self.forms_result=TabbedBrowser(); l.addWidget(self.forms_result,1); return w

    def analyze_form(self):
        q=self.form_input.text().strip();
        if not q:return
        self.forms_result.setHtml(_('<p>Анализирую…</p>')); self.run_online(lambda:morpho_analyze(q,True,True),lambda d:self.show_morph_result(q,d),target=self.forms_result)

    def inflect_form(self):
        q=self.form_input.text().strip();
        if not q:return
        self.forms_result.setHtml(_('<p>Строю парадигму…</p>')); self.run_online(lambda:morpho_inflect(q,True,True),lambda d:self.show_inflect_result(q,d),target=self.forms_result)

    def _morphology_table_html(self,data):
        rows = data if isinstance(data,list) else []
        if not rows or not all(isinstance(x,dict) for x in rows):
            return ''
        fields=[('Wordform','Wordform'),('Part of speech','POS'),('Case','Case'),('Number','Number'),('Gender','Gender'),('Tense','Tense'),('Person','Person'),('Mood','Mood'),('Declension','Declension'),('Guesswork','Guesswork')]
        useful=[f for f in fields if any(f[0] in r or f[1] in r for r in rows)]
        if not useful:return ''
        out="<table border='1' cellpadding='6'><tr>"+''.join(f'<th>{html.escape(label)}</th>' for _unused,label in useful)+"</tr>"
        for r in rows:
            out+='<tr>'
            for key,label in useful:
                value=r.get(key, r.get(label,''))
                out+=f'<td>{html.escape(str(value or ""))}</td>'
            out+='</tr>'
        return out+'</table>'

    def show_morph_result(self,q,data):
        pretty=html.escape(json.dumps(data,ensure_ascii=False,indent=2)); table=self._morphology_table_html(data)
        body=table or f'<pre>{pretty}</pre>'
        html_out=f'{_("<h2>Морфологический анализ: ")}{html.escape(q)}{_("</h2><p>Источник: Latvian morphology API / Tēzaurs.</p>")}'+body
        html_out+=f'<p><a href="https://www.letonika.lv/groups/default.aspx?r=1100&q={urllib.parse.quote(q,safe="")}&title={urllib.parse.quote(q,safe="")}/0&g=5">'+_('Открыть Letonika')+'</a></p>'
        self.forms_result.setHtml(html_out)

    def show_inflect_result(self,q,data):
        pretty=html.escape(json.dumps(data,ensure_ascii=False,indent=2)); table=self._morphology_table_html(data)
        body=table or f'<pre>{pretty}</pre>'
        html_out=f'{_("<h2>Парадигма: ")}{html.escape(q)}{_("</h2><p>Ответ морфологического API:</p>")}'+body
        self.forms_result.setHtml(html_out)

    def letonika_form(self):
        q=self.form_input.text().strip()
        if not q:return
        self.forms_result.setHtml(_('<p>Получаю таблицу Letonika…</p>'))
        self.run_online(lambda:fetch_letonika(q), self.show_letonika_result, target=self.forms_result)

    def save_letonika_html(self):
        raw=last_html()
        if not raw: QMessageBox.information(self,'Letonika',_('Сначала нажми «Letonika: таблица» для какого-нибудь слова.')); return
        p,_flt=QFileDialog.getSaveFileName(self,_('Сохранить ответ Letonika'),'letonika_response.html','HTML (*.html)')
        if p: Path(p).write_text(raw,encoding='utf-8'); QMessageBox.information(self,_('Готово'),_('Файл сохранён. Его можно показать разработчику, если таблица распознана не полностью.'))

    def show_letonika_result(self, data):
        E=html.escape; q=E(str(data.get('query',''))); lemma=E(str(data.get('lemma') or '—')); pos=E(str(data.get('part_of_speech') or '—'))
        head=f"<h2>Letonika: {q}{_('</h2><p><b>Лемма:</b> ')}{lemma}{_('<br><b>Часть речи:</b> ')}{pos}</p>"
        features=data.get('features') or {}
        labels=[f"{n}: {E(features[k])}" for k,n in (('gender',_('род')),('number',_('число')),('case',_('падеж'))) if features.get(k)]
        if labels: head+=_('<p><b>Распознанные признаки:</b> ')+' · '.join(labels)+'</p>'
        groups=wordview.letonika_groups(data); body=''
        lem=(data.get('lemma') or data.get('query') or '').strip().lower()
        if groups is None:
            for sec in data.get('sections',[]): body+=f"<h3>{E(str(sec.get('title','')))}</h3>"+wordview.letonika_section_html(sec)
            if lem in NOUNS and not any(s.get('kind')=='noun' for s in data.get('sections',[])): body+=_('<h3>Таблица (построена локально)</h3>')+wordview.noun_html(lem)
            if not data.get('sections') and lem not in NOUNS: body+=_('<p>Структурированную парадигму распознать не удалось. Нажми «💾 Сохранить ответ Letonika в файл» и пришли файл — я доработаю разбор. Пока можно открыть страницу Letonika.</p>')
        foot=''
        if data.get('warning'): foot+='<p><b>Letonika:</b> '+E(str(data['warning']))+'</p>'
        url=E(str(data.get('url','')),quote=True)
        if url: foot+=f'<p><a href="{url}">'+_('Открыть Letonika — источник')+'</a></p>'
        self.forms_result.document().setDefaultStyleSheet(doc_css(self.dark))
        if groups: self.forms_result.set_groups(head,groups,foot)
        else: self.forms_result.setHtml(head+body+foot)

    def page_mistakes(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.head(_('Журнал ошибок'),_('Ошибка остаётся видимой вместе с правилом и следующим повторением.')))
        self.mistake_table=QTableWidget(0,7); self.mistake_table.setHorizontalHeaderLabels([_('Тема'),_('Вопрос'),_('Твой ответ'),_('Правильный'),_('Почему'),_('Повторить'),_('Интервал')])
        self.mistake_table.setWordWrap(True); self.mistake_table.setAlternatingRowColors(True)
        h=self.mistake_table.horizontalHeader(); h.setSectionResizeMode(0,QHeaderView.Fixed); h.resizeSection(0,240); h.setSectionResizeMode(1,QHeaderView.Stretch); h.setSectionResizeMode(2,QHeaderView.ResizeToContents); h.setSectionResizeMode(3,QHeaderView.ResizeToContents); h.setSectionResizeMode(4,QHeaderView.Stretch); h.setSectionResizeMode(5,QHeaderView.ResizeToContents); h.setSectionResizeMode(6,QHeaderView.ResizeToContents)
        l.addWidget(self.mistake_table,1)
        b=QPushButton(_('Обновить')); b.clicked.connect(self.refresh_mistakes); l.addWidget(b); return w

    def refresh_mistakes(self):
        rows=self.db.mistakes(); self.mistake_table.setRowCount(len(rows))
        for i,r in enumerate(rows):
            vals=[i18n.topic_label(r['topic_id'],r['topic']),i18n.localize_question(r['question']),r['user_answer'] or '—',r['correct'],(explain.explain(dict(r))['why'] if i18n.lang()=='en' else '') or r['why'],r['due_at'],f"{r['interval_days']:.1f}{_(' дн.')}"]
            for c,v in enumerate(vals):self.mistake_table.setItem(i,c,QTableWidgetItem(str(v)))
        self.mistake_table.resizeRowsToContents()

    def page_teacher(self):
        w=QWidget(); l=QVBoxLayout(w)
        l.addWidget(self.head(_('🧠 Мой учитель'),_('Офлайн-анализ твоих ошибок: паттерны → объяснение → рекомендации → план на сегодня.')))
        top=QHBoxLayout()
        self.teacher_period=QComboBox(); self.teacher_period.addItem(_('Последние 14 дней'),14); self.teacher_period.addItem(_('Последние 30 дней'),30); self.teacher_period.addItem(_('Последние 60 дней'),60); self.teacher_period.setCurrentIndex(2)
        top.addWidget(self.teacher_period)
        b=QPushButton(_('🔄 Обновить анализ')); b.clicked.connect(self.refresh_teacher); top.addWidget(b)
        action_row=QHBoxLayout()
        l.addLayout(top)
        self.teacher_start_button=QPushButton(_('🎯 Начать рекомендованную тренировку'))
        self.teacher_start_button.clicked.connect(self.start_teacher_training)
        action_row.addWidget(self.teacher_start_button)
        self.teacher_review_button=QPushButton(_('🔄 Перейти к повторению'))
        self.teacher_review_button.clicked.connect(lambda:self.nav.setCurrentRow(3))
        action_row.addWidget(self.teacher_review_button)
        l.addLayout(action_row)
        self.teacher_summary=QTextBrowser(); self.teacher_summary.setMinimumHeight(180); l.addWidget(self.teacher_summary)
        split=QSplitter(Qt.Vertical)
        self.teacher_pattern_table=QTableWidget(0,5); self.teacher_pattern_table.setHorizontalHeaderLabels([_('Приоритет'),_('Паттерн'),_('Попытки'),_('Ошибки'),_('Точность')]); self.teacher_pattern_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); split.addWidget(self.teacher_pattern_table)
        self.teacher_mastery_table=QTableWidget(0,4); self.teacher_mastery_table.setHorizontalHeaderLabels([_('Навык'),_('Освоение'),_('Попытки'),_('Уверенность')]); self.teacher_mastery_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); split.addWidget(self.teacher_mastery_table)
        l.addWidget(split,1)
        self.teacher_plan=QTextBrowser(); self.teacher_plan.setMinimumHeight(170); l.addWidget(self.teacher_plan)
        self.refresh_teacher()
        return w

    def start_teacher_training(self):
        snap=self.teacher.snapshot(self.teacher_period.currentData() if hasattr(self,'teacher_period') else 60)
        topics=self.teacher.top_weak_points(snap,limit=10)
        topic_id=None
        for kind,_unused,data in topics:
            if kind=='topic':
                topic_id=data.get('id'); break
        if topic_id is None and snap.get('topics'):
            topic_id=snap['topics'][0].get('id')
        self.nav.setCurrentRow(2)
        self.start_practice(topic_id)

    def refresh_teacher(self):
        if not hasattr(self,'teacher_summary'): return
        days=self.teacher_period.currentData() if hasattr(self,'teacher_period') else 60
        snap=self.teacher.snapshot(days)
        report=self.teacher.report(snap)
        esc=lambda x: html.escape(str(x or ''))
        confidence=_('высокая') if report['confidence']>=0.75 else _('средняя') if report['confidence']>=0.35 else _('низкая')
        out=f'<h2>{esc(report["headline"])}</h2><p>{esc(report["summary"])}{_("</p><p><b>Надёжность диагноза:</b> ")}{confidence}{_(". Он повышается по мере накопления реальных попыток.</p>")}'
        if report['actions']:
            out+=_('<h3>Совет учителя</h3><ol>')+''.join(f'<li>{esc(x)}</li>' for x in report['actions'])+'</ol>'
        if snap['error_signatures']:
            r=snap['error_signatures'][0]
            out+=f'{_("<p><b>Самый устойчивый повтор:</b> <code>")}{esc(r["wrong"])}</code> → <code>{esc(r["right"])}</code> · {r["count"]}{_(" раз.<br>Это уже похоже на паттерн, а не на случайную оговорку.</p>")}'
        self.teacher_summary.setHtml(out)

        patterns=snap['rules'][:10]
        self.teacher_pattern_table.setRowCount(len(patterns))
        for i,p in enumerate(patterns):
            vals=[f'{p["priority"]:.0f}',p['title'],p['attempts'],p['errors'],f'{p["accuracy"]:.1f}%']
            for c,v in enumerate(vals): self.teacher_pattern_table.setItem(i,c,QTableWidgetItem(str(v)))

        mastery=self.teacher.mastery_map(snap)
        self.teacher_mastery_table.setRowCount(len(mastery))
        for i,x in enumerate(mastery):
            vals=[x['skill'],f'{x["mastery"]:.1f}%',x['attempts'],f'{x["confidence"]*100:.0f}%']
            for c,v in enumerate(vals): self.teacher_mastery_table.setItem(i,c,QTableWidgetItem(str(v)))

        plan=self.teacher.daily_plan(snap,15)
        if plan:
            ph=_('<h3>План на сегодня · 15 минут</h3><ol>')+''.join(f'<li><b>{esc(x["title"])}</b> — {esc(x["reason"])} <span class="muted">({x["minutes"]}{_(" мин.)</span></li>")}' for x in plan)+'</ol>'
        else:
            ph=_('<h3>План на сегодня</h3><p>Сделай несколько заданий, чтобы учитель смог сформировать персональный план.</p>')
        self.teacher_plan.setHtml(ph)

    def page_work(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.head(_('Рабочие ситуации'),_('Напиши ответ по-латышски, затем скопируй готовый запрос и вставь его в чат (ChatGPT, Claude, Gemini) — бесплатно получишь разбор в формате «Твой вариант / Лучше / Почему».')))
        self.work_combo=QComboBox(); self.work_combo.addItems([x[0] for x in WORK_SITUATIONS]); self.work_combo.currentIndexChanged.connect(self.refresh_work); l.addWidget(self.work_combo)
        self.work_prompt=QLabel(); self.work_prompt.setWordWrap(True); l.addWidget(self.work_prompt); self.work_hint=QLabel(); self.work_hint.setWordWrap(True); self.work_hint.setProperty('class','subtitle'); l.addWidget(self.work_hint)
        self.work_answer=QPlainTextEdit(); self.work_answer.setPlaceholderText('Uzraksti atbildi latviski…'); l.addWidget(self.work_answer,1)
        row=QHBoxLayout(); b=QPushButton(_('📋 Копировать ответ')); b.clicked.connect(lambda: QApplication.clipboard().setText(self.work_answer.toPlainText())); row.addWidget(b)
        b2=QPushButton(_('📋 Скопировать запрос для проверки в чате')); b2.clicked.connect(lambda:self.copy_check_prompt('work')); row.addWidget(b2); l.addLayout(row)
        self.work_result=QTextBrowser(); l.addWidget(self.work_result,1); return w

    def recent_mistakes(self,n=5):
        try: rows=self.db.conn.execute('SELECT e.question q, e.correct c, m.user_answer u FROM mistakes m JOIN exercises e ON e.id=m.exercise_id ORDER BY m.last_wrong DESC LIMIT ?',(n,)).fetchall()
        except Exception: rows=[]
        return [(r['q'],r['u'] or '',answer_options(r['c'])[0]) for r in rows]

    def copy_check_prompt(self,kind):
        if kind=='work': txt=self.work_answer.toPlainText().strip(); t,p,h=WORK_SITUATIONS[self.work_combo.currentIndex()]; task=f'{t}. {p}'; view=self.work_result
        else: txt=self.interview_answer.toPlainText().strip(); q=INTERVIEW[self.interview_combo.currentIndex()]; task=f'{q[0]} — {q[1]}'; view=self.interview_result
        if not txt: self.statusBar().showMessage(_('Сначала напиши ответ.'),5000); return
        QApplication.clipboard().setText(prompts.check_prompt(task,txt,recent=self.recent_mistakes()))
        view.setHtml(_('<h3>📋 Запрос скопирован</h3><p>Вставь его в чат (<b>Ctrl+V</b>) и отправь. В запрос уже включены уровень, формат исправлений и твои недавние ошибки.</p><h3>Самопроверка до отправки</h3><ul><li>Окончания существительных и падежи после предлогов.</li><li>Согласование прилагательных (род, число, падеж).</li><li>Время и лицо глагола; отрицание ne-.</li><li>Запятые перед jo, ja, kad, ka, lai.</li><li>Вежливая форма <b>jūs</b>, слово <b>lūdzu</b>.</li></ul>'))

    def refresh_work(self):
        t,p,h=WORK_SITUATIONS[self.work_combo.currentIndex()]; self.work_prompt.setText(p); self.work_hint.setText(_('Подсказка: ')+h)

    def page_interview(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.head(_('Собеседование'),_('Тренируем короткие, естественные ответы. Напиши ответ, затем скопируй запрос и вставь его в чат для бесплатной проверки.')))
        self.interview_combo=QComboBox(); self.interview_combo.addItems([x[0] for x in INTERVIEW]); self.interview_combo.currentIndexChanged.connect(self.refresh_interview); l.addWidget(self.interview_combo)
        self.interview_task=QLabel(); self.interview_task.setWordWrap(True); l.addWidget(self.interview_task)
        self.interview_answer=QPlainTextEdit(); self.interview_answer.setPlaceholderText('Atbildi latviski…'); l.addWidget(self.interview_answer,1)
        row=QHBoxLayout(); c=QPushButton(_('📋 Копировать ответ')); c.clicked.connect(lambda:QApplication.clipboard().setText(self.interview_answer.toPlainText())); row.addWidget(c)
        ai=QPushButton(_('📋 Скопировать запрос для проверки в чате')); ai.clicked.connect(lambda:self.copy_check_prompt('interview')); row.addWidget(ai); l.addLayout(row)
        self.interview_result=QTextBrowser(); l.addWidget(self.interview_result,1); return w

    def refresh_interview(self): self.interview_task.setText(INTERVIEW[self.interview_combo.currentIndex()][1])
    def page_stats(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.head(_('Статистика'),_('После каждой темы приложение считает процент и условную оценку A–E.')))
        self.stats_label=QLabel(); l.addWidget(self.stats_label)
        self.stats_table=QTableWidget(0,6); self.stats_table.setHorizontalHeaderLabels(['№',_('Тема'),_('Попытки'),_('Правильно'),_('Точность'),_('Оценка')]); sh=self.stats_table.horizontalHeader(); sh.setSectionResizeMode(QHeaderView.ResizeToContents); sh.setSectionResizeMode(1,QHeaderView.Stretch); self.stats_table.setEditTriggers(QTableWidget.NoEditTriggers); l.addWidget(self.stats_table,1)
        self.skill_table=QTableWidget(0,3); self.skill_table.setHorizontalHeaderLabels([_('Навык'),_('Попытки'),_('Точность')]); self.skill_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch); l.addWidget(self.skill_table,1); return w

    def refresh_stats(self):
        s=self.db.stats(); self.stats_label.setText(f'{_("Всего попыток: ")}{s["attempts"]}{_(" · точность: ")}{s["accuracy"]:.1f}{_("% · карточек ошибок: ")}{s["mistakes"]}{_(" · к повторению: ")}{s["due"]}')
        rows=self.db.topic_stats(); self.stats_table.setRowCount(len(rows))
        for i,r in enumerate(rows):
            pct=r['correct']/r['attempts']*100 if r['attempts'] else 0
            vals=[r['id'],i18n.topic_label(r['id'],r['name']),r['attempts'],r['correct'],f'{pct:.1f}%',grade_from(pct,r['attempts'])]
            for c,v in enumerate(vals):self.stats_table.setItem(i,c,QTableWidgetItem(str(v)))
        sk=self.db.skill_stats(); self.skill_table.setRowCount(len(sk))
        for i,r in enumerate(sk):
            pct=r['c']/r['n']*100 if r['n'] else 0
            for c,v in enumerate([r['skill'],r['n'],f'{pct:.1f}%']):self.skill_table.setItem(i,c,QTableWidgetItem(str(v)))

    def page_settings(self):
        w=QWidget(); l=QVBoxLayout(w); l.addWidget(self.head(_('Настройки'),_('Офлайн по умолчанию. Интернет-модули включаются только когда нужны.')))
        form=QFormLayout()
        self.lang_combo=QComboBox()
        for code in i18n.SUPPORTED: self.lang_combo.addItem(i18n.NAMES[code],code)
        self.lang_combo.setCurrentIndex(max(0,self.lang_combo.findData(i18n.lang())))
        self.lang_combo.currentIndexChanged.connect(self.on_lang_combo); form.addRow(_('Язык интерфейса'),self.lang_combo)
        self.theme_combo=QComboBox()
        for label,val in ((_('Как в системе'),'system'),(_('Светлая'),'light'),(_('Тёмная'),'dark')): self.theme_combo.addItem(label,val)
        self.theme_combo.setCurrentIndex(max(0,self.theme_combo.findData(self.theme))); self.theme_combo.currentIndexChanged.connect(self.on_theme_combo); form.addRow(_('Тема оформления'),self.theme_combo)
        self.ru_checkbox=QCheckBox(_('Показывать объяснения ошибок на русском (выкл. — больше латышских терминов)')); self.ru_checkbox.setChecked(True); form.addRow(_('Язык объяснений'),self.ru_checkbox)
        self.l1_check=QCheckBox(_('Подсказки для русскоговорящих: сравнения с русским и «типичные ошибки русскоговорящих» в теории')); self.l1_check.setChecked(i18n.l1()); form.addRow(_('Родной язык'),self.l1_check)
        self.explain_ok_check=QCheckBox(_('Показывать разбор «почему так» и после правильного ответа (чтобы понимать, а не угадывать)')); self.explain_ok_check.setChecked(True); form.addRow(_('Разбор'),self.explain_ok_check)
        self.updates_check=QCheckBox(_('Проверять новую версию при запуске (обычный запрос к странице релизов, ничего о тебе не отправляется)')); self.updates_check.setChecked(True); form.addRow(_('Обновления'),self.updates_check)
        l.addLayout(form)
        info=QLabel(_('AI-проверка через API временно отключена. Бесплатная проверка свободных ответов: в «Рабочих ситуациях» и «Собеседовании» нажми «Скопировать запрос» и вставь его в чат.')); info.setWordWrap(True); info.setProperty('class','subtitle'); l.addWidget(info)
        row=QHBoxLayout(); s=QPushButton(_('Сохранить')); s.clicked.connect(self.save_settings); row.addWidget(s); ex=QPushButton(_('Экспорт прогресса JSON')); ex.clicked.connect(self.export_all); row.addWidget(ex); im=QPushButton(_('Импорт прогресса JSON')); im.clicked.connect(self.import_progress); row.addWidget(im); l.addLayout(row)
        row2=QHBoxLayout(); csv=QPushButton(_('Импорт слов CSV')); csv.clicked.connect(self.import_csv); row2.addWidget(csv); sample=QPushButton(_('Создать пример CSV')); sample.clicked.connect(self.create_sample_csv); row2.addWidget(sample); l.addLayout(row2)
        danger=QPushButton(_('🗑 Сбросить статистику…')); danger.setToolTip(_('Удаляет ответы, ошибки и карточки повторения. Словарь и настройки остаются.')); danger.clicked.connect(self.reset_stats); l.addWidget(danger)
        dg=QGroupBox(_('Сомнительные задания')); dl=QVBoxLayout(dg); dd=QLabel(_('Если в задании сомневаешься (латышский, неоднозначный ответ), нажми «⚑ Сомневаюсь» после ответа. Список хранится только на этом компьютере; ты можешь скопировать его и показать знающему человеку.')); dd.setWordWrap(True); dl.addWidget(dd)
        self.doubt_label=QLabel(''); dl.addWidget(self.doubt_label); dr=QHBoxLayout(); self.doubt_copy=QPushButton(_('📋 Скопировать список')); self.doubt_copy.clicked.connect(self.copy_doubts); dr.addWidget(self.doubt_copy)
        self.doubt_clear=QPushButton(_('Очистить список')); self.doubt_clear.clicked.connect(self.clear_doubts); dr.addWidget(self.doubt_clear); dl.addLayout(dr); l.addWidget(dg); self.refresh_doubts()
        sb=QPushButton(_('ℹ Источники и лицензии')); sb.clicked.connect(self.show_sources); l.addWidget(sb)
        g=QGroupBox(_('Онлайн-источники')); gl=QVBoxLayout(g)
        for label,url in [('Tēzaurs','https://tezaurs.lv/'),('Latvian morphology API','https://morpho-api.tezaurs.lv/'),('Letonika — Valoda','https://www.letonika.lv/groups/default.aspx?g=5')]:
            b=QPushButton(label); b.clicked.connect(lambda _,u=url:open_url(u)); gl.addWidget(b)
        l.addWidget(g); l.addStretch(); return w

    def reset_stats(self):
        Yes,No=QMessageBox.StandardButton.Yes,QMessageBox.StandardButton.No
        if QMessageBox.question(self,_('Сбросить статистику'),_('Будут удалены все ответы, ошибки и карточки повторения (статистика, оценки, «Мой учитель»).\nСловарь, свои слова и настройки останутся.\nПеред сбросом программа сохранит резервную копию. Продолжить?'),Yes|No,No)!=Yes: return
        import datetime as _dt
        backup=Path(DB_PATH).parent/f'backup_before_reset_{_dt.datetime.now():%Y%m%d_%H%M%S}.json'
        try: self.db.export_all(str(backup))
        except Exception as ex: QMessageBox.warning(self,_('Сброс отменён'),_('Не удалось сохранить резервную копию, поэтому ничего не удалено.\n{err}').format(err=ex)); return
        self.db.reset_progress(); self.review_mode=False; self.current_ex=None; self.refresh_all()
        QMessageBox.information(self,_('Готово'),_('Статистика сброшена.\nРезервная копия: {path}\n(её можно вернуть кнопкой «Импорт прогресса JSON»)').format(path=backup))

    def save_settings(self): self.db.set_setting('ru_mode','1' if self.ru_checkbox.isChecked() else '0'); self.db.set_setting('l1_ru','1' if self.l1_check.isChecked() else '0'); i18n.set_l1(self.l1_check.isChecked()); self.refresh_topic_page(); self.db.set_setting('explain_ok','1' if self.explain_ok_check.isChecked() else '0'); self.db.set_setting('check_updates','1' if self.updates_check.isChecked() else '0'); QMessageBox.information(self,_('Готово'),_('Настройки сохранены локально.'))

    def export_all(self):
        p,_flt=QFileDialog.getSaveFileName(self,_('Экспорт'),'latviesu_trenins_backup.json','JSON (*.json)');
        if p:self.db.export_all(p); QMessageBox.information(self,_('Готово'),_('Резервная копия сохранена.'))
    def import_progress(self):
        p,_flt=QFileDialog.getOpenFileName(self,_('Импорт'),'', 'JSON (*.json)');
        if p:
            try:self.db.import_progress(p); QMessageBox.information(self,_('Готово'),_('История добавлена.')); self.refresh_all()
            except Exception as e:QMessageBox.warning(self,_('Ошибка импорта'),str(e))
    def import_csv(self):
        p,_flt=QFileDialog.getOpenFileName(self,_('Импорт слов CSV'),'', 'CSV (*.csv)');
        if p:
            try:self.db.import_words_csv(p); QMessageBox.information(self,_('Готово'),_('Слова импортированы.')); self.search_dictionary()
            except Exception as e:QMessageBox.warning(self,_('Ошибка импорта'),str(e))
    def create_sample_csv(self):
        p,_flt=QFileDialog.getSaveFileName(self,_('Пример CSV'),'words_sample.csv','CSV (*.csv)');
        if p:Path(p).write_text(i18n.L('lemma,ru,pos,gender,level,tags\nklients,клиент,lietvārds,vīriešu,A2,work\n','lemma,ru,pos,gender,level,tags\nklients,client,lietvārds,vīriešu,A2,work\n'),encoding='utf-8-sig'); QMessageBox.information(self,_('Готово'),_('CSV создан.'))
    def add_word_dialog(self):
        # Keep dependency-light: use a tiny custom dialog.
        from PySide6.QtWidgets import QDialog, QFormLayout, QDialogButtonBox
        d=QDialog(self); d.setWindowTitle(_('Добавить слово')); f=QFormLayout(d); le=QLineEdit(); ru=QLineEdit(); pos=QLineEdit('lietvārds'); g=QLineEdit(); f.addRow('Lemma',le); f.addRow(_('Русский'),ru); f.addRow('POS',pos); f.addRow(_('Род'),g); bb=QDialogButtonBox(QDialogButtonBox.Ok|QDialogButtonBox.Cancel); f.addRow(bb); bb.accepted.connect(d.accept); bb.rejected.connect(d.reject)
        if d.exec():self.db.add_word(le.text().strip(),ru.text().strip(),pos.text().strip(),g.text().strip()); self.search_dictionary()

    def switch_page(self,row):
        self.pages.setCurrentIndex(row)
        if row==0:self.refresh_home()
        elif row==3:self.refresh_review()
        elif row==6:self.refresh_mistakes()
        elif row==7:self.refresh_teacher()
        elif row==10:self.refresh_stats()
        elif row==11:
            self.load_prefs()

    def load_prefs(self):
        self.ru_checkbox.setChecked(self.db.setting('ru_mode','1')=='1'); self.l1_check.setChecked(i18n.l1()); self.explain_ok_check.setChecked(self.db.setting('explain_ok','1')=='1'); self.updates_check.setChecked(self.db.setting('check_updates','1')=='1')

    def refresh_all(self):
        self.refresh_home()
        if hasattr(self,'review_info'): self.refresh_review()
        if hasattr(self,'mistake_table'): self.refresh_mistakes()
        if hasattr(self,'stats_label'): self.refresh_stats()
        if hasattr(self,'teacher_summary'): self.refresh_teacher()
    def closeEvent(self,e):
        u=self.upd_worker
        if u is not None and u.isRunning(): u.requestInterruption(); u.wait(300) or u.terminate()
        w=self.worker
        if w is not None and w.isRunning():
            w.requestInterruption(); w.wait(1500)
            if w.isRunning(): w.terminate(); w.wait(500)       # завис сетевой запрос: закрываем окно, а не заставляем ждать
        try:self.db.conn.close()
        finally:e.accept()

def main():
    install_crash_logger()
    app=QApplication(sys.argv); app.setApplicationName('Latviešu treniņš')
    try: win=App()
    except Exception:
        text=traceback.format_exc(); log_error(text)
        QMessageBox.critical(None,_('Программа не смогла запуститься'),_('Текст ошибки (пришли его разработчику):\n\n{text}\nЖурнал: {log}\n\nДанные в {dir} не изменены.').format(text=text[-1800:],log=ERROR_LOG,dir=DB_PATH.parent))
        return 1
    win.show()
    if os.environ.get('QT_QPA_PLATFORM')!='offscreen': win.ask_first_language()
    return app.exec()

if __name__=='__main__': sys.exit(main())
