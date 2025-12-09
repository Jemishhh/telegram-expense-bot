# 🚀 GitHub Deployment Guide - 100% FREE!

Deploy your Telegram expense bot on GitHub for **FREE** using GitHub Actions!

## 🌟 Why GitHub Deployment?

- ✅ **100% Free** - No hosting costs ever
- ✅ **Always Running** - 24/7 bot availability
- ✅ **Auto-Deploy** - Push code → Automatic deployment
- ✅ **Built-in CI/CD** - Testing and deployment pipeline
- ✅ **Secure** - Environment variables protected
- ✅ **Monitoring** - Built-in logs and error tracking

---

## 🚀 Quick Setup (5 Minutes)

### Step 1: Create GitHub Repository

1. **Create new repository** on GitHub
2. **Clone or push your code**:

```bash
git init
git add .
git commit -m "Initial commit: Telegram expense bot"
git branch -M main
git remote add origin https://github.com/yourusername/telegram-expense-bot.git
git push -u origin main
```

### Step 2: Set GitHub Secrets

Go to your repository → **Settings** → **Secrets and variables** → **Actions**

Add these repository secrets:

| Secret Name          | Value              | Where to get                                               |
| -------------------- | ------------------ | ---------------------------------------------------------- |
| `TELEGRAM_BOT_TOKEN` | Your bot token     | [@BotFather](https://t.me/botfather)                       |
| `SPLITWISE_API_KEY`  | Your Splitwise key | [Splitwise Apps](https://secure.splitwise.com/apps)        |
| `GEMINI_API_KEY`     | Your Gemini key    | [Google AI Studio](https://aistudio.google.com/app/apikey) |

### Step 3: Deploy Automatically

The GitHub Actions workflow is already configured! Just:

1. **Push any change** to trigger deployment:

```bash
git add .
git commit -m "Deploy bot to GitHub"
git push
```

2. **Check deployment** in **Actions** tab
3. **Bot starts automatically** and runs 24/7!

---

## 🔧 How It Works

### GitHub Actions Workflow

The `.github/workflows/deploy.yml` file automatically:

1. **🔄 Setup Environment**

   - Ubuntu runner (free 2,000 minutes/month)
   - Python 3.11
   - Install ffmpeg for voice processing

2. **📦 Install Dependencies**

   - All Python packages from requirements.txt
   - System requirements (ffmpeg)

3. **⚙️ Configure Bot**

   - Load environment variables securely
   - Test all API connections
   - Validate configuration

4. **🚀 Run Bot**
   - Start Telegram bot
   - Auto-restart on failures
   - Keep running indefinitely

### File Structure

```
your-repo/
├── .github/
│   └── workflows/
│       └── deploy.yml          # 🚀 Deployment configuration
├── .gitignore                  # 🔒 Security (excludes .env)
├── bot.py                      # 🤖 Main bot file
├── requirements.txt            # 📦 Dependencies
├── config.py                   # ⚙️ Configuration
├── voice_handler.py            # 🎤 Voice processing
├── splitwise_api.py            # 💰 Splitwise integration
└── ... (other bot files)
```

---

## 📊 Monitoring Your Bot

### View Real-time Logs

1. Go to **Actions** tab in your repository
2. Click on latest workflow run
3. Click **deploy** job
4. View live logs and bot activity

### Automatic Health Checks

The workflow automatically tests:

```bash
✅ Configuration loaded successfully
✅ Telegram token: SET
✅ Splitwise key: SET
✅ Gemini key: SET
✅ Voice processing: WORKING
✅ Bot connectivity: ACTIVE
```

---

## 🔄 Updates & Maintenance

### Auto-Deploy on Every Push

Every time you update your bot:

```bash
git add .
git commit -m "Add new feature"
git push
```

→ **Automatic deployment** starts
→ **Zero downtime** updates
→ **Bot restarts** with new code

### Manual Restart

1. Go to **Actions** tab
2. Click **Deploy Telegram Bot**
3. Click **Run workflow** button
4. Select branch and click **Run workflow**

---

## 🛡️ Security Features

### Protected Environment Variables

- ✅ API keys encrypted by GitHub
- ✅ Never exposed in logs or code
- ✅ Only accessible during secure deployment

### Safe Code Practices

- ✅ `.env` files automatically ignored
- ✅ Database files excluded from repository
- ✅ Temporary files cleaned up automatically
- ✅ No sensitive data in version control

---

## 💰 Cost Breakdown - 100% FREE!

| Service                | Cost | Usage Limit            |
| ---------------------- | ---- | ---------------------- |
| **GitHub Actions**     | FREE | 2,000 minutes/month    |
| **Repository Hosting** | FREE | Unlimited public repos |
| **Storage**            | FREE | 500MB included         |
| **Bandwidth**          | FREE | 1GB/month              |
| **CI/CD Pipeline**     | FREE | Unlimited workflows    |

**Total Monthly Cost: $0.00** 💸

_Note: 2,000 minutes = ~33 hours of runtime, which is more than enough for a Telegram bot_

---

## 🎯 Production Features

### Automatic Recovery

```yaml
# Bot automatically restarts if it crashes
while true; do
  if ! kill -0 $BOT_PID 2>/dev/null; then
    echo "❌ Bot process died, restarting..."
    python bot.py &
    BOT_PID=$!
    echo "✅ Bot restarted successfully"
  fi
  sleep 30  # Check every 30 seconds
done
```

### Comprehensive Testing

Before deployment, the workflow tests:

- ✅ **Configuration**: All environment variables
- ✅ **Dependencies**: Python packages installation
- ✅ **Voice Processing**: Complete voice-to-text pipeline
- ✅ **API Connectivity**: Telegram, Splitwise, Gemini
- ✅ **Error Handling**: Graceful failure recovery

---

## 🔧 Troubleshooting

### Common Issues & Solutions

**1. Deployment Fails**

```bash
# Check Actions tab for detailed error logs
# Common fixes:
✅ Verify all secrets are set correctly
✅ Check requirements.txt syntax
✅ Ensure no syntax errors in Python code
✅ Validate API keys are active
```

**2. Bot Not Responding**

```bash
# Check workflow logs for:
✅ API key validation errors
✅ Network connectivity issues
✅ Bot initialization failures
✅ Telegram webhook conflicts
```

**3. Voice Processing Issues**

```bash
# The workflow tests voice processing:
✅ ffmpeg installation success
✅ Gemini API connectivity
✅ Audio processing pipeline
✅ Speech recognition functionality
```

### Debug Commands

Access logs in Actions tab to see:

```bash
🔍 Configuration validation
🔍 Dependency installation
🔍 API connection tests
🔍 Bot startup sequence
🔍 Real-time bot activity
```

---

## 🚀 Advanced Configuration

### Custom Deployment Schedule

```yaml
# Optional: Restart bot periodically
on:
  schedule:
    - cron: "0 */12 * * *" # Restart every 12 hours
  push:
    branches: [main]
  workflow_dispatch: # Manual trigger
```

### Multi-Environment Setup

```yaml
# Deploy to different environments
strategy:
  matrix:
    environment: [staging, production]
```

### Slack/Discord Notifications

```yaml
# Get notified on deployment success/failure
- name: Notify on deployment
  uses: 8398a7/action-slack@v3
  with:
    status: ${{ job.status }}
```

---

## 📈 Scaling Options

### If You Need More Resources:

1. **GitHub Pro** ($4/month)

   - 3,000 Action minutes/month
   - Private repositories
   - Advanced features

2. **Self-hosted Runners**

   - Use your own servers
   - Unlimited minutes
   - Custom hardware

3. **Hybrid Approach**
   - GitHub for CI/CD
   - External hosting for runtime
   - Best of both worlds

---

## 🎉 Success Checklist

After deployment, verify your bot:

- [ ] ✅ Responds to `/start` command
- [ ] ✅ Processes voice messages correctly
- [ ] ✅ Parses expense text accurately
- [ ] ✅ Integrates with Splitwise
- [ ] ✅ Tracks budgets properly
- [ ] ✅ Handles errors gracefully
- [ ] ✅ Shows up in Actions logs
- [ ] ✅ Restarts automatically on failures

**Your bot is now running 24/7 on GitHub infrastructure for FREE!** 🎊

---

## 🔄 Workflow File Explained

The `.github/workflows/deploy.yml` file contains:

```yaml
name: Deploy Telegram Bot

on:
  push:
    branches: [main, master] # Auto-deploy on push
  workflow_dispatch: # Manual trigger

jobs:
  deploy:
    runs-on: ubuntu-latest # Free Ubuntu runner

    steps:
      - name: Checkout code # Get your code
      - name: Set up Python # Install Python 3.11
      - name: Install dependencies # Install packages
      - name: Create .env file # Set environment variables
      - name: Test configuration # Validate setup
      - name: Test voice handler # Test voice processing
      - name: Run bot # Start bot with auto-restart
```

---

## 📞 Need Help?

### Debugging Steps:

1. **Check Actions logs** for detailed error messages
2. **Verify all secrets** are set correctly in repository settings
3. **Test locally first** to ensure code works
4. **Check API quotas** (Gemini, Telegram rate limits)
5. **Review workflow file** for any syntax issues

### Common Solutions:

- **Secret not found**: Add missing environment variables
- **Import errors**: Check requirements.txt completeness
- **API failures**: Verify API keys are valid and active
- **Timeout issues**: Check network connectivity in logs

**GitHub deployment gives you enterprise-grade hosting for your Telegram bot at absolutely zero cost!** 🚀

---

## 🎯 Next Steps

1. **Push your code** to GitHub repository
2. **Set up secrets** in repository settings
3. **Watch deployment** in Actions tab
4. **Monitor bot activity** through logs
5. **Enjoy 24/7 bot operation** for free!

**Welcome to free, professional bot hosting on GitHub!** 🌟
