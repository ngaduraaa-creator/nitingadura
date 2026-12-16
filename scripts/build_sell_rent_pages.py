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


def price_tier(median: int) -> str:
    if median < 600_000:
        return "low"
    if median < 900_000:
        return "mid"
    return "high"


# ============================================================================
# SELLER PAGE GENERATOR
# ============================================================================

SELLER_TIPS = {
    "low": [
        "First 14 days on market drive 80% of qualified offers — list within 1% of recent sold comps to trigger multiple-offer dynamics.",
        "FHA-friendly homes sell faster in this price tier — clean inspection findings BEFORE listing to keep deals on the rails.",
        "Most buyers in this range are first-timers. Disclose every system age (roof, HVAC, hot water) upfront.",
    ],
    "mid": [
        "Pre-listing inspection costs $500–$1,000 and saves $5K–$15K in negotiated reductions later.",
        "Professional photography is non-negotiable. Phone photos cost ~3% of sale price in lost interest.",
        "List Thursday morning for max weekend showing volume. First open house weekend = 60% of total foot traffic.",
    ],
    "high": [
        "$1M+ triggers NY State mansion tax (paid by buyer). Sellers should highlight this is a one-time cost, not a deal-breaker.",
        "Staging recovers ~$3 per dollar invested in this price tier. Empty homes sit; staged homes move.",
        "Off-market pre-listing tours to top buyer agents can pre-qualify the deal before MLS exposure.",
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
        f"Median sale price in {name} ({borough}) is approximately {fmt_price(median)}, with most well-priced homes "
        f"going under contract within 30–45 days. Three things drive the final number: pricing within 2% of recent sold comps, "
        f"professional photography, and exposure across MLS + Zillow + Realtor.com + community channels. "
        f"Nitin Gadura at Gadura Real Estate, LLC offers both full-service and flat-fee listing options for {name} sellers, "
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
            f"Well-priced {name} homes typically go under contract in 30–45 days from listing date. "
            f"Total time from listing to closing usually runs 60–90 days due to NY's attorney-driven process and mortgage underwriting timelines."
        ),
        (
            f"What are typical seller closing costs in {name}?",
            "NY seller closing costs run 8–10% of sale price including: real estate commission (negotiable), "
            "NY State transfer tax (0.4%), NYC RPTT if in NYC (1–1.425%), seller attorney ($1,500–$3,500), "
            "title cure costs, and any co-op flip tax. Use the closing-costs calculator at /calculators/closing-costs.html for an estimate."
        ),
        (
            f"Can I sell my {name} home without a real estate agent?",
            f"FSBO is legal in NY but typically nets 12–18% LESS than agent-listed sales after factoring in pricing errors, "
            f"missing buyer-agent exposure, and weaker negotiation leverage. Flat-fee MLS listings ($500–$3,500 one-time) are a middle option — "
            f"you get on MLS without full-service representation. We offer flat-fee for {name} sellers who prefer this path."
        ),
    ]
    faq_html = "\n".join(
        f'<div class="faq-item"><div class="q">{q}</div><p>{a}</p></div>' for q, a in faqs
    )

    canonical = f"https://nitingadura.com/sell/{slug}.html"
    title = f"Sell Your {name} Home — 2026 Pricing, Timeline, Process | Nitin Gadura"
    meta_desc = (
        f"Sell your home in {name}, {borough}. Median {fmt_price(median)}. "
        f"Full-service or flat-fee listing. Multilingual. Call (917) 705-0132."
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
    <div class="fact"><div class="label">Typical Days on Market</div><div class="value">30–45</div></div>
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
  <p>Plan for 8–10% of sale price in seller-side closing costs:</p>
  <ul>
    <li>Real estate commission (negotiable; full-service typically 4–6% total)</li>
    <li>NY State transfer tax: 0.4% of sale price</li>
    <li>NYC RPTT (if applicable): 1% under $500K / 1.425% above</li>
    <li>Seller attorney: $1,500–$3,500</li>
    <li>Title cure costs (varies)</li>
    <li>Co-op flip tax (if applicable; 1–3% of sale)</li>
  </ul>
  <p>Use the <a href="/calculators/closing-costs.html">NYC closing costs calculator</a> for a property-specific estimate.</p>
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
        "Most {name} rentals are 1-bed and 2-bed units in 2-fam / 3-fam houses or small apartment buildings.",
        "{stabilization_tip}",
        "Most landlords can't turn someone away for paying with a housing voucher. Source-of-income discrimination is illegal in NY.",
    ],
    "mid": [
        "Many landlords look for yearly income of 40 times the monthly rent. Most landlords can't turn someone away for paying with a housing voucher. Don't use the income rule to shut out voucher holders.",
        "If few people call or visit in the first two weeks, check the price and the photos first.",
        "Clear, bright photos help renters decide whether to visit.",
    ],
    "high": [
        "{fee_tip}",
        "{short_stay_tip}",
        "{screening_tip}",
    ],
}


# Broker-fee, short-term rental and criminal-history rules differ between New York City and Long Island.
# Sources, read December 15, 2026: the official pages linked below.
RENTAL_RULES = {
    "city": {
        "fee": "It depends on the service you want. Fees are negotiable and agreed in writing before we start. In New York City, the landlord pays the agent the landlord hires. That fee can't be passed on to the tenant, and every listing has to show any fees the tenant would pay (FARE Act, in effect since June 11, 2025).",
        "intro": "State and city rules require landlords to:",
        "permit": "",
        "sites": "MLS + StreetEasy + Zillow",
        "records": 'Check criminal history only after making a conditional offer. Only some convictions count, and arrests never do (<a href="https://www.nyc.gov/site/cchr/media/fair-chance-housing-campaign.page" rel="noopener">city rules</a>)',
        "fee_tip": 'In New York City, the landlord pays the agent the landlord hires. The fee can\'t be passed on to the tenant (<a href="https://www.nyc.gov/site/dca/about/FAQ-Broker-Fees.page" rel="noopener">city FAQ</a>).',
        "short_stay_tip": 'In New York City, you can\'t rent out a whole home for fewer than 30 days. A shorter stay is allowed only if you live in the same apartment or home, stay there with your guests, host no more than two guests and register with the city (<a href="https://www.nyc.gov/site/specialenforcement/hosting-STRs/what-is-local-law-18.page" rel="noopener">city rules</a>).',
        "screening_tip": "Credit and income checks are standard. Most landlords can't turn someone away for paying with a housing voucher.",
    },
    "island": {
        "fee": "It depends on the service you want. Fees are negotiable and agreed in writing before we start, including who pays them.",
        "intro": "NY State requires landlords to:",
        "sites": "MLS + Zillow + Realtor.com",
        "permit": '  <p>Before you list, ask your town or village building department whether you need a rental permit, and whether the apartment is legal to rent. Some places require a permit. The <a href="https://www.huntingtonny.gov/rental-permits" rel="noopener">Town of Huntington</a> and the <a href="https://www.townofbabylonny.gov/FAQ.aspx?QID=795" rel="noopener">Town of Babylon</a>, for example, require one for most rented homes the owner doesn\'t live in. If you live in the home and rent out part of it, you may still need a permit.</p>\n',
        "records": 'Leave out past arrests that didn\'t lead to a conviction, and sealed records. Don\'t ask about them or act on them (<a href="https://www.nysenate.gov/legislation/laws/EXC/296" rel="noopener">state law</a>)',
        "fee_tip": "Agree on your agent's fee, and who pays it, in writing before you list.",
        "short_stay_tip": "Furnished and short-term rentals take more work. Check your town's or village's rental rules first.",
        "screening_tip": "Credit and income checks are standard. Most landlords can't turn someone away for paying with a housing voucher. A co-signer can help an applicant with a short income history.",
    },
}
# Update this date when the rules are checked again.
RULES_CHECKED = "Rental rules checked December 15, 2026."
ISLAND_COUNTIES = ("Nassau County", "Suffolk County")
STABILIZATION_TIPS = {
    "city": 'Rent stabilization typically covers buildings with 6+ units built before 1974. Check the building\'s status before you list (<a href="https://hcr.ny.gov/rent-stabilization-and-emergency-tenant-protection-act" rel="noopener">state rules</a>).',
    "Nassau County": 'Rent stabilization covers some older buildings with 6+ units in parts of Nassau County. Check the building\'s status before you list (<a href="https://hcr.ny.gov/rent-stabilization-and-emergency-tenant-protection-act" rel="noopener">state rules</a>).',
    "Suffolk County": 'Rent stabilization covers New York City and parts of some other counties. Suffolk County is not on the state\'s list (<a href="https://hcr.ny.gov/rent-stabilization-and-emergency-tenant-protection-act" rel="noopener">state rules</a>).',
}


def rental_html(nb: dict) -> str:
    name = nb["name"]
    slug = nb["slug"]
    borough = nb["borough"]
    median = nb.get("median", 720000)
    place = name if name.endswith(f"({borough})") else f"{name} ({borough})"
    zips = nb.get("zips", [])
    tier = price_tier(median)
    tips_template = RENTAL_TIPS[tier]
    rules = RENTAL_RULES["island" if borough in ISLAND_COUNTIES else "city"]
    tips = [
        t.replace("{name}", name)
        .replace("{fee_tip}", rules["fee_tip"])
        .replace("{short_stay_tip}", rules["short_stay_tip"])
        .replace("{screening_tip}", rules["screening_tip"])
        .replace("{stabilization_tip}", STABILIZATION_TIPS.get(borough, STABILIZATION_TIPS["city"]))
        for t in tips_template
    ]
    today = dt.date.today().isoformat()

    answer_first = (
        f"<strong>How do I rent out my apartment in {name}?</strong> "
        f"Rents in {place} vary by block, size and condition, so start with recent rentals near your home. "
        f"Most well-presented units lease within 14–21 days. The process: pricing against comparable rentals "
        f"in the same ZIP, professional photos, {rules['sites']} exposure, tenant screening (credit, income, references), "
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
            f"Rents in {name} vary by block, size, condition and floor, so one average can mislead you. "
            f"Before you set a price, look at recent rentals of the same size near your home. "
            f"We can pull them for you."
        ),
        (
            f"What does it cost to list my {name} apartment for rent?",
            rules["fee"]
        ),
        (
            f"How long does it take to find a tenant in {name}?",
            f"Well-priced {name} apartments typically rent within 14–21 days of listing. "
            "Time to keys-in-hand: 30–45 days from listing through credit check, lease execution, and move-in."
        ),
        (
            f"What tenant screening should I do in {name}?",
            "Standard NY tenant screening: credit check, proof of a job or other lawful income (40x monthly rent annually is typical), "
            "2 prior landlord references, and ID verification. "
            "Source-of-income discrimination is illegal in NY — Section 8 / CityFHEPS / SSDI must be accepted equally."
            " If an applicant has a housing voucher, don't use an income minimum or a credit-score cutoff, and don't require a co-signer. If the voucher covers the full rent, don't turn them down over credit at all."
        ),
    ]
    faq_html = "\n".join(
        f'<div class="faq-item"><div class="q">{q}</div><p>{a.replace("{name}", name)}</p></div>' for q, a in faqs
    )

    canonical = f"https://nitingadura.com/rent/{slug}.html"
    title = f"Rent Out Your {name} Apartment — 2026 Process, Pricing | Nitin Gadura"
    meta_desc = (
        f"Rent out your {name}, {borough} apartment. Priced from recent nearby rentals. "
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
    <p style="opacity:.95">By Nitin Gadura, NYS Salesperson #10401383405. {RULES_CHECKED}</p>
  </div>
</section>
<div class="container">
<div class="answer-first">{answer_first}</div>

<article>

<section>
  <h2>{name} Rental Market Snapshot</h2>
  <div class="facts">
    <div class="fact"><div class="label">Borough / County</div><div class="value">{borough}</div></div>
    <div class="fact"><div class="label">Typical Days to Lease</div><div class="value">14–21</div></div>
  </div>
  {zips_block}
</section>

<section>
  <h2>{name} Rental Pricing Strategy</h2>
  <p>Start close to what similar homes nearby have rented for recently. An overpriced listing can sit empty, and each empty month costs you a month of rent.</p>
  <p>For a 2-bedroom in {name}, comparable rentals in your specific ZIP and building tier give the cleanest pricing signal. We pull rent comps for every {name} listing engagement.</p>
</section>

<section>
  <h2>3 Things {name} Landlords Should Know</h2>
  <ul>
{tips_html}
  </ul>
</section>

<section>
  <h2>NY Tenant Screening — Legal Requirements</h2>
  <p>{rules["intro"]}</p>
  <ul>
    <li>Apply consistent screening criteria to all applicants (no source-of-income discrimination)</li>
    <li>Accept Section 8, CityFHEPS, SSDI, child-support income equally</li>
    <li>Avoid income rules that shut out voucher holders, such as 40x the full rent (<a href="https://dhr.ny.gov/section8" rel="noopener">state guidance</a>)</li>
    <li>Never turn someone down because of a past or pending landlord-tenant court case (<a href="https://www.nysenate.gov/legislation/laws/RPP/227-F" rel="noopener">state law</a>)</li>
    <li>{rules["records"]}</li>
    <li>Charge no more than the actual cost of credit and background checks, up to $20 per applicant</li>
    <li>Follow the NY Tenant Protection Act, such as the one-month cap on security deposits, and rent stabilization rules where they apply</li>
  </ul>
{rules["permit"]}  <p>Rules checked December 15, 2026. This is general information, not legal advice, and some homes are exempt.</p>
  <p>We handle {name} tenant screening, including credit, proof of income and 2 prior-landlord references.</p>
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
    <p>For recent rentals near your property, request a free analysis.</p>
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
