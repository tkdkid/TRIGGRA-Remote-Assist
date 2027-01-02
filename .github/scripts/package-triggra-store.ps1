param(
    [Parameter(Mandatory)][string]$Payload,
    [Parameter(Mandatory)][string]$OutputDirectory
)
$ErrorActionPreference = 'Stop'
$payload = (Resolve-Path -LiteralPath $Payload).Path
if (-not (Test-Path -LiteralPath (Join-Path $payload 'rustdesk.exe'))) { throw 'Missing native Flutter application' }
if (-not (Test-Path -LiteralPath (Join-Path $payload 'flutter_windows.dll'))) { throw 'Missing Flutter runtime' }
if (-not (Test-Path -LiteralPath (Join-Path $payload 'data\flutter_assets'))) { throw 'Missing Flutter application assets' }
$stage = Join-Path $env:RUNNER_TEMP ('triggra-store-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $stage | Out-Null
Copy-Item -Path (Join-Path $payload '*') -Destination $stage -Recurse -Force
Rename-Item -LiteralPath (Join-Path $stage 'rustdesk.exe') -NewName 'TriggraRemoteAssistStore.exe'
$forbidden = Get-ChildItem -LiteralPath $stage -Recurse -File | Where-Object {
    $_.Extension -in '.sys','.inf','.cat','.msi','.pfx','.p12','.cer' -or
    $_.Name -match '^(deviceinstaller|printer_driver_adapter|RustDeskTempTopMostWindow|rustdesk-portable-packer)' -or
    $_.FullName -match '[\\/]usbmmidd_v2[\\/]|[\\/]drivers[\\/]'
}
if ($forbidden) { throw ("Unexpected driver, installer or certificate: " + ($forbidden.FullName -join ', ')) }
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Copy-Item -LiteralPath (Join-Path $repo 'store\AppxManifest.xml') -Destination (Join-Path $stage 'AppxManifest.xml')
Copy-Item -LiteralPath (Join-Path $repo 'LICENCE') -Destination (Join-Path $stage 'LICENSE.txt')
Copy-Item -LiteralPath (Join-Path $repo 'store\README.md') -Destination (Join-Path $stage 'Remote Assist Store Pilot.txt')
$assets = Join-Path $stage 'Assets'
New-Item -ItemType Directory -Path $assets | Out-Null
Add-Type -AssemblyName System.Drawing
foreach ($logo in @(@{Name='StoreLogo.png';Size=50}, @{Name='Square44x44Logo.png';Size=44}, @{Name='Square150x150Logo.png';Size=150})) {
    $size = [int]$logo.Size
    $bmp = [System.Drawing.Bitmap]::new($size,$size)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.Clear([System.Drawing.ColorTranslator]::FromHtml('#101823'))
    $pen = [System.Drawing.Pen]::new([System.Drawing.ColorTranslator]::FromHtml('#42EA9B'), [single]($size * 0.055))
    # Original simple display-and-stand icon, independent of the existing TRIGGRA app.
    $g.DrawRectangle($pen,[single]($size*.19),[single]($size*.22),[single]($size*.62),[single]($size*.44))
    $g.DrawLine($pen,[single]($size*.5),[single]($size*.66),[single]($size*.5),[single]($size*.79))
    $g.DrawLine($pen,[single]($size*.35),[single]($size*.79),[single]($size*.65),[single]($size*.79))
    $g.DrawLine($pen,[single]($size*.32),[single]($size*.44),[single]($size*.52),[single]($size*.44))
    $g.DrawLine($pen,[single]($size*.52),[single]($size*.44),[single]($size*.45),[single]($size*.36))
    $g.DrawLine($pen,[single]($size*.52),[single]($size*.44),[single]($size*.45),[single]($size*.52))
    $bmp.Save((Join-Path $assets $logo.Name),[System.Drawing.Imaging.ImageFormat]::Png)
    $pen.Dispose(); $g.Dispose(); $bmp.Dispose()
}
$kits = Join-Path ${env:ProgramFiles(x86)} 'Windows Kits\10\bin'
$makeappx = Get-ChildItem -Path (Join-Path $kits '*\x64\makeappx.exe') -File |
    Sort-Object { [version]$_.Directory.Parent.Name } -Descending | Select-Object -First 1
if (-not $makeappx) { throw 'Windows SDK MakeAppx.exe not found' }
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
$out = (Resolve-Path $OutputDirectory).Path
$package = Join-Path $out 'TRIGGRA-Remote-Assist-0.1.02-Store-x64-UNSIGNED.msix'
& $makeappx.FullName pack /d $stage /p $package /o
if ($LASTEXITCODE -ne 0) { throw 'MSIX packaging failed' }
$unpacked = Join-Path $env:RUNNER_TEMP ('triggra-verify-' + [guid]::NewGuid().ToString('N'))
& $makeappx.FullName unpack /p $package /d $unpacked /o
if ($LASTEXITCODE -ne 0) { throw 'MSIX verification unpack failed' }
[xml]$m = Get-Content -LiteralPath (Join-Path $unpacked 'AppxManifest.xml') -Raw
if ($m.Package.Identity.Name -ne 'DJSteve74.TRIGGRARemoteAssist' -or
    $m.Package.Identity.Publisher -ne 'CN=1C87D8F2-934B-44C1-B64D-9FA1CCF67125' -or
    $m.Package.Identity.Version -ne '1.0.2.0') { throw 'Incorrect Store identity' }
if (Test-Path -LiteralPath (Join-Path $unpacked 'AppxSignature.p7x')) { throw 'Unexpected signature; this is a Store submission package only' }
$hash = (Get-FileHash -LiteralPath $package -Algorithm SHA256).Hash
"$hash  $([IO.Path]::GetFileName($package))" | Set-Content -LiteralPath (Join-Path $out 'SHA256SUMS.txt') -Encoding ascii
Write-Host 'Store package validated structurally. Microsoft certification and runtime testing still required.'
