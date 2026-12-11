@echo off
REM ============================================================
REM  REPARER_TOUTES_TACHES.bat  (version complete)
REM  Nettoie doublons + chemins C:\ casses, recree TOUT vers D:\
REM  -> Clic droit > Executer en tant qu'ADMINISTRATEUR
REM ============================================================
set BASE=D:\Radio Sources De Vie\scripts
set RACINE=D:\Radio Sources De Vie

echo === Suppression de TOUTES les anciennes taches RSDV ===
schtasks /delete /tn "RSDV Priere du matin 13h" /f 2>nul
schtasks /delete /tn "RSDV Priere matin 13h" /f 2>nul
schtasks /delete /tn "RSDV_BulletinSoir_18" /f 2>nul
schtasks /delete /tn "RSDV_Liste_Musique" /f 2>nul
schtasks /delete /tn "RSDV_Meteo_05" /f 2>nul
schtasks /delete /tn "RSDV_Meteo_07" /f 2>nul
schtasks /delete /tn "RSDV_Meteo_10" /f 2>nul
schtasks /delete /tn "RSDV_Meteo_12" /f 2>nul
schtasks /delete /tn "RSDV_Meteo_14" /f 2>nul
schtasks /delete /tn "RSDV_Meteo_17" /f 2>nul
schtasks /delete /tn "RSDV_News_06" /f 2>nul
schtasks /delete /tn "RSDV_News_11" /f 2>nul
schtasks /delete /tn "RSDV_News_15" /f 2>nul
schtasks /delete /tn "RSDV_News_17" /f 2>nul
schtasks /delete /tn "RSDV_Spirituel_05" /f 2>nul
schtasks /delete /tn "RSDV_Sync_RadioDJ" /f 2>nul
schtasks /delete /tn "RSDV_Resume_Creole_Vendredi" /f 2>nul

echo.
echo === Recreation propre vers D:\ ===

REM --- NEWS : 06h, 11h, 15h, 17h ---
schtasks /create /tn "RSDV_News_06" /tr "%BASE%\run_news.bat" /sc daily /st 06:00 /f
schtasks /create /tn "RSDV_News_11" /tr "%BASE%\run_news.bat" /sc daily /st 11:00 /f
schtasks /create /tn "RSDV_News_15" /tr "%BASE%\run_news.bat" /sc daily /st 15:00 /f
schtasks /create /tn "RSDV_News_17" /tr "%BASE%\run_news.bat" /sc daily /st 17:00 /f

REM --- METEO : 05h, 10h, 14h, 17h (4 fois, comme a l'origine) ---
schtasks /create /tn "RSDV_Meteo_05" /tr "%BASE%\run_meteo.bat" /sc daily /st 05:00 /f
schtasks /create /tn "RSDV_Meteo_10" /tr "%BASE%\run_meteo.bat" /sc daily /st 10:00 /f
schtasks /create /tn "RSDV_Meteo_14" /tr "%BASE%\run_meteo.bat" /sc daily /st 14:00 /f
schtasks /create /tn "RSDV_Meteo_17" /tr "%BASE%\run_meteo.bat" /sc daily /st 17:00 /f

REM --- MUSIQUE : 04h ---
schtasks /create /tn "RSDV_Liste_Musique" /tr "%BASE%\generer_liste_auto.bat" /sc daily /st 04:00 /f

REM --- PRIERE MATIN : 13h (doublon supprime) ---
schtasks /create /tn "RSDV_Priere_Matin_13" /tr "%RACINE%\lancer_priere_matin.bat" /sc daily /st 13:00 /f

REM --- SPIRITUEL : 05h ---
schtasks /create /tn "RSDV_Spirituel_05" /tr "%BASE%\run_spirituel.bat" /sc daily /st 05:00 /f

REM --- BULLETIN SOIR : 18h, Lundi-Vendredi ---
schtasks /create /tn "RSDV_BulletinSoir_18" /tr "%BASE%\run_bulletin_soir.bat" /sc weekly /d MON,TUE,WED,THU,FRI /st 18:00 /f

REM --- SYNC RADIODJ : toutes les heures ---
schtasks /create /tn "RSDV_Sync_RadioDJ" /tr "%BASE%\sync_radiodj.bat" /sc hourly /f

REM --- RESUME CREOLE : VENDREDI 17h00 ---
schtasks /create /tn "RSDV_Resume_Creole_Vendredi" /tr "%BASE%\run_resume_creole.bat" /sc weekly /d FRI /st 17:00 /f

REM --- SWEEPERS : conserve, chemin repare vers D:\ (Lundi 03h) ---
schtasks /create /tn "RSDV_Sweepers" /tr "%BASE%\run_sweepers.bat" /sc weekly /d MON /st 03:00 /f

echo.
echo ============================================================
echo  TERMINE. Taches propres, toutes vers D:\
echo  News    : 06h, 11h, 15h, 17h
echo  Meteo   : 05h, 10h, 14h, 17h
echo  Musique : 04h
echo  Priere matin : 13h    Spirituel : 05h
echo  Bulletin Soir: 18h (Lun-Ven)
echo  Sync RadioDJ : toutes les heures
echo  Resume Creole: VENDREDI 17h
echo  Sweepers : Lundi 03h (conserve)
echo ============================================================
pause
