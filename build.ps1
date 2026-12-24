$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root
python -m pip install -r requirements.txt
python -m pytest -q
python -m PyInstaller --noconfirm --clean --windowed --name ContextPill --collect-all pywinauto --collect-all comtypes --collect-all pystray run_contextpill.py
Write-Host "Built: $root\dist\ContextPill\ContextPill.exe"

