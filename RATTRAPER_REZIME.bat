@echo off
chcp 65001 >nul
title Radio Sources de Vie - Rattraper nouvelles + Rezime
cd /d "%~dp0"

set "BASH=%ProgramFiles%\Git\bin\bash.exe"
if not exist "%BASH%" set "BASH=%LOCALAPPDATA%\Programs\Git\bin\bash.exe"
if not exist "%BASH%" (
  echo [ERREUR] bash.exe introuvable
  pause
  exit /b 1
)

echo.
echo ================================================================
echo   Rattrapage : nouvelles + Rezime Nouvel Semen nan
echo   (plusieurs minutes, ne fermez pas la fenetre)
echo ================================================================
echo.

echo --- 0/3 Liste des taches planifiees (pour diagnostic) ---
call "scripts\_lister_taches_rsdv.bat"
echo.

echo --- 1/3 Nouvelles du jour ---
"%BASH%" -c "export PYTHONUTF8=1; set -a; source .env; set +a; python fetch_news.py --api-key \"$ANTHROPIC_KEY\""
echo.

echo --- 2/3 Rezime Kreyol ---
"%BASH%" -c "export PYTHONUTF8=1; set -a; source .env; set +a; python generate_resume_creole.py --api-key \"$ANTHROPIC_KEY\" --force"
echo.

echo --- 3/3 Publication sur le site ---
where git >nul 2>&1
if errorlevel 1 set "PATH=%PATH%;C:\Program Files\Git\cmd"
git add -A
git commit -m "Nouvelles + Rezime kreyol (rattrapage)"
git pull --rebase --autostash origin main
git push origin main

echo.
echo ================================================================
echo   TERMINE. Attendez 2 minutes, puis Ctrl + F5 sur le site.
echo   S'il y a des lignes ERREUR plus haut, envoyez-moi une photo.
echo ================================================================
echo.
pause
