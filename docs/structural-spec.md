# Structural Spec — Red Giant Event Platform

## Pipeline

```
data/events.json + data/taxonomy.json
        │
        ▼
agents/content_agent.py    → loads + validates event records
        │
        ▼
agents/image_agent.py      → resolves each event's local image
        │                     (checks images/, optionally scrapes via
        │                      scraper/image_scraper.py if ENABLE_SCRAPER=true)
        ▼
agents/linking_agent.py    → builds hub-and-spoke related-event links
        │                     + taxonomy groupings for the listing page
        ▼
seo/metadata.py, schema.py → per-event meta tags + JSON-LD
        │
        ▼
assembler/html_builder.py  → renders templates/*.html via Jinja2
        │
        ▼
seo/sitemap.py              → writes output/sitemap.xml
        │
        ▼
agents/orchestrator.py      → wires all of the above, logs the run to
                               logs/token_usage.csv, writes output/
```

`main.py` is the only entry point (`python main.py build`). Nothing else
should be run directly — agents are composable but the orchestrator owns
run order and error handling.

## Why agents are split this way

- **content_agent** only knows about data shape and validation. It never
  touches HTML or the filesystem beyond reading `data/`.
- **image_agent** isolates the one part of the pipeline with an external
  dependency (real photography) that can legitimately be missing on a
  given machine. It fails soft (logs a warning, flags the event) rather
  than fabricating a placeholder image or crashing the whole build.
- **linking_agent** is deliberately dumb — it only knows about slugs and
  taxonomy groups, not HTML, so the interlinking logic can be reused if a
  future template needs a different link shape (e.g. "related by client"
  instead of "related by category").
- **assembler** is the only module allowed to import Jinja2 or know that
  output is HTML. If the platform ever needs to also emit a PDF one-pager
  or an email digest from the same data, that's a new assembler, not a
  rewrite of the agents.

## Known limitations

- `scraper/image_scraper.py` needs real outbound network access to
  `redgiant.co.ke` (or wherever `image_source_url` points). It is
  disabled by default (`ENABLE_SCRAPER=false` in `.env`) so a normal
  `python main.py build` never silently makes network calls.
- No event in `data/events.json` currently has a confirmed exact date or
  venue beyond "Nairobi, Kenya" — those fields are `null`/generic rather
  than guessed. See `rules/event_rules.yaml: honesty`.
