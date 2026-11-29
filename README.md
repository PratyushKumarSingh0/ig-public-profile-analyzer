# Instagram Public Profile Analyzer

A consent-focused command-line tool for analyzing publicly available Instagram profile and
post metadata. Use it only for public accounts and for purposes you are authorized to perform.

See [EXPECTED_RESULTS.md](./EXPECTED_RESULTS.md) for a sample report and generated file layout.

## Important Safety and Privacy Guidelines

- Use public data only.
- Obtain permission before analyzing or publishing data about someone.
- Do not attempt to access private accounts or bypass Instagram restrictions.
- Do not collect followers, private data, passwords, or other sensitive information.
- Respect Instagram terms, local laws, rate limits, and applicable privacy regulations.
- The tool does not include credential scraping, private-account access, follower harvesting,
  fingerprint evasion, proxy rotation, or anti-detection behavior.

## Features

- Public profile metadata retrieval
- Public post caption, engagement, media, location, and date analysis
- Caption and hashtag summaries
- Media type and posting-time distributions
- Text sentiment analysis
- Engagement anomaly detection
- Engagement outlier detection
- Sliding-window request limiting
- Optional local cache with configurable expiry
- Single-profile and batch-profile processing
- JSON, CSV, HTML, and Markdown report exports
- Separate detailed post CSV export
- Optional compressed output
- Automatic export retention cleanup
- Structured logging and clear lookup error messages

## Requirements

- Windows or another supported operating system
- Python 3.10 or newer
- Internet access
- Public access to the target profile

## Installation

Open PowerShell in the project directory:

```powershell
cd C:\Users\praty\OneDrive\Desktop\Leash\Lead
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Configuration

Edit `config.yaml` before running when necessary.

Important settings include:

```yaml
instagram:
  rate_limiting:
    max_requests_per_minute: 30

analysis:
  enable_anomaly_detection: true
  max_posts: 50

storage:
  path: ./output
  cache_path: ./.cache
  cache_ttl: 3600
  retention_days: 30

output:
  compress: false

logging:
  level: INFO
  file: ./logs/osint.log
```

Use conservative rate limits and cache settings to reduce repeated requests.

## Commands and Functions

Run commands from the project directory after installation. Replace example usernames and
file paths with your own. The tool only processes public data.

| Command | Function | Expected result |
|---|---|---|
| `python main.py --help` | Show available CLI options | Usage/help text; no profile lookup |
| `python main.py public_username` | Analyze one public profile; default maximum is 50 posts | Prints a JSON report and paths to generated exports |
| `python main.py @public_username --max-posts 25` | Analyze up to 25 posts; `@` is optional | Report covers at most 25 posts |
| `python main.py public_username --cache` | Reuse a still-valid local result when available | Cached data may avoid another lookup; cache expiry is `storage.cache_ttl` |
| `python main.py public_username --config custom.yaml` | Load settings from a chosen YAML file | Same analysis using the supplied configuration |
| `python main.py --batch-file usernames.txt --max-posts 25 --cache` | Process each valid username in a file once; blank lines and `#` comments are ignored | Prints a report and export paths per processed username |
| `python -m pytest -q` | Run the automated unit tests | Test pass/fail summary |

### Functions Available During Analysis

| Function | What it provides |
|---|---|
| Public profile lookup | Username, display name, biography, follower/following totals, post count, verification and public/private status |
| Public post collection | Date, likes, comments, caption, media type, location and post URL, up to `--max-posts` |
| Caption analysis | Average, minimum and maximum caption length, total words and unique-word count |
| Hashtag analysis | Total and unique hashtags, top 10, average hashtags per post and diversity |
| Media analysis | Photo/video totals and percentages |
| Engagement analysis | Average, total and maximum likes and comments |
| Temporal analysis | Most active hour/day, posting frequency and date distributions |
| Sentiment analysis | Average polarity/subjectivity, overall label and positive/neutral/negative caption counts |
| Anomaly detection | Flags unusual like/comment combinations when at least five posts are available |
| Request limiting | In-process sliding-window limit tracked per username and configured by `instagram.rate_limiting.max_requests_per_minute` |
| Local cache | Optional successful-result cache; TTL configured by `storage.cache_ttl` |
| Export and retention | JSON, summary CSV, detailed post CSV when posts exist, HTML and Markdown; removes expired files per retention settings |
| Compression | Optional ZIP archive when `output.compress` is enabled |
| Input validation | Checks username format and rejects invalid input before lookup |
| Error reporting | Distinguishes missing profiles, restricted requests, rate limits and connection issues |

Pattern clustering and engagement prediction classes exist as Python modules under `ai/`;
they are not currently invoked by the command-line report.

## Basic Usage

Analyze one public profile and collect up to 50 posts:

```powershell
python main.py target_username
```

Specify a maximum number of posts:

```powershell
python main.py target_username --max-posts 25
```

The `@` prefix is optional:

```powershell
python main.py @target_username --max-posts 50
```

Run against a different configuration file:

```powershell
python main.py target_username --config config.yaml
```

## Local Cache

Enable caching to reuse recent profile results:

```powershell
python main.py target_username --cache
```

The cache expiry is controlled by `storage.cache_ttl`, measured in seconds.
The default value is 3600 seconds (one hour).

Failed lookups are not saved in the cache.

## Batch Processing

Create `usernames.txt` with one username per line:

```text
public_account_one
public_account_two
public_account_three
# Lines beginning with # are ignored
```

Run the batch:

```powershell
python main.py --batch-file usernames.txt --cache --max-posts 25
```

Duplicate usernames are processed once. Usernames that fail validation are rejected before
network access begins.

## Command-Line Options

| Option | Description |
|---|---|
| `username` | Public Instagram username; optional only when `--batch-file` is provided |
| `--max-posts NUMBER` | Maximum public posts to analyze; default is 50 |
| `--cache` | Enable local cached results |
| `--batch-file FILE` | Read usernames from a text file |
| `--config FILE` | Use an alternative YAML configuration file |
| `-h`, `--help` | Display command help |

## Generated Reports

For `target_username`, reports are saved in:

```text
output/
└── target_username/
    ├── target_username_analysis.json
    ├── target_username_summary.csv
    ├── target_username_posts.csv
    ├── target_username_report.html
    └── target_username_report.md
```

### Export Descriptions

- `*_analysis.json`: Complete machine-readable profile, posts, and analysis data
- `*_summary.csv`: Flattened analysis metrics
- `*_posts.csv`: One row per analyzed public post
- `*_report.html`: Browser-friendly visual report
- `*_report.md`: Markdown report suitable for documentation

Set `output.compress` to `true` to also generate a ZIP archive.

## Analysis Outputs

The tool can report:

- Follower, following, post, and verification metadata
- Public profile completeness and private/public status
- Average and median engagement metrics
- Total and maximum likes/comments
- Average caption length and word count
- Top and unique hashtags
- Photo versus video distribution
- Posting frequency and active hour/day
- Positive, neutral, and negative sentiment distributions
- Unusual engagement patterns

## Troubleshooting

### “Profile does not exist”

The account may be misspelled, renamed, suspended, or deleted. Check the exact public
username and retry.

### “Instagram restricted this public request”

Instagram may require additional verification or temporarily block unauthenticated access.
Wait, reduce request frequency, and verify the profile in a browser.

### “Instagram temporarily limited requests”

Rate limiting is active or Instagram is restricting requests. Wait before retrying and lower
`max_requests_per_minute` in `config.yaml`.

### “A connection error occurred”

Check your internet connection, proxy/network restrictions, DNS, and firewall settings.

### No posts were retrieved

The profile may be private, have no posts, be unavailable, or temporarily restrict access.
The tool does not bypass these restrictions.

## Tests

Run the unit test suite:

```powershell
python -m pytest -q
```

## Limitations

- Public Instagram pages and APIs may change without notice.
- Instagram can temporarily or permanently limit automated public requests.
- Sentiment and anomaly results are indicators, not definitive claims.
- Engagement and behavioral results depend on post count and data availability.
- Private profiles cannot provide posts or full metadata.
- No follower identity or relationship data should be collected through this tool.
