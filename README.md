# 🪙 Nickel Melt Value Bot

A Twitter/X bot that posts the melt value of a US nickel twice daily (morning & night), based on live copper and nickel spot prices.

A US nickel weighs 5 grams: **75% copper, 25% nickel**. This bot calculates what that metal is actually worth vs. the 5¢ face value.

## Example Tweet

```
🪙 Nickel Melt Value — AM Update (Feb 11, 2026)

A US nickel is worth $0.0538 in metal

Cu (75%): $0.0312 — $258.40/oz
Ni (25%): $0.0226 — $563.50/oz

📈 +7.5% above face value
Face value: $0.05
```

## Setup

### 1. Get API Keys

**Metals.dev** (free, 100 requests/month):
- Sign up at [metals.dev](https://metals.dev)
- Copy your API key from the dashboard

**Twitter/X Developer Account** (free tier):
- Go to [developer.x.com](https://developer.x.com)
- Create a project & app
- Under "User authentication settings", enable **Read and Write**
- Generate these 4 values:
  - API Key (Consumer Key)
  - API Key Secret (Consumer Secret)
  - Access Token
  - Access Token Secret

### 2. Create the GitHub Repo

```bash
git init nickel-bot
cd nickel-bot
# Copy all the files from this project into the repo
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/nickel-bot.git
git push -u origin main
```

### 3. Add Secrets

Go to your repo → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

Add these 5 secrets:

| Secret Name | Value |
|---|---|
| `METALS_API_KEY` | Your metals.dev API key |
| `TWITTER_API_KEY` | Twitter API Key (Consumer Key) |
| `TWITTER_API_SECRET` | Twitter API Secret (Consumer Secret) |
| `TWITTER_ACCESS_TOKEN` | Twitter Access Token |
| `TWITTER_ACCESS_SECRET` | Twitter Access Token Secret |

### 4. Test It

Go to **Actions** → **Nickel Melt Value Bot** → **Run workflow** to trigger a manual run.

## Schedule

The bot posts at:
- **8:00 AM CT** (2:00 PM UTC)
- **8:00 PM CT** (2:00 AM UTC)

> Note: GitHub Actions cron uses UTC. The times above assume CST (UTC-6). During CDT (UTC-5), posts will be at 9 AM / 9 PM CT. Adjust the cron in `.github/workflows/nickel-bot.yml` if needed.

## Dry Run (Local Testing)

```bash
export METALS_API_KEY="your_key"
export DRY_RUN="true"
python post.py
```

This will fetch prices and print the tweet without posting.

## Cost

- **Metals.dev**: Free tier = 100 requests/month (bot uses ~60)
- **GitHub Actions**: Free for public repos, 2000 min/month for private
- **Twitter/X API**: Free tier supports posting
