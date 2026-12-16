[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory=$true)][string]$SkillsDirectory,
    [string]$SourceDirectory = (Join-Path $PSScriptRoot '../.agents/skills/dotnet-48-master-architect'),
    [switch]$Force
)
$ErrorActionPreference = 'Stop'
$source = (Resolve-Path -LiteralPath $SourceDirectory).Path
if (-not (Test-Path -LiteralPath (Join-Path $source 'SKILL.md') -PathType Leaf)) { throw 'Source must be a complete skill directory.' }
if (-not (Test-Path -LiteralPath (Join-Path $source 'scripts/inspect_framework.py') -PathType Leaf)) { throw 'Source is missing inventory script.' }
$parent = [System.IO.Path]::GetFullPath($SkillsDirectory)
$destination = Join-Path $parent 'dotnet-48-master-architect'
if ([System.StringComparer]::OrdinalIgnoreCase.Equals($source.TrimEnd('\','/'), $destination.TrimEnd('\','/'))) { throw 'Source equals destination.' }
if (Test-Path -LiteralPath $destination) {
    if (-not $Force) { throw 'Destination already exists. Use -Force to preserve it as a backup and install the replacement.' }
}
if (-not $PSCmdlet.ShouldProcess($destination,'Install .NET Framework Architect skill')) { return }
New-Item -ItemType Directory -Path $parent -Force | Out-Null
$stage = Join-Path $parent ('.skill-stage-' + [guid]::NewGuid().ToString('N'))
$backup = $null
try {
    Copy-Item -LiteralPath $source -Destination $stage -Recurse
    if (-not (Test-Path -LiteralPath (Join-Path $stage 'SKILL.md') -PathType Leaf)) { throw 'Staged bundle is invalid.' }
    if (Test-Path -LiteralPath $destination) {
        if (-not $Force) { throw 'Destination appeared during installation.' }
        $backup = $destination + '.backup-' + [guid]::NewGuid().ToString('N')
        Move-Item -LiteralPath $destination -Destination $backup
    }
    Move-Item -LiteralPath $stage -Destination $destination
} catch {
    if ($backup -and -not (Test-Path -LiteralPath $destination) -and (Test-Path -LiteralPath $backup)) {
        Move-Item -LiteralPath $backup -Destination $destination
    }
    throw
} finally {
    if (Test-Path -LiteralPath $stage) { Remove-Item -LiteralPath $stage -Recurse -Force }
}
Write-Output "Installed: $destination"
if ($backup) { Write-Output "Backup retained: $backup" }
