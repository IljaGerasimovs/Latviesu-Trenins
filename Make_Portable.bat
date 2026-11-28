@echo off
cd /d %~dp0
powershell -ExecutionPolicy Bypass -File "%~dp0make_portable_windows.ps1"
pause
