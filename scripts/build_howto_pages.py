#!/usr/bin/env python3
"""
build_howto_pages.py — Generate 4 HowTo schema pages targeting high-intent
voice/AI search queries that don't exist on nitingadura.com yet.

Each page has:
- HowTo + FAQPage + BreadcrumbList schema
- Step-by-step structured content (AI engines extract verbatim)
- Estimated cost / time per step
- Links to related pages
"""
from __future__ import annotations
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = dt.date.today().isoformat()

GUIDES = [
    {
        "slug": "how-to-sell-a-house-in-nyc",
        "h1": "How to Sell a House in NYC — 9-Step 2026 Guide",
        "title": "How to Sell a House in NYC in 2026 — Step-by-Step Process | Nitin Gadura",
        "intent": "Sellers researching the NYC home-sale process",
        "intro": "Selling a house in NYC takes nine steps. Attorneys usually handle the contract and the closing. The timing and the costs depend on your home, the buyer's financing, the title and the services you agree on.",
        "meta": "How to sell a house in NYC in nine steps. Attorneys usually handle the contract and the closing. The timing and the costs depend on your home and your sale.",
        "tool_needed": "NYS-licensed real estate broker, NY attorney, professional photographer",
        "steps": [
            ("Get a CMA (Comparative Market Analysis)", "We review relevant recent comparable sales, considering location, property type, size, condition and other market factors. The selection of comparable properties depends on the available evidence and the property being evaluated. Free CMA on request.", "PT45M", 0),
            ("Pick listing strategy", "Decide how much help you want with pricing, marketing, showings and negotiating. Broker commission is negotiable and set by your listing agreement, so get the services and the fee in writing before you sign.", "PT30M", 0),
            ("Pre-listing inspection", "Optional. It can help you find problems before a buyer does. Ask your attorney first, because you may have to tell the buyer what it finds. Ask for the price before you book.", "PT2H", 0),
            ("Professional photography + staging", "Use professional photos. They are the first thing buyers see. Staging is optional. Ask for a written price before you agree to either one.", "PT3H", 0),
            ("Write listing copy + price", "List Thursday morning for max weekend showing volume. Price within 2% of recent sold comps for first-14-day momentum.", "PT2H", 0),
            ("MLS + syndication exposure", "OneKey® MLS placement → auto-syndicates to Zillow, Realtor.com, Homes.com. Add StreetEasy for NYC listings.", "PT1H", 0),
            ("Showings + open house", "Plan an open house for the first weekend. Pre-screen attendees by mortgage pre-approval.", "", 0),
            ("Offer review + acceptance", "Your attorney usually prepares the contract of sale, and the buyer's attorney negotiates it before anyone signs. If you are selling a one- to four-family home, give the buyer your completed Property Condition Disclosure Statement before the buyer signs, unless your sale is exempt. Don't sign any paper from a buyer until your attorney has read it.", "", 0),
            ("Attorney coordination + closing", "Closing timelines vary depending on financing, inspections, title clearance, attorney review and any applicable building approvals. Your attorney and lender can help establish a realistic timeline for your transaction. Your attorney handles title cure, payoffs and escrow. Before you send or receive a wire, call your attorney at a number you already know and confirm the instructions.", "", 0),
        ],
        "faqs": [
            ("How long does it take to sell a house in NYC?",
             "It depends on the price, the home's condition and the time of year. Closing timelines vary depending on financing, inspections, title clearance, attorney review and any applicable building approvals. Your attorney and lender can help establish a realistic timeline for your transaction."),
            ("What are typical NYC seller closing costs?",
             "The total depends on the location, sale price, property type, title circumstances, financing and the services you agree on. Sellers usually pay the broker commission (negotiable, and set by your listing agreement), New York State transfer tax (0.4% of the sale price, or 0.65% on a New York City one- to three-family home, condo or co-op of $3 million or more, or on other New York City property, including a four-family house, of $2 million or more), New York City transfer tax (1% at $500,000 or less, or 1.425% above that, for one- to three-family homes, condos and co-ops), an attorney and other fees. Title problems or a co-op flip tax add to it. Ask each company for its fee in writing."),
            ("Do I need an attorney to sell a home in NY?",
             "New York law doesn't require it, but it is standard practice, and you should have your own. In NYC the seller's attorney usually prepares the contract, negotiates it with the buyer's attorney, manages the closing, and handles the deed transfer."),
            ("Can I sell my NYC home FSBO without a broker?",
             "Yes. Selling on your own is legal. You handle the pricing, marketing, showings and negotiating yourself. To put your home on the MLS you need a participating broker, and some brokers offer listing-only service. Compare the work, the costs and the help you would get each way before you decide."),
        ],
    },
    {
        "slug": "how-to-rent-out-an-apartment-in-ny",
        "h1": "How to Rent Out an Apartment in NY — 8-Step Landlord Guide",
        "title": "How to Rent Out an Apartment in NY in 2026 — Landlord Process | Nitin Gadura",
        "intent": "First-time and small landlords learning the NY rental process",
        "intro": "Renting out an apartment in NY in 2026 has changed dramatically since the 2019 Housing Stability and Tenant Protection Act and the 2024 NYC broker-fee rules. Here's the legal-compliant 8-step process.",
        "tool_needed": "NY-licensed broker (recommended), tenant screening service, lease forms",
        "steps": [
            ("Verify rent stabilization status", "Check at NYC Rent Guidelines Board or HCR registry. Pre-1974 buildings with 6+ units are typically stabilized. Stabilized units have annual increase caps.", "PT1H", 0),
            ("Set rent based on comps", "Pull comparable rentals in same ZIP, building tier, and bedroom count. An overpriced listing can sit empty, and each empty month costs you a month of rent.", "PT45M", 0),
            ("Photography + listing prep", "Professional photos (or high-quality phone shots in good light). Clear, bright photos help renters decide whether to visit.", "PT2H", 200),
            ("List on MLS + StreetEasy + Zillow", "Cross-post for max exposure. NYC: StreetEasy is dominant. LI: Zillow + Realtor.com.", "PT1H", 0),
            ("Tenant screening (NY-compliant)", "Credit (650+ typical), employment + income verification (40x rent), 2 prior-landlord refs, ID. Application fee capped at $20 per applicant.", "PT3D", 50),
            ("Apply equally — source-of-income protection", "Section 8, CityFHEPS, SSDI, child support must be considered equally. Refusing voucher tenants is illegal in NY State + NYC.", "ongoing", 0),
            ("Lease execution", "1 or 2 year lease standard. Must include landlord disclosure (LL §235-f), security deposit terms, rent stabilization status if applicable.", "PT1H", 0),
            ("Move-in + collect deposits", "First month + security (capped at 1 month's rent). Document apartment condition with dated photos for security-deposit return later.", "PT1H", 0),
        ],
        "faqs": [
            ("Can I refuse a Section 8 voucher tenant in NY?",
             "No. Source-of-income discrimination is illegal in NY State + NYC. Section 8, CityFHEPS, SSDI, and child support must be considered equally with cash-paying applicants. Violations: up to $250K per case."),
            ("How much can I charge for a security deposit in NY?",
             "Capped at 1 month's rent (NY State Tenant Protection Act 2019). Must be returned within 14 days of move-out with itemized written deduction list."),
            ("How long does it take to rent an apartment in NY?",
             "It depends on the price, the condition of the apartment and how many renters are looking in the area when you list. Time to keys-in-hand runs from listing through credit check, lease execution, and move-in."),
            ("Who pays the broker fee in NYC?",
             "As of 2024 NYC law, the party who hired the broker pays. Landlord-side brokers cannot bill tenants for the rental commission. Tenant-side brokers (renter-hired) can charge tenants."),
        ],
    },
    {
        "slug": "how-to-screen-a-tenant-in-ny",
        "h1": "How to Screen a Tenant in NY — Legal-Compliant 6-Step Process",
        "title": "How to Screen a Tenant in NY (2026 Compliance) | Nitin Gadura",
        "intent": "Landlords avoiding NY tenant-screening violations",
        "intro": "NY tenant screening has the strictest legal requirements in the country. Source-of-income protection, $20 application fee cap, written-denial-reason rule, and the 2024 NYC broker-fee disclosure all create traps for unwary landlords. Here's the 6-step compliant process.",
        "total_time": "P5D",
        "tool_needed": "Background check service (TransUnion SmartMove, RentSpree, etc.)",
        "steps": [
            ("Set written screening criteria BEFORE listing", "Required: minimum credit, income multiple, prior eviction status, criminal background limits. Apply identically to every applicant.", "PT2H", 0),
            ("Cap application fee at $20", "NY State law caps fees at $20 per applicant. No 'processing,' 'admin,' or 'background-check' fees beyond this. Fees above $20 = lawsuit-bait.", "PT0M", 0),
            ("Pull credit + verify income", "650+ typical for market-rate. Income: 40x monthly rent (single tenant) or 36x combined (multiple tenants). Verify last 30 days of income.", "PT24H", 35),
            ("Verify employment + landlord references", "Call current employer (verify position + tenure). Call 2 prior landlords (verify on-time payments + condition of unit at move-out).", "PT2H", 0),
            ("Apply criteria equally — no protected-class discrimination", "Federal + NY State + NYC anti-discrimination: race, color, national origin, religion, sex, familial status, disability, source of income, sexual orientation, gender identity, age, marital status, military status. Same criteria for everyone.", "ongoing", 0),
            ("Provide written denial reason within 30 days if rejecting", "NY law requires written reason. 'Insufficient income' is acceptable; 'too many kids in the household' is illegal (familial status protection).", "PT30M", 0),
        ],
        "faqs": [
            ("What's the $20 application fee cap in NY?",
             "NY State law caps tenant application fees at $20 per applicant. This includes credit-check costs. Landlords must absorb screening costs above $20. Fees above the cap can trigger fines up to $1,000 per violation."),
            ("Can I refuse a tenant with bad credit?",
             "Yes — IF you apply the same credit standard to every applicant AND provide written denial reason. You cannot use 'bad credit' selectively against protected classes."),
            ("Do I have to accept Section 8 vouchers in NY?",
             "Yes. Source-of-income protection is statewide. Section 8, CityFHEPS, SSDI, child support, alimony, veteran benefits all protected. Refusing a voucher tenant if other criteria are met is illegal."),
            ("How fast can I run NY tenant screening?",
             "Standard: 1–3 business days (credit pull + employment verification). Rush: same-day with services like SmartMove ($40 fee)."),
        ],
    },
    {
        "slug": "how-to-negotiate-a-real-estate-deal-in-ny",
        "h1": "How to Negotiate a NYC Real Estate Deal — 7 Levers",
        "title": "How to Negotiate a NYC Real Estate Deal in 2026 | Nitin Gadura",
        "intent": "Buyers and sellers preparing to negotiate",
        "intro": "Negotiating NYC real estate is different from most US markets. Multiple-offer dynamics, attorney-managed contracts, NY-specific contingencies, and closing dates that change from sale to sale give experienced negotiators 7 specific levers. Here's how to use them.",
        "meta": "Negotiating NYC real estate is different from most US markets. Here are seven levers, from multiple offers to closing dates, and how to use them.",
        "total_time": "PT4H",
        "tool_needed": "NYS-licensed broker, NY real estate attorney, mortgage pre-approval",
        "steps": [
            ("Lock pre-approval BEFORE making offer", "Strong pre-approval letter (lender + amount + credit-pull date) signals seriousness. Verbal pre-qualifications are worthless in multi-offer.", "PT2D", 0),
            ("Read the listing agent's pricing strategy", "Has it been on market 30+ days? Price reduction yet? Comparable closings? These signal seller flexibility.", "PT1H", 0),
            ("Know what each contingency protects before you give one up", "Giving up a right to cancel can make your offer stronger, but you take on the risk. In Queens and on Long Island you can usually have the home inspected before you sign, so do that first. Have your attorney review the contract before you sign it. Once both sides have signed, it is usually binding.", "PT1H", 0),
            ("Earnest money level", "The contract sets the deposit, which you pay when you sign it. It is usually held in escrow by the attorney for the seller, and a larger deposit can make an offer stronger.", "PT30M", 0),
            ("Closing timeline flexibility", "Sellers value certainty. If your attorney and your lender say a faster closing is realistic, offering it can make your offer stronger.", "PT30M", 0),
            ("Inspection findings — repair credits, not redo demands", "Most NY homes are 50–100+ years old. Asking for cosmetic redos kills deals. Asking for a credit at closing can keep a deal alive. Ask your lender how large a credit it allows.", "PT2H", 0),
            ("Final negotiation: walk-away price set in writing", "Decide your absolute max BEFORE the back-and-forth. Walk away if exceeded. Don't let emotional momentum push you 5–10% over.", "PT30M", 0),
        ],
        "faqs": [
            ("Are real estate commissions negotiable in NY?",
             "Yes. No law sets them, so the commission is whatever you and the broker agree to in writing. Since the 2024 NAR settlement, buyers also agree on their agent's pay up front, in a written agreement."),
            ("How much earnest money is standard in NYC?",
             "The contract sets the amount. You pay it when you sign the contract, and the attorney for the seller usually holds it in escrow. Ask your attorney what to offer."),
            ("Can I waive the inspection contingency in NYC?",
             "You can, but it is risky, especially with an older home. Have the home inspected before you sign the contract. If you sign without this protection, you usually can't cancel over what an inspection finds."),
            ("What happens if my mortgage falls through after contract?",
             "It depends on your contract. With a mortgage contingency, you can usually cancel and get your deposit back if you meet its conditions and deadlines. Without one, you can lose your deposit. Ask your attorney before you sign."),
        ],
    },
]


TIME_UNITS = {"M": "minute", "H": "hour", "D": "day", "W": "week"}


def time_line(dur: str, cost: int) -> str:
    """The line under a step: PT45M becomes "45 minutes". A step with no time, or that takes no time, gets no line."""
    if not dur:
        return ""
    code = re.fullmatch(r"PT?(\d+)([MHDW])", dur)
    if code and code.group(1) == "0":
        return ""
    if code:
        dur = f"{code.group(1)} {TIME_UNITS[code.group(2)]}{'' if code.group(1) == '1' else 's'}"
    return f'\n<p class="step-meta">Estimated time: {dur}{f" · ~${cost}" if cost else ""}</p>'


def render(g: dict) -> str:
    slug = g["slug"]
    canonical = f"https://nitingadura.com/{slug}.html"
    meta_desc = g.get("meta") or g["intro"][:155]

    steps_html = ""
    for i, (name, text, dur, cost) in enumerate(g["steps"], 1):
        steps_html += f"""<div class="step">
<div class="step-num">{i}</div>
<div class="step-body">
<h3>{name}</h3>
<p>{text}</p>{time_line(dur, cost)}
</div>
</div>"""

    faq_html = "\n".join(
        f'<div class="faq-item"><div class="q">{q}</div><p>{a}</p></div>' for q, a in g["faqs"]
    )

    howto_steps = []
    for i, (name, text, dur, cost) in enumerate(g["steps"], 1):
        howto_steps.append({
            "@type": "HowToStep",
            "position": i,
            "name": name,
            "text": text,
            **({"totalTime": dur} if dur else {}),
        })
    howto_jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "HowTo",
        "name": g["h1"],
        "description": g["intro"],
        **({"totalTime": g["total_time"]} if g.get("total_time") else {}),
        "tool": [{"@type": "HowToTool", "name": g["tool_needed"]}],
        "step": howto_steps,
        "author": {"@type": "Person", "@id": "https://nitingadura.com/#nitin-gadura",
                   "name": "Nitin Gadura", "url": "https://nitingadura.com/about.html"},
        "publisher": {"@type": "RealEstateAgent", "name": "Gadura Real Estate, LLC"},
        "datePublished": TODAY,
        "dateModified": TODAY,
    }, indent=2, ensure_ascii=False)

    faq_jsonld = json.dumps({
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in g["faqs"]
        ],
    }, indent=2, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{g['title']}</title>
<meta name="description" content="{meta_desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{g['h1']}">
<meta property="og:description" content="{meta_desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:type" content="article">
<meta property="og:image" content="https://nitingadura.com/nitin-gadura.jpg">
<meta property="og:site_name" content="Nitin Gadura — Real Estate">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{g['h1']}">
<meta name="twitter:description" content="{meta_desc}">
<meta name="twitter:image" content="https://nitingadura.com/nitin-gadura.jpg">
<meta name="robots" content="index,follow,max-snippet:-1">
<meta name="author" content="Nitin Gadura">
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
  .answer-first{{background:#fff8e1;border-left:4px solid var(--green);padding:22px;margin:28px 0;border-radius:6px;font-size:16.5px}}
  article h2{{font-family:Montserrat;color:var(--navy);font-size:22px;margin:32px 0 14px}}
  .step{{display:grid;grid-template-columns:48px 1fr;gap:18px;background:var(--light);padding:22px;border-radius:8px;margin-bottom:14px}}
  .step-num{{width:42px;height:42px;border-radius:50%;background:var(--green);color:#fff;display:flex;align-items:center;justify-content:center;font-family:Montserrat;font-weight:700;font-size:18px}}
  .step-body h3{{font-family:Montserrat;color:var(--navy);font-size:17px;margin-bottom:6px}}
  .step-meta{{font-size:13px;color:#666;margin-top:8px;font-style:italic}}
  .faq-item{{background:var(--light);padding:18px 22px;border-radius:8px;margin-bottom:10px}}
  .faq-item .q{{font-weight:700;color:var(--navy);margin-bottom:8px;font-size:16px}}
  .cta{{background:linear-gradient(135deg,#fff,var(--light));border:2px solid var(--green);padding:24px;border-radius:10px;margin:32px 0;text-align:center}}
  .btn{{display:inline-block;background:var(--green);color:#fff;padding:12px 24px;border-radius:6px;font-weight:600}}
  footer{{background:var(--dark);color:rgba(255,255,255,.85);padding:32px 0;text-align:center;font-size:13px;margin-top:48px}}
</style>

<script type="application/ld+json">
{howto_jsonld}
</script>
<script type="application/ld+json">
{faq_jsonld}
</script>
<script type="application/ld+json">
{{
  "@context":"https://schema.org","@type":"BreadcrumbList",
  "itemListElement":[
    {{"@type":"ListItem","position":1,"name":"Home","item":"https://nitingadura.com/"}},
    {{"@type":"ListItem","position":2,"name":"How-To Guides","item":"{canonical}"}}
  ]
}}
</script>
</head>
<body>
<header><div class="container header-inner"><a href="/" class="logo">Nitin Gadura</a><nav><a href="/sell/">Sell</a><a href="/rent/">Rent</a><a href="/calculators/">Calculators</a><a href="tel:+19177050132">📞 (917) 705-0132</a></nav></div></header>
<section class="hero">
  <div class="container">
    <h1>{g['h1']}</h1>
    <p style="opacity:.95">For {g['intent']}. By Nitin Gadura, NYS Salesperson #10401383405. Last reviewed {TODAY}.</p>
  </div>
</section>
<div class="container">

<div class="answer-first">{g['intro']}</div>

<article>

<h2>The {len(g['steps'])}-Step Process</h2>
{steps_html}

<h2>Frequently Asked Questions</h2>
{faq_html}

</article>

<div class="cta">
  <h3 style="font-family:Montserrat;color:var(--navy);margin-bottom:10px">Want personalized guidance?</h3>
  <p style="margin-bottom:14px">Free 30-minute consultation. English, Hindi, Punjabi, Bengali, Spanish, Guyanese Creole.</p>
  <a class="btn" href="tel:+19177050132">📞 (917) 705-0132</a>
</div>

</div>
<footer>
  <div class="container">
    <p><strong>Gadura Real Estate, LLC</strong> · NYS Real Estate Principal Office #109926909 · © 2026</p>
  </div>
</footer>
</body>
</html>
"""


def main() -> int:
    for g in GUIDES:
        path = ROOT / f"{g['slug']}.html"
        path.write_text(render(g), encoding="utf-8")
        print(f"  ✓ /{g['slug']}.html")
    print(f"\n{len(GUIDES)} HowTo pages generated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
