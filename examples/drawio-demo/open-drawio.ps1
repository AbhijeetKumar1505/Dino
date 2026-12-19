# Opens draw.io in a throwaway Chrome profile (no tabs, bookmarks or accounts),
# maximized on the primary monitor. Closes an earlier demo window first.
param(
    [string]$Chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe',
    [string]$ProfileDir = (Join-Path $env:TEMP 'dino-drawio-demo-profile')
)

Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" |
    Where-Object { $_.CommandLine -like "*--user-data-dir=$ProfileDir*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Milliseconds 800
# Start from an empty profile every time, so no restore prompt or history appears.
if (Test-Path $ProfileDir) { Remove-Item -Recurse -Force $ProfileDir -ErrorAction SilentlyContinue }
New-Item -ItemType Directory -Force -Path $ProfileDir | Out-Null

$arguments = @("--user-data-dir=$ProfileDir", '--no-first-run', '--no-default-browser-check',
    '--disable-sync', '--disable-features=Translate', '--window-position=0,0',
    '--start-maximized', '--app=https://app.diagrams.net/?splash=0')
Start-Process -FilePath $Chrome -ArgumentList $arguments | Out-Null

Add-Type -Namespace DinoDemo -Name Win -MemberDefinition @'
[DllImport("user32.dll")] public static extern bool ShowWindow(System.IntPtr h, int cmd);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(System.IntPtr h);
'@
$deadline = (Get-Date).AddSeconds(30)
do {
    Start-Sleep -Milliseconds 500
    $window = Get-Process chrome -ErrorAction SilentlyContinue |
        Where-Object { $_.MainWindowTitle -like 'Untitled Diagram*' } | Select-Object -First 1
} until ($window -or (Get-Date) -gt $deadline)
if (-not $window) { throw 'draw.io did not open within 30 seconds' }
[void][DinoDemo.Win]::ShowWindow($window.MainWindowHandle, 3)
[void][DinoDemo.Win]::SetForegroundWindow($window.MainWindowHandle)
Start-Sleep -Seconds 2
"draw.io ready: $($window.MainWindowTitle)"
