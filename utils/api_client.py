# utils/api_client.py
# HTTP client with retry logic, structured logging, and response timing
# Mirrors production-grade API client patterns

import logging
import time
from dataclasses import dataclass, field

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from config.settings import MAX_RETRIES, REQUEST_TIMEOUT, RETRY_BACKOFF

logger = logging.getLogger(__name__)


@dataclass
class APIResponse:
    """Structured wrapper around HTTP responses."""
    url:             str
    status_code:     int
    response_time_ms: float
    data:            list | dict | None
    headers:         dict
    error:           str | None = None

    @property
    def ok(self) -> bool:
        return self.status_code == 200 and self.error is None

    @property
    def record_count(self) -> int:
        if isinstance(self.data, list):
            return len(self.data)
        return 1 if self.data else 0


class APIClient:
    """
    Resilient HTTP client with:
    - Automatic retries with exponential backoff
    - Response time tracking
    - Structured logging per request
    - Session reuse for performance
    """

    def __init__(self):
        self.session = self._build_session()

    def _build_session(self) -> requests.Session:
        session = requests.Session()
        retry = Retry(
            total=MAX_RETRIES,
            backoff_factor=RETRY_BACKOFF,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )
        adapter = HTTPAdapter(max_retries=retry)
        session.mount("https://", adapter)
        session.mount("http://", adapter)
        return session

    def get(self, url: str, params: dict | None = None) -> APIResponse:
        """
        Makes a GET request and returns a structured APIResponse.
        Logs timing and status for every request.
        """
        start = time.perf_counter()
        try:
            response = self.session.get(url, params=params, timeout=REQUEST_TIMEOUT)
            elapsed_ms = (time.perf_counter() - start) * 1000

            try:
                data = response.json()
            except Exception:
                data = None

            logger.info(
                f"GET {url} → {response.status_code} "
                f"({elapsed_ms:.0f}ms, {len(data) if isinstance(data, list) else 1} records)"
            )

            return APIResponse(
                url=url,
                status_code=response.status_code,
                response_time_ms=round(elapsed_ms, 2),
                data=data,
                headers=dict(response.headers),
            )

        except requests.exceptions.Timeout:
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.error(f"TIMEOUT {url} after {elapsed_ms:.0f}ms")
            return APIResponse(
                url=url, status_code=0, response_time_ms=elapsed_ms,
                data=None, headers={}, error="Request timed out"
            )
        except requests.exceptions.RequestException as e:
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.error(f"ERROR {url}: {e}")
            return APIResponse(
                url=url, status_code=0, response_time_ms=elapsed_ms,
                data=None, headers={}, error=str(e)
            )

    def get_by_id(self, base_url: str, record_id: int) -> APIResponse:
        return self.get(f"{base_url}/{record_id}")

    def get_filtered(self, base_url: str, **filters) -> APIResponse:
        return self.get(base_url, params=filters)
