#!/usr/bin/env python3
"""Checks for the Providence Living Group page. Usage: python3 check.py http://127.0.0.1:PORT"""
import re, sys
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
fails, passes = [], []
def ok(cond, name, detail=""):
    (passes if cond else fails).append(name + (f" -> {detail}" if detail and not cond else ""))

# Every sentence/line of her brief that must appear word for word (apostrophes normalised).
BRIEF = [
 "Your Property.", "Your Ambitions.", "Our Expertise.",
 "Bespoke property solutions for property owners and investors.",
 "At Providence Living Group, we connect property owners with tailored solutions and investors with opportunities across international property markets.",
 "Sell Your Property", "Explore Investment Opportunities",
 "At Providence Living Group, we believe successful property transactions are built on trust, transparency and mutual benefit.",
 "Our approach is centred on understanding our clients' individual circumstances, identifying opportunities and developing bespoke strategies that align with their objectives.",
 "Whether you are looking to sell a property, exit the rental market, build an investment portfolio or explore international opportunities, we are here to help.",
 "Landlords looking to exit the property market.", "Retiring landlords.", "Owners struggling to sell their properties.",
 "Landlords facing increasing property expenses.", "Owners of vacant or tenanted properties.",
 "Owners of properties requiring refurbishment.", "Landlords looking to dispose of property portfolios.",
 "First-time and experienced property investors.",
 "Direct Property Acquisitions", "A straightforward alternative to the traditional selling process.",
 "Bespoke Property Solutions", "Tailored strategies designed around your individual circumstances and objectives.",
 "Landlord Exit Strategies", "Helping landlords transition out of property ownership.",
 "Portfolio Acquisitions", "Solutions for landlords looking to sell multiple properties.",
 "Local Knowledge.", "Global Opportunities.",
 "We help investors identify and explore property investment opportunities across international markets.",
 "United Kingdom", "United States", "Middle East", "Indian Ocean",
 "Whether you are looking for rental income, capital appreciation, property development opportunities or portfolio diversification, our approach focuses on identifying opportunities aligned with your investment objectives.",
 "Discover Global Opportunities", "Stronger Through Partnership",
 "We welcome opportunities to collaborate with investors through carefully structured joint venture partnerships.",
 "By combining capital, expertise, market knowledge and strategic resources, we aim to identify attractive property opportunities and maximise value.",
 "Residential property acquisitions", "Property refurbishments", "Property development", "Below-market-value opportunities",
 "Portfolio expansion", "International property investments",
 "Every partnership is structured around shared objectives, transparency and mutual benefit, subject to due diligence and applicable regulatory requirements.",
 "Partner With Us", "Personalised property solutions", "Strategic investment approach", "International market focus",
 "Confidential and discreet service", "Transparent communication", "Long-term partnerships", "Commitment to integrity and mutual benefit",
 "Initial Consultation", "We understand your circumstances, ambitions and objectives.",
 "Explore Opportunities", "We assess potential solutions and identify suitable opportunities.",
 "Develop a Strategy", "We establish a clear approach aligned with your objectives.",
 "Move Forward Together", "We work collaboratively towards the agreed outcome.",
 "Your next chapter starts with a conversation.",
 "Whether you are a property owner, landlord or investor, get in touch to discuss how we can work together.",
 "Book a Confidential Consultation",
 "Selling a property", "Landlord exit solutions", "UK property investment", "International property investment",
 "Joint venture partnerships", "General enquiries",
]
NAV = ["Home", "About Us", "Property Solutions", "International Investments", "Joint Ventures", "Contact Us"]
FORM_LABELS = ["Full name", "Email address", "Telephone number", "Country of residence", "Nature of enquiry", "Property location", "Additional information"]
# Claims I must not invent on her behalf.
DENY = [r"\b\d+\s*(days|weeks|hours)\b", r"(?<!not )(?<!no )\bguarantee", r"\bfree\b(?! from)", r"\byears of experience\b", r"\b\d+%\s*(return|yield|roi)",
        r"\bFCA[- ]regulated\b", r"\bauthorised and regulated\b", r"\bhundreds of\b", r"\btrusted by\b", r"\baward"]

def norm(t): return re.sub(r"\s+", " ", t.replace("’", "'").replace("‘", "'")).strip()

def lum(c):
    c = [x/255 for x in c]; c = [x/12.92 if x <= .03928 else ((x+.055)/1.055)**2.4 for x in c]
    return .2126*c[0] + .7152*c[1] + .0722*c[2]
def ratio(a, b):
    la, lb = lum(a), lum(b); return (max(la, lb)+.05)/(min(la, lb)+.05)
def parse(s):
    m = re.match(r"rgba?\(([^)]+)\)", s); v = [float(x) for x in m.group(1).replace('/', ',').split(',')]
    return v[:3], (v[3] if len(v) > 3 else 1.0)

with sync_playwright() as p:
    b = p.chromium.launch()
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    ext, errs = [], []
    pg.on("request", lambda r: ext.append(r.url) if not r.url.startswith(BASE) and not r.url.startswith("data:") else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BASE + "/index.html", wait_until="networkidle")
    for d in pg.query_selector_all("details"): d.evaluate("e=>e.open=true")
    txt = norm(pg.evaluate("document.body.innerText"))
    missing = [s for s in BRIEF if norm(s).lower() not in txt.lower()]
    ok(not missing, "brief copy present word for word", f"{len(missing)} missing: {missing[:3]}")
    navt = [norm(a.inner_text()) for a in pg.query_selector_all(".site-header .nav a:not(.btn)")]
    ok([t.lower() for t in navt] == [n.lower() for n in NAV], "nav labels and order match brief", str(navt))
    labels = norm(" | ".join(l.inner_text() for l in pg.query_selector_all("#enquiry-form label")))
    ok(all(norm(x).lower() in labels.lower() for x in FORM_LABELS), "all 7 form fields", labels)
    ok(pg.locator(".hero h1").count() == 1 and pg.locator("h1").count() == 1, "exactly one h1")
    html = pg.content()
    for bad in ("None", "TODO", "lorem", "undefined"):
        ok(not re.search(r"\b" + bad + r"\b", txt), f"no leftover '{bad}' in visible text")
    for bad in ("{EMAIL}", "{", "[Your", "__"):
        ok(bad not in txt, f"no leftover placeholder '{bad}' in visible text")
    hits = [d for d in DENY if re.search(d, txt, re.I)]
    ok(not hits, "no invented claims (timescales, guarantees, free, track record, regulation)", str(hits))
    ok(not ext, "no third-party requests (fonts/images self-hosted)", str(ext[:3]))
    ok(not errs, "no JS errors", str(errs[:2]))
    ok("noindex" in html, "preview is noindex")
    ok(pg.locator("a.wa[href^='https://wa.me/44']").count() == 1, "floating WhatsApp button links to wa.me")
    ok(pg.locator("a[href^='tel:+44']").count() >= 1, "telephone link present")
    ok("Registered office" in txt and "Providence Living Group Ltd" in txt, "footer company details")
    ok(txt.lower().count("book a confidential consultation") + txt.lower().count("book a consultation") >= 4, "consultation buttons throughout")
    ok(pg.locator(".risk-note").count() >= 2 and "Investment Risk Disclosure" in txt, "risk disclosures near JV and international + footer link")
    ok(pg.locator(".faq details").count() >= 6, "FAQ section")
    # anchors and links
    ids = set(pg.evaluate("[...document.querySelectorAll('[id]')].map(e=>e.id)"))
    dead = [h for h in pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))")
            if h.startswith(("#", "index.html#", "?")) and h.split("#")[-1] and h.split("#")[-1] not in ids]
    ok(not dead, "all in-page anchors resolve", str(dead[:5]))
    for f in ("privacy-policy.html", "terms.html", "risk-disclosure.html", "img/hero-canary-wharf.jpg", "img/region-uk.jpg",
              "img/region-us.jpg", "img/region-me.jpg", "img/region-io.jpg", "fonts/cormorant-garamond.woff2", "fonts/montserrat.woff2"):
        r = pg.request.get(BASE + "/" + f); ok(r.status == 200, f"{f} served", str(r.status))
    # fonts really used
    fam = pg.evaluate("[getComputedStyle(document.querySelector('h1')).fontFamily, getComputedStyle(document.body).fontFamily]")
    ok(fam[0].startswith("\"Cormorant Garamond\"") and fam[1].startswith("Montserrat"), "brand fonts applied", str(fam))
    loaded = pg.evaluate("document.fonts.check('16px Montserrat') && document.fonts.check('40px \"Cormorant Garamond\"')")
    ok(loaded, "brand fonts loaded")
    # contrast: every visible text node vs its real (composited) background
    lows = pg.evaluate(r"""()=>{
      function rgba(s){const m=s.match(/rgba?\(([^)]+)\)/);if(!m)return null;const v=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return [v[0],v[1],v[2],v.length>3?v[3]:1]}
      function bg(el){const stack=[];let e=el;while(e){const c=rgba(getComputedStyle(e).backgroundColor);if(c&&c[3]>0)stack.push(c);if(c&&c[3]>=1)break;e=e.parentElement}
        let col=[255,255,255];for(let i=stack.length-1;i>=0;i--){const c=stack[i];col=[0,1,2].map(k=>c[k]*c[3]+col[k]*(1-c[3]))}return col}
      function L(c){c=c.map(x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*c[0]+.7152*c[1]+.0722*c[2]}
      const out=[];const seen=new Set();
      document.querySelectorAll('body *').forEach(el=>{
        if(el.closest('.hero-media,.region,.wa,.skip'))return;
        const own=[...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());if(!own)return;
        const cs=getComputedStyle(el);if(cs.visibility==='hidden'||cs.display==='none'||el.offsetParent===null&&cs.position!=='fixed')return;
        const fg=rgba(cs.color);const b=bg(el);const f=[0,1,2].map(k=>fg[k]*fg[3]+b[k]*(1-fg[3]));
        const r=(Math.max(L(f),L(b))+.05)/(Math.min(L(f),L(b))+.05);const size=parseFloat(cs.fontSize);const bold=parseInt(cs.fontWeight)>=700;
        const need=(size>=24||(size>=18.66&&bold))?3:4.5;
        if(r<need){const k=el.tagName+'.'+el.className+' '+r.toFixed(2);if(!seen.has(k)){seen.add(k);out.push(k+' "'+el.textContent.trim().slice(0,30)+'"')}}
      });return out}""")
    ok(not lows, "all text meets WCAG AA contrast (composited)", "; ".join(lows[:5]))
    # form
    pg.locator("#contact").scroll_into_view_if_needed()
    pg.click("#enquiry-form button[type=submit]")
    ok(pg.locator("#form-note").is_visible() and "highlighted" in pg.inner_text("#form-note"), "empty form is refused with a message")
    ok(pg.locator("[aria-invalid=true]").count() >= 5, "invalid fields are marked")
    pg.fill("#f-name", "Test Person"); pg.fill("#f-email", "test@example.com"); pg.fill("#f-tel", "07000000000")
    pg.fill("#f-country", "United Kingdom"); pg.select_option("#f-enquiry", "general"); pg.click("#enquiry-form button[type=submit]")
    ok("preview" in pg.inner_text("#form-note").lower(), "completed form shows preview confirmation")
    # preselect from buttons
    pg.goto(BASE + "/index.html", wait_until="networkidle")
    pg.click("a.btn-dark[href='?enquiry=joint-venture#contact']"); pg.wait_for_timeout(400)
    ok(pg.input_value("#f-enquiry") == "joint-venture", "Partner With Us preselects Joint venture partnerships")
    pg.goto(BASE + "/index.html?enquiry=selling#contact", wait_until="networkidle")
    ok(pg.input_value("#f-enquiry") == "selling", "?enquiry=selling preselects on load")
    # widths
    over = []
    for w in (320, 375, 390, 414, 768, 1024, 1280, 1366, 1440, 1920):
        q = b.new_context(viewport={"width": w, "height": 800}).new_page(); q.goto(BASE + "/index.html", wait_until="domcontentloaded")
        sw = q.evaluate("document.documentElement.scrollWidth"); over += [(w, sw)] if sw > w else []; q.close()
    ok(not over, "no horizontal overflow 320-1920", str(over))
    # hero buttons above the fold on common laptops
    below = []
    for w, h in ((1280, 720), (1366, 768), (1440, 900), (1920, 1080)):
        q = b.new_context(viewport={"width": w, "height": h}).new_page(); q.goto(BASE + "/index.html", wait_until="networkidle")
        bb = [q.locator(s).bounding_box() for s in (".hero .btn-dark", ".hero .btn-line")]
        if max(x['y'] + x['height'] for x in bb) > h: below.append((w, h))
        q.close()
    ok(not below, "both hero buttons visible without scrolling on laptops", str(below))
    # JS off: everything readable, menu still works
    nj = b.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844}).new_page()
    nj.goto(BASE + "/index.html", wait_until="domcontentloaded")
    hidden = nj.evaluate("[...document.querySelectorAll('.reveal')].filter(e=>getComputedStyle(e).opacity<0.99).length")
    ok(hidden == 0, "JS off: no content hidden by reveal", str(hidden))
    nj.click("label.menu-btn"); ok(nj.locator(".nav").is_visible(), "JS off: mobile menu opens")
    # legal pages
    for f in ("privacy-policy.html", "terms.html", "risk-disclosure.html"):
        q = b.new_context().new_page(); q.goto(BASE + "/" + f, wait_until="domcontentloaded"); t = norm(q.inner_text("body"))
        ok("{EMAIL}" not in t and "None" not in t and len(t) > 1500, f"{f} complete, no placeholders")
        ok(not [d for d in DENY if re.search(d, t, re.I)], f"{f} no invented claims"); q.close()
    b.close()

for x in passes: print("PASS", x)
for x in fails: print("FAIL", x)
print(f"\n{len(passes)} passed, {len(fails)} failed")
sys.exit(1 if fails else 0)
