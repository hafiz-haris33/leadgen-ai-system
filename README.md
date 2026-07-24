# Local Business Lead Generation & Cold Email System

An 8-agent [LangGraph](https://langchain-ai.github.io/langgraph/) pipeline that finds local
businesses, finds their emails, audits their websites, writes a personalized cold email,
QA-scores and rewrites it until it's good, sends it, and reports on how campaigns are
performing — with a Next.js dashboard to watch and manage all of it.

This README is written so a beginner can follow it top to bottom with no missing steps.

---

## 1. What you're running

```
leadgen-system/
├── backend/            FastAPI + LangGraph (Python)
│   ├── agents/          the 8 agents, one file each
│   ├── database/        SQLAlchemy models + Supabase SQL schema
│   ├── graph.py          wires the 8 agents into a LangGraph workflow
│   ├── main.py           FastAPI app (the API the frontend talks to)
│   ├── config.py         reads your .env
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example      <- copy this to .env and fill it in (step 3)
├── frontend/            Next.js 14 (App Router) + Tailwind dashboard
│   ├── app/               pages: Console, Leads, Lead detail, Reports
│   ├── components/
│   ├── lib/api.ts         talks to the backend
│   └── Dockerfile
└── docker-compose.yml   runs both together with one command
```

**The 8 agents, in order:**

| # | Agent | File | Job |
|---|-------|------|-----|
| 1 | Scraper | `agents/agent1_scraper.py` | Google Places search → ~900 businesses → CSV |
| 2 | Email Finder | `agents/agent2_email_finder.py` | Hunter.io lookup for missing emails; drops rows with none |
| 3 | DB Ingestion | `agents/agent3_db_ingestion.py` | Inserts a batch of 20 into Supabase, skips already-emailed leads |
| 4 | Website Analyzer | `agents/agent4_website_analyzer.py` | Playwright audit: load time, mobile-friendliness, broken links, booking feature |
| 5 | Copywriter | `agents/agent5_copywriter.py` | Groq/Llama-3 drafts a personalized email |
| 6 | QA & Critic | `agents/agent6_qa_critic.py` | Scores the draft /100; loops back to Agent 5 if < 90 |
| 7 | Email Sender | `agents/agent7_email_sender.py` | Sends via Gmail SMTP, marks the lead as emailed |
| 8 | Data Analyst | `agents/agent8_data_analyst.py` | Weekly report + Groq insight summary on best-performing niches |

---

## 2. Accounts you need (all free tier)

You need to sign up for these before you can run anything. All are free to start.

1. **Supabase** — [supabase.com](https://supabase.com) → New Project. This is your Postgres database.
2. **Groq** — [console.groq.com](https://console.groq.com) → API Keys → Create Key. This powers Agents 5, 6, 8.
3. **Google Cloud (Places API)** — [console.cloud.google.com](https://console.cloud.google.com) → enable "Places API", create an API key under Credentials. Google gives a recurring free monthly credit that comfortably covers this project's usage.
4. **Hunter.io** — [hunter.io](https://hunter.io) → API → free tier gives 25 searches/month (enough to test; upgrade or swap in Apollo.io later for volume).
5. **Gmail App Password** — this is *not* your normal Gmail password:
   - Go to your Google Account → Security → turn on 2-Step Verification (required first).
   - Go to Security → App Passwords → create one for "Mail" → copy the 16-character code.

---

## 3. Environment variables

```bash
cd backend
cp .env.example .env
```

Open `.env` and fill in every value:

```env
SUPABASE_URL=https://YOUR_PROJECT_REF.supabase.co       # Supabase → Project Settings → API
SUPABASE_ANON_KEY=your_supabase_anon_key                 # same page, "anon public" key
SUPABASE_DB_URL=postgresql://postgres:YOUR_DB_PASSWORD@db.YOUR_PROJECT_REF.supabase.co:5432/postgres
                                                           # Supabase → Project Settings → Database → Connection string (URI)

GROQ_API_KEY=your_groq_api_key                            # console.groq.com → API Keys
GROQ_MODEL=llama-3.3-70b-versatile

GOOGLE_PLACES_API_KEY=your_google_places_api_key          # Google Cloud Console → Credentials

HUNTER_API_KEY=your_hunter_api_key                        # hunter.io → API

GMAIL_ADDRESS=youraccount@gmail.com
GMAIL_APP_PASSWORD=your_16_char_app_password               # NOT your login password

SCRAPE_TARGET_COUNT=900        # how many leads Agent 1 tries to collect per run
DB_BATCH_SIZE=20               # how many leads Agent 3 ingests per run
QA_SCORE_THRESHOLD=90          # Agent 6's pass mark
QA_MAX_REWRITES=3              # safety cap so Agent 5/6 can't loop forever
CSV_PATH=data/leads.csv
```

Never commit `.env` to git — it's already in `.dockerignore` and should be in your `.gitignore` too.

---

## 4. Database setup

1. Open your Supabase project → **SQL Editor** → **New query**.
2. Paste the entire contents of `backend/database/supabase_schema.sql` and click **Run**.
3. Confirm 5 tables now exist under **Table Editor**: `businesses`, `website_audits`, `email_drafts`, `responses`, `weekly_reports`.

That's it — no migration tool needed for this project's scope. SQLAlchemy (`database/models.py`) reads/writes to these same tables.

---

## 5. Running it locally (without Docker)

### Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install --with-deps chromium   # one-time, downloads the browser Agent 4 uses

uvicorn main:app --reload --port 8000
```

Visit `http://localhost:8000` — you should see `{"status": "ok"}`.

### Frontend

Open a **second terminal**:

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:3000` — the Console page loads. It talks to the backend automatically via the built-in proxy (`next.config.js` rewrites `/api/*` → `http://localhost:8000/*`).

---

## 6. Testing strategy — run one agent before running all 8

Don't run the full pipeline first. Test bottom-up so you know exactly where a problem is
if something breaks (usually a wrong API key).

**Step 1 — test Agent 1 alone**, from the `backend` directory with the venv active:

```python
python3 -c "
from agents.agent1_scraper import run_agent1
state = {'niche': 'Dentist', 'location': 'Austin, TX'}
state = run_agent1(state)
print(state['scraped_count'], 'leads scraped ->', state['csv_path'])
"
```

Open `backend/data/leads.csv` and sanity-check it has real business names and some emails.

**Step 2 — test Agent 2** (same idea, feed it the state Agent 1 produced) to confirm Hunter.io enrichment works and worthless rows get dropped.

**Step 3 — test Agent 3** to confirm rows land in Supabase (check the Table Editor).

**Step 4 onward** — once each agent works in isolation, run the full graph:

```python
python3 -c "
from graph import pipeline_app
state = {
    'niche': 'Dentist', 'location': 'Austin, TX',
    'batch_index': 0, 'rewrite_count': 0, 'approved': False,
    'sent_count': 0, 'log': [],
}
final = pipeline_app.invoke(state, config={'recursion_limit': 500})
print('\n'.join(final['log']))
"
```

Or trigger it through the API instead:

```bash
curl -X POST http://localhost:8000/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{"niche": "Dentist", "location": "Austin, TX"}'

curl http://localhost:8000/pipeline/status
```

**Tip:** while testing, temporarily set `SCRAPE_TARGET_COUNT=10` and `DB_BATCH_SIZE=5` in `.env` so a full end-to-end test run finishes in under a minute instead of scraping 900 leads.

**Before your first real send:** set `GMAIL_ADDRESS` to a test inbox and put your own email as the only row in the CSV, so Agent 7's first real send lands in your own inbox, not a stranger's.

---

## 7. Running everything with Docker (recommended once `.env` is filled in)

From the project root (the folder containing `docker-compose.yml`):

```bash
docker compose up --build
```

This builds and starts both containers:
- backend → `http://localhost:8000`
- frontend → `http://localhost:3000`

Stop with `Ctrl+C`, or `docker compose down`. The scraped CSV persists in `backend/data/` between restarts via the mounted volume.

---

## 8. Deployment (production)

### 8a. Backend → Render (or any VPS running Docker)

**Render (easiest, has a free tier):**
1. Push this repo to GitHub.
2. Render dashboard → New → Web Service → connect the repo → set **Root Directory** to `backend`.
3. Render auto-detects the `Dockerfile`. Set **Environment** → add every variable from your `.env` (same keys/values).
4. Deploy. Note the public URL Render gives you, e.g. `https://your-app.onrender.com`.

**Any VPS (DigitalOcean, Hetzner, a spare Linux box):**
```bash
git clone <your-repo-url>
cd leadgen-system/backend
cp .env.example .env   # fill in real values
docker build -t leadgen-backend .
docker run -d --name leadgen-backend -p 8000:8000 --env-file .env -v $(pwd)/data:/app/data leadgen-backend
```
Put this behind Nginx + Let's Encrypt (certbot) if you want HTTPS on a custom domain — standard Nginx reverse-proxy setup, not covered here since it's identical to any FastAPI deployment.

### 8b. Frontend → Vercel (free)

1. Push the repo to GitHub if you haven't already.
2. [vercel.com](https://vercel.com) → New Project → import the repo → set **Root Directory** to `frontend`.
3. Add one environment variable: `BACKEND_URL` = your deployed backend URL from step 8a (e.g. `https://your-app.onrender.com`).
4. Deploy. Vercel gives you a URL like `https://your-project.vercel.app`.

### 8c. Point the frontend at the real backend

`next.config.js` already reads `BACKEND_URL` from the environment for its API rewrite — no code changes needed, just make sure that env var is set correctly in both Vercel (frontend) and wherever you're calling the API from directly.

### 8d. Keep it running automatically (optional)

To make Agent 8's weekly report actually run weekly without you clicking a button:
- **Render**: add a Render **Cron Job** hitting a small script that calls `run_agent8` directly, scheduled weekly.
- **VPS**: add a `cron` entry: `0 9 * * MON docker exec leadgen-backend python3 -c "from agents.agent8_data_analyst import run_agent8; run_agent8({})"`

---

## 9. Common issues

| Problem | Fix |
|---|---|
| `playwright._impl._api_types.Error: Executable doesn't exist` | Run `playwright install --with-deps chromium` (local) — the Docker image already has it. |
| Agent 7 fails to send | Confirm you're using a Gmail **App Password**, not your login password, and that 2-Step Verification is on. |
| Agent 2 finds no emails | Hunter.io free tier is 25 lookups/month — check your quota at hunter.io/dashboard. |
| `psycopg2` connection errors | Double check `SUPABASE_DB_URL` — copy it exactly from Supabase → Project Settings → Database → Connection string, and make sure your DB password (no special-character encoding issues) is correct. |
| Frontend shows "Could not reach the backend" | Confirm `uvicorn` is running on port 8000 and, in Docker, that `BACKEND_URL` is set correctly for the frontend container. |

---

## 10. Extending this project

- Swap Hunter.io for **Apollo.io's** API in `agent2_email_finder.py` — same shape (domain in, email out), just change the request/response parsing.
- Swap the Google Places scraper for the included Playwright Google Maps fallback (`scrape_google_maps_playwright` at the bottom of `agent1_scraper.py`) if you need niches/regions with thin Places coverage.
- Add authentication to the FastAPI app (`main.py`) before exposing it publicly — right now every endpoint is open, which is fine for local use but not for a public deployment with real client data.
