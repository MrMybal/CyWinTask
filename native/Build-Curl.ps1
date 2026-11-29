[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Source,
    [string]$InstallDir,
    [string]$BuildDir
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
$Source = [IO.Path]::GetFullPath($Source)
if (-not $InstallDir) { $InstallDir = Join-Path $root 'artifacts/curl-mt-x64' }
if (-not $BuildDir) { $BuildDir = Join-Path $root 'artifacts/build-curl-mt-x64' }
$InstallDir = [IO.Path]::GetFullPath($InstallDir)
$BuildDir = [IO.Path]::GetFullPath($BuildDir)
if (-not (Test-Path -LiteralPath (Join-Path $Source 'CMakeLists.txt'))) { throw 'Sources curl introuvables.' }
$vswhere = Join-Path ${env:ProgramFiles(x86)} 'Microsoft Visual Studio/Installer/vswhere.exe'
$vs = & $vswhere -latest -products '*' -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath
if (-not $vs) { throw 'Visual Studio avec les outils C++ est requis.' }
$vcvars = Join-Path $vs 'VC/Auxiliary/Build/vcvars64.bat'
$cmake = Join-Path $vs 'Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin/cmake.exe'
$ninja = Join-Path $vs 'Common7/IDE/CommonExtensions/Microsoft/CMake/Ninja/ninja.exe'
New-Item -ItemType Directory -Force $BuildDir | Out-Null
$configure = '"{0}" -S "{1}" -B "{2}" -G Ninja -DCMAKE_BUILD_TYPE=Release -DCMAKE_MAKE_PROGRAM="{3}" -DCMAKE_INSTALL_PREFIX="{4}" -DBUILD_SHARED_LIBS=OFF -DBUILD_STATIC_LIBS=ON -DBUILD_CURL_EXE=OFF -DBUILD_TESTING=OFF -DBUILD_EXAMPLES=OFF -DBUILD_LIBCURL_DOCS=OFF -DENABLE_CURL_MANUAL=OFF -DCURL_STATIC_CRT=ON -DCURL_USE_SCHANNEL=ON -DCURL_USE_OPENSSL=OFF -DCURL_USE_LIBPSL=OFF -DCURL_USE_LIBSSH2=OFF -DUSE_LIBIDN2=OFF -DCURL_ZLIB=OFF -DCURL_BROTLI=OFF -DCURL_ZSTD=OFF -DUSE_NGHTTP2=OFF' -f $cmake, $Source, $BuildDir, $ninja, $InstallDir
$compile = '"{0}" --build "{1}" -j 4' -f $cmake, $BuildDir
$install = '"{0}" --install "{1}"' -f $cmake, $BuildDir
$log = Join-Path $BuildDir 'build.log'
& cmd.exe /d /c ('call "{0}" >nul && {1} && {2} && {3}' -f $vcvars, $configure, $compile, $install) *> $log
if ($LASTEXITCODE -ne 0) {
    Select-String -LiteralPath $log -Pattern 'error|FAILED|CMake Error' | Select-Object -Last 20
    throw 'Compilation libcurl /MT en échec.'
}
Write-Output "libcurl statique /MT compilé : $InstallDir"
