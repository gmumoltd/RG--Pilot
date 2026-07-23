from datetime import datetime

from config.constants import SITE_URL


def build_sitemap_xml(slugs: list[str]) -> str:
    today = datetime.now().strftime("%Y-%m-%d")
    urls = [(f"{SITE_URL}/index.html", "1.0")]
    urls += [(f"{SITE_URL}/{slug}.html", "0.8") for slug in slugs]

    entries = "\n".join(
        f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{today}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>{priority}</priority>
  </url>"""
        for loc, priority in urls
    )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>"""
