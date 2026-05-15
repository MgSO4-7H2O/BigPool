Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

pyinstaller `
  --noconsole `
  --onedir `
  --name BigPool `
  --add-data "assets;assets" `
  src\bigpool\main.py

Write-Host "Built: dist\\BigPool\\BigPool.exe"

