"""Public-profile scraper backed by Instaloader."""

import logging
from typing import Dict, Optional

import instaloader


class InstagramScraper:
    def __init__(self, config: Optional[dict] = None):
        self.config = config or {}
        self.loader = instaloader.Instaloader(
            download_pictures=False,
            download_videos=False,
            download_video_thumbnails=False,
            download_geotags=False,
            download_comments=False,
            save_metadata=False,
            compress_json=False,
        )
        self.logger = logging.getLogger(__name__)

    def scrape_profile(self, username: str, max_posts: int = 50) -> Dict:
        try:
            profile = instaloader.Profile.from_username(self.loader.context, username)
            if profile.is_private:
                return {
                    "profile": {
                        "username": profile.username,
                        "full_name": profile.full_name,
                        "biography": profile.biography,
                        "followers": profile.followers,
                        "following": profile.followees,
                        "posts": profile.mediacount,
                        "is_private": True,
                        "is_verified": profile.is_verified,
                        "external_url": profile.external_url,
                    },
                    "posts": [],
                    "status": "Private profile",
                }

            profile_data = {
                "username": profile.username,
                "full_name": profile.full_name,
                "biography": profile.biography,
                "followers": profile.followers,
                "following": profile.followees,
                "posts": profile.mediacount,
                "is_private": profile.is_private,
                "is_verified": profile.is_verified,
                "external_url": profile.external_url,
            }
            posts = []
            for post in profile.get_posts():
                if len(posts) >= max_posts:
                    break
                posts.append({
                    "date": post.date_utc.isoformat(),
                    "likes": post.likes,
                    "comments": post.comments,
                    "is_video": post.is_video,
                    "caption": post.caption or "",
                    "location": str(post.location) if post.location else None,
                    "url": f"https://www.instagram.com/p/{post.shortcode}/",
                })
            return {"profile": profile_data, "posts": posts}
        except instaloader.ProfileNotExistsException:
            self.logger.error("Instagram profile @%s does not exist", username)
            return {
                "profile": None,
                "posts": [],
                "error_code": "profile_not_found",
                "error": f"Profile @{username} does not exist",
            }
        except instaloader.LoginRequiredException:
            self.logger.error("Instagram requires authentication for @%s", username)
            return {
                "profile": None,
                "posts": [],
                "error_code": "login_required",
                "error": "Instagram restricted this public request",
            }
        except instaloader.ConnectionException as exc:
            self.logger.error("Connection failed for @%s: %s", username, exc)
            return {
                "profile": None,
                "posts": [],
                "error_code": "connection_error",
                "error": str(exc),
            }
        except instaloader.TooManyRequestsException:
            self.logger.error("Instagram rate limit reached for @%s", username)
            return {
                "profile": None,
                "posts": [],
                "error_code": "rate_limited",
                "error": "Instagram temporarily rate-limited this request",
            }
        except Exception as exc:
            self.logger.error("Public profile retrieval failed: %s", exc)
            return {
                "profile": None,
                "posts": [],
                "error_code": "unknown",
                "error": str(exc),
            }

    def close(self) -> None:
        return None
