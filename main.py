#!/usr/bin/env python3
"""Instagram public-profile analysis tool."""

import argparse
import json
import logging
from pathlib import Path

import yaml

from core.analyzers import ContentAnalyzer
from core.detectors import AnomalyDetector
from core.export import ExportManager
from core.scrapers import InstagramScraper
from utils.rate_limiter import RateLimiter
from utils.validators import Validator
from utils.cache import CacheManager


def load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def setup_logging(config: dict) -> logging.Logger:
    logging_config = config.get("logging", {})
    log_file = Path(logging_config.get("file", "logs/osint.log"))
    log_file.parent.mkdir(parents=True, exist_ok=True)
    level = getattr(logging, str(logging_config.get("level", "INFO")).upper(), logging.INFO)
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[logging.FileHandler(log_file), logging.StreamHandler()],
    )
    return logging.getLogger(__name__)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Analyze public Instagram profile metadata for authorized research."
    )
    parser.add_argument("username", nargs="?", help="Public Instagram username")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--max-posts", type=int, default=50)
    parser.add_argument("--cache", action="store_true", help="Use local cache for profile and post data")
    parser.add_argument("--batch-file", type=Path, help="File containing one username per line")
    args = parser.parse_args()

    usernames = []
    if args.batch_file:
        if not args.batch_file.exists():
            parser.error("Batch file does not exist")
        usernames = [
            line.strip().lstrip("@")
            for line in args.batch_file.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
    else:
        if not args.username:
            parser.error("Provide a username or --batch-file")
        usernames = [args.username.lstrip("@")]

    invalid = [name for name in usernames if not Validator.validate_username(name)]
    if invalid:
        parser.error("Invalid Instagram username(s): " + ", ".join(invalid))

    config = load_config(args.config)
    logger = setup_logging(config)
    limiter = RateLimiter()
    cache = CacheManager(config.get("storage", {}).get("cache_path", ".cache"))
    max_requests = int(config.get("instagram", {}).get("rate_limiting", {}).get(
        "max_requests_per_minute", 30
    ))
    cache_ttl = int(config.get("storage", {}).get("cache_ttl", 3600))
    scraper = InstagramScraper(config)
    exit_code = 0

    try:
        for username in dict.fromkeys(usernames):
            if not limiter.can_make_request(username, max_requests=max_requests):
                wait_time = limiter.get_wait_time(username, max_requests=max_requests)
                logger.warning("Rate limit reached for %s; wait %.1f seconds", username, wait_time)
                exit_code = 2
                continue

            cache_key = f"profile:{username}:{args.max_posts}"
            data = cache.get(cache_key, cache_ttl) if args.cache else None
            if data is None:
                data = scraper.scrape_profile(username, args.max_posts)
                if args.cache and data.get("profile"):
                    cache.set(cache_key, data)

            profile = data.get("profile")
            if not profile:
                error_code = data.get("error_code", "unknown")
                if error_code == "profile_not_found":
                    logger.error("Profile @%s does not exist", username)
                    print(
                        f"@{username} was not found. Check the username and remove any "
                        "spelling, underscore, or punctuation mistakes."
                    )
                elif error_code == "login_required":
                    logger.error("Instagram restricted public access for @%s", username)
                    print("Instagram restricted this public request. Try again later.")
                elif error_code == "rate_limited":
                    logger.warning("Instagram temporarily limited requests")
                    print("Instagram temporarily limited requests. Wait before retrying.")
                    exit_code = 2
                    continue
                elif error_code == "connection_error":
                    logger.error("Could not connect while retrieving @%s", username)
                    print("A connection error occurred. Check your internet connection.")
                else:
                    logger.error("No public profile data was retrieved for %s", username)
                    print(f"No public profile data was retrieved for @{username}.")
                exit_code = 1
                continue

            content = ContentAnalyzer().analyze_posts(data["posts"])
            if config.get("analysis", {}).get("enable_anomaly_detection", True):
                content["anomalies"] = AnomalyDetector().detect_engagement_anomalies(data["posts"])

            report = {
                "profile": profile,
                "posts_analyzed": len(data["posts"]),
                "posts": data["posts"],
                "analysis": content,
                "privacy": {
                    "scope": "public profile data",
                    "private_profile": bool(profile.get("is_private", False)),
                },
            }
            exported = ExportManager(config).export_all(report, username)
            print(json.dumps(report, indent=2, default=str))
            print("\nExported:")
            for path in exported:
                print(f"- {path}")
    finally:
        scraper.close()

    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
