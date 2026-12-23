# Entra no GitHub pelo Git Credential Manager (codigo de dispositivo). So simula o envio.
$env:GCM_GITHUB_AUTHMODES = 'device'
$env:GCM_GUI_PROMPT = 'false'
$env:GCM_INTERACTIVE = 'always'
$git = 'C:\msys64\ucrt64\bin\git.exe'
if (-not (Test-Path $git)) { $git = (Get-Command git).Source }
Set-Location "$PSScriptRoot\..\versoes\github"
& $git credential-manager --version
& $git push --dry-run origin HEAD:refs/heads/v2.0
