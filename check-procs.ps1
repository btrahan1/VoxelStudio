# List all python processes + who owns :5300
Get-CimInstance Win32_Process -Filter "Name like 'python%'" | ForEach-Object {
  Write-Output ("PID " + $_.ProcessId + " :: " + $_.CommandLine)
}
Write-Output "---- port 5300 ----"
Get-NetTCPConnection -LocalPort 5300 -State Listen -ErrorAction SilentlyContinue | ForEach-Object {
  $p = Get-CimInstance Win32_Process -Filter ("ProcessId=" + $_.OwningProcess)
  Write-Output ("PID " + $_.OwningProcess + " :: " + $p.CommandLine)
}