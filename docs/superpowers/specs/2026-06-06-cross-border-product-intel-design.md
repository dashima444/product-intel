# Cross-Border Product Intelligence Daily Design

Date: 2026-06-06

## Goal

Build a semi-automated daily intelligence system for a beginner cross-border ecommerce operator. The system monitors English-language communities and public product signals to find product categories that may be warming up before they become obvious in every marketplace.

The first version is not an automated "winning product" machine. It is a disciplined research workflow that produces a short daily report and maintains a trend database for later review.

## User Context

- Experience level: beginner.
- Budget stage: USD 0-300.
- Inventory strategy: no stocking in the first phase.
- Primary objective: find information gaps and validate product ideas before spending money.
- Output preference: local files first, then migrate later if useful.

## Market Scope

The system uses the United States as the strongest signal market, but it does not assume the user should sell into the United States first.

Initial observed markets:

- United States
- Canada
- United Kingdom
- Australia

The strategy is to use English-language communities as a trend radar, then compare whether similar demand appears in adjacent English-speaking markets where competition may be lower.

## Category Scope

The first version focuses on two beginner-friendly category families:

- Home, organization, and cleaning tools
- Travel, outdoor, and EDC small gear

The system should avoid early-stage recommendations in high-risk categories:

- Food
- Medicine
- Medical devices
- Regulated health claims
- Children's safety products
- Branded or IP-sensitive products
- Heavy, fragile, or high-return products

## Data Sources

### Reddit: Demand Source

Reddit is the core source for user problems, complaints, recommendations, alternatives, and real usage contexts.

Initial subreddit groups:

- Home: `r/HomeImprovement`, `r/CleaningTips`, `r/organization`, `r/Declutter`, `r/DIY`, `r/BuyItForLife`, `r/Frugal`
- Travel and outdoor: `r/onebag`, `r/ManyBaggers`, `r/CampingGear`, `r/Ultralight`, `r/EDC`, `r/TravelHacks`, `r/backpacking`

Important language signals:

- `looking for`
- `recommend`
- `alternative`
- `worth it`
- `annoying`
- `hate`
- `problem with`
- `best way to`
- `compact`
- `lightweight`
- `easy to clean`
- `space saving`

### YouTube: Content and Comment Validation

YouTube is used to validate whether a concept can spread through content, reviews, comparisons, unboxings, setup videos, or comment demand.

The first version can use YouTube as an enrichment source rather than a heavy automated scraper.

### Product Hunt and Kickstarter: New Concept Sources

These sources help detect emerging product concepts before they are fully commoditized.

Useful areas:

- Desk tools
- Travel gear
- Small home devices
- Outdoor accessories
- Organization and storage products

### Amazon: Sales Validation Source

Amazon is not treated as the earliest discovery source. It is used to validate whether demand has started converting into sales.

Useful Amazon checks:

- Best Sellers
- New Releases
- Movers & Shakers
- Review pain points
- Price range
- Competitive density

The first version should not automatically scrape TikTok. TikTok is important, but it is unstable and noisy for a first system. Instead, the report should include manual TikTok check keywords for opportunities worth deeper research.

## Daily Workflow

1. Read source and keyword configuration from local config files.
2. Collect recent public signals from the selected communities and sources.
3. Filter content by category, keywords, and market relevance.
4. Cluster similar signals into product concepts.
5. Summarize evidence for each concept.
6. Score each concept.
7. Generate a daily Markdown report with the top 3-5 opportunities.
8. Append all candidate opportunities to the CSV trend database.

The report should prefer a few high-quality opportunities over a large noisy list.

## Scoring Model

Each opportunity receives four core scores from 1 to 5.

### Content Breakout Score

Measures whether the concept is easy to demonstrate through short videos, reviews, comparisons, or before-and-after content.

High score signals:

- Obvious use case
- Visual transformation
- Solves a common daily annoyance
- Easy to show in a short clip
- Likely to produce comments such as "need this" or "where can I buy this"

### Sales Validation Score

Measures whether people appear willing to buy similar products.

High score signals:

- Related Amazon products appear in rising lists or new release lists
- Comments show purchase intent
- Review or comparison videos exist
- Kickstarter or Product Hunt activity shows real interest
- Price range fits the beginner target, roughly USD 10-30

### Competition Crowding Score

Measures how crowded or risky the opportunity is. A higher score means more crowding and more danger.

High crowding signals:

- Amazon search results show many identical white-label products
- Price competition is severe
- Top competitors have many reviews
- Product photos, titles, and feature claims are nearly identical
- The product has already been heavily covered by short-video trend accounts

### Beginner Fit Score

Measures whether the opportunity is appropriate for a beginner with a USD 0-300 research budget.

High score signals:

- Small and lightweight
- Simple after-sales requirements
- No strong certification burden
- Low IP risk
- Supply chain likely available through Alibaba or 1688
- Differentiation possible through bundle, size, color, scenario, instruction, packaging, or target user

## Opportunity Status

Each opportunity receives one status:

- `observe`: signal exists, but evidence is not strong enough yet.
- `deep_dive`: worth researching suppliers, competitors, and TikTok manually.
- `reject`: risk, crowding, regulation, or evidence quality is unacceptable.
- `sample_candidate`: may be worth buying samples later if budget allows.

The daily report should feature only `deep_dive` and `sample_candidate` opportunities. `observe` and `reject` records should remain in the CSV database for learning and review.

## Report Output

Daily reports are stored under:

```text
reports/
```

Example filename:

```text
reports/2026-06-06-daily-product-intel.md
```

Report structure:

```markdown
# Daily Product Intelligence - 2026-06-06

## Top Opportunities

### 1. Compact sink-side drying rack
- Category:
- Market signal:
- Why it may rise:
- Evidence:
- Content breakout score:
- Sales validation score:
- Competition crowding:
- Beginner fit:
- Risk tags:
- Recommended action:

## Watchlist

## Rejected Signals

## TikTok Manual Check Keywords

## Tomorrow's Search Focus
```

## Trend Database Output

Trend data is stored under:

```text
data/opportunity-trends.csv
```

CSV fields:

```csv
date,category,product_concept,target_markets,source_platform,source_community,source_url,signal_type,evidence_summary,content_breakout_score,sales_validation_score,competition_crowding_score,beginner_fit_score,risk_tags,status,next_action,tiktok_check_keywords
```

The CSV exists so the user can review patterns after 7-14 days:

- Which categories appear repeatedly.
- Which signals move from Reddit demand to Amazon or YouTube validation.
- Which opportunities are US-heavy and which also appear in Canada, the UK, or Australia.

## Initial File Structure

```text
product-intel/
  reports/
  data/
  config/
    sources.yaml
    keywords.yaml
    scoring-rules.md
  docs/
    superpowers/
      specs/
        2026-06-06-cross-border-product-intel-design.md
```

## Failure Handling

- If one source fails, the report should note the failure and continue with other sources.
- If evidence is weak, mark the opportunity as `observe`.
- If regulation, IP, logistics, or support risk is high, mark the opportunity as `reject`.
- If multiple signals describe the same concept, merge them rather than recommending duplicates.

## First Phase Success Criteria

After 7-14 days, the system is successful if it produces:

- A readable daily report with 3-5 useful opportunities per day.
- A CSV trend database with enough structured records to review recurring categories.
- Clear rejection reasons that teach the user what to avoid.
- At least a few `deep_dive` candidates worth manual TikTok and supplier research.

## Upgrade Path

Phase 1: Local Markdown reports and CSV trend database.

Phase 2: Migrate the database to Notion or Google Sheets if the daily workflow proves useful.

Phase 3: Add a structured manual TikTok review checklist for `deep_dive` opportunities.

Phase 4: Add supplier search, competitor mapping, and sample candidate tracking.

Phase 5: Add alerts when a keyword or product concept warms up for several consecutive days.
