"""
MIDDLEWARE: CODE THAT RUNS AROUND EVERY REQUEST

Middleware sits between the browser and the API routes. Every request passes
through it on the way in, and every response on the way out.

  Browser -> [CORS] -> [rate limit] -> [security headers] -> [request log] -> API route
                                                                                  |
  Browser <- ................................................ response  <---------

What each piece does:
  * RequestLogMiddleware      prints one line per request (method, path, status, time).
                              It never prints the form data, so no student details are logged.
  * SecurityHeadersMiddleware adds standard safety headers to every response.
  * RateLimitMiddleware       stops one computer sending more than 60 API requests a minute.
  * CORS                      decides which other websites may call this API (needed only
                              once the frontend is hosted on a different address).
  * Error handlers            turn crashes and bad input into friendly JSON messages.
"""

import logging
import os
import time
from collections import defaultdict, deque

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

log = logging.getLogger("scholarmatch")
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")


class RequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        ms = (time.perf_counter() - start) * 1000
        response.headers["X-Process-Time-ms"] = f"{ms:.1f}"
        if request.url.path.startswith("/api/"):
            log.info("%s %s -> %s (%.1f ms)", request.method, request.url.path, response.status_code, ms)
        return response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """A simple in-memory limit: at most `limit` API calls per minute from one IP address."""

    def __init__(self, app, limit=60):
        super().__init__(app)
        self.limit = limit
        self.hits = defaultdict(deque)

    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith("/api/"):
            ip = request.client.host if request.client else "unknown"
            now = time.time()
            window = self.hits[ip]
            while window and now - window[0] > 60:
                window.popleft()
            if len(window) >= self.limit:
                return JSONResponse({"error": "Too many requests. Please wait a minute."}, status_code=429)
            window.append(now)
        return await call_next(request)


def register_error_handlers(app: FastAPI):
    @app.exception_handler(RequestValidationError)
    async def bad_input(request: Request, exc: RequestValidationError):
        fields = []
        for err in exc.errors():
            path = [str(p) for p in err["loc"] if p not in ("body", "profile")]
            fields.append({"field": ".".join(path), "message": err["msg"]})
        return JSONResponse({"error": "Please check these fields", "fields": fields}, status_code=422)

    @app.exception_handler(Exception)
    async def crash(request: Request, exc: Exception):
        log.exception("Unexpected error on %s", request.url.path)
        return JSONResponse({"error": "Something went wrong. Please try again."}, status_code=500)


def setup_middleware(app: FastAPI):
    # Order matters: the last one added runs first.
    app.add_middleware(RequestLogMiddleware)
    app.add_middleware(SecurityHeadersMiddleware)
    app.add_middleware(RateLimitMiddleware, limit=int(os.environ.get("RATE_LIMIT_PER_MINUTE", "60")))

    # Locally the site and API share one address, so CORS isn't used.
    # After hosting the frontend elsewhere, set ALLOWED_ORIGINS, e.g.
    #   ALLOWED_ORIGINS=https://yourname.github.io
    origins = [o.strip() for o in os.environ.get("ALLOWED_ORIGINS", "").split(",") if o.strip()]
    if origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_methods=["GET", "POST"],
            allow_headers=["Content-Type"],
        )

    register_error_handlers(app)
