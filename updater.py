# -*- coding: utf-8 -*-
"""Проверка новой версии на GitHub Releases. Ничего не отправляет, кроме обычного GET-запроса к публичному API.
UPDATE_REPO заполняется при публикации (workflow подставляет «владелец/репозиторий» сам). Пустая строка — проверка выключена."""
import json, re, urllib.request

UPDATE_REPO = ''
UPDATE_URL = ''      # альтернатива GitHub: https-ссылка на JSON {"version": "2.6.1", "url": "https://…/Setup.exe", "notes": "что нового"}
API = 'https://api.github.com/repos/{repo}/releases/latest'
REPO_RE = re.compile(r'^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$')


def parse_version(text):
    """'v2.6.0' -> (2, 6, 0); '2.6.0-beta1' -> (2, 6, 0); мусор -> ()."""
    m = re.match(r'^\s*v?(\d+(?:\.\d+){0,3})', str(text or ''))
    return tuple(int(x) for x in m.group(1).split('.')) if m else ()


def is_newer(latest, current):
    a, b = parse_version(latest), parse_version(current)
    if not a or not b: return False
    n = max(len(a), len(b)); return a + (0,) * (n - len(a)) > b + (0,) * (n - len(b))


def fetch_latest(repo, timeout=8):
    """Данные последнего релиза или None при любой ошибке (нет сети, лимит запросов, нет релизов)."""
    if not REPO_RE.match(repo or ''): return None
    req = urllib.request.Request(API.format(repo=repo), headers={'User-Agent': 'LatviesuTrenins-update-check', 'Accept': 'application/vnd.github+json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read().decode('utf-8'))
    except Exception:
        return None


def check(current, repo=None, fetch=fetch_latest):
    """{'version', 'url', 'notes'} если вышла новая версия, иначе None. Ссылка всегда на github.com этого репозитория."""
    repo = UPDATE_REPO if repo is None else repo
    if not REPO_RE.match(repo or ''): return None
    data = fetch(repo)
    if not isinstance(data, dict) or data.get('draft') or data.get('prerelease'): return None
    tag = str(data.get('tag_name') or '')
    if not is_newer(tag, current): return None
    url = str(data.get('html_url') or ''); safe = f'https://github.com/{repo}/releases'
    if not url.startswith(safe): url = f'{safe}/latest'
    return {'version': '.'.join(map(str, parse_version(tag))), 'url': url, 'notes': str(data.get('body') or '')[:600]}


def fetch_manifest(url, timeout=8):
    if not str(url or '').startswith('https://'): return None
    req = urllib.request.Request(url, headers={'User-Agent': 'LatviesuTrenins-update-check'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return json.loads(r.read(200_000).decode('utf-8-sig'))
    except Exception:
        return None


def check_manifest(current, url=None, fetch=fetch_manifest):
    """То же, что check(), но по обычному JSON-файлу на любом сайте или облаке (не только GitHub)."""
    url = UPDATE_URL if url is None else url
    if not str(url or '').startswith('https://'): return None
    data = fetch(url)
    if not isinstance(data, dict) or not is_newer(str(data.get('version') or ''), current): return None
    link = str(data.get('url') or '')
    if not link.startswith('https://'): link = url
    return {'version': '.'.join(map(str, parse_version(data['version']))), 'url': link, 'notes': str(data.get('notes') or '')[:600]}


def check_any(current):
    """Источник выбирается настройкой при публикации: GitHub-репозиторий или JSON по ссылке."""
    return check(current) if REPO_RE.match(UPDATE_REPO or '') else check_manifest(current)
