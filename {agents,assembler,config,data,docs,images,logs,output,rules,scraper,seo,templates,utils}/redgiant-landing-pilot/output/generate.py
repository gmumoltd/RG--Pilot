#!/usr/bin/env python3
"""
Assembler script — Layer 1 of the RGMA pilot architecture.
Merges: events.json (data) + rules.json (rules engine) + seo_spec.md (Layer 0 spec)
into: static, cross-linked HTML event pages + index.html + sitemap.xml

IMPORTANT (flagged, not hidden): this sandbox has no live network access, so the
Subagent 2 "scrape redgiant.co.ke" step cannot actually fire an HTTP request here.
IMAGE_POOL below stands in for that subagent's *output* — rule-compliant filename
and alt-text generation is real and rules-driven; the source bytes are placeholders.
In production, IMAGE_POOL would be populated by an actual scrape+select call.
"""
import json, re, os, datetime

BASE = "/home/claude"
OUT = f"{BASE}/output"
os.makedirs(OUT, exist_ok=True)

events = json.load(open("/mnt/user-data/uploads/events.json"))
rules = json.load(open("/mnt/user-data/uploads/rules.json"))
DOMAIN = rules["default_domain"]
TODAY = datetime.date.today().isoformat()

ORG = {
    "name": "Red Giant Media Agency",
    "address": "FCB Mihrab, Ring Road Kilimani, Nairobi, Kenya",
    "url": f"https://{DOMAIN}",
}

# --- Placeholder image pool (stand-in for Subagent 2's scrape+select output) ---
# Keyed by subtype -> [hero_url, secondary_url]. Real pipeline: scrape redgiant.co.ke,
# score candidates by subtype tag (e.g. "stage" for conference, "product" for launch,
# "expo-floor" for trade show), select best match, download, rename, alt-tag.
IMAGE_POOL = {
    "corporate-conference": [
        "https://lh3.googleusercontent.com/aida-public/AB6AXuBLSXKL_JPO_GxpmoSJxkRIZZLLXJX1yWr-JTvttLnNhA4Opqc2zvIqksKH0QI8u1hsB1SrVA57hRKpN5CBCM7gd73qxKpZnAnb3z7pl6qShEY0Eodp_ZKQSJz-1O-_18URwvAq0xoHMMeIiiFwak-D5xtr9WD0FovK08zpS3XCdfpU1SmL1mmNMnrabyGvT2ZjKl_SB1u0Ealh-vzAb14gxWGb20zfI2bpUCnGzy3oR8XcttbLiaFfqw",
        "https://lh3.googleusercontent.com/aida-public/AB6AXuC2VH3weyBPL-pXlhgLJhke0hLmNlNlW0cRU2m-bm3Il9yZZsuvzctbIjb3Kqr86G5KtwGeDsQBYxGYDu4FdhRf7qlxEPAn-9aMlyHgsqRsAD12EENbkUfE4_Z9DrsGUs_3XTPZJASV6dhLWjt003yYOyoxwDaAThVWyMWTTTyH9sCwAqbbginV_dPmxwbOgst9wVMZEVA7TaRAvmqUrnRNafjevtNIbv5oSKbZ4QvUrOaM7jyV79tvjA",
    ],
    "product-launch": [
        "https://lh3.googleusercontent.com/aida-public/AB6AXuBchfNU4gKF9BCAUYaWRLpJBdVhQW3qm3BQzkZbjtqrnOJ2zURKWFCuIIcSDjMIligZcJpdDm6h8B6ZOc6ZBOK9qIA1LeUN4l210EWXaw3gj_ky0fzcABDb2ZllK2RJPaV7sowy8Ldtet6YzS54gf7_WixqwJqSqjghfi9SILf8_7eFXg9_F4_Nirv-QSq7Z7cDsSKs9IUcCzwNvyiOpRjWJdR5rbh_02wzqj79Y-PzE56K2x_J0VLR2g",
        "https://lh3.googleusercontent.com/aida-public/AB6AXuBgrxFX9WUFdbgz61d7DEKRnjGi4qulEMaUHUoFx_1QpzCPYoay4Ergwaqk0wPq6oiwGS3Q2-uOxqDGloY9z1jUlSfzHyb6jaJG4qL93GZNwvBoGas-TG-Zujr6l45plUtPTUPHsib54X8y_lbyDyphj02_33ikSA6Uy3wAl9h_ePgniiFj94oCsw346j4v0yBHrorrHmBlLYclO31NVhSU1TK2HIXE7bI2A7gayD3XOc91h4FV3BzVKA",
    ],
    "trade-show-expo": [
        "https://lh3.googleusercontent.com/aida-public/AB6AXuCSf507M02xH5y1c1uIBhF5EWrlkbpeDA5sTsD0r9toS3gn2zrH-W2pghPqB77HW1mfgIGKRfCFmo9Nh6dtO_vPpzfg0EUVz6g1QVsKUsDFfPHMecHrMU2j-KKoyf7uXHNacIWQv2fS3VkmzEj7aalQkB3aok9p6PbJjkP3agrx1OkR6oaqk34-9UyICDxybeMNss5N_-ZqM2TuaYEWQtaM8w9eBAOzAFlR9k4IGaN07JScmnCK7BuMaQ",
        "https://lh3.googleusercontent.com/aida-public/AB6AXuCuBthmq6C5TA28EpoP-mF128xBTHH80yp-gxaedPV8AMGYidGaK5xFfKtGFaQNux6rf-lMUolreLvr26XNUFD9tNApRScusgCyG2y4Fg34JsZI6kU3qUwal7FRwHEne3IFbA4cP1xAOKUKKceg4Y7NXD3T0hsBaV1O4PzAsj5PemED4UjdG1sL0CPiRrZU-dIHckFsd0oxfAQx7m-j9mp4b4uCueJD75JI64nl2g-LzFLME0m5jMmzzA",
    ],
}

CTA_LABEL = {
    "corporate-conference": "Reserve Delegate Pass",
    "product-launch": "Request VIP Access",
    "trade-show-expo": "Get Exhibitor / Trade Pass",
}

STATS = {
    "corporate-conference": [("15+", "Keynote Speakers"), ("500+", "Decision Makers")],
    "product-launch": [("40+", "Media & Press Invited"), ("12", "Brand Ambassadors on Site")],
    "trade-show-expo": [("60+", "Exhibiting Companies"), ("3,000 m²", "Floor Space")],
}


def slugify(text):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-+", "-", s)


def fmt_date(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime("%B %-d, %Y") if os.name != "nt" else d.strftime("%B %d, %Y")


def img_meta(event, index=0):
    """Rules-driven filename + alt text generation (Subagent 2 output contract)."""
    pool = IMAGE_POOL[event["subtype"]]
    url = pool[index % len(pool)]
    filename = f"{slugify(event['location'])}-{slugify(event['title'])}-{'hero' if index == 0 else 'gallery'}.jpg"
    alt = f"{event['title']} — {rules['subtypes'][event['subtype']]['display_name']} at {event['venue']}, {event['location']}"
    return url, filename, alt


# --- enrich events with computed fields ---
for e in events:
    sub = rules["subtypes"][e["subtype"]]
    e["slug"] = f"{sub['seo']['slug_prefix']}/{slugify(e['title'])}"
    e["filename"] = f"{sub['seo']['slug_prefix']}-{slugify(e['title'])}.html"
    e["canonical"] = f"https://{DOMAIN}/{e['slug']}/"
    e["title_tag"] = sub["seo"]["title_format"].format(title=e["title"])
    e["h1"] = sub["seo"]["h1_format"].format(title=e["title"])
    e["date_human"] = fmt_date(e["date"])
    e["display_name"] = sub["display_name"]

EVENTS_BY_ID = {e["id"]: e for e in events}

HEAD_TEMPLATE = """<!DOCTYPE html>
<html class="dark" lang="en"><head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>{title_tag}</title>
<meta name="description" content="{meta_description}"/>
<link rel="canonical" href="{canonical}"/>
<meta property="og:title" content="{title_tag}"/>
<meta property="og:description" content="{meta_description}"/>
<meta property="og:type" content="event"/>
<meta property="og:url" content="{canonical}"/>
<script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&amp;display=swap" rel="stylesheet"/>
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&amp;display=swap" rel="stylesheet"/>
<script id="tailwind-config">
      tailwind.config = {{
        darkMode: "class",
        theme: {{
          extend: {{
            "colors": {{
                    "surface": "#0c1322", "on-primary-fixed-variant": "#92001c", "on-secondary-fixed-variant": "#574500",
                    "on-primary-fixed": "#410007", "surface-container-high": "#232a3a", "tertiary-fixed": "#8cf4e8",
                    "on-secondary": "#3c2f00", "on-error-container": "#ffdad6", "on-background": "#dce2f7",
                    "surface-container-low": "#141b2b", "primary-fixed": "#ffdad8", "on-secondary-container": "#342800",
                    "on-surface": "#dce2f7", "inverse-on-surface": "#293040", "surface-tint": "#ffb3b1",
                    "surface-dim": "#0c1322", "on-error": "#690005", "background": "#0c1322", "on-tertiary": "#003733",
                    "on-tertiary-container": "#00302c", "on-surface-variant": "#e4bebc", "surface-variant": "#2e3545",
                    "secondary": "#e9c349", "outline-variant": "#5b403f", "primary": "#ffb3b1", "inverse-surface": "#dce2f7",
                    "tertiary": "#6fd8cc", "secondary-fixed-dim": "#e9c349", "on-primary": "#680011", "inverse-primary": "#bb152c",
                    "surface-container": "#191f2f", "secondary-fixed": "#ffe088", "on-secondary-fixed": "#241a00",
                    "primary-fixed-dim": "#ffb3b1", "surface-bright": "#323949", "tertiary-container": "#2fa096",
                    "on-tertiary-fixed": "#00201d", "error-container": "#93000a", "tertiary-fixed-dim": "#6fd8cc",
                    "surface-container-lowest": "#070e1d", "primary-container": "#ff535b", "on-tertiary-fixed-variant": "#00504a",
                    "surface-container-highest": "#2e3545", "error": "#ffb4ab", "on-primary-container": "#5b000e",
                    "secondary-container": "#af8d11", "outline": "#ab8987"
            }},
            "borderRadius": {{ "DEFAULT": "0.125rem", "lg": "0.25rem", "xl": "0.5rem", "full": "0.75rem" }},
            "spacing": {{ "grid-gutter": "24px", "section-gap-desktop": "128px", "base": "8px", "section-gap-mobile": "64px", "container-max-width": "1280px" }},
            "fontFamily": {{ "headline-md": ["Inter"], "body-md": ["Inter"], "headline-lg": ["Inter"], "label-caps": ["Inter"], "headline-xl": ["Inter"], "headline-xl-mobile": ["Inter"], "body-lg": ["Inter"] }},
            "fontSize": {{
                    "headline-md": ["24px", {{"lineHeight": "1.3", "fontWeight": "600"}}],
                    "body-md": ["16px", {{"lineHeight": "1.6", "fontWeight": "400"}}],
                    "headline-lg": ["36px", {{"lineHeight": "1.2", "fontWeight": "700"}}],
                    "label-caps": ["12px", {{"lineHeight": "1.0", "letterSpacing": "0.1em", "fontWeight": "700"}}],
                    "headline-xl": ["64px", {{"lineHeight": "1.1", "letterSpacing": "-0.02em", "fontWeight": "800"}}],
                    "headline-xl-mobile": ["40px", {{"lineHeight": "1.2", "letterSpacing": "-0.02em", "fontWeight": "800"}}],
                    "body-lg": ["18px", {{"lineHeight": "1.6", "fontWeight": "400"}}]
            }}
          }},
        }},
      }}
    </script>
<style>
        body {{ background-color: #0c1322; color: #dce2f7; scroll-behavior: smooth; }}
        .crimson-gradient {{ background: linear-gradient(135deg, #ff535b 0%, #92001c 100%); }}
        .gold-badge {{ border: 1px solid #e9c349; background: rgba(233, 195, 73, 0.1); color: #e9c349; }}
        .glass-header {{ backdrop-filter: blur(12px); background: rgba(12, 19, 34, 0.8); }}
        .card-border {{ border: 1px solid #2e3545; }}
        .hide-scrollbar::-webkit-scrollbar {{ display: none; }}
        .hide-scrollbar {{ -ms-overflow-style: none; scrollbar-width: none; }}
    </style>
{jsonld}
</head>
"""

NAV = """<body class="font-body-md text-body-md overflow-x-hidden">
<nav class="fixed top-0 w-full z-50 flex justify-between items-center px-grid-gutter py-4 max-w-container-max-width mx-auto left-1/2 -translate-x-1/2 glass-header border-b border-surface-variant">
<a href="index.html" class="font-headline-md text-headline-md font-bold tracking-tighter text-primary">RED GIANT</a>
<div class="hidden md:flex gap-8 items-center">
<a class="text-primary border-b-2 border-primary pb-1 font-label-caps text-label-caps transition-colors duration-300" href="index.html">All Events</a>
<a class="text-on-surface-variant font-label-caps text-label-caps hover:text-primary transition-colors duration-300" href="index.html#{subtype}">{display_name}s</a>
<a class="text-on-surface-variant font-label-caps text-label-caps hover:text-primary transition-colors duration-300" href="#related">Related</a>
</div>
<a href="#cta" class="bg-primary-container text-on-primary-container font-label-caps text-label-caps px-6 py-3 rounded-lg hover:opacity-90 transition-all scale-95 active:opacity-80">
{cta_label}</a>
</nav>
"""

FOOTER = """<footer class="w-full py-section-gap-mobile md:py-section-gap-desktop px-grid-gutter bg-surface-container-lowest border-t border-surface-variant">
<div class="max-w-container-max-width mx-auto flex flex-col md:flex-row justify-between items-start gap-12">
<div class="max-w-sm space-y-6">
<div class="font-headline-md text-headline-md font-bold text-primary">RED GIANT</div>
<p class="text-on-surface-variant">Leading the charge in experiential marketing and high-stakes media production for East Africa's most ambitious brands.</p>
<p class="text-on-surface-variant text-sm">FCB Mihrab, Ring Road Kilimani, Nairobi, Kenya</p>
</div>
<div class="grid grid-cols-2 md:grid-cols-3 gap-12">
<div class="space-y-4">
<h5 class="font-label-caps text-label-caps text-on-surface">Explore</h5>
<ul class="space-y-2 text-on-surface-variant">
<li><a class="hover:text-secondary transition-colors" href="index.html">Full Event Directory</a></li>
<li><a class="hover:text-secondary transition-colors" href="index.html#corporate-conference">Conferences</a></li>
<li><a class="hover:text-secondary transition-colors" href="index.html#product-launch">Product Launches</a></li>
<li><a class="hover:text-secondary transition-colors" href="index.html#trade-show-expo">Trade Shows &amp; Expos</a></li>
</ul>
</div>
<div class="space-y-4">
<h5 class="font-label-caps text-label-caps text-on-surface">Company</h5>
<ul class="space-y-2 text-on-surface-variant">
<li><a class="hover:text-secondary transition-colors" href="#">Press Kit</a></li>
<li><a class="hover:text-secondary transition-colors" href="#">Sponsorship</a></li>
<li><a class="hover:text-secondary transition-colors" href="#">Contact Sales</a></li>
</ul>
</div>
<div class="space-y-4 col-span-2 md:col-span-1">
<h5 class="font-label-caps text-label-caps text-on-surface">Legal</h5>
<ul class="space-y-2 text-on-surface-variant">
<li><a class="hover:text-secondary transition-colors" href="#">Privacy Policy</a></li>
<li><a class="hover:text-secondary transition-colors" href="#">Terms of Service</a></li>
</ul>
</div>
</div>
</div>
<div class="max-w-container-max-width mx-auto mt-24 pt-8 border-t border-surface-variant flex flex-col md:flex-row justify-between items-center gap-4">
<p class="text-on-surface-variant font-body-md text-sm">© 2026 Red Giant Media Agency. All Rights Reserved.</p>
<div class="flex gap-8">
<span class="font-label-caps text-label-caps text-on-surface-variant">Nairobi</span>
<span class="font-label-caps text-label-caps text-on-surface-variant">Mombasa</span>
<span class="font-label-caps text-label-caps text-on-surface-variant">Nakuru</span>
</div>
</div>
</footer>
<script>
        const observerOptions = {{ threshold: 0.1 }};
        const observer = new IntersectionObserver((entries) => {{
            entries.forEach(entry => {{
                if (entry.isIntersecting) {{
                    entry.target.classList.add('opacity-100');
                    entry.target.classList.remove('opacity-0', 'translate-y-8');
                }}
            }});
        }}, observerOptions);
        document.querySelectorAll('section').forEach(section => {{
            section.classList.add('transition-all', 'duration-1000', 'opacity-0', 'translate-y-8');
            observer.observe(section);
        }});
{extra_js}
</script>
</body></html>
"""


def hero(e):
    hero_img, hero_fname, hero_alt = img_meta(e, 0)
    return f"""<!-- Hero Section -->
<header class="relative min-h-screen flex items-center pt-24 overflow-hidden">
<div class="absolute inset-0 z-0">
<div class="absolute inset-0 bg-gradient-to-t from-surface via-surface/60 to-transparent z-10"></div>
<!-- image filename (rules-generated): {hero_fname} -->
<img alt="{hero_alt}" class="w-full h-full object-cover" src="{hero_img}"/>
</div>
<div class="relative z-20 max-w-container-max-width mx-auto px-grid-gutter w-full">
<div class="max-w-4xl space-y-8">
<span class="gold-badge font-label-caps text-label-caps px-4 py-2 inline-block">{e['display_name']}</span>
<h1 class="font-headline-xl text-headline-xl text-on-surface uppercase max-w-3xl">{e['h1']}</h1>
<div class="flex flex-col md:flex-row gap-8 items-start md:items-center">
<div class="flex items-center gap-3">
<span class="material-symbols-outlined text-primary">calendar_month</span>
<p class="font-headline-md text-headline-md">{e['date_human']} · {e['venue']}, {e['location']}</p>
</div>
<button id="cta" class="bg-primary-container text-on-primary-container font-label-caps text-label-caps px-10 py-5 text-lg rounded-lg shadow-xl shadow-primary-container/20 hover:scale-105 transition-transform">
{CTA_LABEL[e['subtype']]}</button>
</div>
<div id="countdown" class="font-label-caps text-label-caps text-secondary pt-2" data-date="{e['date']}">Loading countdown…</div>
</div>
</div>
</header>
"""


def overview(e):
    s1, l1 = STATS[e["subtype"]][0]
    s2, l2 = STATS[e["subtype"]][1]
    return f"""<!-- About Section -->
<section class="py-section-gap-mobile md:py-section-gap-desktop bg-surface">
<div class="max-w-container-max-width mx-auto px-grid-gutter grid grid-cols-1 md:grid-cols-12 gap-16 items-center">
<div class="md:col-span-7 space-y-8">
<h2 class="font-headline-lg text-headline-lg text-on-surface">About the Event</h2>
<p class="font-body-lg text-body-lg text-on-surface-variant leading-relaxed">
Red Giant Media Agency presents {e['title']}, taking place {e['date_human']} at {e['venue']} in {e['location']}. This {e['display_name'].lower()} is built for Kenya's decision-makers, brand leaders, and industry stakeholders who need direct access to the people and ideas shaping their sector — delivered with Red Giant's signature production standard.
</p>
<div class="grid grid-cols-2 gap-8 pt-4">
<div><span class="text-secondary font-headline-lg text-headline-lg">{s1}</span><p class="font-label-caps text-label-caps text-on-surface-variant mt-2">{l1}</p></div>
<div><span class="text-secondary font-headline-lg text-headline-lg">{s2}</span><p class="font-label-caps text-label-caps text-on-surface-variant mt-2">{l2}</p></div>
</div>
</div>
<div class="md:col-span-5">
<div class="bg-surface-container-low p-8 card-border rounded-xl relative overflow-hidden group">
<div class="absolute top-0 right-0 w-32 h-32 bg-secondary/5 rounded-full -mr-16 -mt-16 group-hover:scale-110 transition-transform duration-500"></div>
<span class="material-symbols-outlined text-secondary text-5xl mb-6">workspace_premium</span>
<h3 class="font-headline-md text-headline-md text-on-surface mb-4">The Gold Standard</h3>
<p class="text-on-surface-variant mb-6">Curated networking, bespoke gift suites, and private executive access, designed for Kenya's corporate elite.</p>
<ul class="space-y-3">
<li class="flex items-center gap-2 text-secondary"><span class="material-symbols-outlined text-sm">check_circle</span><span class="text-label-caps font-label-caps">Priority Entry</span></li>
<li class="flex items-center gap-2 text-secondary"><span class="material-symbols-outlined text-sm">check_circle</span><span class="text-label-caps font-label-caps">Concierge Service</span></li>
</ul>
</div>
</div>
</div>
</section>
"""


def agenda(e):
    rows = [
        ("08:30", "Registration &amp; Morning Networking"),
        ("09:30", f"Opening Keynote — The State of {e['location'].split(',')[0]}'s Market"),
        ("11:00", "Panel Discussion: Industry Leaders Roundtable"),
        ("13:00", "Networking Lunch"),
        ("15:00", "Closing Remarks &amp; Executive Mixer"),
    ]
    items = "\n".join(f"""<div class="flex gap-6 items-start py-6 border-b border-surface-variant">
<span class="font-label-caps text-label-caps text-secondary w-20 shrink-0">{t}</span>
<p class="font-headline-md text-headline-md text-on-surface">{d}</p>
</div>""" for t, d in rows)
    return f"""<!-- Agenda Section -->
<section class="py-section-gap-mobile md:py-section-gap-desktop bg-surface-container-lowest">
<div class="max-w-container-max-width mx-auto px-grid-gutter">
<span class="text-primary font-label-caps text-label-caps">Programme</span>
<h2 class="font-headline-lg text-headline-lg mt-4 mb-12">Event Agenda</h2>
<div class="max-w-3xl">{items}</div>
</div>
</section>
"""


def speakers(e):
    people = [
        ("Amara Okafor", "Strategic Lead", "Redefining ROI through data-driven storytelling and cultural resonance."),
        ("David Mwangi", "Industry Analyst", f"Tracking growth signals across {e['location'].split(',')[0]}'s corporate sector."),
        ("Naledi Botha", "Innovation Director", "Bridging technology and brand experience for African markets."),
    ]
    hero_img, _, _ = img_meta(e, 1)
    cards = "\n".join(f"""<div class="md:col-span-4 bg-surface-container p-0 card-border rounded-xl overflow-hidden group">
<div class="h-80 overflow-hidden"><img alt="{name}, {role} — speaker at {e['title']}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700" src="{hero_img}"/></div>
<div class="p-8"><span class="text-primary font-label-caps text-label-caps">{role}</span>
<h3 class="font-headline-md text-headline-md mt-2 mb-1">{name}</h3>
<p class="text-on-surface-variant font-body-md">{bio}</p></div>
</div>""" for name, role, bio in people)
    return f"""<!-- Speakers Section -->
<section class="py-section-gap-mobile md:py-section-gap-desktop bg-surface">
<div class="max-w-container-max-width mx-auto px-grid-gutter">
<div class="flex justify-between items-end mb-16"><div class="max-w-xl">
<span class="text-primary font-label-caps text-label-caps">The Visionaries</span>
<h2 class="font-headline-lg text-headline-lg mt-4">Featured Speakers</h2></div></div>
<div class="grid grid-cols-1 md:grid-cols-12 gap-8">{cards}</div>
</div>
</section>
"""


def product_features(e):
    feats = [
        ("bolt", "Bold Reveal Moment", "A choreographed, media-ready unveiling built for maximum press pickup."),
        ("design_services", "Premium Design Language", "Every touchpoint — stage, signage, digital — aligned to the brand's identity."),
        ("groups", "Curated Guest List", "Media, influencers, and B2B buyers invited by relevance, not headcount."),
        ("qr_code_2", "Live Social Amplification", "On-site content capture built for same-day distribution."),
    ]
    cards = "\n".join(f"""<div class="bg-surface-container-low p-8 card-border rounded-xl">
<span class="material-symbols-outlined text-secondary text-4xl mb-4">{icon}</span>
<h3 class="font-headline-md text-headline-md text-on-surface mb-2">{title}</h3>
<p class="text-on-surface-variant">{desc}</p>
</div>""" for icon, title, desc in feats)
    return f"""<!-- Product Features Section -->
<section class="py-section-gap-mobile md:py-section-gap-desktop bg-surface-container-lowest">
<div class="max-w-container-max-width mx-auto px-grid-gutter">
<span class="text-primary font-label-caps text-label-caps">Launch Highlights</span>
<h2 class="font-headline-lg text-headline-lg mt-4 mb-12">What to Expect at {e['title']}</h2>
<div class="grid grid-cols-1 md:grid-cols-2 gap-8">{cards}</div>
</div>
</section>
"""


def vip_rsvp(e):
    return f"""<!-- VIP RSVP Section -->
<section class="py-section-gap-mobile md:py-section-gap-desktop bg-surface">
<div class="max-w-container-max-width mx-auto px-grid-gutter">
<div class="crimson-gradient rounded-xl p-12 md:p-16 flex flex-col md:flex-row justify-between items-center gap-8">
<div class="max-w-xl">
<span class="gold-badge px-3 py-1 font-label-caps text-label-caps inline-block mb-4">Limited Capacity</span>
<h2 class="font-headline-lg text-headline-lg text-white mb-2">Reserve Your Place at the Reveal</h2>
<p class="text-white/80">VIP access includes front-row viewing, press-kit collateral, and a private post-launch mixer with the brand team.</p>
</div>
<!-- Static demo markup only — no backend attached; production build wires this to a real RSVP endpoint -->
<button class="bg-white text-on-primary-container font-label-caps text-label-caps px-10 py-5 text-lg rounded-lg shadow-xl hover:scale-105 transition-transform shrink-0">RSVP Now</button>
</div>
</div>
</section>
"""


def exhibitors(e):
    zones = ["Manufacturing &amp; Industrial", "Agri-Tech &amp; Supply Chain", "Logistics &amp; Distribution", "Innovation Pavilion"]
    items = "\n".join(f"""<div class="bg-surface-container-low p-6 card-border rounded-xl text-center">
<span class="material-symbols-outlined text-secondary text-3xl mb-2">storefront</span>
<p class="font-label-caps text-label-caps text-on-surface">{z}</p>
</div>""" for z in zones)
    return f"""<!-- Exhibitors Section -->
<section class="py-section-gap-mobile md:py-section-gap-desktop bg-surface-container-lowest">
<div class="max-w-container-max-width mx-auto px-grid-gutter">
<span class="text-primary font-label-caps text-label-caps">Exhibitor Zones</span>
<h2 class="font-headline-lg text-headline-lg mt-4 mb-12">Who's on the Floor</h2>
<div class="grid grid-cols-2 md:grid-cols-4 gap-6">{items}</div>
</div>
</section>
"""


def floorplan(e):
    hero_img, _, alt = img_meta(e, 1)
    return f"""<!-- Floorplan Section -->
<section class="py-section-gap-mobile md:py-section-gap-desktop bg-surface">
<div class="max-w-container-max-width mx-auto px-grid-gutter grid grid-cols-1 md:grid-cols-2 gap-8 items-center">
<div class="space-y-6">
<h2 class="font-headline-lg text-headline-lg">Venue Floor Plan</h2>
<p class="font-body-lg text-body-lg text-on-surface-variant">{e['venue']} is organized into themed zones for easy navigation. Exhibitor booth allocations are confirmed on registration.</p>
<a href="#cta" class="inline-block bg-primary-container text-on-primary-container font-label-caps text-label-caps px-6 py-3 rounded-lg">Download Floor Plan PDF</a>
</div>
<div class="rounded-xl overflow-hidden h-[400px] card-border">
<img alt="{alt} — venue floor plan overview" class="w-full h-full object-cover" src="{hero_img}"/>
</div>
</div>
</section>
"""


def related_events_section(e, related):
    cards = "\n".join(f"""<div class="min-w-[400px] aspect-video bg-surface-container rounded-xl overflow-hidden card-border group shrink-0">
<a href="{r['filename']}" class="h-full relative block">
<div class="w-full h-full bg-cover bg-center group-hover:scale-105 transition-transform duration-700" style="background-image: url('{img_meta(r,0)[0]}')"></div>
<div class="absolute inset-0 bg-gradient-to-t from-black/80 to-transparent flex flex-col justify-end p-8">
<span class="font-label-caps text-label-caps text-primary">{r['display_name']} · {r['location']}</span>
<h4 class="font-headline-md text-headline-md text-white mt-1">{r['title']}</h4>
</div></a>
</div>""" for r in related)
    return f"""<!-- Related Events Section -->
<section id="related" class="py-section-gap-mobile md:py-section-gap-desktop bg-surface-container-lowest overflow-hidden">
<div class="max-w-container-max-width mx-auto px-grid-gutter flex justify-between items-center mb-12">
<h2 class="font-headline-lg text-headline-lg">Related Events</h2>
<a href="index.html" class="font-label-caps text-label-caps text-primary hover:gap-4 flex items-center gap-2 transition-all">VIEW FULL DIRECTORY <span class="material-symbols-outlined">arrow_forward</span></a>
</div>
<div class="flex gap-8 px-[calc((100vw-1280px)/2+24px)] overflow-x-auto hide-scrollbar pb-8">{cards}</div>
</section>
"""


SECTION_FN = {
    "hero": hero, "overview": overview, "agenda": agenda, "speakers": speakers,
    "product_features": product_features, "vip_rsvp": vip_rsvp,
    "exhibitors": exhibitors, "floorplan": floorplan, "related_events": related_events_section,
}

COUNTDOWN_JS = """
        (function() {
            const el = document.getElementById('countdown');
            if (!el) return;
            const target = new Date(el.dataset.date + 'T09:00:00+03:00').getTime();
            function tick() {
                const diff = target - Date.now();
                if (diff <= 0) { el.textContent = 'Happening now'; return; }
                const d = Math.floor(diff / 86400000);
                const h = Math.floor((diff % 86400000) / 3600000);
                const m = Math.floor((diff % 3600000) / 60000);
                el.textContent = `Starts in ${d}d ${h}h ${m}m`;
            }
            tick();
            setInterval(tick, 60000);
        })();
"""


def jsonld_for(e):
    data = {
        "@context": "https://schema.org",
        "@type": "Event",
        "name": e["title"],
        "startDate": e["date"],
        "eventStatus": "https://schema.org/EventScheduled",
        "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
        "location": {
            "@type": "Place",
            "name": e["venue"],
            "address": {"@type": "PostalAddress", "addressLocality": e["location"].split(",")[0].strip(), "addressCountry": "KE"},
        },
        "image": [img_meta(e, 0)[0]],
        "description": f"{e['title']} — a {e['display_name'].lower()} presented by Red Giant Media Agency at {e['venue']}, {e['location']}.",
        "organizer": {"@type": "Organization", "name": ORG["name"], "url": ORG["url"]},
        "url": e["canonical"],
    }
    return f'<script type="application/ld+json">{json.dumps(data, indent=2)}</script>'


def related_for(e, all_events, n=3):
    same = [x for x in all_events if x["subtype"] == e["subtype"] and x["id"] != e["id"]]
    other = [x for x in all_events if x["subtype"] != e["subtype"] and x["id"] != e["id"]]
    picks = (same + other)[:n]
    return picks


def build_event_page(e, all_events):
    sub = rules["subtypes"][e["subtype"]]
    meta_desc = f"{e['title']} — {e['date_human']} at {e['venue']}, {e['location']}. Presented by Red Giant Media Agency."
    head = HEAD_TEMPLATE.format(title_tag=e["title_tag"], meta_description=meta_desc, canonical=e["canonical"], jsonld=jsonld_for(e))
    nav = NAV.format(subtype=e["subtype"], display_name=sub["display_name"], cta_label=CTA_LABEL[e["subtype"]])
    body_sections = []
    for sec in sub["required_sections"]:
        if sec == "related_events":
            body_sections.append(SECTION_FN[sec](e, related_for(e, all_events)))
        else:
            body_sections.append(SECTION_FN[sec](e))
    footer = FOOTER.format(extra_js=COUNTDOWN_JS)
    return head + nav + "\n".join(body_sections) + footer


def build_index(all_events):
    groups = {}
    for e in all_events:
        groups.setdefault(e["subtype"], []).append(e)

    def card(e):
        img, _, alt = img_meta(e, 0)
        return f"""<a href="{e['filename']}" data-subtype="{e['subtype']}" data-title="{e['title'].lower()}" class="event-card block bg-surface-container rounded-xl overflow-hidden card-border group">
<div class="h-56 overflow-hidden"><img alt="{alt}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-700" src="{img}"/></div>
<div class="p-6">
<span class="gold-badge font-label-caps text-label-caps px-3 py-1 inline-block mb-3">{e['display_name']}</span>
<h3 class="font-headline-md text-headline-md text-on-surface mb-2">{e['title']}</h3>
<p class="text-on-surface-variant text-sm">{e['date_human']} · {e['venue']}, {e['location']}</p>
</div>
</a>"""

    sections = []
    for subtype, evs in groups.items():
        disp = rules["subtypes"][subtype]["display_name"]
        cards = "\n".join(card(e) for e in evs)
        sections.append(f"""<section id="{subtype}" class="py-section-gap-mobile md:py-section-gap-desktop">
<div class="max-w-container-max-width mx-auto px-grid-gutter">
<h2 class="font-headline-lg text-headline-lg mb-10">{disp}s</h2>
<div class="grid grid-cols-1 md:grid-cols-3 gap-8" data-group="{subtype}">{cards}</div>
</div>
</section>""")

    filter_js = """
        const searchInput = document.getElementById('event-search');
        const filterBtns = document.querySelectorAll('.filter-btn');
        const cards = document.querySelectorAll('.event-card');
        let activeSubtype = 'all';
        function applyFilters() {
            const q = (searchInput.value || '').toLowerCase();
            cards.forEach(c => {
                const matchesType = activeSubtype === 'all' || c.dataset.subtype === activeSubtype;
                const matchesQuery = c.dataset.title.includes(q);
                c.style.display = (matchesType && matchesQuery) ? '' : 'none';
            });
        }
        searchInput.addEventListener('input', applyFilters);
        filterBtns.forEach(btn => btn.addEventListener('click', () => {
            activeSubtype = btn.dataset.subtype;
            filterBtns.forEach(b => b.classList.remove('bg-primary-container','text-on-primary-container'));
            btn.classList.add('bg-primary-container','text-on-primary-container');
            applyFilters();
        }));
"""
    filter_bar = """<div class="max-w-container-max-width mx-auto px-grid-gutter pt-32 pb-8 flex flex-col md:flex-row gap-4 md:items-center md:justify-between">
<input id="event-search" type="text" placeholder="Search events…" class="bg-surface-container-low card-border rounded-lg px-4 py-3 text-on-surface w-full md:w-80 focus:outline-none focus:ring-2 focus:ring-primary"/>
<div class="flex gap-3 flex-wrap">
<button data-subtype="all" class="filter-btn bg-primary-container text-on-primary-container font-label-caps text-label-caps px-4 py-2 rounded-full card-border">All</button>
""" + "".join(f'<button data-subtype="{st}" class="filter-btn font-label-caps text-label-caps px-4 py-2 rounded-full card-border">{rules["subtypes"][st]["display_name"]}s</button>\n' for st in groups) + "</div></div>"

    meta_desc = "Browse all upcoming Red Giant Media Agency events across conferences, product launches, and trade shows in Kenya."
    head = HEAD_TEMPLATE.format(title_tag="All Events | Red Giant Media Agency", meta_description=meta_desc, canonical=f"https://{DOMAIN}/", jsonld="")
    nav = NAV.format(subtype="corporate-conference", display_name="Event", cta_label="Contact Sales")
    hero_block = """<header class="pt-8">
<div class="max-w-container-max-width mx-auto px-grid-gutter pt-24">
<h1 class="font-headline-xl text-headline-xl uppercase max-w-3xl">The Full Event Directory</h1>
<p class="font-body-lg text-body-lg text-on-surface-variant mt-6 max-w-2xl">Every Red Giant Media Agency event, cross-linked and searchable.</p>
</div>
</header>"""
    footer = FOOTER.format(extra_js=filter_js)
    return head + nav + hero_block + filter_bar + "\n".join(sections) + footer


def build_sitemap(all_events):
    urls = [f"https://{DOMAIN}/"] + [e["canonical"] for e in all_events]
    entries = "\n".join(f"""  <url>
    <loc>{u}</loc>
    <lastmod>{TODAY}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{"1.0" if u.endswith(DOMAIN + "/") else "0.8"}</priority>
  </url>""" for u in urls)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{entries}
</urlset>
"""


# --- run ---
for e in events:
    html = build_event_page(e, events)
    with open(f"{OUT}/{e['filename']}", "w") as f:
        f.write(html)

with open(f"{OUT}/index.html", "w") as f:
    f.write(build_index(events))

with open(f"{OUT}/sitemap.xml", "w") as f:
    f.write(build_sitemap(events))

print("Generated files:")
for fn in sorted(os.listdir(OUT)):
    print(" -", fn)
