#!/usr/bin/env python3
"""Providence Property Acquisitions website (static; preview on GitHub Pages, live on providencepropertyacquisitions.com).

Source of truth: Shaazia's revision brief of 1 Jan 2027 + rebrand message of the same day.
Rules:
- Her wording is used word for word. FAQ answers and the legal pages are my drafts: no invented
  facts (no figures, timescales, fees, purchase structures, track record).
- Positioning: independent property investment and acquisitions company. No estate-agency,
  deal-sourcing, brokerage or investment-intermediary language (check.py enforces a denylist).
- Company number, business email, social links and the form key are NOT invented. Until supplied,
  the page leaves them out and launch_blockers() lists them.
"""
import html, json, os, re
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
PREVIEW = True
SITE = "https://providencepropertyacquisitions.com"

BRAND = "Providence Property Acquisitions"
POSITIONING = "London Based. Globally Focused."
TAGLINE = "Strategic Acquisitions. Mutual Solutions. Global Partnerships."
LEGAL_NAME = "Providence Living Group Ltd"
TRADING = f"{BRAND} is a trading name of {LEGAL_NAME}."
REG_OFFICE = "5 New Providence Wharf, London E14 9PF"   # supplied Sep 2026
COMPANY_NO = None                                       # outstanding (statutory disclosure)
EMAIL = "acquisitions@providencepropertyacquisitions.com"   # supplied 1 Jan 2027
PHONE_DISPLAY = "07454 125635"
PHONE_E164 = "+447454125635"
WHATSAPP = "447454125635"                               # phone + WhatsApp supplied 1 Jan 2027
CONTACT_NAME = "Nadia"
WA_TEXT = "Hello, I would like to discuss a property with Providence Property Acquisitions."
WEB3FORMS_KEY = "ddf2c283-b988-4897-aac0-f2602a7799db"  # public access key (delivers only to her inbox)
SOCIAL = {}                                             # e.g. {"LinkedIn": "https://..."}; none until supplied

NAV = [("Home", "index.html#top"), ("About Us", "index.html#about"),
       ("Property Acquisitions", "index.html#acquisitions"), ("Estate Agent Partnerships", "index.html#agents"),
       ("International Investments", "index.html#international"), ("Contact", "index.html#contact")]
esc = html.escape
ARROW = '<svg class="arrow" viewBox="0 0 16 10" aria-hidden="true"><path d="M0 5h14M10 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>'
WA_ICON = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3C9 3 3.3 8.6 3.3 15.6c0 2.3.6 4.5 1.8 6.5L3 29l7.1-1.9c1.9 1 4 1.6 6 1.6 7 0 12.7-5.7 12.7-12.7S23 3 16 3zm0 23.4c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4.2 1.1 1.1-4.1-.3-.4c-1.1-1.7-1.7-3.7-1.7-5.7C5.1 9.8 10 5 16 5s10.9 4.9 10.9 10.9S22 26.4 16 26.4zm6-8.2c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7.1a8.9 8.9 0 0 1-4.4-3.9c-.3-.6.3-.5 1-1.8.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4s-1.2 1.1-1.2 2.8 1.2 3.2 1.4 3.5c.2.2 2.4 3.6 5.7 5 2.1.9 2.9 1 4 .8.6-.1 1.9-.8 2.2-1.5s.3-1.4.2-1.5c-.1-.2-.3-.3-.6-.4z"/></svg>'

def lines(text):
    """One phrase per line: 'A. B.' -> <span class="ln">A.</span> <span class="ln">B.</span>"""
    parts = re.findall(r"[^.]+\.", text)
    return " ".join(f'<span class="ln">{esc(p.strip())}</span>' for p in parts)

def ver(path):
    import hashlib
    return hashlib.sha1(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()[:10]

def wa_link(): return f"https://wa.me/{WHATSAPP}?text={quote(WA_TEXT)}"

def pic(name, alt, w, h, lazy=True, extra=""):
    load = ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return (f'<picture><source srcset="img/{name}.webp" type="image/webp">'
            f'<img src="img/{name}.jpg" alt="{esc(alt)}" width="{w}" height="{h}"{load}{extra}></picture>')

def logo(cls=""):
    return (f'<a class="brand {cls}" href="index.html#top" aria-label="{BRAND}, home">'
            f'<img src="img/logo/ppa-horizontal.png" alt="{BRAND}" width="434" height="100"></a>')

def head(title, desc, path):
    robots = '<meta name="robots" content="noindex, nofollow">' if PREVIEW else '<meta name="robots" content="index, follow">'
    url = f"{SITE}/{'' if path == 'index.html' else path}"
    org = {"@context": "https://schema.org", "@type": "Organization", "name": BRAND, "legalName": LEGAL_NAME,
           "slogan": TAGLINE, "url": SITE + "/",
           "address": {"@type": "PostalAddress", "streetAddress": "5 New Providence Wharf", "addressLocality": "London",
                       "postalCode": "E14 9PF", "addressCountry": "GB"}, "telephone": PHONE_E164}
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/img/og-image.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#A8B5A2">
<link rel="icon" href="img/logo/favicon-32.png" sizes="32x32" type="image/png">
<link rel="icon" href="img/logo/favicon-64.png" sizes="64x64" type="image/png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="fonts/cormorant-garamond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/montserrat.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css?v={ver("assets/site.css")}">
<script type="application/ld+json">{json.dumps(org)}</script>
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>
"""

def header():
    links = "\n".join(f'      <a href="{h}">{esc(t)}</a>' for t, h in NAV)
    return f"""<header class="site-header">
  <div class="wrap">
    {logo()}
    <input type="checkbox" id="menu" class="menu-toggle" aria-hidden="true" tabindex="-1">
    <nav class="nav" id="site-nav" aria-label="Main">
{links}
    </nav>
    <a class="btn btn-sage head-cta" href="index.html?enquiry=owner#contact">Discuss Your Property</a>
    <label for="menu" class="menu-btn" aria-label="Open menu" tabindex="0" role="button" aria-controls="site-nav"><span></span><span></span><span></span></label>
  </div>
</header>
"""

def footer():
    reg = f" Registered in England and Wales, company number {esc(COMPANY_NO)}." if COMPANY_NO else ""
    email_li = f'<li><a href="mailto:{esc(EMAIL)}">{esc(EMAIL).replace("@", "@<wbr>")}</a></li>' if EMAIL else ""
    soc = "".join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(n)}</a></li>' for n, u in SOCIAL.items() if u)
    soc_block = f'<div><h2 class="fh">Follow</h2><ul>{soc}</ul></div>' if soc else ""
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="foot-top">
      <div class="foot-brand">
        <a class="brand-stacked" href="index.html#top" aria-label="{BRAND}, home"><img src="img/logo/ppa-stacked.png" alt="{BRAND}" width="220" height="175" loading="lazy"></a>
        <p class="tagline">{lines(TAGLINE)}</p>
      </div>
      <div><h2 class="fh">Explore</h2><ul>
        <li><a href="index.html#about">About Us</a></li><li><a href="index.html#acquisitions">Property Acquisitions</a></li>
        <li><a href="index.html#agents">Estate Agent Partnerships</a></li><li><a href="index.html#international">International Investments</a></li>
        <li><a href="index.html#partnerships">Joint Venture Partnerships</a></li></ul></div>
      <div><h2 class="fh">Contact</h2><ul>
        {email_li}<li><a href="tel:{PHONE_E164}">{esc(PHONE_DISPLAY)}</a></li>
        <li><a href="{wa_link()}" target="_blank" rel="noopener">WhatsApp</a></li>
        <li><a href="index.html#contact">Enquiry form</a></li></ul></div>
      <div><h2 class="fh">Legal</h2><ul>
        <li><a href="privacy-policy.html">Privacy Policy</a></li><li><a href="terms.html">Terms and Conditions</a></li>
        <li><a href="risk-disclosure.html">Investment Risk Disclosure</a></li></ul></div>
      {soc_block}
    </div>
    <div class="foot-legal">
      <p><strong>{esc(TRADING)}</strong></p>
      <p>{LEGAL_NAME}. Registered office: {esc(REG_OFFICE)}.{reg}</p>
      <p>Property investment involves risk. The value of property and any income from it can fall as well as rise. Nothing on this website is financial, legal or tax advice, or an offer or invitation to invest. Please read our <a href="risk-disclosure.html">Investment Risk Disclosure</a>.</p>
      <p>&copy; <span data-year>2027</span> {LEGAL_NAME}. All rights reserved.</p>
    </div>
  </div>
</footer>
<a class="wa" href="{wa_link()}" target="_blank" rel="noopener" aria-label="Message us on WhatsApp">{WA_ICON}</a>
<script src="assets/site.js?v={ver("assets/site.js")}" defer></script>
</body>
</html>
"""

PROPS = [("Residential properties", "prop-residential", "A terrace of period townhouses on a tree-lined London street"),
         ("Buy-to-let properties", "prop-buy-to-let", "Red-brick mansion flats in St John's Wood, London"),
         ("Vacant and tenanted properties", "prop-vacant-tenanted", "A Georgian red-brick house with white sash windows"),
         ("Properties requiring refurbishment", "prop-refurbishment", "A kitchen part-way through refurbishment, units under protective sheeting"),
         ("Property portfolios", "prop-portfolios", "A long row of historic stone houses with tall chimneys"),
         ("Properties experiencing prolonged marketing periods", "prop-prolonged-marketing", "A London mews house with black garage doors and an external staircase")]
AGENT_LIST = ["Properties experiencing prolonged marketing periods", "Fallen-through transactions", "Motivated vendors",
              "Vacant and tenanted properties", "Landlord portfolio disposals", "Properties requiring refurbishment"]
REGIONS = [("United Kingdom", "London", "region-uk", "Red-brick London mansion blocks"),
           ("United States", "New York", "region-us", "The New York skyline at dusk across the East River"),
           ("Middle East", "Dubai", "region-me", "The Dubai skyline with the Burj Khalifa at dusk"),
           ("Indian Ocean", "Mauritius", "region-io", "Coastal homes along the shoreline at Flic en Flac, Mauritius")]
STEPS = [("Initial Conversation", "Understand your circumstances."),
         ("Property Assessment", "Review the property and its commercial suitability."),
         ("Proposed Solution", "Discuss a mutually beneficial approach."),
         ("Agreement", "Progress the transaction subject to due diligence and agreement.")]
FAQ = [  # my drafts, for her review
    ("Are you an estate agent?",
     "No. Providence Property Acquisitions is an independent property investment and acquisitions company. We acquire properties directly and work with landlords, property owners and estate agents to create mutually beneficial solutions."),
    ("What types of property do you consider?",
     "We consider residential and buy-to-let properties, vacant and tenanted properties, properties requiring refurbishment, property portfolios and properties that have experienced prolonged marketing periods."),
    ("Do you work with estate agents?",
     "Yes. We work collaboratively with estate agents and aim to build long-term professional relationships. Agents can present a property opportunity using the enquiry form."),
    ("How long does the process take?",
     "Every situation is different. After an initial conversation and a review of the property, we will explain the next steps clearly before anything is agreed."),
    ("How do joint venture partnerships work?",
     "We welcome private discussions with prospective partners. All potential partnerships are subject to due diligence, formal agreements and applicable regulatory requirements, and we recommend that every partner takes independent legal and financial advice."),
    ("Is my enquiry confidential?",
     "Yes. Every enquiry is handled with discretion. You can read how we look after your information in our Privacy Policy."),
]

def f_input(fid, name, label, typ="text", req=True, auto="", opt_note=False, extra=""):
    r = " required" if req else ""
    a = f' autocomplete="{auto}"' if auto else ""
    note = ' <span class="opt">(optional)</span>' if (opt_note and not req) else ""
    return f'<div class="field"><label for="{fid}">{esc(label)}{note}</label><input id="{fid}" name="{esc(name)}" type="{typ}"{a}{r}{extra}></div>'
def f_select(fid, name, label, options, req=True):
    opts = "".join(f"<option>{esc(o)}</option>" for o in options)
    return (f'<div class="field"><label for="{fid}">{esc(label)}</label><select id="{fid}" name="{esc(name)}"'
            f'{" required" if req else ""}><option value="" selected disabled>Please choose</option>{opts}</select></div>')
def f_text(fid, name, label, req=False):
    return (f'<div class="field full"><label for="{fid}">{esc(label)}{"" if req else " <span class=\"opt\">(optional)</span>"}</label>'
            f'<textarea id="{fid}" name="{esc(name)}"{" required" if req else ""}></textarea></div>')

def form():
    owner = "".join([
        f_input("o-name", "Name", "Name", auto="name"), f_input("o-tel", "Telephone", "Telephone", "tel", auto="tel"),
        f_input("o-email", "Email", "Email", "email", auto="email"), f_input("o-postcode", "Property postcode", "Property postcode", auto="postal-code"),
        f_select("o-type", "Property type", "Property type", ["House", "Flat or apartment", "Bungalow", "House in multiple occupation", "Mixed-use", "Other"]),
        f_select("o-occ", "Occupancy status", "Occupancy status", ["Vacant", "Tenanted", "Owner-occupied", "Other"]),
        f_input("o-price", "Asking price", "Asking price, if applicable", req=False, opt_note=False),
        f_text("o-info", "Additional information", "Additional information")])
    agent = "".join([
        f_input("a-name", "Agent name", "Agent name", auto="name"), f_input("a-agency", "Agency name", "Agency name", auto="organization"),
        f_input("a-email", "Email", "Email", "email", auto="email"), f_input("a-tel", "Telephone", "Telephone", "tel", auto="tel"),
        f_input("a-address", "Property address", "Property address"), f_input("a-price", "Asking price", "Asking price"),
        f_input("a-link", "Property listing link", "Property listing link", "url", extra=' placeholder="https://"'),
        f_text("a-details", "Property details", "Property details", req=True)])
    partner = "".join([
        f_input("p-name", "Name", "Name", auto="name"), f_input("p-email", "Email", "Email", "email", auto="email"),
        f_input("p-tel", "Telephone", "Telephone", "tel", auto="tel"), f_input("p-country", "Country of residence", "Country of residence", auto="country-name"),
        f_select("p-region", "Preferred investment region", "Preferred investment region", ["United Kingdom", "United States", "Middle East", "Indian Ocean", "More than one region"]),
        f_select("p-interest", "Area of partnership interest", "Area of partnership interest", ["Residential property acquisitions", "Property refurbishment", "Property development", "Portfolio expansion", "International property", "Other"]),
        f_text("p-info", "Additional information", "Additional information")])
    action = "https://api.web3forms.com/submit" if WEB3FORMS_KEY else "#contact"
    key = f'<input type="hidden" name="access_key" value="{esc(WEB3FORMS_KEY)}"><input type="hidden" name="redirect" value="{SITE}/thank-you.html">' if WEB3FORMS_KEY else ""
    return f"""<form class="form" id="enquiry-form" method="post" action="{action}" novalidate data-live="{'1' if WEB3FORMS_KEY else '0'}">
  {key}<input type="hidden" name="subject" value="New website enquiry">
  <input type="hidden" name="from_name" value="{BRAND} website">
  <input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
  <fieldset class="cats"><legend>I am</legend>
    <input type="radio" name="Enquiry type" id="cat-owner" value="Property owner" checked><label for="cat-owner">A property owner</label>
    <input type="radio" name="Enquiry type" id="cat-agent" value="Estate agent"><label for="cat-agent">An estate agent</label>
    <input type="radio" name="Enquiry type" id="cat-partner" value="Investment partner"><label for="cat-partner">An investment partner</label>
  </fieldset>
  <fieldset class="group g-owner" data-cat="owner"><legend class="sr">Property owner details</legend><div class="grid">{owner}</div></fieldset>
  <fieldset class="group g-agent" data-cat="agent"><legend class="sr">Estate agent details</legend><div class="grid">{agent}</div></fieldset>
  <fieldset class="group g-partner" data-cat="partner"><legend class="sr">Investment partner details</legend><div class="grid">{partner}</div></fieldset>
  <label class="consent"><input type="checkbox" name="Privacy consent" value="Agreed" required><span>I agree that {BRAND} may use the information I have provided to respond to my enquiry, as described in the <a href="privacy-policy.html">Privacy Policy</a>.</span></label>
  <button class="btn btn-dark" type="submit">Send Enquiry {ARROW}</button>
  <p class="form-note" id="form-note" role="status" aria-live="polite" hidden></p>
</form>"""

def index():
    props = "\n".join(f'<figure class="prop">{pic(f, a, 960, 720)}<figcaption>{esc(t)}</figcaption></figure>' for t, f, a in PROPS)
    agents = "\n".join(f"<li>{esc(t)}</li>" for t in AGENT_LIST)
    regs = "\n".join(f'<figure class="region">{pic(f, a, 900, 1125)}<figcaption><span class="rn">{esc(t)}</span><span class="rs">{esc(s)}</span></figcaption></figure>' for t, s, f, a in REGIONS)
    steps = "\n".join(f'<li class="step"><span class="num" aria-hidden="true">{i}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></li>' for i, (t, d) in enumerate(STEPS, 1))
    faq = "\n".join(f'<details><summary>{esc(q)}</summary><div class="a"><p>{esc(a)}</p></div></details>' for q, a in FAQ)
    email_row = f'<a class="mail" href="mailto:{esc(EMAIL)}"><span class="l">Email</span><span class="v">{esc(EMAIL).replace("@", "@<wbr>")}</span></a>' if EMAIL else ""
    body = f"""<main id="main">

<section class="hero" aria-label="Introduction">
  <div class="hero-copy">
    <p class="positioning"><span class="lns">{lines(POSITIONING)}</span></p>
    <h1><span>We Buy Properties.</span> <span>We Create Solutions.</span></h1>
    <p class="lede">We are an independent property investment and acquisitions company working directly with landlords, property owners and estate agents to create mutually beneficial property transactions.</p>
    <p class="tagline">{lines(TAGLINE)}</p>
    <div class="btn-row">
      <a class="btn btn-dark" href="?enquiry=owner#contact">Discuss Your Property {ARROW}</a>
      <a class="btn btn-line" href="?enquiry=agent#contact">Work With Us</a>
    </div>
  </div>
  <figure class="hero-media">{pic("hero-canary-wharf", "The Canary Wharf skyline at night, lit towers rising into low cloud above the Thames", 1200, 1800, lazy=False)}</figure>
</section>

<section class="sec sec-cream" id="about">
  <div class="wrap narrow">
    <p class="kicker">About Us</p>
    <h2>Property Investment Built on Trust and Mutual Benefit</h2>
    <div class="cols2">
      <p>At {BRAND}, we believe successful property transactions begin with understanding the individual circumstances of every property owner.</p>
      <p>Our approach combines strategic property investment with bespoke solutions, transparency and commercial understanding. We aim to create outcomes that benefit all parties involved.</p>
    </div>
  </div>
</section>

<section class="sec sec-sage" id="acquisitions">
  <div class="wrap">
    <p class="kicker">Property Acquisitions</p>
    <h2>Properties We Consider</h2>
    <div class="prop-grid">
{props}
    </div>
    <div class="sec-cta"><a class="btn btn-dark" href="?enquiry=owner#contact">Discuss Your Property {ARROW}</a></div>
  </div>
</section>

<section class="sec sec-cream" id="agents">
  <div class="wrap split">
    <div class="split-media">{pic("agents-plans", "Architectural floor plans with drafting pencils and a ruler on a desk", 960, 1200)}</div>
    <div class="split-copy">
      <p class="kicker">Estate Agent Partnerships</p>
      <h2>Your Trusted Property Acquisition Partner</h2>
      <p>We work collaboratively with estate agents to identify suitable property acquisition opportunities and develop practical solutions for vendors.</p>
      <p class="list-intro">We welcome opportunities involving:</p>
      <ul class="ticks">
{agents}
      </ul>
      <p>Our objective is to facilitate mutually beneficial transactions and establish long-term professional relationships with estate agents.</p>
      <a class="btn btn-sage" href="?enquiry=agent#contact">Present a Property Opportunity {ARROW}</a>
    </div>
  </div>
</section>

<section class="sec sec-sage" id="international">
  <div class="wrap">
    <p class="kicker">International Property Investments</p>
    <h2 class="wide">{lines("Global Vision. Strategic Partnerships. Shared Ambitions.")}</h2>
    <p class="lede">Our investment strategy extends beyond the UK, with a focus on property acquisition and development opportunities across international markets.</p>
    <div class="regions">
{regs}
    </div>
    <p class="lede after">As we expand our international property portfolio, we welcome joint venture partnerships with like-minded investors who share our vision for long-term growth and value creation.</p>
    <p class="risk-note">Overseas property carries additional risks, including currency, legal, tax and political risks. See our <a href="risk-disclosure.html">Investment Risk Disclosure</a>.</p>
  </div>
</section>

<section class="sec sec-cream" id="partnerships">
  <div class="wrap narrow">
    <p class="kicker">Joint Venture Partnerships</p>
    <h2>Stronger Through Strategic Partnerships</h2>
    <p>By combining capital, expertise and market knowledge, we aim to pursue commercially viable property investments and develop mutually beneficial partnerships.</p>
    <p>We welcome private discussions with prospective partners interested in expanding their property portfolios alongside our company.</p>
    <p>All potential partnerships are subject to due diligence, formal agreements and applicable regulatory requirements.</p>
    <a class="btn btn-sage" href="?enquiry=partner#contact">Discuss a Partnership {ARROW}</a>
    <p class="risk-note">Joint ventures involve risk, including the risk of losing some or all of the capital contributed. Nothing on this website is an offer or invitation to invest.</p>
  </div>
</section>

<section class="sec sec-sage" id="how-it-works">
  <div class="wrap">
    <p class="kicker">How It Works</p>
    <h2>A clear, considered process</h2>
    <ol class="steps">
{steps}
    </ol>
  </div>
</section>

<section class="sec sec-cream" id="faq">
  <div class="wrap narrow">
    <p class="kicker">Questions</p>
    <h2>Frequently Asked Questions</h2>
    <div class="faq">
{faq}
    </div>
  </div>
</section>

<section class="sec sec-contact" id="contact">
  <div class="wrap contact-grid">
    <div class="contact-aside">
      <p class="kicker">Contact</p>
      <h2>Your next chapter starts with a conversation.</h2>
      <p>Whether you are a property owner, an estate agent or a prospective partner, choose the option that suits you and tell us a little about your enquiry.</p>
      <div class="direct">
        <div class="row"><span class="l">Your contact</span><span class="v">{CONTACT_NAME}</span></div>
        <a href="{wa_link()}" target="_blank" rel="noopener"><span class="l">WhatsApp</span><span class="v">Message us</span></a>
        <a href="tel:{PHONE_E164}"><span class="l">Telephone</span><span class="v">{esc(PHONE_DISPLAY)}</span></a>
        {email_row}
      </div>
    </div>
    {form()}
  </div>
</section>

</main>
"""
    return head(f"{BRAND} | We Buy Properties. We Create Solutions.",
                f"{BRAND} is an independent property investment and acquisitions company working directly with landlords, property owners and estate agents, with strategic partnerships in the UK and internationally.",
                "index.html") + header() + body + footer()

def legal_page(fname, title, desc, sections, intro=None):
    parts = [f"<p>{esc(intro)}</p>"] if intro else []
    for h, paras in sections:
        parts.append(f"<h2>{esc(h)}</h2>")
        for p in paras:
            parts.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in p) + "</ul>" if isinstance(p, list) else f"<p>{esc(p)}</p>")
    contact = EMAIL or "the contact details on our website"
    body = f"""<main id="main" class="legal"><div class="wrap">
<h1>{esc(title)}</h1>
<p class="updated">Last updated: January 2027</p>
{''.join(parts).replace('{EMAIL}', esc(contact))}
</div></main>
"""
    with open(os.path.join(ROOT, fname), "w") as f:
        f.write(head(f"{title} | {BRAND}", desc, fname) + header() + body + footer())

WHO = f"{TRADING} Our registered office is {REG_OFFICE}."
PRIVACY = [
    ("Who we are", [f"This website is operated by {LEGAL_NAME}, trading as {BRAND} (“we”, “us”). {LEGAL_NAME} is the controller of the personal information you provide through this website. Our registered office is {REG_OFFICE}.",
                    "If you have any questions about this policy or how we use your information, please contact us using {EMAIL}."]),
    ("Information we collect", ["Depending on the type of enquiry you make, we may collect:",
        ["your name, email address and telephone number", "for property owners: the property postcode, property type, occupancy status, any asking price and other details you provide",
         "for estate agents: your agency name, the property address, asking price, property details and listing link",
         "for prospective partners: your country of residence, preferred investment region and area of partnership interest",
         "anything else you choose to tell us, including by WhatsApp or telephone"]]),
    ("How we use your information", ["We use your information to respond to your enquiry, to assess a property or a possible partnership, to hold discussions with you and to keep a record of our communications.",
                                     "We rely on our legitimate interests in responding to and managing enquiries and, where you ask us to take steps before entering into an agreement, on those steps. We will only send you marketing if you have agreed to receive it, and you can opt out at any time."]),
    ("Sharing your information", ["We do not sell your information. Enquiry forms are delivered to our business email through a secure form-processing service. We may also share information with other service providers who help us run our business (for example email, hosting and IT providers), with professional advisers such as solicitors and accountants, and where the law requires it.",
                                  "Some service providers may process information outside the UK. Where this happens, we make sure appropriate safeguards are in place as required by UK data protection law."]),
    ("How long we keep it", ["We keep your information only for as long as we need it for the purposes above, including any legal, accounting or reporting requirements, and then delete it securely."]),
    ("Your rights", ["Under UK data protection law you have the right to ask for a copy of your information, to have it corrected or deleted, to restrict or object to how we use it, and to ask us to transfer it. To make a request, please contact us using {EMAIL}.",
                     "If you are unhappy with how we have handled your information, you can complain to the Information Commissioner’s Office (ico.org.uk)."]),
    ("Cookies", ["This website does not use advertising or analytics cookies. If that changes, we will update this policy and ask for your consent where required."]),
    ("Changes to this policy", ["We may update this policy from time to time. The latest version will always be available on this page."]),
]
TERMS = [
    ("About these terms", [f"These terms apply to your use of this website, operated by {LEGAL_NAME} trading as {BRAND}, whose registered office is {REG_OFFICE}. By using the website you accept these terms."]),
    ("Information only", ["The content of this website is for general information only. It is not financial, investment, legal, tax or other professional advice, and it is not an offer, invitation or inducement to buy or sell any property or to enter into any investment activity.",
                          "Any transaction or partnership is subject to due diligence, a formal written agreement and applicable legal and regulatory requirements. You should take independent professional advice before making any decision."]),
    ("Accuracy", ["We take care to keep the website accurate and up to date, but we do not guarantee that all information is complete, accurate or current. Photographs are used for illustration and do not show specific properties or opportunities unless stated."]),
    ("Intellectual property", ["The content, design and branding of this website belong to us or our licensors. You may view and print pages for your own personal use, but you may not reproduce or use them for commercial purposes without our permission."]),
    ("Links to other websites", ["Where this website links to other websites, those links are provided for convenience only. We are not responsible for the content of websites we do not control."]),
    ("Our liability", ["Nothing in these terms limits liability that cannot be limited under English law. Subject to that, we are not liable for any loss arising from your use of, or reliance on, this website."]),
    ("Governing law", ["These terms are governed by the laws of England and Wales, and the courts of England and Wales have exclusive jurisdiction."]),
]
RISK = [
    ("Property investment involves risk", ["The value of property, and any income from it, can fall as well as rise. You may get back less than you invest. Past performance is not a reliable indicator of future results, and any projections or examples are not guaranteed."]),
    ("Liquidity", ["Property is not a liquid investment. It can take time to sell, and it may not be possible to access capital when needed or at the expected price."]),
    ("Borrowing", ["Where property is bought with borrowed money, changes in interest rates or in the value of the property can increase losses as well as gains."]),
    ("Development and refurbishment", ["Development and refurbishment projects carry additional risks, including cost overruns, delays, planning and building regulation issues, and changes in market conditions before a project is complete."]),
    ("International property", ["Property outside the UK carries additional risks, including currency movements, different legal systems and ownership rules, tax treatment, and political or economic change. Local professional advice is essential."]),
    ("Joint venture partnerships", ["Joint venture partnerships involve risk, including the risk of losing some or all of the capital contributed. The terms of any partnership are set out in a formal written agreement, and every potential partnership is subject to due diligence and applicable regulatory requirements."]),
    ("No advice or offer", ["Nothing on this website is financial, investment, legal or tax advice, or an offer or invitation to invest. Any discussion of a partnership takes place privately and individually, and is subject to applicable regulation. Please take independent professional advice before making any decision."]),
]

def thank_you():
    body = f"""<main id="main" class="legal"><div class="wrap">
<h1>Thank you</h1>
<p>Your enquiry has been sent to {BRAND}. We will be in touch.</p>
<p><a class="btn btn-dark" href="index.html">Return to the homepage</a></p>
</div></main>
"""
    with open(os.path.join(ROOT, "thank-you.html"), "w") as f:
        f.write(head(f"Thank you | {BRAND}", "Your enquiry has been sent.", "thank-you.html").replace('content="index, follow"', 'content="noindex"') + header() + body + footer())

def sitemap():
    urls = ["", "privacy-policy.html", "terms.html", "risk-disclosure.html"]
    x = "".join(f"<url><loc>{SITE}/{u}</loc><lastmod>2027-01-01</lastmod></url>" for u in urls)
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{x}</urlset>\n')
    with open(os.path.join(ROOT, "robots.txt"), "w") as f:
        f.write("User-agent: *\nDisallow: /\n" if PREVIEW else f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")

def launch_blockers():
    out = []
    if not COMPANY_NO: out.append("Company number (legally required on the website)")
    if not EMAIL: out.append("Business email address")
    if not WEB3FORMS_KEY: out.append("Web3Forms access key (created with the business email) — form is in preview mode")
    if not SOCIAL: out.append("Social media links (none shown until supplied)")
    out.append("Professional review of investment wording, FAQ and legal pages")
    if PREVIEW: out.append("PREVIEW=True (noindex) until company number + professional review")
    return out

if __name__ == "__main__":
    with open(os.path.join(ROOT, "index.html"), "w") as f:
        f.write(index())
    legal_page("privacy-policy.html", "Privacy Policy", f"How {BRAND} collects and uses your personal information.", PRIVACY)
    legal_page("terms.html", "Terms and Conditions", f"Terms of use for the {BRAND} website.", TERMS)
    legal_page("risk-disclosure.html", "Investment Risk Disclosure", "Important information about the risks of property investment.", RISK)
    thank_you(); sitemap()
    print("built. launch blockers:")
    for b in launch_blockers(): print(" -", b)
