#!/bin/bash

# Script to push Sora Video Generation Manager to GitHub

echo "🚀 Pushing to GitHub..."
echo ""

# Check if remote already exists
if git remote get-url origin &>/dev/null; then
    echo "✅ Remote 'origin' already configured"
    REMOTE_URL=$(git remote get-url origin)
    echo "   Current remote: $REMOTE_URL"
    echo ""
    read -p "Push to existing remote? (y/n) " -n 1 -r
    echo ""
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        git push -u origin main
        exit 0
    fi
fi

echo "Choose an option:"
echo "1. Use GitHub CLI to create repository (requires: gh auth login)"
echo "2. Manually add remote (you'll create repo on GitHub first)"
echo ""
read -p "Enter choice (1 or 2): " choice

case $choice in
    1)
        echo ""
        echo "Using GitHub CLI..."
        
        # Check if authenticated
        if ! gh auth status &>/dev/null; then
            echo "❌ Not authenticated with GitHub CLI"
            echo "   Run: gh auth login"
            exit 1
        fi
        
        read -p "Enter repository name (default: sora-video-generation-manager): " repo_name
        repo_name=${repo_name:-sora-video-generation-manager}
        
        read -p "Make it private? (y/n, default: n): " -n 1 -r
        echo ""
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            visibility="--private"
        else
            visibility="--public"
        fi
        
        echo "Creating repository: $repo_name"
        gh repo create "$repo_name" $visibility --source=. --remote=origin --push
        
        if [ $? -eq 0 ]; then
            echo ""
            echo "✅ Successfully pushed to GitHub!"
            echo "   Repository: https://github.com/$(gh api user --jq .login)/$repo_name"
        else
            echo "❌ Failed to create/push repository"
            exit 1
        fi
        ;;
    2)
        echo ""
        echo "Manual setup:"
        echo "1. Go to https://github.com/new"
        echo "2. Create a new repository (don't initialize with README)"
        echo "3. Copy the repository URL"
        echo ""
        read -p "Enter your GitHub repository URL: " repo_url
        
        if [ -z "$repo_url" ]; then
            echo "❌ No URL provided"
            exit 1
        fi
        
        echo "Adding remote..."
        git remote add origin "$repo_url"
        
        echo "Pushing to GitHub..."
        git push -u origin main
        
        if [ $? -eq 0 ]; then
            echo ""
            echo "✅ Successfully pushed to GitHub!"
            echo "   Repository: $repo_url"
        else
            echo "❌ Failed to push. Check your URL and permissions."
            exit 1
        fi
        ;;
    *)
        echo "Invalid choice"
        exit 1
        ;;
esac

