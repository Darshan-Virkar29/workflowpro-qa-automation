"""Base API client: auth, tenant scoping, and retry-on-transient-error handling."""
import time
import requests


class APIClient:
    """Thin wrapper around requests.Session with tenant-aware headers and retries.

    Retries only on transient failures (connection errors, timeouts, 5xx) — never
    on 4xx, which indicates a real bug that a retry would only mask.
    """

    def __init__(self, base_url: str, token: str, tenant_id: str, max_retries: int = 2):
        self.base_url = base_url.rstrip("/")
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": tenant_id,
            "Content-Type": "application/json",
        })

    def request(self, method: str, path: str, **kwargs):
        url = f"{self.base_url}{path}"
        last_exc = None

        for attempt in range(self.max_retries + 1):
            try:
                resp = self.session.request(method, url, timeout=kwargs.pop("timeout", 10), **kwargs)
            except (requests.ConnectionError, requests.Timeout) as exc:
                last_exc = exc
                time.sleep(0.5 * (attempt + 1))  # linear backoff
                continue

            if resp.status_code >= 500 and attempt < self.max_retries:
                time.sleep(0.5 * (attempt + 1))
                continue

            resp.raise_for_status()
            return resp

        raise last_exc or RuntimeError(f"Request to {url} failed after retries")

    def get(self, path: str, **kwargs):
        return self.request("GET", path, **kwargs)

    def post(self, path: str, json=None, **kwargs):
        return self.request("POST", path, json=json, **kwargs)

    def delete(self, path: str, **kwargs):
        return self.request("DELETE", path, **kwargs)
