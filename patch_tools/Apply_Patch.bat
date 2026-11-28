@echo off
setlocal
set "HERE=%~dp0"
cd /d "%HERE%"
title Latviesu trenins - PATCH
echo ==============================================
echo   Latviesu trenins - PATCH installer
echo ==============================================
if not exist "%HERE%files\app.py" goto no_files
set "TARGET=%~1"
if defined TARGET goto have_target
echo.
echo Drag the program folder onto this file, or type its full path and press Enter.
echo This is the folder with LatviesuTrenins.bat (usually ...\portable) - or the folder that contains it.
set /p "TARGET=Path: "
:have_target
set "TARGET=%TARGET:"=%"
if not defined TARGET goto no_target
if "%TARGET:~-1%"=="\" set "TARGET=%TARGET:~0,-1%"
if not exist "%TARGET%\" goto no_folder
set "PYEXE="
if exist "%TARGET%\runtime\python.exe" set "PYEXE=%TARGET%\runtime\python.exe"
if defined PYEXE goto run
if exist "%TARGET%\portable\runtime\python.exe" set "PYEXE=%TARGET%\portable\runtime\python.exe"
if defined PYEXE goto run
for /d %%D in ("%TARGET%\*") do if exist "%%~D\portable\runtime\python.exe" set "PYEXE=%%~D\portable\runtime\python.exe"
if defined PYEXE goto run
python -c "import sys" >nul 2>&1
if not errorlevel 1 set "PYEXE=python"
if defined PYEXE goto run
goto no_python

:run
echo.
echo Using Python: %PYEXE%
"%PYEXE%" "%HERE%apply_patch.py" "%TARGET%"
set "RC=%ERRORLEVEL%"
if not "%RC%"=="0" goto failed
echo.
pause
exit /b 0

:failed
echo.
echo The patch was NOT applied (or it was rolled back, the old program is untouched).
echo Please send me the text above or the file patch_log.txt from this folder.
pause
exit /b 1

:no_files
echo.
echo ERROR: the folder "files" is missing next to this file.
echo You probably started Apply_Patch.bat from inside the zip archive.
echo Right-click the zip, choose "Extract All", and run Apply_Patch.bat from the extracted folder.
pause
exit /b 1

:no_target
echo.
echo ERROR: no folder was given.
pause
exit /b 1

:no_folder
echo.
echo ERROR: that folder does not exist. Check the path.
pause
exit /b 1

:no_python
echo.
echo ERROR: could not find Python. The program folder must contain runtime\python.exe
echo (it is created by Make_Portable.bat). Point the installer at that folder.
pause
exit /b 1
