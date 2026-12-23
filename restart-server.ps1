# Restart VoxelStudio server (kill ALL instances, relaunch hidden)
$procs = Get-CimInstance Win32_Process -Filter "Name like 'python%'" | Where-Object { $_.CommandLine -like '*VoxelStudio*server.py*' }
foreach ($p in $procs) {
  Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
  Write-Output ("killed " + $p.ProcessId)
}
Start-Sleep -Seconds 1
$py = "C:\Users\Bart\AppData\Local\Programs\Python\Python311\pythonw.exe"
if (-not (Test-Path $py)) { $py = "pythonw.exe" }
Start-Process -FilePath $py -ArgumentList "C:\Projects\VoxelStudio\server.py" -WorkingDirectory "C:\Projects\VoxelStudio" -WindowStyle Hidden
Write-Output "relaunched"