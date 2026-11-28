# Как выпустить установщик для других людей

## Один раз
1. Создай аккаунт на github.com и новый репозиторий (можно приватный на время теста).
2. Загрузи в него **содержимое папки программы** (где лежат `app.py`, `.github`, `packaging`, `assets`…). Папка `.github` должна оказаться в корне репозитория.
3. Больше ничего настраивать не нужно: `UPDATE_REPO` workflow подставит сам.

## Каждый выпуск
1. Поменяй `APP_VERSION` в `app.py` (например, `2.6.1`) и добавь запись в `CHANGELOG.md`.
2. Закоммить и поставь тег с тем же номером: `git tag v2.6.1 && git push --tags`
   (или в веб-интерфейсе GitHub: Releases → Draft a new release → тег `v2.6.1`).
3. Во вкладке **Actions** пойдёт сборка: тесты → exe → самопроверка exe → установщик. Через ~10 минут в **Releases** появятся:
   `LatviesuTrenins-Setup-2.6.1.exe` (для людей), `LatviesuTrenins-portable-2.6.1.zip`, `SHA256SUMS.txt`.
4. Дай людям ссылку на страницу Releases. Программа сама покажет «Доступна новая версия», когда ты выпустишь следующую.

## Если сборка упала
Открой вкладку Actions → красный запуск → упавший шаг, скопируй последние строки и пришли мне. Это первая сборка на Windows-сервере, мелкие правки возможны.
Запустить сборку без тега можно кнопкой «Run workflow» в Actions — установщик будет в «Artifacts» запуска.

## Сборка на своём компьютере (по желанию)
Нужен Python 3.13: `pip install -r requirements-build.txt`, затем `python -m PyInstaller packaging/latviesu.spec --noconfirm --clean` — готовая папка `dist\LatviesuTrenins`.
Установщик: поставь Inno Setup 6 и выполни `ISCC.exe /DAppVersion=2.7.0 packaging\installer.iss`.
Всё одним файлом: `packaging\Build_Installer.bat` (тесты → сборка → самопроверка → Setup.exe в `dist_installer`).

## Портативная версия (.exe без установки)
Это папка `LatviesuTrenins` с `LatviesuTrenins.exe` внутри: распаковал в любое место (даже на флешку) и запускай. Если рядом с exe лежит файл `portable.txt`, прогресс хранится в папке `data` рядом, а не в `%APPDATA%`. Удалил папку — удалил всё.
- Через GitHub: каждый выпуск (тег `vX.Y.Z` или кнопка «Run workflow») сам кладёт `LatviesuTrenins-portable-X.Y.Z.zip` в Releases / Artifacts.
- Без GitHub: на Windows с Python 3.13 запусти `packaging\Build_Portable_Exe.bat` (Inno Setup не нужен). Готовый zip: `dist_portable\LatviesuTrenins-portable-….zip`.
Размер около 190 МБ в распакованном виде. Одним файлом (`--onefile`) не делаю: с Qt WebEngine он стартует медленно и чаще ругается антивирус.

## Без GitHub
GitHub нужен только для автосборки и для проверки обновлений. Без него:
1. Собери `Setup.exe` у себя: `packaging\Build_Installer.bat` (нужны Python 3.13 и Inno Setup 6).
2. Выложи `Setup.exe` куда угодно, где есть прямая https-ссылка (свой сайт, облако с прямой ссылкой). Люди просто скачивают и запускают.
3. Если нужна проверка новой версии: рядом положи файл `latest.json` вида `{"version": "2.7.1", "url": "https://…/LatviesuTrenins-Setup-2.7.1.exe", "notes": "что нового"}` и впиши ссылку на него в `UPDATE_URL` в `updater.py` перед сборкой. Пока `UPDATE_REPO` и `UPDATE_URL` пустые, проверка обновлений выключена.
Не проверено на Windows.

## Что получает пользователь
Скачал `LatviesuTrenins-Setup-….exe` → «Далее» → ярлык в «Пуске» (и на рабочем столе по галочке). Права администратора не нужны. Прогресс хранится в `%APPDATA%\LatviesuTrenins` и не удаляется при обновлении и удалении программы.
Windows SmartScreen пока будет писать «Неизвестный издатель» (нет цифровой подписи) — см. вопрос про подпись отдельно.
