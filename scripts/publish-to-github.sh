#!/bin/bash
# Publish Copilot Ontology Firewall to GitHub
# Run: gh auth login (if not authenticated), then ./scripts/publish-to-github.sh

set -e
REPO_NAME="copilot-ontology-firewall"
DESC="Production-ready Ontology Firewall for Microsoft Copilot Studio"

echo "Publishing $REPO_NAME to GitHub..."

# Check if gh is authenticated
if ! gh auth status &>/dev/null; then
    echo ""
    echo "Please authenticate first: gh auth login"
    echo "Then run this script again."
    exit 1
fi

# Create repo and push (if not exists)
if ! gh repo view "cloudbadal007/$REPO_NAME" &>/dev/null; then
    echo "Creating repository on GitHub..."
    gh repo create $REPO_NAME --public --source=. --remote=origin --description "$DESC" --push
else
    echo "Repository exists. Pushing commits..."
    git push -u origin master
fi

echo ""
echo "Done! Repository: https://github.com/cloudbadal007/$REPO_NAME"
