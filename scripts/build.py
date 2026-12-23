import html
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CSS_SRC_DIR = ROOT / "src" / "css"


def load_json(name: str):
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def build_css() -> None:
    css_order = ["tokens.css", "base.css", "components.css", "home.css", "pages.css"]
    parts = ["/* Auto-generated from src/css/*.css by scripts/build.py */"]
    for filename in css_order:
        path = CSS_SRC_DIR / filename
        if path.exists():
            parts.append(f"\n/* === {filename} === */\n" + path.read_text(encoding="utf-8"))
    (ROOT / "styles.css").write_text("\n".join(parts), encoding="utf-8")


def normalize_pk_whatsapp(phone: str) -> str:
    digits = re.sub(r"\D", "", phone or "")
    if digits.startswith("0"):
        digits = "92" + digits[1:]
    return f"https://wa.me/{digits}" if digits else ""


def render_header(site: dict, services: list) -> str:
    company = site["company"]
    dropdown_items = "\n".join(
        f'''            <a class="dropdown-item" href="/services/{esc(s["slug"])}/">
              <span class="dropdown-icon" aria-hidden="true">{esc(s["icon"])}</span>
              <span>
                <strong>{esc(s["name"])}</strong>
                <small>{esc(s["navDesc"])}</small>
              </span>
            </a>'''
        for s in services
    )

    nav_links = []
    for item in site["nav"]:
        if item.get("hasDropdown"):
            nav_links.append(
                f'''      <div class="nav-dropdown">
        <button class="nav-dropdown-trigger" type="button" aria-expanded="false" aria-haspopup="true" aria-controls="servicesDropdownMenu">
          {esc(item["label"])} <span class="nav-chevron" aria-hidden="true">▾</span>
        </button>
        <div class="nav-dropdown-panel" id="servicesDropdownMenu" role="region" aria-label="Services">
          <div class="dropdown-grid">
{dropdown_items}
          </div>
          <div class="dropdown-footer">
            <a class="text-link" href="/services/">View all {len(services)} services <span>→</span></a>
            <a class="text-link" href="/quote/">Get a custom quote <span>↗</span></a>
          </div>
        </div>
      </div>'''
            )
        else:
            nav_links.append(f'      <a class="nav-link" href="{esc(item["href"])}">{esc(item["label"])}</a>')

    nav_html = "\n".join(nav_links)

    return f'''  <div class="scroll-progress" id="scrollProgress" aria-hidden="true"></div>
  <a class="skip-link" href="#main-content">Skip to main content</a>
  <div class="announcement">
    <span class="pulse" aria-hidden="true"></span>
    <span>{esc(site["announcement"])}</span>
  </div>
  <header class="site-header" id="top">
    <a class="brand" href="/" aria-label="{esc(company["name"])} home">
      <span class="brand-mark" aria-hidden="true">e</span>
      <span>eluxo<span class="brand-dot">.</span></span>
    </a>
    <button class="menu-toggle" type="button" aria-label="Open navigation menu" aria-expanded="false" aria-controls="mainNav">
      <span></span><span></span>
    </button>
    <nav class="nav" id="mainNav" aria-label="Main navigation">
{nav_html}
      <a class="nav-cta" href="/quote/">Get a quote <span aria-hidden="true">↗</span></a>
    </nav>
  </header>'''


def render_breadcrumbs(crumbs: list) -> str:
    if not crumbs:
        return ""
    items = []
    for idx, (label, href) in enumerate(crumbs):
        is_last = idx == len(crumbs) - 1
        if is_last or not href:
            items.append(f'<li aria-current="page">{esc(label)}</li>')
        else:
            items.append(f'<li><a href="{esc(href)}">{esc(label)}</a></li>')
        if not is_last:
            items.append('<li class="crumb-sep" aria-hidden="true">/</li>')
    return f'''  <nav class="breadcrumbs-bar" aria-label="Breadcrumb">
    <div class="section-wrap">
      <ol class="breadcrumbs">
        {"".join(items)}
      </ol>
    </div>
  </nav>'''


def render_footer(site: dict, services: list) -> str:
    company = site["company"]
    service_links = "\n".join(
        f'          <li><a href="/services/{esc(s["slug"])}/">{esc(s["name"])}</a></li>'
        for s in services
    )
    company_links = "\n".join(
        f'          <li><a href="{esc(c["href"])}">{esc(c["label"])}</a></li>'
        for c in site["footerColumns"]["company"]
    )
    legal_links = "\n".join(
        f'        <a href="{esc(l["href"])}">{esc(l["label"])}</a>'
        for l in site["footerColumns"]["legal"]
    )
    social_items = [
        f'<a class="social-pill" href="{esc(soc["url"])}" target="_blank" rel="noopener noreferrer">{esc(soc["label"])} ↗</a>'
        for soc in site.get("social", [])
        if soc.get("url")
    ]
    social_block = (
        f'<div class="footer-socials" aria-label="Social links">{" ".join(social_items)}</div>'
        if social_items
        else ""
    )

    return f'''  <footer class="footer">
    <div class="section-wrap footer-grid">
      <div>
        <a class="brand footer-brand" href="/">
          <span class="brand-mark" aria-hidden="true">e</span>
          <span>eluxo<span class="brand-dot">.</span></span>
        </a>
        <p class="footer-about">{esc(company["shortDescription"])}</p>
        <ul class="footer-contact-list">
          <li>Email: <a href="mailto:{esc(company["email"])}">{esc(company["email"])}</a></li>
          <li>Phone / WhatsApp: <a href="{esc(company["phoneHref"])}">{esc(company["phone"])}</a></li>
          <li>Hours: {esc(company["businessHours"])}</li>
        </ul>
        {social_block}
      </div>

      <div class="footer-col">
        <h3>Services</h3>
        <ul class="footer-list">
{service_links}
        </ul>
      </div>

      <div class="footer-col">
        <h3>Company</h3>
        <ul class="footer-list">
{company_links}
        </ul>
      </div>

      <div class="footer-col footer-newsletter">
        <h3>Practical Insights</h3>
        <p>Occasional notes on AI automation, software engineering and digital growth. No spam.</p>
        <form class="newsletter-form" action="/api/contact" method="post" data-eluxo-form="newsletter" novalidate>
          <div class="hp-field" aria-hidden="true">
            <label>Leave blank <input type="text" name="website_url" tabindex="-1" autocomplete="off" /></label>
          </div>
          <label class="sr-only" for="newsletterEmail">Email address</label>
          <div class="newsletter-row">
            <input id="newsletterEmail" name="email" type="email" required placeholder="you@company.co.uk" autocomplete="email" />
            <button class="button button-primary" type="submit">Subscribe</button>
          </div>
          <label class="gdpr-check newsletter-gdpr">
            <input type="checkbox" name="gdpr_consent" required />
            <span>I consent to receive updates from Eluxo ({esc(company["legalName"])}) under the <a href="/privacy-policy/">Privacy Policy</a>.</span>
          </label>
          <div class="form-status" role="status" aria-live="polite"></div>
        </form>
      </div>
    </div>

    <div class="section-wrap footer-legal-strip">
      <span>{esc(company["legalName"])} · Company No: {esc(company["companyNumber"])} · Registered Office: {esc(company["registeredOffice"])} · Sub-Office (Pakistan): {esc(company["pakistanOffice"])}</span>
      <div class="footer-legal-links">
{legal_links}
        <button type="button" class="text-link" style="background:none;border:0;color:#a3e635;cursor:pointer;padding:0;font-size:12px;" data-cookie-manage>Cookie settings</button>
      </div>
    </div>

    <div class="section-wrap footer-bottom">
      <span>© <span id="year"></span> {esc(company["name"])} · A brand of {esc(company["legalName"])}. All rights reserved.</span>
      <span>{esc(company["operatingModel"])}.</span>
      <a href="#top">Back to top ↑</a>
    </div>
  </footer>'''


def get_drive_preview_url(video_url: str) -> str:
    if not video_url:
        return ""
    match = re.search(r"/file/d/([^/]+)", video_url)
    if match:
        return f"https://drive.google.com/file/d/{match.group(1)}/preview"
    return video_url


def render_meeting_scheduler(site: dict, id_prefix: str = "inline") -> str:
    company = site["company"]
    wa_number = re.sub(r"\D", "", company.get("whatsappNumber") or "") or "447756393269"
    return f'''        <div class="scheduler-card" data-meeting-scheduler data-wa-number="{esc(wa_number)}" data-ceo-name="Shahzaib Nisar">
          <div class="scheduler-grid">
            <div>
              <span class="scheduler-label">1. Select Date &amp; Day</span>
              <div class="calendar-box">
                <div class="calendar-header">
                  <button class="cal-nav-btn" type="button" data-cal-prev aria-label="Previous month">←</button>
                  <span class="calendar-month-label" data-cal-month></span>
                  <button class="cal-nav-btn" type="button" data-cal-next aria-label="Next month">→</button>
                </div>
                <div class="calendar-weekdays" aria-hidden="true">
                  <span>Mon</span><span>Tue</span><span>Wed</span><span>Thu</span><span>Fri</span><span>Sat</span><span>Sun</span>
                </div>
                <div class="calendar-grid" data-cal-grid></div>
              </div>
              <div class="booking-selected-day" data-selected-day-label>Select a date on the calendar</div>
            </div>

            <div>
              <span class="scheduler-label">2. Meeting Duration (Free)</span>
              <div class="duration-pills" role="group" aria-label="Meeting duration">
                <button class="duration-btn is-active" type="button" data-duration-btn="30 Minutes (Free)">30 Min<small>Free Call</small></button>
                <button class="duration-btn" type="button" data-duration-btn="45 Minutes (Free)">45 Min<small>Free Call</small></button>
                <button class="duration-btn" type="button" data-duration-btn="1 Hour (Free)">1 Hour<small>Free Call</small></button>
              </div>

              <span class="scheduler-label">3. Select Time (UK GMT/BST)</span>
              <div class="timeslot-grid" role="group" aria-label="Available time slots">
                <button class="slot-btn" type="button" data-slot-btn="09:00 AM">09:00 AM</button>
                <button class="slot-btn" type="button" data-slot-btn="10:00 AM">10:00 AM</button>
                <button class="slot-btn is-active" type="button" data-slot-btn="11:00 AM">11:00 AM</button>
                <button class="slot-btn" type="button" data-slot-btn="12:00 PM">12:00 PM</button>
                <button class="slot-btn" type="button" data-slot-btn="02:00 PM">02:00 PM</button>
                <button class="slot-btn" type="button" data-slot-btn="03:00 PM">03:00 PM</button>
                <button class="slot-btn" type="button" data-slot-btn="04:00 PM">04:00 PM</button>
                <button class="slot-btn" type="button" data-slot-btn="05:00 PM">05:00 PM</button>
              </div>
            </div>
          </div>

          <form class="scheduler-fields" data-booking-form novalidate>
            <div class="form-row">
              <label for="{esc(id_prefix)}BookName">Your name
                <input id="{esc(id_prefix)}BookName" name="client_name" required placeholder="Full name" autocomplete="name" />
              </label>
              <label for="{esc(id_prefix)}BookContact">Email or WhatsApp number
                <input id="{esc(id_prefix)}BookContact" name="client_contact" required placeholder="you@company.com or +44..." />
              </label>
            </div>
            <label for="{esc(id_prefix)}BookTopic">What would you like to discuss? <span class="optional">(optional)</span>
              <input id="{esc(id_prefix)}BookTopic" name="meeting_topic" placeholder="e.g. AI Chatbot, Custom Web App, Automation workflow" />
            </label>
            <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;">
              <button class="button button-primary" type="submit">Book Free Meeting via CEO WhatsApp ↗</button>
              <span style="font-size:12px;color:var(--muted);">Sends directly to CEO {esc(company["phone"])}</span>
            </div>
            <div class="form-status" role="status" aria-live="polite" data-booking-status></div>
            <div class="booking-confirm-box" data-booking-confirm hidden></div>
          </form>
        </div>'''


def render_booking_section(site: dict) -> str:
    company = site["company"]
    return f'''    <section class="section booking-section" id="booking">
      <div class="section-wrap booking-layout">
        <div data-animate="fade-up">
          <div class="eyebrow">FREE STRATEGY &amp; DISCOVERY CALL</div>
          <h2>Book a free<br><span>30–60 min meeting.</span></h2>
          <p style="font-size:15px;line-height:1.8;color:var(--ink-2);margin-top:16px;">Pick your preferred date and day on the calendar, choose a 30-minute to 1-hour free slot, and send your booking request straight to our CEO Shahzaib Nisar on WhatsApp.</p>
          <ul class="booking-perks">
            <li>100% free 30-minute, 45-minute, or 1-hour consultation</li>
            <li>Select your exact day, calendar date and preferred UK time slot</li>
            <li>Instant WhatsApp confirmation directly with CEO ({esc(company["phone"])})</li>
            <li>Walk through live demos, AI chatbots, agents or custom software architecture</li>
          </ul>
        </div>
        <div data-animate="fade-up">
{render_meeting_scheduler(site, id_prefix="inline")}
        </div>
      </div>
    </section>'''


def render_overlays(site: dict) -> str:
    company = site["company"]
    return f'''  <div class="floating-dock" aria-label="Quick actions">
    <a class="fab-btn fab-whatsapp" href="{esc(company["whatsappHref"])}" target="_blank" rel="noopener noreferrer" aria-label="Chat on WhatsApp ({esc(company["phone"])})">
      <span aria-hidden="true">💬</span> WhatsApp
    </a>
    <button class="fab-btn fab-top" type="button" aria-label="Back to top">
      ↑ Top
    </button>
  </div>

  <aside class="cookie-banner" id="cookieBanner" role="dialog" aria-labelledby="cookieBannerTitle" aria-live="polite" hidden>
    <h2 id="cookieBannerTitle">Cookie preferences</h2>
    <p>We use strictly necessary cookies to keep this site working securely. Optional analytics and marketing scripts stay disabled unless you choose to accept them. Read our <a href="/cookie-policy/">Cookie Policy</a>.</p>
    <div class="cookie-actions">
      <button class="button button-primary" type="button" data-cookie-accept>Accept all</button>
      <button class="button button-outline-light" type="button" data-cookie-reject>Reject non-essential</button>
      <button class="button button-outline-light" type="button" data-cookie-manage>Manage options</button>
    </div>
  </aside>

  <div class="modal-backdrop" id="cookieModal" role="dialog" aria-modal="true" aria-labelledby="cookieModalTitle" hidden>
    <div class="modal-card">
      <div class="modal-head">
        <h2 id="cookieModalTitle">Manage cookie preferences</h2>
        <button class="modal-close" type="button" aria-label="Close cookie preferences" data-modal-close>×</button>
      </div>
      <p style="font-size:13px;color:var(--muted);">Choose which optional cookies you are happy for us to use. You can update these settings at any time from the footer.</p>
      <div class="cookie-pref-item">
        <div>
          <strong>Strictly necessary cookies</strong>
          <p>Required for core site navigation, form security and storing your consent choice.</p>
        </div>
        <span style="font-size:12px;font-weight:700;color:var(--lime-text);">Always active</span>
      </div>
      <div class="cookie-pref-item">
        <div>
          <label for="consentAnalytics"><strong>Analytics cookies</strong></label>
          <p>Help us understand page performance and improve content without selling personal data.</p>
        </div>
        <input id="consentAnalytics" type="checkbox" style="width:18px;height:18px;accent-color:#65a30d;" />
      </div>
      <div class="cookie-pref-item">
        <div>
          <label for="consentMarketing"><strong>Marketing &amp; campaign cookies</strong></label>
          <p>Used only if we run advertising campaigns to measure enquiry attribution.</p>
        </div>
        <input id="consentMarketing" type="checkbox" style="width:18px;height:18px;accent-color:#65a30d;" />
      </div>
      <div class="cookie-pref-actions">
        <button class="button button-outline" type="button" data-cookie-reject>Reject all optional</button>
        <button class="button button-primary" type="button" id="saveCookiePrefs">Save preferences</button>
      </div>
    </div>
  </div>

  <div class="modal-backdrop" id="bookingModal" role="dialog" aria-modal="true" aria-labelledby="bookingModalTitle" hidden>
    <div class="modal-card booking-modal-card">
      <div class="modal-head">
        <h2 id="bookingModalTitle">Book a free 30–60 min meeting</h2>
        <button class="modal-close" type="button" aria-label="Close booking dialog" data-modal-close>×</button>
      </div>
      <p style="font-size:13px;color:var(--muted);line-height:1.65;margin-bottom:14px;">Select a date, day, duration (30 min to 1 hour free) and time slot below to send your booking directly to CEO Shahzaib Nisar on WhatsApp.</p>
{render_meeting_scheduler(site, id_prefix="modal")}
    </div>
  </div>

  <div class="modal-backdrop" id="videoModal" role="dialog" aria-modal="true" aria-labelledby="videoModalTitle" hidden>
    <div class="modal-card video-modal-card">
      <div class="modal-head">
        <h2 id="videoModalTitle" data-video-modal-title>Project Video Demo</h2>
        <button class="modal-close" type="button" aria-label="Close video player" data-modal-close>×</button>
      </div>
      <div class="video-frame-wrap">
        <iframe data-video-modal-frame src="about:blank" title="Project video preview" allow="autoplay; fullscreen" allowfullscreen></iframe>
      </div>
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px;margin-top:16px;flex-wrap:wrap;">
        <span style="font-size:12px;color:var(--muted);">If preview does not load in your browser, open the video directly in Google Drive.</span>
        <a class="button button-primary" data-video-modal-drive href="#" target="_blank" rel="noopener noreferrer">Open in Google Drive ↗</a>
      </div>
    </div>
  </div>'''


def render_page(
    *,
    rel_path: str,
    title: str,
    description: str,
    body_html: str,
    site: dict,
    services: list,
    crumbs: list | None = None,
    schema_list: list | None = None,
) -> None:
    company = site["company"]
    canonical_path = "/" if rel_path == "index.html" else "/" + rel_path.replace("index.html", "")
    canonical_url = company["siteUrl"].rstrip("/") + canonical_path

    schemas = list(schema_list or [])
    if crumbs:
        breadcrumb_items = []
        pos = 1
        for label, href in crumbs:
            item = {"@type": "ListItem", "position": pos, "name": label}
            if href:
                item["item"] = company["siteUrl"].rstrip("/") + href
            breadcrumb_items.append(item)
            pos += 1
        schemas.append({"@type": "BreadcrumbList", "itemListElement": breadcrumb_items})

    schema_tags = ""
    if schemas:
        payload = {
            "@context": "https://schema.org",
            "@graph": schemas,
        }
        schema_tags = f'\n  <script type="application/ld+json">\n{json.dumps(payload, indent=2)}\n  </script>'

    document = f'''<!doctype html>
<html lang="en-GB">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="theme-color" content="#111827" />
  <meta name="description" content="{esc(description)}" />
  <title>{esc(title)}</title>
  <link rel="canonical" href="{esc(canonical_url)}" />
  <meta property="og:type" content="website" />
  <meta property="og:locale" content="en_GB" />
  <meta property="og:site_name" content="{esc(company["name"])}" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:url" content="{esc(canonical_url)}" />
  <meta property="og:image" content="{esc(company["siteUrl"].rstrip("/"))}/assets/brand/og-cover.jpg" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(description)}" />
  <meta name="twitter:image" content="{esc(company["siteUrl"].rstrip("/"))}/assets/brand/og-cover.jpg" />
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/styles.css" />{schema_tags}
</head>
<body>
{render_header(site, services)}
{render_breadcrumbs(crumbs or [])}
  <main id="main-content">
{body_html}
  </main>
{render_footer(site, services)}
{render_overlays(site)}
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/gsap.min.js" defer></script>
  <script src="https://cdn.jsdelivr.net/npm/gsap@3.12.7/dist/ScrollTrigger.min.js" defer></script>
  <script src="/script.js" defer></script>
</body>
</html>
'''
    out_path = ROOT / rel_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(document, encoding="utf-8")


def render_project_visual(project: dict) -> str:
    screenshots = project.get("screenshots") or []
    if screenshots:
        return f'<img src="{esc(screenshots[0])}" alt="{esc(project["title"])} screenshot" loading="lazy" />'
    vtype = project.get("visualType")
    if vtype == "midora":
        return '''<div class="work-visual midora-visual" aria-hidden="true">
              <div class="flow-node node-one">OpenAI · Claude · Gemini · DeepSeek</div>
              <div class="flow-line"></div>
              <div class="flow-node node-two">Midora Auto Model Router <span>✳</span></div>
              <div class="flow-line"></div>
              <div class="flow-node node-three">Text · Image · Video &amp; Group AI <span>✓</span></div>
            </div>'''
    if vtype == "workbot":
        return '''<div class="work-visual automation-visual" aria-hidden="true">
              <div class="flow-node node-one">Enterprise Docs &amp; Cloud Drives</div>
              <div class="flow-line"></div>
              <div class="flow-node node-two">Workbot Multi-Agent Engine <span>🤖</span></div>
              <div class="flow-line"></div>
              <div class="flow-node node-three">Departmental AI Widgets <span>✓</span></div>
            </div>'''
    if vtype == "connect":
        return '''<div class="work-visual connect-visual" aria-hidden="true">
              <div class="flow-node node-one">Channels · Threads · Presence</div>
              <div class="flow-line"></div>
              <div class="flow-node node-two">Connect Live Video &amp; Chat <span>🎥</span></div>
              <div class="flow-line"></div>
              <div class="flow-node node-three">Files · Recordings · Bookings <span>✓</span></div>
            </div>'''
    if vtype == "scheduling":
        return '''<div class="work-visual scheduling-visual" aria-hidden="true">
              <div class="flow-node node-one">Multi-Calendar &amp; Timezones</div>
              <div class="flow-line"></div>
              <div class="flow-node node-two">AI Booking &amp; Availability <span>📅</span></div>
              <div class="flow-line"></div>
              <div class="flow-node node-three">Meet · Zoom · 8x8 · Connect <span>✓</span></div>
            </div>'''
    if vtype == "ecommerce":
        return '''<div class="work-visual ecommerce-visual">
              <div class="mock-window" aria-hidden="true">
                <div class="mock-bar"><i></i><i></i><i></i><span>Storefront &amp; Multi-Gateway Checkout</span></div>
                <div class="mock-body">
                  <div class="mock-sidebar"></div>
                  <div class="mock-content">
                    <div class="mock-title"></div>
                    <div class="mock-stats"><i></i><i></i><i></i></div>
                    <div class="mock-chart"><span></span><span></span><span></span><span></span><span></span><span></span><span></span></div>
                    <div class="mock-table"><i></i><i></i><i></i></div>
                  </div>
                </div>
              </div>
            </div>'''
    if vtype == "creative":
        return '''<div class="work-visual creative-visual" aria-hidden="true">
              <div class="flow-node node-one">Upload Photo or Blank Canvas</div>
              <div class="flow-line"></div>
              <div class="flow-node node-two">LEGO Mosaic Studio &amp; Brushes <span>🎨</span></div>
              <div class="flow-line"></div>
              <div class="flow-node node-three">Editable Block Artwork <span>✓</span></div>
            </div>'''
    if vtype == "hr":
        return '''<div class="work-visual hr-visual" aria-hidden="true">
              <div class="flow-node node-one">Employee Weekly Deliverables</div>
              <div class="flow-line"></div>
              <div class="flow-node node-two">Black Acre HR &amp; Task Engine <span>📊</span></div>
              <div class="flow-line"></div>
              <div class="flow-node node-three">Performance &amp; Role Control <span>✓</span></div>
            </div>'''
    if vtype == "inventory":
        return '''<div class="work-visual inventory-visual">
              <div class="mock-window" aria-hidden="true">
                <div class="mock-bar"><i></i><i></i><i></i><span>Operations &amp; Bulk Ordering</span></div>
                <div class="mock-body">
                  <div class="mock-sidebar"></div>
                  <div class="mock-content">
                    <div class="mock-title"></div>
                    <div class="mock-stats"><i></i><i></i><i></i></div>
                    <div class="mock-chart"><span></span><span></span><span></span><span></span><span></span><span></span><span></span></div>
                    <div class="mock-table"><i></i><i></i><i></i></div>
                  </div>
                </div>
              </div>
            </div>'''
    if vtype == "chatbot":
        return '''<div class="work-visual automation-visual" aria-hidden="true">
              <div class="flow-node node-one">Docs, Google Drive &amp; OneDrive</div>
              <div class="flow-line"></div>
              <div class="flow-node node-two">Ask Me Bot AI <span>💬</span></div>
              <div class="flow-line"></div>
              <div class="flow-node node-three">Embeddable Web Widget <span>✓</span></div>
            </div>'''
    if vtype == "security":
        return '''<div class="work-visual inventory-visual" aria-hidden="true">
              <div class="flow-node node-one">Idempotency Key</div>
              <div class="flow-line"></div>
              <div class="flow-node node-two">DB Lock &amp; Score <span>✳</span></div>
              <div class="flow-line"></div>
              <div class="flow-node node-three">Safe Settlement <span>✓</span></div>
            </div>'''
    return '''<div class="work-visual automation-visual" aria-hidden="true">
              <div class="flow-node node-one">Incoming Query</div>
              <div class="flow-line"></div>
              <div class="flow-node node-two">Sub-30ms AI Router <span>✳</span></div>
              <div class="flow-line"></div>
              <div class="flow-node node-three">CRM / Model Sync <span>✓</span></div>
            </div>'''


def render_team_card(member: dict) -> str:
    photo = member.get("photo")
    if photo:
        media = f'<img class="team-photo" src="{esc(photo)}" alt="{esc(member["name"])}, {esc(member["role"])}" loading="lazy" />'
    else:
        media = f'<div class="team-initials" aria-hidden="true">{esc(member.get("initials", "EL"))}</div>'

    socials = []
    if member.get("linkedin"):
        socials.append(
            f'<a class="icon-chip" href="{esc(member["linkedin"])}" target="_blank" rel="noopener noreferrer">LinkedIn ↗</a>'
        )
    if member.get("portfolio"):
        socials.append(
            f'<a class="icon-chip" href="{esc(member["portfolio"])}" target="_blank" rel="noopener noreferrer">Portfolio ↗</a>'
        )
    if member.get("github"):
        socials.append(
            f'<a class="icon-chip" href="{esc(member["github"])}" target="_blank" rel="noopener noreferrer">GitHub ↗</a>'
        )
    if member.get("email"):
        socials.append(f'<a class="icon-chip" href="mailto:{esc(member["email"])}">Email</a>')
    if member.get("whatsapp"):
        wa_href = normalize_pk_whatsapp(member["whatsapp"])
        if wa_href:
            socials.append(
                f'<a class="icon-chip" href="{esc(wa_href)}" target="_blank" rel="noopener noreferrer">WhatsApp</a>'
            )

    bio_html = f'<p class="team-bio">{esc(member["shortBio"])}</p>' if member.get("shortBio") else ""
    skills = member.get("skills") or []
    skills_html = (
        '<div class="team-skills-mini">' + "".join(f"<span>{esc(sk)}</span>" for sk in skills[:3]) + "</div>"
        if skills
        else ""
    )
    socials_html = f'<div class="team-socials">{"".join(socials)}</div>' if socials else "<span></span>"

    return f'''        <article class="team-card" data-stagger-item>
          <a class="team-photo-wrap" href="/team/{esc(member["slug"])}/" aria-label="View {esc(member["name"])} profile">
            {media}
          </a>
          <div class="team-card-body">
            <span class="team-role">{esc(member["role"])}</span>
            <h3><a href="/team/{esc(member["slug"])}/">{esc(member["name"])}</a></h3>
            {bio_html}
            {skills_html}
            <div class="team-card-footer">
              {socials_html}
              <a class="text-link" href="/team/{esc(member["slug"])}/">Profile <span>→</span></a>
            </div>
          </div>
        </article>'''


def render_team_carousel(team: list) -> str:
    team_cards = "\n".join(render_team_card(m) for m in team)
    return f'''      <div class="team-carousel" data-team-carousel>
        <div class="team-carousel-controls">
          <span class="team-carousel-status">Auto-sliding every 0.7s · Use arrows to browse anytime</span>
          <div class="team-carousel-buttons">
            <button class="carousel-btn" type="button" data-team-prev aria-label="Previous team member">←</button>
            <button class="carousel-btn" type="button" data-team-next aria-label="Next team member">→</button>
          </div>
        </div>
        <div class="team-carousel-viewport" data-team-viewport>
          <div class="team-carousel-track" data-team-track>
{team_cards}
          </div>
        </div>
      </div>'''


def render_consultation_strip(site: dict) -> str:
    company = site["company"]
    return f'''    <section class="consultation-strip">
      <div class="section-wrap consultation-inner">
        <div>
          <h3>Ready to talk through your project?</h3>
          <p>Book a free 30–60 minute consultation on our calendar or message CEO directly on WhatsApp.</p>
        </div>
        <div class="consultation-actions">
          <a class="button button-dark" href="/contact/#booking" data-open-booking data-booking-url="{esc(company["bookingUrl"])}" data-booking-configured="{"true" if company.get("bookingConfigured") else "false"}">Book a free meeting <span>↗</span></a>
          <a class="button button-outline" href="{esc(company["whatsappHref"])}" target="_blank" rel="noopener noreferrer">WhatsApp {esc(company["phone"])}</a>
        </div>
      </div>
    </section>'''


def render_contact_form_section(site: dict, services: list, *, dark: bool = True) -> str:
    company = site["company"]
    service_options = "\n".join(f'              <option>{esc(s["name"])}</option>' for s in services)
    section_cls = "contact-section" if dark else "section"
    form_cls = "contact-form" if dark else "contact-form form-surface"
    return f'''    <section class="{section_cls}" id="contact">
      <div class="section-wrap contact-layout">
        <div data-animate="fade-up">
          <div class="eyebrow">LET'S BUILD SOMETHING USEFUL</div>
          <h2>Tell us what<br>you need to <span>solve.</span></h2>
          <p>Share a little about your business or project. We'll review your enquiry and get back to you within one UK working day.</p>
          <div class="contact-note">
            <span class="contact-note-icon" aria-hidden="true">↗</span>
            <span><b>{esc(company["name"])} · {esc(company["legalName"])} (UK)</b><small>Email: {esc(company["email"])} · WhatsApp: {esc(company["phone"])}</small></span>
          </div>
        </div>
        <form class="{form_cls}" id="contactForm" action="/api/contact" method="post" data-eluxo-form="contact" data-redirect-thank-you="true" novalidate data-animate="fade-up">
          <div class="hp-field" aria-hidden="true">
            <label>Website <input type="text" name="website_url" tabindex="-1" autocomplete="off" /></label>
          </div>
          <div class="form-row">
            <label>Your name <input name="name" required placeholder="Full name" autocomplete="name" /></label>
            <label>Work email <input name="email" type="email" required placeholder="you@company.co.uk" autocomplete="email" /></label>
          </div>
          <label>Company name <span class="optional">(optional)</span> <input name="company" placeholder="Your business" autocomplete="organization" /></label>
          <label>What do you need help with?
            <select name="service" required>
              <option value="" disabled selected>Select a service</option>
{service_options}
              <option>Not sure yet</option>
            </select>
          </label>
          <label>Tell us about your project <textarea name="message" rows="4" required placeholder="What are you trying to build or improve?"></textarea></label>
          <label class="gdpr-check">
            <input type="checkbox" name="gdpr_consent" required />
            <span>I agree to {esc(company["name"])} ({esc(company["legalName"])}) processing my enquiry details in accordance with the <a href="/privacy-policy/">Privacy Policy</a> (UK GDPR).</span>
          </label>
          <button class="button button-primary submit-button" type="submit">Send enquiry <span aria-hidden="true">↗</span></button>
          <p class="form-help">Protected against spam. Or message us directly on <a href="{esc(company["whatsappHref"])}" target="_blank" rel="noopener noreferrer" style="text-decoration:underline;">WhatsApp</a>.</p>
          <div class="form-status" role="status" aria-live="polite"></div>
        </form>
      </div>
    </section>'''


def render_home_body(site: dict, services: list, team: list, projects: list) -> str:
    company = site["company"]
    milestones_html = "\n        ".join(
        f'''<div class="milestone-card" data-stagger-item>
          <div class="milestone-number" data-counter data-target="{m["value"]}" data-prefix="{esc(m["prefix"])}" data-suffix="{esc(m["suffix"])}" data-no-format="{"true" if m["noFormat"] else "false"}">{esc(m["prefix"])}{m["value"] if m["noFormat"] else f"{m['value']:,}"}{esc(m["suffix"])}</div>
          <p>{esc(m["label"])}</p>
        </div>'''
        for m in site["milestones"]
    )

    featured_projects = []
    for idx, p in enumerate(projects[:6]):
        video_url = p.get("videoUrl", "")
        preview_url = get_drive_preview_url(video_url)
        video_btn = (
            f'<button class="video-demo-btn" type="button" data-open-video data-video-url="{esc(video_url)}" data-video-embed="{esc(preview_url)}" data-video-title="{esc(p["title"])}">▶ Watch Demo</button>'
            if video_url
            else ""
        )
        featured_projects.append(
            f'''<article class="work-card" data-stagger-item>
            <a class="work-thumb-link" href="/portfolio/{esc(p["slug"])}/" aria-label="View {esc(p["title"])}">
              {render_project_visual(p)}
            </a>
            <div class="work-meta">
              <div>
                <span class="tag">{esc(p.get("badge", "Project"))}</span>
                <h3><a href="/portfolio/{esc(p["slug"])}/">{esc(p["title"])}</a></h3>
                <p>{esc(p["summary"])}</p>
              </div>
              <div class="work-actions">
                {video_btn}
                <a class="work-detail-link" href="/portfolio/{esc(p["slug"])}/">Case Study &amp; Details <span aria-hidden="true">↗</span></a>
              </div>
            </div>
          </article>'''
        )
    concept_cards = "\n          ".join(featured_projects)

    team_carousel_html = render_team_carousel(team)

    process_cards = "\n          ".join(
        f'<div class="timeline-step-home" data-stagger-item><span>{esc(step["number"])}</span><h3>{esc(step["title"])}</h3><p>{esc(step["summary"])}</p></div>'
        for step in site["processSteps"]
    )

    faq_items = "\n          ".join(
        f'''<details>
            <summary>{esc(f["q"])}<span>+</span></summary>
            <p>{esc(f["a"])}</p>
          </details>'''
        for f in site["faqs"][:4]
    )

    return f'''    <section class="hero section-wrap">
      <div class="hero-copy" data-animate="fade-up">
        <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> DIGITAL · SOFTWARE · AI</div>
        <h1>Make technology<br>work <span>for you.</span></h1>
        <p class="hero-lead">Eluxo is a UK-registered brand of {esc(company["legalName"])} (Company No. {esc(company["companyNumber"])}). We design and build practical AI integrations, automations, custom software and digital growth systems for businesses in the UK, USA and worldwide.</p>
        <div class="hero-actions">
          <a class="button button-primary" href="/quote/">Discuss your project <span aria-hidden="true">↗</span></a>
          <a class="button button-outline" href="/contact/" data-open-booking data-booking-url="{esc(company["bookingUrl"])}" data-booking-configured="{"true" if company.get("bookingConfigured") else "false"}">Book a free consultation</a>
          <a class="text-link" href="/portfolio/">Explore concept work <span aria-hidden="true">↓</span></a>
        </div>
        <div class="hero-note">
          <span class="note-icon" aria-hidden="true">✳</span>
          <span>From proven Amazon UK, Amazon US &amp; Etsy US operators.<br><b>Built for practical ROI, not hype.</b></span>
        </div>
      </div>
      <div class="hero-art" data-parallax="10" role="img" aria-label="Abstract connected digital system diagram showing AI automation, custom software and connected data">
        <img class="hero-art-bg" src="/assets/visuals/hero-ai-systems.jpg" alt="" aria-hidden="true" />
        <div class="art-glow"></div>
        <div class="orbit orbit-one"></div>
        <div class="orbit orbit-two"></div>
        <div class="art-core">
          <span class="core-symbol">e.</span>
          <span class="core-caption">IDEAS INTO<br>INTELLIGENT SYSTEMS</span>
        </div>
        <div class="float-card card-ai">
          <span class="mini-icon" aria-hidden="true">✳</span>
          <span><b>AI automation</b><small>Less repetition</small></span>
          <i class="status-dot" aria-hidden="true"></i>
        </div>
        <div class="float-card card-code">
          <span class="mini-icon" aria-hidden="true">⌘</span>
          <span><b>Custom software</b><small>Built to fit</small></span>
        </div>
        <div class="float-card card-data">
          <span class="mini-icon" aria-hidden="true">↗</span>
          <span><b>Connected data</b><small>Clearer decisions</small></span>
        </div>
        <div class="art-grid"></div>
      </div>
    </section>

    <section class="proof-strip" aria-label="Core capabilities">
      <div class="section-wrap proof-inner">
        <span>ONE PARTNER FOR YOUR DIGITAL GROWTH</span>
        <div><b>AI Integration</b><i>·</i><b>Automation</b><i>·</i><b>Web &amp; Apps</b><i>·</i><b>SEO &amp; Paid Growth</b></div>
      </div>
    </section>

    <section class="milestones-strip" aria-label="Company milestones">
      <div class="section-wrap milestones-grid" data-stagger>
        {milestones_html}
      </div>
    </section>

    <section class="section section-wrap" id="services">
      <div class="section-heading" data-animate="fade-up">
        <div>
          <div class="eyebrow">WHAT WE DO</div>
          <h2>Technology with<br><span>purpose.</span></h2>
        </div>
        <p>From focused websites and intelligent AI chatbots to custom multi-model integrations and full-funnel marketing, we engineer systems that solve real bottlenecks.</p>
      </div>
      <div class="service-grid" data-stagger>
        <article class="service-card service-feature" data-stagger-item>
          <div class="service-top"><span class="service-number">01 / BUILD</span><span class="service-icon" aria-hidden="true">⌘</span></div>
          <h3>Custom software<br>&amp; web development</h3>
          <p>Fast, responsive websites and cross-platform mobile apps engineered with clean modern stacks.</p>
          <ul>
            <li><a href="/services/web-development/">Custom Web Development</a></li>
            <li><a href="/services/app-development/">Cross-Platform App Development</a></li>
            <li><a href="/services/ai-integration/">Custom APIs &amp; AI Integration</a></li>
            <li><a href="/quote/">Tailored project scoping</a></li>
          </ul>
          <a href="/services/web-development/" class="card-link">Explore web &amp; app builds <span aria-hidden="true">↗</span></a>
        </article>
        <article class="service-card" data-stagger-item>
          <div class="service-top"><span class="service-number">02 / AUTOMATE</span><span class="service-icon" aria-hidden="true">✳</span></div>
          <h3>AI &amp; workflow<br>automation</h3>
          <p>Eliminate repetitive admin and connect your CRM, inbox and customer support channels.</p>
          <ul>
            <li><a href="/services/ai-integration/">AI Integration &amp; RAG workflows</a></li>
            <li><a href="/services/ai-automation/">End-to-End AI Automation</a></li>
            <li><a href="/services/chatbot-development/">24/7 AI Chatbot Development</a></li>
            <li><a href="/process/">Structured 4-stage delivery</a></li>
          </ul>
          <a href="/services/ai-automation/" class="card-link">Explore AI automation <span aria-hidden="true">↗</span></a>
        </article>
        <article class="service-card" data-stagger-item>
          <div class="service-top"><span class="service-number">03 / GROW</span><span class="service-icon" aria-hidden="true">↗</span></div>
          <h3>Search, social<br>&amp; digital growth</h3>
          <p>Bring qualified UK, US and international traffic together with measurable conversion reporting.</p>
          <ul>
            <li><a href="/services/seo/">Technical &amp; On-Page SEO</a></li>
            <li><a href="/services/social-media-management/">Social Media Management</a></li>
            <li><a href="/services/digital-marketing/">Paid Ads &amp; Digital Marketing</a></li>
            <li><a href="/quote/">Request a growth roadmap</a></li>
          </ul>
          <a href="/services/digital-marketing/" class="card-link">Explore growth services <span aria-hidden="true">↗</span></a>
        </article>
      </div>
      <div class="services-home-footer">
        <a class="text-link" href="/services/">See all 8 specialist services <span aria-hidden="true">→</span></a>
        <a class="text-link" href="/contact/#booking">Book a free 30–60 min consultation <span aria-hidden="true">↗</span></a>
      </div>
    </section>

    <section class="dark-section" id="work">
      <div class="section-wrap section work-section">
        <div class="section-heading light-heading" data-animate="fade-up">
          <div>
            <div class="eyebrow">SELECTED WORK, AI PLATFORMS &amp; BOTS</div>
            <h2>Built for real<br><span>workflows.</span></h2>
          </div>
          <p>Explore our AI platforms, autonomous chatbots, B2B food ordering systems, real-time collaboration apps and video walkthrough demos.</p>
        </div>
        <div class="work-grid" data-stagger>
          {concept_cards}
        </div>
        <p class="demo-disclaimer">View all {len(projects)} AI platforms, bots, full-stack systems &amp; case studies — <a href="/portfolio/" style="color:var(--lime);text-decoration:underline;">Open full portfolio →</a></p>
      </div>
    </section>

    <section class="section section-wrap" id="team">
      <div class="section-heading" data-animate="fade-up">
        <div>
          <div class="eyebrow">OUR TEAM</div>
          <h2>Operator-led<br><span>specialists.</span></h2>
        </div>
        <p>Meet the leadership, software engineering, digital marketing and business development team behind Eluxo and {esc(company["legalName"])}.</p>
      </div>
{team_carousel_html}
      <p style="margin-top:20px;margin-bottom:0;"><a class="text-link" href="/team/">View full team profiles &amp; Founder's message <span aria-hidden="true">→</span></a></p>
    </section>

    <section class="section section-wrap" id="industries" style="padding-top:24px;">
      <div class="section-heading" data-animate="fade-up">
        <div>
          <div class="eyebrow">WHO WE HELP</div>
          <h2>Built around your<br><span>industry.</span></h2>
        </div>
        <p>We learn how your business operates before recommending technology. These are the sectors we serve across the UK, USA and globally.</p>
      </div>
      <div class="industry-grid" data-stagger>
        <a class="industry-item" href="/quote/" data-stagger-item><span>01</span><div><h3>E-commerce &amp; marketplace brands</h3><p>Amazon, eBay, Etsy and D2C storefronts, listing optimisation, automation and paid acquisition.</p></div><b aria-hidden="true">↗</b></a>
        <a class="industry-item" href="/quote/" data-stagger-item><span>02</span><div><h3>Recruitment &amp; staffing</h3><p>Candidate workflows, document triage, AI screening support and CRM connections.</p></div><b aria-hidden="true">↗</b></a>
        <a class="industry-item" href="/quote/" data-stagger-item><span>03</span><div><h3>Wholesale &amp; distribution</h3><p>ERP models, stock visibility, order workflows and operations reporting.</p></div><b aria-hidden="true">↗</b></a>
        <a class="industry-item" href="/quote/" data-stagger-item><span>04</span><div><h3>Professional services</h3><p>Client portals, 24/7 lead-qualification chatbots and search visibility.</p></div><b aria-hidden="true">↗</b></a>
      </div>
    </section>

    <section class="process-section">
      <div class="section-wrap section">
        <div class="section-heading" data-animate="fade-up">
          <div>
            <div class="eyebrow">HOW WE WORK</div>
            <h2>Clear process.<br><span>Solid delivery.</span></h2>
          </div>
          <p>No unnecessary complexity. We keep delivery transparent, collaborative and focused on measurable commercial outcomes.</p>
        </div>
        <div class="process-grid" data-stagger>
          {process_cards}
        </div>
        <p style="margin-top:28px;margin-bottom:0;"><a class="text-link" href="/process/">See our full delivery process <span aria-hidden="true">→</span></a></p>
      </div>
    </section>

    <section class="section section-wrap about-section" id="about">
      <div class="visual-frame" data-animate="scale-in">
        <img src="/assets/visuals/about-operations.jpg" alt="Eluxo and Shazram Limited global UK and US digital commerce and AI automation operations" loading="lazy" />
      </div>
      <div class="about-copy" data-animate="fade-up">
        <div class="eyebrow">ABOUT ELUXO</div>
        <h2>Born from real<br><span>global operations.</span></h2>
        <p>{esc(site["about"]["storyParagraphs"][0])}</p>
        <p>{esc(site["about"]["storyParagraphs"][1])}</p>
        <a class="text-link" href="/about/">Read our full story, mission &amp; values <span aria-hidden="true">↗</span></a>
      </div>
    </section>

    <section class="faq-section">
      <div class="section-wrap section faq-layout">
        <div data-animate="fade-up">
          <div class="eyebrow">GOOD TO KNOW</div>
          <h2>Questions,<br><span>answered.</span></h2>
          <p>Have a question that isn't covered here? View our full FAQ or send us a direct note.</p>
          <p style="margin-top:16px;"><a class="text-link" href="/faq/">Read all FAQs <span aria-hidden="true">→</span></a></p>
        </div>
        <div class="faq-list" data-animate="fade-up">
          {faq_items}
        </div>
      </div>
    </section>

{render_booking_section(site)}
{render_contact_form_section(site, services, dark=True)}'''


def render_services_overview(site: dict, services: list) -> str:
    categories = []
    for s in services:
        if s["category"] not in categories:
            categories.append(s["category"])

    blocks = []
    for cat in categories:
        cat_services = [s for s in services if s["category"] == cat]
        cards = "\n".join(
            f'''        <article class="service-overview-card" data-stagger-item>
          <div class="service-overview-head">
            <span class="badge-pill badge-lime">{esc(s["number"])} · {esc(s["category"])}</span>
          </div>
          <h3>{esc(s["name"])}</h3>
          <p style="color:var(--muted);font-size:14px;line-height:1.7;margin:0;">{esc(s["shortDesc"])}</p>
          <div class="tools-grid">
            {"".join(f'<span class="skill-chip">{esc(t)}</span>' for t in s["tools"])}
          </div>
          <div style="margin-top:auto;padding-top:12px;border-top:1px solid var(--line-soft);display:flex;justify-content:space-between;align-items:center;gap:12px;">
            <a class="text-link" href="/services/{esc(s["slug"])}/">Full service details <span>→</span></a>
            <a class="text-link" href="/quote/">Request quote <span>↗</span></a>
          </div>
        </article>'''
            for s in cat_services
        )
        blocks.append(
            f'''    <section class="section-sm section-wrap">
      <div class="section-heading" style="margin-bottom:28px;" data-animate="fade-up">
        <div>
          <div class="eyebrow">SPECIALIST CAPABILITY</div>
          <h2 style="font-size:clamp(28px,3.4vw,40px);margin-top:10px;">{esc(cat)}</h2>
        </div>
      </div>
      <div class="services-overview-grid" data-stagger>
{cards}
      </div>
    </section>'''
        )

    return f'''    <section class="page-hero">
      <div class="section-wrap page-hero-grid">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> SERVICES OVERVIEW</div>
          <h1>8 specialist digital,<br>software &amp; <span>AI services.</span></h1>
          <p class="page-hero-lead">Built by operators who scaled cross-border brands across Amazon UK, Amazon USA and Etsy USA—combining AI engineering, custom software and measurable growth under {esc(site["company"]["legalName"])}.</p>
          <div class="page-hero-actions">
            <a class="button button-primary" href="/quote/">Get a custom quote ↗</a>
            <a class="button button-outline" href="/contact/#booking" data-open-booking>Book a free meeting</a>
          </div>
        </div>
        <div class="hero-summary-card" data-animate="scale-in">
          <div class="visual-frame" style="margin-bottom:18px;">
            <img src="/assets/visuals/services-engineering.jpg" alt="Eluxo AI, software engineering and digital growth architecture" />
          </div>
          <h3 style="margin:0 0 14px;font-size:18px;">Delivery overview</h3>
          <ul class="summary-meta-list">
            <li><span>Engagement model</span><strong>Custom scoped per project</strong></li>
            <li><span>Discovery call</span><strong>Free 30–60 min consultation</strong></li>
            <li><span>Markets served</span><strong>UK, USA &amp; Worldwide</strong></li>
            <li><span>Operating company</span><strong>Shazram Limited (UK)</strong></li>
          </ul>
        </div>
      </div>
    </section>
{chr(10).join(blocks)}
{render_consultation_strip(site)}'''


def render_service_detail(site: dict, service: dict, services: list, projects: list) -> str:
    company = site["company"]
    benefits_li = "\n              ".join(f'<li>{esc(b)}</li>' for b in service["benefits"])
    deliverables_li = "\n              ".join(f'<li>{esc(d)}</li>' for d in service["deliverables"])
    tools_html = "\n            ".join(f'<span class="tool-pill">{esc(t)}</span>' for t in service["tools"])
    overview_html = "\n          ".join(
        f'<p style="font-size:15px;line-height:1.8;color:var(--ink-2);">{esc(p)}</p>' for p in service["overview"]
    )
    who_li = "\n              ".join(f'<li>{esc(w)}</li>' for w in service.get("whoItsFor", []))
    timeline_html = "\n          ".join(
        f'''<div class="timeline-step" data-timeline-step>
            <div class="timeline-dot">{esc(st["number"])}</div>
            <div class="timeline-card">
              <h3>{esc(st["title"])}</h3>
              <p>{esc(st["summary"])}</p>
            </div>
          </div>'''
        for st in site["processSteps"]
    )
    faqs_html = "\n          ".join(
        f'''<details>
            <summary>{esc(f["q"])}<span>+</span></summary>
            <p>{esc(f["a"])}</p>
          </details>'''
        for f in service.get("faqs", [])
    )

    related_projects = "\n        ".join(
        f'''<article class="project-card" data-stagger-item>
          <div class="project-thumb">{render_project_visual(p)}</div>
          <div class="project-body">
            <div class="project-badges">
              <span class="badge-pill badge-concept-light">{esc(p.get("badge", "Project"))}</span>
              <span class="badge-pill badge-lime">{esc(p["category"])}</span>
            </div>
            <h3>{esc(p["title"])}</h3>
            <p>{esc(p["summary"])}</p>
            <div class="project-footer">
              <a class="text-link" href="/portfolio/{esc(p["slug"])}/">View details <span>→</span></a>
            </div>
          </div>
        </article>'''
        for p in projects[:4]
    )

    other_services = "\n            ".join(
        f'<li><a class="text-link" href="/services/{esc(s["slug"])}/">{esc(s["name"])} <span>→</span></a></li>'
        for s in services
        if s["slug"] != service["slug"]
    )

    return f'''    <section class="page-hero page-hero-dark">
      <div class="section-wrap page-hero-grid">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> {esc(service["number"])} · {esc(service["category"])}</div>
          <h1>{esc(service["name"])}<span>.</span></h1>
          <p class="page-hero-lead">{esc(service["heroLead"])}</p>
          <div class="page-hero-actions">
            <a class="button button-primary" href="/quote/">Request a quote ↗</a>
            <a class="button button-outline-light" href="{esc(company["whatsappHref"])}" target="_blank" rel="noopener noreferrer">Discuss on WhatsApp</a>
          </div>
        </div>
        <div class="hero-summary-card" data-animate="scale-in">
          <span class="badge-pill badge-concept" style="margin-bottom:14px;">Delivery &amp; Stack</span>
          <ul class="summary-meta-list">
            <li><span>Category</span><strong>{esc(service["category"])}</strong></li>
            <li><span>Engagement</span><strong>Tailored written scope</strong></li>
            <li><span>Primary tools</span><strong>{esc(", ".join(service["tools"][:3]))}</strong></li>
            <li><span>UK provider</span><strong>{esc(company["legalName"])}</strong></li>
          </ul>
        </div>
      </div>
    </section>

    <section class="section section-wrap">
      <div class="service-detail-layout">
        <div>
          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">DETAILED OVERVIEW</div>
            <h2>How we deliver {esc(service["name"])}</h2>
            {overview_html}
          </div>

          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">IDEAL FIT</div>
            <h2>Who this service is built for</h2>
            <ul class="check-list">
              {who_li}
            </ul>
          </div>

          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">COMMERCIAL BENEFITS</div>
            <h2>Key outcomes for your business</h2>
            <ul class="check-list">
              {benefits_li}
            </ul>
          </div>

          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">SCOPE &amp; DELIVERABLES</div>
            <h2>What is included</h2>
            <ul class="check-list">
              {deliverables_li}
            </ul>
          </div>
        </div>

        <aside>
          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">TECHNOLOGIES &amp; TOOLS</div>
            <h3>Core stack used</h3>
            <div class="tools-grid">
              {tools_html}
            </div>
          </div>

          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">NEXT STEP</div>
            <h3>Scoped to your workflow</h3>
            <p style="font-size:14px;color:var(--muted);">Every engagement begins with a free 30–60 minute consultation and a clear written project scope before work commences.</p>
            <div style="display:grid;gap:10px;margin-top:16px;">
              <a class="button button-primary" href="/quote/">Scope this service ↗</a>
              <a class="button button-outline" href="/contact/#booking" data-open-booking>Book a free meeting</a>
            </div>
          </div>

          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">OTHER SERVICES</div>
            <h3>Explore more capabilities</h3>
            <ul style="list-style:none;padding:0;margin:0;display:grid;gap:10px;">
              {other_services}
            </ul>
          </div>
        </aside>
      </div>
    </section>

    <section class="process-section">
      <div class="section-wrap section">
        <div class="section-heading" data-animate="fade-up">
          <div>
            <div class="eyebrow">DELIVERY TIMELINE</div>
            <h2>Structured from<br><span>brief to launch.</span></h2>
          </div>
          <p>Our 4-step workflow ensures every {esc(service["name"].lower())} engagement stays transparent, tested and aligned with your goals.</p>
        </div>
        <div class="timeline-wrapper" data-timeline>
          <div class="timeline-track" aria-hidden="true"><div class="timeline-track-fill" data-timeline-line></div></div>
          {timeline_html}
        </div>
      </div>
    </section>

    <section class="section section-wrap">
      <div class="section-heading" data-animate="fade-up">
        <div>
          <div class="eyebrow">ARCHITECTURAL EXAMPLES</div>
          <h2>Related concept<br><span>projects.</span></h2>
        </div>
        <p>Non-client Concept Projects illustrating our system architecture. Verified client case studies will be added as permissions allow.</p>
      </div>
      <div class="projects-grid" data-stagger>
        {related_projects}
      </div>
    </section>

    <section class="faq-section">
      <div class="section-wrap section faq-layout">
        <div data-animate="fade-up">
          <div class="eyebrow">SERVICE FAQS</div>
          <h2>{esc(service["name"])}<br><span>questions.</span></h2>
          <p>Answers specific to how Eluxo delivers {esc(service["name"].lower())} for UK, US and international teams.</p>
        </div>
        <div class="faq-list" data-animate="fade-up">
          {faqs_html}
        </div>
      </div>
    </section>

{render_consultation_strip(site)}'''


def render_team_index(site: dict, team: list) -> str:
    founder = next((m for m in team if m.get("messageBody")), None)
    founder_section = ""
    if founder:
        paragraphs = "\n            ".join(f"<p>{esc(p)}</p>" for p in founder["messageBody"])
        founder_section = f'''    <section class="section founder-spotlight">
      <div class="section-wrap">
        <div class="founder-card" data-animate="fade-up">
          <div class="founder-media">
            <img class="founder-photo" src="{esc(founder["photo"])}" alt="{esc(founder["name"])}, {esc(founder["role"])}" />
            <div class="founder-meta">
              <h3>{esc(founder["name"])}</h3>
              <p>{esc(founder["role"])}</p>
            </div>
          </div>
          <div class="founder-copy">
            <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> LEADERSHIP MESSAGE</div>
            <h2>{esc(founder["messageTitle"])}</h2>
            {paragraphs}
            <div class="founder-signoff">
              <div>
                <strong style="display:block;font-size:15px;color:var(--ink);">{esc(founder["name"].upper())}</strong>
                <span style="font-size:13px;color:var(--muted);">{esc(founder["messageSignoff"])}</span>
              </div>
              <a class="button button-outline" href="/team/{esc(founder["slug"])}/">View Founder Profile →</a>
            </div>
          </div>
        </div>
      </div>
    </section>'''

    team_carousel_html = render_team_carousel(team)
    return f'''    <section class="page-hero">
      <div class="section-wrap">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> OUR TEAM</div>
          <h1>The specialists behind<br><span>Eluxo.</span></h1>
          <p class="page-hero-lead">A multidisciplinary team uniting software engineering, AI automation, digital marketing, marketplace growth and business development under {esc(site["company"]["legalName"])} (UK).</p>
        </div>
      </div>
    </section>

{founder_section}

    <section class="section section-wrap">
      <div class="section-heading" data-animate="fade-up">
        <div>
          <div class="eyebrow">TEAM DIRECTORY</div>
          <h2>Meet our core<br><span>members.</span></h2>
        </div>
        <p>Select any team member card to view their dedicated profile page, core skills and verified links.</p>
      </div>
{team_carousel_html}
    </section>

{render_consultation_strip(site)}'''


def render_team_profile(site: dict, member: dict, projects: list) -> str:
    photo = member.get("photo")
    if photo:
        avatar = f'<img src="{esc(photo)}" alt="{esc(member["name"])}, {esc(member["role"])}" />'
    else:
        avatar = f'<div class="team-initials" style="width:128px;height:128px;font-size:44px;" aria-hidden="true">{esc(member.get("initials", "EL"))}</div>'

    action_buttons = []
    if member.get("linkedin"):
        action_buttons.append(
            f'<a class="button button-primary" href="{esc(member["linkedin"])}" target="_blank" rel="noopener noreferrer">LinkedIn Profile ↗</a>'
        )
    if member.get("portfolio"):
        action_buttons.append(
            f'<a class="button button-primary" href="{esc(member["portfolio"])}" target="_blank" rel="noopener noreferrer">View Portfolio ↗</a>'
        )
    if member.get("github"):
        action_buttons.append(
            f'<a class="button button-outline-light" href="{esc(member["github"])}" target="_blank" rel="noopener noreferrer">GitHub ↗</a>'
        )
    if member.get("email"):
        action_buttons.append(
            f'<a class="button button-outline-light" href="mailto:{esc(member["email"])}">Email {esc(member["email"])}</a>'
        )
    if member.get("whatsapp"):
        wa_href = normalize_pk_whatsapp(member["whatsapp"])
        if wa_href:
            action_buttons.append(
                f'<a class="button whatsapp-cta" href="{esc(wa_href)}" target="_blank" rel="noopener noreferrer">WhatsApp ({esc(member["whatsapp"])}) ↗</a>'
            )

    actions_html = f'<div class="page-hero-actions">{"".join(action_buttons)}</div>' if action_buttons else ""

    main_blocks = []
    if member.get("messageBody"):
        paras = "\n          ".join(f"<p>{esc(p)}</p>" for p in member["messageBody"])
        main_blocks.append(
            f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">FOUNDER'S MESSAGE</div>
          <h2>{esc(member.get("messageTitle") or "Leadership Note")}</h2>
          {paras}
        </div>'''
        )

    if member.get("background"):
        main_blocks.append(
            f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">BACKGROUND</div>
          <h2>Background</h2>
          <p>{esc(member["background"])}</p>
        </div>'''
        )

    if member.get("experience"):
        exp_items = "\n          ".join(f"<li>{esc(item)}</li>" for item in member["experience"])
        main_blocks.append(
            f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">EXPERIENCE</div>
          <h2>Experience</h2>
          <ul class="check-list">{exp_items}</ul>
        </div>'''
        )

    if member.get("education"):
        edu_items = "\n          ".join(f"<li>{esc(item)}</li>" for item in member["education"])
        main_blocks.append(
            f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">EDUCATION</div>
          <h2>Education</h2>
          <ul class="check-list">{edu_items}</ul>
        </div>'''
        )

    if member.get("certifications"):
        cert_items = "\n          ".join(f"<li>{esc(item)}</li>" for item in member["certifications"])
        main_blocks.append(
            f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">CERTIFICATIONS</div>
          <h2>Certifications</h2>
          <ul class="check-list">{cert_items}</ul>
        </div>'''
        )

    member_projects = [p for p in projects if member["slug"] in (p.get("teamMembers") or [])]
    if member_projects:
        proj_links = "\n          ".join(
            f'<li><a class="text-link" href="/portfolio/{esc(p["slug"])}/">{esc(p["title"])} ({esc(p["category"])}) <span>→</span></a>{" · <a href=\"" + esc(p["videoUrl"]) + "\" target=\"_blank\" rel=\"noopener noreferrer\" style=\"font-size:12px;font-weight:700;color:var(--lime-text);text-decoration:underline;\">▶ Video Demo ↗</a>" if p.get("videoUrl") else ""}</li>'
            for p in member_projects
        )
        main_blocks.append(
            f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">PROJECTS</div>
          <h2>Projects contributed to</h2>
          <ul style="list-style:none;padding:0;margin:0;display:grid;gap:12px;">{proj_links}</ul>
        </div>'''
        )

    if not main_blocks:
        main_blocks.append(
            f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">ROLE OVERVIEW</div>
          <h2>{esc(member["role"])}</h2>
          <p>{esc(member["shortBio"])}</p>
        </div>'''
        )

    sidebar_blocks = []
    if member.get("skills"):
        chips = "\n            ".join(f'<span class="skill-chip">{esc(sk)}</span>' for sk in member["skills"])
        sidebar_blocks.append(
            f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">CORE FOCUS</div>
          <h3>Specialisms</h3>
          <div class="skill-chips">
            {chips}
          </div>
        </div>'''
        )

    sidebar_blocks.append(
        f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">WORK WITH ELUXO</div>
          <h3>Start a project</h3>
          <p style="font-size:14px;color:var(--muted);">Looking to collaborate with {esc(member["name"])} and the Eluxo team? Send your project details for a prompt UK response.</p>
          <div style="display:grid;gap:10px;margin-top:16px;">
            <a class="button button-primary" href="/quote/">Request a quote ↗</a>
            <a class="button button-outline" href="/team/">← Back to all team members</a>
          </div>
        </div>'''
    )

    return f'''    <section class="page-hero page-hero-dark">
      <div class="section-wrap profile-hero-grid">
        <div class="profile-avatar-box" data-animate="scale-in">
          {avatar}
        </div>
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> {esc(member["role"])}</div>
          <h1>{esc(member["name"])}<span>.</span></h1>
          <p class="page-hero-lead">{esc(member["shortBio"])}</p>
          {actions_html}
        </div>
      </div>
    </section>

    <section class="section section-wrap">
      <div class="profile-content-grid">
        <div>
{chr(10).join(main_blocks)}
        </div>
        <aside>
{chr(10).join(sidebar_blocks)}
        </aside>
      </div>
    </section>'''


def render_portfolio_index(site: dict, projects: list) -> str:
    categories = []
    for p in projects:
        if p["category"] not in categories:
            categories.append(p["category"])

    filter_buttons = ['<button class="filter-btn is-active" type="button" data-filter-btn="all" aria-pressed="true">All</button>']
    for cat in categories:
        filter_buttons.append(
            f'<button class="filter-btn" type="button" data-filter-btn="{esc(cat)}" aria-pressed="false">{esc(cat)}</button>'
        )

    cards_list = []
    for p in projects:
        video_url = p.get("videoUrl", "")
        preview_url = get_drive_preview_url(video_url)
        video_btn = (
            f'<button class="video-demo-btn" type="button" data-open-video data-video-url="{esc(video_url)}" data-video-embed="{esc(preview_url)}" data-video-title="{esc(p["title"])}">▶ Watch Demo</button>'
            if video_url
            else f'<span style="font-size:12px;color:var(--muted);">{esc(p["client"])}</span>'
        )
        cards_list.append(
            f'''        <article class="project-card" data-project-card data-category="{esc(p["category"])}" data-stagger-item>
          <a class="project-thumb" href="/portfolio/{esc(p["slug"])}/" aria-label="View {esc(p["title"])}">
            {render_project_visual(p)}
          </a>
          <div class="project-body">
            <div class="project-badges">
              <span class="badge-pill {"badge-concept-light" if p.get("isConcept") else "badge-dark"}">{esc(p.get("badge", "Project"))}</span>
              <span class="badge-pill badge-lime">{esc(p["category"])}</span>
            </div>
            <h3><a href="/portfolio/{esc(p["slug"])}/">{esc(p["title"])}</a></h3>
            <p>{esc(p["summary"])}</p>
            <div class="project-tech">
              {"".join(f'<span>{esc(t)}</span>' for t in p["technologies"][:5])}
            </div>
            <div class="project-footer">
              {video_btn}
              <a class="text-link" href="/portfolio/{esc(p["slug"])}/">View case study <span>→</span></a>
            </div>
          </div>
        </article>'''
        )
    cards_html = "\n".join(cards_list)

    return f'''    <section class="page-hero">
      <div class="section-wrap">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> PORTFOLIO, AI BOTS &amp; SYSTEMS</div>
          <h1>AI platforms, bots &amp;<br><span>full-stack builds.</span></h1>
          <p class="page-hero-lead">Explore our live AI assistants, multi-model platforms, B2B food distribution apps, real-time collaboration tools and e-commerce builds—complete with video walkthroughs and engineering case studies.</p>
        </div>
      </div>
    </section>

    <section class="section section-wrap">
      <div class="filter-bar" role="group" aria-label="Filter projects by category">
        {" ".join(filter_buttons)}
      </div>
      <div class="projects-grid" data-stagger>
{cards_html}
      </div>
      <div class="profile-card" style="margin-top:36px;background:var(--paper);" data-animate="fade-up">
        <h3 style="margin-bottom:8px;">Want a live walkthrough of any system?</h3>
        <p style="margin-bottom:16px;color:var(--muted);">Book a free 30–60 minute consultation on our calendar and our team will walk you through how these AI platforms, bots and software architectures can be tailored to your business.</p>
        <a class="button button-primary" href="/contact/#booking" data-open-booking>Book a free meeting ↗</a>
      </div>
    </section>

{render_consultation_strip(site)}'''


def render_project_detail(site: dict, project: dict, team: list) -> str:
    team_map = {m["slug"]: m for m in team}
    contributors = [team_map[slug] for slug in project.get("teamMembers", []) if slug in team_map]

    tech_pills = "\n            ".join(f'<span class="tool-pill">{esc(t)}</span>' for t in project["technologies"])
    results_li = "\n            ".join(f'<li>{esc(r)}</li>' for r in project["results"])

    video_url = project.get("videoUrl", "")
    preview_url = get_drive_preview_url(video_url)

    actions = []
    if video_url:
        actions.append(
            f'<a class="button button-primary" href="{esc(video_url)}" target="_blank" rel="noopener noreferrer">▶ Watch Video Demo ↗</a>'
        )
        actions.append(
            '<a class="button button-outline-light" href="#project-video">Embedded Preview ↓</a>'
        )
    if project.get("liveUrl"):
        actions.append(
            f'<a class="button button-outline-light" href="{esc(project["liveUrl"])}" target="_blank" rel="noopener noreferrer">View Portfolio Link ↗</a>'
        )
    if project.get("githubUrl"):
        actions.append(
            f'<a class="button button-outline-light" href="{esc(project["githubUrl"])}" target="_blank" rel="noopener noreferrer">GitHub Repo ↗</a>'
        )
    actions.append('<a class="button button-outline-light" href="/contact/#booking" data-open-booking>Book Free Meeting</a>')

    video_section = ""
    if video_url:
        video_section = f'''        <div class="video-embed-card" id="project-video" data-animate="scale-in">
          <div class="video-embed-head">
            <div>
              <span class="tag">VIDEO WALKTHROUGH</span>
              <h2>{esc(project.get("shortTitle") or project["title"])} Demo Video</h2>
            </div>
            <a class="button button-primary" href="{esc(video_url)}" target="_blank" rel="noopener noreferrer">Open in Google Drive ↗</a>
          </div>
          <div class="video-frame-wrap">
            <iframe src="{esc(preview_url)}" title="{esc(project["title"])} video walkthrough" allow="autoplay; fullscreen" loading="lazy" allowfullscreen></iframe>
          </div>
        </div>'''

    screenshots_section = ""
    if project.get("screenshots"):
        imgs = "\n          ".join(
            f'<img src="{esc(src)}" alt="{esc(project["title"])} screenshot" loading="lazy" />'
            for src in project["screenshots"]
        )
        screenshots_section = f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">SCREENSHOTS</div>
          <h2>Interface preview</h2>
          <div class="screenshot-gallery">
            {imgs}
          </div>
        </div>'''
    elif not video_url:
        screenshots_section = f'''        <div class="profile-card" style="padding:0;overflow:hidden;" data-animate="scale-in">
          <div style="height:300px;">{render_project_visual(project)}</div>
        </div>'''

    overview_block = ""
    if project.get("overview"):
        paras = "\n            ".join(f"<p>{esc(p)}</p>" for p in project["overview"])
        overview_block = f'''          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">OVERVIEW</div>
            <h2>About {esc(project.get("shortTitle") or project["title"])}</h2>
            {paras}
          </div>'''

    problem_points_html = ""
    if project.get("problemPoints"):
        pts = "\n              ".join(f"<li>{esc(pt)}</li>" for pt in project["problemPoints"])
        problem_points_html = f'<ul class="check-list" style="margin-top:14px;">{pts}</ul>'

    case_studies_block = ""
    if project.get("caseStudies"):
        cs_cards = []
        for cs in project["caseStudies"]:
            p_pts = "".join(f"<li>{esc(x)}</li>" for x in cs.get("problemPoints", []))
            s_pts = "".join(f"<li>{esc(x)}</li>" for x in cs.get("solutionPoints", []))
            i_pts = "".join(f"<li>{esc(x)}</li>" for x in cs.get("impact", []))
            cs_cards.append(
                f'''<article class="case-study-card">
                <div class="case-study-head">
                  <span class="badge-pill badge-lime">{esc(cs["number"])}</span>
                </div>
                <h3>{esc(cs["title"])}</h3>
                <p class="case-study-sub">{esc(cs["subtitle"])}</p>
                <div class="case-study-cols">
                  <div class="case-study-col">
                    <h4>Problem</h4>
                    <p>{esc(cs["problem"])}</p>
                    <ul>{p_pts}</ul>
                  </div>
                  <div class="case-study-col">
                    <h4>Solution</h4>
                    <p>{esc(cs["solution"])}</p>
                    <ul>{s_pts}</ul>
                  </div>
                  <div class="case-study-col">
                    <h4>Impact</h4>
                    <ul>{i_pts}</ul>
                  </div>
                </div>
              </article>'''
            )
        case_studies_block = f'''          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">ENGINEERING DEEP DIVES</div>
            <h2>System Case Studies</h2>
            <div class="case-studies-stack">
              {"".join(cs_cards)}
            </div>
          </div>'''

    features_block = ""
    if project.get("featureGroups"):
        fg_boxes = []
        for fg in project["featureGroups"]:
            items = "".join(f"<li>{esc(it)}</li>" for it in fg.get("items", []))
            fg_boxes.append(
                f'''<div class="feature-group-box">
                <h3>{esc(fg["title"])}</h3>
                <ul class="check-list">{items}</ul>
              </div>'''
            )
        features_block = f'''          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">KEY CAPABILITIES</div>
            <h2>Key Features</h2>
            <div class="feature-groups-grid">
              {"".join(fg_boxes)}
            </div>
          </div>'''

    contributions_block = ""
    if project.get("contributions"):
        contrib_li = "\n            ".join(f"<li>{esc(c)}</li>" for c in project["contributions"])
        contributions_block = f'''          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">ENGINEERING SCOPE</div>
            <h2>Key Contributions</h2>
            <ul class="check-list">
              {contrib_li}
            </ul>
          </div>'''

    highlights_sidebar = ""
    if project.get("highlights"):
        h_rows = "\n            ".join(
            f'<li><span>{esc(k)}</span><strong>{esc(v)}</strong></li>'
            for k, v in project["highlights"].items()
        )
        highlights_sidebar = f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">PROJECT HIGHLIGHTS</div>
          <h3>System Profile</h3>
          <ul class="summary-meta-list">
            {h_rows}
          </ul>
        </div>'''

    contributors_block = ""
    if contributors:
        contrib_links = "\n          ".join(
            f'<li><a class="text-link" href="/team/{esc(m["slug"])}/">{esc(m["name"])} — <small style="color:var(--muted);">{esc(m["role"])}</small> <span>→</span></a></li>'
            for m in contributors
        )
        contributors_block = f'''        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">TEAM INVOLVED</div>
          <h3>Project contributors</h3>
          <ul style="list-style:none;padding:0;margin:0;display:grid;gap:12px;">
            {contrib_links}
          </ul>
        </div>'''

    concept_notice = (
        '<span class="badge-pill badge-concept" style="margin-bottom:14px;">Concept Project · Non-Client Demo</span>'
        if project.get("isConcept")
        else ""
    )

    return f'''    <section class="page-hero page-hero-dark">
      <div class="section-wrap page-hero-grid">
        <div data-animate="fade-up">
          {concept_notice}
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> {esc(project["category"])}</div>
          <h1>{esc(project["title"])}<span>.</span></h1>
          <p class="page-hero-lead">{esc(project.get("subtitle") or project["summary"])}</p>
          <div class="page-hero-actions">
            {" ".join(actions)}
          </div>
        </div>
        <div class="hero-summary-card" data-animate="scale-in">
          <h3 style="margin:0 0 14px;font-size:18px;">Project summary</h3>
          <ul class="summary-meta-list">
            <li><span>Classification</span><strong>{esc(project.get("badge", "Project"))}</strong></li>
            <li><span>Category</span><strong>{esc(project["category"])}</strong></li>
            <li><span>Platform</span><strong>{esc(project["client"])}</strong></li>
            <li><span>Core stack</span><strong>{esc(", ".join(project["technologies"][:3]))}</strong></li>
          </ul>
        </div>
      </div>
    </section>

    <section class="section section-wrap">
      <div class="project-detail-grid">
        <div>
{video_section}
{screenshots_section}
{overview_block}
          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">THE CHALLENGE</div>
            <h2>Problem statement</h2>
            <p>{esc(project["problem"])}</p>
            {problem_points_html}
          </div>
          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">ARCHITECTURE &amp; APPROACH</div>
            <h2>Solution blueprint</h2>
            <p>{esc(project["solution"])}</p>
          </div>
{case_studies_block}
{features_block}
{contributions_block}
          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">IMPACT &amp; OUTCOMES</div>
            <h2>Key outcomes</h2>
            <ul class="check-list">
              {results_li}
            </ul>
          </div>
        </div>
        <aside>
{highlights_sidebar}
          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">TECHNOLOGIES</div>
            <h3>Tools &amp; stack</h3>
            <div class="tools-grid">
              {tech_pills}
            </div>
          </div>
{contributors_block}
          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">NEXT STEP</div>
            <h3>Need a similar system?</h3>
            <p style="font-size:14px;color:var(--muted);">Book a free 30–60 minute consultation or request a custom project scope tailored to your workflow.</p>
            <div style="display:grid;gap:10px;margin-top:16px;">
              <a class="button button-primary" href="/contact/#booking" data-open-booking>Book a free meeting ↗</a>
              <a class="button button-outline" href="/portfolio/">← Back to portfolio</a>
            </div>
          </div>
        </aside>
      </div>
    </section>'''


def render_about_body(site: dict, team: list) -> str:
    company = site["company"]
    about = site["about"]
    story_html = "\n          ".join(f'<p style="font-size:15px;line-height:1.85;color:var(--ink-2);">{esc(p)}</p>' for p in about["storyParagraphs"])
    values_html = "\n        ".join(
        f'''<article class="value-card" data-stagger-item>
          <span>{esc(v["number"])}</span>
          <h3>{esc(v["title"])}</h3>
          <p>{esc(v["description"])}</p>
        </article>'''
        for v in about["values"]
    )
    founder = next((m for m in team if m.get("messageBody")), None)
    founder_excerpt = ""
    if founder:
        paras = "\n            ".join(f"<p>{esc(p)}</p>" for p in founder["messageBody"])
        founder_excerpt = f'''    <section class="section founder-spotlight">
      <div class="section-wrap">
        <div class="founder-card" data-animate="fade-up">
          <div class="founder-media">
            <img class="founder-photo" src="{esc(founder["photo"])}" alt="{esc(founder["name"])}, {esc(founder["role"])}" loading="lazy" />
            <div class="founder-meta">
              <h3>{esc(founder["name"])}</h3>
              <p>{esc(founder["role"])}</p>
            </div>
          </div>
          <div class="founder-copy">
            <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> MESSAGE FROM THE CEO &amp; FOUNDER</div>
            <h2>{esc(founder["messageTitle"])}</h2>
            {paras}
            <div class="founder-signoff">
              <div>
                <strong style="display:block;font-size:15px;color:var(--ink);">{esc(founder["name"].upper())}</strong>
                <span style="font-size:13px;color:var(--muted);">{esc(founder["messageSignoff"])}</span>
              </div>
              <a class="button button-outline" href="/team/">Meet the full team →</a>
            </div>
          </div>
        </div>
      </div>
    </section>'''

    journey_steps = "\n        ".join(
        f'''<div class="timeline-step" data-timeline-step>
          <div class="timeline-dot">{esc(str(idx + 1).zfill(2))}</div>
          <div class="timeline-card">
            <span class="badge-pill badge-lime" style="margin-bottom:8px;">{esc(item["year"])}</span>
            <h3>{esc(item["title"])}</h3>
            <p>{esc(item["description"])}</p>
          </div>
        </div>'''
        for idx, item in enumerate(site.get("journeyTimeline", []))
    )

    return f'''    <section class="page-hero">
      <div class="section-wrap page-hero-grid">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> ABOUT ELUXO &amp; SHAZRAM LIMITED</div>
          <h1>Operator-built<br>technology <span>from the UK.</span></h1>
          <p class="page-hero-lead">{esc(about["storyHeading"])}</p>
          <div class="page-hero-actions">
            <a class="button button-primary" href="/team/">Meet our team →</a>
            <a class="button button-outline" href="/quote/">Discuss a project</a>
          </div>
        </div>
        <div class="hero-summary-card" data-animate="scale-in">
          <div class="visual-frame" style="margin-bottom:18px;">
            <img src="/assets/visuals/about-operations.jpg" alt="Global UK and US digital commerce and automation network" />
          </div>
          <span class="badge-pill badge-lime" style="margin-bottom:14px;">UK Registered Entity</span>
          <ul class="summary-meta-list">
            <li><span>Legal company</span><strong>{esc(company["legalName"])}</strong></li>
            <li><span>Companies House No.</span><strong>{esc(company["companyNumber"])}</strong></li>
            <li><span>Incorporated</span><strong>{esc(company["incorporated"])}</strong></li>
            <li><span>Eluxo UK Brand</span><strong>Registered {esc(company["trademarkYear"])}</strong></li>
            <li><span>Registered office</span><strong>55 Loates Lane, Watford, WD17 2PA</strong></li>
            <li><span>Sub-office (Pakistan)</span><strong>{esc(company["pakistanOffice"])}</strong></li>
          </ul>
        </div>
      </div>
    </section>

    <section class="section section-wrap">
      <div class="profile-content-grid">
        <div class="profile-card" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:10px;">OUR STORY</div>
          <h2>{esc(about["storyHeading"])}</h2>
          {story_html}
        </div>
        <aside>
          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">OFFICES</div>
            <h3>UK &amp; Pakistan Offices</h3>
            <p style="font-size:14px;color:var(--muted);line-height:1.75;">
              <strong>{esc(company["legalName"])}</strong><br>
              Company Number: {esc(company["companyNumber"])}<br>
              <strong>UK Registered Office:</strong> {esc(company["registeredOffice"])}<br>
              <strong>Sub-Office (Pakistan):</strong> {esc(company["pakistanOffice"])}<br>
              Hours: {esc(company["businessHours"])}
            </p>
          </div>
          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">ACTIVE MARKETPLACES</div>
            <h3>Cross-Border Background</h3>
            <ul class="check-list">
              <li>Amazon UK operations</li>
              <li>Amazon USA operations</li>
              <li>Etsy USA operations</li>
            </ul>
          </div>
        </aside>
      </div>
    </section>

    <section class="process-section">
      <div class="section-wrap section">
        <div class="section-heading" data-animate="fade-up">
          <div>
            <div class="eyebrow">COMPANY EVOLUTION</div>
            <h2>From 2022 to<br><span>AI-first execution.</span></h2>
          </div>
          <p>How Shazram Limited evolved from international marketplace commerce into a dedicated AI, software and digital growth partner.</p>
        </div>
        <div class="timeline-wrapper" data-timeline>
          <div class="timeline-track" aria-hidden="true"><div class="timeline-track-fill" data-timeline-line></div></div>
          {journey_steps}
        </div>
      </div>
    </section>

{founder_excerpt}

    <section class="section section-wrap">
      <div class="two-col-grid" data-stagger>
        <article class="profile-card" style="background:var(--ink);color:var(--white);border-color:var(--ink);" data-stagger-item>
          <div class="eyebrow" style="color:var(--lime);margin-bottom:10px;">OUR MISSION</div>
          <h2 style="color:var(--white);">Eliminate friction.<br><span style="color:var(--lime);">Scale faster.</span></h2>
          <p style="color:var(--text-light);margin:0;">{esc(about["mission"])}</p>
        </article>
        <article class="profile-card" data-stagger-item>
          <div class="eyebrow" style="margin-bottom:10px;">OUR VISION</div>
          <h2>Where we are headed</h2>
          <p style="margin:0;">{esc(about["vision"])}</p>
        </article>
      </div>
    </section>

    <section class="process-section">
      <div class="section-wrap section">
        <div class="section-heading" data-animate="fade-up">
          <div>
            <div class="eyebrow">CORE VALUES</div>
            <h2>Principles behind<br><span>every build.</span></h2>
          </div>
          <p>Four operating commitments guiding our engineering, automation and growth work.</p>
        </div>
        <div class="values-grid" data-stagger>
          {values_html}
        </div>
      </div>
    </section>

{render_consultation_strip(site)}'''


def render_process_body(site: dict) -> str:
    timeline_steps = "\n        ".join(
        f'''<div class="timeline-step" data-timeline-step>
          <div class="timeline-dot">{esc(s["number"])}</div>
          <div class="timeline-card">
            <h3>{esc(s["title"])} — {esc(s["summary"])}</h3>
            <p>{esc(s["details"])}</p>
          </div>
        </div>'''
        for s in site["processSteps"]
    )
    return f'''    <section class="page-hero">
      <div class="section-wrap">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> OUR DELIVERY PROCESS</div>
          <h1>Clear steps from<br><span>idea to live ROI.</span></h1>
          <p class="page-hero-lead">We run every software, AI automation and digital growth project through a four-stage framework built for clarity, fast feedback and zero guesswork.</p>
        </div>
      </div>
    </section>

    <section class="section section-wrap">
      <div class="timeline-wrapper" data-timeline>
        <div class="timeline-track" aria-hidden="true"><div class="timeline-track-fill" data-timeline-line></div></div>
        {timeline_steps}
      </div>
    </section>

    <section class="process-section">
      <div class="section-wrap section">
        <div class="section-heading" data-animate="fade-up">
          <div>
            <div class="eyebrow">DELIVERY STANDARDS</div>
            <h2>How we protect<br><span>quality &amp; trust.</span></h2>
          </div>
          <p>Practical engineering safeguards built into every Shazram Limited / Eluxo engagement.</p>
        </div>
        <div class="values-grid" data-stagger>
          <article class="value-card" data-stagger-item>
            <span>01</span>
            <h3>UK Business Hours Alignment</h3>
            <p>Meetings, sprint reviews and direct WhatsApp or email check-ins operate smoothly around UK GMT/BST working hours ({esc(site["company"]["businessHours"])}).</p>
          </article>
          <article class="value-card" data-stagger-item>
            <span>02</span>
            <h3>Human-in-the-Loop AI Safeguards</h3>
            <p>AI workflows include validation checks, clear fallback routing and human escalation triggers so automated actions remain accurate and brand-safe.</p>
          </article>
          <article class="value-card" data-stagger-item>
            <span>03</span>
            <h3>Full Asset &amp; Code Ownership</h3>
            <p>Custom websites, applications, ad accounts and tracking setups belong to you upon completion, backed by clean handover notes.</p>
          </article>
          <article class="value-card" data-stagger-item>
            <span>04</span>
            <h3>UK GDPR &amp; Security Minded</h3>
            <p>Forms include spam protection, server-side validation and explicit UK GDPR consent, with minimal data retention by design.</p>
          </article>
        </div>
      </div>
    </section>

{render_consultation_strip(site)}'''


def render_faq_body(site: dict) -> str:
    categories = []
    for f in site["faqs"]:
        if f["category"] not in categories:
            categories.append(f["category"])

    blocks = []
    for cat in categories:
        items = "\n          ".join(
            f'''<details>
            <summary>{esc(f["q"])}<span>+</span></summary>
            <p>{esc(f["a"])}</p>
          </details>'''
            for f in site["faqs"]
            if f["category"] == cat
        )
        blocks.append(
            f'''    <section class="section-sm section-wrap">
      <div class="faq-layout">
        <div data-animate="fade-up">
          <div class="eyebrow">CATEGORY</div>
          <h2 style="font-size:clamp(26px,3vw,36px);margin-top:10px;">{esc(cat)}</h2>
        </div>
        <div class="faq-list" data-animate="fade-up">
          {items}
        </div>
      </div>
    </section>'''
        )

    return f'''    <section class="page-hero">
      <div class="section-wrap">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> FREQUENTLY ASKED QUESTIONS</div>
          <h1>Clear answers,<br><span>no jargon.</span></h1>
          <p class="page-hero-lead">Answers about working with Eluxo and Shazram Limited (UK), our AI safeguards, project scoping, ownership and ongoing support.</p>
        </div>
      </div>
    </section>
{chr(10).join(blocks)}
{render_consultation_strip(site)}'''


def render_careers_body(site: dict) -> str:
    company = site["company"]
    return f'''    <section class="page-hero">
      <div class="section-wrap">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> CAREERS AT ELUXO</div>
          <h1>Build practical systems<br><span>with us.</span></h1>
          <p class="page-hero-lead">We do not have fixed advertised vacancies open right now, but we welcome speculative applications from thoughtful software engineers, AI automation builders, SEO specialists and digital marketers.</p>
        </div>
      </div>
    </section>

    <section class="section section-wrap">
      <div class="profile-content-grid">
        <div>
          <form class="contact-form form-surface" action="/api/contact" method="post" data-eluxo-form="careers" data-redirect-thank-you="true" novalidate data-animate="fade-up">
            <div class="eyebrow">SPECULATIVE APPLICATION</div>
            <h2 style="font-size:28px;margin:6px 0 4px;">Introduce yourself</h2>
            <p style="font-size:14px;color:var(--muted);margin-bottom:8px;">Share your strongest work—GitHub, live systems, campaigns or case notes.</p>
            <div class="hp-field" aria-hidden="true">
              <label>Website <input type="text" name="website_url" tabindex="-1" autocomplete="off" /></label>
            </div>
            <div class="form-row">
              <label>Full name <input name="name" required placeholder="Your name" autocomplete="name" /></label>
              <label>Email address <input name="email" type="email" required placeholder="you@example.com" autocomplete="email" /></label>
            </div>
            <div class="form-row">
              <label>Area of expertise
                <select name="role" required>
                  <option value="" disabled selected>Select discipline</option>
                  <option>Software / Web Development</option>
                  <option>AI Integration / Automation (n8n / LLM)</option>
                  <option>Mobile App Development</option>
                  <option>SEO / Digital Marketing</option>
                  <option>Marketplace / E-Commerce Growth</option>
                  <option>Business Development</option>
                </select>
              </label>
              <label>Location &amp; timezone <input name="location" required placeholder="e.g. UK / Pakistan (GMT+5)" /></label>
            </div>
            <label>Portfolio, GitHub or LinkedIn URL <input name="portfolio_url" type="url" placeholder="https://..." /></label>
            <label>Tell us about what you have built or grown <textarea name="message" rows="4" required placeholder="Briefly share your background, tools and links to work you're proud of."></textarea></label>
            <label class="gdpr-check">
              <input type="checkbox" name="gdpr_consent" required />
              <span>I consent to {esc(company["name"])} ({esc(company["legalName"])}) reviewing my application details under the <a href="/privacy-policy/">Privacy Policy</a>.</span>
            </label>
            <button class="button button-primary submit-button" type="submit">Submit application <span>↗</span></button>
            <div class="form-status" role="status" aria-live="polite"></div>
          </form>
        </div>

        <aside>
          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">HOW WE WORK</div>
            <h3>Operator culture</h3>
            <ul class="check-list">
              <li>Remote-first collaboration aligned with UK business hours</li>
              <li>Focus on shipped outcomes, clean code and measurable ROI</li>
              <li>Cross-functional team covering engineering, AI and growth</li>
            </ul>
          </div>
          <div class="profile-card" data-animate="fade-up">
            <div class="eyebrow" style="margin-bottom:10px;">WHAT WE VALUE</div>
            <h3>Disciplines we collaborate with</h3>
            <div class="skill-chips">
              <span class="skill-chip">Next.js / React</span>
              <span class="skill-chip">Node.js / Python</span>
              <span class="skill-chip">n8n &amp; LLM Workflows</span>
              <span class="skill-chip">ERP Systems</span>
              <span class="skill-chip">Technical SEO</span>
              <span class="skill-chip">Google &amp; Meta Ads</span>
              <span class="skill-chip">eBay / Amazon Growth</span>
            </div>
          </div>
        </aside>
      </div>
    </section>'''


def render_contact_body(site: dict, services: list) -> str:
    company = site["company"]
    return f'''    <section class="page-hero">
      <div class="section-wrap">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> CONTACT ELUXO</div>
          <h1>Let's discuss your<br><span>next system.</span></h1>
          <p class="page-hero-lead">Reach {esc(company["name"])} ({esc(company["legalName"])}) by form, email or WhatsApp. We respond within one UK working day.</p>
        </div>
      </div>
    </section>

    <section class="section-sm section-wrap">
      <div class="contact-cards-grid" data-stagger>
        <div class="info-card" data-stagger-item>
          <h3>Email</h3>
          <p><a href="mailto:{esc(company["email"])}">{esc(company["email"])}</a></p>
          <p style="margin-top:6px;">For project briefs, proposals and general enquiries.</p>
        </div>
        <div class="info-card" data-stagger-item>
          <h3>UK Phone &amp; WhatsApp</h3>
          <p><a href="{esc(company["phoneHref"])}">{esc(company["phone"])}</a></p>
          <p style="margin-top:6px;"><a href="{esc(company["whatsappHref"])}" target="_blank" rel="noopener noreferrer">Open WhatsApp chat ↗</a></p>
        </div>
        <div class="info-card" data-stagger-item>
          <h3>Registered UK Office</h3>
          <p>{esc(company["legalName"])} (Co. No. {esc(company["companyNumber"])})</p>
          <p>{esc(company["registeredOffice"])}</p>
          <p style="margin-top:6px;">{esc(company["businessHours"])}</p>
        </div>
        <div class="info-card" data-stagger-item>
          <h3>Sub-Office (Pakistan)</h3>
          <p>{esc(company["pakistanOffice"])}</p>
          <p style="margin-top:6px;">Regional operations &amp; engineering office.</p>
        </div>
      </div>

      <div class="values-grid" data-stagger>
        <article class="value-card" data-stagger-item>
          <span>STEP 01 · WITHIN 1 WORKING DAY</span>
          <h3>Direct specialist review</h3>
          <p>Your enquiry is reviewed directly by our UK-aligned engineering or growth lead—never an automated ticket queue.</p>
        </article>
        <article class="value-card" data-stagger-item>
          <span>STEP 02 · DISCOVERY &amp; PROPOSAL</span>
          <h3>Clear written project scope</h3>
          <p>Book a free 30–60 minute consultation on our calendar below, then receive a clear written scope, timeline and milestone plan.</p>
        </article>
      </div>
    </section>

{render_booking_section(site)}
{render_contact_form_section(site, services, dark=True)}'''


def render_quote_body(site: dict, services: list) -> str:
    company = site["company"]
    service_choices = "\n              ".join(
        f'''<label class="choice-option">
                <input type="radio" name="service" value="{esc(s["name"])}" required />
                <span><strong>{esc(s["name"])}</strong><br><small style="color:var(--muted);">{esc(s["navDesc"])}</small></span>
              </label>'''
        for s in services
    )
    return f'''    <section class="page-hero">
      <div class="section-wrap">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> PROJECT SCOPING WIZARD</div>
          <h1>Scope your project<br>in <span>3 quick steps.</span></h1>
          <p class="page-hero-lead">Tell us what you want to build, integrate or grow. We will respond with a tailored project proposal within one UK working day.</p>
        </div>
      </div>
    </section>

    <section class="section section-wrap">
      <div class="quote-wizard" data-quote-wizard data-animate="fade-up">
        <div class="wizard-progress">
          <div class="wizard-step-pill is-active" data-wizard-pill>1. Select Service</div>
          <div class="wizard-step-pill" data-wizard-pill>2. Scope &amp; Timeline</div>
          <div class="wizard-step-pill" data-wizard-pill>3. Your Contact Details</div>
        </div>

        <form class="contact-form" style="padding:0;border:0;" action="/api/contact" method="post" data-eluxo-form="quote" data-redirect-thank-you="true" novalidate>
          <div class="hp-field" aria-hidden="true">
            <label>Website <input type="text" name="website_url" tabindex="-1" autocomplete="off" /></label>
          </div>

          <div class="wizard-panel" data-wizard-panel>
            <h2 style="font-size:24px;margin:0 0 12px;">Which primary service do you need?</h2>
            <div class="choice-grid">
              {service_choices}
            </div>
            <div class="wizard-nav">
              <span style="font-size:12px;color:var(--muted);">Step 1 of 3</span>
              <button class="button button-primary" type="button" data-wizard-next>Next: Scope &amp; Timeline →</button>
            </div>
          </div>

          <div class="wizard-panel" data-wizard-panel hidden>
            <h2 style="font-size:24px;margin:0 0 12px;">Project scale, timeline &amp; goals</h2>
            <div class="form-row">
              <label>Project scale
                <select name="budget" required>
                  <option value="" disabled selected>Select project scale</option>
                  <option>Focused single workflow / AI bot</option>
                  <option>Multi-system AI or CRM integration</option>
                  <option>Full-stack web or mobile product</option>
                  <option>Ongoing SEO &amp; digital growth partnership</option>
                  <option>Not sure yet — advise me</option>
                </select>
              </label>
              <label>Target timeline
                <select name="timeline" required>
                  <option value="" disabled selected>Select timeline</option>
                  <option>As soon as possible (1–2 weeks)</option>
                  <option>Within 1 month</option>
                  <option>1–3 months</option>
                  <option>Flexible / Exploratory</option>
                </select>
              </label>
            </div>
            <label style="margin-top:14px;">Project brief &amp; current tools
              <textarea name="message" rows="5" required placeholder="Briefly describe your goals, existing tools/platforms and what success looks like."></textarea>
            </label>
            <div class="wizard-nav">
              <button class="button button-outline" type="button" data-wizard-prev>← Back</button>
              <button class="button button-primary" type="button" data-wizard-next>Next: Contact Details →</button>
            </div>
          </div>

          <div class="wizard-panel" data-wizard-panel hidden>
            <h2 style="font-size:24px;margin:0 0 12px;">Where should we send your proposal?</h2>
            <div class="form-row">
              <label>Full name <input name="name" required placeholder="Full name" autocomplete="name" /></label>
              <label>Work email <input name="email" type="email" required placeholder="you@company.co.uk" autocomplete="email" /></label>
            </div>
            <div class="form-row" style="margin-top:12px;">
              <label>Company name <span class="optional">(optional)</span> <input name="company" placeholder="Your company" autocomplete="organization" /></label>
              <label>Phone / WhatsApp <span class="optional">(optional)</span> <input name="phone" type="tel" placeholder="+44 ..." autocomplete="tel" /></label>
            </div>
            <label class="gdpr-check" style="margin-top:16px;">
              <input type="checkbox" name="gdpr_consent" required />
              <span>I agree to {esc(company["name"])} ({esc(company["legalName"])}) processing my quote request in accordance with the <a href="/privacy-policy/">Privacy Policy</a> (UK GDPR).</span>
            </label>
            <div class="wizard-nav">
              <button class="button button-outline" type="button" data-wizard-prev>← Back</button>
              <button class="button button-primary" type="submit">Submit quote request ↗</button>
            </div>
            <div class="form-status" role="status" aria-live="polite" style="margin-top:12px;"></div>
          </div>
        </form>
      </div>
    </section>'''


def render_blog_body(site: dict) -> str:
    insights_cards = "\n        ".join(
        f'''<article class="insight-card" data-stagger-item>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;">
            <span class="badge-pill badge-lime">{esc(art["category"])}</span>
            <small style="color:var(--muted);font-weight:700;">{esc(art["readTime"])}</small>
          </div>
          <h3>{esc(art["title"])}</h3>
          <p>{esc(art["summary"])}</p>
          <ul class="check-list" style="margin-top:4px;">
            {"".join(f'<li>{esc(pt)}</li>' for pt in art["points"])}
          </ul>
        </article>'''
        for art in site.get("insights", [])
    )

    return f'''    <section class="page-hero">
      <div class="section-wrap page-hero-grid">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> ENGINEERING &amp; GROWTH INSIGHTS</div>
          <h1>Practical notes from<br><span>real operations.</span></h1>
          <p class="page-hero-lead">Field notes on AI workflow automation, RAG chatbot safeguards, technical SEO and cross-border marketplace execution from {esc(site["company"]["name"])} ({esc(site["company"]["legalName"])}).</p>
        </div>
        <div class="visual-frame" data-animate="scale-in">
          <img src="/assets/visuals/services-engineering.jpg" alt="Eluxo engineering, chatbot and digital growth insights" />
        </div>
      </div>
    </section>

    <section class="section section-wrap">
      <div class="section-heading" data-animate="fade-up">
        <div>
          <div class="eyebrow">FIELD GUIDES</div>
          <h2>Playbooks &amp;<br><span>architecture notes.</span></h2>
        </div>
        <p>Concise, practical breakdowns covering how we build AI systems, custom software and measurable growth campaigns.</p>
      </div>
      <div class="insights-grid" data-stagger>
        {insights_cards}
      </div>
    </section>

    <section class="process-section">
      <div class="section-wrap section">
        <div class="profile-card" style="max-width:720px;margin:0 auto;" data-animate="fade-up">
          <div class="eyebrow" style="margin-bottom:8px;">STAY UPDATED</div>
          <h2>Subscribe to practical insights</h2>
          <p style="color:var(--muted);">Receive occasional notes on AI automation, software engineering and digital growth. No spam.</p>
          <form class="contact-form" style="padding:0;margin-top:18px;" action="/api/contact" method="post" data-eluxo-form="newsletter" novalidate>
            <div class="hp-field" aria-hidden="true">
              <label>Website <input type="text" name="website_url" tabindex="-1" autocomplete="off" /></label>
            </div>
            <label>Email address <input name="email" type="email" required placeholder="you@company.co.uk" autocomplete="email" /></label>
            <label class="gdpr-check">
              <input type="checkbox" name="gdpr_consent" required />
              <span>I consent to receive updates from {esc(site["company"]["name"])} ({esc(site["company"]["legalName"])}) under the <a href="/privacy-policy/">Privacy Policy</a>.</span>
            </label>
            <button class="button button-primary submit-button" type="submit">Subscribe ↗</button>
            <div class="form-status" role="status" aria-live="polite"></div>
          </form>
        </div>
      </div>
    </section>'''


def render_legal_body(title: str, subtitle: str, sections_html: str) -> str:
    return f'''    <section class="page-hero">
      <div class="section-wrap">
        <div data-animate="fade-up">
          <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> GOVERNANCE &amp; COMPLIANCE</div>
          <h1>{esc(title)}</h1>
          <p class="page-hero-lead">{esc(subtitle)}</p>
        </div>
      </div>
    </section>

    <section class="section section-wrap">
      <div class="legal-prose" data-animate="fade-up">
{sections_html}
      </div>
    </section>'''


def render_thank_you_body(site: dict) -> str:
    company = site["company"]
    return f'''    <section class="section section-wrap">
      <div class="thank-you-box" data-animate="scale-in">
        <span class="badge-pill badge-lime" style="margin-bottom:14px;">Submission Received</span>
        <h1>Thank you for<br><span>getting in touch.</span></h1>
        <p style="font-size:16px;color:var(--muted);line-height:1.75;margin-bottom:28px;">We have received your submission and our team at {esc(company["name"])} ({esc(company["legalName"])}) will respond within one UK working day ({esc(company["businessHours"])}).</p>
        <div style="display:flex;justify-content:center;gap:12px;flex-wrap:wrap;">
          <a class="button button-primary" href="{esc(company["whatsappHref"])}" target="_blank" rel="noopener noreferrer">Fast-track on WhatsApp ↗</a>
          <a class="button button-outline" href="/">Return to Home →</a>
        </div>
      </div>
    </section>'''


def write_seo_files(site: dict, urls: list[str]) -> None:
    base = site["company"]["siteUrl"].rstrip("/")
    today = date.today().isoformat()
    url_nodes = "\n".join(
        f'''  <url>
    <loc>{esc(base + u)}</loc>
    <lastmod>{today}</lastmod>
  </url>'''
        for u in urls
    )
    sitemap = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{url_nodes}
</urlset>
'''
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8")

    robots = f'''User-agent: *
Allow: /

Sitemap: {base}/sitemap.xml
'''
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8")


def main() -> None:
    site = load_json("site.json")
    services = load_json("services.json")
    team = load_json("team.json")
    projects = load_json("projects.json")
    company = site["company"]

    build_css()

    org_schema = {
        "@type": "Organization",
        "name": company["name"],
        "legalName": company["legalName"],
        "url": company["siteUrl"],
        "email": company["email"],
        "telephone": company["phone"],
        "address": {
            "@type": "PostalAddress",
            "streetAddress": "55 Loates Lane",
            "addressLocality": "Watford",
            "addressRegion": "Hertfordshire",
            "postalCode": "WD17 2PA",
            "addressCountry": "GB",
        },
        "sameAs": [s["url"] for s in site.get("social", []) if s.get("url")],
    }

    sitemap_urls = ["/"]

    # 1. Home
    home_faq_schema = {
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
            for f in site["faqs"][:4]
        ],
    }
    render_page(
        rel_path="index.html",
        title="Eluxo — Digital, Software & AI Solutions | Shazram Limited (UK)",
        description=company["shortDescription"],
        body_html=render_home_body(site, services, team, projects),
        site=site,
        services=services,
        schema_list=[org_schema, home_faq_schema],
    )

    # 2. Services overview + 8 detail pages
    sitemap_urls.append("/services/")
    render_page(
        rel_path="services/index.html",
        title="Services — AI, Software, Chatbots & Digital Growth | Eluxo",
        description="Explore all 8 specialist services from Eluxo (Shazram Limited): AI Integration, AI Automation, Web & App Development, Chatbots, SEO, Social Media and Digital Marketing.",
        body_html=render_services_overview(site, services),
        site=site,
        services=services,
        crumbs=[("Home", "/"), ("Services", "")],
    )

    for s in services:
        sitemap_urls.append(f"/services/{s['slug']}/")
        service_schema = {
            "@type": "Service",
            "name": s["name"],
            "description": s["shortDesc"],
            "provider": {"@type": "Organization", "name": f"{company['name']} ({company['legalName']})"},
        }
        render_page(
            rel_path=f"services/{s['slug']}/index.html",
            title=f"{s['name']} | Eluxo",
            description=s["shortDesc"],
            body_html=render_service_detail(site, s, services, projects),
            site=site,
            services=services,
            crumbs=[("Home", "/"), ("Services", "/services/"), (s["name"], "")],
            schema_list=[service_schema],
        )

    # 3. Team index + individual profiles
    sitemap_urls.append("/team/")
    render_page(
        rel_path="team/index.html",
        title="Our Team & Founder's Message | Eluxo",
        description="Meet Shahzaib Nisar, Imad Hassan, Ehsan Ul Haq, Arbaz Ahmad, Toaseen Aziz and Noor Fatima—the leadership, engineering and growth team behind Eluxo (Shazram Limited).",
        body_html=render_team_index(site, team),
        site=site,
        services=services,
        crumbs=[("Home", "/"), ("Team", "")],
    )

    for m in team:
        sitemap_urls.append(f"/team/{m['slug']}/")
        person_schema = {
            "@type": "Person",
            "name": m["name"],
            "jobTitle": m["role"],
            "worksFor": {"@type": "Organization", "name": f"{company['name']} ({company['legalName']})"},
        }
        same_as = [u for u in [m.get("linkedin"), m.get("portfolio"), m.get("github")] if u]
        if same_as:
            person_schema["sameAs"] = same_as
        render_page(
            rel_path=f"team/{m['slug']}/index.html",
            title=f"{m['name']} — {m['role']} | Eluxo",
            description=m["shortBio"],
            body_html=render_team_profile(site, m, projects),
            site=site,
            services=services,
            crumbs=[("Home", "/"), ("Team", "/team/"), (m["name"], "")],
            schema_list=[person_schema],
        )

    # 4. Portfolio + project detail pages
    sitemap_urls.append("/portfolio/")
    render_page(
        rel_path="portfolio/index.html",
        title="Portfolio & Concept Projects | Eluxo",
        description="Explore illustrative Concept Projects and system architecture blueprints across AI automation and custom software from Eluxo.",
        body_html=render_portfolio_index(site, projects),
        site=site,
        services=services,
        crumbs=[("Home", "/"), ("Portfolio", "")],
    )

    for p in projects:
        sitemap_urls.append(f"/portfolio/{p['slug']}/")
        render_page(
            rel_path=f"portfolio/{p['slug']}/index.html",
            title=f"{p['title']} ({p.get('badge', 'Project')}) | Eluxo",
            description=p["summary"],
            body_html=render_project_detail(site, p, team),
            site=site,
            services=services,
            crumbs=[("Home", "/"), ("Portfolio", "/portfolio/"), (p["title"], "")],
        )

    # 5. Core company pages
    static_pages = [
        (
            "about/index.html",
            "/about/",
            "About Us — Shazram Limited & Eluxo (UK) | Eluxo",
            "Learn how Shazram Limited (Co. No. 14385431) scaled global e-commerce operations across Amazon UK, Amazon US and Etsy US before launching Eluxo.",
            [("Home", "/"), ("About Us", "")],
            render_about_body(site, team),
            [org_schema],
        ),
        (
            "process/index.html",
            "/process/",
            "Our Delivery Process | Eluxo",
            "Discover our 4-step delivery framework: Understand, Plan, Build and Improve—aligned with UK working hours.",
            [("Home", "/"), ("Process", "")],
            render_process_body(site),
            None,
        ),
        (
            "faq/index.html",
            "/faq/",
            "Frequently Asked Questions | Eluxo",
            "Clear answers on working with Eluxo and Shazram Limited (UK), AI safety, project scoping, code ownership and ongoing support.",
            [("Home", "/"), ("FAQ", "")],
            render_faq_body(site),
            [
                {
                    "@type": "FAQPage",
                    "mainEntity": [
                        {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                        for f in site["faqs"]
                    ],
                }
            ],
        ),
        (
            "careers/index.html",
            "/careers/",
            "Careers | Eluxo",
            "Join Eluxo and Shazram Limited remotely—submit a speculative application in software engineering, AI automation or digital marketing.",
            [("Home", "/"), ("Careers", "")],
            render_careers_body(site),
            None,
        ),
        (
            "contact/index.html",
            "/contact/",
            "Contact Us & Free Meeting Booking | Eluxo",
            "Book a free 30–60 minute consultation or contact Eluxo (Shazram Limited, Watford, UK) by form, email or WhatsApp.",
            [("Home", "/"), ("Contact", "")],
            render_contact_body(site, services),
            [org_schema],
        ),
        (
            "quote/index.html",
            "/quote/",
            "Get a Custom Project Quote | Eluxo",
            "Use our 3-step project scoping wizard to request a tailored proposal for AI, software or digital growth.",
            [("Home", "/"), ("Get a Quote", "")],
            render_quote_body(site, services),
            None,
        ),
        (
            "blog/index.html",
            "/blog/",
            "Insights & Field Notes | Eluxo",
            "Upcoming articles on AI automation, software engineering and digital growth from Eluxo.",
            [("Home", "/"), ("Insights", "")],
            render_blog_body(site),
            None,
        ),
        (
            "thank-you/index.html",
            "/thank-you/",
            "Thank You | Eluxo",
            "Thank you for contacting Eluxo (Shazram Limited). We will reply within one UK working day.",
            [("Home", "/"), ("Thank You", "")],
            render_thank_you_body(site),
            None,
        ),
    ]

    for rel, url_path, title, desc, crumbs, body, schemas in static_pages:
        if url_path != "/thank-you/":
            sitemap_urls.append(url_path)
        render_page(
            rel_path=rel,
            title=title,
            description=desc,
            body_html=body,
            site=site,
            services=services,
            crumbs=crumbs,
            schema_list=schemas,
        )

    # 6. Legal & Compliance Pages
    privacy_sections = f'''        <p><strong>Last updated:</strong> December 2026</p>
        <h2>1. Who we are (Data Controller)</h2>
        <p>This website (<strong>eluxo.co.uk</strong>) is operated by <strong>{esc(company["legalName"])}</strong>, a company registered in England and Wales under Company Number <strong>{esc(company["companyNumber"])}</strong>, with its registered office at <strong>{esc(company["registeredOffice"])}</strong>, trading under the UK registered brand <strong>{esc(company["name"])}</strong>.</p>
        <p>For data protection queries, contact us at <a href="mailto:{esc(company["email"])}" style="text-decoration:underline;">{esc(company["email"])}</a>.</p>
        <h2>2. Personal data we collect</h2>
        <ul>
          <li><strong>Enquiry, quote and careers forms:</strong> your name, email address, company name, phone number (if supplied), project details or CV/portfolio links.</li>
          <li><strong>Insights newsletter:</strong> your email address and consent timestamp.</li>
          <li><strong>Essential technical logs:</strong> temporary server and security rate-limiting metadata necessary to prevent spam and abuse.</li>
        </ul>
        <h2>3. Lawful basis under UK GDPR</h2>
        <p>We process enquiry and quote data under <strong>legitimate interests</strong> and <strong>steps prior to entering into a contract</strong>, and newsletter subscriptions strictly under your <strong>consent</strong> (which you may withdraw at any time).</p>
        <h2>4. Data retention &amp; third-party processors</h2>
        <p>We retain enquiry records only for as long as necessary to respond, scope projects and meet UK statutory obligations. Website hosting and form delivery rely on vetted infrastructure providers (Vercel and Resend) operating under appropriate security safeguards.</p>
        <h2>5. Your rights</h2>
        <p>Under the UK GDPR and Data Protection Act 2018, you have the right to request access, correction, erasure, restriction or portability of your personal data, and to lodge a complaint with the Information Commissioner's Office (ICO) at ico.org.uk.</p>'''

    cookie_sections = f'''        <p><strong>Last updated:</strong> December 2026</p>
        <h2>1. What cookies are</h2>
        <p>Cookies and local browser storage help websites function reliably and remember your preferences.</p>
        <h2>2. Cookies used on eluxo.co.uk</h2>
        <ul>
          <li><strong>Strictly necessary storage (<code>eluxo_cookie_consent_v1</code>):</strong> stores your cookie consent preferences locally so you are not prompted repeatedly.</li>
          <li><strong>Optional analytics &amp; marketing cookies:</strong> remain disabled by default unless you explicitly opt in via the cookie banner or footer Cookie settings modal.</li>
        </ul>
        <h2>3. Managing your preferences</h2>
        <p>You can change or withdraw your consent at any time using the <strong>Cookie settings</strong> button in the website footer, or through your browser settings.</p>'''

    terms_sections = f'''        <p><strong>Last updated:</strong> December 2026</p>
        <h2>1. Contracting entity</h2>
        <p>Commercial services advertised under the <strong>{esc(company["name"])}</strong> brand are delivered by <strong>{esc(company["legalName"])}</strong> (Company No. {esc(company["companyNumber"])}, {esc(company["registeredOffice"])}).</p>
        <h2>2. Proposals &amp; scope</h2>
        <p>Every project is governed by a written Statement of Work or commercial agreement confirming deliverables, milestones, payment schedule and timelines.</p>
        <h2>3. Intellectual property</h2>
        <p>Unless agreed otherwise in writing, bespoke code, websites and campaign assets commissioned and paid for in full transfer to the client upon final settlement, excluding pre-existing open-source libraries or third-party licensed tools.</p>
        <h2>4. Governing law</h2>
        <p>These terms and any commercial disputes arising from this website are governed by the laws of England and Wales.</p>'''

    accessibility_sections = f'''        <p><strong>Last updated:</strong> December 2026</p>
        <h2>Our commitment</h2>
        <p>{esc(company["legalName"])} aims to ensure <strong>eluxo.co.uk</strong> conforms to the Web Content Accessibility Guidelines (WCAG) 2.2 Level AA.</p>
        <h2>Accessibility features implemented</h2>
        <ul>
          <li>Semantic HTML landmarks, descriptive page titles and skip-to-content navigation.</li>
          <li>Keyboard-accessible dropdown menus, accordions and modal dialogs (including Escape key dismissal).</li>
          <li>Calibrated colour contrast across both light and dark sections.</li>
          <li>Full support for <code>prefers-reduced-motion</code> so animations never block readability or layout.</li>
        </ul>
        <h2>Feedback &amp; assistance</h2>
        <p>If you experience any difficulty accessing any part of this website, please email <a href="mailto:{esc(company["email"])}" style="text-decoration:underline;">{esc(company["email"])}</a> or call <a href="{esc(company["phoneHref"])}" style="text-decoration:underline;">{esc(company["phone"])}</a>.</p>'''

    legal_pages = [
        ("privacy-policy/index.html", "/privacy-policy/", "Privacy Policy | Eluxo", "UK GDPR privacy notice for Eluxo and Shazram Limited.", "Privacy Policy", "How Shazram Limited (trading as Eluxo) collects, uses and protects personal data under UK GDPR.", privacy_sections),
        ("cookie-policy/index.html", "/cookie-policy/", "Cookie Policy | Eluxo", "Cookie usage and consent management details for eluxo.co.uk.", "Cookie Policy", "How eluxo.co.uk uses essential storage and honours your consent preferences.", cookie_sections),
        ("terms-of-service/index.html", "/terms-of-service/", "Terms of Service | Eluxo", "Website and commercial service terms for Shazram Limited / Eluxo.", "Terms of Service", "General terms governing use of eluxo.co.uk and commercial engagements with Shazram Limited.", terms_sections),
        ("accessibility-statement/index.html", "/accessibility-statement/", "Accessibility Statement | Eluxo", "WCAG 2.2 AA accessibility commitment for eluxo.co.uk.", "Accessibility Statement", "Our commitment to accessible digital design for all visitors.", accessibility_sections),
    ]

    for rel, url_path, title, desc, heading, subtitle, sections in legal_pages:
        sitemap_urls.append(url_path)
        render_page(
            rel_path=rel,
            title=title,
            description=desc,
            body_html=render_legal_body(heading, subtitle, sections),
            site=site,
            services=services,
            crumbs=[("Home", "/"), (heading, "")],
        )

    write_seo_files(site, sitemap_urls)
    print(f"Built styles.css, sitemap.xml, robots.txt, and {len(sitemap_urls) + 1} HTML pages.")


if __name__ == "__main__":
    main()
