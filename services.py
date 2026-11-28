# -*- coding: utf-8 -*-
import json, time, urllib.parse, urllib.request
from letonika_api import fetch_letonika

DEFAULT_HEADERS = {'User-Agent':'LatviesuTrenins/2.1 (personal learning app)'}

class HttpError(RuntimeError):
    pass

def get_json(url, timeout=12, retries=2):
    last=None
    for attempt in range(max(1,retries)):
        req = urllib.request.Request(url, headers=DEFAULT_HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            last=e
            if attempt+1<max(1,retries): time.sleep(0.4*(attempt+1))
    raise HttpError(str(last))

def post_json(url, payload, headers=None, timeout=30, retries=2):
    h = dict(DEFAULT_HEADERS)
    h['Content-Type']='application/json'
    if headers: h.update(headers)
    data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    req = urllib.request.Request(url, data=data, headers=h, method='POST')
    last=None
    for attempt in range(max(1,retries)):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode('utf-8'))
        except Exception as e:
            last=e
            if attempt+1<max(1,retries): time.sleep(0.5*(attempt+1))
    raise HttpError(str(last))

def morpho_analyze(word, english=True, guess=True):
    enc=urllib.parse.quote(word, safe='')
    lang='en/' if english else ''
    return get_json(f'https://morpho-api.tezaurs.lv/analyze_lvs/{lang}{enc}?guess={str(guess).lower()}')

def morpho_inflect(lemma, english=True, guess=True):
    enc=urllib.parse.quote(lemma, safe='')
    lang='en/' if english else ''
    return get_json(f'https://morpho-api.tezaurs.lv/inflect_general_lvs/{lang}{enc}?guess={str(guess).lower()}')

def tezaurs_word(word):
    enc=urllib.parse.quote(word, safe='')
    return get_json(f'https://api.tezaurs.lv/v1/words/{enc}')

def tezaurs_examples(word):
    enc=urllib.parse.quote(word, safe='')
    return get_json(f'https://api.tezaurs.lv/v1/examples/{enc}')

def extract_output_text(resp):
    if isinstance(resp, dict):
        if isinstance(resp.get('output_text'), str): return resp['output_text']
        # Responses API object fallback
        out=[]
        for item in resp.get('output',[]) or []:
            for c in item.get('content',[]) or []:
                if isinstance(c,dict) and isinstance(c.get('text'),str): out.append(c['text'])
        if out: return '\n'.join(out)
    return ''

class AIService:
    def __init__(self, api_key='', model='gpt-6-luna'):
        self.api_key=api_key.strip()
        self.model=model.strip() or 'gpt-6-luna'

    def check_text(self, text, task='', context=''):
        if not self.api_key:
            raise HttpError('OpenAI API key is not configured.')
        from i18n import L
        prompt = L(f'''Ты — преподаватель латышского языка для русскоязычного ученика примерно уровня B1.
Проверяй ответ строго по современному литературному латышскому языку. Не придумывай правила.
Ответ ученика: {text}
Задание/контекст: {task}
Подсказка: {context}

Дай результат в JSON без markdown с полями:
correct (boolean), corrected_text (string), summary_ru (string), why_ru (string), rule_lv (string),
errors (array of objects с type, wrong, right, why_ru), better_version (string), next_exercise (string).
Объясняй именно ПОЧЕМУ форма/конструкция неверна. Если вариант допустим, не исправляй его ради стиля.''',
f'''You are a Latvian language teacher for an English-speaking learner at about level B1.
Check the answer strictly against modern standard Latvian. Do not invent rules.
Learner's answer: {text}
Task / context: {task}
Hint: {context}

Return the result as JSON without markdown with these fields:
correct (boolean), corrected_text (string), summary_ru (string), why_ru (string), rule_lv (string),
errors (array of objects with type, wrong, right, why_ru), better_version (string), next_exercise (string).
(The fields summary_ru and why_ru hold explanations written in English.)
Explain exactly WHY a form or construction is wrong. If the learner's version is acceptable, do not correct it for style.''')
        payload={
            'model': self.model,
            'input': prompt,
            'store': False,
            'text': {
                'format': {'type':'json_schema','name':'latvian_check','strict':True,'schema':{
                    'type':'object','properties':{
                        'correct':{'type':'boolean'},
                        'corrected_text':{'type':'string'},
                        'summary_ru':{'type':'string'},
                        'why_ru':{'type':'string'},
                        'rule_lv':{'type':'string'},
                        'errors':{'type':'array','items':{'type':'object','properties':{
                            'type':{'type':'string'},'wrong':{'type':'string'},'right':{'type':'string'},'why_ru':{'type':'string'}
                        },'required':['type','wrong','right','why_ru'],'additionalProperties':False}},
                        'better_version':{'type':'string'},
                        'next_exercise':{'type':'string'}
                    },'required':['correct','corrected_text','summary_ru','why_ru','rule_lv','errors','better_version','next_exercise'],'additionalProperties':False
                }}
            }
        }
        raw=post_json('https://api.openai.com/v1/responses', payload, {'Authorization':'Bearer '+self.api_key}, timeout=60)
        text_out=extract_output_text(raw)
        try: return json.loads(text_out)
        except Exception:
            return {'correct':False,'corrected_text':'','summary_ru':__import__('i18n').L('AI вернул неподдерживаемый формат.', 'The AI returned an unsupported format.'),'why_ru':text_out,'rule_lv':'','errors':[],'better_version':'','next_exercise':''}
