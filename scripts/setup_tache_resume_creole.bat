@echo off
REM Cree la tache planifiee : Rezime Semen nan (Kreyol) - chaque VENDREDI a 17:00
schtasks /create /tn "RSDV_Resume_Creole_Vendredi" /tr "D:\Radio Sources De Vie\scripts\run_resume_creole.bat" /sc weekly /d FRI /st 17:00 /f
echo.
echo Tache creee : RSDV_Resume_Creole_Vendredi (chaque vendredi 17h00)
pause
