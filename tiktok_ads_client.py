from __future__ import annotations

import random
import time
from typing import Any

import requests

from config import Settings


class TikTokAdsClient:
    def __init__(self, settings: Settings):
        self.settings = settings

    def _headers(self) -> dict[str, str]:
        if not self.settings.ads_access_token:
            raise ValueError("Missing TIKTOK_ADS_ACCESS_TOKEN in environment")
        return {
            "Access-Token": self.settings.ads_access_token,
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def get_json(self, endpoint: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        url = f"{self.settings.ads_base_url}{endpoint}"
        return self._get_with_retry(url=url, params=params or {}, headers=self._headers())

    def _get_with_retry(self, url: str, params: dict[str, Any], headers: dict[str, str]) -> dict[str, Any]:
        attempts = max(1, self.settings.retry_max_attempts)
        base = self.settings.retry_base_seconds
        max_wait = self.settings.retry_max_seconds

        for attempt in range(1, attempts + 1):
            try:
                response = requests.get(
                    url,
                    params=params,
                    headers=headers,
                    timeout=self.settings.timeout_seconds,
                )
                status = response.status_code
                if status == 429 or 500 <= status <= 599:
                    if attempt == attempts:
                        response.raise_for_status()
                    self._sleep_backoff(attempt=attempt, base=base, max_wait=max_wait)
                    continue
                response.raise_for_status()
                return response.json()
            except (requests.Timeout, requests.ConnectionError):
                if attempt == attempts:
                    raise
                self._sleep_backoff(attempt=attempt, base=base, max_wait=max_wait)

        raise RuntimeError("Unexpected retry loop exit in TikTokAdsClient")

    @staticmethod
    def _sleep_backoff(attempt: int, base: float, max_wait: float) -> None:
        exponential = base * (2 ** (attempt - 1))
        jitter = random.uniform(0, base)
        time.sleep(min(max_wait, exponential + jitter))
