# --- Local Business Lead Gen backend image ---
# Uses the official Playwright Python image so Chromium + all OS deps
# (needed by Agent 1's fallback scraper and Agent 4's site auditor) are pre-installed.
FROM mcr.microsoft.com/playwright/python:v1.47.0-jammy

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Playwright browsers are already baked into this base image, but this is a
# harmless no-op safety net in case the base image changes versions later.
RUN playwright install --with-deps chromium

COPY . .

RUN mkdir -p /app/data

EXPOSE 8000

# --workers 1 keeps LangGraph's in-memory _run_status consistent (see main.py).
# Scale by running multiple containers behind a load balancer, not multiple workers.
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
