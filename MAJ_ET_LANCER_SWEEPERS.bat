@echo off
cd /d "D:\Radio Sources De Vie"
echo MAJ edge-tts %date% %time% > "_backups_claude\test_sweepers.txt"
"C:\Users\avena\AppData\Local\Programs\Python\Python311\python.exe" -m pip install -U edge-tts >> "_backups_claude\test_sweepers.txt" 2>&1
"C:\Program Files\Git\bin\bash.exe" scripts/run_sweepers.sh >> "_backups_claude\test_sweepers.txt" 2>&1
echo ===== FIN %date% %time% ===== >> "_backups_claude\test_sweepers.txt"
