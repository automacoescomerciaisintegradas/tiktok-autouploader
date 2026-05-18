from __future__ import annotations

import argparse
import json
from pathlib import Path

from caption_builder import build_caption_tags, save_caption_file
from config import Settings
from public_data import PublicDataService
from tiktok_ads_client import TikTokAdsClient
from tikapi_client import TikApiClient


BASE_DIR = Path(__file__).resolve().parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Collect public TikTok data and generate caption.txt")
    parser.add_argument("--dry-run", action="store_true", help="Use sample data and skip API requests")
    parser.add_argument(
        "--backend",
        choices=["tikapi", "ads"],
        default="tikapi",
        help="Select API backend: tikapi (X-API-KEY) or ads (Access-Token).",
    )
    parser.add_argument("--count", type=int, default=30, help="How many items to request from each endpoint")
    parser.add_argument("--hashtag", default="fyp", help="Hashtag to inspect in public data")
    parser.add_argument("--profile", default="tiktok", help="Public profile username to inspect")
    parser.add_argument(
        "--caption-file",
        default=str(BASE_DIR / "caption.txt"),
        help="Output file for generated caption tags",
    )
    parser.add_argument(
        "--ads-endpoint",
        default="",
        help="Ads API endpoint for GET when backend=ads (example: /v1.3/ad/get/).",
    )
    parser.add_argument(
        "--advertiser-id",
        default="",
        help="Optional advertiser_id param for Ads API requests.",
    )
    return parser.parse_args()


def dry_run_payloads() -> list[dict]:
    return [
        {"videos": [{"desc": "Best tips today #fyp #viral #trend"}, {"desc": "New drop #shop #viral"}]},
        {"items": [{"caption": "#fyp #creator #marketing"}, {"caption": "Watch this #trend #creator"}]},
        {"profile": {"bio": "Daily content #creator #growth"}},
    ]


def main() -> None:
    args = parse_args()
    output_path = str(Path(args.caption_file).expanduser().resolve())

    if args.dry_run:
        payloads = dry_run_payloads()
    else:
        settings = Settings()
        if args.backend == "tikapi":
            service = PublicDataService(TikApiClient(settings), settings)
            payloads = [
                service.get_trending(count=args.count),
                service.get_hashtag_videos(hashtag=args.hashtag, count=args.count),
                service.get_profile_public(username=args.profile),
            ]
        else:
            endpoint = args.ads_endpoint or settings.ads_sample_endpoint
            params = {"page_size": args.count}
            if args.advertiser_id:
                params["advertiser_id"] = args.advertiser_id
            ads_payload = TikTokAdsClient(settings).get_json(endpoint, params=params)
            payloads = [ads_payload]

    tags = build_caption_tags(payloads, top_n=15)
    if not tags:
        tags = ["#fyp", "#viral", "#trend", "#creator"]
    save_caption_file(tags, output_path)

    print(f"Generated {len(tags)} tags in: {output_path}")
    print(json.dumps(tags, ensure_ascii=False))


if __name__ == "__main__":
    main()
