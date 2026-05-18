from __future__ import annotations

from typing import Any
from urllib.parse import quote

from config import Settings
from tikapi_client import TikApiClient


class PublicDataService:
    def __init__(self, client: TikApiClient, settings: Settings):
        self.client = client
        self.settings = settings

    def get_trending(self, count: int = 30) -> dict[str, Any]:
        return self.client.get_json(self.settings.trending_endpoint, params={"count": count})

    def get_hashtag_videos(self, hashtag: str, count: int = 30) -> dict[str, Any]:
        endpoint = f"{self.settings.hashtag_endpoint}/{quote(hashtag)}"
        return self.client.get_json(endpoint, params={"count": count})

    def get_profile_public(self, username: str) -> dict[str, Any]:
        endpoint = f"{self.settings.profile_endpoint}/{quote(username)}"
        return self.client.get_json(endpoint)

