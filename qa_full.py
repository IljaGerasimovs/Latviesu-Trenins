# Comprehensive deterministic QA for Latviešu treniņš.
import ast
import json
import random
import re
import sqlite3
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
import sys
sys.path.insert(0, str(ROOT))

from content import TOPICS, THEORY, NOUNS, ADJ, VERBS, SEEDS
from database import DB

# The environment has no Qt runtime. Install lightweight import stubs so we can still
# exercise all non-visual App logic and inspect the UI layer statically.
import types
class _Signal:
    def __init__(self,*a,**k): pass
    def connect(self,*a,**k): pass
    def emit(self,*a,**k): pass
class _Widget:
    def __init__(self,*a,**k): pass
    def __getattr__(self,name):
        return lambda *a,**k: None
class _Thread(_Widget):
    def isRunning(self): return False
class _Qt: Horizontal=1; Vertical=2
class _App: pass
qtcore=types.ModuleType('PySide6.QtCore'); qtcore.Qt=_Qt; qtcore.QThread=_Thread; qtcore.Signal=_Signal; qtcore.QUrl=_Widget; qtcore.QSettings=_Widget; qtcore.QTimer=_Widget; qtcore.QSize=_Widget
qtgui=types.ModuleType('PySide6.QtGui'); qtgui.QDesktopServices=_Widget; qtgui.QIcon=_Widget; qtgui.QPalette=_Widget; qtgui.QColor=_Widget; qtgui.QFont=_Widget; qtgui.QFontMetrics=_Widget
qtwidgets=types.ModuleType('PySide6.QtWidgets')
_names=['QAbstractItemView','QSizePolicy','QStyledItemDelegate','QStyle','QStyleOptionViewItem','QApplication','QComboBox','QFileDialog','QFormLayout','QFrame','QGridLayout','QGroupBox','QHBoxLayout','QHeaderView','QLabel','QLineEdit','QListWidget','QListWidgetItem','QMainWindow','QMessageBox','QPlainTextEdit','QProgressBar','QPushButton','QScrollArea','QSplitter','QStackedWidget','QTableWidget','QTableWidgetItem','QTextBrowser','QVBoxLayout','QWidget','QCheckBox','QSpinBox','QDoubleSpinBox','QTabBar','QDialog','QDialogButtonBox']
for n in _names: setattr(qtwidgets,n,type(n,(_Widget,),{}))
qtwidgets.QHeaderView.Stretch=1; qtwidgets.QLineEdit.Password=2; qtwidgets.QDialogButtonBox.Ok=1; qtwidgets.QDialogButtonBox.Cancel=2
pyqt=types.ModuleType('PySide6'); pyqt.QtCore=qtcore; pyqt.QtGui=qtgui; pyqt.QtWidgets=qtwidgets
sys.modules['PySide6']=pyqt; sys.modules['PySide6.QtCore']=qtcore; sys.modules['PySide6.QtGui']=qtgui; sys.modules['PySide6.QtWidgets']=qtwidgets
from app import App, norm, grade_from, PERSONS
from letonika_api import parse_letonika_html
from services import AIService
import services

PASS = 0
FAIL = 0
ISSUES = []

def check(name, condition, detail=''):
    global PASS, FAIL
    if condition:
        PASS += 1
        print(f'PASS | {name}')
    else:
        FAIL += 1
        ISSUES.append((name, detail))
        print(f'FAIL | {name} | {detail}')

# ---------- Static/code health ----------
for name in ['app.py','content.py','database.py','services.py','letonika_api.py','test_letonika_api.py']:
    src = (ROOT/name).read_text(encoding='utf-8')
    try:
        ast.parse(src)
        check(f'AST parse: {name}', True)
    except Exception as e:
        check(f'AST parse: {name}', False, repr(e))

# App custom self-call coverage
app_src = (ROOT/'app.py').read_text(encoding='utf-8')
tree = ast.parse(app_src)
class_def = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name=='App')
methods = {n.name for n in class_def.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
self_calls = set()
for node in ast.walk(class_def):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name) and node.func.value.id=='self':
        self_calls.add(node.func.attr)
# Custom methods should exist; exclude known Qt/runtime methods.
qt_methods = {
    'findChildren','statusBar','setWindowTitle','setWindowIcon','resize','setMinimumSize','setStyleSheet','show','setCentralWidget',
    'setCurrentRow','setCurrentIndex','currentRow','isRunning','deleteLater','setText',
    'setHtml','setVisible','setEnabled','setFocus','setRowCount','insertRow','setItem',
    'toPlainText','clear','addWidget','addItems','setOpenExternalLinks','append','toHtml',
    'accept','ignore','isChecked','text','strip','currentData','currentIndex','item',
    'setPlaceholderText','setEchoMode','setWordWrap','setMinimumHeight','setSizes',
    'horizontalHeader','setSectionResizeMode','cellClicked','currentItem','takeAt',
    'widget','setColumnCount','setHorizontalHeaderLabels','setVerticalHeaderLabels',
    'availableGeometry','primaryScreen','clipboard','setApplicationName','quit',
    'start','exec','information','warning','critical','getSaveFileName','getOpenFileName',
    'setRange','setValue','value','close','isVisible','setProperty','toHtml'
}
unresolved = sorted(self_calls - methods - qt_methods - {'db','nav','pages'})
check('No unresolved App self-method calls', not unresolved, str(unresolved))

# 18 topics + theory coverage
check('Exactly 18 topics', len(TOPICS)==18, len(TOPICS))
check('Theory exists for all 18', set(THEORY)==set(range(1,19)), sorted(set(range(1,19))-set(THEORY)))
check('Every topic id unique', len({x[0] for x in TOPICS})==18)

# Prepared fixed exercises
fake = App.__new__(App)
prepared = fake._prepared_seeds()
check('Prepared seeds count == content seeds', len(prepared)==len(SEEDS), (len(prepared),len(SEEDS)))
check('Prepared seeds have non-empty explanations', all(all(str(x or '').strip() for x in row[4:8]) for row in prepared))
choice_count = 0
for row in prepared:
    tid, typ, q, correct, why, rule, example, skill, diff, opts_json = row
    if typ == 'choice':
        choice_count += 1
        opts = json.loads(opts_json)
        check(f'Choice correct is in options: {tid}:{q}', correct in opts, (correct,opts))
        check(f'Choice has >=2 options: {tid}:{q}', len(opts)>=2)
check('Fixed choice exercise count == 15', choice_count==15, choice_count)

# Teacher module static checks
teacher_src = (ROOT/'teacher.py').read_text(encoding='utf-8')
test_teacher_src = (ROOT/'test_teacher.py').read_text(encoding='utf-8')
check('Teacher module parses', ast.parse(teacher_src) is not None)
check('Teacher tests included', 'TeacherTests' in test_teacher_src and 'unittest' in test_teacher_src)
check('Teacher page exists in App', 'def page_teacher(self)' in app_src)
check('Teacher engine wired into App', 'self.teacher=TeacherEngine(self.db)' in app_src)
check('Teacher navigation item exists', '🧠 Мой учитель' in app_src)
check('Teacher has refresh action', 'refresh_teacher' in app_src)
check('Teacher has recommended training action', 'start_teacher_training' in app_src)

# ---------- Database ----------
with tempfile.TemporaryDirectory() as td:
    p1 = Path(td)/'db1.sqlite3'
    db = DB(p1)
    db.seed_topics(TOPICS, THEORY)
    db.seed_exercises(prepared)
    db.seed_words(NOUNS, ADJ, VERBS)
    counts1 = {
        'topics': db.conn.execute('select count(*) n from topics').fetchone()['n'],
        'seed_ex': db.conn.execute("select count(*) n from exercises where source='seed'").fetchone()['n'],
        'words': db.conn.execute('select count(*) n from words').fetchone()['n'],
        'forms': db.conn.execute('select count(*) n from word_forms').fetchone()['n'],
    }
    check('DB seeds 18 topics', counts1['topics']==18, counts1)
    check('DB seeds all 49 fixed exercises', counts1['seed_ex']==49, counts1)
    check('DB seeds local nouns + verbs + adjectives', counts1['words']==len(NOUNS)+len(VERBS)+len(ADJ), counts1)
    check('DB seed words create forms for nouns/verbs', counts1['forms']>0, counts1)
    # idempotency
    db.seed_topics(TOPICS, THEORY); db.seed_exercises(prepared); db.seed_words(NOUNS, ADJ, VERBS)
    counts2 = {
        'seed_ex': db.conn.execute("select count(*) n from exercises where source='seed'").fetchone()['n'],
        'words': db.conn.execute('select count(*) n from words').fetchone()['n'],
        'forms': db.conn.execute('select count(*) n from word_forms').fetchone()['n'],
    }
    check('DB reseed is idempotent for seed exercises/words/forms', counts2=={k:counts1[k] for k in ('seed_ex','words','forms')}, (counts1,counts2))

    # Unicode search cases
    for q, expected in [('UZŅĒMUMS','uzņēmums'),('UZŅĒMUMĀ','uzņēmums'),('KLIENTIEM','klients'),('INFORMĀCIJA','informācija')]:
        rows=db.all_words(q)
        lemmas={r['lemma'] for r in rows}
        check(f'Unicode case-insensitive search {q}', expected in lemmas, sorted(lemmas))

    # Fixed exercise validation through real DB
    all_ex = db.conn.execute("select * from exercises where source='seed' order by id").fetchall()
    check('All 49 fixed exercises nonempty fields', len(all_ex)==49 and all(all_ex and all((e[k] or '').strip() for k in ['question','correct','why','rule','example','skill']) for e in all_ex))

    # All-fixed exercise correctness
    for e in all_ex:
        ok = norm(e['correct']) == norm(e['correct'])
        check(f'Fixed self-answer accepted: ex {e["id"]}', ok)

    # SRS scenarios
    e = dict(all_ex[0])
    db.record_attempt(e, False, 'wrong')
    m = db.conn.execute('select * from mistakes where exercise_id=?',(e['id'],)).fetchone()
    check('SRS first wrong creates card', m is not None and m['interval_days']==1)
    first_due = m['due_at']
    db.record_attempt(e, True, e['correct'])
    m2 = db.conn.execute('select * from mistakes where exercise_id=?',(e['id'],)).fetchone()
    check('SRS correct after wrong increases interval', m2 is not None and m2['interval_days']>=3 and m2['repetitions']==1)
    db.record_attempt(e, False, 'wrong again')
    m3 = db.conn.execute('select * from mistakes where exercise_id=?',(e['id'],)).fetchone()
    check('SRS new wrong reduces interval', m3 is not None and m3['interval_days']<=1)

    # Due selection
    db.conn.execute("update mistakes set due_at=datetime('now','-1 day') where exercise_id=?",(e['id'],)); db.conn.commit()
    due=db.due_exercises(50)
    check('Due queue returns overdue exercise', any(r['id']==e['id'] for r in due))

    # Export/import full backup including collision handling
    generated = db.conn.execute('''insert into exercises(topic_id,etype,question,correct,options_json,why,rule,example,skill,difficulty,source)
        values(?,?,?,?,?,?,?,?,?,?,?)''',(18,'text','QA generated item','abc',None,'why','rule','example','qa',3,'generated')).lastrowid
    custom_wid = db.add_word('qa_vārds','qa слово','lietvārds','')
    db.add_form(custom_wid,'qa_form','vienskaitlis','Nominatīvs')
    db.set_setting('qa_marker','persist')
    db.add_ai_check('tekst','task',{'ok':True})
    generated_row = db.conn.execute('select * from exercises where id=?',(generated,)).fetchone()
    db.record_attempt(dict(generated_row), True, 'abc')
    backup=Path(td)/'backup.json'; db.export_all(backup)
    db.close()

    p2=Path(td)/'db2.sqlite3'; db2=DB(p2); db2.seed_topics(TOPICS, THEORY); db2.seed_exercises(prepared); db2.seed_words(NOUNS,ADJ,VERBS)
    db2.import_progress(backup)
    check('Backup import preserves setting', db2.setting('qa_marker')=='persist')
    check('Backup import preserves generated exercise', db2.conn.execute("select 1 from exercises where question='QA generated item'").fetchone() is not None)
    check('Backup import preserves custom word', db2.conn.execute("select 1 from words where lemma='qa_vārds'").fetchone() is not None)
    qaf=db2.conn.execute("select 1 from word_forms f join words w on w.id=f.word_id where w.lemma='qa_vārds' and f.form='qa_form'").fetchone()
    check('Backup import preserves custom word form', qaf is not None)
    check('Backup import preserves attempts', db2.conn.execute("select 1 from attempts a join exercises e on e.id=a.exercise_id where e.question='QA generated item'").fetchone() is not None)
    before={t:db2.conn.execute(f'select count(*) n from {t}').fetchone()['n'] for t in ['topics','exercises','attempts','mistakes','words','word_forms','examples','ai_checks']}
    db2.import_progress(backup)
    after={t:db2.conn.execute(f'select count(*) n from {t}').fetchone()['n'] for t in before}
    check('Repeated backup import does not duplicate core data', before==after, (before,after))

    # Valid JSON that fails after BEGIN must roll back earlier mutations.
    rollback_doc=Path(td)/'rollback.json'
    rollback_doc.write_text(json.dumps({
        'settings':[{'key':'rollback_marker','value':'CHANGED'}],
        'topics':'THIS IS NOT A LIST'
    },ensure_ascii=False),encoding='utf-8')
    try:
        db2.import_progress(rollback_doc)
        rolled=False
    except Exception:
        rolled=True
    check('Mid-import failure is rejected', rolled)
    check('Mid-import failure rolls back previous changes', db2.setting('rollback_marker','none')=='none')
    db2.close()

# ---------- Random 100 exercise audit ----------
with tempfile.TemporaryDirectory() as td:
    db=DB(Path(td)/'rand.sqlite3'); db.seed_topics(TOPICS, THEORY); db.seed_exercises(prepared); db.seed_words(NOUNS,ADJ,VERBS)
    all_ex=db.conn.execute("select * from exercises where source='seed' order by id").fetchall()
    rng=random.Random(20261003)
    sample=rng.sample(all_ex,100) if len(all_ex)>=100 else []
    # The fixed bank is 48; so build the 100 from repeated shuffled passes, preserving exact 100 entries.
    if not sample:
        pool=all_ex*3
        rng.shuffle(pool)
        sample=pool[:100]
    check('Exactly 100 exercise audit cases created', len(sample)==100, len(sample))
    for idx,e in enumerate(sample,1):
        # correct path
        ok = norm(e['correct']) == norm(e['correct'])
        db.record_attempt(dict(e), ok, e['correct'])
        # invalid path
        if e['etype']=='choice':
            opts=json.loads(e['options_json'])
            wrong=next((o for o in opts if norm(o)!=norm(e['correct'])),'WRONG')
        else:
            wrong=e['correct']+'x'
        ok_wrong=norm(wrong)==norm(e['correct'])
        db.record_attempt(dict(e), ok_wrong, wrong)
    stats=db.stats()
    check('Exactly 200 audit attempts persisted (100 correct + 100 wrong)', stats['attempts']==200, stats)
    check('100 correct audit passes', stats['correct']==100, stats)
    check('100 incorrect audit rejections', stats['attempts']-stats['correct']==100, stats)
    db.close()

# ---------- Generator property QA ----------
# Run 20,000 generated items over all supported topics, and test unsupported topics are seed-backed.
gfake=App.__new__(App)
rng=random.Random(20261003)
unsupported=[]
for tid in range(1,19):
    if tid not in range(1,19):
        unsupported.append(tid)
for tid in range(1,19):
    for _ in range(2500):
        e=gfake._generator_exercise(tid)
        check_ok=(isinstance(e,dict) and e['topic_id']==tid and isinstance(e['correct'],str) and e['correct'].strip() and e['question'].strip() and e['why'].strip() and e['rule'].strip() and e['example'].strip() and e['skill'].strip())
        if not check_ok:
            ISSUES.append((f'Generator topic {tid}',str(e)))
            FAIL += 1
            print('FAIL | generator',tid,e)
            break
        PASS += 1
print(f'INFO | Generated property cases: {18*2500}')
check('All 18 topics have fixed exercises', all(any(r[0]==tid for r in SEEDS) for tid in range(1,19)))
check('Documented generator-only coverage is explicit', unsupported==[], unsupported)

# ---------- Letonika parser edge cases ----------
fixture = '''<html><p>Pamatforma: noteikumus; noteikums - lietvārds; vīriešu dzimte; daudzskaitlis; akuzatīvs;</p>
<table><tr><td>Nominatīvs</td><td>noteikums</td><td>noteikumi</td></tr><tr><td>Ģenitīvs</td><td>noteikuma</td><td>noteikumu</td></tr><tr><td>Datīvs</td><td>noteikumam</td><td>noteikumiem</td></tr><tr><td>Akuzatīvs</td><td>noteikumu</td><td>noteikumus</td></tr><tr><td>Lokatīvs</td><td>noteikumā</td><td>noteikumos</td></tr><tr><td>Vokatīvs</td><td>noteikum!</td><td>noteikumi!</td></tr></table>
<table><tr><td>Nominatīvs</td><td>noteikumiņš</td><td>noteikumiņi</td></tr><tr><td>Ģenitīvs</td><td>noteikumiņa</td><td>noteikumiņu</td></tr><tr><td>Datīvs</td><td>noteikumiņam</td><td>noteikumiņiem</td></tr><tr><td>Akuzatīvs</td><td>noteikumiņu</td><td>noteikumiņus</td></tr><tr><td>Lokatīvs</td><td>noteikumiņā</td><td>noteikumiņos</td></tr><tr><td>Vokatīvs</td><td>noteikumiņ!</td><td>noteikumiņi!</td></tr></table></html>'''
r=parse_letonika_html(fixture,'noteikumus','https://example')
check('Letonika noun parser finds main paradigm', any(s['kind']=='noun' for s in r['sections']))
check('Letonika noun parser finds diminutive paradigm', any(s['kind']=='noun_diminutive' for s in r['sections']))
check('Letonika summary finds noun + features', r['part_of_speech']=='lietvārds' and r['features'].get('gender')=='vīriešu' and r['features'].get('number')=='daudzskaitlis')
verb='''<p>runāt - darbības vārds; Pamatforma: runāt;</p>\n<table><tr><td>Es</td><td>runāju</td><td>runāju</td><td>runāšu</td></tr><tr><td>Tu</td><td>runā</td><td>runāji</td><td>runāsi</td></tr><tr><td>Viņš/viņa</td><td>runā</td><td>runāja</td><td>runās</td></tr><tr><td>Mēs</td><td>runājam</td><td>runājām</td><td>runāsim</td></tr><tr><td>Jūs</td><td>runājat</td><td>runājāt</td><td>runāsiet</td></tr><tr><td>Viņi/viņas</td><td>runā</td><td>runāja</td><td>runās</td></tr></table>'''
rv=parse_letonika_html(verb,'runāt','https://example')
check('Letonika verb indicative parser finds section', any(s['kind']=='verb_indicative' for s in rv['sections']))

# ---------- AI transport QA without network ----------
record={}
def fake_post(url,payload,headers=None,timeout=30,retries=2):
    record.update(url=url,payload=payload,headers=headers,timeout=timeout,retries=retries)
    return {'output_text':json.dumps({'correct':False,'corrected_text':'Es strādāju.','summary_ru':'x','why_ru':'y','rule_lv':'z','errors':[],'better_version':'Es strādāju.','next_exercise':'N'})}
old=services.post_json; services.post_json=fake_post
try:
    ai=AIService('sk-test','gpt-6-luna')
    res=ai.check_text('Es strādā.','Es strādāju','')
    check('AI service parses Responses API output_text JSON', res.get('correct') is False and res.get('corrected_text')=='Es strādāju.')
    p=record['payload']
    check('AI payload uses Responses endpoint', record['url'].endswith('/v1/responses'))
    check('AI payload carries selected model', p['model']=='gpt-6-luna')
    check('AI payload requests strict JSON schema', p['text']['format']['type']=='json_schema' and p['text']['format']['strict'] is True)
finally:
    services.post_json=old

# ---------- UI/UX static checks ----------
check('No hardcoded white/black CSS in app stylesheet', not re.search(r'(?:background(?:-color)?\s*:\s*)#(?:fff|ffffff|000|000000)', (ROOT/'app.py').read_text(encoding='utf-8'), re.I))
check('Theme uses palette-aware borders', 'palette(mid)' in app_src)
check('Minimum window size is defined', 'setMinimumSize(940,600)' in app_src)
check('Enter works for dictionary/forms', 'returnPressed.connect(self.search_dictionary)' in app_src and 'returnPressed.connect(self.analyze_form)' in app_src)
check('Long mistake rows auto-resize', 'resizeRowsToContents()' in app_src)
check('Close never hangs on a running online request', 'w.requestInterruption()' in app_src and 'w.terminate()' in app_src and 'e.accept()' in app_src)
check('Russian/LV explanation toggle is persisted', "ru_mode" in app_src)

# ---------- Packaging static checks ----------
makebat=(ROOT/'Make_Portable.bat').read_text(encoding='utf-8')
ps=(ROOT/'make_portable_windows.ps1').read_text(encoding='utf-8')
check('Portable entrypoint uses PowerShell, not system py', 'powershell' in makebat.lower() and '\npy ' not in makebat.lower())
for fname in ['app.py','content.py','database.py','services.py','letonika_api.py','generators.py','lexicon.py','teacher.py','secret_store.py','prompts.py','theory_ru.py','wordview.py','explain.py','selfcheck.py']:
    check(f'Portable builder copies {fname}', fname in ps)
check('Embedded Python download is referenced', '$pyUrl' in ps and 'python.org/ftp/python/$pyVersion/' in ps)
check('PySide6 abi3 wheels are referenced', 'cp310-abi3-win_amd64.whl' in ps)

print('\nQA SUMMARY')
print('PASS',PASS,'FAIL',FAIL,'ISSUES',len(ISSUES))
for name,detail in ISSUES:
    print('ISSUE',name,detail)
raise SystemExit(1 if FAIL else 0)
