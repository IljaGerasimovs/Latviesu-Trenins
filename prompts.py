# -*- coding: utf-8 -*-
"""Готовые запросы для бесплатной проверки в чате (ChatGPT / Claude / Gemini). Без API.
Ready-made prompts for a free check in a chat assistant (no API). The language follows the interface language."""
from i18n import L


def _format():
    return L('Исправь максимум 3–5 самых важных ошибок. Формат каждой:\nТвой вариант: …\nЛучше: …\nПочему: … (коротко, по-русски).\n'
             'Потом дай естественный профессиональный вариант всего ответа. Не завышай оценку.',
             'Correct at most 3–5 of the most important mistakes. Format for each:\nYour version: …\nBetter: …\nWhy: … (short, in English).\n'
             'Then give a natural, professional version of the whole answer. Do not inflate the grade.')


# kept for backward compatibility (Russian text)
FORMAT = ('Исправь максимум 3–5 самых важных ошибок. Формат каждой:\nТвой вариант: …\nЛучше: …\nПочему: … (коротко, по-русски).\n'
          'Потом дай естественный профессиональный вариант всего ответа. Не завышай оценку.')


def check_prompt(task, answer, topic='', recent=None, level='B1 → B2'):
    parts = [L(f'Ты — преподаватель латышского языка. Уровень ученика: {level}. Он не новичок.',
               f'You are a Latvian language teacher. The learner’s level: {level}. They are not a beginner.')]
    if topic: parts.append(L(f'Тема: {topic}.', f'Topic: {topic}.'))
    parts.append(_format())
    if recent:
        parts.append(L('Мои недавние повторяющиеся ошибки:\n', 'My recent repeated mistakes:\n')
                     + '\n'.join(L(f'- {q} → я написал «{u}», правильно «{c}»', f'- {q} → I wrote “{u}”, the correct form is “{c}”') for q, u, c in recent))
    parts.append(L(f'Задание:\n{task}', f'Task:\n{task}'))
    parts.append(L(f'Мой ответ:\n{answer}', f'My answer:\n{answer}'))
    return '\n\n'.join(parts)


def mistake_prompt(question, user_answer, correct, rule='', why=''):
    return (L('Ты — преподаватель латышского (уровень B1 → B2). Объясни мою ошибку простыми словами по-русски, '
              'дай правило, 3 коротких примера из рабочей темы и одно похожее упражнение (без ответа).\n\n',
              'You are a Latvian teacher (level B1 → B2). Explain my mistake in simple words in English, '
              'give the rule, 3 short examples from the work topic and one similar exercise (without the answer).\n\n')
            + L(f'Задание: {question}\nМой ответ: {user_answer}\nПравильно: {correct}\n', f'Task: {question}\nMy answer: {user_answer}\nCorrect: {correct}\n')
            + (L(f'Правило: {rule}\n', f'Rule: {rule}\n') if rule else '') + (L(f'Пояснение приложения: {why}\n', f'The app’s explanation: {why}\n') if why else ''))


def doubt_text(version, items):
    """Text of the tasks the learner marked as doubtful: for checking by a Latvian speaker / teacher, or for a chat. Built locally, sent nowhere."""
    head = L(f'Латышский тренажёр {version}: задания, в которых я сомневаюсь. Проверь, пожалуйста: правилен ли латышский, один ли правильный ответ, '
             'нет ли более естественного варианта.\n\n', f'Latvian trainer {version}: tasks I am unsure about. Please check: is the Latvian correct, is there exactly one correct answer, '
             'is there a more natural variant?\n\n')
    rows = []
    for i, x in enumerate(items, 1):
        rows.append(L(f"{i}. [тема {x['topic_id']}] {x['question']}\n   Ответ программы: {x['correct']}" + (f"\n   Мой ответ: {x['answer']}" if x.get('answer') else ''),
                      f"{i}. [topic {x['topic_id']}] {x['question']}\n   The app’s answer: {x['correct']}" + (f"\n   My answer: {x['answer']}" if x.get('answer') else '')))
    return head + '\n'.join(rows) + '\n'
