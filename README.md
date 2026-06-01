# MasterBot — Local Service Marketplace on Telegram

MasterBot connects **customers** who need home services (electricians, plumbers, painters, etc.) with **local masters** — all through a Telegram bot.

## Features

| Feature | Description |
|---|---|
| **Customer flow** | Select a service → enter location → describe the issue → set urgency → submit |
| **Master registration** | Name, location, phone, services, hourly rate, experience, bio |
| **Smart matching** | Customers are matched with masters in the same city who offer the requested service |
| **Real-time notifications** | Masters receive instant Telegram notifications when a matching job is posted |
| **Accept / Decline** | Masters accept jobs with one tap; customers get notified with master details |
| **Job management** | `/myjobs` for masters, `/myrequests` for customers |
| **Ratings & reviews** | After a job is completed, customers can rate masters (1-5 stars + comment) |
| **Availability toggle** | Masters can go online/offline with `/availability` |
| **Profile view** | `/profile` shows your registered info |

## Service Categories

- ⚡ Electrician
- 🔧 Plumber
- 🔩 Appliance Repair
- 🎨 Painter
- 🪚 Carpenter
- 🧹 Cleaning Service
- 🔑 Locksmith
- ❄️ HVAC Technician
- 🛠️ General Handyman
- 📋 Other (custom)

## Setup

### 1. Create a Telegram Bot

1. Open Telegram and talk to [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow the prompts
3. Copy the **API token** you receive

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure

Copy the example env file and fill in your token:

```bash
cp .env.example .env
```

Edit `.env`:

```
BOT_TOKEN=123456789:ABCdefGhIjKlMnOpQrStUvWxYz
```

### 4. Run

```bash
python bot.py
```

The bot will print `🤖 MasterBot is running…` when ready.

## Bot Commands

| Command | Who | Description |
|---|---|---|
| `/start` | Everyone | Start the bot / create a new request |
| `/help` | Everyone | List all commands |
| `/profile` | Everyone | View your profile |
| `/myrequests` | Customers | View your service requests and statuses |
| `/myjobs` | Masters | Browse open jobs matching your skills & location |
| `/availability` | Masters | Toggle between available / unavailable |
| `/cancel` | Everyone | Cancel the current operation |

## How It Works

```
Customer                   MasterBot                    Master
   │                          │                           │
   ├── /start ───────────────►│                           │
   │◄── "I need a Master" ───┤                           │
   ├── selects service ──────►│                           │
   ├── enters location ──────►│                           │
   ├── describes problem ────►│                           │
   ├── picks urgency ────────►│                           │
   ├── enters name & phone ──►│                           │
   ├── confirms ─────────────►│                           │
   │                          ├── 🔔 New job! ──────────►│
   │                          │◄── ✅ Accept ────────────┤
   │◄── Master accepted! ────┤                           │
   │                          │                           │
   │     (work gets done)     │                           │
   │                          │                           │
   ├── /myrequests ──────────►│                           │
   ├── Mark completed ───────►│                           │
   ├── ⭐ Leave review ──────►│                           │
   │                          ├── rating updated ────────►│
```

## Project Structure

```
MasterBot/
├── bot.py             # Main bot logic, conversation handlers
├── config.py          # Settings, service categories, messages
├── database.py        # SQLite database operations
├── requirements.txt   # Python dependencies
├── .env.example       # Environment variable template
└── README.md
```
