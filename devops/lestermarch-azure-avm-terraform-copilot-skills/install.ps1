# Install the AVM Terraform Copilot skills and agent to ~/.copilot/
$ErrorActionPreference = 'Stop'

$scriptDir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$destSkills = Join-Path $HOME '.copilot/skills'
$destAgents = Join-Path $HOME '.copilot/agents'

New-Item -ItemType Directory -Force -Path $destSkills, $destAgents | Out-Null

Write-Host "Installing AVM Terraform skills to $destSkills"
Get-ChildItem -Directory (Join-Path $scriptDir 'skills') | ForEach-Object {
    $target = Join-Path $destSkills $_.Name
    if (Test-Path $target) { Remove-Item -Recurse -Force $target }
    Copy-Item -Recurse -Force $_.FullName $target
    Write-Host "  + $($_.Name)"
}

Write-Host "Installing AVM Terraform agent to $destAgents"
Copy-Item -Force (Join-Path $scriptDir 'agents/avm-tf.agent.md') (Join-Path $destAgents 'avm-tf.agent.md')
Write-Host "  + avm-tf"

Write-Host "Done. Launch with: copilot --agent avm-tf"
