@echo off
chcp 65001 >nul
title Radio Sources de Vie - Reparer les taches planifiees
set "BASE=D:\Radio Sources De Vie\scripts"
set "RACINE=D:\Radio Sources De Vie"
set "LOG=%RACINE%\_backups_claude\reparer_taches_log.txt"
echo ===== %date% %time% > "%LOG%"

call :creer RSDV_News_06 "%BASE%\run_news.bat" DAILY 06:00
call :creer RSDV_News_11 "%BASE%\run_news.bat" DAILY 11:00
call :creer RSDV_News_15 "%BASE%\run_news.bat" DAILY 15:00
call :creer RSDV_News_17 "%BASE%\run_news.bat" DAILY 17:00
call :creer RSDV_Meteo_05 "%BASE%\run_meteo.bat" DAILY 05:00
call :creer RSDV_Meteo_10 "%BASE%\run_meteo.bat" DAILY 10:00
call :creer RSDV_Meteo_14 "%BASE%\run_meteo.bat" DAILY 14:00
call :creer RSDV_Meteo_17 "%BASE%\run_meteo.bat" DAILY 17:00
call :creer RSDV_Liste_Musique "%BASE%\generer_liste_auto.bat" DAILY 04:00
call :creer RSDV_Priere_Matin_13 "%RACINE%\lancer_priere_matin.bat" DAILY 13:00
call :creer RSDV_Spirituel_05 "%BASE%\run_spirituel.bat" DAILY 05:00
call :creerw RSDV_Resume_Creole_Vendredi "%BASE%\run_resume_creole.bat" FRI 17:00
call :creerw RSDV_Sweepers "%BASE%\run_sweepers.bat" MON 03:00
schtasks /delete /tn "RSDV_Sync_RadioDJ" /f >>"%LOG%" 2>&1
schtasks /create /tn "RSDV_Sync_RadioDJ" /tr "\"%BASE%\sync_radiodj.bat\"" /sc hourly /f >>"%LOG%" 2>&1

echo.
echo === Etat final ===
schtasks /query /fo TABLE | findstr /i "RSDV"
echo.
echo Journal : %LOG%
echo Si vous voyez ERREUR plus haut, envoyez-moi une photo.
pause
exit /b 0

:creer
schtasks /delete /tn "%~1" /f >>"%LOG%" 2>&1
schtasks /create /tn "%~1" /tr "\"%~2\"" /sc %~3 /st %~4 /f >>"%LOG%" 2>&1
if errorlevel 1 echo ERREUR sur %~1
goto :eof

:creerw
schtasks /delete /tn "%~1" /f >>"%LOG%" 2>&1
schtasks /create /tn "%~1" /tr "\"%~2\"" /sc weekly /d %~3 /st %~4 /f >>"%LOG%" 2>&1
if errorlevel 1 echo ERREUR sur %~1
goto :eof
