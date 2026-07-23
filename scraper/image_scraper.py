from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from config.settings import settings
from scraper.selector import IMAGE_SELECTORS, EXCLUDE_SRC_SUBSTRINGS
from utils.logger import get_logger

log = get_logger("scraper.image_scraper")


class ImageScraper:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": settings.scraper_user_agent})

    def download_direct(self, image_url: str, dest_filename: str) -> Path | None:
        """
        If image_source_url in events.json already points straight at an
        image file (as it does for every event in this project), just
        download it — no HTML parsing needed.
        """
        return self._download(image_url, dest_filename)

    def find_and_download_from_page(self, page_url: str, dest_filename: str) -> Path | None:
        """Fallback for when only a page URL (not a direct image URL) is known."""
        try:
            resp = self.session.get(page_url, timeout=settings.scraper_timeout_seconds)
            resp.raise_for_status()
        except requests.RequestException as e:
            log.warning("Could not fetch page %s: %s", page_url, e)
            return None

        soup = BeautifulSoup(resp.text, "html.parser")
        image_url = self._select_image(soup, page_url)
        if not image_url:
            log.warning("No suitable image found on %s", page_url)
            return None

        return self._download(image_url, dest_filename)

    def _select_image(self, soup: BeautifulSoup, base_url: str) -> str | None:
        for selector in IMAGE_SELECTORS:
            tag = soup.select_one(selector)
            if not tag:
                continue
            src = tag.get("content") or tag.get("src")
            if not src:
                continue
            if any(bad in src.lower() for bad in EXCLUDE_SRC_SUBSTRINGS):
                continue
            return urljoin(base_url, src)
        return None

    def _download(self, image_url: str, dest_filename: str) -> Path | None:
        if not settings.enable_scraper:
            log.info("Scraper disabled (ENABLE_SCRAPER!=true) — skipping download of %s", image_url)
            return None

        settings.images_dir.mkdir(parents=True, exist_ok=True)
        dest = settings.images_dir / dest_filename
        try:
            resp = self.session.get(image_url, timeout=settings.scraper_timeout_seconds, stream=True)
            resp.raise_for_status()
        except requests.RequestException as e:
            log.warning("Failed to download %s: %s", image_url, e)
            return None

        with open(dest, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)

        log.info("Saved %s -> %s", image_url, dest)
        return dest
