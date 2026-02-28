# Publish Copilot Ontology Firewall to GitHub
# Run this script after authenticating: gh auth login

$ErrorActionPreference = "Stop"
$RepoName = "copilot-ontology-firewall"
$Description = "Production-ready Ontology Firewall for Microsoft Copilot Studio"

Write-Host "Publishing $RepoName to GitHub..." -ForegroundColor Cyan

# Check if gh is installed and authenticated
gh auth status 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "Please authenticate first: gh auth login" -ForegroundColor Yellow
    Write-Host "Then run this script again." -ForegroundColor Yellow
    exit 1
}

# Create repo and push (if not exists)
$repoExists = gh repo view "cloudbadal007/$RepoName" 2>$null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Creating repository on GitHub..."
    gh repo create $RepoName --public --source=. --remote=origin --description $Description --push
} else {
    Write-Host "Repository exists. Pushing commits..."
    git push -u origin master
}

Write-Host ""
Write-Host "Done! Repository: https://github.com/cloudbadal007/$RepoName" -ForegroundColor Green
