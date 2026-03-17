# Scrapling Proxy Service

An HTTP micro-service that fetches any URL and returns its full HTML content, automatically bypassing Cloudflare Turnstile/Interstitial challenges using [Scrapling](https://github.com/D4Vinci/Scrapling)'s `StealthyFetcher`.

---

## Files

| File | Purpose |
|---|---|
| `Dockerfile` | Builds the container image |
| `docker-compose.yml` | One-command deployment with sane defaults |
| `server.py` | FastAPI application |
| `requirements.txt` | Python dependencies |

---

## Quick Start

### Using Docker Compose (recommended)

```bash
docker compose up --build
```

### Using Docker directly

```bash
docker build -t scrapling-proxy .
docker run -p 8080:8080 --shm-size=512m --security-opt seccomp=unconfined scrapling-proxy
```

> **Important:** `--shm-size` and `--security-opt seccomp=unconfined` are required for the headless browser to work correctly.

---

## API

### `GET /fetch?url=<URL>`

Fetch the HTML content of any URL, bypassing Cloudflare.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `url` | string | **required** | Target URL (must start with `http://` or `https://`) |
| `headless` | bool | `true` | Run browser headlessly |
| `solve_cloudflare` | bool | `true` | Attempt Cloudflare challenge solving |
| `network_idle` | bool | `true` | Wait for network idle before returning |
| `timeout` | int | `30000` | Timeout in milliseconds |

**Example requests:**

```bash
# Simple fetch
curl "http://localhost:8080/fetch?url=https://example.com"

# Cloudflare-protected site
curl "http://localhost:8080/fetch?url=https://nopecha.com/demo/cloudflare"

# URL with special characters (URL-encode the target URL)
curl "http://localhost:8080/fetch?url=https%3A%2F%2Fexample.com%2Fpath%3Fq%3D1"

# Disable network_idle for faster (but potentially incomplete) fetches
curl "http://localhost:8080/fetch?url=https://example.com&network_idle=false"
```

### `GET /health`

Returns `{"status": "ok"}` — useful for load balancer health checks.

### `GET /`

Returns a JSON summary of available endpoints.

---

## Changing the Port

Edit `docker-compose.yml`:

```yaml
ports:
  - "9000:8080"   # expose on host port 9000
```

Or with plain Docker:

```bash
docker run -p 9000:8080 --shm-size=512m --security-opt seccomp=unconfined scrapling-proxy
```

---

## Notes

- **First build is slow** (~5–10 min) because it downloads Camoufox + Playwright browser binaries inside the image.
- Each request spins up a headless browser instance; expect **5–15 seconds** per request depending on the site.
- Allocate **at least 2 GB RAM** to the container for stable browser operation.
- The service runs **2 Uvicorn workers** by default; concurrent requests each spin up their own browser tab.
