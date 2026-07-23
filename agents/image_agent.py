from config.settings import settings
from scraper.image_scraper import ImageScraper
from utils.file_manager import copy_image_if_present
from utils.logger import get_logger

log = get_logger("agents.image_agent")


class ImageAgent:
    def __init__(self):
        self.scraper = ImageScraper()

    def resolve(self, events: list[dict]) -> list[dict]:
        """
        For each event, make sure images/<filename> exists (scraping it if
        ENABLE_SCRAPER=true and it's missing), then copy it into
        output/assets/ and attach the relative path the templates should
        use. Events with no available image are flagged, never given a
        stand-in image.
        """
        output_assets_dir = settings.output_dir / "assets"
        resolved = []

        for event in events:
            filename = event["image"]
            local_path = settings.images_dir / filename

            if not local_path.exists() and settings.enable_scraper:
                self.scraper.download_direct(event["image_source_url"], filename)

            copied = copy_image_if_present(settings.images_dir, filename, output_assets_dir)

            event = dict(event)
            if copied:
                event["image_path"] = f"assets/{filename}"
                event["image_available"] = True
            else:
                log.warning(
                    "No local image for '%s' — save %s as images/%s "
                    "(source: %s) and rebuild to fix this",
                    event["slug"], filename, filename, event.get("image_source_url", "unknown"),
                )
                # Do not fabricate a stand-in image — leave the path pointing
                # at where the real file belongs so it "just works" the
                # moment it's added, and let the template show a broken/
                # missing image rather than something misleading.
                event["image_path"] = f"assets/{filename}"
                event["image_available"] = False

            resolved.append(event)

        return resolved
