[CmdletBinding()]
param(
    [string]$Version,
    [string]$CyInstallerDir,
    [string]$AppDir,
    [string]$BuildDir,
    [string]$ReleaseDir,
    [string]$Previous,
    [string]$Changelog,
    [switch]$Offline,
    [switch]$Checks,
    [switch]$NoWebSetup
)
$ErrorActionPreference = 'Stop'
$projectRoot = Split-Path $PSScriptRoot -Parent
if (-not $Version) { $Version = (Get-Content (Join-Path $projectRoot 'native/APP_VERSION') -Raw).Trim() }
if ($Version -notmatch '^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?(?:\+[0-9A-Za-z.-]+)?$') { throw 'Version SemVer invalide.' }
if (-not $CyInstallerDir) {
    & python (Join-Path $PSScriptRoot 'Sync-CyInstaller.py')
    if ($LASTEXITCODE -ne 0) { throw 'CyInstaller download/verification failed.' }
    $CyInstallerDir = Join-Path $projectRoot 'artifacts/tools/CyInstaller'
}
$CyInstallerDir = [IO.Path]::GetFullPath($CyInstallerDir)
$engine = Join-Path $CyInstallerDir 'cyinstall.exe'
$enginePin = Get-Content -LiteralPath (Join-Path $PSScriptRoot 'CyInstaller-source.json') -Raw | ConvertFrom-Json
foreach ($name in @('cyinstall.exe', 'cyinstall-ui.exe')) {
    if (-not (Test-Path -LiteralPath (Join-Path $CyInstallerDir $name))) { throw "Moteur CyInstaller manquant : $name" }
    if ((Get-FileHash -LiteralPath (Join-Path $CyInstallerDir $name) -Algorithm SHA256).Hash -ne $enginePin.files.$name) { throw "CyInstaller SHA-256 mismatch: $name" }
}
$engineVersion = & $engine --version
if ($LASTEXITCODE -ne 0 -or $engineVersion.Trim() -ne '0.1.0') { throw 'CyInstaller 0.1.0 est requis.' }
$manifest = Join-Path $projectRoot '.cyinstaller/cyinstaller.json'
$manifestData = Get-Content -LiteralPath $manifest -Raw | ConvertFrom-Json
if ($manifestData.app.name -ne 'CyWinTask') { throw 'The product display name must remain CyWinTask.' }
if ($manifestData.install.allow_custom_dir -ne $true) { throw 'The installer must allow a user-selected destination.' }
if ($manifestData.install.default_dir) {
    foreach ($entry in $manifestData.install.default_dir.PSObject.Properties) {
        $folderName = $entry.Value.Replace('\', '/').TrimEnd('/').Split('/')[-1]
        if ($folderName -notin @('CyWinTask', '{app.name}')) { throw 'Default installation folders must use the real application name.' }
    }
}
if ($manifestData.signing.mode -ne 'github') { throw 'This release builder requires explicit signing.mode=github.' }
& $engine --json manifest validate $manifest
if ($LASTEXITCODE -ne 0) { throw 'Manifeste CyInstaller invalide.' }
if (-not $Changelog) { $Changelog = Join-Path $projectRoot 'CHANGELOG.md' }
if ($Previous -and -not (Test-Path -LiteralPath $Previous)) { throw 'Manifeste précédent introuvable.' }
if (-not $ReleaseDir) { $ReleaseDir = Join-Path $projectRoot "artifacts/releases/$Version-cyinstaller" }
$ReleaseDir = [IO.Path]::GetFullPath($ReleaseDir)
if ((Test-Path -LiteralPath $ReleaseDir) -and @(Get-ChildItem -Force -LiteralPath $ReleaseDir).Count) {
    throw 'Le dossier de release doit être vide ; une release existante ne sera pas écrasée.'
}
$stage = Join-Path $projectRoot ('artifacts/staging/' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force $stage | Out-Null
if ($AppDir) {
    $AppDir = [IO.Path]::GetFullPath($AppDir)
    Copy-Item -Path (Join-Path $AppDir '*') -Destination $stage -Recurse -Force
} else {
    & (Join-Path $projectRoot 'native/Build-Native.ps1') -Version $Version -OutputDir $stage -BuildDir $BuildDir -Offline:$Offline -Checks:$Checks
    if ($LASTEXITCODE -ne 0) { throw 'Compilation native en échec.' }
}
if ((Get-Item -LiteralPath (Join-Path $stage 'CyWinTask.exe')).VersionInfo.ProductVersion -ne $Version) {
    throw 'La version du programme compilé ne correspond pas à la release demandée.'
}
foreach ($name in @('_cyinstall', '_hooks')) {
    if (Test-Path -LiteralPath (Join-Path $stage $name)) { throw "Le payload doit laisser $name au moteur." }
}
if (Get-ChildItem -LiteralPath $stage -Recurse -File | Where-Object { $_.Name -match 'Checks\.exe$|\.pdb$|\.key$|mcp-access\.json$' }) {
    throw 'Le payload contient un fichier de test, une configuration locale ou un secret.'
}
foreach ($name in @('README.md','README.fr.md','VERSION.md','VERSION.fr.md','CHANGELOG.md','LICENSE')) {
    Copy-Item -LiteralPath (Join-Path $projectRoot $name) -Destination $stage
}
& (Join-Path $projectRoot '.CyDocBuild/Copy-Documentation.ps1') -Destination $stage
foreach ($folder in @('docs', 'native', 'Assets', 'licenses/CyInstaller')) {
    New-Item -ItemType Directory -Force (Join-Path $stage $folder) | Out-Null
}
foreach ($name in @('CyMCPSDK.md', 'CyMCPSDK.fr.md', 'CyInstaller.md', 'CyInstaller.fr.md', 'Hardware.md', 'Hardware.fr.md')) {
    Copy-Item -LiteralPath (Join-Path $projectRoot "docs/$name") -Destination (Join-Path $stage 'docs')
}
Copy-Item -LiteralPath (Join-Path $projectRoot 'docs/screenshots') -Destination (Join-Path $stage 'docs') -Recurse -Force
Copy-Item -LiteralPath (Join-Path $projectRoot 'Assets/cywintask-logo-transparent.png') -Destination (Join-Path $stage 'Assets')
Copy-Item -LiteralPath (Join-Path $projectRoot 'Assets/cywintask.ico') -Destination (Join-Path $stage 'Assets')
foreach ($name in @('CYUI_REVISION','CYMCP_REVISION','CYHWINFO_REVISION','APP_VERSION','Tools.example.json','ProcessChain.example.js')) {
    Copy-Item -LiteralPath (Join-Path $projectRoot "native/$name") -Destination (Join-Path $stage 'native')
}
Set-Content -LiteralPath (Join-Path $stage 'native/APP_VERSION') -Value $Version -Encoding ascii
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'CYINSTALLER_REVISION') -Destination (Join-Path $stage 'native')
Copy-Item -Path (Join-Path $PSScriptRoot 'licenses/CyInstaller/*') -Destination (Join-Path $stage 'licenses/CyInstaller')
@"
CyWinTask $Version - Windows x64

Le setup CyInstaller installe l'application et son moteur de mise à jour.
L'archive *-portable.zip est complète : extraire tout le dossier, puis lancer CyWinTask.exe.
Les autres ZIP sont des payloads ou moteurs destinés au système de mise à jour.
Conserver bridge et cyhwinfo-lhm à côté de l'exécutable.
Le portable embarque son moteur _cyinstall et garde ses réglages/historiques dans UserData.
The portable includes its updater and keeps its settings/history in UserData.
Mises à jour : dépôt GitHub en HTTPS et SHA-256 ; aucune signature Ed25519.
Les capteurs avancés utilisent le runtime .NET 8 et, selon le matériel, PawnIO.
Licences : LICENSE.txt et licenses. Aide : Documentation/Documentation.html (English / Français).
"@ | Set-Content -LiteralPath (Join-Path $stage 'LIRE-MOI.txt') -Encoding utf8
& python (Join-Path $projectRoot 'scripts/check-distribution-privacy.py') $stage
if ($LASTEXITCODE -ne 0) { throw 'Distribution privacy check failed.' }
$releaseArgs = @('--json','release','--manifest',$manifest,'--changelog',$Changelog,'--app-dir',$stage,
    '--version',$Version,'--out',$ReleaseDir,'--platform','win-x64')
if ($Previous) { $releaseArgs += @('--previous', [IO.Path]::GetFullPath($Previous)) }
if ($NoWebSetup) { $releaseArgs += '--no-websetup' }
& $engine @releaseArgs
if ($LASTEXITCODE -ne 0) { throw 'Production de la release CyInstaller en échec.' }
& python (Join-Path $projectRoot 'scripts/check-distribution-privacy.py') (Join-Path $ReleaseDir "CyWinTask-$Version-win-x64.zip")
if ($LASTEXITCODE -ne 0) { throw 'Payload privacy check failed.' }
foreach ($name in @("CyWinTask-$Version-win-x64-portable.zip", "CyWinTask-$Version-win-x64-portable-payload.zip")) {
    & python (Join-Path $projectRoot 'scripts/check-distribution-privacy.py') (Join-Path $ReleaseDir $name)
    if ($LASTEXITCODE -ne 0) { throw 'Portable privacy check failed.' }
}
Get-ChildItem -LiteralPath $ReleaseDir -File | Select-Object Name,Length
