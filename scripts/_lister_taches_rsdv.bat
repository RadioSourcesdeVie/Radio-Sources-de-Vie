@echo off
cd /d "%~dp0.."
schtasks /query /fo LIST /v | findstr /i "TaskName Task_To_Run Scheduled_Task_State Start_Time Schedule RSDV News Meteo Resume Bulletin Priere Spirituel Sweeper Liste Musique Prayer Sermon Temoignage" > _backups_claude\taches_actuelles.txt 2>&1
echo Liste exportee dans _backups_claude\taches_actuelles.txt
