@echo off
rem Portable build WITHOUT GitHub and WITHOUT Inno Setup: a folder / zip with LatviesuTrenins.exe that runs from any place (even a USB stick).
rem Needs only Python 3.13 (python.org). Result: dist_portable\LatviesuTrenins-portable-<version>.zip
setlocal enableextensions
cd /d "%~dp0\.."

where python >nul 2>nul
if errorlevel 1 (
  echo [!] Python not found. Install Python 3.13 from python.org and tick "Add python.exe to PATH".
  goto :fail
)
for /f "delims=" %%v in ('python -c "import re;print(re.search(r\"APP_VERSION='([^']+)'\",open('app.py',encoding='utf-8').read()).group(1))"') do set VER=%%v
echo Version: %VER%

echo.
echo === 1/3  Installing build tools ===
python -m pip install -r requirements-build.txt
if errorlevel 1 goto :fail

echo.
echo === 2/3  Building LatviesuTrenins.exe (PyInstaller) ===
python -m PyInstaller packaging\latviesu.spec --noconfirm --clean
if errorlevel 1 goto :fail

echo.
echo === 3/3  Self-check and zip ===
dist\LatviesuTrenins\LatviesuTrenins.exe --selfcheck=selfcheck.txt
set RC=%errorlevel%
if exist selfcheck.txt type selfcheck.txt
if not "%RC%"=="0" (
  echo [!] Self-check of the built program failed, exit code %RC%
  goto :fail
)
echo Portable mode: user data is kept in the data folder next to the exe.> dist\LatviesuTrenins\portable.txt
if not exist dist_portable mkdir dist_portable
powershell -NoProfile -Command "Compress-Archive -Path 'dist\LatviesuTrenins' -DestinationPath 'dist_portable\LatviesuTrenins-portable-%VER%.zip' -Force"
if errorlevel 1 goto :fail

echo.
echo Done: dist_portable\LatviesuTrenins-portable-%VER%.zip
echo Unzip anywhere and run LatviesuTrenins.exe. Progress is stored in the "data" folder next to it.
endlocal
pause
exit /b 0

:fail
echo.
echo *** Build stopped because of an error (see above). ***
endlocal
pause
exit /b 1
