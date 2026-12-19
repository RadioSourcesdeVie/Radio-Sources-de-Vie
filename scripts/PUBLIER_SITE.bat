@echo off
cd /d "%~dp0.."
echo === Publication du site (push GitHub) ===
"C:\Program Files\Git\bin\bash.exe" -c "cd '/d/Radio Sources De Vie' && git pull origin main --no-edit && git add -A && git commit -m 'Publication site Rezime Creole' ; git push origin main"
echo.
echo Termine. Le site radiosourcesdevie.org va se mettre a jour dans 1-2 minutes.
pause
