# PowerShell test script for Windows
$env:FLASK_ENV = 'development'
$proc = Start-Process -NoNewWindow -FilePath 'python' -ArgumentList 'app.py' -PassThru
Start-Sleep -Seconds 2
Write-Host "Server started (pid $($proc.Id))"
Invoke-RestMethod -Uri 'http://127.0.0.1:5000/api/tasks' -Method Get | ConvertTo-Json
Invoke-RestMethod -Uri 'http://127.0.0.1:5000/api/tasks' -Method Post -Body (@{name='test add'; deadline=$null} | ConvertTo-Json) -ContentType 'application/json' | ConvertTo-Json
Invoke-RestMethod -Uri 'http://127.0.0.1:5000/api/tasks' -Method Get | ConvertTo-Json
# Stop process
$proc | Stop-Process