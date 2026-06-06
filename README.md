# Product Intel

Local daily product intelligence for beginner cross-border ecommerce research.

The MVP watches English-language demand signals, starts with Reddit automation, and creates:

- `reports/YYYY-MM-DD-daily-product-intel.md`
- `data/opportunity-trends.csv`

## Setup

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
