from config.constants import SITE_URL, ORG_NAME


def build_event_meta(event: dict) -> dict:
    canonical = f"{SITE_URL}/{event['slug']}.html"
    return {
        "title": f"{event['title']} | {ORG_NAME}",
        "og_title": f"{event['title']} | {ORG_NAME}",
        "description": event["description"],
        "canonical": canonical,
        "og_image": f"{SITE_URL}/output/assets/{event['image']}",
    }


def build_listing_meta(hero_image_url: str) -> dict:
    return {
        "title": f"Case Studies | {ORG_NAME}",
        "og_title": f"Case Studies | {ORG_NAME}",
        "description": (
            "Real events, expos, and activations delivered by Red Giant Media "
            "Agency — Kenya's No 1 Experiential & Events Agency, based in Nairobi."
        ),
        "canonical": f"{SITE_URL}/index.html",
        "og_image": hero_image_url,
    }
