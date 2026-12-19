@echo off
cd /d "%~dp0.."
schtasks /query /fo LIST /v | findstr /i "TaskName Task_To_Run" > _backups_claude\verif_chemins.txt 2>&1
echo Export termine.
