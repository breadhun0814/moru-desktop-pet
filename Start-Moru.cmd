@echo off
setlocal
cd /d "%~dp0"
if exist "%~dp0runtime\pythonw.exe" (
  start "" "%~dp0runtime\pythonw.exe" -m moru %*
  exit /b
)
if exist "%~dp0.venv\Scripts\pythonw.exe" (
  start "" "%~dp0.venv\Scripts\pythonw.exe" -m moru %*
  exit /b
)
echo Set up the source environment as described in README.md, or download Moru-Windows-x64.exe from GitHub Releases.
pause

