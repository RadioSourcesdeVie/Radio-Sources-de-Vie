@echo off
cd /d "%~dp0"
if not exist _backups_claude mkdir _backups_claude
del _backups_claude\diag_taches.txt >nul 2>&1
for %%T in (RSDV_News_06 RSDV_News_11 RSDV_News_15 RSDV_News_17 RSDV_Priere_Matin_13 RSDV_BulletinSoir_18 RSDV_Resume_Creole_Vendredi RSDV_Sync_RadioDJ) do (
  echo ===== %%T >> _backups_claude\diag_taches.txt
  schtasks /query /tn "%%T" /v /fo LIST | findstr /i "TaskName Last.Run Last.Result Next.Run Run.As.User Logon.Mode Power.Management Status" >> _backups_claude\diag_taches.txt 2>&1
)
echo. >> _backups_claude\diag_taches.txt
echo ===== Veille/batterie >> _backups_claude\diag_taches.txt
powercfg /query SCHEME_CURRENT SUB_SLEEP | findstr /i "Setting.Index.Name Current.AC Current.DC" >> _backups_claude\diag_taches.txt 2>&1
echo Termine.
