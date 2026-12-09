@echo off
chcp 65001 >nul
title Radio Sources de Vie - Regenerer le contenu du jour
cd /d "%~dp0"

set "BASH=%ProgramFiles%\Git\bin\bash.exe"
if not exist "%BASH%" set "BASH=%LOCALAPPDATA%\Programs\Git\bin\bash.exe"
if not exist "%BASH%" set "BASH=%ProgramFiles(x86)%\Git\bin\bash.exe"
if not exist "%BASH%" set "BASH=C:\Git\bin\bash.exe"
if not exist "%BASH%" (
  echo [ERREUR] bash.exe introuvable
  pause
  exit /b 1
)

echo.
echo ================================================================
echo   Regeneration : prieres du jour + Journal du Soir
echo   (compter environ 5 a 8 minutes, ne fermez pas la fenetre)
echo ================================================================
echo.

echo --- 1/3 Prieres du matin et du soir ---
"%BASH%" -c "set -a; source .env; set +a; python generate_daily.py --api-key \"$ANTHROPIC_KEY\""
echo.
echo --- 2/3 Journal du Soir ---
"%BASH%" -c "set -a; source .env; set +a; python generate_bulletin_soir.py --api-key \"$ANTHROPIC_KEY\""
echo.

echo --- 3/3 Publication sur le site ---
where git >nul 2>&1
if errorlevel 1 set "PATH=%PATH%;C:\Program Files\Git\cmd"
git add -A
git commit -m "Regeneration contenu du jour (nouvelle cle API)"
git pull --rebase --autostash origin main
git push origin main

echo.
echo ================================================================
echo   TERMINE. Si vous voyez des lignes rouges ou ERREUR plus haut,
echo   prenez une photo de cet ecran et envoyez-la moi.
echo   Sinon : attendez 2 minutes, puis Ctrl + F5 sur le site.
echo ================================================================
echo.
pause
