# -*- coding: utf-8 -*-
import csv
import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path

SCHEMA = '''
CREATE TABLE IF NOT EXISTS topics(
    id INTEGER PRIMARY KEY,
    name TEXT,
    stage TEXT,
    description TEXT,
    theory_json TEXT
);
CREATE TABLE IF NOT EXISTS exercises(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id INTEGER NOT NULL,
    etype TEXT NOT NULL,
    question TEXT NOT NULL,
    correct TEXT NOT NULL,
    options_json TEXT,
    why TEXT,
    rule TEXT,
    example TEXT,
    skill TEXT,
    difficulty INTEGER DEFAULT 1,
    source TEXT DEFAULT 'seed'
);
CREATE TABLE IF NOT EXISTS attempts(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exercise_id INTEGER,
    topic_id INTEGER,
    created_at TEXT NOT NULL,
    correct INTEGER NOT NULL,
    user_answer TEXT,
    skill TEXT,
    duration_ms INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS mistakes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exercise_id INTEGER NOT NULL,
    topic_id INTEGER NOT NULL,
    last_wrong TEXT NOT NULL,
    due_at TEXT NOT NULL,
    interval_days REAL NOT NULL DEFAULT 1,
    repetitions INTEGER NOT NULL DEFAULT 0,
    user_answer TEXT,
    ease REAL NOT NULL DEFAULT 2.5
);
CREATE TABLE IF NOT EXISTS words(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lemma TEXT UNIQUE,
    ru TEXT,
    pos TEXT,
    gender TEXT,
    level TEXT,
    tags TEXT,
    source TEXT
);
CREATE TABLE IF NOT EXISTS word_forms(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id INTEGER,
    form TEXT,
    number TEXT,
    case_name TEXT,
    tense TEXT,
    person TEXT,
    mood TEXT,
    tag TEXT
);
CREATE TABLE IF NOT EXISTS examples(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    word_id INTEGER,
    lv TEXT,
    ru TEXT,
    source TEXT
);
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT);
CREATE TABLE IF NOT EXISTS ai_checks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT,
    text TEXT,
    task TEXT,
    result_json TEXT
);
CREATE TABLE IF NOT EXISTS doubts(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT,
    topic_id INTEGER,
    question TEXT,
    correct TEXT,
    answer TEXT,
    note TEXT
);
CREATE TABLE IF NOT EXISTS user_words(
    word_id INTEGER PRIMARY KEY,
    status TEXT,
    added_at TEXT
);
'''


class DB:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.create_function(
            'unicode_casefold', 1, lambda value: (value or '').casefold()
        )
        self.conn.executescript(SCHEMA)
        self.conn.commit()

    def close(self):
        self.conn.close()

    def setting(self, key, default=''):
        row = self.conn.execute(
            'SELECT value FROM settings WHERE key=?', (key,)
        ).fetchone()
        return row['value'] if row else default

    def set_setting(self, key, value):
        self.conn.execute(
            'INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)',
            (key, value),
        )
        self.conn.commit()

    def seed_topics(self, topics, theory):
        for tid, name, stage, desc in topics:
            theory_data = theory.get(tid, {})
            self.conn.execute(
                '''INSERT INTO topics(id,name,stage,description,theory_json)
                   VALUES(?,?,?,?,?)
                   ON CONFLICT(id) DO UPDATE SET
                     name=excluded.name,
                     stage=excluded.stage,
                     description=excluded.description,
                     theory_json=excluded.theory_json''',
                (
                    tid,
                    name,
                    stage,
                    desc,
                    json.dumps(theory_data, ensure_ascii=False),
                ),
            )
        self.conn.commit()

    def seed_exercises(self, seeds):
        for row in seeds:
            tid, etype, question, correct, why, rule, example, skill, diff, options_json = row
            existing = self.conn.execute(
                '''SELECT id FROM exercises
                   WHERE topic_id=? AND question=? AND source='seed'
                   LIMIT 1''',
                (tid, question),
            ).fetchone()
            if existing:
                self.conn.execute(
                    '''UPDATE exercises
                       SET etype=?, correct=?, options_json=?, why=?, rule=?,
                           example=?, skill=?, difficulty=?
                       WHERE id=?''',
                    (
                        etype,
                        correct,
                        options_json,
                        why,
                        rule,
                        example,
                        skill,
                        diff,
                        existing['id'],
                    ),
                )
            else:
                self.conn.execute(
                    '''INSERT INTO exercises(
                           topic_id,etype,question,correct,options_json,why,rule,
                           example,skill,difficulty,source
                       ) VALUES(?,?,?,?,?,?,?,?,?,?,?)''',
                    (
                        tid,
                        etype,
                        question,
                        correct,
                        options_json,
                        why,
                        rule,
                        example,
                        skill,
                        diff,
                        'seed',
                    ),
                )
        # Retire seed rows that no longer exist (fixed/renamed questions) and, once,
        # generated rows saved by older buggy generators, so old errors stop returning.
        keep = {(r[0], r[2]) for r in seeds}
        stale = [r['id'] for r in self.conn.execute("SELECT id, topic_id, question FROM exercises WHERE source='seed'").fetchall()
                 if (r['topic_id'], r['question']) not in keep]
        if self.setting('cleanup_v24', '') != '1':
            stale += [r['id'] for r in self.conn.execute("SELECT id FROM exercises WHERE source='generated' AND topic_id IN (3,6,9,10,11,12,13)").fetchall()]
            self.conn.execute("INSERT OR REPLACE INTO settings(key,value) VALUES('cleanup_v24','1')")
        for i in stale:
            self.conn.execute('DELETE FROM mistakes WHERE exercise_id=?', (i,))
            self.conn.execute('DELETE FROM exercises WHERE id=?', (i,))
        self.conn.commit()

    def add_word(
        self,
        lemma,
        ru='',
        pos='',
        gender='',
        level='A2-B1',
        tags='',
        source='local',
    ):
        lemma = (lemma or '').strip()
        if not lemma:
            raise ValueError('lemma cannot be empty')
        self.conn.execute(
            '''INSERT OR IGNORE INTO words(lemma,ru,pos,gender,level,tags,source)
               VALUES(?,?,?,?,?,?,?)''',
            (lemma, ru, pos, gender, level, tags, source),
        )
        self.conn.commit()
        return self.conn.execute(
            'SELECT id FROM words WHERE lemma=?', (lemma,)
        ).fetchone()['id']

    def add_form(
        self,
        word_id,
        form,
        number='',
        case_name='',
        tense='',
        person='',
        mood='',
        tag='',
    ):
        self.conn.execute(
            '''INSERT INTO word_forms(
                   word_id,form,number,case_name,tense,person,mood,tag
               ) VALUES(?,?,?,?,?,?,?,?)''',
            (word_id, form, number, case_name, tense, person, mood, tag),
        )

    def add_example(self, word_id, lv, ru='', source='local'):
        self.conn.execute(
            'INSERT INTO examples(word_id,lv,ru,source) VALUES(?,?,?,?)',
            (word_id, lv, ru, source),
        )

    def reset_progress(self):
        """Delete statistics only: answers, mistakes/review cards, old AI checks and generated exercises.
        Kept: dictionary, user words, settings (theme etc.), curated exercises."""
        for sql in ('DELETE FROM attempts', 'DELETE FROM mistakes', 'DELETE FROM ai_checks', "DELETE FROM exercises WHERE source<>'seed'"):
            self.conn.execute(sql)
        self.conn.commit()

    def get_secret(self, key, default=''):
        import secret_store
        raw = self.setting(key, None)
        if raw is None or raw == '': return default
        val = secret_store.unprotect(raw)
        if val and not secret_store.is_protected(raw) and secret_store.available():
            try: self.set_secret(key, val)      # migrate an old plaintext key to DPAPI on first read
            except secret_store.SecretStoreError: pass      # keep working with the old value; saving a key in Settings reports the error
        return val or default

    def set_secret(self, key, value):
        import secret_store
        self.set_setting(key, secret_store.protect(value or ''))

    def seed_words(self, nouns, adjs, verbs):
        if self.setting('voc_fix_v241', '') != '1':     # re-seed vocative forms after the 2.4.1 correction
            self.conn.execute("DELETE FROM word_forms WHERE case_name='Vokatīvs'")
            self.set_setting('voc_fix_v241', '1')
        cases = [
            'Nominatīvs',
            'Ģenitīvs',
            'Datīvs',
            'Akuzatīvs',
            'Lokatīvs',
            'Vokatīvs',
        ]
        for lemma, (ru, gender, sg, pl) in nouns.items():
            wid = self.add_word(lemma, ru, 'lietvārds', gender)
            existing = {
                (r['form'], r['number'], r['case_name'])
                for r in self.forms_for(wid)
            }
            for i, case_name in enumerate(cases):
                for form, number in (
                    (sg[i], 'vienskaitlis'),
                    (pl[i], 'daudzskaitlis'),
                ):
                    key = (form, number, case_name)
                    if key not in existing:
                        self.add_form(wid, form, number, case_name)

        for lemma, data in adjs.items():
            self.add_word(lemma, data['ru'], 'īpašības vārds', '')

        for lemma, data in verbs.items():
            wid = self.add_word(lemma, data['ru'], 'darbības vārds', '')
            persons = ['1', '2', '3', '1', '2', '3']
            nums = ['vienskaitlis'] * 3 + ['daudzskaitlis'] * 3
            existing = {
                (r['form'], r['number'], r['tense'], r['person'])
                for r in self.forms_for(wid)
            }
            for tense, key in (
                ('Tagadne', 'present'),
                ('Pagātne', 'past'),
                ('Nākotne', 'future'),
            ):
                for i, form in enumerate(data[key]):
                    k = (form, nums[i], tense, persons[i])
                    if k not in existing:
                        self.add_form(
                            wid,
                            form,
                            nums[i],
                            '',
                            tense,
                            persons[i],
                        )
        self.conn.commit()

    def all_words(self, q=''):
        q = (q or '').strip()
        if q:
            like = '%' + q.casefold() + '%'
            return self.conn.execute(
                '''SELECT DISTINCT w.*
                   FROM words w
                   LEFT JOIN word_forms f ON f.word_id=w.id
                   WHERE unicode_casefold(w.lemma) LIKE ?
                      OR unicode_casefold(w.ru) LIKE ?
                      OR unicode_casefold(f.form) LIKE ?
                   ORDER BY w.lemma''',
                (like, like, like),
            ).fetchall()
        return self.conn.execute(
            'SELECT * FROM words ORDER BY lemma'
        ).fetchall()

    def forms_for(self, word_id):
        return self.conn.execute(
            'SELECT * FROM word_forms WHERE word_id=? ORDER BY id',
            (word_id,),
        ).fetchall()

    def examples_for(self, word_id):
        return self.conn.execute(
            'SELECT * FROM examples WHERE word_id=? ORDER BY id',
            (word_id,),
        ).fetchall()

    # Tasks the learner marked as doubtful. Stored ONLY on this computer; nothing is sent anywhere.
    def add_doubt(self, topic_id, question, correct, answer='', note=''):
        row = self.conn.execute('SELECT id FROM doubts WHERE topic_id=? AND question=? AND correct=?', (topic_id, question, correct)).fetchone()
        if row: return False
        self.conn.execute('INSERT INTO doubts(created_at,topic_id,question,correct,answer,note) VALUES(?,?,?,?,?,?)',
                          (datetime.now().isoformat(timespec='seconds'), topic_id, question, correct, answer, note)); self.conn.commit(); return True

    def list_doubts(self):
        return [dict(r) for r in self.conn.execute('SELECT * FROM doubts ORDER BY id').fetchall()]

    def clear_doubts(self):
        self.conn.execute('DELETE FROM doubts'); self.conn.commit()

    def record_attempt(self, exercise, ok, answer, duration_ms=0):
        now = datetime.now().isoformat(timespec='seconds')
        self.conn.execute(
            '''INSERT INTO attempts(
                   exercise_id,topic_id,created_at,correct,user_answer,skill,duration_ms
               ) VALUES(?,?,?,?,?,?,?)''',
            (
                exercise['id'],
                exercise['topic_id'],
                now,
                int(ok),
                answer,
                exercise['skill'],
                duration_ms,
            ),
        )
        mistake = self.conn.execute(
            'SELECT * FROM mistakes WHERE exercise_id=? ORDER BY id DESC LIMIT 1',
            (exercise['id'],),
        ).fetchone()

        if ok:
            if mistake:
                reps = mistake['repetitions'] + 1
                interval = self.next_interval(
                    mistake['interval_days'], mistake['ease'], True
                )
                ease = min(3.0, mistake['ease'] + 0.1)
                due = datetime.now() + timedelta(days=interval)
                self.conn.execute(
                    '''UPDATE mistakes SET due_at=?,interval_days=?,repetitions=?,ease=?
                       WHERE id=?''',
                    (
                        due.isoformat(timespec='seconds'),
                        interval,
                        reps,
                        ease,
                        mistake['id'],
                    ),
                )
        else:
            if mistake:
                interval = max(
                    0.25,
                    self.next_interval(
                        mistake['interval_days'], mistake['ease'], False
                    ),
                )
                ease = max(1.3, mistake['ease'] - 0.15)
                reps = mistake['repetitions'] + 1
                due = datetime.now() + timedelta(days=interval)
                self.conn.execute(
                    '''UPDATE mistakes
                       SET last_wrong=?,due_at=?,interval_days=?,repetitions=?,
                           user_answer=?,ease=? WHERE id=?''',
                    (
                        now,
                        due.isoformat(timespec='seconds'),
                        interval,
                        reps,
                        answer,
                        ease,
                        mistake['id'],
                    ),
                )
            else:
                due = datetime.now() + timedelta(days=1)
                self.conn.execute(
                    '''INSERT INTO mistakes(
                           exercise_id,topic_id,last_wrong,due_at,interval_days,
                           repetitions,user_answer,ease
                       ) VALUES(?,?,?,?,?,?,?,?)''',
                    (
                        exercise['id'],
                        exercise['topic_id'],
                        now,
                        due.isoformat(timespec='seconds'),
                        1,
                        0,
                        answer,
                        2.5,
                    ),
                )
        self.conn.commit()

    @staticmethod
    def next_interval(prev, ease, ok):
        if not ok:
            return 1
        if prev <= 1:
            return 3
        return min(60, round(prev * max(1.3, ease)))

    def due_exercises(self, limit=20):
        return self.conn.execute(
            '''SELECT e.*,m.due_at,m.interval_days
               FROM mistakes m
               JOIN exercises e ON e.id=m.exercise_id
               WHERE datetime(m.due_at)<=datetime('now')
               ORDER BY datetime(m.due_at)
               LIMIT ?''',
            (limit,),
        ).fetchall()

    def stats(self):
        attempts = self.conn.execute(
            'SELECT COUNT(*) n, COALESCE(SUM(correct),0) c FROM attempts'
        ).fetchone()
        mistakes = self.conn.execute(
            'SELECT COUNT(*) n FROM mistakes'
        ).fetchone()
        due = self.conn.execute(
            "SELECT COUNT(*) n FROM mistakes WHERE datetime(due_at)<=datetime('now')"
        ).fetchone()
        return {
            'attempts': attempts['n'],
            'correct': attempts['c'],
            'mistakes': mistakes['n'],
            'due': due['n'],
            'accuracy': (
                attempts['c'] / attempts['n'] * 100
                if attempts['n']
                else 0
            ),
        }

    def topic_stats(self):
        return self.conn.execute(
            '''SELECT t.id,t.name,t.stage,
                      COALESCE(COUNT(a.id),0) attempts,
                      COALESCE(SUM(a.correct),0) correct
               FROM topics t
               LEFT JOIN attempts a ON a.topic_id=t.id
               GROUP BY t.id
               ORDER BY t.id'''
        ).fetchall()

    def skill_stats(self):
        return self.conn.execute(
            '''SELECT skill,COUNT(*) n,SUM(correct) c
               FROM attempts
               GROUP BY skill
               ORDER BY n DESC'''
        ).fetchall()

    def mistakes(self):
        return self.conn.execute(
            '''SELECT m.*,e.question,e.correct,e.why,e.rule,e.example,t.name topic
               FROM mistakes m
               JOIN exercises e ON e.id=m.exercise_id
               JOIN topics t ON t.id=m.topic_id
               ORDER BY datetime(m.due_at)'''
        ).fetchall()

    def recent(self, limit=30):
        return self.conn.execute(
            'SELECT * FROM attempts ORDER BY id DESC LIMIT ?',
            (limit,),
        ).fetchall()

    def add_ai_check(self, text, task, result):
        self.conn.execute(
            'INSERT INTO ai_checks(created_at,text,task,result_json) VALUES(?,?,?,?)',
            (
                datetime.now().isoformat(timespec='seconds'),
                text,
                task,
                json.dumps(result, ensure_ascii=False),
            ),
        )
        self.conn.commit()

    def export_all(self, path):
        data = {}
        for table in [
            'settings',
            'topics',
            'exercises',
            'attempts',
            'mistakes',
            'words',
            'word_forms',
            'examples',
            'ai_checks',
            'user_words',
        ]:
            data[table] = [
                dict(row)
                for row in self.conn.execute(f'SELECT * FROM {table}')
            ]
        # The OpenAI API key is a secret: never write it into a backup file.
        data['settings'] = [r for r in data.get('settings', []) if r.get('key') != 'openai_api_key']
        Path(path).write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding='utf-8',
        )

    def import_progress(self, path):
        data = json.loads(Path(path).read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise ValueError('Backup must contain a JSON object')

        self.conn.execute('BEGIN')
        try:
            for row in data.get('settings', []):
                if row.get('key') == 'openai_api_key':
                    continue
                self.conn.execute(
                    'INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)',
                    (row.get('key', ''), row.get('value', '')),
                )

            for row in data.get('topics', []):
                tid = row.get('id')
                if tid is None:
                    continue
                self.conn.execute(
                    '''INSERT INTO topics(id,name,stage,description,theory_json)
                       VALUES(?,?,?,?,?)
                       ON CONFLICT(id) DO UPDATE SET
                         name=excluded.name,
                         stage=excluded.stage,
                         description=excluded.description,
                         theory_json=excluded.theory_json''',
                    (
                        tid,
                        row.get('name', ''),
                        row.get('stage', ''),
                        row.get('description', ''),
                        row.get('theory_json', '{}'),
                    ),
                )

            exercise_map = {}
            for row in data.get('exercises', []):
                old_id = row.get('id')
                if old_id is None:
                    continue
                found = self.conn.execute(
                    '''SELECT id FROM exercises
                       WHERE topic_id=? AND question=? AND correct=?
                       LIMIT 1''',
                    (
                        row.get('topic_id'),
                        row.get('question', ''),
                        row.get('correct', ''),
                    ),
                ).fetchone()
                if found:
                    exercise_map[old_id] = found['id']
                    continue

                cur = self.conn.execute(
                    '''INSERT INTO exercises(
                           topic_id,etype,question,correct,options_json,why,rule,
                           example,skill,difficulty,source
                       ) VALUES(?,?,?,?,?,?,?,?,?,?,?)''',
                    (
                        row.get('topic_id'),
                        row.get('etype', 'text'),
                        row.get('question', ''),
                        row.get('correct', ''),
                        row.get('options_json'),
                        row.get('why', ''),
                        row.get('rule', ''),
                        row.get('example', ''),
                        row.get('skill', ''),
                        row.get('difficulty', 1),
                        row.get('source', 'import'),
                    ),
                )
                exercise_map[old_id] = cur.lastrowid

            word_map = {}
            for row in data.get('words', []):
                old_id = row.get('id')
                lemma = (row.get('lemma') or '').strip()
                if not lemma or old_id is None:
                    continue
                existing = self.conn.execute(
                    'SELECT id FROM words WHERE lemma=?', (lemma,)
                ).fetchone()
                if existing:
                    word_map[old_id] = existing['id']
                else:
                    cur = self.conn.execute(
                        '''INSERT INTO words(
                               lemma,ru,pos,gender,level,tags,source
                           ) VALUES(?,?,?,?,?,?,?)''',
                        (
                            lemma,
                            row.get('ru', ''),
                            row.get('pos', ''),
                            row.get('gender', ''),
                            row.get('level', 'A2-B1'),
                            row.get('tags', ''),
                            row.get('source', 'import'),
                        ),
                    )
                    word_map[old_id] = cur.lastrowid

            for row in data.get('word_forms', []):
                wid = word_map.get(row.get('word_id'))
                form = row.get('form', '')
                if not wid or not form:
                    continue
                values = (
                    wid,
                    form,
                    row.get('number', ''),
                    row.get('case_name', ''),
                    row.get('tense', ''),
                    row.get('person', ''),
                    row.get('mood', ''),
                    row.get('tag', ''),
                )
                exists = self.conn.execute(
                    '''SELECT 1 FROM word_forms
                       WHERE word_id=? AND form=? AND number=? AND case_name=?
                         AND tense=? AND person=? AND mood=? AND tag=? LIMIT 1''',
                    values,
                ).fetchone()
                if not exists:
                    self.conn.execute(
                        '''INSERT INTO word_forms(
                               word_id,form,number,case_name,tense,person,mood,tag
                           ) VALUES(?,?,?,?,?,?,?,?)''',
                        values,
                    )

            for row in data.get('examples', []):
                wid = word_map.get(row.get('word_id'))
                lv = row.get('lv', '')
                if not wid or not lv:
                    continue
                exists = self.conn.execute(
                    'SELECT 1 FROM examples WHERE word_id=? AND lv=? LIMIT 1',
                    (wid, lv),
                ).fetchone()
                if not exists:
                    self.conn.execute(
                        'INSERT INTO examples(word_id,lv,ru,source) VALUES(?,?,?,?)',
                        (
                            wid,
                            lv,
                            row.get('ru', ''),
                            row.get('source', 'import'),
                        ),
                    )

            for row in data.get('attempts', []):
                eid = exercise_map.get(row.get('exercise_id'))
                if eid is None:
                    continue
                existing = self.conn.execute(
                    '''SELECT 1 FROM attempts
                       WHERE exercise_id=? AND created_at=?
                         AND user_answer=? AND correct=? LIMIT 1''',
                    (
                        eid,
                        row.get('created_at'),
                        row.get('user_answer'),
                        row.get('correct'),
                    ),
                ).fetchone()
                if not existing:
                    self.conn.execute(
                        '''INSERT INTO attempts(
                               exercise_id,topic_id,created_at,correct,user_answer,
                               skill,duration_ms
                           ) VALUES(?,?,?,?,?,?,?)''',
                        (
                            eid,
                            row.get('topic_id'),
                            row.get('created_at'),
                            row.get('correct'),
                            row.get('user_answer'),
                            row.get('skill'),
                            row.get('duration_ms', 0),
                        ),
                    )

            for row in data.get('mistakes', []):
                eid = exercise_map.get(row.get('exercise_id'))
                if eid is None:
                    continue
                existing = self.conn.execute(
                    'SELECT 1 FROM mistakes WHERE exercise_id=? LIMIT 1',
                    (eid,),
                ).fetchone()
                if not existing:
                    self.conn.execute(
                        '''INSERT INTO mistakes(
                               exercise_id,topic_id,last_wrong,due_at,interval_days,
                               repetitions,user_answer,ease
                           ) VALUES(?,?,?,?,?,?,?,?)''',
                        (
                            eid,
                            row.get('topic_id'),
                            row.get('last_wrong'),
                            row.get('due_at'),
                            row.get('interval_days', 1),
                            row.get('repetitions', 0),
                            row.get('user_answer'),
                            row.get('ease', 2.5),
                        ),
                    )

            for row in data.get('ai_checks', []):
                ai_values=(
                    row.get('created_at'),
                    row.get('text', ''),
                    row.get('task', ''),
                    row.get('result_json', '{}'),
                )
                exists=self.conn.execute(
                    '''SELECT 1 FROM ai_checks
                       WHERE created_at=? AND text=? AND task=? AND result_json=?
                       LIMIT 1''',
                    ai_values,
                ).fetchone()
                if not exists:
                    self.conn.execute(
                        'INSERT INTO ai_checks(created_at,text,task,result_json) VALUES(?,?,?,?)',
                        ai_values,
                    )

            for row in data.get('user_words', []):
                wid = word_map.get(row.get('word_id'))
                if wid is not None:
                    self.conn.execute(
                        'INSERT OR REPLACE INTO user_words(word_id,status,added_at) VALUES(?,?,?)',
                        (
                            wid,
                            row.get('status', 'active'),
                            row.get('added_at'),
                        ),
                    )
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def import_words_csv(self, path):
        imported = 0
        with open(path, 'r', encoding='utf-8-sig', newline='') as handle:
            for row in csv.DictReader(handle):
                lemma = (row.get('lemma') or '').strip()
                if not lemma:
                    continue
                self.add_word(
                    lemma,
                    row.get('ru', ''),
                    row.get('pos', ''),
                    row.get('gender', ''),
                    row.get('level', 'A2-B1'),
                    row.get('tags', ''),
                    'csv',
                )
                imported += 1
        self.conn.commit()
        return imported
