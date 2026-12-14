param(
    [Parameter(Mandatory = $true)]
    [string]$PythonExe,
    [string]$BuildRoot = (Join-Path $PSScriptRoot '.build'),
    [string]$NaturalVoiceModel
)

$ErrorActionPreference = 'Stop'
$PythonExe = (Resolve-Path -LiteralPath $PythonExe).Path
$BuildRoot = [System.IO.Path]::GetFullPath($BuildRoot)
New-Item -ItemType Directory -Path $BuildRoot -Force | Out-Null
$env:PYINSTALLER_CONFIG_DIR = Join-Path $BuildRoot 'pyinstaller-cache'
$dist = Join-Path $BuildRoot 'dist'
if ($NaturalVoiceModel) {
    $env:MORU_BUNDLE_NATURAL_VOICE = (Resolve-Path -LiteralPath $NaturalVoiceModel).Path
}
& $PythonExe -m PyInstaller --noconfirm --workpath (Join-Path $BuildRoot 'obj') --distpath $dist (Join-Path $PSScriptRoot 'packaging\Moru.spec')
if ($LASTEXITCODE -ne 0) { throw 'Moru packaging failed.' }

