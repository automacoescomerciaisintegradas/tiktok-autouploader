import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    timeout_seconds: int = int(os.getenv("TIKAPI_TIMEOUT_SECONDS", "30"))
    retry_max_attempts: int = int(os.getenv("API_RETRY_MAX_ATTEMPTS", "4"))
    retry_base_seconds: float = float(os.getenv("API_RETRY_BASE_SECONDS", "1.0"))
    retry_max_seconds: float = float(os.getenv("API_RETRY_MAX_SECONDS", "20.0"))

    tikapi_base_url: str = os.getenv("TIKAPI_BASE_URL", "https://api.tikapi.io").rstrip("/")
    tikapi_api_key: str | None = os.getenv("TIKAPI_API_KEY")
    tikapi_account_key: str | None = os.getenv("TIKAPI_ACCOUNT_KEY")
    trending_endpoint: str = os.getenv("TIKAPI_TRENDING_ENDPOINT", "/public/trending/feed")
    hashtag_endpoint: str = os.getenv("TIKAPI_HASHTAG_ENDPOINT", "/public/hashtag")
    profile_endpoint: str = os.getenv("TIKAPI_PROFILE_ENDPOINT", "/public/profile")

    ads_base_url: str = os.getenv("TIKTOK_ADS_BASE_URL", "https://business-api.tiktok.com/open_api").rstrip("/")
    ads_access_token: str | None = os.getenv("TIKTOK_ADS_ACCESS_TOKEN")
    ads_sample_endpoint: str = os.getenv("TIKTOK_ADS_SAMPLE_ENDPOINT", "/v1.3/ad/get/")
