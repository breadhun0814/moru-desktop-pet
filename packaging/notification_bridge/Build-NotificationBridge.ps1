param(
    [Parameter(Mandatory = $true)]
    [string] $BuildRoot,
    [string] $MakeAppxExe
)

$ErrorActionPreference = 'Stop'
$build = [IO.Path]::GetFullPath($BuildRoot)
$stage = Join-Path $build 'stage'
$assets = Join-Path $stage 'Assets'
New-Item -ItemType Directory -Path $assets -Force | Out-Null
$framework = Join-Path $env:SystemRoot 'Microsoft.NET\Framework64\v4.0.30319'
$runtimeFacade = Get-ChildItem "$env:SystemRoot\Microsoft.NET\assembly\GAC_MSIL\System.Runtime" -Filter System.Runtime.dll -Recurse |
    Select-Object -First 1 -ExpandProperty FullName
$references = Get-ChildItem "$env:SystemRoot\System32\WinMetadata" -Filter '*.winmd' |
    ForEach-Object { "/r:$($_.FullName)" }

$exe = Join-Path $stage 'MoruNotificationBridge.exe'
$iconPath = Join-Path (Split-Path $PSScriptRoot -Parent) 'Moru.ico'
$compilerArgs = @(
    '/nologo', '/platform:x64', '/target:exe', '/optimize+', '/codepage:65001',
    "/out:$exe", "/win32icon:$iconPath", "/r:$runtimeFacade", '/r:System.Windows.Forms.dll',
    '/r:System.Drawing.dll', '/r:System.Web.Extensions.dll'
) + $references + (Join-Path $PSScriptRoot 'Program.cs')
& "$framework\csc.exe" @compilerArgs
if ($LASTEXITCODE -ne 0) { throw 'Notification bridge compilation failed.' }

Add-Type -AssemblyName System.Drawing
$icon = [Drawing.Icon]::ExtractAssociatedIcon($exe)
try {
    foreach ($logo in @{ 'StoreLogo' = 50; 'Square44x44Logo' = 44; 'Square150x150Logo' = 150 }.GetEnumerator()) {
        $size = [int]$logo.Value
        $image = [Drawing.Bitmap]::new($size, $size)
        try {
            $graphics = [Drawing.Graphics]::FromImage($image)
            try { $graphics.DrawIcon($icon, [Drawing.Rectangle]::new(0, 0, $size, $size)) }
            finally { $graphics.Dispose() }
            $image.Save((Join-Path $assets "$($logo.Key).png"), [Drawing.Imaging.ImageFormat]::Png)
        }
        finally { $image.Dispose() }
    }
}
finally { $icon.Dispose() }

$manifest = Join-Path $stage 'AppxManifest.xml'
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'AppxManifest.xml') -Destination $manifest -Force
if ($MakeAppxExe) {
    & $MakeAppxExe pack /o /d $stage /p (Join-Path $build 'Moru-NotificationBridge-x64.msix')
    if ($LASTEXITCODE -ne 0) { throw 'Notification bridge packaging failed.' }
} else {
    Write-Output $manifest
}
