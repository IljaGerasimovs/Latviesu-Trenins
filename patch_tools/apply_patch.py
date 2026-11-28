# -*- coding: utf-8 -*-
"""Установщик патча «Latviešu treniņš» (только стандартная библиотека Python).

    python apply_patch.py <папка>

Что делает:
 1. Находит папки с программой (с файлом app.py): указанную, её вложенную «portable», а также «portable» на уровень глубже.
    Раньше при перетаскивании ВНЕШНЕЙ папки патч попадал в исходники, а запускаемая копия в «portable» оставалась старой.
 2. Сохраняет старые файлы в _backup_before_patch_<время> и копирует новые.
 3. Добавляет «..» в python*._pth (иначе встроенный Python не видит модули программы).
 4. Проверяет результат: импорт модулей и самопроверка окна на КОПИИ базы (selfcheck.py).
 5. Если проверка не прошла — автоматически возвращает старые файлы, программа остаётся как была.
Весь вывод дублируется в patch_log.txt рядом с установщиком."""
import datetime, os, re, shutil, subprocess, sys, traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
FILES = HERE / 'files'
LOG = HERE / 'patch_log.txt'
LINES = []


def say(msg=''):
    print(msg); LINES.append(str(msg))


def save_log():
    try: LOG.write_text('\n'.join(LINES) + '\n', encoding='utf-8-sig')
    except Exception: pass


def clean_arg(raw):
    return (raw or '').strip().strip('"').rstrip('\\/ ').strip('"')


def find_app_folders(start):
    """Папки, где лежит программа: сама папка, её 'portable', а также то же самое для её подпапок (zip часто распаковывается во вложенную папку)."""
    start = Path(start)
    cands = [start, start / 'portable']
    try:
        for child in sorted(p for p in start.iterdir() if p.is_dir() and not p.name.startswith(('_backup', '.'))):
            cands += [child, child / 'portable']
    except OSError:
        pass
    seen, out = set(), []
    for c in cands:
        if (c / 'app.py').is_file() and c.resolve() not in seen:
            seen.add(c.resolve()); out.append(c)
    return out[:4]


def app_version(folder):
    try: return re.search(r"APP_VERSION\s*=\s*'([^']+)'", (Path(folder) / 'app.py').read_text(encoding='utf-8')).group(1)
    except Exception: return '?'


def fix_pth(text):
    """Гарантирует строку '..' в python*._pth. Возвращает новый текст или None, если менять не нужно."""
    lines = text.splitlines()
    if any(l.strip() == '..' for l in lines): return None
    return text.rstrip('\r\n') + '\r\n..\r\n'


def is_portable(folder):
    return (Path(folder) / 'runtime' / 'python.exe').is_file()


def runtime_python(folder):
    return str(Path(folder) / 'runtime' / 'python.exe') if is_portable(folder) else sys.executable


def patch_folder(target, stamp):
    """Копирует файлы патча в папку; возвращает (backup_dir, список [(rel, existed_before)])."""
    target = Path(target); bk = target / f'_backup_before_patch_{stamp}'; bk.mkdir(parents=True, exist_ok=True)
    changed = []

    def put(rel, data_src=None, new_text=None):
        dst = target / rel
        existed = dst.exists()
        if existed:
            (bk / rel).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(dst, bk / rel)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if new_text is not None: dst.write_bytes(new_text.encode('ascii'))
        else: shutil.copyfile(data_src, dst)
        changed.append((rel, existed))

    for src in sorted(FILES.iterdir()):
        if src.is_dir():
            if not (src / '__init__.py').exists(): continue
            for f in sorted(src.rglob('*.py')): put(f.relative_to(FILES), data_src=f)
            continue
        if not src.is_file(): continue
        if src.suffix.lower() == '.bat' and not is_portable(target): continue      # .bat-файлы нужны только портативной сборке
        put(src.name, data_src=src)
    for pth in sorted((target / 'runtime').glob('python*._pth')) if is_portable(target) else []:
        new = fix_pth(pth.read_text(encoding='ascii', errors='replace'))
        if new is not None: put(Path('runtime') / pth.name, new_text=new)
    return bk, changed


def rollback(target, bk, changed):
    target = Path(target)
    for rel, existed in changed:
        try:
            if existed: shutil.copyfile(bk / rel, target / rel)
            elif (target / rel).exists(): (target / rel).unlink()
        except Exception as e:
            say(f'  не удалось вернуть {rel}: {e}')


def run_checked(cmd, cwd, env=None, timeout=300):
    try:
        r = subprocess.run(cmd, cwd=str(cwd), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
        return r.returncode, r.stdout.decode('utf-8', errors='replace')
    except subprocess.TimeoutExpired:
        return 1, f'Проверка не завершилась за {timeout} секунд.'
    except Exception as e:
        return 1, f'Не удалось запустить проверку: {e}'


def verify(target):
    """(ok, сообщение). ok=False -> нужен откат."""
    py = runtime_python(target)
    mods = sorted({p.stem for p in FILES.glob('*.py')}
                  | {f'{d.name}.{f.stem}' for d in FILES.iterdir() if d.is_dir() and (d / '__init__.py').exists()
                     for f in d.glob('*.py') if f.stem != '__init__'}
                  | {'app'})
    code, out = run_checked([py, '-c', f'import sys; sys.path.insert(0, {str(target)!r}); import PySide6.QtWidgets, ' + ', '.join(mods)], target)
    if code != 0: return False, 'Импорт модулей не удался:\n' + out[-2500:]
    env = dict(os.environ); env['QT_QPA_PLATFORM'] = 'offscreen'
    code, out = run_checked([py, str(Path(target) / 'selfcheck.py'), str(target)], target, env)
    if code == 0: return True, out.strip().splitlines()[-1] if out.strip() else 'ok'
    if code == 3: return True, 'Самопроверка окна пропущена (нет режима offscreen), импорт модулей прошёл успешно.'      # 2 — это «файл не найден» у самого Python, его пропускать нельзя
    return False, 'Самопроверка окна нашла ошибку:\n' + out[-3500:]


def main(argv):
    say('Latviesu trenins - PATCH installer'); say(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    if not (FILES / 'app.py').is_file():
        say('ОШИБКА: рядом с установщиком нет папки files. Распакуй архив целиком (ПКМ → «Извлечь всё») и запусти Apply_Patch.bat из распакованной папки.')
        return 1
    new_version = app_version(FILES)
    arg = clean_arg(argv[1] if len(argv) > 1 else '')
    if not arg: say('ОШИБКА: не указана папка программы.'); return 1
    start = Path(arg).resolve()        # абсолютный путь: проверки запускаются с другой текущей папкой
    if not start.is_dir(): say(f'ОШИБКА: папка не найдена: {start}'); return 1
    targets = find_app_folders(start)
    if not targets:
        say(f'ОШИБКА: в «{start}» не найден файл app.py (искал и в подпапках, включая portable).')
        say('Укажи папку, где лежит LatviesuTrenins.bat (обычно это ...\\portable).')
        return 1
    say(f'Патч версии {new_version}. Найдено папок с программой: {len(targets)}')
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S'); results = []
    for t in targets:
        old = app_version(t); say(''); say(f'→ {t}   (сейчас {old}, станет {new_version})')
        try:
            bk, changed = patch_folder(t, stamp)
        except Exception as e:
            say(f'  ОШИБКА копирования: {e}'); results.append(False); continue
        say(f'  файлов записано: {len(changed)}; старые файлы сохранены в {bk.name}')
        ok, msg = verify(t)
        if ok:
            say('  проверка: ' + msg); results.append(True)
        else:
            say('  ПРОВЕРКА НЕ ПРОЙДЕНА — возвращаю старые файлы.'); say(msg); rollback(t, bk, changed)
            say('  Старая версия восстановлена, программа осталась как была.'); results.append(False)
    say('')
    if all(results):
        say(f'PATCH APPLIED. Версия {new_version} установлена. Запускай LatviesuTrenins.bat как обычно; в заголовке окна должно быть {new_version}.')
        return 0
    if any(results): say('Патч применён не во всех папках — смотри сообщения выше.'); return 1
    say('Патч НЕ применён.'); return 1


if __name__ == '__main__':
    try: sys.stdout.reconfigure(errors='replace')
    except Exception: pass
    try: rc = main(sys.argv)
    except Exception:
        say('НЕОЖИДАННАЯ ОШИБКА УСТАНОВЩИКА:'); say(traceback.format_exc()); rc = 1
    save_log(); print(f'\nЖурнал: {LOG}'); sys.exit(rc)
