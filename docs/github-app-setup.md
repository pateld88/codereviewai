# GitHub App Setup Guide

This guide walks you through registering CodeReviewAI as a GitHub App so anyone can install it on their repos.

---

## Step 1: Create the GitHub App

1. Go to **GitHub → Settings → Developer settings → GitHub Apps → New GitHub App**
2. Fill in:
   - **App name**: `CodeReviewAI`
   - **Homepage URL**: your deployment URL (e.g. `https://codereviewai.yourdomain.com`)
   - **Webhook URL**: `https://your-server.com/webhooks/github`
   - **Webhook secret**: generate a random string (e.g. `openssl rand -hex 32`) — save this for your `.env`

---

## Step 2: Set Permissions

Under **Repository permissions**, set:

| Permission | Access |
|---|---|
| Pull requests | Read & Write |
| Contents | Read |
| Metadata | Read |

Under **Subscribe to events**, check:
- ✅ Pull request

---

## Step 3: Generate a Private Key

1. Scroll to the bottom of your App settings
2. Click **Generate a private key**
3. Download the `.pem` file
4. Save it as `private-key.pem` in the project root

---

## Step 4: Note Your App ID

On the App settings page, copy the **App ID** (a number like `12345`) and add it to your `.env`:

```
GITHUB_APP_ID=12345
```

---

## Step 5: Install the App on a Repo

1. Go to your GitHub App page
2. Click **Install App**
3. Select the repos you want CodeReviewAI to review

---

## Step 6: Test It

Open a Pull Request on an installed repo and watch CodeReviewAI post inline comments automatically!

---

## Expose Localhost for Testing (Development)

Use [ngrok](https://ngrok.com) to expose your local server:

```bash
ngrok http 8000
```

Copy the `https://xxx.ngrok.io` URL and use it as your Webhook URL in GitHub App settings.
