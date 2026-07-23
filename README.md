# Red Giant Event Platform

Generates the Red Giant Media Agency case-study microsite (event pages +
hub/index + sitemap) from structured data, with SEO metadata and
JSON-LD baked in. See `docs/structural-spec.md` for how the pieces fit
together.

## Setup

```bash
pip install -r requirements.txt
```

## Add the real photos (required — this project never ships placeholder images)

Save these five files exactly as named into `images/`:

| Save as                                  | Source |
|-------------------------------------------|--------|
| `multichoice-content-showcase-event.jpg`   | https://redgiant.co.ke/wp-content/uploads/2024/04/multichoice-content-showcase-event.jpg |
| `dstv-for-business-expo-booth.jpg`         | https://redgiant.co.ke/wp-content/uploads/2024/08/Dstv-For-Business-Expo-booth.jpg |
| `tiktok-empower-workshop-event.jpg`        | https://redgiant.co.ke/wp-content/uploads/2024/03/tiktok-empower-workshop-event.jpg |
| `nairobi-county-ecd-launch.jpeg`           | https://redgiant.co.ke/wp-content/uploads/Nairobi-County-ECD-Launcg-2.jpeg |

Plus the logo, saved into `images/` alongside the event photos (the
orchestrator copies it into `output/assets/` automatically, same as the
event photos):
`red-giant-logo-white.png` from
https://redgiant.co.ke/wp-content/uploads/2024/01/red-giant-logo-white.png

Or, if you have real network access to `redgiant.co.ke`, set
`ENABLE_SCRAPER=true` in `.env` and the `image_agent` will fetch each
`image_source_url` from `data/events.json` automatically on the next
build.

## Build

```bash
python main.py build
```

Output goes to `output/` (gitignore this if you don't want built HTML in
version control — only `data/`, `templates/`, and the agent code are the
real source of truth).

## Adding a new event

1. Add a record to `data/events.json`. Every field in
   `rules/event_rules.yaml: required_event_fields` is mandatory.
2. If its `subtype` doesn't exist yet, add it to `data/taxonomy.json`
   with a `template` (one of the files in `templates/`) and a `group`
   (controls where it lands on the index page).
3. Save its real photo into `images/<filename-you-referenced>`.
4. `python main.py build`.

The `validator` will refuse to build (or will warn, for missing images)
rather than silently shipping a page with fabricated or placeholder
content — that's intentional, not a bug.

## What's real vs. generated here

- `data/events.json` — real Red Giant Media Agency work (client names,
  event types, real photography), sourced from their live portfolio at
  redgiant.co.ke. Exact dates/venues we don't have public confirmation
  of are left `null`/generic rather than invented.
- Everything else — `agents/`, `assembler/`, `seo/`, `scraper/`,
  `templates/`, `utils/` — is original platform code written for this
  project.
