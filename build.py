#!/usr/bin/env python3
"""Providence Living Group landing page (static). Copy comes from Shaazia's brief of 30 Dec 2026.

Rules:
- Her brief text is used word for word. FAQ answers and the legal pages are drafts written by me:
  they must not invent facts about the business (no figures, timescales, fees, track record).
- Company number, business email and social links are NOT invented. Until she supplies them the
  page shows a neutral gap and launch_blockers() lists them.
- PREVIEW=True adds noindex so the GitHub Pages preview is not indexed.
"""
import html, json, os

ROOT = os.path.dirname(os.path.abspath(__file__))
PREVIEW = True

LEGAL_NAME = "Providence Living Group Ltd"
BRAND = "Providence Living Group"
REG_OFFICE = "5 New Providence Wharf, London E14 9PF"   # supplied by her, Sep 2026
COMPANY_NO = None                                       # outstanding (statutory disclosure)
EMAIL = None                                            # business email outstanding
PHONE_DISPLAY = "07455 125635"                          # company phone she gave (Sep 2026)
PHONE_E164 = "+447455125635"
WHATSAPP = "447455125635"                               # same number until she confirms otherwise
WA_TEXT = "Hello, I would like to arrange a confidential consultation with Providence Living Group."
SOCIAL = {"LinkedIn": None, "Instagram": None, "Facebook": None}  # URLs to be supplied

NAV = [("Home", "index.html#top"), ("About Us", "index.html#about"),
       ("Property Solutions", "index.html#solutions"), ("International Investments", "index.html#international"),
       ("Joint Ventures", "index.html#joint-ventures"), ("Contact Us", "index.html#contact")]

esc = html.escape
ARROW = '<svg class="arrow" viewBox="0 0 16 10" aria-hidden="true"><path d="M0 5h14M10 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.2"/></svg>'
WA_ICON = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3C9 3 3.3 8.6 3.3 15.6c0 2.3.6 4.5 1.8 6.5L3 29l7.1-1.9c1.9 1 4 1.6 6 1.6 7 0 12.7-5.7 12.7-12.7S23 3 16 3zm0 23.4c-1.9 0-3.8-.5-5.4-1.5l-.4-.2-4.2 1.1 1.1-4.1-.3-.4c-1.1-1.7-1.7-3.7-1.7-5.7C5.1 9.8 10 5 16 5s10.9 4.9 10.9 10.9S22 26.4 16 26.4zm6-8.2c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7.1a8.9 8.9 0 0 1-4.4-3.9c-.3-.6.3-.5 1-1.8.1-.2 0-.4 0-.6l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6c-.2 0-.6.1-.9.4s-1.2 1.1-1.2 2.8 1.2 3.2 1.4 3.5c.2.2 2.4 3.6 5.7 5 2.1.9 2.9 1 4 .8.6-.1 1.9-.8 2.2-1.5s.3-1.4.2-1.5c-.1-.2-.3-.3-.6-.4z"/></svg>'
SOCIAL_ICON = {
    "LinkedIn": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3zM9 9h3.8v1.7h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.4c0-1.3 0-3-1.8-3s-2.1 1.4-2.1 2.9V21H9z"/></svg>',
    "Instagram": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7a5 5 0 1 0 0 10 5 5 0 0 0 0-10zm0 8.2a3.2 3.2 0 1 1 0-6.4 3.2 3.2 0 0 1 0 6.4zM17.3 5.5a1.2 1.2 0 1 0 0 2.4 1.2 1.2 0 0 0 0-2.4zM12 2.2c2.7 0 3 0 4 .1 2.7.1 4 1.4 4.1 4.1.1 1 .1 1.3.1 4s0 3-.1 4c-.1 2.7-1.4 4-4.1 4.1-1 .1-1.3.1-4 .1s-3 0-4-.1c-2.7-.1-4-1.4-4.1-4.1-.1-1-.1-1.3-.1-4s0-3 .1-4C4 3.7 5.3 2.4 8 2.3c1-.1 1.3-.1 4-.1z"/></svg>',
    "Facebook": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 22v-8.2h2.8l.4-3.2h-3.2V8.5c0-.9.3-1.6 1.6-1.6h1.7V4.1c-.3 0-1.3-.1-2.5-.1-2.5 0-4.2 1.5-4.2 4.3v2.4H7.3v3.2h2.8V22z"/></svg>',
}

def wa_link():
    from urllib.parse import quote
    return f"https://wa.me/{WHATSAPP}?text={quote(WA_TEXT)}"

def head(title, desc, path):
    robots = '<meta name="robots" content="noindex, nofollow">' if PREVIEW else '<meta name="robots" content="index, follow">'
    org = {"@context": "https://schema.org", "@type": "Organization", "name": BRAND, "legalName": LEGAL_NAME,
           "address": {"@type": "PostalAddress", "streetAddress": "5 New Providence Wharf", "addressLocality": "London",
                       "postalCode": "E14 9PF", "addressCountry": "GB"},
           "telephone": PHONE_E164, "areaServed": ["GB", "US", "AE", "MU"]}
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="img/hero-canary-wharf.jpg">
<meta name="theme-color" content="#161616">
<link rel="preload" href="fonts/cormorant-garamond.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/montserrat.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/site.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' fill='%23161616'/%3E%3Ctext x='32' y='45' font-family='Georgia,serif' font-size='40' text-anchor='middle' fill='%23A8B5A2'%3EP%3C/text%3E%3C/svg%3E">
<script type="application/ld+json">{json.dumps(org)}</script>
</head>
<body id="top">
<a class="skip" href="#main">Skip to content</a>
"""

def header():
    links = "\n".join(f'    <a href="{h}">{esc(t)}</a>' for t, h in NAV)
    return f"""<header class="site-header">
  <div class="wrap">
    <a class="brand" href="index.html#top" aria-label="{BRAND}, home"><span class="n">Providence</span><span class="s">Living Group</span></a>
    <input type="checkbox" id="menu" class="menu-toggle" aria-hidden="true">
    <label for="menu" class="menu-btn" aria-label="Menu"><span></span><span></span><span></span></label>
    <nav class="nav" aria-label="Main">
{links}
    <a class="btn btn-dark" href="index.html#contact">Book a Consultation</a>
    </nav>
  </div>
</header>
"""

def footer():
    soc = "".join(f'<a href="{esc(u) if u else "#contact"}" aria-label="{n}"{"" if u else " data-pending=\"social\""}>{SOCIAL_ICON[n]}</a>' for n, u in SOCIAL.items())
    reg = f"Company number {esc(COMPANY_NO)}. " if COMPANY_NO else ""
    contact_li = f'<li><a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></li>' if EMAIL else ""
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="foot-top">
      <div>
        <a class="brand" href="index.html#top"><span class="n">Providence</span><span class="s">Living Group</span></a>
        <p>Bespoke property solutions for property owners and investors.</p>
        <div class="social">{soc}</div>
      </div>
      <div><h4>Explore</h4><ul>
        <li><a href="index.html#about">About Us</a></li><li><a href="index.html#solutions">Property Solutions</a></li>
        <li><a href="index.html#international">International Investments</a></li><li><a href="index.html#joint-ventures">Joint Ventures</a></li>
        <li><a href="index.html#faq">FAQs</a></li></ul></div>
      <div><h4>Contact</h4><ul>
        <li><a href="index.html#contact">Book a Confidential Consultation</a></li>
        <li><a href="{wa_link()}" target="_blank" rel="noopener">WhatsApp</a></li>
        <li><a href="tel:{PHONE_E164}">{esc(PHONE_DISPLAY)}</a></li>{contact_li}</ul></div>
      <div><h4>Legal</h4><ul>
        <li><a href="privacy-policy.html">Privacy Policy</a></li><li><a href="terms.html">Terms and Conditions</a></li>
        <li><a href="risk-disclosure.html">Investment Risk Disclosure</a></li></ul></div>
    </div>
    <div class="foot-legal">
      <p>{LEGAL_NAME}. Registered office: {esc(REG_OFFICE)}. {reg}</p>
      <p>Property investment involves risk. The value of property and any income from it can fall as well as rise, and you may get back less than you invest. Nothing on this website is financial, legal or tax advice, or an offer or invitation to invest. Please read our <a href="risk-disclosure.html">Investment Risk Disclosure</a>.</p>
      <p>&copy; <span data-year>2026</span> {LEGAL_NAME}. All rights reserved.</p>
    </div>
  </div>
</footer>
<a class="wa" href="{wa_link()}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">{WA_ICON}</a>
<script src="assets/site.js" defer></script>
</body>
</html>
"""

WHO = ["Landlords looking to exit the property market.", "Retiring landlords.", "Owners struggling to sell their properties.",
       "Landlords facing increasing property expenses.", "Owners of vacant or tenanted properties.",
       "Owners of properties requiring refurbishment.", "Landlords looking to dispose of property portfolios.",
       "First-time and experienced property investors."]
SOLUTIONS = [("Direct Property Acquisitions", "A straightforward alternative to the traditional selling process."),
             ("Bespoke Property Solutions", "Tailored strategies designed around your individual circumstances and objectives."),
             ("Landlord Exit Strategies", "Helping landlords transition out of property ownership."),
             ("Portfolio Acquisitions", "Solutions for landlords looking to sell multiple properties.")]
REGIONS = [("United Kingdom", "London", "region-uk.jpg", "Red-brick mansion blocks on a London street"),
           ("United States", "New York", "region-us.jpg", "The Manhattan skyline at dusk"),
           ("Middle East", "Dubai", "region-me.jpg", "The Burj Khalifa silhouetted at sunset"),
           ("Indian Ocean", "Island living", "region-io.jpg", "Overwater villas above clear turquoise water")]
JV = ["Residential property acquisitions", "Property refurbishments", "Property development",
      "Below-market-value opportunities", "Portfolio expansion", "International property investments"]
WHY = ["Personalised property solutions", "Strategic investment approach", "International market focus",
       "Confidential and discreet service", "Transparent communication", "Long-term partnerships",
       "Commitment to integrity and mutual benefit"]
STEPS = [("Initial Consultation", "We understand your circumstances, ambitions and objectives."),
         ("Explore Opportunities", "We assess potential solutions and identify suitable opportunities."),
         ("Develop a Strategy", "We establish a clear approach aligned with your objectives."),
         ("Move Forward Together", "We work collaboratively towards the agreed outcome.")]
ENQUIRY = [("selling", "Selling a property"), ("landlord-exit", "Landlord exit solutions"),
           ("uk-investment", "UK property investment"), ("international", "International property investment"),
           ("joint-venture", "Joint venture partnerships"), ("general", "General enquiries")]
# Draft answers (mine) — no invented figures, fees or timescales. For her review.
FAQ = [
    ("Are you an estate agent or a cash-buying company?",
     "No. Providence Living Group is a property investment and acquisitions business. Rather than offering one standard route, we look at your circumstances and objectives and develop a solution around them. Depending on the situation, that may include acquiring a property directly."),
    ("What types of property do you consider?",
     "We consider residential property in a range of situations, including vacant and tenanted homes, properties that need refurbishment and complete portfolios."),
    ("Can you help if my property has tenants in it?",
     "Yes. We work with owners of both vacant and tenanted properties, and we take the position of any tenants into account when developing a solution."),
    ("How long does the process take?",
     "Every situation is different. Once we understand your circumstances, we will explain the likely steps and a realistic timeline before you decide whether to proceed."),
    ("Do you work with international investors?",
     "Yes. We work with investors exploring opportunities in the United Kingdom, the United States, the Middle East and the Indian Ocean region, aligned with their individual investment objectives."),
    ("How are joint venture partnerships structured?",
     "Each partnership is considered individually and structured around shared objectives, transparency and mutual benefit. Any partnership is subject to due diligence, a formal written agreement and applicable regulatory requirements. We recommend that every partner takes independent legal and financial advice."),
    ("Is my enquiry confidential?",
     "Yes. Every enquiry is handled with discretion. You can read how we look after your information in our Privacy Policy."),
]

def index():
    who = "\n".join(f'<li><span class="no">{i:02d}</span><span>{esc(t)}</span></li>' for i, t in enumerate(WHO, 1))
    sols = "\n".join(f'<article class="sol reveal"><span class="no">{i:02d}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></article>' for i, (t, d) in enumerate(SOLUTIONS, 1))
    regs = "\n".join(f'<figure class="region reveal"><img src="img/{f}" alt="{esc(a)}" loading="lazy" width="900" height="1125"><figcaption><small>{esc(s)}</small>{esc(t)}</figcaption></figure>' for t, s, f, a in REGIONS)
    jv = "\n".join(f"<li>{esc(t)}</li>" for t in JV)
    why = "\n".join(f'<div class="why"><span class="mk" aria-hidden="true"></span><span>{esc(t)}</span></div>' for t in WHY)
    steps = "\n".join(f'<li class="step reveal"><span class="k">Step {i}</span><h3>{esc(t)}</h3><p>{esc(d)}</p></li>' for i, (t, d) in enumerate(STEPS, 1))
    faq = "\n".join(f'<details><summary>{esc(q)}</summary><div class="a"><p>{esc(a)}</p></div></details>' for q, a in FAQ)
    opts = "\n".join(f'<option value="{v}">{esc(t)}</option>' for v, t in ENQUIRY)
    email_row = f'<a href="mailto:{esc(EMAIL)}"><span class="l">Email</span><span class="v">{esc(EMAIL)}</span></a>' if EMAIL else ""
    body = f"""<main id="main">

<section class="hero" aria-label="Introduction">
  <div class="hero-copy">
    <p class="eyebrow">Providence Living Group</p>
    <h1><span>Your Property.</span> <span>Your Ambitions.</span> <span><em class="it">Our Expertise.</em></span></h1>
    <p class="sub">Bespoke property solutions for property owners and investors.</p>
    <p class="lede">At Providence Living Group, we connect property owners with tailored solutions and investors with opportunities across international property markets.</p>
    <div class="btn-row">
      <a class="btn btn-dark" href="?enquiry=selling#contact">Sell Your Property {ARROW}</a>
      <a class="btn btn-line" href="#international">Explore Investment Opportunities</a>
    </div>
  </div>
  <figure class="hero-media">
    <img src="img/hero-canary-wharf.jpg" alt="The Canary Wharf skyline at night, lit towers rising into low cloud above the Thames" width="1200" height="1800" fetchpriority="high">
    <figcaption>Canary Wharf, London</figcaption>
  </figure>
</section>

<section class="sec" id="about">
  <div class="wrap about-grid">
    <div class="reveal">
      <p class="eyebrow">About Us</p>
      <p class="serif-lede">At Providence Living Group, we believe successful property transactions are built on trust, transparency and mutual benefit.</p>
    </div>
    <div class="body reveal">
      <p>Our approach is centred on understanding our clients’ individual circumstances, identifying opportunities and developing bespoke strategies that align with their objectives.</p>
      <p>Whether you are looking to sell a property, exit the rental market, build an investment portfolio or explore international opportunities, we are here to help.</p>
    </div>
  </div>
</section>

<section class="sec sec-tint" id="who-we-help">
  <div class="wrap">
    <div class="head reveal"><p class="eyebrow">Who We Help</p><h2>Tailored to your circumstances.</h2></div>
    <ul class="help-list reveal">
{who}
    </ul>
  </div>
</section>

<section class="sec" id="solutions">
  <div class="wrap">
    <div class="head reveal"><p class="eyebrow">Our Property Solutions</p><h2>A considered alternative to the conventional sale.</h2></div>
    <div class="sol-grid">
{sols}
    </div>
    <div class="sec-cta reveal">
      <a class="btn btn-dark" href="?enquiry=selling#contact">Book a Confidential Consultation {ARROW}</a>
    </div>
  </div>
</section>

<section class="sec sec-tint" id="international">
  <div class="wrap">
    <div class="intl-top reveal">
      <div><p class="eyebrow">International Property Investments</p><h2>Local Knowledge. <em class="it">Global Opportunities.</em></h2></div>
      <p class="lede">We help investors identify and explore property investment opportunities across international markets.</p>
    </div>
    <p class="jv-intro reveal">Our geographical focus includes</p>
    <div class="regions">
{regs}
    </div>
    <div class="intl-foot reveal">
      <p>Whether you are looking for rental income, capital appreciation, property development opportunities or portfolio diversification, our approach focuses on identifying opportunities aligned with your investment objectives.</p>
      <div class="btn-wrap"><a class="btn btn-dark" href="?enquiry=international#contact">Discover Global Opportunities {ARROW}</a></div>
    </div>
    <p class="risk-note">Overseas property carries additional risks, including currency, legal, tax and political risks. The value of investments can fall as well as rise. See our <a href="risk-disclosure.html">Investment Risk Disclosure</a>.</p>
  </div>
</section>

<section class="sec sec-sage" id="joint-ventures">
  <div class="wrap jv-grid">
    <div class="reveal">
      <p class="eyebrow">Joint Venture Partnerships</p>
      <h2>Stronger Through Partnership</h2>
      <div class="body" style="margin-top:30px">
        <p>We welcome opportunities to collaborate with investors through carefully structured joint venture partnerships.</p>
        <p>By combining capital, expertise, market knowledge and strategic resources, we aim to identify attractive property opportunities and maximise value.</p>
        <p>Every partnership is structured around shared objectives, transparency and mutual benefit, subject to due diligence and applicable regulatory requirements.</p>
      </div>
      <div style="margin-top:36px"><a class="btn btn-dark" href="?enquiry=joint-venture#contact">Partner With Us {ARROW}</a></div>
    </div>
    <div class="reveal">
      <p class="jv-intro">Our joint venture interests include</p>
      <ul class="jv-list">
{jv}
      </ul>
      <p class="risk-note">Joint ventures involve risk, including the risk of losing some or all of the capital contributed. Nothing on this website is an offer or invitation to invest. See our <a href="risk-disclosure.html">Investment Risk Disclosure</a>.</p>
    </div>
  </div>
</section>

<section class="sec sec-dark" id="why">
  <div class="wrap">
    <div class="head reveal"><p class="eyebrow">Why Choose Providence Living Group?</p><h2>Discretion, integrity and a long-term view.</h2></div>
    <div class="why-grid reveal">
{why}
    </div>
  </div>
</section>

<section class="sec" id="how-it-works">
  <div class="wrap">
    <div class="head reveal"><p class="eyebrow">How It Works</p><h2>Four clear steps.</h2></div>
    <ol class="steps">
{steps}
    </ol>
    <div class="sec-cta reveal"><a class="btn btn-dark" href="#contact">Book a Confidential Consultation {ARROW}</a></div>
  </div>
</section>

<section class="sec sec-tint" id="faq">
  <div class="wrap faq-grid">
    <div class="reveal"><p class="eyebrow">Frequently Asked Questions</p><h2>Questions, answered.</h2></div>
    <div class="faq reveal">
{faq}
    </div>
  </div>
</section>

<section class="sec" id="contact">
  <div class="wrap contact-grid">
    <div class="contact-aside reveal">
      <p class="eyebrow">Contact Us</p>
      <h2>Your next chapter starts with a conversation.</h2>
      <p class="lede">Whether you are a property owner, landlord or investor, get in touch to discuss how we can work together.</p>
      <div class="direct">
        <a href="{wa_link()}" target="_blank" rel="noopener"><span class="l">WhatsApp</span><span class="v">Message us</span></a>
        <a href="tel:{PHONE_E164}"><span class="l">Telephone</span><span class="v">{esc(PHONE_DISPLAY)}</span></a>
        {email_row}
      </div>
    </div>
    <form class="form reveal" id="enquiry-form" method="post" action="#contact" novalidate>
      <div class="field"><label for="f-name">Full name</label><input id="f-name" name="name" autocomplete="name" required></div>
      <div class="field"><label for="f-email">Email address</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
      <div class="field"><label for="f-tel">Telephone number</label><input id="f-tel" name="telephone" type="tel" autocomplete="tel" required></div>
      <div class="field"><label for="f-country">Country of residence</label><input id="f-country" name="country" autocomplete="country-name" required></div>
      <div class="field full"><label for="f-enquiry">Nature of enquiry</label><select id="f-enquiry" name="enquiry" required><option value="" selected disabled>Please choose</option>
{opts}
      </select></div>
      <div class="field full"><label for="f-location">Property location <span class="opt">(if applicable)</span></label><input id="f-location" name="property_location"></div>
      <div class="field full"><label for="f-info">Additional information</label><textarea id="f-info" name="message"></textarea></div>
      <p class="consent full">By submitting this form you agree that we may contact you about your enquiry. We treat every enquiry in confidence. See our <a href="privacy-policy.html">Privacy Policy</a>.</p>
      <div class="full"><button class="btn btn-dark" type="submit">Book a Confidential Consultation {ARROW}</button></div>
      <p class="form-note full" id="form-note" role="status" hidden></p>
    </form>
  </div>
</section>

</main>
"""
    return head(f"{BRAND} | Bespoke Property Solutions for Owners and Investors",
                "Providence Living Group connects property owners with bespoke property solutions and investors with opportunities across the UK, United States, Middle East and Indian Ocean.",
                "index.html") + header() + body + footer()

def legal_page(fname, title, desc, sections):
    parts = []
    for h, paras in sections:
        parts.append(f"<h2>{esc(h)}</h2>")
        for p in paras:
            if isinstance(p, list):
                parts.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in p) + "</ul>")
            else:
                parts.append(f"<p>{esc(p)}</p>")
    email_txt = EMAIL or "the contact details on our website"
    body = f"""<main id="main" class="legal"><div class="wrap">
<h1>{esc(title)}</h1>
<p class="updated">Last updated: December 2026</p>
{''.join(parts).replace('{EMAIL}', esc(email_txt))}
</div></main>
"""
    with open(os.path.join(ROOT, fname), "w") as f:
        f.write(head(f"{title} | {BRAND}", desc, fname) + header() + body + footer())

PRIVACY = [
    ("Who we are", [f"This website is operated by {LEGAL_NAME} (“we”, “us”). Our registered office is {REG_OFFICE}. We are the controller of the personal information you provide through this website.",
                    "If you have any questions about this policy or how we use your information, please contact us using {EMAIL}."]),
    ("Information we collect", ["When you complete our enquiry form, message us on WhatsApp or contact us by telephone, we may collect:",
                                ["your full name, email address and telephone number", "your country of residence",
                                 "the nature of your enquiry and the location of any property concerned",
                                 "any other information you choose to give us"]]),
    ("How we use your information", ["We use your information to respond to your enquiry, to arrange and hold a consultation, to assess possible solutions or opportunities, and to keep a record of our communications.",
                                     "We rely on our legitimate interests in responding to and managing enquiries, and, where you ask us to take steps before entering into an agreement, on those steps. We will only send you marketing if you have agreed to receive it, and you can opt out at any time."]),
    ("Sharing your information", ["We do not sell your information. We may share it with service providers who help us run our business (for example email, hosting and IT providers), with professional advisers such as solicitors and accountants, and where we are required to by law.",
                                  "Some of our service providers may process information outside the UK. Where this happens, we make sure appropriate safeguards are in place as required by UK data protection law."]),
    ("How long we keep it", ["We keep your information only for as long as we need it for the purposes above, including any legal, accounting or reporting requirements, and then delete it securely."]),
    ("Your rights", ["Under UK data protection law you have the right to ask for a copy of your information, to have it corrected or deleted, to restrict or object to how we use it, and to ask us to transfer it. To make a request, please contact us using {EMAIL}.",
                     "If you are unhappy with how we have handled your information, you can complain to the Information Commissioner’s Office (ico.org.uk)."]),
    ("Cookies", ["This website does not use advertising or analytics cookies. If that changes, we will update this policy and ask for your consent where required."]),
    ("Changes to this policy", ["We may update this policy from time to time. The latest version will always be available on this page."]),
]
TERMS = [
    ("About these terms", [f"These terms apply to your use of this website, which is operated by {LEGAL_NAME}, whose registered office is {REG_OFFICE}. By using the website you accept these terms."]),
    ("Information only", ["The content of this website is for general information only. It does not constitute financial, investment, legal, tax or other professional advice, and it is not an offer, invitation or inducement to buy or sell any property or to enter into any investment activity.",
                          "Any transaction or partnership is subject to due diligence, a formal written agreement and applicable legal and regulatory requirements. You should take independent professional advice before making any decision."]),
    ("Accuracy", ["We take care to keep the website accurate and up to date, but we do not guarantee that all information is complete, accurate or current. Images are used for illustration and do not represent specific properties or opportunities unless stated."]),
    ("Intellectual property", ["The content, design and branding of this website belong to us or our licensors. You may view and print pages for your own personal use, but you may not reproduce or use them for commercial purposes without our permission."]),
    ("Links to other websites", ["Where this website links to other websites, those links are provided for convenience only. We are not responsible for the content of websites we do not control."]),
    ("Our liability", ["Nothing in these terms limits liability that cannot be limited under English law. Subject to that, we are not liable for any loss arising from your use of, or reliance on, this website."]),
    ("Governing law", ["These terms are governed by the laws of England and Wales, and the courts of England and Wales have exclusive jurisdiction."]),
]
RISK = [
    ("Property investment involves risk", ["The value of property, and any income from it, can fall as well as rise. You may get back less than you invest. Past performance is not a reliable indicator of future results, and any projections or examples are not guaranteed."]),
    ("Liquidity", ["Property is not a liquid investment. It can take time to sell, and you may not be able to access your money when you want to, or at the price you expect."]),
    ("Borrowing", ["Where property is bought with borrowed money, changes in interest rates or in the value of the property can increase losses as well as gains."]),
    ("Development and refurbishment", ["Development and refurbishment projects carry additional risks, including cost overruns, delays, planning and building regulation issues, and changes in market conditions before the project is complete."]),
    ("International property", ["Investing in property outside the UK carries additional risks, including currency movements, different legal systems and ownership rules, tax treatment, and political or economic change. Local professional advice is essential."]),
    ("Joint ventures", ["Joint venture partnerships involve risk, including the risk of losing some or all of the capital contributed. The terms of each partnership are set out in a formal written agreement, and every partnership is subject to due diligence and applicable regulatory requirements."]),
    ("No advice", ["Nothing on this website is financial, investment, legal or tax advice, or an offer or invitation to invest. Information about opportunities is provided only on an individual basis and is subject to suitability and applicable regulation. Please take independent professional advice before making any investment decision."]),
]

def launch_blockers():
    out = []
    if not COMPANY_NO: out.append("Company number (legally required on the website)")
    if not EMAIL: out.append("Business email address (form delivery + privacy contact)")
    if not all(SOCIAL.values()): out.append("Social media links: " + ", ".join(k for k, v in SOCIAL.items() if not v))
    out.append("Confirm WhatsApp number (currently the company phone)")
    out.append("Review FAQ answers and legal pages (drafts)")
    if PREVIEW: out.append("PREVIEW=True (noindex) — switch off at launch")
    return out

if __name__ == "__main__":
    with open(os.path.join(ROOT, "index.html"), "w") as f:
        f.write(index())
    legal_page("privacy-policy.html", "Privacy Policy", "How Providence Living Group collects and uses your personal information.", PRIVACY)
    legal_page("terms.html", "Terms and Conditions", "Terms of use for the Providence Living Group website.", TERMS)
    legal_page("risk-disclosure.html", "Investment Risk Disclosure", "Important information about the risks of property investment.", RISK)
    print("built. launch blockers:")
    for b in launch_blockers(): print(" -", b)
