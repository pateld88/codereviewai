# 🤖 CodeReviewAI

> An AI-powered GitHub App that automatically reviews Pull Requests — posting inline comments for bugs, security issues, code quality, and best practices.

[![Python](https://img.shields.io/badge/Python-3.11+-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green)](https://fastapi.tiangolo.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## ✨ Features

- 🔗 **Native GitHub App** — installs in one click, works on any repo
- 📬 **Webhook-driven** — triggers automatically on every PR open/update
- 🧠 **LLM-powered reviews** — uses Groq (Llama 3 70B) for fast, free analysis
- 💬 **Inline PR comments** — posts feedback directly on the relevant lines
- ⚡ **Async processing** — Redis queue handles reviews without blocking
- 🗃️ **Review history** — PostgreSQL stores all past reviews
- 🐳 **Docker-ready** — one command to run locally

---

## 🏗️ Architecture

```
GitHub PR Event
      │
      ▼
┌─────────────┐     ┌─────────────┐     ┌──────────────┐
│  FastAPI    │────▶│  Redis      │────▶│  Review      │
│  Webhook    │     │  Queue      │     │  Worker      │
│  Server     │     │             │     │              │
└─────────────┘     └─────────────┘     └──────┬───────┘
                                               │
                          ┌────────────────────┼────────────────────┐
                          ▼                    ▼                    ▼
                   ┌─────────────┐    ┌──────────────┐    ┌──────────────┐
                   │  Groq API   │    │  GitHub API  │    │  PostgreSQL  │
                   │  Llama 3    │    │  PR Comments │    │  History DB  │
                   └─────────────┘    └──────────────┘    └──────────────┘
```

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.11+
- Docker & Docker Compose
- A GitHub account
- A [Groq API key](https://console.groq.com) (free)

### 2. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/codereviewai.git
cd codereviewai
pip install -r requirements.txt
```

### 3. Set Up Environment

```bash
cp .env.example .env
# Fill in your keys (see GitHub App Setup below)
```

### 4. Run with Docker

```bash
docker-compose up
```

### 5. Install the GitHub App

See [GitHub App Setup Guide](docs/github-app-setup.md) to register your app and install it on any repo.

---

## ⚙️ Environment Variables

| Variable | Description |
|---|---|
| `GITHUB_APP_ID` | Your GitHub App ID |
| `GITHUB_PRIVATE_KEY_PATH` | Path to your `.pem` private key |
| `GITHUB_WEBHOOK_SECRET` | Webhook secret for request validation |
| `GROQ_API_KEY` | Your Groq API key (free at console.groq.com) |
| `REDIS_URL` | Redis connection URL (default: `redis://localhost:6379`) |
| `DATABASE_URL` | PostgreSQL connection string |

---

## 📁 Project Structure

```
codereviewai/
├── app/
│   ├── main.py              # FastAPI app entry point
│   ├── webhooks/            # GitHub webhook handlers
│   ├── reviewer/            # LLM review engine + prompt
│   ├── queue/               # Redis job queue
│   ├── db/                  # PostgreSQL models & queries
│   └── github/              # GitHub API client
├── tests/                   # Unit & integration tests
├── scripts/                 # Setup & utility scripts
├── docs/                    # GitHub App setup guide
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── .env.example
```

---

## 🧠 How the Review Works

1. A PR is opened or updated on a repo with CodeReviewAI installed
2. GitHub sends a webhook event to the FastAPI server
3. The webhook handler validates the signature and enqueues a job in Redis
4. A background worker picks up the job, fetches the PR diff via GitHub API
5. The diff is sent to **Groq (Llama 3 70B)** with a structured review prompt
6. The LLM returns JSON with issues mapped to file paths and line numbers
7. CodeReviewAI posts inline comments directly on the PR
8. The review is saved to PostgreSQL for history tracking

---

## 📝 Sample Review Output

> **CodeReviewAI** · *just now*
>
> ⚠️ **Null Safety** — `user` may be null here before `.getId()` is called.
> Consider adding a null check or using `Optional<User>`.

---

## 🤝 Contributing

PRs welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

---

## 📄 License

MIT © Divya Patel
