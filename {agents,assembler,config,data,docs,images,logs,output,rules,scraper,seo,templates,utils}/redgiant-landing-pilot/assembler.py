import json
from jinja2 import Template

def render_event_page(event, content, images, related_events, subtype_config):
    schema_data = {
        "@context": "https://schema.org",
        "@type": "Event",
        "name": event["title"],
        "startDate": event["date"],
        "location": {
            "@type": "Place",
            "name": event["venue"],
            "address": event["location"]
        },
        "organizer": {
            "@type": "Organization",
            "name": "Red Giant Media Agency",
            "url": "https://redgiant.co.ke"
        },
        "description": content["meta_description"],
        "image": [images["hero_image_url"]]
    }
    
    schema_json_str = json.dumps(schema_data, indent=2)

    stitch_template = """<!DOCTYPE html>
<html class="dark" lang="en">
<head>
    <meta charset="utf-8"/>
    <meta content="width=device-width, initial-scale=1.0" name="viewport"/>
    <title>{{ content.title_tag }}</title>
    <meta name="description" content="{{ content.meta_description }}"/>
    <script type="application/ld+json">
    {{ schema_json | safe }}
    </script>
    <script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&amp;display=swap" rel="stylesheet"/>
    <link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&amp;display=swap" rel="stylesheet"/>
    <script id="tailwind-config">
          tailwind.config = {
            darkMode: "class",
            theme: {
              extend: {
                "colors": {
                        "surface": "#0c1322",
                        "surface-container-high": "#232a3a",
                        "surface-container-low": "#141b2b",
                        "on-surface": "#dce2f7",
                        "on-surface-variant": "#e4bebc",
                        "surface-variant": "#2e3545",
                        "secondary": "#e9c349",
                        "primary": "#ffb3b1",
                        "surface-container": "#191f2f",
                        "surface-container-lowest": "#070e1d",
                        "primary-container": "#ff535b",
                        "on-primary-container": "#5b000e"
                },
                "spacing": {
                        "grid-gutter": "24px",
                        "section-gap-desktop": "128px",
                        "section-gap-mobile": "64px",
                        "container-max-width": "1280px"
                }
              }
            }
          }
    </script>
    <style>
        body { background-color: #0c1322; color: #dce2f7; scroll-behavior: smooth; }
        .gold-badge { border: 1px solid #e9c349; background: rgba(233, 195, 73, 0.1); color: #e9c349; }
        .glass-header { backdrop-filter: blur(12px); background: rgba(12, 19, 34, 0.8); }
        .card-border { border: 1px solid #2e3545; }
    </style>
</head>
<body class="font-body-md overflow-x-hidden">

<nav class="fixed top-0 w-full z-50 flex justify-between items-center px-grid-gutter py-4 max-w-container-max-width mx-auto left-1/2 -translate-x-1/2 glass-header border-b border-surface-variant">
    <a href="index.html" class="font-bold text-xl text-primary">RED GIANT</a>
    <div class="hidden md:flex gap-8 items-center">
        <a class="text-primary border-b-2 border-primary pb-1 text-xs font-bold" href="index.html">Events Directory</a>
        <a class="text-on-surface-variant text-xs font-bold hover:text-primary" href="#about">About</a>
        <a class="text-on-surface-variant text-xs font-bold hover:text-primary" href="#highlights">Highlights</a>
        <a class="text-on-surface-variant text-xs font-bold hover:text-primary" href="#related">Related Events</a>
    </div>
    <button class="bg-primary-container text-on-primary-container text-xs font-bold px-6 py-3 rounded-lg">
        Register Now
    </button>
</nav>

<header class="relative min-h-screen flex items-center pt-24 overflow-hidden">
    <div class="absolute inset-0 z-0">
        <div class="absolute inset-0 bg-gradient-to-t from-surface via-surface/60 to-transparent z-10"></div>
        <img alt="{{ images.hero_image_alt }}" class="w-full h-full object-cover" src="{{ images.hero_image_url }}"/>
    </div>
    <div class="relative z-20 max-w-container-max-width mx-auto px-grid-gutter w-full">
        <div class="max-w-4xl space-y-8">
            <span class="gold-badge text-xs font-bold px-4 py-2 inline-block">{{ subtype_config.display_name }}</span>
            <h1 class="text-4xl md:text-6xl font-extrabold text-on-surface uppercase max-w-3xl">
                {{ content.h1 }}
            </h1>
            <div class="flex flex-col md:flex-row gap-8 items-start md:items-center">
                <div class="flex items-center gap-3">
                    <span class="material-symbols-outlined text-primary">calendar_month</span>
                    <p class="text-lg font-semibold">{{ event.date }} | {{ event.venue }}, {{ event.location }}</p>
                </div>
                <button class="bg-primary-container text-on-primary-container text-sm font-bold px-8 py-4 rounded-lg shadow-xl">
                    Reserve VIP Access
                </button>
            </div>
        </div>
    </div>
</header>

<section id="about" class="py-16 bg-surface">
    <div class="max-w-container-max-width mx-auto px-grid-gutter grid grid-cols-1 md:grid-cols-12 gap-16 items-center">
        <div class="md:col-span-7 space-y-8">
            <h2 class="text-3xl font-bold text-on-surface">About the Event</h2>
            <p class="text-lg text-on-surface-variant leading-relaxed">
                {{ content.overview_text }}
            </p>
        </div>
        <div class="md:col-span-5">
            <div class="bg-surface-container-low p-8 card-border rounded-xl">
                <span class="material-symbols-outlined text-secondary text-5xl mb-6">workspace_premium</span>
                <h3 class="text-xl font-bold text-on-surface mb-4">Red Giant Guarantee</h3>
                <p class="text-on-surface-variant mb-6">High-impact brand activation and corporate event management in Kenya.</p>
            </div>
        </div>
    </div>
</section>

<section id="highlights" class="py-16 bg-surface-container-lowest">
    <div class="max-w-container-max-width mx-auto px-grid-gutter">
        <h2 class="text-3xl font-bold mb-8">Event Highlights</h2>
        <div class="bg-surface-container p-8 card-border rounded-xl text-on-surface-variant leading-relaxed">
            {{ content.dynamic_block }}
        </div>
    </div>
</section>

<section id="related" class="py-16 bg-surface">
    <div class="max-w-container-max-width mx-auto px-grid-gutter">
        <h2 class="text-3xl font-bold mb-8">Related Events</h2>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
            {% for rel in related_events %}
            <a href="{{ rel.slug }}.html" class="bg-surface-container rounded-xl card-border p-6 block hover:border-primary">
                <span class="text-xs font-bold text-primary">{{ rel.subtype }}</span>
                <h4 class="text-xl font-bold text-white mt-2">{{ rel.title }}</h4>
            </a>
            {% endfor %}
        </div>
    </div>
</section>

<footer class="w-full py-12 px-grid-gutter bg-surface-container-lowest border-t border-surface-variant text-center md:text-left">
    <div class="max-w-container-max-width mx-auto flex flex-col md:flex-row justify-between items-center gap-6">
        <p class="text-on-surface-variant text-sm">© 2026 Red Giant Media Agency (Nairobi, Kenya). All Rights Reserved.</p>
        <div class="flex gap-4 text-xs font-bold text-on-surface-variant">
            <a href="index.html" class="hover:text-primary">Directory Index</a>
            <a href="sitemap.xml" class="hover:text-primary">XML Sitemap</a>
        </div>
    </div>
</footer>

</body>
</html>"""

    template = Template(stitch_template)
    rendered_html = template.render(
        event=event,
        content=content,
        images=images,
        related_events=related_events,
        subtype_config=subtype_config,
        schema_json=schema_json_str
    )

    slug = content["slug"]
    output_path = f"output/{slug}.html"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(rendered_html)
        
    return slug