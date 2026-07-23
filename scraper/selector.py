"""
Selector config for image_scraper.py. Kept separate from the scraper logic
so updating for a redesigned source site doesn't mean touching request/
retry code.
"""

# Tried in order against a BeautifulSoup-parsed page; first match wins.
IMAGE_SELECTORS = [
    "meta[property='og:image']",       # most reliable — one canonical image per page
    "article img",
    ".wp-block-image img",
    "img.wp-post-image",
    "img",                              # last resort — first <img> on the page
]

# Skip anything matching these (nav icons, logos, tracking pixels).
EXCLUDE_SRC_SUBSTRINGS = [
    "logo",
    "icon",
    "sprite",
    "pixel",
    "avatar",
]

MIN_IMAGE_WIDTH_HINT_PX = 400  # used only if width/height attrs are present
