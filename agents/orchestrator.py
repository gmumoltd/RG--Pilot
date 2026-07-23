import csv
from datetime import datetime, timezone

from agents.content_agent import ContentAgent
from agents.image_agent import ImageAgent
from agents.linking_agent import LinkingAgent
from assembler.html_builder import HtmlBuilder
from config.constants import SITE_ASSETS
from config.settings import settings
from seo.sitemap import build_sitemap_xml
from utils.file_manager import write_text, clean_dir, copy_image_if_present
from utils.logger import get_logger

log = get_logger("agents.orchestrator")


class Orchestrator:
    """
    Coordinates the full build. Note on logs/token_usage.csv: it logs real,
    measurable build metrics (duration, page/event counts, which events
    shipped without a photo) — it does NOT contain LLM token estimates.
    Fabricating token numbers with no way to measure them isn't something
    this platform does; if real token accounting is ever needed, wire an
    actual usage-reporting API into this method rather than guessing.
    """

    def __init__(self):
        self.content_agent = ContentAgent()
        self.image_agent = ImageAgent()
        self.linking_agent = LinkingAgent()
        self.html_builder = HtmlBuilder()

    def build(self) -> None:
        settings.ensure_dirs()
        started = datetime.now(timezone.utc)
        log.info("Build started")

        bundle = self.content_agent.load()
        events = self.image_agent.resolve(bundle.events)

        clean_dir(settings.output_dir, keep=("assets",))

        for filename in SITE_ASSETS:
            if not copy_image_if_present(settings.images_dir, filename, settings.output_dir / "assets"):
                log.warning(
                    "Site asset missing: save %s into images/ (source: "
                    "https://redgiant.co.ke/wp-content/uploads/2024/01/%s)",
                    filename, filename,
                )

        pages_written = 0
        missing_images = []

        for event in events:
            related = self.linking_agent.related_events(event, events)
            html = self.html_builder.render_event_page(event, related)
            write_text(settings.output_dir / f"{event['slug']}.html", html)
            pages_written += 1
            if not event["image_available"]:
                missing_images.append(event["slug"])

        groups = self.linking_agent.group_for_listing(events)
        hero_event = events[0]
        listing_html = self.html_builder.render_listing_page(
            groups, hero_event, [e["slug"] for e in events]
        )
        write_text(settings.output_dir / "index.html", listing_html)
        pages_written += 1

        sitemap_xml = build_sitemap_xml([e["slug"] for e in events])
        write_text(settings.sitemap_file, sitemap_xml)

        finished = datetime.now(timezone.utc)
        self._log_run(started, finished, pages_written, len(events), missing_images)

        log.info("Build complete: %d pages written to %s", pages_written, settings.output_dir)
        if missing_images:
            log.warning(
                "%d event(s) built without a real photo (placeholder-free by "
                "design — see rules/event_rules.yaml): %s",
                len(missing_images), ", ".join(missing_images),
            )

    def _log_run(self, started, finished, pages_written, event_count, missing_images) -> None:
        settings.token_log_file.parent.mkdir(parents=True, exist_ok=True)
        is_new = not settings.token_log_file.exists()
        with open(settings.token_log_file, "a", newline="") as f:
            writer = csv.writer(f)
            if is_new:
                writer.writerow([
                    "started_utc", "finished_utc", "duration_seconds",
                    "pages_written", "event_count", "events_missing_images",
                ])
            writer.writerow([
                started.isoformat(), finished.isoformat(),
                round((finished - started).total_seconds(), 3),
                pages_written, event_count, ";".join(missing_images),
            ])
