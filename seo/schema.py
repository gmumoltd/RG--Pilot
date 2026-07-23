from config.constants import SITE_URL, ORG_NAME, REAL_LOGO, REAL_ADDRESS, REAL_PHONE, SOCIALS


def build_event_schema(event: dict) -> dict:
    schema = {
        "@context": "https://schema.org",
        "@type": "Event",
        "name": event["title"],
        "location": {
            "@type": "Place",
            "name": event["location"],
            "address": event["location"],
        },
        "description": event["description"],
        "organizer": {"@type": "Organization", "name": ORG_NAME, "url": SITE_URL},
        "image": [f"{SITE_URL}/output/assets/{event['image']}"],
        "performer": {"@type": "Organization", "name": event["client"]},
    }
    if event.get("year"):
        schema["startDate"] = event["year"]
    return schema


def build_organization_schema(event_slugs: list[str]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": ORG_NAME,
        "url": SITE_URL,
        "logo": f"{SITE_URL}/{REAL_LOGO}",
        "address": REAL_ADDRESS,
        "telephone": REAL_PHONE,
        "sameAs": list(SOCIALS.values()),
        "event": [f"{SITE_URL}/{slug}.html" for slug in event_slugs],
    }
