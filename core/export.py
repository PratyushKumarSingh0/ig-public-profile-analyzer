"""Export reports and optional visualizations."""

import csv
import json
import zipfile
from datetime import datetime
from html import escape
from pathlib import Path
from typing import Dict, List

import pandas as pd


class ExportManager:
    def __init__(self, config: Dict):
        self.config = config
        self.output_dir = Path(config.get("storage", {}).get("path", "./output"))
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_all(self, report: Dict, username: str) -> List[Path]:
        user_dir = self.output_dir / username
        user_dir.mkdir(parents=True, exist_ok=True)
        report["timestamp"] = datetime.now().isoformat()
        self.cleanup_old_exports()
        paths = []

        json_path = user_dir / f"{username}_analysis.json"
        with open(json_path, "w", encoding="utf-8") as handle:
            json.dump(report, handle, indent=2, default=str)
        paths.append(json_path)

        csv_path = user_dir / f"{username}_summary.csv"
        rows = []
        analysis = report.get("analysis", {})
        for category, values in analysis.items():
            if isinstance(values, dict):
                for metric, value in values.items():
                    if not isinstance(value, (dict, list)):
                        rows.append({"category": category, "metric": metric, "value": str(value)})
        pd.DataFrame(rows).to_csv(csv_path, index=False)
        paths.append(csv_path)

        posts = report.get("posts", [])
        if posts:
            posts_path = user_dir / f"{username}_posts.csv"
            pd.DataFrame(posts).to_csv(posts_path, index=False)
            paths.append(posts_path)

        html_path = user_dir / f"{username}_report.html"
        self.export_html(report, username, html_path)
        paths.append(html_path)

        markdown_path = user_dir / f"{username}_report.md"
        self.export_markdown(report, username, markdown_path)
        paths.append(markdown_path)

        if self.config.get("output", {}).get("compress", False):
            zip_path = self.output_dir / f"{username}_analysis.zip"
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as archive:
                for file in user_dir.rglob("*"):
                    if file.is_file():
                        archive.write(file, file.relative_to(user_dir))
            paths.append(zip_path)
        return paths

    def cleanup_old_exports(self) -> int:
        retention_days = int(self.config.get("storage", {}).get("retention_days", 30))
        if retention_days <= 0:
            return 0
        cutoff = datetime.now().timestamp() - retention_days * 86400
        removed = 0
        for path in self.output_dir.rglob("*"):
            if path.is_file():
                try:
                    if path.stat().st_mtime < cutoff:
                        path.unlink()
                        removed += 1
                except OSError:
                    continue
        return removed

    def export_markdown(self, report: Dict, username: str, filepath: Path) -> None:
        profile = report.get("profile", {})
        analysis = report.get("analysis", {})
        engagement = analysis.get("engagement_analysis", {})
        sentiment = analysis.get("sentiment_analysis", {})
        hashtags = analysis.get("hashtag_analysis", {})
        lines = [
            f"# Public Instagram Profile Report: @{escape(username)}",
            "",
            f"Generated: {report.get('timestamp', '')}",
            "",
            "## Profile",
            f"- Followers: {profile.get('followers', 'N/A')}",
            f"- Following: {profile.get('following', 'N/A')}",
            f"- Posts: {profile.get('posts', 'N/A')}",
            f"- Verified: {'Yes' if profile.get('is_verified') else 'No'}",
            "",
            "## Analysis",
            f"- Posts analyzed: {report.get('posts_analyzed', 0)}",
            f"- Average likes: {float(engagement.get('avg_likes', 0)):,.1f}",
            f"- Average comments: {float(engagement.get('avg_comments', 0)):,.1f}",
            f"- Sentiment: {sentiment.get('sentiment_label', 'Unavailable')}",
            f"- Unusual engagement patterns: {len(analysis.get('anomalies', []))}",
            "",
            "## Top Hashtags",
        ]
        for tag, count in hashtags.get("top_hashtags", [])[:10]:
            lines.append(f"- #{tag}: {count}")
        lines.extend(["", "> Generated only from public profile data."])
        with open(filepath, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))

    def export_html(self, report: Dict, username: str, filepath: Path) -> None:
        profile = report.get("profile", {})
        analysis = report.get("analysis", {})
        caption = analysis.get("caption_analysis", {})
        hashtags = analysis.get("hashtag_analysis", {})
        sentiment = analysis.get("sentiment_analysis", {})
        engagement = analysis.get("engagement_analysis", {})
        html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Public Profile Report</title>
<style>body{{font-family:Arial,sans-serif;margin:40px;background:#f4f6f8;color:#222}}
.card{{max-width:900px;margin:auto;background:white;padding:28px;border-radius:12px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px}}
.metric{{padding:14px;background:#f8f9fa;border-radius:8px}}.label{{color:#666;font-size:12px}}
.value{{font-size:20px;font-weight:bold}}h1{{color:#405de6}}</style></head>
<body><main class="card">
<h1>Public Instagram Profile Report</h1>
<p><strong>Username:</strong> @{escape(str(profile.get('username', username)))}</p>
<p><strong>Generated:</strong> {escape(str(report.get('timestamp', '')))}</p>
<div class="grid">
<div class="metric"><div class="label">Followers</div><div class="value">{escape(str(profile.get('followers', 'N/A')))}</div></div>
<div class="metric"><div class="label">Following</div><div class="value">{escape(str(profile.get('following', 'N/A')))}</div></div>
<div class="metric"><div class="label">Posts</div><div class="value">{escape(str(profile.get('posts', 'N/A')))}</div></div>
<div class="metric"><div class="label">Avg caption length</div><div class="value">{float(caption.get('avg_length', 0)):,.0f}</div></div>
<div class="metric"><div class="label">Avg likes</div><div class="value">{float(engagement.get('avg_likes', 0)):,.0f}</div></div>
<div class="metric"><div class="label">Avg comments</div><div class="value">{float(engagement.get('avg_comments', 0)):,.0f}</div></div>
</div>
<h2>Sentiment</h2><p>{escape(str(sentiment.get('sentiment_label', 'Unavailable')))}</p>
<h2>Top hashtags</h2><ul>{''.join(f"<li>#{escape(str(tag))} ({count})</li>" for tag, count in hashtags.get('top_hashtags', []))}</ul>
<h2>Anomalies</h2><p>{len(analysis.get('anomalies', []))} unusual engagement patterns detected</p>
<footer><small>Generated for authorized public-data research.</small></footer>
</main></body></html>"""
        with open(filepath, "w", encoding="utf-8") as handle:
            handle.write(html)
