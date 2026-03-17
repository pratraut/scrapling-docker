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
docker run -p 8191:8080 --shm-size=512m --security-opt seccomp=unconfined scrapling-proxy
```

> **Important:** `--shm-size` and `--security-opt seccomp=unconfined` are required for the headless browser to work correctly.

---

## API

All endpoints return JSON. The `/fetch` endpoint always responds with this shape regardless of outcome:

```json
{ "status": <http_status_code>, "response": "<html or error message>" }
```

---

### `POST /fetch`

Fetch the HTML content of any URL, bypassing Cloudflare.

**Request body (JSON):**

| Field | Type | Default | Description |
|---|---|---|---|
| `url` | string | **required** | Target URL (`http://` or `https://`) |
| `headless` | bool | `true` | Run browser headlessly |
| `solve_cloudflare` | bool | `true` | Attempt Cloudflare challenge solving |
| `network_idle` | bool | `true` | Wait for network idle before returning |
| `timeout` | int | `30000` | Timeout in milliseconds |

**Success response (`200`):**

```json
{
  "status": 200,
  "response": "<!DOCTYPE html><html>...</html>"
}
```

**Error responses:**

```json
{ "status": 502, "response": "Failed to retrieve page content." }
{ "status": 500, "response": "Failed to fetch URL: <error detail>" }
```

**Example requests:**

```bash
# Minimal — just the URL
curl -X POST http://localhost:8191/fetch \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'

# Cloudflare-protected site
curl -X POST http://localhost:8191/fetch \
  -H "Content-Type: application/json" \
  -d '{"url": "https://nopecha.com/demo/cloudflare"}'

# All options explicit
curl -X POST http://localhost:8191/fetch \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com",
    "headless": true,
    "solve_cloudflare": true,
    "network_idle": false,
    "timeout": 15000
  }'
```

---

### `GET /health`

```bash
curl http://localhost:8191/health
# {"status": "ok"}
```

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
- Interactive API docs (Swagger UI) are available at `http://localhost:8191/docs` once the container is running.
