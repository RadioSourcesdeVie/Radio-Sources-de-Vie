@echo off
cd /d "D:\Radio Sources De Vie"
echo Sweepers %date% %time% > "_backups_claude\test_sweepers.txt"
"C:\Program Files\Git\bin\bash.exe" scripts/run_sweepers.sh >> "_backups_claude\test_sweepers.txt" 2>&1
echo ===== FIN %date% %time% ===== >> "_backups_claude\test_sweepers.txt"
