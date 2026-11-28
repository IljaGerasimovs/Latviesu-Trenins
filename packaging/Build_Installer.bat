@echo off
rem Local build of the Windows installer WITHOUT GitHub. Run from anywhere: double-click or from cmd.
rem Needs: Python 3.13 (python.org), Inno Setup 6 (jrsoftware.org/isinfo.php). Result: dist_installer\LatviesuTrenins-Setup-<version>.exe
setlocal enableextensions
cd /d "%~dp0\.."

where python >nul 2>nul
if errorlevel 1 (
  echo [!] Python not found. Install Python 3.13 from python.org and tick "Add python.exe to PATH".
  goto :fail
)

for /f "delims=" %%v in ('python -c "import re;print(re.search(r\"APP_VERSION='([^']+)'\",open('app.py',encoding='utf-8').read()).group(1))"') do set VER=%%v
if "%VER%"=="" (
  echo [!] Could not read APP_VERSION from app.py
  goto :fail
)
echo Version: %VER%

echo.
echo === 1/5  Installing build tools (PyInstaller, PySide6) ===
python -m pip install -r requirements-build.txt
if errorlevel 1 goto :fail

echo.
echo === 2/5  Tests ===
set QT_QPA_PLATFORM=offscreen
python -m unittest discover -s . -p "test_*.py"
if errorlevel 1 (
  echo [!] Tests failed. Fix them first or run the steps below by hand.
  goto :fail
)

echo.
echo === 3/5  Building the program (PyInstaller) ===
python -m PyInstaller packaging\latviesu.spec --noconfirm --clean
if errorlevel 1 goto :fail

echo.
echo === 4/5  Smoke test of the built program (opens every page without a window) ===
dist\LatviesuTrenins\LatviesuTrenins.exe --selfcheck=selfcheck.txt
set RC=%errorlevel%
if exist selfcheck.txt type selfcheck.txt
if not "%RC%"=="0" (
  echo [!] Self-check of the built program failed, exit code %RC%
  goto :fail
)

echo.
echo === 5/5  Installer (Inno Setup) ===
set ISCC=
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe
if exist "%LocalAppData%\Programs\Inno Setup 6\ISCC.exe" set ISCC=%LocalAppData%\Programs\Inno Setup 6\ISCC.exe
if "%ISCC%"=="" (
  echo [!] Inno Setup 6 not found. The program itself is ready in dist\LatviesuTrenins ^(zip that folder to share it^).
  echo     To get a Setup.exe, install Inno Setup 6 and run this file again.
  goto :done
)
"%ISCC%" /DAppVersion=%VER% packaging\installer.iss
if errorlevel 1 goto :fail

echo.
echo Done: dist_installer\LatviesuTrenins-Setup-%VER%.exe
echo.
echo To let installed copies see new versions WITHOUT GitHub: upload the Setup.exe to any site or cloud with a direct https link,
echo put next to it a file latest.json like
echo     {"version": "%VER%", "url": "https://your-site/LatviesuTrenins-Setup-%VER%.exe", "notes": "what is new"}
echo and put the link to latest.json into UPDATE_URL in updater.py before building.
:done
endlocal
pause
exit /b 0

:fail
echo.
echo *** Build stopped because of an error (see above). ***
endlocal
pause
exit /b 1
