from __future__ import annotations

import os

from flask import Flask, jsonify, request
import requests

from caption_builder import build_caption_tags, save_caption_file
from config import Settings
from public_data import PublicDataService
from tikapi_client import TikApiClient
from tiktok_ads_client import TikTokAdsClient


app = Flask(__name__)
TIKTOK_OPEN_BASE = "https://open.tiktokapis.com"


def run_pipeline(backend: str, count: int, hashtag: str, profile: str, caption_file: str, ads_endpoint: str, advertiser_id: str, dry_run: bool):
    if dry_run:
        payloads = [
            {"videos": [{"desc": "Best tips today #fyp #viral #trend"}, {"desc": "New drop #shop #viral"}]},
            {"items": [{"caption": "#fyp #creator #marketing"}, {"caption": "Watch this #trend #creator"}]},
            {"profile": {"bio": "Daily content #creator #growth"}},
        ]
    else:
        settings = Settings()
        if backend == "tikapi":
            service = PublicDataService(TikApiClient(settings), settings)
            payloads = [
                service.get_trending(count=count),
                service.get_hashtag_videos(hashtag=hashtag, count=count),
                service.get_profile_public(username=profile),
            ]
        else:
            endpoint = ads_endpoint or settings.ads_sample_endpoint
            params = {"page_size": count}
            if advertiser_id:
                params["advertiser_id"] = advertiser_id
            payloads = [TikTokAdsClient(settings).get_json(endpoint=endpoint, params=params)]

    tags = build_caption_tags(payloads, top_n=15)
    if not tags:
        tags = ["#fyp", "#viral", "#trend", "#creator"]
    save_caption_file(tags, caption_file)
    return tags


@app.get("/health")
def health():
    return jsonify({"ok": True})


@app.get("/")
def home():
    return """
    <html>
      <head><title>TikTok API Bridge</title></head>
      <body style="font-family: Arial, sans-serif; padding: 24px;">
        <h1>TikTok API Bridge is running</h1>
        <p>Available endpoints:</p>
        <ul>
          <li><code>GET /health</code></li>
          <li><code>POST /pipeline</code></li>
        </ul>
        <p>Example health URL: <a href="/health">/health</a></p>
      </body>
    </html>
    """


@app.post("/pipeline")
def pipeline():
    body = request.get_json(silent=True) or {}
    backend = body.get("backend", "tikapi")
    count = int(body.get("count", 30))
    hashtag = body.get("hashtag", "fyp")
    profile = body.get("profile", "tiktok")
    caption_file = body.get("caption_file", "caption.txt")
    ads_endpoint = body.get("ads_endpoint", "")
    advertiser_id = body.get("advertiser_id", "")
    dry_run = bool(body.get("dry_run", False))

    tags = run_pipeline(
        backend=backend,
        count=count,
        hashtag=hashtag,
        profile=profile,
        caption_file=caption_file,
        ads_endpoint=ads_endpoint,
        advertiser_id=advertiser_id,
        dry_run=dry_run,
    )
    return jsonify({"ok": True, "backend": backend, "tags_count": len(tags), "tags": tags})


def _tiktok_headers(access_token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json; charset=UTF-8",
    }


@app.post("/tiktok/creator-info")
def tiktok_creator_info():
    body = request.get_json(silent=True) or {}
    access_token = body.get("access_token", "")
    if not access_token:
        return jsonify({"ok": False, "error": "access_token is required"}), 400

    response = requests.post(
        f"{TIKTOK_OPEN_BASE}/v2/post/publish/creator_info/query/",
        headers=_tiktok_headers(access_token),
        json={},
        timeout=30,
    )
    return jsonify({"ok": response.ok, "status_code": response.status_code, "data": response.json()}), response.status_code


@app.post("/tiktok/video/init")
def tiktok_video_init():
    body = request.get_json(silent=True) or {}
    access_token = body.get("access_token", "")
    post_info = body.get("post_info", {})
    source_info = body.get("source_info", {})
    if not access_token:
        return jsonify({"ok": False, "error": "access_token is required"}), 400
    if not post_info or not source_info:
        return jsonify({"ok": False, "error": "post_info and source_info are required"}), 400

    payload = {"post_info": post_info, "source_info": source_info}
    response = requests.post(
        f"{TIKTOK_OPEN_BASE}/v2/post/publish/video/init/",
        headers=_tiktok_headers(access_token),
        json=payload,
        timeout=30,
    )
    return jsonify({"ok": response.ok, "status_code": response.status_code, "data": response.json()}), response.status_code


@app.post("/tiktok/photo/init")
def tiktok_photo_init():
    body = request.get_json(silent=True) or {}
    access_token = body.get("access_token", "")
    post_info = body.get("post_info", {})
    source_info = body.get("source_info", {})
    post_mode = body.get("post_mode", "DIRECT_POST")
    media_type = body.get("media_type", "PHOTO")
    if not access_token:
        return jsonify({"ok": False, "error": "access_token is required"}), 400
    if not post_info or not source_info:
        return jsonify({"ok": False, "error": "post_info and source_info are required"}), 400

    payload = {
        "post_info": post_info,
        "source_info": source_info,
        "post_mode": post_mode,
        "media_type": media_type,
    }
    response = requests.post(
        f"{TIKTOK_OPEN_BASE}/v2/post/publish/content/init/",
        headers=_tiktok_headers(access_token),
        json=payload,
        timeout=30,
    )
    return jsonify({"ok": response.ok, "status_code": response.status_code, "data": response.json()}), response.status_code


if __name__ == "__main__":
    host = os.getenv("WEB_API_HOST", "127.0.0.1")
    port = int(os.getenv("WEB_API_PORT", "8000"))
    app.run(host=host, port=port)
