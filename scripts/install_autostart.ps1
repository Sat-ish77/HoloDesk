<#
Start the HoloDesk daemon automatically when you log in, and restart it if it
crashes. Run once from the repo folder:

    powershell -ExecutionPolicy Bypass -File scripts\install_autostart.ps1

It registers a Scheduled Task that runs in YOUR desktop session (needed to see
and click windows). Remove it with scripts\uninstall_autostart.ps1.
#>
$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot

# Prefer the project's virtualenv; pythonw.exe runs without a console window.
$candidates = @(
    (Join-Path $repo ".venv\Scripts\pythonw.exe"),
    (Join-Path $repo "venv\Scripts\pythonw.exe")
)
$python = $candidates | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $python) {
    $cmd = Get-Command pythonw.exe -ErrorAction SilentlyContinue
    if (-not $cmd) { throw "pythonw.exe not found. Activate your virtualenv or install Python first." }
    $python = $cmd.Source
}

$action = New-ScheduledTaskAction -Execute $python -Argument "`"$repo\run_daemon.py`"" -WorkingDirectory $repo
# Two triggers. "At log on" starts it right away; the one-minute repeat is the
# crash guard: Task Scheduler's own RestartCount only covers a failed START, not
# a process that dies later. While the daemon runs, IgnoreNew makes it a no-op.
$repeat = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 1)
$logon = New-ScheduledTaskTrigger -AtLogOn -User $env:USERNAME
$settings = New-ScheduledTaskSettingsSet `
    -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable `
    -RestartCount 999 -RestartInterval (New-TimeSpan -Minutes 1) `
    -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew

$task = @{ TaskName = "HoloDesk Daemon"; Action = $action; Settings = $settings; Force = $true
           Description = "HoloDesk always-on brain and phone bridge" }
try {
    Register-ScheduledTask @task -Trigger @($logon, $repeat) -ErrorAction Stop | Out-Null
} catch {
    # A log-on trigger needs Administrator on some PCs. The repeat alone still
    # starts it within a minute of logging in.
    Register-ScheduledTask @task -Trigger $repeat -ErrorAction Stop | Out-Null
    Write-Host "Note: no log-on trigger (needs Administrator); it starts within a minute of log on."
}

Start-ScheduledTask -TaskName "HoloDesk Daemon"
Write-Host "Installed. HoloDesk now starts at login using $python"
Write-Host "Log file: $repo\data\holodesk_daemon.log"
