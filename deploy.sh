#!/bin/bash

# StartupHub Deployment Script

echo "🚀 StartupHub Deployment Helper"
echo "================================"

# Check if git is initialized
if [ ! -d ".git" ]; then
    echo "📁 Initializing Git repository..."
    git init
    git add .
    git commit -m "Initial commit: StartupHub platform"
else
    echo "📁 Git repository already exists"
fi

echo ""
echo "🌐 Deployment Options:"
echo "1. Deploy to Render.com (Recommended - Free)"
echo "2. Deploy to Heroku"
echo "3. Deploy to Railway"
echo "4. Manual GitHub setup"
echo ""

read -p "Choose deployment option (1-4): " choice

case $choice in
    1)
        echo ""
        echo "🎯 Render.com Deployment Instructions:"
        echo "1. Push your code to GitHub first (option 4)"
        echo "2. Go to https://render.com"
        echo "3. Sign up/Login with GitHub"
        echo "4. Click 'New +' → 'Web Service'"
        echo "5. Connect your GitHub repository"
        echo "6. Use these settings:"
        echo "   - Name: startuphub"
        echo "   - Environment: Python 3"
        echo "   - Build Command: pip install -r requirements.txt"
        echo "   - Start Command: cd backend && gunicorn app:app"
        echo "7. Click 'Create Web Service'"
        echo ""
        echo "✅ Your app will be live at: https://startuphub.onrender.com"
        ;;
    2)
        echo ""
        echo "🎯 Heroku Deployment Instructions:"
        echo "1. Install Heroku CLI: https://devcenter.heroku.com/articles/heroku-cli"
        echo "2. Login: heroku login"
        echo "3. Create app: heroku create your-app-name"
        echo "4. Push: git push heroku main"
        echo ""
        echo "✅ Your app will be live at: https://your-app-name.herokuapp.com"
        ;;
    3)
        echo ""
        echo "🎯 Railway Deployment Instructions:"
        echo "1. Go to https://railway.app"
        echo "2. Sign up/Login with GitHub"
        echo "3. Click 'New Project' → 'Deploy from GitHub repo'"
        echo "4. Select your repository"
        echo "5. Railway will auto-deploy!"
        echo ""
        echo "✅ Your app will be live at: https://your-app.railway.app"
        ;;
    4)
        echo ""
        echo "🎯 GitHub Setup Instructions:"
        echo "1. Create a new repository on GitHub"
        echo "2. Copy the repository URL"
        echo "3. Run these commands:"
        echo ""
        echo "git remote add origin <your-repo-url>"
        echo "git branch -M main"
        echo "git push -u origin main"
        echo ""
        echo "✅ Your code will be on GitHub, ready for deployment!"
        ;;
    *)
        echo "❌ Invalid option selected"
        ;;
esac

echo ""
echo "📋 Project is ready for deployment!"
echo "📁 Files created:"
echo "   ✅ requirements.txt"
echo "   ✅ Procfile"
echo "   ✅ render.yaml"
echo "   ✅ .gitignore"
echo "   ✅ README.md"
echo ""
echo "🎉 Happy deploying!"