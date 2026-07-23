"""
Static brand/site constants for Red Giant Media Agency.

These are facts about the real business (confirmed against redgiant.co.ke)
and shouldn't change per-build. Anything that changes per environment
(paths, API keys, feature flags) belongs in settings.py / .env instead.
"""

SITE_URL = "https://redgiant.co.ke"
ORG_NAME = "Red Giant Media Agency"
ORG_TAGLINE = "Kenya's No. 1 Experiential & Events Agency"

REAL_LOGO = "assets/red-giant-logo-white.png"
REAL_LOGO_FILENAME = "red-giant-logo-white.png"
SITE_ASSETS = [REAL_LOGO_FILENAME]  # copied from images/ into output/assets/ on every build
REAL_PHONE = "+254 723 258874"
REAL_PHONE_TEL = "tel:+254723258874"
REAL_ADDRESS = "FCB Mihrab, 7th Floor, Lenana Road, Nairobi"
REAL_CONTACT_URL = "https://redgiant.co.ke/#contact"

SOCIALS = {
    "Facebook": "https://www.facebook.com/RedGiantMediaAgency",
    "Instagram": "https://www.instagram.com/redgiantke/",
    "LinkedIn": "https://www.linkedin.com/company/redgiantmedia/",
    "TikTok": "https://www.tiktok.com/@redgiantmarketingagency",
}

# Design tokens shared by every template (kept here so template + any
# future non-HTML surface, e.g. an email or PDF export, stay in sync).
COLORS = {
    "ink": "#17140F",
    "paper": "#F5F1E8",
    "paper2": "#EDE6D6",
    "ember": "#C63A2E",
    "ember_dark": "#9C2B22",
    "gold": "#D9A441",
    "slate": "#4A4640",
    "line": "#DED5BE",
}
