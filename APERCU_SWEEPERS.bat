@echo off
cd /d "D:\Radio Sources De Vie"
echo Apercu sweepers %date% %time% > "_backups_claude\apercu_sweepers.txt"
"C:\Program Files\Git\bin\bash.exe" APERCU_SWEEPERS.sh >> "_backups_claude\apercu_sweepers.txt" 2>&1
echo ===== FIN ===== >> "_backups_claude\apercu_sweepers.txt"
