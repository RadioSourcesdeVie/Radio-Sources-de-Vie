@echo off
cd /d "%~dp0"
powershell -NoProfile -Command "Get-ScheduledTask -TaskName 'RSDV_*' | ForEach-Object { $i = $_ | Get-ScheduledTaskInfo; $p=$_.Principal; $s=$_.Settings; '{0} | derniere={1} | resultat={2} | prochaine={3} | user={4} | logon={5} | batterieStop={6} | disallowBatt={7} | startWhenAvail={8}' -f $_.TaskName,$i.LastRunTime,$i.LastTaskResult,$i.NextRunTime,$p.UserId,$p.LogonType,$s.StopIfGoingOnBatteries,$s.DisallowStartIfOnBatteries,$s.StartWhenAvailable }" > _backups_claude\diag_taches2.txt 2>&1
echo ---- >> _backups_claude\diag_taches2.txt
powershell -NoProfile -Command "Get-WinEvent -FilterHashtable @{LogName='Microsoft-Windows-TaskScheduler/Operational'; StartTime=(Get-Date).AddDays(-8)} -MaxEvents 40 -ErrorAction SilentlyContinue | Select-Object TimeCreated,Id,Message | Format-List" >> _backups_claude\diag_taches2.txt 2>&1
