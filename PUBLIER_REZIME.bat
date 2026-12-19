@echo off
cd /d "%~dp0"
set "LOG=_backups_claude\publier_log.txt"
where git >nul 2>&1
if errorlevel 1 set "PATH=%PATH%;C:\Program Files\Git\cmd"
echo ===== %date% %time% > "%LOG%"
if exist ".git\HEAD.lock" (
  echo Verrou HEAD.lock supprime >> "%LOG%"
  del /f ".git\HEAD.lock"
)
if exist ".git\index.lock" (
  echo Verrou index.lock supprime >> "%LOG%"
  del /f ".git\index.lock"
)
git status --short -b >> "%LOG%" 2>&1
git add -A >> "%LOG%" 2>&1
git commit -m "Nouvelles + Rezime kreyol (rattrapage)" >> "%LOG%" 2>&1
git pull --rebase --autostash origin main >> "%LOG%" 2>&1
git push origin main >> "%LOG%" 2>&1
echo ----- fin, code %errorlevel% >> "%LOG%"
git log -1 --oneline >> "%LOG%" 2>&1
git status -sb >> "%LOG%" 2>&1
