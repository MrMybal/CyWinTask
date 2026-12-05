[CmdletBinding()]
param([Parameter(Mandatory)][string]$Destination)
$ErrorActionPreference = 'Stop'
$source = Join-Path (Split-Path $PSScriptRoot -Parent) 'Documentation'
foreach ($required in @('Documentation.html', 'DocAI.md', 'DocData/manual-en.md', 'DocData/manual-fr.md', 'DocData/manifest.json', 'DocData/data.js', 'DocData/viewer.js', 'DocData/viewer.css', 'DocData/licenses/CyDoc.txt')) {
    if (-not (Test-Path -LiteralPath (Join-Path $source $required) -PathType Leaf)) {
        throw "Documentation export missing $required. Run npm ci and npm run check in .CyDocBuild first."
    }
}
$target = Join-Path ([IO.Path]::GetFullPath($Destination)) 'Documentation'
if ([IO.Path]::GetFullPath($source).TrimEnd('\') -eq $target.TrimEnd('\')) {
    throw 'The documentation destination must differ from its source.'
}
New-Item -ItemType Directory -Force $target | Out-Null
Copy-Item -Path (Join-Path $source '*') -Destination $target -Recurse -Force
