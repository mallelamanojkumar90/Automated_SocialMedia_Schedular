# 🚀 Automated Social Media Scheduler

A powerful web dashboard built with Django to draft, schedule, and automate social media posts (text and image) for **X (Twitter)** and **LinkedIn**. Powered by Celery and Redis to handle reliable background task execution.

---

## ✨ Features

- **Multi-Platform Planning**: Centralized dashboard for your X and LinkedIn social feeds.
- **Scheduled Publishing**: Draft posts and perfectly align them with your audience by scheduling them to go live in the future.
- **Media Support**: Easily attach images to your social media posts.
- **Task Management**: Fully integrated with Celery & Redis. If you delete a scheduled post, its pending job in Celery is automatically safely revoked.
- **Timezone-Aware**: All tasks and scheduling are seamlessly handled in UTC.

---

## 🛠 Tech Stack

- **Backend Framework**: Django
- **Task Queue**: Celery
- **Message Broker**: Redis
- **Database**: SQLite (Development) / PostgreSQL (Production ready)
- **API Integrations**: Tweepy (for X integration)

---

## ⚙️ Prerequisites

Before you begin, ensure you have the following installed:
- **Python 3.8+**
- **Redis Server** (must be running on `localhost:6379` by default)
- **Git**

---

## 🚀 Local Setup & Installation

**1. Create and activate a Virtual Environment:**
```powershell
python -m venv .venv
# On Windows
.venv\Scripts\Activate.ps1
# On macOS/Linux
source .venv/bin/activate
```

**2. Install dependencies:**
```powershell
pip install -r requirements.txt
```

**3. Set up Environment Variables:**
Copy the configuration template and edit it to include your respective API keys.
```powershell
# On Windows
Copy-Item .env.example .env
# On macOS/Linux
cp .env.example .env
```
*Make sure to fill out your X (Twitter) API keys and Celery Broker URL in the `.env` file.*

**4. Run Database Migrations & Create a Superuser:**
```powershell
python manage.py migrate
python manage.py createsuperuser
```

---

## 💻 Running the Application

To run the application, you will need **two separate terminal windows** (ensure your virtual environment is activated in both). Before proceeding, make sure your Redis server is actively running.

**Terminal 1: Start the Django Server**
```powershell
python manage.py runserver
```

**Terminal 2: Start the Celery Worker**
```powershell
# On macOS/Linux:
celery -A social_scheduler worker -l info

# On Windows (use the solo pool to avoid concurrent hang issues):
celery -A social_scheduler worker -l info --pool=solo
```

Once running, navigate to [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in your browser to access the application.

---

## 📝 Project Notes & Current MVP Status

- **X (Twitter)**: Posting logic is fully implemented using the Tweepy library. Be sure to provide the necessary access tokens in your `.env`.
- **LinkedIn**: The publishing architecture is scaffolded but currently raises a `NotImplementedError`. Full API payload integration is planned for upcoming releases.
- **Database Configurations**: By default, SQLite creates a database locally. Set `SQLITE_PATH` in your `.env` if you prefer to explicitly define its location, or configure `DATABASE_URL` for PostgreSQL in production.
