@echo off
cd /d "%~dp0"
for %%I in (.) do set FOLDER=%%~nxI
gh repo view Trilochan31/%FOLDER% >nul 2>&1
if not errorlevel 1 (
  echo.
  echo Repo "%FOLDER%" already exists. Cannot be pushed.
  pause
  exit /b
)
if not exist .gitignore (
  echo .env> .gitignore
  echo node_modules/>> .gitignore
)
if exist .git rmdir /s /q .git
git init
git add .
git commit -m "%FOLDER% first upload"
git branch -M main
gh repo create "%FOLDER%" --public --source=. --remote=origin --push
pause