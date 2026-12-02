# -*- coding: utf-8 -*-
"""Собирает маленький патч-архив (только код, ~150 КБ), чтобы не скачивать заново 600 МБ портативной сборки.
Usage: python patch_tools/make_patch.py [output.zip]
Список модулей берётся из папки автоматически: новый .py-файл программы нельзя «забыть» (так потерялся бы explain.py)."""
import re, sys, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXCLUDE_PREFIXES = ('test_', 'qa_', 'make_')


def modules():
    return sorted(p.stem for p in ROOT.glob('*.py') if not p.name.startswith(EXCLUDE_PREFIXES))


def packages():
    """Пакеты программы (locales/ с каталогами переводов): их тоже нельзя «забыть» в патче."""
    return sorted(p.name for p in ROOT.iterdir()
                  if p.is_dir() and (p / '__init__.py').exists() and not p.name.startswith(('_', '.')))


# Эти два файла дублируются в make_portable_windows.ps1 (тест следит, чтобы тексты совпадали).
LAUNCHER = ('@echo off\r\ncd /d "%~dp0"\r\nset "SSL_CERT_FILE=%~dp0runtime\\Lib\\site-packages\\certifi\\cacert.pem"\r\n'
            'rem Self-test first (visible console), then start the window without a console.\r\n'
            'runtime\\python.exe -c "import PySide6.QtWidgets, app, generators, content, teacher, secret_store, prompts, theory_ru, wordview, explain, updater, theory_en, i18n, locales.en"\r\n'
            'if errorlevel 1 (\r\n  echo.\r\n  echo Startup failed - see the error above.\r\n  pause\r\n  exit /b 1\r\n)\r\n'
            'start "" runtime\\pythonw.exe app.py\r\n')
DIAGNOSE = ('@echo off\r\ncd /d "%~dp0"\r\ntitle Latviesu trenins - diagnostics\r\nset "SSL_CERT_FILE=%~dp0runtime\\Lib\\site-packages\\certifi\\cacert.pem"\r\n'
            'echo Running the self-check on a COPY of your data (your progress is not changed). Please wait...\r\necho.\r\n'
            'runtime\\python.exe selfcheck.py\r\necho.\r\n'
            'echo If errors are shown above, send me this text. Errors that happen while using the program are saved in:\r\n'
            'echo %APPDATA%\\LatviesuTrenins\\error.log\r\npause\r\n')

README = """ПАТЧ Latviešu treniņš {version}

Заменяет только код программы (около 150 КБ). Скачивать заново 600 МБ не нужно. Прогресс, словарь и настройки (%APPDATA%\\LatviesuTrenins) не затрагиваются.

Что нового
{news}

Как установить
1. Закрой программу.
2. Распакуй этот архив в любую папку (ПКМ → «Извлечь всё»). Запускать Apply_Patch.bat прямо из окна архива нельзя.
3. Перетащи папку программы на файл Apply_Patch.bat. Подойдёт папка, где лежит LatviesuTrenins.bat (обычно …\\portable),
   или внешняя папка проекта — установщик сам найдёт вложенную portable.
   Можно и просто запустить Apply_Patch.bat и ввести путь.
4. Дождись надписи PATCH APPLIED. Установщик сам проверяет программу (импорт модулей и самопроверка окна на КОПИИ базы).
   Если проверка не прошла — он возвращает старые файлы, и программа остаётся как была.
5. Запускай LatviesuTrenins.bat как обычно. В заголовке окна должно быть {version}.

Если что-то не так
— Запусти Diagnose.bat из папки программы: он проверит все страницы и упражнения и покажет текст ошибки.
— Ошибки во время работы программа пишет в %APPDATA%\\LatviesuTrenins\\error.log и показывает окном с текстом.
— Пришли мне текст из окна или файл patch_log.txt (он создаётся рядом с Apply_Patch.bat).
— Старые файлы лежат в папке _backup_before_patch_… внутри папки программы.
"""

NEWS = {
    '2.8.0': """— Словарь вырос с ~680 до ~1900 слов: больше повседневной лексики (дом, еда, семья, здоровье, погода, город, чувства, одежда, досуг) плюс работа, магазин, логистика, офис, IT.
— У каждого слова перевод RU/EN и все формы (склонение, спряжение, времена).
— Формы сверены с корпусом LVTB (99,7% найденных форм объяснены).
— Переводы новых слов не проверял носитель языка.""",
    '2.7.2': """— Расширенный словарь: ещё ~550 слов (существительные, прилагательные, глаголы) с формами из морфологии Tēzaurs, русскими и английскими значениями.
— Тема 3: 640+ разных заданий (шаблоны по семантическим классам, чтобы не было бессмысленных фраз) + 64 настоящих предложения из корпуса LVTB с выбором предлога.
— Тема 17: 49 ситуаций делового стиля вместо 14.
— Окно «Источники и лицензии» (Настройки).
— Исправления внешнего вида по скриншотам Windows: перенос длинных подписей, журнал ошибок, пустые панели.
— Убрана фраза «AI-проверка временно отключена».""",
    '2.7.1': """— Названия тем на языке интерфейса: «Падежи существительных (Lietvārdu locījumi)»; в списке тем — два уровня: название и латышский термин.
— Вторичный текст (подзаголовки, подсказки в полях) стал тёмно-серым и читаемым в светлой и тёмной теме.
— Главная прокручивается, плитки тем в два столбца; таблица статистики и журнал ошибок показывают полные названия тем.""",
    '2.7.0': """— Английская версия: интерфейс, теория, разборы и карточки слов на английском (Настройки → Язык / Language).
— Подсказки для русскоговорящих («типичные ошибки», сравнения с русским) включаются отдельно и по умолчанию есть только в русской версии.
— При первом запуске программа спрашивает язык.
— Проверка обновлений без GitHub: можно указать адрес JSON-файла (UPDATE_URL в updater.py).
— Исправлены кнопки экспорта/импорта (ошибка из черновика перевода).""",
    '2.6.0': """— Проверка новой версии при запуске (если программа опубликована на GitHub; отключается в Настройках).
— Подготовка к установщику: сборка .exe (PyInstaller), установщик Inno Setup, автосборка на GitHub Actions.
— Иконка окна. Прочее — как в 2.5.3.""",
    '2.5.3': """— «Почему правильно»: разбор показывается и после верного ответа (можно отключить в Настройках).
— Спряжения глагола разложены по вкладкам: Главное · Времена · Повелительное · Условное · Долженствование · Пересказ · Причастия.
— Исправлено задание темы 2 с родительным падежом (раньше допускало два верных ответа, принимался один).
— Установщик патча стал надёжнее и сам откатывается при ошибке; добавлены Diagnose.bat и журнал ошибок error.log.
— Окно можно закрыть, даже если онлайн-запрос завис.""",
}


def build(out=None):
    version = re.search(r"APP_VERSION='([^']+)'", (ROOT / 'app.py').read_text(encoding='utf-8')).group(1)
    out = Path(out) if out else ROOT.parent / f'LatviesuTrenins_patch_v{version.replace(".", "_")}.zip'
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        z.write(ROOT / 'patch_tools' / 'Apply_Patch.bat', 'Apply_Patch.bat')
        z.write(ROOT / 'patch_tools' / 'apply_patch.py', 'apply_patch.py')
        z.writestr('README_PATCH.txt', '﻿' + README.format(version=version, news=NEWS.get(version, '')).replace('\n', '\r\n'))
        z.writestr('files/LatviesuTrenins.bat', LAUNCHER)
        z.writestr('files/Diagnose.bat', DIAGNOSE)
        for m in modules(): z.write(ROOT / f'{m}.py', f'files/{m}.py')
        for pkg in packages():
            for f in sorted((ROOT / pkg).rglob('*.py')):
                z.write(f, f'files/{pkg}/{f.relative_to(ROOT / pkg).as_posix()}')
        z.writestr('VERSION.txt', version)
    return out


if __name__ == '__main__':
    print(build(sys.argv[1] if len(sys.argv) > 1 else None))
