# Product Intel

Local daily product intelligence for beginner cross-border ecommerce research.

The MVP watches English-language demand signals, starts with Reddit automation, and creates:

- `reports/YYYY-MM-DD-daily-product-intel.md`
- `data/opportunity-trends.csv`

## Setup

Requires Python 3.10 or newer.

```powershell
cd C:\Users\Administrator\product-intel
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

## Run

```powershell
product-intel run --date 2026-06-06
```

Use dry-run mode to print the report without writing files:

```powershell
product-intel run --date 2026-06-06 --dry-run
```

## Source Policy

Reddit is the first automated source. Amazon, YouTube, Product Hunt, Kickstarter, and TikTok are included as manual validation links for each opportunity so the first version stays stable and beginner-friendly.

## Manual Signals

If Reddit blocks collection or you want to research other sources first, copy `data/manual-signals.example.csv` to `data/manual-signals.csv` and add rows from YouTube, Product Hunt, Kickstarter, Amazon, or other public pages.

Required columns:

```csv
category_key,source_platform,source_community,source_url,title,body,score,comments_count,created_at
```

Supported `category_key` values in the default config:

- `home`
- `travel_outdoor_edc`

Example run:

```powershell
Copy-Item data\manual-signals.example.csv data\manual-signals.csv
product-intel run --date 2026-06-07 --project-root .
```

## Current Limitations

- Reddit is the only automated source in the MVP.
- Amazon, YouTube, Product Hunt, Kickstarter, and TikTok are manual validation links.
- Scores are heuristic research aids, not investment or inventory advice.
- The system is designed for early research and should not be used as the sole reason to buy inventory.
