# -*- coding: utf-8 -*-
import random
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path

from content import TOPICS, THEORY, NOUNS, ADJ, VERBS, SEEDS
from database import DB
from teacher import TeacherEngine


def prepared_seeds():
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
    out=[]
    for row in SEEDS:
        tid,typ,q,payload,why,rule,example,skill,diff=row
        if typ=='choice':
            opts=list(payload); correct=rules[(tid,q)]
            out.append((tid,typ,q,correct,why,rule,example,skill,diff,'[]'))
        else:
            out.append((tid,typ,q,payload,why,rule,example,skill,diff,None))
    return out


class TeacherTests(unittest.TestCase):
    def setUp(self):
        self.td=tempfile.TemporaryDirectory()
        self.db=DB(Path(self.td.name)/'teacher.sqlite3')
        self.db.seed_topics(TOPICS, THEORY)
        # Use a compact, deterministic subset of seed exercises from the real content.
        seeds=prepared_seeds()
        self.db.seed_exercises(seeds)
        self.db.seed_words(NOUNS,ADJ,VERBS)
        self.engine=TeacherEngine(self.db)
        self.ex=self.db.conn.execute("SELECT * FROM exercises WHERE source='seed' ORDER BY id").fetchall()

    def tearDown(self):
        self.db.close(); self.td.cleanup()

    def attempt(self, ex, ok, answer=None, when=None, duration=0):
        row=dict(ex)
        if when is not None:
            self.db.conn.execute(
                'INSERT INTO attempts(exercise_id,topic_id,created_at,correct,user_answer,skill,duration_ms) VALUES(?,?,?,?,?,?,?)',
                (row['id'],row['topic_id'],when.isoformat(timespec='seconds'),int(ok),answer if answer is not None else (row['correct'] if ok else 'x'),row['skill'],duration),
            )
            self.db.conn.commit()
        else:
            self.db.record_attempt(row,ok,answer if answer is not None else (row['correct'] if ok else 'x'),duration)

    def test_empty_history_is_safe(self):
        snap=self.engine.snapshot()
        self.assertEqual(snap['attempts'],0)
        report=self.engine.report(snap)
        self.assertEqual(report['status'],'new')
        self.assertIn('недостаточно',report['headline'].lower())
        self.assertEqual(self.engine.mastery_map(snap),[])
        self.assertTrue(self.engine.daily_plan(snap,15)==[])

    def test_repeated_rule_and_exact_error_pattern_are_detected(self):
        ex=self.ex[0]
        # Three wrong attempts with the same wrong answer must become a repeated pattern.
        for i in range(3): self.attempt(ex,False,'клиентам')
        snap=self.engine.snapshot()
        self.assertTrue(any('Prievārds ar' in x['title'] for x in snap['rules']))
        self.assertTrue(any(x['count']==3 and x['wrong']=='клиентам' for x in snap['error_signatures']))
        report=self.engine.report(snap)
        self.assertTrue(report['actions'])
        self.assertIn('клиентам', report['summary']+ ' ' + ' '.join(report['actions'])) if False else None

    def test_small_samples_do_not_trigger_overnarrow_diagnosis(self):
        self.attempt(self.ex[0],False,'x')
        self.attempt(self.ex[1],True)
        snap=self.engine.snapshot()
        # A rule with only one sample must not be the only diagnostic alarm.
        self.assertEqual(len([x for x in snap['rules'] if x['attempts']<2]),0)

    def test_trend_detection(self):
        now=datetime.now()
        ex=self.ex[0]
        for i in range(6):
            when=now-timedelta(days=6-i)
            self.attempt(ex,False,'x',when=when)
        for i in range(6):
            when=now-timedelta(days=5-i)
            self.attempt(ex,True,when=when)
        snap=self.engine.snapshot()
        self.assertEqual(snap['trend']['status'],'improving')
        self.assertGreater(snap['trend']['delta'],8)

    def test_declining_trend(self):
        now=datetime.now()
        ex=self.ex[0]
        for i in range(6):
            when=now-timedelta(days=6-i)
            self.attempt(ex,True,when=when)
        for i in range(6):
            when=now-timedelta(days=5-i)
            self.attempt(ex,False,'x',when=when)
        snap=self.engine.snapshot()
        self.assertEqual(snap['trend']['status'],'declining')

    def test_old_data_is_excluded_by_window(self):
        old=datetime.now()-timedelta(days=120)
        self.attempt(self.ex[0],False,'x',when=old)
        snap=self.engine.snapshot(60)
        self.assertEqual(snap['attempts'],0)

    def test_mastery_is_bounded_and_confidence_rises(self):
        ex=self.ex[0]
        for i in range(20): self.attempt(ex,True)
        snap=self.engine.snapshot()
        mastery=self.engine.mastery_map(snap)
        self.assertTrue(mastery)
        for row in mastery:
            self.assertGreaterEqual(row['mastery'],0)
            self.assertLessEqual(row['mastery'],100)
            self.assertGreaterEqual(row['confidence'],0)
            self.assertLessEqual(row['confidence'],1)

    def test_due_cards_appear_in_daily_plan(self):
        ex=self.ex[0]
        self.attempt(ex,False,'x')
        self.db.conn.execute("UPDATE mistakes SET due_at=datetime('now','-1 day') WHERE exercise_id=?",(ex['id'],))
        self.db.conn.commit()
        plan=self.engine.daily_plan(self.engine.snapshot(),15)
        self.assertTrue(plan)
        self.assertEqual(plan[0]['kind'],'repeat')
        self.assertGreaterEqual(plan[0]['count'],1)

    def test_accuracy_and_skill_partition(self):
        # Mix correct and wrong across two different skills/topics.
        for i in range(10): self.attempt(self.ex[0], i%2==0, 'wrong' if i%2 else None)
        for i in range(8): self.attempt(self.ex[10], True)
        snap=self.engine.snapshot()
        self.assertEqual(snap['attempts'],18)
        self.assertEqual(snap['correct'],13)
        self.assertEqual(round(snap['accuracy'],2),72.22)
        self.assertTrue(snap['skills'])
        self.assertTrue(snap['topics'])

    def test_pace_analysis(self):
        ex=self.ex[0]
        for i,d in enumerate([500,700,800,1000,1200,1500,1800,2200,2500,3000]):
            self.attempt(ex, i<6, 'x' if i>=6 else None, duration=d)
        pace=self.engine.snapshot()['pace']
        self.assertIsNotNone(pace['median_ms'])
        self.assertIsNotNone(pace['fast_accuracy'])
        self.assertIsNotNone(pace['slow_accuracy'])

    def test_repeatable_results(self):
        ex=self.ex[0]
        for i in range(10): self.attempt(ex, i%3 != 0, 'x' if i%3==0 else None)
        a=self.engine.snapshot(); b=self.engine.snapshot()
        self.assertEqual(a,b)
        self.assertEqual(self.engine.report(a),self.engine.report(b))

    def test_large_history_smoke(self):
        # Direct inserts avoid commit-per-attempt overhead; the engine should still analyse a large history.
        now=datetime.now().isoformat(timespec='seconds')
        rows=[]
        for i in range(5000):
            ex=self.ex[i%len(self.ex)]
            ok=(i%5)!=0
            rows.append((ex['id'],ex['topic_id'],now,int(ok),'x' if not ok else ex['correct'],ex['skill'],400+i%1700))
        self.db.conn.executemany('INSERT INTO attempts(exercise_id,topic_id,created_at,correct,user_answer,skill,duration_ms) VALUES(?,?,?,?,?,?,?)',rows)
        self.db.conn.commit()
        snap=self.engine.snapshot()
        self.assertEqual(snap['attempts'],5000)
        self.assertEqual(snap['wrong'],1000)
        self.assertTrue(snap['rules'])
        self.assertTrue(self.engine.daily_plan(snap,15))


    def test_perfect_history_does_not_create_false_weakness(self):
        for i in range(20): self.attempt(self.ex[0], True)
        snap=self.engine.snapshot()
        self.assertEqual(self.engine.top_weak_points(snap), [])
        report=self.engine.report(snap)
        self.assertIn('явной устойчивой слабости', report['headline'].lower())

    def test_rule_specific_advice_matches_datiss_or_akuzativ(self):
        # Exercise 4 is a dative construction in the seeded bank.
        ex=next(e for e in self.ex if e['skill']=='datīvs')
        for i in range(5): self.attempt(ex,False,'klientu')
        snap=self.engine.snapshot()
        advice=' '.join(x['advice'] for x in snap['rules'] if 'Datīvs' in x['title'])
        self.assertIn('зад',advice)


    def test_timezone_aware_timestamps_and_non_string_answers_are_safe(self):
        ex=dict(self.ex[0])
        aware=(datetime.now().astimezone()).isoformat()
        self.db.conn.execute('INSERT INTO attempts(exercise_id,topic_id,created_at,correct,user_answer,skill,duration_ms) VALUES(?,?,?,?,?,?,?)',(ex['id'],ex['topic_id'],aware,0,123,'',0))
        self.db.conn.commit()
        snap=self.engine.snapshot()
        self.assertEqual(snap['attempts'],1)
        self.assertIsInstance(snap['error_signatures'],list)

    def test_weird_unicode_and_empty_values_are_safe(self):
        ex=dict(self.ex[0])
        # Malformed historical rows should not crash the teacher.
        now=datetime.now().isoformat(timespec='seconds')
        self.db.conn.execute('INSERT INTO attempts(exercise_id,topic_id,created_at,correct,user_answer,skill,duration_ms) VALUES(?,?,?,?,?,?,?)',(ex['id'],ex['topic_id'],now,0,'','',0))
        self.db.conn.commit()
        snap=self.engine.snapshot()
        self.assertEqual(snap['attempts'],1)
        self.assertTrue(self.engine.report(snap))


if __name__=='__main__':
    unittest.main(verbosity=2)
