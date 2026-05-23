import re
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

BLOCKED_SIGNALS = [
    "Join LinkedIn", "Sign in to view", "authwall",
    "Log in", "Create an account",
    "Access denied", "403 Forbidden",
    "verify you are human", "captcha"
]

def extract_leads_from_url(url: str) -> dict:
    """
    Fetch a URL using Playwright (handles JS-rendered pages)
    and extract potential leads: emails, phones, names, descriptions
    """
    html = ""

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/122.0.0.0 Safari/537.36"
                )
            )
            page = context.new_page()

            # Block images/fonts to speed up loading
            page.route("**/*.{png,jpg,jpeg,gif,svg,woff,woff2,ttf}", 
                      lambda route: route.abort())

            page.goto(url, timeout=30000, wait_until="domcontentloaded")
            page.wait_for_timeout(3000)  # Wait for JS to render

            # Scroll to load lazy content
            page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            page.wait_for_timeout(2000)

            html = page.content()
            browser.close()

    except Exception as e:
        return {"raw_html": "", "leads": [], "error": f"Browser error: {str(e)}"}

    # ── Detect blocked/login-walled pages ──────────────
    if any(signal.lower() in html.lower() for signal in BLOCKED_SIGNALS):
        return {
            "raw_html": html[:3000],
            "leads": [],
            "error": "⚠️ Page is behind a login wall or blocked. Try a public page instead."
        }

    soup = BeautifulSoup(html, "html.parser")

    # ── Extract emails ──────────────────────────────────
    emails = list(set(re.findall(
        r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", html
    )))
    emails = [e for e in emails if not any(x in e.lower() for x in
              ["example", "test", "noreply", "support@", "info@github",
               "contact@w3", ".png", ".jpg", ".css", ".js", "sentry",
               "wixpress", "schema", "googleapis"])]

    # ── Extract phone numbers ───────────────────────────
    phones = list(set(re.findall(
        r"(?:\+?\d{1,3}[\s\-]?)?(?:\(?\d{2,4}\)?[\s\-]?)?\d{3,4}[\s\-]?\d{4}", html
    )))
    phones = [p.strip() for p in phones if len(p.strip()) >= 7][:10]

    # ── Extract names from headings ─────────────────────
    names = []
    for tag in soup.find_all(["h1", "h2", "h3", "h4"], limit=20):
        txt = tag.get_text(strip=True)
        if 3 < len(txt) < 80 and not any(c in txt for c in ["<", ">", "{", "}", "©", "®"]):
            names.append(txt)

    # ── Extract company name ────────────────────────────
    company_name = ""
    if soup.title:
        company_name = soup.title.string.strip() if soup.title.string else ""
    og_site = soup.find("meta", property="og:site_name")
    if og_site:
        company_name = og_site.get("content", company_name)

    # ── Extract description ─────────────────────────────
    meta_desc = ""
    meta = soup.find("meta", attrs={"name": "description"})
    if meta:
        meta_desc = meta.get("content", "")

    og_desc = soup.find("meta", property="og:description")
    if og_desc and not meta_desc:
        meta_desc = og_desc.get("content", "")

    paragraphs = []
    for p in soup.find_all("p", limit=10):
        txt = p.get_text(strip=True)
        if len(txt) > 40:
            paragraphs.append(txt[:200])

    description = meta_desc or (paragraphs[0] if paragraphs else "No description found")

    # ── Extract social links ────────────────────────────
    social_links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if any(s in href for s in ["linkedin.com", "twitter.com", 
                                    "facebook.com", "instagram.com",
                                    "x.com"]):
            social_links.append(href)
    social_links = list(set(social_links))[:5]

    # ── Extract contact page links ──────────────────────
    contact_links = []
    for a in soup.find_all("a", href=True):
        href = a["href"]
        text = a.get_text(strip=True).lower()
        if any(x in text for x in ["contact", "email us", "reach us", "get in touch"]):
            full_href = href if href.startswith("http") else url.rstrip("/") + "/" + href.lstrip("/")
            contact_links.append(full_href)
    contact_links = list(set(contact_links))[:3]

    # ── Build leads list ────────────────────────────────
    leads = []
    max_leads = max(len(emails), len(names[:5]), 1)

    for i in range(min(max_leads, 5)):
        leads.append({
            "name":          names[i] if i < len(names) else company_name or f"Contact {i+1}",
            "email":         emails[i] if i < len(emails) else "Not found",
            "phone":         phones[i] if i < len(phones) else "Not found",
            "description":   paragraphs[i] if i < len(paragraphs) else description,
            "social_links":  social_links,
            "contact_links": contact_links,
            "source_url":    url
        })

    # ── Fallback: at least one lead ─────────────────────
    if not leads:
        leads.append({
            "name":          company_name or url,
            "email":         "Not found",
            "phone":         "Not found",
            "description":   description,
            "social_links":  social_links,
            "contact_links": contact_links,
            "source_url":    url
        })

    return {
        "raw_html": html[:3000],
        "leads":    leads,
        "error":    None
    }