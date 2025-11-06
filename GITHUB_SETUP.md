# GitHub Setup Guide

## Initial Setup

1. **Create a new repository on GitHub**
   - Go to https://github.com/new
   - Name it (e.g., `sora-video-generation-manager`)
   - Don't initialize with README (we already have one)

2. **Add remote and push**
   ```bash
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
   git branch -M main
   git push -u origin main
   ```

## Pre-Push Checklist

Before pushing to GitHub, ensure:

- [ ] `.env` file is NOT committed (it's in `.gitignore`)
- [ ] All sensitive data is removed from code
- [ ] `.env.example` is included for reference
- [ ] `README.md` is complete and accurate
- [ ] All necessary files are included

## Files to Commit

**Essential files:**
- `app.py` - Main Flask application
- `requirements.txt` - Python dependencies
- `README.md` - Project documentation
- `API_EXAMPLE.md` - API integration examples
- `.gitignore` - Git ignore rules
- `.env.example` - Environment variables template
- `templates/` - HTML templates
- `static/` - CSS and JavaScript files

**Optional files:**
- `start_server.sh` - Convenience script
- `setup_env.sh` - Environment setup script
- `sora_video_creation.py` - Original script (if needed)

**Files NOT to commit:**
- `.env` - Contains secrets
- `uploads/` - User uploads (except `.gitkeep`)
- `renders/` - Generated videos (except `.gitkeep`)
- `__pycache__/` - Python cache
- `*.pyc` - Compiled Python files

## First Commit

```bash
# Stage all files
git add .

# Check what will be committed
git status

# Commit
git commit -m "Initial commit: Sora Video Generation Manager with milestone notification API"

# Push to GitHub
git push -u origin main
```

## Continuous Updates

After making changes:

```bash
# Check status
git status

# Add changes
git add .

# Commit with descriptive message
git commit -m "Description of changes"

# Push to GitHub
git push
```

## Branch Strategy (Optional)

For collaboration:

```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes and commit
git add .
git commit -m "Add new feature"

# Push branch
git push -u origin feature/new-feature

# Create pull request on GitHub
# After merge, update main:
git checkout main
git pull origin main
```

## Security Notes

- Never commit `.env` files
- Never commit API keys or secrets
- Use environment variables for all sensitive data
- Review `.gitignore` regularly
- Use GitHub Secrets for CI/CD if needed

