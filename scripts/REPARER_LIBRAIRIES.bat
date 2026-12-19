@echo off
echo ============================================
echo   Mise a jour des librairies Python RSDV
echo   (repare le conflit anthropic / httpx)
echo ============================================
py -m pip install --upgrade "anthropic>=0.40" "httpx>=0.27" "google-genai" pymysql
echo.
echo Termine. Les librairies sont a jour.
pause
