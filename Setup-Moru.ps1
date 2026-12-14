param([switch]$Voice)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (Get-Command py -ErrorAction SilentlyContinue) {
    py -3.12 -m venv .venv
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    python -m venv .venv
} else {
    throw 'Install Python 3.12 x64 from python.org, or use the portable build.'
}
if ($LASTEXITCODE -ne 0) { throw 'Could not create the Moru virtual environment.' }
$morupython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
& $morupython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Could not install the Moru dependencies.' }
if ($Voice) {
    & $morupython -m pip install -r requirements-voice.txt
    if ($LASTEXITCODE -ne 0) { throw 'Could not install the voice dependencies.' }
}

