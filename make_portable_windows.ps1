$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$portable = Join-Path $root 'portable'
$runtime = Join-Path $portable 'runtime'
$site = Join-Path $runtime 'Lib\site-packages'
$pyVersion = '3.13.16'
$pysideVersion = '6.11.2'
$embedZip = Join-Path $portable "python-$pyVersion-embed-amd64.zip"

Write-Host '========================================'
Write-Host '  Latviesu trenins - portable builder'
Write-Host '========================================'
Write-Host ''

if (-not [Environment]::Is64BitOperatingSystem) {
  throw 'This portable build currently targets 64-bit Windows.'
}

New-Item -ItemType Directory -Force -Path $portable | Out-Null
if (Test-Path $runtime) { Remove-Item -Recurse -Force $runtime }
New-Item -ItemType Directory -Force -Path $runtime | Out-Null
New-Item -ItemType Directory -Force -Path $site | Out-Null

$pyUrl = "https://www.python.org/ftp/python/$pyVersion/python-$pyVersion-embed-amd64.zip"
Write-Host "Downloading embedded Python $pyVersion ..."
Invoke-WebRequest -Uri $pyUrl -OutFile $embedZip
Expand-Archive -Path $embedZip -DestinationPath $runtime -Force
Remove-Item $embedZip -Force

$pth = Join-Path $runtime 'python313._pth'
$pthText = @"
python313.zip
.
..
Lib\site-packages
import site
"@
Set-Content -Path $pth -Value $pthText -Encoding ascii

# Expand-Archive refuses the .whl extension (it only accepts .zip), so the embedded Python's own zipfile module
# extracts wheels. It also overwrites files that several wheels share (e.g. inside PySide6\).
$py = Join-Path $runtime 'python.exe'
function Expand-Wheel([string]$wheelPath, [string]$dest) {
  $code = 'import zipfile,sys; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])'
  & $py -c $code $wheelPath $dest
  if ($LASTEXITCODE -ne 0) { throw "Could not extract $wheelPath (exit code $LASTEXITCODE)" }
}

function Get-WheelUrl([string]$project, [string]$version, [string]$pattern) {
  $json = Invoke-RestMethod "https://pypi.org/pypi/$project/$version/json"
  $file = $json.urls | Where-Object { $_.filename -like $pattern } | Select-Object -First 1
  if (-not $file) { throw "Could not find wheel for $project $version matching $pattern" }
  return $file.url
}

$wheelNames = @('PySide6','PySide6_Essentials','PySide6_Addons','shiboken6')
foreach ($project in $wheelNames) {
  $url = Get-WheelUrl $project $pysideVersion '*cp310-abi3-win_amd64.whl'
  $name = Split-Path $url -Leaf
  $wheel = Join-Path $portable $name
  Write-Host "Downloading $project ..."
  Invoke-WebRequest -Uri $url -OutFile $wheel
  Write-Host "Extracting $name ..."
  Expand-Wheel $wheel $site
  Remove-Item $wheel -Force
}

# certifi is pure Python and provides a CA bundle so HTTPS requests work reliably in the embedded runtime.
$certJson = Invoke-RestMethod 'https://pypi.org/pypi/certifi/json'
$certUrl = ($certJson.urls | Where-Object {$_.filename -like '*-py3-none-any.whl'} | Select-Object -First 1).url
$certWheel = Join-Path $portable (Split-Path $certUrl -Leaf)
Write-Host 'Downloading certifi ...'
Invoke-WebRequest -Uri $certUrl -OutFile $certWheel
Expand-Wheel $certWheel $site
Remove-Item $certWheel -Force

# Copy application files.
Copy-Item (Join-Path $root 'app.py') $portable -Force
Copy-Item (Join-Path $root 'content.py') $portable -Force
Copy-Item (Join-Path $root 'database.py') $portable -Force
Copy-Item (Join-Path $root 'services.py') $portable -Force
Copy-Item (Join-Path $root 'letonika_api.py') $portable -Force
Copy-Item (Join-Path $root 'generators.py') $portable -Force
Copy-Item (Join-Path $root 'lexicon.py') $portable -Force
Copy-Item (Join-Path $root 'vocab_x.py') $portable -Force
Copy-Item (Join-Path $root 'semantics.py') $portable -Force
Copy-Item (Join-Path $root 'data_lvtb.py') $portable -Force
Copy-Item (Join-Path $root 'licenses.py') $portable -Force
Copy-Item (Join-Path $root 'secret_store.py') $portable -Force
Copy-Item (Join-Path $root 'teacher.py') $portable -Force
Copy-Item (Join-Path $root 'prompts.py') $portable -Force
Copy-Item (Join-Path $root 'theory_ru.py') $portable -Force
Copy-Item (Join-Path $root 'theory_en.py') $portable -Force
Copy-Item (Join-Path $root 'wordview.py') $portable -Force
Copy-Item (Join-Path $root 'explain.py') $portable -Force
Copy-Item (Join-Path $root 'updater.py') $portable -Force
Copy-Item (Join-Path $root 'selfcheck.py') $portable -Force
Copy-Item (Join-Path $root 'shots.py') $portable -Force
foreach ($f in 'LICENSE','LICENSE-CONTENT.md','THIRD_PARTY_NOTICES.md') { Copy-Item (Join-Path $root $f) $portable -Force }
Copy-Item (Join-Path $root 'i18n.py') $portable -Force
Copy-Item (Join-Path $root 'locales') $portable -Recurse -Force

$bat = @'
@echo off
cd /d "%~dp0"
set "SSL_CERT_FILE=%~dp0runtime\Lib\site-packages\certifi\cacert.pem"
rem Self-test first (visible console), then start the window without a console.
runtime\python.exe -c "import PySide6.QtWidgets, app, generators, content, teacher, secret_store, prompts, theory_ru, wordview, explain, updater, theory_en, i18n, locales.en"
if errorlevel 1 (
  echo.
  echo Startup failed - see the error above.
  pause
  exit /b 1
)
start "" runtime\pythonw.exe app.py
'@
Set-Content -Path (Join-Path $portable 'LatviesuTrenins.bat') -Value $bat -Encoding ascii

$diag = @'
@echo off
cd /d "%~dp0"
title Latviesu trenins - diagnostics
set "SSL_CERT_FILE=%~dp0runtime\Lib\site-packages\certifi\cacert.pem"
echo Running the self-check on a COPY of your data (your progress is not changed). Please wait...
echo.
runtime\python.exe selfcheck.py
echo.
echo If errors are shown above, send me this text. Errors that happen while using the program are saved in:
echo %APPDATA%\LatviesuTrenins\error.log
pause
'@
Set-Content -Path (Join-Path $portable 'Diagnose.bat') -Value $diag -Encoding ascii

$readme = @'
LATVIESU TRENIŅŠ — PORTABLE

Запуск:
  двойной клик по LatviesuTrenins.bat

Python или PySide6 в Windows устанавливать НЕ требуется.
Всё необходимое находится внутри папки portable.

Интернет-функции:
  - Tēzaurs API
  - Latvian morphology API
  - Letonika: локальный анализатор одной пользовательской страницы + кнопка открытия источника
  - AI-проверка через API временно отключена (бесплатный путь: кнопка «Скопировать запрос» и вставка в чат)

Если что-то не работает:
  двойной клик по Diagnose.bat — проверка программы на копии твоих данных; текст ошибки можно прислать разработчику.
  Ошибки во время работы записываются в %APPDATA%\LatviesuTrenins\error.log

Программа хранит прогресс пользователя в %APPDATA%\LatviesuTrenins\.
'@
Set-Content -Path (Join-Path $portable 'README.txt') -Value $readme -Encoding utf8

Write-Host ''
Write-Host 'DONE.' -ForegroundColor Green
Write-Host "Portable folder: $portable"
Write-Host "Run: $portable\LatviesuTrenins.bat"
