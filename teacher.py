# -*- coding: utf-8 -*-
"""Offline pedagogical analysis for Latviešu treniņš.

The teacher module never sends learning history to the network. It analyses the local
SQLite history and turns repeated errors into interpretable patterns and a small daily
plan. AI can be layered on top later, but is not required for diagnosis.
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
import math
import re
import i18n
from i18n import L


@dataclass(frozen=True)
class Pattern:
    key: str
    title: str
    attempts: int
    errors: int
    accuracy: float
    evidence: str
    advice: str
    priority: float


class TeacherEngine:
    WINDOW_DAYS = 60
    MIN_RULE_ATTEMPTS = 2
    MIN_TOPIC_ATTEMPTS = 2
    MIN_SKILL_ATTEMPTS = 2

    RULE_ALIASES = {
        'locījums': 'Locījumi',
        'saskaņa': 'Saskaņa',
        'prievārdi': 'Prievārdi + locījumi',
        'persona + tagadne': 'Personas un konjugācija',
        'konjugācija': 'Konjugācija',
        'laiks': 'Laiki',
        'noliegums': 'Noliegums',
        'vajag + infinitīvs': 'Vajag + infinitīvs',
        'jā- + 3. personas forma': 'Jā- konstrukcija',
        'varēt + nosacījuma izteiksmē: varētu': 'Varētu / nosacījuma izteiksme',
        'vajadzēt + -u nosacījuma forma': 'Vajadzētu / nosacījuma izteiksme',
        'gribēt → gribētu': 'Gribētu / nosacījuma izteiksme',
        'lai konstrukcija': 'Lai konstrukcija',
        'jo = iemesls': 'Jo — iemesls',
        'ja = nosacījums': 'Ja — nosacījums',
        'bet = pretstats': 'Bet — pretstats',
        'profesionāls stils: skaidrība + pieklājība': 'Profesionālais stils',
        'jūs + pavēles izteiksme': 'Pavēles izteiksme / jūs',
    }

    def __init__(self, db):
        self.db = db

    @staticmethod
    def _safe_rate(correct, attempts):
        return (correct / attempts * 100.0) if attempts else 0.0

    @staticmethod
    def _norm_answer(value):
        return ' '.join(str(value or '').strip().casefold().split())

    @staticmethod
    def _parse_time(value):
        try:
            dt = datetime.fromisoformat(value)
            if dt.tzinfo is not None:
                dt = dt.astimezone().replace(tzinfo=None)
            return dt
        except Exception:
            return None

    def _attempt_rows(self, days=None):
        days = days or self.WINDOW_DAYS
        cutoff = datetime.now() - timedelta(days=days)
        rows = self.db.conn.execute(
            '''SELECT a.*, e.question, e.correct AS exercise_correct, e.why, e.rule, e.example,
                      e.skill, e.etype, e.source, e.difficulty, t.name topic_name
               FROM attempts a
               LEFT JOIN exercises e ON e.id=a.exercise_id
               LEFT JOIN topics t ON t.id=a.topic_id
               ORDER BY a.id'''
        ).fetchall()
        out = []
        for r in rows:
            dt = self._parse_time(r['created_at'])
            if dt is None or dt >= cutoff:
                out.append(r)
        return out

    def snapshot(self, days=None):
        rows = self._attempt_rows(days)
        total = len(rows)
        correct = sum(int(r['correct']) for r in rows)
        wrong = total - correct
        return {
            'days': days or self.WINDOW_DAYS,
            'attempts': total,
            'correct': correct,
            'wrong': wrong,
            'accuracy': self._safe_rate(correct, total),
            'topics': self._topic_patterns(rows),
            'skills': self._skill_patterns(rows),
            'rules': self._rule_patterns(rows),
            'error_signatures': self._error_signatures(rows),
            'trend': self._trend(rows),
            'pace': self._pace(rows),
        }

    def _topic_patterns(self, rows):
        groups = defaultdict(list)
        for r in rows:
            groups[r['topic_id']].append(r)
        result = []
        for tid, items in groups.items():
            n = len(items); c = sum(int(x['correct']) for x in items)
            if n:
                result.append({
                    'id': tid,
                    'name': i18n.topic_label(tid, items[0]['topic_name'] or f'Tēma {tid}'),
                    'attempts': n,
                    'correct': c,
                    'wrong': n-c,
                    'accuracy': self._safe_rate(c,n),
                })
        result.sort(key=lambda x: (x['accuracy'], -x['attempts']))
        return result

    def _skill_patterns(self, rows):
        groups = defaultdict(list)
        for r in rows:
            key = (r['skill'] or '').strip() or 'cits'
            groups[key].append(r)
        result=[]
        for key,items in groups.items():
            n=len(items); c=sum(int(x['correct']) for x in items)
            result.append({'skill':key,'attempts':n,'correct':c,'wrong':n-c,'accuracy':self._safe_rate(c,n)})
        result.sort(key=lambda x:(x['accuracy'], -x['attempts']))
        return result

    def _rule_label(self, rule):
        text=(rule or '').strip()
        low=text.casefold()
        if low in self.RULE_ALIASES:
            return self.RULE_ALIASES[low]
        if low.startswith('ar + forma'):
            return 'Prievārds ar'
        for needle,label in self.RULE_ALIASES.items():
            if needle and needle in low:
                return label
        return text or L('Неразмеченное правило', 'Unlabelled rule')

    def _rule_patterns(self, rows):
        groups=defaultdict(list)
        for r in rows:
            key=self._rule_label(r['rule'])
            groups[key].append(r)
        result=[]
        for key,items in groups.items():
            n=len(items); c=sum(int(x['correct']) for x in items); w=n-c
            rate=self._safe_rate(c,n)
            # Small-sample adjusted error score prevents 1/1 from becoming the top alarm.
            confidence=min(1.0,n/8.0)
            priority=(100-rate)*confidence + min(w,10)*2
            evidence='; '.join(dict.fromkeys((x['question'] or '').strip() for x in items if x['question']))[:300]
            advice=self._advice_for_rule(key,rate,w)
            if n>=self.MIN_RULE_ATTEMPTS:
                result.append(Pattern(key,key,n,w,rate,evidence,advice,priority).__dict__)
        result.sort(key=lambda x:x['priority'], reverse=True)
        return result

    def _error_signatures(self, rows):
        groups=defaultdict(list)
        for r in rows:
            if int(r['correct']):
                continue
            wrong=self._norm_answer(r['user_answer'])
            right=self._norm_answer(r['exercise_correct'])
            # Avoid treating blanks as a meaningful recurring pattern.
            if not right:
                continue
            key=(r['topic_id'], self._rule_label(r['rule']), wrong, right)
            groups[key].append(r)
        patterns=[]
        for (tid,rule,wrong,right),items in groups.items():
            if len(items)<2:
                continue
            patterns.append({
                'topic_id':tid,
                'rule':rule,
                'wrong':wrong or '∅',
                'right':right,
                'count':len(items),
                'examples':list(dict.fromkeys((x['question'] or '') for x in items))[:3],
            })
        patterns.sort(key=lambda x:x['count'], reverse=True)
        return patterns

    def _trend(self, rows):
        if len(rows)<6:
            return {'status':'insufficient','first_accuracy':None,'recent_accuracy':None,'delta':None}
        half=max(3,len(rows)//2)
        first=rows[:half]; recent=rows[-half:]
        a=self._safe_rate(sum(int(x['correct']) for x in first),len(first))
        b=self._safe_rate(sum(int(x['correct']) for x in recent),len(recent))
        delta=b-a
        status='improving' if delta>=8 else 'declining' if delta<=-8 else 'stable'
        return {'status':status,'first_accuracy':a,'recent_accuracy':b,'delta':delta}

    def _pace(self, rows):
        durations=[int(r['duration_ms'] or 0) for r in rows if int(r['duration_ms'] or 0)>0]
        if not durations:
            return {'median_ms':None,'slow_accuracy':None,'fast_accuracy':None}
        s=sorted(durations); med=s[len(s)//2]
        fast=[r for r in rows if r['duration_ms'] and r['duration_ms']<=med]
        slow=[r for r in rows if r['duration_ms'] and r['duration_ms']>med]
        fa=self._safe_rate(sum(int(x['correct']) for x in fast),len(fast)) if fast else None
        sa=self._safe_rate(sum(int(x['correct']) for x in slow),len(slow)) if slow else None
        return {'median_ms':med,'slow_accuracy':sa,'fast_accuracy':fa}

    def _advice_for_rule(self, rule, accuracy, wrong):
        if accuracy >= 85:
            return L(f'{rule} в целом закрепляется. Уходи от подсказок и тренируй правило в смешанном контексте.', f'{rule} is mostly secure. Drop the hints and practise the rule in mixed contexts.')
        if 'Datīvs' in rule or 'Akuzatīvs' in rule or 'Locījumi' in rule:
            return L('Перед окончанием сначала определи роль слова и задай вопрос: kas? kā? kam? ko? kur?', 'Before the ending, first work out the role of the word and ask the question: kas? kā? kam? ko? kur?')
        if 'Saskaņa' in rule:
            return L('Сначала определи форму существительного, затем подстрой род, число и падеж прилагательного.', 'First determine the form of the noun, then adjust the gender, number and case of the adjective.')
        if 'Vajag' in rule or 'Jā-' in rule:
            return L('Тренируй конструкции парами: vajag + nenoteiksme ↔ jā- + darbības vārds.', 'Practise the constructions in pairs: vajag + nenoteiksme ↔ jā- + darbības vārds.')
        if 'Laiki' in rule or 'Laiks' in rule:
            return L('Ищи временной сигнал (vakar, rīt, šobrīd), а затем выбирай временную форму.', 'Look for the time signal (vakar, rīt, šobrīd) and only then choose the tense form.')
        if 'Noliegums' in rule:
            return L('Не смешивай ne- у глагола с конструкцией man nav + ģenitīvs.', 'Do not mix up ne- on a verb with the construction man nav + ģenitīvs.')
        if 'Prievārdi' in rule:
            return L('Учи prievārds + locījums как одну конструкцию и проверяй значение, а не только предлог.', 'Learn prievārds + locījums as one construction and check the meaning, not just the preposition.')
        return L(f'Разбери правило {rule} на 2–3 контрастных примера и затем реши их без подсказки.', f'Go through the rule {rule} with 2–3 contrasting examples, then solve them without hints.')

    def top_weak_points(self, snap=None, limit=5):
        snap=snap or self.snapshot()
        candidates=[]
        for x in snap['rules']:
            if x['attempts']>=self.MIN_RULE_ATTEMPTS and x['accuracy'] < 85:
                candidates.append(('rule',x['priority'],x))
        for x in snap['skills']:
            if x['attempts']>=self.MIN_SKILL_ATTEMPTS and x['accuracy'] < 85:
                score=(100-x['accuracy'])*min(1,x['attempts']/8)
                candidates.append(('skill',score,x))
        for x in snap['topics']:
            if x['attempts']>=self.MIN_TOPIC_ATTEMPTS and x['accuracy'] < 85:
                score=(100-x['accuracy'])*min(1,x['attempts']/8)
                candidates.append(('topic',score,x))
        candidates.sort(key=lambda z:z[1],reverse=True)
        return candidates[:limit]

    def mastery_map(self, snap=None):
        snap=snap or self.snapshot()
        out=[]
        for x in snap['skills']:
            n=x['attempts']; c=x['correct']
            smoothed=(c+2)/(n+4)*100
            confidence=min(1,n/10)
            mastery=smoothed*0.75 + x['accuracy']*0.25
            out.append({**x,'mastery':round(mastery,1),'confidence':round(confidence,2)})
        out.sort(key=lambda x:x['mastery'])
        return out

    def _due_count(self):
        return int(self.db.conn.execute("SELECT COUNT(*) n FROM mistakes WHERE datetime(due_at)<=datetime('now')").fetchone()['n'])

    def daily_plan(self, snap=None, minutes=15):
        snap=snap or self.snapshot()
        if snap.get('attempts',0) <= 0:
            return []
        weak=self.top_weak_points(snap,limit=3)
        due=self._due_count()
        items=[]
        # Always start with due material; it is the safest use of a short session.
        if due:
            items.append({'kind':'repeat','count':min(5,due),'title':L(f'Повторить {min(5,due)} карточек из SRS', f'Review {min(5,due)} spaced-repetition cards'),'reason':L('срок повторения уже наступил', 'the review is already due'),'minutes':max(2,min(5,due))})
        remaining=max(0,minutes-sum(x['minutes'] for x in items))
        for kind,score,data in weak:
            if remaining<3: break
            if kind=='rule': title=L(f'Контраст по правилу: {data["title"]}', f'Contrast on the rule: {data["title"]}')
            elif kind=='skill': title=L(f'Короткая тренировка навыка: {data["skill"]}', f'Short skill drill: {data["skill"]}')
            else: title=L(f'Повторить тему: {data["name"]}', f'Review the topic: {data["name"]}')
            items.append({'kind':kind,'title':title,'reason':data.get('advice') or L(f'Точность {data.get("accuracy",0):.0f}%', f'Accuracy {data.get("accuracy",0):.0f}%'),'minutes':3})
            remaining-=3
        if remaining>=2:
            trend=snap['trend']
            if trend['status']=='improving': reason=L('закрепить недавний рост без подсказок', 'consolidate the recent progress without hints')
            elif trend['status']=='declining': reason=L('вернуться к базовым правилам и снизить сложность', 'go back to the basic rules and lower the difficulty')
            else: reason=L('проверить перенос навыка на смешанные задания', 'check that the skill carries over to mixed tasks')
            items.append({'kind':'transfer','title':L('Смешанная практика без подсказок', 'Mixed practice without hints'),'reason':reason,'minutes':min(5,remaining)})
        return items

    def report(self, snap=None):
        snap=snap or self.snapshot()
        total=snap['attempts']
        if total==0:
            return {
                'headline':L('Пока недостаточно данных для персонального диагноза.', 'Not enough data yet for a personal diagnosis.'),
                'summary':L('Сделай хотя бы 8–10 заданий в разных темах. Тогда «Мой учитель» сможет искать повторяющиеся ошибки, а не реагировать на единичные промахи.', 'Do at least 8–10 exercises in different topics. Then “My teacher” can look for repeated mistakes instead of reacting to one-off slips.'),
                'status':'new','confidence':0,'actions':[L('Пройти 10 заданий', 'Do 10 exercises'),L('Смешать 2–3 темы', 'Mix 2–3 topics'),L('Не пропускать разбор ошибок', 'Do not skip the mistake reviews')]
            }
        weak=self.top_weak_points(snap,3)
        repeated=snap['error_signatures'][:3]
        trend=snap['trend']
        if weak:
            labels=[]
            for kind,_,d in weak:
                labels.append(d.get('title') or d.get('skill') or d.get('name'))
            headline=L('Главная зона роста: ', 'Main area for growth: ') + ', '.join(labels[:2])
        else:
            headline=L('Явной устойчивой слабости пока не видно.', 'No clear persistent weakness so far.')
        summary=L(f'За {snap["days"]} дней: {total} попыток, точность {snap["accuracy"]:.1f}%. ', f'In {snap["days"]} days: {total} attempts, accuracy {snap["accuracy"]:.1f}%. ')
        if trend['status']=='improving': summary+=L('Последняя часть истории лучше первой — прогресс есть.', 'The latest part of your history is better than the first — there is progress.')
        elif trend['status']=='declining': summary+=L('В последних попытках точность снизилась — стоит уменьшить сложность и вернуть контрастные упражнения.', 'Accuracy has dropped in the latest attempts — lower the difficulty and bring back contrast exercises.')
        elif trend['status']=='stable': summary+=L('Результат держится примерно на одном уровне.', 'The result is holding at about the same level.')
        else: summary+=L('Данных для надёжного анализа динамики пока мало.', 'There is not yet enough data for a reliable trend analysis.')
        actions=[]
        if repeated:
            r=repeated[0]
            actions.append(L(f'Разобрать повторяющуюся ошибку: «{r["wrong"]}» → «{r["right"]}» ({r["count"]} раз).', f'Work through the repeated mistake: “{r["wrong"]}” → “{r["right"]}” ({r["count"]} times).'))
        for _,_,d in weak[:2]:
            actions.append(d.get('advice') or L('Повтори правило на контрастных примерах.', 'Review the rule with contrasting examples.'))
        if not actions:
            actions.append(L('Продолжать смешанную практику и отслеживать новые устойчивые ошибки.', 'Keep up the mixed practice and watch for new persistent mistakes.'))
        return {'headline':headline,'summary':summary,'status':trend['status'],'confidence':min(1,total/30),'actions':actions}
