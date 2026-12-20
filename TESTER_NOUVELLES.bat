@echo off
cd /d "D:\Radio Sources De Vie"
echo Test nouvelles %date% %time% > "_backups_claude\test_nouvelles.txt"
"C:\Program Files\Git\bin\bash.exe" scripts/run_news.sh >> "_backups_claude\test_nouvelles.txt" 2>&1
echo ===== FIN %date% %time% ===== >> "_backups_claude\test_nouvelles.txt"
