import os
import json
import asyncio
from anthropic import Anthropic
from assembler import render_event_page

client = Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

with open("rules.json", "r") as f:
    RULES = json.load(f)

with open("events.json", "r") as f:
    EVENTS = json.load(f)

os.makedirs("output", exist_ok=True)
token_log = []

async def generate_content_subagent(event):
    subtype_config = RULES["subtypes"][event["subtype"]]
    prompt = f"""
    You are Subagent 1 (Content & SEO).
    Rules: {json.dumps(subtype_config)}
    Event: {json.dumps(event)}

    Return ONLY a raw JSON object with:
    - title_tag: formatted per title_format rule
    - meta_description: high-converting SEO meta description (150 chars)
    - h1: formatted per h1_format rule
    - slug: URL slug based on title
    - overview_text: 2 compelling paragraphs tailored for Kenya market
    - dynamic_block: dynamic bullet points or text based on subtype required_sections
    """
    
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )
    
    token_log.append({
        "page": event["title"],
        "subagent": "Content/SEO",
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens
    })
    
    clean_json = response.content[0].text.strip().replace("```json", "").replace("```", "")
    return json.loads(clean_json)

async def generate_image_subagent(event, content_data):
    subtype_config = RULES["subtypes"][event["subtype"]]
    prompt = f"""
    You are Subagent 2 (Image Sourcing).
    Event: {event['title']}
    Rules: {json.dumps(subtype_config['seo'])}

    Return ONLY a raw JSON object with:
    - hero_image_url: "https://lh3.googleusercontent.com/aida-public/AB6AXuBLSXKL_JPO_GxpmoSJxkRIZZLLXJX1yWr-JTvttLnNhA4Opqc2zvIqksKH0QI8u1hsB1SrVA57hRKpN5CBCM7gd73qxKpZnAnb3z7pl6qShEY0Eodp_ZKQSJz-1O-_18URwvAq0xoHMMeIiiFwak-D5xtr9WD0FovK08zpS3XCdfpU1SmL1mmNMnrabyGvT2ZjKl_SB1u0Ealh-vzAb14gxWGb20zfI2bpUCnGzy3oR8XcttbLiaFfqw"
    - hero_image_alt: descriptive SEO alt text for hero image
    """
    
    response = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}]
    )
    
    token_log.append({
        "page": event["title"],
        "subagent": "Image Sourcing",
        "input_tokens": response.usage.input_tokens,
        "output_tokens": response.usage.output_tokens
    })
    
    clean_json = response.content[0].text.strip().replace("```json", "").replace("```", "")
    return json.loads(clean_json)

async def main():
    print("🚀 Building Red Giant Landing Pages...")
    generated_pages = []

    for event in EVENTS:
        print(f"  ⚡ Generating: {event['title']}")
        content = await generate_content_subagent(event)
        images = await generate_image_subagent(event, content)
        
        subtype_config = RULES["subtypes"][event["subtype"]]
        related = [
            {"title": e["title"], "subtype": RULES["subtypes"][e["subtype"]]["display_name"], "slug": RULES["subtypes"][e["subtype"]]["seo"]["slug_prefix"] + "-" + e["id"]}
            for e in EVENTS if e["subtype"] == event["subtype"] and e["id"] != event["id"]
        ]
        
        slug = render_event_page(event, content, images, related, subtype_config)
        generated_pages.append({
            "title": event["title"],
            "subtype": subtype_config["display_name"],
            "slug": slug
        })

    # Generate directory index
    listing_links = "".join([f'<li><strong>[{p["subtype"]}]</strong> <a href="{p["slug"]}.html">{p["title"]}</a></li>' for p in generated_pages])
    index_html = f"""<!DOCTYPE html><html><head><title>Red Giant Events Directory</title></head><body style="font-family:sans-serif;padding:40px;"><h1>Red Giant Media Agency Directory</h1><ul>{listing_links}</ul></body></html>"""
    with open("output/index.html", "w") as f:
        f.write(index_html)

    # Generate sitemap.xml
    urls = "".join([f"<url><loc>https://redgiant.co.ke/events/{p['slug']}.html</loc></url>" for p in generated_pages])
    sitemap_xml = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
    with open("output/sitemap.xml", "w") as f:
        f.write(sitemap_xml)

    print("\n✅ Build complete! Check output/ folder.")

if __name__ == "__main__":
    asyncio.run(main())