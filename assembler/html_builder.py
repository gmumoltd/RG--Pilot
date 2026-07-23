from jinja2 import Environment, FileSystemLoader, select_autoescape

from config.constants import (
    SITE_URL, ORG_NAME, ORG_TAGLINE, REAL_LOGO, REAL_PHONE, REAL_PHONE_TEL,
    REAL_ADDRESS, REAL_CONTACT_URL, SOCIALS, COLORS,
)
from config.settings import settings
from seo.metadata import build_event_meta, build_listing_meta
from seo.schema import build_event_schema, build_organization_schema
from utils.validator import Validator


def _org_context() -> dict:
    return {
        "name": ORG_NAME,
        "tagline": ORG_TAGLINE,
        "logo": REAL_LOGO,
        "phone": REAL_PHONE,
        "phone_tel": REAL_PHONE_TEL,
        "address": REAL_ADDRESS,
        "contact_url": REAL_CONTACT_URL,
        "socials": SOCIALS,
    }


class HtmlBuilder:
    def __init__(self):
        self.env = Environment(
            loader=FileSystemLoader(str(settings.templates_dir)),
            autoescape=select_autoescape(["html"]),
        )
        self.validator = Validator()

    def render_event_page(self, event: dict, related_events: list[dict]) -> str:
        template = self.env.get_template(event["template"])
        html = template.render(
            event=event,
            related_events=related_events,
            org=_org_context(),
            colors=COLORS,
            meta=build_event_meta(event),
            json_ld=build_event_schema(event),
        )
        self._assert_clean(html, event["slug"])
        return html

    def render_listing_page(self, groups: dict, hero_event: dict, all_slugs: list[str]) -> str:
        template = self.env.get_template("listing.html")
        hero_image_url = f"{SITE_URL}/output/assets/{hero_event['image']}"
        html = template.render(
            groups=groups,
            hero_image=hero_event["image_path"],
            org=_org_context(),
            colors=COLORS,
            meta=build_listing_meta(hero_image_url),
            json_ld=build_organization_schema(all_slugs),
        )
        self._assert_clean(html, "index")
        return html

    def _assert_clean(self, html: str, source_name: str) -> None:
        result = self.validator.validate_no_placeholders(html, source_name)
        if not result.ok:
            raise ValueError("; ".join(result.errors))
