# Expected Results

This file demonstrates the shape of the output. The account name, numbers, timestamps,
sentiment, and detected patterns below are fictional examples; real results depend on the
public profile data available when the command runs.

## Example command

```powershell
python main.py sample_public_account --max-posts 2
```

## Example terminal output

The CLI prints a JSON report followed by paths of generated files. The report includes
profile metadata, analyzed posts, computed analysis, privacy scope, and generation time.
Here is a shortened example:

```text
{
  "profile": {
    "username": "sample_public_account",
    "full_name": "Sample Account",
    "followers": 1200,
    "following": 350,
    "posts": 87,
    "is_private": false,
    "is_verified": false
  },
  "posts_analyzed": 2,
  "analysis": {
    "engagement_analysis": {
      "avg_likes": 150.0,
      "avg_comments": 12.5,
      "total_likes": 300,
      "total_comments": 25,
      "max_likes": 200,
      "max_comments": 15
    },
    "hashtag_analysis": {
      "total_hashtags": 3,
      "unique_hashtags": 3,
      "top_hashtags": [
        ["example", 1],
        ["sample", 1],
        ["public", 1]
      ],
      "avg_per_post": 1.5,
      "hashtag_diversity": 1.0
    },
    "media_analysis": {
      "total_posts": 2,
      "videos": 1,
      "photos": 1,
      "video_percentage": 50.0,
      "photo_percentage": 50.0
    },
    "anomalies": []
  },
  "privacy": {
    "scope": "public profile data",
    "private_profile": false
  },
  "timestamp": "2026-01-15T12:00:00"
}

Exported:
- output/sample_public_account/sample_public_account_analysis.json
- output/sample_public_account/sample_public_account_summary.csv
- output/sample_public_account/sample_public_account_posts.csv
- output/sample_public_account/sample_public_account_report.html
- output/sample_public_account/sample_public_account_report.md
```

The actual report also includes all retrieved post objects and all computed analysis
sections. The posts CSV is omitted when no posts are returned. The ZIP file is produced
only when `output.compress` is enabled.

## Generated files

| File | Contents |
|---|---|
| `*_analysis.json` | Full report with profile metadata, retrieved posts, analysis and privacy information |
| `*_summary.csv` | Scalar analysis metrics in category/metric/value columns |
| `*_posts.csv` | Retrieved public post metadata, one post per row |
| `*_report.html` | Browser-viewable summary |
| `*_report.md` | Markdown summary |
| `*_analysis.zip` | Optional archive of that profile's output files |

## Non-success results

| Situation | Expected user-facing message/result |
|---|---|
| Username does not exist or is misspelled | Says the username was not found and recommends checking spelling |
| Instagram restricts the unauthenticated request | Says the public request was restricted and suggests trying later |
| Instagram rate-limits the request | Says to wait before retrying; CLI returns a rate-limit status |
| Network or connection failure | Says to check the internet connection |
| Username format is invalid | Argument parser rejects it before any profile lookup |
| Public profile has no available posts | Profile can still be reported; analysis indicates no public posts and post CSV is not created |
| Private profile | Profile metadata can be returned, but private posts are not collected |

The program does not attempt to sign in, access private posts, or bypass a restriction.
