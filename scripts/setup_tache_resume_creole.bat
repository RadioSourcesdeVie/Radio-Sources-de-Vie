@echo off
REM Cree la tache planifiee : Rezime Semen nan (Kreyol) - chaque VENDREDI a 05:00
schtasks /create /tn "RSDV_Resume_Creole_Vendredi" /tr "D:\Radio Sources De Vie\scripts\run_resume_creole.bat" /sc weekly /d FRI /st 05:00 /f
echo.
echo Tache creee : RSDV_Resume_Creole_Vendredi (chaque vendredi 05h00)
pause
