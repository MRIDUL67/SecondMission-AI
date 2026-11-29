# SecondMission AI

**Your Experience. Your Next Mission.**

SecondMission AI is a Django web application that helps military veterans translate non-sensitive military experience into civilian professional competencies, matched career paths, and an actionable skill gap analysis using Google Gemini.

> **OPSEC Reminder:** Never enter classified, sensitive, or operational military information into the application.

## Features

- **Landing Page (`/`)**: Overview of the platform, workflow, and quick access to saved reports.
- **Experience Input (`/translate/`)**: Non-sensitive intake form with OPSEC warning, sample demo profiles, and validation.
- **AI Skill Translation & Career Dashboard (`/results/<uuid>/`)**:
  - Translated civilian skills with plain-language explanations, employer relevance, and copyable resume examples.
  - At least three civilian career recommendations with match scores, transferable skills, target industries, and growth areas.
  - Four-part **Skill Gap Analysis** and printable career report (`Print / Export Career Report`).
- **Saved Reports (`/history/`)**: Browse previously generated career reports stored in SQLite.

## Tech Stack

- **Backend**: Python, Django 6.1, SQLite
- **AI**: Google Gemini API (`google-genai`) + Pydantic structured output
- **Frontend**: HTML5, CSS3, Vanilla JavaScript

## Local Setup

1. **Create and activate a virtual environment**:
   ```bash
   python -m venv venv
   # Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   # macOS / Linux:
   source venv/bin/activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   Copy `.env.example` to `.env` and add your Gemini API key:
   ```bash
   cp .env.example .env
   ```

4. **Apply database migrations**:
   ```bash
   python manage.py migrate
   ```

5. **Run the development server**:
   ```bash
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/` in your browser.

## Running Tests

```bash
python manage.py test translator
```
