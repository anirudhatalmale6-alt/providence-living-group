#!/usr/bin/env python3
"""Checks for the Providence Property Investments site against the 1 Jan 2027 revision brief.
Usage: python3 check.py http://127.0.0.1:PORT"""
import re, sys
from playwright.sync_api import sync_playwright

BASE = sys.argv[1].rstrip('/')
fails, passes = [], []
def ok(cond, name, detail=""):
    (passes if cond else fails).append(name + (f" -> {detail}" if detail and not cond else ""))
def norm(t): return re.sub(r"\s+", " ", t.replace("’", "'").replace("‘", "'")).strip()

BRAND = "Providence Property Acquisitions"
POSITIONING = "London Based. Globally Focused."
TAGLINE = "Strategic Acquisitions. Mutual Solutions. Global Partnerships."
TRADING = "Providence Property Acquisitions is a trading name of Providence Living Group Ltd."
BRIEF = [
 "We Buy Properties.", "We Create Solutions.",
 "We are an independent property investment and acquisitions company working directly with landlords, property owners and estate agents to create mutually beneficial property transactions.",
 "Discuss Your Property", "Work With Us",
 "Property Investment Built on Trust and Mutual Benefit",
 "we believe successful property transactions begin with understanding the individual circumstances of every property owner.",
 "Our approach combines strategic property investment with bespoke solutions, transparency and commercial understanding. We aim to create outcomes that benefit all parties involved.",
 "Properties We Consider", "Residential properties", "Buy-to-let properties", "Vacant and tenanted properties",
 "Properties requiring refurbishment", "Property portfolios", "Properties experiencing prolonged marketing periods",
 "Your Trusted Property Acquisition Partner",
 "We work collaboratively with estate agents to identify suitable property acquisition opportunities and develop practical solutions for vendors.",
 "We welcome opportunities involving:", "Fallen-through transactions", "Motivated vendors", "Landlord portfolio disposals",
 "Our objective is to facilitate mutually beneficial transactions and establish long-term professional relationships with estate agents.",
 "Present a Property Opportunity",
 "Global Vision. Strategic Partnerships. Shared Ambitions.",
 "Our investment strategy extends beyond the UK, with a focus on property acquisition and development opportunities across international markets.",
 "United Kingdom", "United States", "Middle East", "Indian Ocean",
 "As we expand our international property portfolio, we welcome joint venture partnerships with like-minded investors who share our vision for long-term growth and value creation.",
 "Stronger Through Strategic Partnerships",
 "By combining capital, expertise and market knowledge, we aim to pursue commercially viable property investments and develop mutually beneficial partnerships.",
 "We welcome private discussions with prospective partners interested in expanding their property portfolios alongside our company.",
 "All potential partnerships are subject to due diligence, formal agreements and applicable regulatory requirements.",
 "Discuss a Partnership",
 "Initial Conversation", "Understand your circumstances.", "Property Assessment", "Review the property and its commercial suitability.",
 "Proposed Solution", "Discuss a mutually beneficial approach.", "Agreement", "Progress the transaction subject to due diligence and agreement.",
 TAGLINE, TRADING, POSITIONING,
]
NAV = ["Home", "About Us", "Property Acquisitions", "Estate Agent Partnerships", "International Investments", "Contact"]
FIELDS = {
  "owner": ["Name", "Telephone", "Email", "Property postcode", "Property type", "Occupancy status", "Asking price", "Additional information"],
  "agent": ["Agent name", "Agency name", "Email", "Telephone", "Property address", "Asking price", "Property details", "Property listing link"],
  "partner": ["Name", "Email", "Telephone", "Country of residence", "Preferred investment region", "Area of partnership interest", "Additional information"],
}
DENY = [r"\bsourc(e|es|ed|ing)\b", r"intermediar", r"\bbroker", r"\bdeal[- ]?sourc", r"\bestate agency\b", r"\bcash[- ]?buy", r"\bdiscount",
        r"below[- ]market", r"\bquick sale\b", r"\bwe buy any\b", r"(?<!not )(?<!no )\bguarantee", r"\b\d+\s*(days|weeks|hours)\b",
        r"\bfree\b(?! from)", r"\b\d+%\s*(return|yield|roi)", r"\bFCA[- ]regulated\b", r"\bauthorised and regulated\b",
        r"connect (property owners|investors) with", r"help investors identify"]

def rgb(s):
    m = re.match(r"rgba?\(([^)]+)\)", s); v = [float(x) for x in re.split(r"[ ,/]+", m.group(1).strip()) if x]; return v
def hexs(h): return [int(h[i:i+2], 16) for i in (1, 3, 5)]
def close(a, b, tol=3): return all(abs(x - y) <= tol for x, y in zip(a[:3], b))

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_context(viewport={"width": 1440, "height": 900}).new_page()
    ext, errs = [], []
    pg.on("request", lambda r: ext.append(r.url) if not r.url.startswith(BASE) and not r.url.startswith("data:") else None)
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(BASE + "/index.html", wait_until="networkidle")
    for d in pg.query_selector_all("details"): d.evaluate("e=>e.open=true")
    txt = norm(pg.evaluate("document.body.innerText"))
    low = txt.lower()
    missing = [s for s in BRIEF if norm(s).lower() not in low]
    ok(not missing, "revision copy present word for word", f"{len(missing)} missing: {missing[:3]}")
    ok(BRAND in pg.title(), "page title uses the new brand", pg.title())
    # tagline directly beneath the brand name in the hero, above the headline
    order = pg.evaluate("""()=>{const h=document.querySelector('.hero-copy');const k=[...h.children].map(e=>e.className||e.tagName);return k}""")
    ok(order[:4] == ["positioning", "H1", "lede", "tagline"], "hero order: positioning, headline, intro text, tagline", str(order[:4]))
    pos = pg.evaluate("parseFloat(getComputedStyle(document.querySelector('.hero .positioning')).fontSize)")
    ok(pos >= 24 and POSITIONING in norm(pg.inner_text(".hero .positioning")), f"positioning line prominent above headline ({pos:.0f}px)")
    pg.locator(".site-footer .brand-stacked img").scroll_into_view_if_needed(); pg.wait_for_timeout(600)
    lg = pg.evaluate("[...document.querySelectorAll('.site-header .brand img, .site-footer .brand-stacked img')].map(i=>[i.alt,i.naturalWidth>0,i.closest('header')?'h':'f'])")
    ok(len(lg) == 2 and all(a == BRAND and ok_ for a, ok_, _ in lg) and {x[2] for x in lg} == {"h", "f"}, "PPA logo image in header and footer (loaded, alt text)", str(lg))
    tg = pg.evaluate("(()=>{const s=getComputedStyle(document.querySelector('.hero .tagline'));return [s.fontFamily,parseFloat(s.fontSize),parseFloat(s.letterSpacing),s.color,s.textTransform]})()")
    ok(tg[0].startswith("Montserrat") and tg[1] <= 15 and tg[2] > 0 and close(rgb(tg[3]), hexs("#161616")) and tg[4] == "none",
       "hero tagline: small Montserrat, letter-spaced, black, not capitalised", str(tg))
    ok(pg.locator(".site-footer .tagline").count() == 1 and TAGLINE in norm(pg.inner_text(".site-footer")), "tagline beneath the footer logo")
    ok(TRADING in pg.inner_text(".site-footer"), "trading-name statement in the footer")
    navt = [norm(a.inner_text()) for a in pg.query_selector_all(".site-header .nav a")]
    ok(navt == NAV, "navigation labels and order", str(navt))
    cta = pg.locator(".site-header .head-cta")
    cs = cta.evaluate("e=>{const s=getComputedStyle(e);return [s.backgroundColor,s.color,e.textContent.trim()]}")
    ok(close(rgb(cs[0]), hexs("#A8B5A2")) and close(rgb(cs[1]), hexs("#161616")) and cs[2] == "Discuss Your Property",
       "header has sage 'Discuss Your Property' button with black lettering", str(cs))
    sage_btns = pg.evaluate("[...document.querySelectorAll('.btn-sage')].map(e=>getComputedStyle(e).color)")
    ok(sage_btns and all(close(rgb(c), hexs("#161616")) for c in sage_btns), "black lettering on every sage button", str(sage_btns))
    hdr = pg.evaluate("(()=>{const s=getComputedStyle(document.querySelector('.site-header'));return [s.position,s.backgroundColor]})()")
    ok(hdr[0] == "sticky" and close(rgb(hdr[1]), hexs("#F8F1E4")), "cream sticky header", str(hdr))
    whites = pg.evaluate("[...document.querySelectorAll('body, body *')].filter(e=>/^rgba?\\(255, 255, 255(, 1)?\\)$/.test(getComputedStyle(e).backgroundColor)).map(e=>e.tagName+'.'+e.className).slice(0,5)")
    ok(not whites, "no pure white (#FFFFFF) backgrounds anywhere", str(whites))
    ok(close(rgb(pg.evaluate("getComputedStyle(document.body).backgroundColor")), hexs("#F8F1E4")), "page background is warm ivory cream")
    # palette + section backgrounds
    bgs = pg.evaluate("""()=>Object.fromEntries(['about','acquisitions','agents','international','partnerships','contact'].map(i=>[i,getComputedStyle(document.getElementById(i)).backgroundColor]))""")
    want = {"about": "#F8F1E4", "acquisitions": "#A8B5A2", "agents": "#F8F1E4", "international": "#A8B5A2", "partnerships": "#F8F1E4", "how-it-works": "#A8B5A2", "faq": "#F8F1E4", "contact": "#F8F1E4"}
    bgs.update(pg.evaluate("""()=>Object.fromEntries(['how-it-works','faq'].map(i=>[i,getComputedStyle(document.getElementById(i)).backgroundColor]))"""))
    wrong = {k: v for k, v in want.items() if not close(rgb(bgs[k]), hexs(v))}
    ok(not wrong, "sections alternate cream and sage", str(wrong))
    ok(close(rgb(pg.evaluate("getComputedStyle(document.querySelector('.hero-copy')).backgroundColor")), hexs("#A8B5A2"))
       or close(rgb(pg.evaluate("getComputedStyle(document.querySelector('.hero')).backgroundColor")), hexs("#A8B5A2")), "hero text side is sage")
    ok(close(rgb(pg.evaluate("getComputedStyle(document.querySelector('.site-footer')).backgroundColor")), hexs("#A8B5A2"))
       and close(rgb(pg.evaluate("getComputedStyle(document.querySelector('.site-footer')).color")), hexs("#161616")), "footer sage with black lettering")
    share = pg.evaluate("""()=>{const sage=[[168,181,162],[135,151,128]];let s=0,t=0;
      const blocks=[...document.querySelectorAll('.hero-copy,.hero-media,main>section.sec,.site-footer')];
      for(const e of blocks){const r=e.getBoundingClientRect();const a=r.width*r.height;t+=a;let el=e,c;while(el){c=getComputedStyle(el).backgroundColor;if(!/rgba\\(0, 0, 0, 0\\)|transparent/.test(c))break;el=el.parentElement}
        const v=c.match(/\\d+/g).map(Number);if(sage.some(x=>x.every((k,i)=>Math.abs(k-v[i])<4)))s+=a}return s/t}""")
    ok(0.40 <= share <= 0.65, f"balanced cream/sage backgrounds ({share:.0%} sage)", f"{share:.0%}")
    # typography
    ty = pg.evaluate("""()=>{const f=e=>parseFloat(getComputedStyle(document.querySelector(e)).fontSize);
      return {h1:f('.hero h1'),h2:[...document.querySelectorAll('main section.sec h2')].map(e=>parseFloat(getComputedStyle(e).fontSize)),body:f('#about p:not(.kicker)'),
      bodyfam:getComputedStyle(document.body).fontFamily,hfam:getComputedStyle(document.querySelector('h1')).fontFamily}}""")
    ok(60 <= ty["h1"] <= 68, f"desktop hero heading 60-68px ({ty['h1']:.0f})")
    ok(all(38 <= x <= 46 for x in ty["h2"]), "section headings 38-46px", str([round(x) for x in ty["h2"]]))
    ok(16 <= ty["body"] <= 18, f"body text 16-18px ({ty['body']:.0f})")
    ok(ty["hfam"].startswith('"Cormorant Garamond"') and ty["bodyfam"].startswith("Montserrat"), "fonts: Cormorant Garamond + Montserrat")
    upper = pg.evaluate("[...document.querySelectorAll('body *')].filter(e=>getComputedStyle(e).textTransform==='uppercase'&&e.textContent.trim()).length")
    ok(upper == 0, "no forced capitalisation anywhere", str(upper))
    heavy = pg.evaluate("[...document.querySelectorAll('h1,h2,h3,p,li,a,label,summary,figcaption')].filter(e=>parseInt(getComputedStyle(e).fontWeight)>=700).length")
    ok(heavy == 0, "no heavy bold lettering", str(heavy))
    small = pg.evaluate("[...document.querySelectorAll('main p:not(.tagline):not(.risk-note), main li')].filter(e=>e.offsetParent&&parseFloat(getComputedStyle(e).fontSize)<16).map(e=>e.textContent.trim().slice(0,30))")
    ok(not small, "no body text smaller than 16px (tagline and risk notes excepted)", str(small[:4]))
    # hero geometry
    hg = pg.evaluate("""()=>{const h=document.querySelector('.hero').getBoundingClientRect(),c=document.querySelector('.hero-copy').getBoundingClientRect(),m=document.querySelector('.hero-media').getBoundingClientRect();return [h.width,h.height,c.width,m.width]}""")
    ok(abs(hg[2] / hg[0] - .55) < .02 and abs(hg[3] / hg[0] - .45) < .02, f"hero split 55/45 ({hg[2]/hg[0]:.0%}/{hg[3]/hg[0]:.0%})")
    ok(.75 <= hg[1] / 900 <= .85, f"desktop hero height 75-85% of viewport ({hg[1]/900:.0%})")
    # numbering only in the process
    nums = pg.evaluate("[...document.querySelectorAll('.num,.no,ol')].map(e=>e.closest('#how-it-works')?'ok':'bad')")
    ok(nums and all(n == "ok" for n in nums), "numbering only in How It Works")
    ok(pg.locator(".reveal").count() == 0, "no fade-in animations")
    # images
    imgs = pg.evaluate("[...document.querySelectorAll('main img')].map(i=>({alt:i.alt,lazy:i.loading,webp:!!(i.parentElement.tagName==='PICTURE'&&i.parentElement.querySelector('source[type=\"image/webp\"]')),hero:!!i.closest('.hero'),w:i.naturalWidth,h:i.naturalHeight,src:i.currentSrc.split('/').pop()}))")
    ok(all(i["alt"].strip() and len(i["alt"]) > 15 for i in imgs), "descriptive alt text on every image")
    ok(all(i["webp"] for i in imgs), "WebP source for every image")
    ok(all(i["lazy"] == "lazy" for i in imgs if not i["hero"]) and all(i["lazy"] != "lazy" for i in imgs if i["hero"]), "lazy-loading below the hero only")
    props = pg.evaluate("[...document.querySelectorAll('.prop img')].map(i=>[Math.round(i.getBoundingClientRect().width),Math.round(i.getBoundingClientRect().height)])")
    ok(len(props) == 6 and len(set(map(tuple, props))) == 1, "six property photos with equal dimensions", str(props))
    cols = pg.evaluate("getComputedStyle(document.querySelector('.prop-grid')).gridTemplateColumns.split(' ').length")
    ok(cols == 3, "three-column property grid on desktop", str(cols))
    regs = pg.evaluate("[...document.querySelectorAll('.region img')].map(i=>[Math.round(i.getBoundingClientRect().width),Math.round(i.getBoundingClientRect().height)])")
    ok(len(regs) == 4 and len(set(map(tuple, regs))) == 1, "four equal international panels", str(regs))
    ok("Mauritius" in txt and "Dubai" in txt and "New York" in txt and "London" in txt, "panels name London, New York, Dubai, Mauritius")
    # language
    hits = [d for d in DENY if re.search(d, txt, re.I)]
    ok(not hits, "no estate-agency / sourcing / brokerage / intermediary / cash-buyer language, no invented claims", str(hits))
    ok(not ext, "no third-party requests on load", str(ext[:3]))
    ok(not errs, "no JS errors", str(errs[:2]))
    html = pg.content()
    for bad in ("None", "TODO", "lorem", "undefined"):
        ok(not re.search(r"\b" + bad + r"\b", txt), f"no leftover '{bad}'")
    for bad in ("{", "[Your", "__"):
        ok(bad not in txt, f"no leftover placeholder '{bad}'")
    ok('href="#"' not in html, "no dead '#' links (social icons removed until profiles exist)")
    ok(pg.locator("a.wa[href^='https://wa.me/44']").count() == 1 and pg.locator("a[href^='tel:+44']").count() >= 2, "WhatsApp and telephone links")
    ids = set(pg.evaluate("[...document.querySelectorAll('[id]')].map(e=>e.id)"))
    dead = [h for h in pg.evaluate("[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'))")
            if ("#" in h and not h.startswith("http")) and h.split("#")[-1] and h.split("#")[-1] not in ids]
    ok(not dead, "all in-page anchors resolve", str(dead[:5]))
    # SEO + files
    meta = pg.evaluate("[document.querySelector('meta[name=description]')?.content||'',document.querySelector('meta[property=\"og:image\"]')?.content||'',document.querySelector('link[rel=icon]')?.href||'',document.querySelector('link[rel=canonical]')?.href||'']")
    ok("providencepropertyacquisitions.com" in meta[3], "canonical points at the .com domain", meta[3])
    ok(len(meta[0]) > 80 and meta[1].startswith("https://") and meta[2] and meta[3], "meta description, absolute og:image, favicon, canonical")
    for f in ("privacy-policy.html", "terms.html", "risk-disclosure.html", "thank-you.html", "sitemap.xml", "robots.txt",
              "apple-touch-icon.png", "img/logo/favicon-32.png", "img/logo/ppa-horizontal.png", "img/logo/ppa-stacked.png", "img/og-image.jpg", "img/hero-canary-wharf.webp", "fonts/montserrat.woff2"):
        r = pg.request.get(BASE + "/" + f); ok(r.status == 200, f"{f} served", str(r.status))
    # contrast (composited)
    lows = pg.evaluate(r"""()=>{
      function rgba(s){const m=s.match(/rgba?\(([^)]+)\)/);if(!m)return null;const v=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);return [v[0],v[1],v[2],v.length>3?v[3]:1]}
      function bg(el){const st=[];let e=el;while(e){const c=rgba(getComputedStyle(e).backgroundColor);if(c&&c[3]>0)st.push(c);if(c&&c[3]>=1)break;e=e.parentElement}
        let col=[255,255,255];for(let i=st.length-1;i>=0;i--){const c=st[i];col=[0,1,2].map(k=>c[k]*c[3]+col[k]*(1-c[3]))}return col}
      function L(c){c=c.map(x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*c[0]+.7152*c[1]+.0722*c[2]}
      const out=[];const seen=new Set();
      document.querySelectorAll('body *').forEach(el=>{
        if(el.closest('.hero-media,.wa,.skip,.hp'))return;
        if(![...el.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))return;
        const cs=getComputedStyle(el);if(cs.display==='none'||!el.getClientRects().length)return;
        const fg=rgba(cs.color),b=bg(el),f=[0,1,2].map(k=>fg[k]*fg[3]+b[k]*(1-fg[3]));
        const r=(Math.max(L(f),L(b))+.05)/(Math.min(L(f),L(b))+.05),size=parseFloat(cs.fontSize),need=size>=24?3:4.5;
        if(r<need){const k=el.tagName+'.'+el.className+' '+r.toFixed(2);if(!seen.has(k)){seen.add(k);out.push(k)}}});return out}""")
    ok(not lows, "all text meets WCAG AA contrast", "; ".join(lows[:5]))
    # padding + width
    pad = pg.evaluate("[...document.querySelectorAll('main>section.sec')].map(s=>parseFloat(getComputedStyle(s).paddingTop))")
    ok(all(72 <= x <= 96 for x in pad), "desktop section padding 72-96px", str(pad))
    wmax = pg.evaluate("Math.max(...[...document.querySelectorAll('main .wrap')].map(w=>w.clientWidth-parseFloat(getComputedStyle(w).paddingLeft)-parseFloat(getComputedStyle(w).paddingRight)))")
    ok(wmax <= 1200.5, f"max content width 1200px ({wmax:.0f})")

    # ---- form
    def active_labels():
        return pg.evaluate("[...document.querySelectorAll('.group')].filter(g=>getComputedStyle(g).display!=='none').flatMap(g=>[...g.querySelectorAll('label')].map(l=>l.textContent.replace('(optional)','').trim()))")
    for cat, want in FIELDS.items():
        pg.click(f"label[for=cat-{cat}]")
        got = active_labels()
        miss = [w for w in want if not any(g.lower().startswith(w.lower()) for g in got)]
        ok(not miss and len(got) == len(want), f"{cat}: exactly the specified fields visible", f"missing {miss}, got {got}")
        dis = pg.evaluate(f"[...document.querySelectorAll('.group:not([data-cat={cat}]) input,.group:not([data-cat={cat}]) select,.group:not([data-cat={cat}]) textarea')].every(f=>f.disabled)")
        ok(dis, f"{cat}: other categories' fields disabled (not submitted, not validated)")
    ok(pg.locator("input[name=botcheck]").count() == 1 and not pg.locator("input[name=botcheck]").is_visible(), "hidden spam honeypot")
    ok(pg.locator("input[name='Privacy consent'][required]").count() == 1, "privacy consent required")
    pg.click("label[for=cat-owner]"); pg.click("#enquiry-form button[type=submit]")
    ok(pg.locator("#form-note.err").is_visible() and pg.locator("[aria-invalid=true]").count() >= 6, "empty form refused with highlighted fields")
    pg.fill("#o-name", "Test Person"); pg.fill("#o-tel", "07000000000"); pg.fill("#o-email", "test@example.com"); pg.fill("#o-postcode", "E14 9PF")
    pg.select_option("#o-type", index=1); pg.select_option("#o-occ", index=1); pg.click("#enquiry-form button[type=submit]")
    ok("consent" in pg.inner_text("#form-note").lower(), "consent enforced")
    pg.check("input[name='Privacy consent']"); pg.wait_for_timeout(3100)
    live = pg.get_attribute("#enquiry-form", "data-live") == "1"
    if not live:
        pg.click("#enquiry-form button[type=submit]"); note = pg.inner_text("#form-note").lower()
        ok("preview" in note and "sent" not in note.split("preview")[0], "preview mode is honest (no fake 'sent' message)", note)
    else:
        import json as _json
        sent = []
        def fake(route, resp):
            sent.append(_json.loads(route.request.post_data or "{}"))
            route.fulfill(status=200 if resp else 400, content_type="application/json", body=_json.dumps({"success": resp, "message": "mock"}))
        pg.route("https://api.web3forms.com/**", lambda r: fake(r, False))
        pg.click("#enquiry-form button[type=submit]"); pg.wait_for_timeout(800)
        note = pg.inner_text("#form-note").lower()
        ok("could not be sent" in note and "has been sent" not in note, "failed delivery shows an error, never a fake success", note)
        pg.unroute("https://api.web3forms.com/**"); pg.route("https://api.web3forms.com/**", lambda r: fake(r, True))
        pg.click("#enquiry-form button[type=submit]"); pg.wait_for_timeout(800)
        note = pg.inner_text("#form-note").lower()
        ok("has been sent" in note, "confirmed delivery shows the success message", note)
        d = sent[-1] if sent else {}
        ok(d.get("access_key", "").count("-") == 4 and d.get("subject", "").endswith("Property owner") and d.get("email") == "test@example.com",
           "payload: access key, category subject, reply-to email", str({k: d.get(k) for k in ("subject", "email")}))
        ok("botcheck" not in d and "redirect" not in d and "Agency name" not in d and "Country of residence" not in d and d.get("Property postcode") == "E14 9PF",
           "payload carries only the chosen category's fields (no honeypot, no redirect)", str(sorted(d)))
        ok(pg.input_value("#o-name") == "", "form clears after a confirmed send")
        pg.unroute("https://api.web3forms.com/**")
        # network/CORS failure -> falls back to a normal POST navigation to the form service
        nav = []
        def blocked(route):
            r = route.request
            if r.resource_type == "document":
                nav.append((r.method, r.post_data or ""))
                route.fulfill(status=200, content_type="text/html", body="<html><body>received</body></html>")
            else:
                route.abort("failed")
        pg.route("https://api.web3forms.com/**", blocked)
        pg.fill("#o-name", "Test Person"); pg.fill("#o-tel", "07000000000"); pg.fill("#o-email", "test@example.com"); pg.fill("#o-postcode", "E14 9PF")
        pg.select_option("#o-type", index=1); pg.select_option("#o-occ", index=1); pg.check("input[name='Privacy consent']")
        pg.click("#enquiry-form button[type=submit]"); pg.wait_for_timeout(2000)
        body = nav[-1][1] if nav else ""
        ok(bool(nav) and nav[-1][0] == "POST" and "access_key=" in body and "redirect=" in body and "botcheck" not in body
           and "Agency+name" not in body and "email=test%40example.com" in body and "Property+owner" in body,
           "blocked background send falls back to a normal form POST (right fields, reply-to, thank-you redirect)", body[:160])
        pg.unroute("https://api.web3forms.com/**")
    # preselect from every button
    for sel, cat in ((".site-header .head-cta", "owner"), (".hero .btn-dark", "owner"), (".hero .btn-line", "agent"),
                     ("#acquisitions .btn", "owner"), ("#agents .btn", "agent"), ("#partnerships .btn", "partner")):
        pg.goto(BASE + "/index.html", wait_until="networkidle"); pg.click(sel); pg.wait_for_timeout(300)
        ok(pg.evaluate(f"document.getElementById('cat-{cat}').checked"), f"'{pg.locator(sel).first.inner_text().strip()}' selects {cat}")
    pg.goto(BASE + "/index.html?enquiry=partner#contact", wait_until="networkidle")
    ok(pg.evaluate("document.getElementById('cat-partner').checked"), "?enquiry=partner preselects on load")

    # ---- responsive
    over = []
    for w in (320, 360, 390, 414, 600, 768, 900, 1023, 1024, 1100, 1279, 1280, 1366, 1440, 1920):
        q = b.new_context(viewport={"width": w, "height": 800}).new_page(); q.goto(BASE + "/index.html", wait_until="domcontentloaded")
        sw = q.evaluate("document.documentElement.scrollWidth"); over += [(w, sw)] if sw > w else []; q.close()
    ok(not over, "no horizontal overflow 320-1920", str(over))
    m = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True).new_page()
    m.goto(BASE + "/index.html", wait_until="networkidle")
    mh = m.evaluate("parseFloat(getComputedStyle(document.querySelector('.hero h1')).fontSize)")
    ok(36 <= mh <= 42, f"mobile hero heading 36-42px ({mh:.0f})")
    order = m.evaluate("document.querySelector('.hero-copy').getBoundingClientRect().top < document.querySelector('.hero-media').getBoundingClientRect().top")
    ok(order, "mobile: hero text stacked above image")
    mpad = m.evaluate("[...document.querySelectorAll('main>section.sec')].map(s=>parseFloat(getComputedStyle(s).paddingTop))")
    ok(all(32 <= x <= 48 for x in mpad), "mobile section padding 32-48px", str(set(mpad)))
    ok(m.is_visible(".menu-btn") and not m.is_visible(".nav"), "mobile: hamburger shown, menu collapsed")
    m.focus(".menu-btn"); m.keyboard.press("Enter"); m.wait_for_timeout(200)
    ok(m.is_visible(".nav"), "hamburger opens with the keyboard")
    ok(m.evaluate("getComputedStyle(document.querySelector('.steps')).gridTemplateColumns.split(' ').length") == 1, "How It Works vertical on mobile")
    t = b.new_context(viewport={"width": 1440, "height": 900}).new_page(); t.goto(BASE + "/index.html", wait_until="networkidle")
    ok(t.evaluate("getComputedStyle(document.querySelector('.steps')).gridTemplateColumns.split(' ').length") == 4, "How It Works horizontal on desktop")
    # phrase-per-line alignment (client request 1 Jan: "London based / Globally focused")
    for w in (390, 1440):
        q = b.new_context(viewport={"width": w, "height": 900}).new_page(); q.goto(BASE + "/index.html", wait_until="networkidle")
        res = q.evaluate("""()=>['.hero .positioning','.hero .tagline','.foot-brand .tagline','#international h2'].map(sel=>{
            const el=document.querySelector(sel); const ls=[...el.querySelectorAll('.ln')];
            const r=ls.map(l=>{const rr=l.getClientRects();return {n:rr.length,top:Math.round(rr[0].top),left:Math.round(rr[0].left)}});
            return [sel, ls.length, r.every(x=>x.n===1), new Set(r.map(x=>x.top)).size===ls.length, new Set(r.map(x=>x.left)).size===1]})""")
        bad = [r for r in res if not (r[1] >= 2 and r[2] and r[3] and r[4])]
        ok(not bad, f"{w}px: each phrase on its own single line, left edges aligned", str(bad))
        q.close()
    # JS off
    nj = b.new_context(java_script_enabled=False, viewport={"width": 1280, "height": 800}).new_page()
    nj.goto(BASE + "/index.html", wait_until="domcontentloaded")
    nj.click("label[for=cat-agent]")
    ok(nj.locator("#a-agency").is_visible() and not nj.locator("#o-postcode").is_visible(), "JS off: category switching still works (CSS)")
    # legal pages
    for f in ("privacy-policy.html", "terms.html", "risk-disclosure.html"):
        q = b.new_context().new_page(); q.goto(BASE + "/" + f, wait_until="domcontentloaded"); tt = norm(q.inner_text("body"))
        ok(BRAND in tt and TRADING in tt and "{" not in tt and "None" not in tt and len(tt) > 1500, f"{f}: new brand, trading statement, no placeholders")
        ok(not [d for d in DENY if re.search(d, tt, re.I)], f"{f}: no banned language"); q.close()
    b.close()

for x in passes: print("PASS", x)
for x in fails: print("FAIL", x)
print(f"\n{len(passes)} passed, {len(fails)} failed")
sys.exit(1 if fails else 0)
