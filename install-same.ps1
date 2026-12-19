$ErrorActionPreference = "Stop"
$taskName = "SAME Local Server"
$python = Join-Path $PSScriptRoot ".venv\Scripts\pythonw.exe"
if (!(Test-Path -LiteralPath $python)) {throw "Run setup-windows.bat first."}
$account = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$principal = New-ScheduledTaskPrincipal -UserId $account -LogonType Interactive -RunLevel Limited
$action = New-ScheduledTaskAction -Execute $python -Argument "-X utf8 -m backend.autostart" -WorkingDirectory $PSScriptRoot
$login = New-ScheduledTaskTrigger -AtLogOn -User $account
$settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) {
    Set-ScheduledTask -TaskName $taskName -Action $action -Trigger $login -Settings $settings -Principal $principal
} else {
    Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $login -Settings $settings -Principal $principal
}
