# ============================================================
# Scrapling Proxy Service — Dockerfile
# Bypasses Cloudflare and anti-bot protections via StealthyFetcher
# ============================================================

FROM python:3.12-slim

# ── Metadata ────────────────────────────────────────────────
LABEL maintainer="scrapling-proxy"
LABEL description="HTTP service that fetches URLs bypassing Cloudflare using Scrapling"

# ── Environment ─────────────────────────────────────────────
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright \
    # Camoufox (used by StealthyFetcher) looks for this
    CAMOUFOX_BROWSERS_PATH=/ms-playwright \
    HOST=0.0.0.0 \
    PORT=8080

# ── System dependencies ─────────────────────────────────────
# Required by Playwright/Camoufox browser automation
RUN apt-get update && apt-get install -y --no-install-recommends \
    # Core build tools
    curl \
    wget \
    ca-certificates \
    gnupg \
    # X11 / display (headless browser needs these even in headless mode)
    xvfb \
    libx11-xcb1 \
    libxcomposite1 \
    libxdamage1 \
    libxext6 \
    libxfixes3 \
    libxi6 \
    libxrandr2 \
    libxrender1 \
    libxss1 \
    libxtst6 \
    # Font rendering
    fonts-liberation \
    fonts-noto-color-emoji \
    # Networking / SSL
    libnss3 \
    libnspr4 \
    libatk1.0-0 \
    libatk-bridge2.0-0 \
    libcups2 \
    libdrm2 \
    libdbus-1-3 \
    libexpat1 \
    libgbm1 \
    libasound2 \
    libpango-1.0-0 \
    libpangocairo-1.0-0 \
    libgtk-3-0 \
    # Misc
    unzip \
    procps \
  && rm -rf /var/lib/apt/lists/*

# ── Working directory ────────────────────────────────────────
WORKDIR /app

# ── Python dependencies ──────────────────────────────────────
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Install Scrapling browser binaries ───────────────────────
# This downloads Camoufox (modified Firefox for stealth) + Playwright Chromium
RUN python -c "from scrapling.cli import install; install([], standalone_mode=False)" \
  && echo "Scrapling browsers installed successfully"

# ── Application code ─────────────────────────────────────────
COPY server.py .

# ── Expose port ──────────────────────────────────────────────
EXPOSE ${PORT}

# ── Entrypoint ───────────────────────────────────────────────
# Use Xvfb wrapper so headless browser works even without a real display
CMD ["sh", "-c", "uvicorn server:app --host $HOST --port $PORT --workers 2 --log-level info"]
