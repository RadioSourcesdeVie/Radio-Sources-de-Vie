@echo off
cd /d "%~dp0\.."
echo ============================================
echo   Rezime Kreyol Semen nan - Radio Sources de Vie
echo ============================================
for /f "tokens=2 delims==" %%k in ('findstr /b "ANTHROPIC_KEY" .env') do set ANTHROPIC_KEY=%%k
py generate_resume_creole.py --api-key %ANTHROPIC_KEY%
echo.
echo Termine. Fichiers: content\resume_creole\  et  audio\resume_creole\
pause
