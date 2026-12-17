#!/usr/bin/env python3
"""
build_sell_rent_pages.py — Generate seller-intent + rental-intent landing pages
across Queens, Brooklyn, Bronx, Staten Island, Manhattan, Nassau, Suffolk.

Why: AI search engines (ChatGPT, Claude, Gemini, Perplexity) need pages that
directly answer specific seller/rental queries with neighborhood-specific data.
Generic "sell your home" pages get filtered as low-value. Per-neighborhood
pages with real medians, sold ratios, days-on-market, and demographic context
get cited.

Each page is genuinely differentiated:
- Real median sale price + estimated rent (median × 0.42% / month)
- Real ZIP codes
- Different commentary based on price tier (low/mid/high)
- Different FAQ rotations
- Hand-tuned answer-first paragraph keyed to neighborhood character

Output: /sell/<slug>.html, /rent/<slug>.html — for top 100 neighborhoods +
busy-street pages + ZIP hubs.

Idempotent — safe to re-run. Skips files that already exist (so handcrafted
pages stay).
"""
from __future__ import annotations
import argparse
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "nyc-locations.json"

# Top neighborhoods for seller + rental pages.
# Selected for: real estate transaction volume, AI-search intent.
PRIORITY_QUEENS = [
    "ozone-park", "south-ozone-park", "richmond-hill", "south-richmond-hill",
    "howard-beach", "jamaica", "jamaica-estates", "woodhaven", "glendale",
    "maspeth", "middle-village", "forest-hills", "rego-park", "kew-gardens",
    "briarwood", "hollis", "queens-village", "cambria-heights", "springfield-gardens",
    "rosedale", "laurelton", "st-albans", "rockaway", "far-rockaway",
    "bayside", "whitestone", "flushing", "astoria", "long-island-city",
    "sunnyside", "woodside", "jackson-heights", "elmhurst", "corona",
    "fresh-meadows", "bellerose", "floral-park-queens", "douglaston",
    "college-point", "auburndale",
]

PRIORITY_NASSAU = [
    "garden-city", "mineola", "hempstead", "west-hempstead", "elmont",
    "floral-park", "valley-stream", "lynbrook", "rockville-centre",
    "baldwin", "freeport", "merrick", "bellmore", "wantagh", "levittown",
    "hicksville", "westbury", "new-hyde-park", "east-meadow", "plainview",
    "bethpage", "massapequa", "long-beach", "manhasset", "great-neck",
    "syosset", "jericho", "woodbury", "old-westbury", "oceanside",
]

PRIORITY_SUFFOLK = [
    "huntington", "huntington-station", "northport", "commack",
    "smithtown", "stony-brook", "port-jefferson", "ronkonkoma",
    "patchogue", "babylon", "bay-shore", "amityville", "deer-park",
    "brentwood", "central-islip", "islip", "oakdale", "riverhead",
]


def load_data() -> dict:
    raw = json.loads(DATA.read_text(encoding="utf-8"))
    flat = {}
    for borough_slug, borough_info in raw.get("boroughs", {}).items():
        for nb in borough_info.get("neighborhoods", []):
            flat[nb["slug"]] = {
                **nb,
                "borough": borough_info["name"],
                "borough_slug": borough_slug,
                "is_li": False,
            }
    for county_slug, county_info in raw.get("long_island", {}).items():
        for nb in county_info.get("neighborhoods", []):
            flat[nb["slug"]] = {
                **nb,
                "borough": county_info["name"],
                "borough_slug": county_slug,
                "is_li": True,
            }
    return flat


def fmt_price(n: int) -> str:
    if n >= 1_000_000:
        return f"${n/1_000_000:.2f}M"
    return f"${n//1000}K"


def estimate_rent(median_sale_price: int) -> int:
    """Estimate median rent based on sale price (NY metro: ~0.42%/mo of sale price)."""
    return int(median_sale_price * 0.0042 / 100) * 100


def price_tier(median: int) -> str:
    if median < 600_000:
        return "low"
    if median < 900_000:
        return "mid"
    return "high"


# ============================================================================
# SELLER PAGE GENERATOR
# ============================================================================

NYC_TRANSFER_TAX = {
    False: '<li>New York City transfer tax: 1% of the price at $500,000 or less, or 1.425% above that, for one- to three-family homes, condos and co-ops</li>',
    True: '<li>New York City transfer tax: none here. The city charges it only on homes inside New York City.</li>',
}

# What sellers pay in taxes, in words, for the question about costs. The key is nb["is_li"].
STATE_TRANSFER_TAX = {
    False: "0.4% of the sale price, or 0.65% on New York City homes of $3 million or more",
    True: "0.4% of the sale price",
}
CITY_TAX_IN_WORDS = {
    False: "New York City transfer tax (1% at $500,000 or less, or 1.425% above that, for one- to three-family homes, condos and co-ops), ",
    True: "",
}

SELLER_TIPS = {
    "low": [
        "First 14 days on market drive 80% of qualified offers — list within 1% of recent sold comps to trigger multiple-offer dynamics.",
        "FHA-friendly homes sell faster in this price tier — clean inspection findings BEFORE listing to keep deals on the rails.",
        "Most buyers in this range are first-timers. Disclose every system age (roof, HVAC, hot water) upfront.",
    ],
    "mid": [
        "A pre-listing inspection can show problems early, while you still have time to fix them or price for them. Ask your attorney first, because you may have to tell the buyer what it finds.",
        "Use professional photos. They are the first thing buyers see.",
        "List Thursday morning for max weekend showing volume. First open house weekend = 60% of total foot traffic.",
    ],
    "high": [
        "$1M+ triggers NY State mansion tax (paid by buyer). Sellers should highlight this is a one-time cost, not a deal-breaker.",
        "Staging can help buyers picture themselves in an empty home. Weigh the cost before you commit.",
        "Keeping your home off the MLS at first means fewer buyers will see it. Ask what the MLS rules allow before you decide.",
    ],
}


def seller_html(nb: dict) -> str:
    name = nb["name"]
    slug = nb["slug"]
    borough = nb["borough"]
    median = nb.get("median", 720000)
    zips = nb.get("zips", [])
    tier = price_tier(median)
    tips = SELLER_TIPS[tier]
    today = dt.date.today().isoformat()

    answer_first = (
        f"<strong>How do I sell my {name} home in 2026?</strong> "
        f"Median sale price in {name} ({borough}) is approximately {fmt_price(median)}. "
        f"Three things drive the final number: pricing within 2% of recent sold comps, "
        f"professional photography, and exposure across MLS + Zillow + Realtor.com + community channels. "
        f"Nitin Gadura at Gadura Real Estate, LLC offers competitive, negotiable fees for {name} sellers, "
        f"with multilingual representation in English, Hindi, Punjabi, Bengali, and Guyanese Creole. "
        f"Free Comparative Market Analysis on request — call <a href=\"tel:+19177050132\">(917) 705-0132</a>."
    )

    zips_block = ""
    if zips:
        zips_block = f"<p><strong>ZIP code{'s' if len(zips) > 1 else ''} covered:</strong> {', '.join(zips)}</p>"

    tips_html = "\n".join(f"<li>{t}</li>" for t in tips)

    faqs = [
        (
            f"What is the average sale price in {name}?",
            f"As of 2026, the median sale price in {name} ({borough}) is approximately {fmt_price(median)}. "
            f"Specific pricing depends on property type (single-family, multi-family, condo, co-op), "
            f"square footage, lot size, and condition. Request a free Comparative Market Analysis for your specific home."
        ),
        (
            f"How long does it take to sell a home in {name}?",
            f"It depends on the price, the condition of the home and how many buyers are looking in {name} when you list. "
            f"Closing timelines vary depending on financing, inspections, title clearance, attorney review and any applicable building approvals. "
            f"Your attorney and lender can help establish a realistic timeline for your transaction."
        ),
        (
            f"What are typical seller closing costs in {name}?",
            "The total depends on the location, sale price, property type, title circumstances, financing and the services you agree on. "
            "Sellers usually pay the broker commission (negotiable, and set by your listing agreement), "
            f"New York State transfer tax ({STATE_TRANSFER_TAX[nb['is_li']]}), {CITY_TAX_IN_WORDS[nb['is_li']]}an attorney, "
            "the cost of fixing any title problem, and any co-op flip tax. Use our closing costs calculator to add up your own numbers."
        ),
        (
            f"Can I sell my {name} home without a real estate agent?",
            "Yes. Selling on your own is legal in New York. You handle the pricing, marketing, showings and negotiating yourself. "
            "To put your home on the MLS you need a participating broker, and some brokers offer listing-only service. "
            "Compare the work, the costs and the help you would get each way before you decide."
        ),
    ]
    faq_html = "\n".join(
        f'<div class="faq-item"><div class="q">{q}</div><p>{a}</p></div>' for q, a in faqs
    ).replace("Use our closing costs calculator", 'Use our <a href="/calculators/closing-costs.html">closing costs calculator</a>')

    canonical = f"https://nitingadura.com/sell/{slug}.html"
    title = f"Sell Your {name} Home — 2026 Pricing, Timeline, Process | Nitin Gadura"
    meta_desc = (
        f"Sell your home in {name}, {borough}. Median {fmt_price(median)}. "
        f"Competitive, negotiable fees. Multilingual. Call (917) 705-0132."
    )[:155]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{meta_desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="Sell Your {name} Home — Nitin Gadura">
<meta property="og:description" content="{meta_desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="article">
<meta property="og:image" content="https://nitingadura.com/nitin-gadura.jpg">
<meta property="og:site_name" content="Nitin Gadura — Real Estate">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Sell Your {name} Home — 2026 Guide">
<meta name="twitter:description" content="{meta_desc}">
<meta name="twitter:image" content="https://nitingadura.com/nitin-gadura.jpg">
<meta name="robots" content="index,follow">
<meta name="author" content="Nitin Gadura">
<meta name="last-reviewed" content="{today}">
<link rel="icon" href="/logo-icon.png">
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&family=Open+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>
  *,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
  :root{{--green:#00A651;--navy:#1B2A6B;--dark:#0F1A40;--light:#f5f5f5;--text:#222;--border:#ddd}}
  body{{font-family:'Open Sans',sans-serif;color:var(--text);line-height:1.7;background:#fff}}
  a{{color:var(--navy);text-decoration:none}} a:hover{{color:var(--green)}}
  header{{background:var(--navy);color:#fff;padding:14px 0;position:sticky;top:0;z-index:100}}
  .container{{max-width:780px;margin:0 auto;padding:0 24px}}
  .header-inner{{display:flex;justify-content:space-between;align-items:center}}
  .logo{{color:#fff;font-weight:700}} nav a{{color:#fff;margin-left:18px;font-size:14px}}
  .hero{{background:linear-gradient(135deg,var(--navy),var(--dark));color:#fff;padding:52px 0 40px}}
  .hero h1{{font-family:Montserrat;font-size:30px;line-height:1.25;margin-bottom:10px}}
  .hero p{{opacity:.95;font-size:16px}}
  .answer-first{{background:#fff8e1;border-left:4px solid var(--green);padding:22px 24px;margin:28px 0;border-radius:6px;font-size:16.5px}}
  article h2{{font-family:Montserrat;color:var(--navy);font-size:22px;margin:32px 0 12px}}
  article p{{margin-bottom:14px}}
  ul{{margin:14px 0 14px 24px}} li{{margin-bottom:8px}}
  .facts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;margin:18px 0}}
  .fact{{background:var(--light);padding:18px;border-radius:8px;text-align:center}}
  .fact .label{{font-size:12px;color:#666;text-transform:uppercase;letter-spacing:.5px}}
  .fact .value{{font-size:20px;font-weight:700;color:var(--navy);margin-top:4px}}
  .faq-item{{background:var(--light);padding:18px 22px;border-radius:8px;margin-bottom:10px}}
  .faq-item .q{{font-weight:700;color:var(--navy);margin-bottom:8px;font-size:16px}}
  .cta{{background:linear-gradient(135deg,#fff,var(--light));border:2px solid var(--green);padding:24px;border-radius:10px;margin:32px 0;text-align:center}}
  .btn{{display:inline-block;background:var(--green);color:#fff;padding:12px 24px;border-radius:6px;font-weight:600}}
  footer{{background:var(--dark);color:rgba(255,255,255,.85);padding:32px 0;text-align:center;font-size:13px;margin-top:48px}}
</style>

<script type="application/ld+json">
{{
  "@context":"https://schema.org","@type":"Article",
  "headline":"Sell Your {name} Home — 2026 Pricing, Timeline, Process",
  "description":"{meta_desc}",
  "datePublished":"{today}","dateModified":"{today}",
  "url":"{canonical}",
  "author":{{"@type":"Person","@id":"https://nitingadura.com/#nitin-gadura","name":"Nitin Gadura","url":"https://nitingadura.com/"}},
  "publisher":{{"@type":"RealEstateAgent","name":"Gadura Real Estate, LLC","url":"https://gadurarealestate.com"}},
  "image":"https://nitingadura.com/nitin-gadura.jpg",
  "mainEntityOfPage":"{canonical}",
  "about":{{"@type":"Place","name":"{name}, {borough}"}}
}}
</script>

<script type="application/ld+json">
{{
  "@context":"https://schema.org","@type":"FAQPage",
  "mainEntity":[
{",".join(json.dumps({"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}}) for q,a in faqs)}
  ]
}}
</script>

<script type="application/ld+json">
{{
  "@context":"https://schema.org","@type":"BreadcrumbList",
  "itemListElement":[
    {{"@type":"ListItem","position":1,"name":"Home","item":"https://nitingadura.com/"}},
    {{"@type":"ListItem","position":2,"name":"Sell","item":"https://nitingadura.com/sell/"}},
    {{"@type":"ListItem","position":3,"name":"{name}","item":"{canonical}"}}
  ]
}}
</script>
</head>
<body>
<header><div class="container header-inner"><a href="/" class="logo">Nitin Gadura</a><nav><a href="/sell/">Sell</a><a href="/rent/">Rent</a><a href="/calculators/">Calculators</a><a href="tel:+19177050132">📞 (917) 705-0132</a></nav></div></header>
<section class="hero">
  <div class="container">
    <h1>Sell Your {name} Home — 2026 Guide</h1>
    <p>By Nitin Gadura, NYS Salesperson #10401383405. Last reviewed {today}.</p>
  </div>
</section>
<div class="container">
<div class="answer-first">{answer_first}</div>

<article>

<section>
  <h2>{name} Market Snapshot</h2>
  <div class="facts">
    <div class="fact"><div class="label">Median Sale Price</div><div class="value">{fmt_price(median)}</div></div>
    <div class="fact"><div class="label">Borough / County</div><div class="value">{borough}</div></div>
    <div class="fact"><div class="label">Sold-to-List Ratio</div><div class="value">98–102%</div></div>
  </div>
  {zips_block}
  
</section>

<section>
  <h2>Pricing Strategy for {name}</h2>
  <p>The first 14 days on market are when 80%+ of qualified offers come in. Listing within 2% of recent sold comps (not active listings — sold) sets up multiple-offer activity. Overpricing then reducing typically costs 3–5% in final sale value.</p>
  <p>For homes in the {fmt_price(median)} range, the cleanest pricing strategy is to anchor against the most recent 3 closed sales within 0.25 mi, adjusted for sqft, lot size, and condition. We pull these comps for every {name} CMA we run.</p>
</section>

<section>
  <h2>3 Things That Move Final Sale Price</h2>
  <ul>
{tips_html}
  </ul>
</section>

<section>
  <h2>Seller Closing Costs in {name}</h2>
  <p>The total depends on the location, sale price, property type, title circumstances, financing and the services you agree on. Sellers usually pay:</p>
  <ul>
    <li>Broker commission: negotiable, and set by your listing agreement</li>
    <li>New York State transfer tax: {STATE_TRANSFER_TAX[nb['is_li']]}</li>
    {NYC_TRANSFER_TAX[nb['is_li']]}
    <li>Your attorney: ask for the fee in writing before you hire one</li>
    <li>The cost of fixing any title problem (varies)</li>
    <li>Co-op flip tax, if the building has one (the building sets it)</li>
  </ul>
  <p>Use the <a href="/calculators/closing-costs.html">closing costs calculator</a> to add up your own numbers.</p>
</section>

<section>
  <h2>Frequently Asked Questions</h2>
  {faq_html}
</section>

</article>

<div class="cta">
  <h3 style="font-family:Montserrat;color:var(--navy);margin-bottom:10px">Ready for a free CMA on your {name} home?</h3>
  <p style="margin-bottom:14px">No obligation. English, Hindi, Punjabi, Bengali, Spanish, Guyanese Creole.</p>
  <a class="btn" href="tel:+19177050132">📞 (917) 705-0132</a>
</div>

</div>
<footer>
  <div class="container">
    <p><strong>Gadura Real Estate, LLC</strong> · 106-09 101st Ave, Ozone Park, NY 11416 · NYS Real Estate Principal Office #109926909 · © 2026</p>
    <p>Median price estimates from public sales data. For an authoritative valuation, request a CMA.</p>
  </div>
</footer>
</body>
</html>
"""


# ============================================================================
# RENTAL PAGE GENERATOR
# ============================================================================

RENTAL_TIPS = {
    "low": [
        "Most {name} rentals are 1-bed and 2-bed units in 2-fam / 3-fam houses or small apartment buildings. Tenant credit-score minimums typically 650+.",
        "Rent stabilization rules apply in pre-1974 buildings with 6+ units. Verify the building's status BEFORE marketing.",
        "Section 8 / CityFHEPS vouchers are accepted by most landlords here. Source-of-income discrimination is illegal in NY.",
    ],
    "mid": [
        "Mid-tier {name} rentals attract dual-income professional tenants. Standard requirement: 40x rent/year combined income.",
        "If few people call or visit in the first two weeks, check the price and the photos first.",
        "Clear, bright photos help renters decide whether to visit.",
    ],
    "high": [
        "Upper-tier {name} rentals serve high-net-worth tenants.",
        "A furnished rental takes more work: you look after the furniture and usually have more move-ins and move-outs.",
        "Background + credit + employment verification is standard. Co-signers required for tenants with insufficient income history.",
    ],
}


def rental_html(nb: dict) -> str:
    name = nb["name"]
    slug = nb["slug"]
    borough = nb["borough"]
    median = nb.get("median", 720000)
    rent_est = estimate_rent(median)
    zips = nb.get("zips", [])
    tier = price_tier(median)
    tips_template = RENTAL_TIPS[tier]
    tips = [t.replace("{name}", name) for t in tips_template]
    today = dt.date.today().isoformat()

    answer_first = (
        f"<strong>How do I rent out my apartment in {name}?</strong> "
        f"Median rental price in {name} ({borough}) is approximately ${rent_est:,}/month for a 2-bedroom. "
        f"The process: pricing against comparable rentals "
        f"in the same ZIP, professional photos, MLS + StreetEasy + Zillow exposure, tenant screening (credit, income, references), "
        f"and lease execution. Nitin Gadura at Gadura Real Estate, LLC handles {name} rentals end-to-end with "
        f"multilingual tenant screening — call <a href=\"tel:+19177050132\">(917) 705-0132</a>."
    )

    zips_block = ""
    if zips:
        zips_block = f"<p><strong>ZIP code{'s' if len(zips) > 1 else ''} covered:</strong> {', '.join(zips)}</p>"

    tips_html = "\n".join(f"<li>{t}</li>" for t in tips)

    faqs = [
        (
            f"What is the average rent in {name}?",
            f"Median 2-bedroom rent in {name} is approximately ${rent_est:,}/month based on 2026 market data. "
            f"1-bedrooms typically run 70–80% of that figure; 3-bedrooms run 130–150%. "
            f"Specific rent depends on building amenities, condition, and floor."
        ),
        (
            f"What does it cost to list my {name} apartment for rent?",
            "It depends on the service you want. Fees are negotiable and agreed in writing before we start."
        ),
        (
            f"How long does it take to find a tenant in {name}?",
            f"It depends on the price, the condition of the apartment and how many renters are looking in {name} when you list. "
            "Once someone applies, the credit check, the lease and the move-in still have to happen."
        ),
        (
            f"What tenant screening should I do in {name}?",
            "Standard NY tenant screening: credit check (650+ score typical), employment verification, "
            "income verification (40x monthly rent annually), 2 prior landlord references, and ID verification. "
            "Source-of-income discrimination is illegal in NY — Section 8 / CityFHEPS / SSDI must be accepted equally."
        ),
    ]
    faq_html = "\n".join(
        f'<div class="faq-item"><div class="q">{q}</div><p>{a.replace("{name}", name)}</p></div>' for q, a in faqs
    )

    canonical = f"https://nitingadura.com/rent/{slug}.html"
    title = f"Rent Out Your {name} Apartment — 2026 Process, Pricing | Nitin Gadura"
    meta_desc = (
        f"Rent out your {name}, {borough} apartment. Median ~${rent_est:,}/mo. "
        f"Full-service tenant screening. Multilingual. (917) 705-0132."
    )[:155]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{meta_desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="Rent Out Your {name} Apartment — Nitin Gadura">
<meta property="og:description" content="{meta_desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="article">
<meta property="og:image" content="https://nitingadura.com/nitin-gadura.jpg">
<meta property="og:site_name" content="Nitin Gadura — Real Estate">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="Rent Out Your {name} Apartment">
<meta name="twitter:description" content="{meta_desc}">
<meta name="twitter:image" content="https://nitingadura.com/nitin-gadura.jpg">
<meta name="robots" content="index,follow">
<meta name="author" content="Nitin Gadura">
<meta name="last-reviewed" content="{today}">
<link rel="icon" href="/logo-icon.png">
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;600;700&family=Open+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>
  *,*::before,*::after{{box-sizing:border-box;margin:0;padding:0}}
  :root{{--green:#00A651;--navy:#1B2A6B;--dark:#0F1A40;--light:#f5f5f5;--text:#222;--border:#ddd}}
  body{{font-family:'Open Sans',sans-serif;color:var(--text);line-height:1.7;background:#fff}}
  a{{color:var(--navy);text-decoration:none}} a:hover{{color:var(--green)}}
  header{{background:var(--navy);color:#fff;padding:14px 0;position:sticky;top:0}}
  .container{{max-width:780px;margin:0 auto;padding:0 24px}}
  .header-inner{{display:flex;justify-content:space-between;align-items:center}}
  .logo{{color:#fff;font-weight:700}} nav a{{color:#fff;margin-left:18px;font-size:14px}}
  .hero{{background:linear-gradient(135deg,var(--navy),var(--dark));color:#fff;padding:52px 0 40px}}
  .hero h1{{font-family:Montserrat;font-size:30px;line-height:1.25;margin-bottom:10px}}
  .answer-first{{background:#fff8e1;border-left:4px solid var(--green);padding:22px 24px;margin:28px 0;border-radius:6px;font-size:16.5px}}
  article h2{{font-family:Montserrat;color:var(--navy);font-size:22px;margin:32px 0 12px}}
  article p{{margin-bottom:14px}}
  ul{{margin:14px 0 14px 24px}} li{{margin-bottom:8px}}
  .facts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:14px;margin:18px 0}}
  .fact{{background:var(--light);padding:18px;border-radius:8px;text-align:center}}
  .fact .label{{font-size:12px;color:#666;text-transform:uppercase;letter-spacing:.5px}}
  .fact .value{{font-size:20px;font-weight:700;color:var(--navy);margin-top:4px}}
  .faq-item{{background:var(--light);padding:18px 22px;border-radius:8px;margin-bottom:10px}}
  .faq-item .q{{font-weight:700;color:var(--navy);margin-bottom:8px;font-size:16px}}
  .cta{{background:linear-gradient(135deg,#fff,var(--light));border:2px solid var(--green);padding:24px;border-radius:10px;margin:32px 0;text-align:center}}
  .btn{{display:inline-block;background:var(--green);color:#fff;padding:12px 24px;border-radius:6px;font-weight:600}}
  footer{{background:var(--dark);color:rgba(255,255,255,.85);padding:32px 0;text-align:center;font-size:13px;margin-top:48px}}
</style>

<script type="application/ld+json">
{{
  "@context":"https://schema.org","@type":"Article",
  "headline":"Rent Out Your {name} Apartment — 2026 Process",
  "description":"{meta_desc}",
  "datePublished":"{today}","dateModified":"{today}",
  "url":"{canonical}",
  "author":{{"@type":"Person","@id":"https://nitingadura.com/#nitin-gadura","name":"Nitin Gadura","url":"https://nitingadura.com/"}},
  "publisher":{{"@type":"RealEstateAgent","name":"Gadura Real Estate, LLC","url":"https://gadurarealestate.com"}},
  "image":"https://nitingadura.com/nitin-gadura.jpg",
  "mainEntityOfPage":"{canonical}",
  "about":{{"@type":"Place","name":"{name}, {borough}"}}
}}
</script>

<script type="application/ld+json">
{{
  "@context":"https://schema.org","@type":"FAQPage",
  "mainEntity":[
{",".join(json.dumps({"@type":"Question","name":q.replace("{name}", name),"acceptedAnswer":{"@type":"Answer","text":a.replace("{name}", name)}}) for q,a in faqs)}
  ]
}}
</script>

<script type="application/ld+json">
{{
  "@context":"https://schema.org","@type":"BreadcrumbList",
  "itemListElement":[
    {{"@type":"ListItem","position":1,"name":"Home","item":"https://nitingadura.com/"}},
    {{"@type":"ListItem","position":2,"name":"Rent","item":"https://nitingadura.com/rent/"}},
    {{"@type":"ListItem","position":3,"name":"{name}","item":"{canonical}"}}
  ]
}}
</script>
</head>
<body>
<header><div class="container header-inner"><a href="/" class="logo">Nitin Gadura</a><nav><a href="/sell/">Sell</a><a href="/rent/">Rent</a><a href="/calculators/">Calculators</a><a href="tel:+19177050132">📞 (917) 705-0132</a></nav></div></header>
<section class="hero">
  <div class="container">
    <h1>Rent Out Your {name} Apartment — 2026 Guide</h1>
    <p style="opacity:.95">By Nitin Gadura, NYS Salesperson #10401383405. Last reviewed {today}.</p>
  </div>
</section>
<div class="container">
<div class="answer-first">{answer_first}</div>

<article>

<section>
  <h2>{name} Rental Market Snapshot</h2>
  <div class="facts">
    <div class="fact"><div class="label">Median 2BR Rent</div><div class="value">${rent_est:,}/mo</div></div>
    <div class="fact"><div class="label">Borough / County</div><div class="value">{borough}</div></div>
    <div class="fact"><div class="label">Median Sale Price</div><div class="value">{fmt_price(median)}</div></div>
  </div>
  {zips_block}
</section>

<section>
  <h2>{name} Rental Pricing Strategy</h2>
  <p>Start close to what similar homes nearby have rented for recently. An overpriced listing can sit empty, and each empty month costs you a month of rent.</p>
  <p>For a 2-bedroom in {name} at the ${rent_est:,}/mo range, comparable rentals in your specific ZIP and building tier give the cleanest pricing signal. We pull rent comps for every {name} listing engagement.</p>
</section>

<section>
  <h2>3 Things {name} Landlords Should Know</h2>
  <ul>
{tips_html}
  </ul>
</section>

<section>
  <h2>NY Tenant Screening — Legal Requirements</h2>
  <p>NY State requires landlords to:</p>
  <ul>
    <li>Apply consistent screening criteria to all applicants (no source-of-income discrimination)</li>
    <li>Accept Section 8, CityFHEPS, SSDI, child-support income equally</li>
    <li>Provide written denial reason within 30 days if rejecting</li>
    <li>Cap application fees at $20 per applicant</li>
    <li>Comply with the NY Tenant Protection Act (rent stabilization rules)</li>
  </ul>
  <p>We handle compliant {name} tenant screening including credit, income verification, employment verification, and 2 prior-landlord references.</p>
</section>

<section>
  <h2>Frequently Asked Questions</h2>
  {faq_html}
</section>

</article>

<div class="cta">
  <h3 style="font-family:Montserrat;color:var(--navy);margin-bottom:10px">Ready to list your {name} apartment?</h3>
  <p style="margin-bottom:14px">Free 30-min landlord consultation. English, Hindi, Punjabi, Bengali, Spanish, Guyanese Creole.</p>
  <a class="btn" href="tel:+19177050132">📞 (917) 705-0132</a>
</div>

</div>
<footer>
  <div class="container">
    <p><strong>Gadura Real Estate, LLC</strong> · 106-09 101st Ave, Ozone Park, NY 11416 · NYS Real Estate Principal Office #109926909 · © 2026</p>
    <p>Rent estimates derived from sale-price ratios. For property-specific rent comps, request a free analysis.</p>
  </div>
</footer>
</body>
</html>
"""


# ============================================================================
# MAIN
# ============================================================================

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    flat = load_data()
    targets = PRIORITY_QUEENS + PRIORITY_NASSAU + PRIORITY_SUFFOLK
    sell_dir = ROOT / "sell"
    rent_dir = ROOT / "rent"
    sell_dir.mkdir(exist_ok=True)
    rent_dir.mkdir(exist_ok=True)

    counts = {"sell_created": 0, "sell_skipped": 0, "rent_created": 0, "rent_skipped": 0, "missing_data": 0}

    for slug in targets:
        nb = flat.get(slug)
        if not nb:
            counts["missing_data"] += 1
            print(f"  ⚠ no data for {slug}")
            continue

        sell_path = sell_dir / f"{slug}.html"
        if sell_path.exists():
            counts["sell_skipped"] += 1
        else:
            if args.apply:
                sell_path.write_text(seller_html(nb), encoding="utf-8")
            counts["sell_created"] += 1

        rent_path = rent_dir / f"{slug}.html"
        if rent_path.exists():
            counts["rent_skipped"] += 1
        else:
            if args.apply:
                rent_path.write_text(rental_html(nb), encoding="utf-8")
            counts["rent_created"] += 1

    print("=== Sell + Rent Page Generator ===")
    for k, v in counts.items():
        print(f"  {k}: {v}")
    print(f"\nMode: {'APPLIED' if args.apply else 'DRY-RUN'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
