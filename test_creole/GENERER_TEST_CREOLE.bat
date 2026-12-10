@echo off
cd /d "%~dp0\.."
echo ============================================
echo   Test resume creole - Radio Sources de Vie
echo ============================================
py "test_creole\generer_test_creole.py"
echo.
echo Termine. Le fichier est : test_creole\test_creole_ma_voix.mp3
pause
