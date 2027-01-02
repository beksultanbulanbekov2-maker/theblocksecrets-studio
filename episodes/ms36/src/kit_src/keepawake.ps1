# Keeps Windows from going to sleep while the MS36 render runs. Changes no settings; stops when the flag file is gone
# or when no Blender has been running for 15 minutes.
param([string]$Flag)
$sig = '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);'
$k = Add-Type -MemberDefinition $sig -Name 'Pwr' -Namespace 'MS36Kit' -PassThru
$last = Get-Date
while (Test-Path -LiteralPath $Flag) {
    [void]$k::SetThreadExecutionState([uint32]2147483649)   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
    if (Get-Process -Name blender -ErrorAction SilentlyContinue) { $last = Get-Date }
    elseif (((Get-Date) - $last).TotalMinutes -gt 15) { break }
    Start-Sleep -Seconds 30
}
[void]$k::SetThreadExecutionState([uint32]2147483648)       # ES_CONTINUOUS (back to normal)
