@echo off
cd /d "%~dp0.."
echo ============================================
echo   TEST Rezime Creole avec SONNET (force)
echo ============================================
for /f "tokens=2 delims==" %%k in ('findstr /b "ANTHROPIC_KEY" .env') do set ANTHROPIC_KEY=%%k
py generate_resume_creole.py --api-key %ANTHROPIC_KEY% --force
echo.
echo Termine. Ecoute : audio\resume_creole\2026-12-11.mp3
echo Lis le texte : content\resume_creole\2026-12-11.txt
pause
