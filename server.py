import asyncio
import logging

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, HttpUrl

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Scrapling Proxy Service",
    description="Fetches HTML content from URLs, bypassing Cloudflare and other anti-bot protections.",
    version="1.0.0",
)


class FetchRequest(BaseModel):
    url: HttpUrl
    headless: bool = True
    solve_cloudflare: bool = True
    network_idle: bool = True
    timeout: int = 30000


@app.get("/", response_class=JSONResponse)
async def root():
    return {
        "service": "Scrapling Proxy",
        "status": "running",
        "usage": 'POST /fetch  body: {"url": "https://example.com"}',
        "endpoints": {
            "/fetch": "POST — Fetch HTML content from any URL (bypasses Cloudflare)",
            "/health": "GET  — Health check",
        },
    }


@app.get("/health", response_class=JSONResponse)
async def health():
    return {"status": "ok"}


@app.post("/fetch", response_class=JSONResponse)
async def fetch_url(body: FetchRequest):
    """
    Fetch the HTML content of the given URL.
    Automatically bypasses Cloudflare Turnstile/Interstitial challenges.

    **Request body (JSON):**
    - `url` *(required)*: Target URL
    - `headless` *(bool, default true)*: Run browser in headless mode
    - `solve_cloudflare` *(bool, default true)*: Attempt to solve Cloudflare challenges
    - `network_idle` *(bool, default true)*: Wait for network idle before returning
    - `timeout` *(int, default 30000)*: Timeout in milliseconds

    **Response:**
    ```json
    { "status": 200, "response": "<html>...</html>" }
    ```
    """
    from scrapling.fetchers import StealthyFetcher

    url = str(body.url)
    logger.info(f"Fetching URL: {url} | headless={body.headless} | solve_cloudflare={body.solve_cloudflare}")

    try:
        loop = asyncio.get_event_loop()
        page = await loop.run_in_executor(
            None,
            lambda: StealthyFetcher.fetch(
                url,
                headless=body.headless,
                network_idle=body.network_idle,
                solve_cloudflare=body.solve_cloudflare,
                timeout=body.timeout,
            ),
        )

        if page is None or not page.html_content:
            logger.warning(f"Empty response for: {url}")
            return JSONResponse(
                status_code=502,
                content={"status": 502, "response": "Failed to retrieve page content."},
            )

        logger.info(f"Successfully fetched: {url} ({len(page.html_content)} bytes)")
        return JSONResponse(
            status_code=200,
            content={"status": 200, "response": page.html_content},
        )

    except Exception as e:
        logger.error(f"Error fetching {url}: {e}")
        return JSONResponse(
            status_code=500,
            content={"status": 500, "response": f"Failed to fetch URL: {str(e)}"},
        )
