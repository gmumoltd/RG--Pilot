"""
Environment-driven settings. Anything that differs between a dev machine,
CI, and production (paths, timeouts, feature flags, secrets) lives here —
never hardcode it in agents/ or assembler/.
"""
import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent


@dataclass
class Settings:
    root_dir: Path = ROOT_DIR

    data_dir: Path = ROOT_DIR / "data"
    output_dir: Path = ROOT_DIR / "output"
    images_dir: Path = ROOT_DIR / "images"
    logs_dir: Path = ROOT_DIR / "logs"
    templates_dir: Path = ROOT_DIR / "templates"
    rules_dir: Path = ROOT_DIR / "rules"

    events_file: Path = ROOT_DIR / "data" / "events.json"
    taxonomy_file: Path = ROOT_DIR / "data" / "taxonomy.json"
    rules_file: Path = ROOT_DIR / "rules" / "event_rules.yaml"
    sitemap_file: Path = ROOT_DIR / "output" / "sitemap.xml"
    token_log_file: Path = ROOT_DIR / "logs" / "token_usage.csv"

    # Scraper behaviour — off by default so `main.py build` never makes
    # network calls unless someone explicitly opts in via .env.
    enable_scraper: bool = field(default_factory=lambda: os.getenv("ENABLE_SCRAPER", "false").lower() == "true")
    scraper_user_agent: str = field(default_factory=lambda: os.getenv(
        "SCRAPER_USER_AGENT",
        "RedGiantEventPlatformBot/1.0 (+https://redgiant.co.ke)"
    ))
    scraper_timeout_seconds: int = field(default_factory=lambda: int(os.getenv("SCRAPER_TIMEOUT_SECONDS", "15")))

    firecrawl_api_key: str = field(default_factory=lambda: os.getenv("FIRECRAWL_API_KEY", ""))

    def ensure_dirs(self) -> None:
        for d in (self.output_dir, self.images_dir, self.logs_dir):
            d.mkdir(parents=True, exist_ok=True)


settings = Settings()
