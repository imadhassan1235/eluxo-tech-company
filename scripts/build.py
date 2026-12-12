import json
import html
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
            nav_links.append(f'''      <div class="nav-dropdown">
        <button class="nav-dropdown-trigger" type="button" aria-expanded="false" aria-haspopup="true" aria-controls="servicesDropdownMenu">
          {esc(item["label"])} <span class="nav-chevron" aria-hidden="true">▾</span>
        </button>
        <div class="nav-dropdown-panel" id="servicesDropdownMenu" role="region" aria-label="Services">
          <div class="dropdown-grid">
{dropdown_items}
          </div>
          <div class="dropdown-footer">
            <a class="text-link" href="/services/">View all 8 services <span>→</span></a>
            <a class="text-link" href="/quote/">Get a custom quote <span>↗</span></a>
          </div>
        </div>
      </div>''')
        else:
            nav_links.append(f'      <a class="nav-link" href="{esc(item["href"])}">{esc(item["label"])}</a>')

    nav_html = "\n".join(nav_links)

    return f'''  <a class="skip-link" href="#main-content">Skip to main content</a>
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
    social_items = []
    for soc in site["social"]:
        if soc.get("url") and not soc.get("placeholder"):
            social_items.append(f'<a class="social-pill" href="{esc(soc["url"])}" target="_blank" rel="noopener noreferrer">{esc(soc["label"])}</a>')
        else:
            social_items.append(f'<span class="social-pill" title="Placeholder social profile">{esc(soc["label"])} (Placeholder)</span>')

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
        <div class="footer-socials" aria-label="Social links">
          {" ".join(social_items)}
        </div>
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
        <p>Occasional notes on AI automation, web engineering and digital growth for UK teams. No spam.</p>
        <form class="newsletter-form" action="/api/newsletter" method="post" data-eluxo-form="newsletter" novalidate>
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
            <span>I consent to receive updates from Eluxo under the <a href="/privacy-policy/">Privacy Policy</a>.</span>
          </label>
          <div class="form-status" role="status" aria-live="polite"></div>
        </form>
      </div>
    </div>

    <div class="section-wrap footer-legal-strip">
      <span>Company No: {esc(company["companyNumber"])} · Registered Office: {esc(company["registeredOffice"])}</span>
      <div class="footer-legal-links">
{legal_links}
        <button type="button" class="text-link" style="background:none;border:0;color:#a3e635;cursor:pointer;padding:0;font-size:12px;" data-cookie-manage>Cookie settings</button>
      </div>
    </div>

    <div class="section-wrap footer-bottom">
      <span>© <span id="year"></span> {esc(company["name"])}. All rights reserved.</span>
      <span>{esc(company["operatingModel"])}.</span>
      <a href="#top">Back to top ↑</a>
    </div>
  </footer>'''


def render_overlays(site: dict) -> str:
    company = site["company"]
    booking_configured = "true" if company.get("bookingConfigured") else "false"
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
    <p>We use essential cookies to keep this site working securely. Optional analytics and marketing scripts stay disabled unless you choose to accept them. Read our <a href="/cookie-policy/">Cookie Policy</a>.</p>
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
          <p>Used only if we run UK advertising campaigns to measure enquiry attribution.</p>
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
    <div class="modal-card">
      <div class="modal-head">
        <h2 id="bookingModalTitle">Book a free consultation</h2>
        <button class="modal-close" type="button" aria-label="Close booking dialog" data-modal-close>×</button>
      </div>
      <p style="font-size:14px;color:var(--muted);line-height:1.7;">Book a 30-minute discovery call with our remote UK team. Connect your live Cal.com or Calendly link via <code>BOOKING_URL</code> before launch, or reach us immediately below.</p>
      <div style="display:grid;gap:10px;margin-top:18px;">
        <a class="button button-primary" href="{esc(company["whatsappHref"])}" target="_blank" rel="noopener noreferrer">Message on WhatsApp ({esc(company["phone"])}) ↗</a>
        <a class="button button-dark" href="/quote/">Complete the project quote wizard <span>→</span></a>
        <a class="button button-outline" href="mailto:{esc(company["email"])}?subject=Free%20Consultation%20Request">Email {esc(company["email"])}</a>
      </div>
      <p style="font-size:11px;color:var(--muted);margin:14px 0 0;">Calendar integration status: {booking_configured == "true" and "Live" or "Placeholder link active — ready for Cal.com / Calendly URL"}.</p>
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
    schema_json: str | None = None,
    extra_scripts: str = "",
) -> None:
    company = site["company"]
    canonical_path = "/" if rel_path == "index.html" else "/" + rel_path.replace("index.html", "")
    canonical_url = company["siteUrl"].rstrip("/") + canonical_path
    schema_tag = f'\n  <script type="application/ld+json">\n{schema_json}\n  </script>' if schema_json else ""
    extra_js = f'\n  {extra_scripts}' if extra_scripts else ""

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
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(title)}" />
  <meta name="twitter:description" content="{esc(description)}" />
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="/styles.css" />{schema_tag}
</head>
<body>
{render_header(site, services)}
{render_breadcrumbs(crumbs or [])}
  <main id="main-content">
{body_html}
  </main>
{render_footer(site, services)}
{render_overlays(site)}
  <script src="/script.js"></script>{extra_js}
</body>
</html>
'''
    out_path = ROOT / rel_path
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(document, encoding="utf-8")


def render_home_body(site: dict) -> str:
    company = site["company"]
    logos_html = "\n          ".join(
        f'<div class="client-logo-pill"><span>{esc(c["name"])}</span><small>{esc(c["sector"])}</small></div>'
        for c in site["clientLogosPlaceholder"]
    )
    testimonials_html = "\n        ".join(
        f'''<article class="testimonial-card reveal">
          <span class="testimonial-tag">{esc(t["service"])}</span>
          <p class="testimonial-quote">"{esc(t["quote"])}"</p>
          <div class="testimonial-author">
            <strong>{esc(t["author"])}</strong>
            <span>{esc(t["role"])}</span>
          </div>
        </article>'''
        for t in site["testimonialsPlaceholder"]
    )

    return f'''    <section class="hero section-wrap">
      <div class="hero-copy">
        <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> DIGITAL · SOFTWARE · AI</div>
        <h1>Make technology<br>work <span>for you.</span></h1>
        <p class="hero-lead">We design and build digital products, custom software and intelligent automations that help businesses run better and grow with confidence.</p>
        <div class="hero-actions">
          <a class="button button-primary" href="/quote/">Discuss your project <span aria-hidden="true">↗</span></a>
          <a class="button button-outline" href="{esc(company["bookingUrl"])}" data-open-booking data-booking-url="{esc(company["bookingUrl"])}" data-booking-configured="{"true" if company.get("bookingConfigured") else "false"}">Book a free consultation</a>
          <a class="text-link" href="/portfolio/">Explore our work <span aria-hidden="true">↓</span></a>
        </div>
        <div class="hero-note">
          <span class="note-icon" aria-hidden="true">✳</span>
          <span>Thoughtful engineering. Practical outcomes.<br><b>Built around your business.</b></span>
        </div>
      </div>
      <div class="hero-art" role="img" aria-label="Abstract connected digital system diagram showing AI automation, custom software and connected data">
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
        <div><b>Web</b><i>·</i><b>Software</b><i>·</i><b>Automation</b><i>·</i><b>AI &amp; Marketing</b></div>
      </div>
    </section>

    <section class="clients-strip" aria-label="Client partners">
      <div class="section-wrap clients-strip-inner">
        <span class="clients-label">Placeholder client slots · UK &amp; remote partners</span>
        <div class="clients-logos">
          {logos_html}
        </div>
      </div>
    </section>

    <section class="section section-wrap" id="services">
      <div class="section-heading">
        <div>
          <div class="eyebrow">WHAT WE DO</div>
          <h2>Technology with<br><span>purpose.</span></h2>
        </div>
        <p>From your first website to AI automation and digital marketing, we turn complex requirements into useful, reliable digital solutions.</p>
      </div>
      <div class="service-grid">
        <article class="service-card service-feature reveal">
          <div class="service-top"><span class="service-number">01 / BUILD</span><span class="service-icon" aria-hidden="true">⌘</span></div>
          <h3>Custom software<br>&amp; web development</h3>
          <p>Digital products and business applications designed around the way your team actually works.</p>
          <ul>
            <li><a href="/services/web-development/">Web Development &amp; portals</a></li>
            <li><a href="/services/app-development/">App Development (web &amp; mobile)</a></li>
            <li><a href="/services/ai-integration/">Custom CRM, APIs &amp; AI Integration</a></li>
            <li><a href="/pricing/">Transparent GBP packages</a></li>
          </ul>
          <a href="/services/web-development/" class="card-link">Explore web &amp; app builds <span aria-hidden="true">↗</span></a>
        </article>
        <article class="service-card reveal">
          <div class="service-top"><span class="service-number">02 / AUTOMATE</span><span class="service-icon" aria-hidden="true">✳</span></div>
          <h3>AI &amp; workflow<br>automation</h3>
          <p>Reduce repetitive work and connect the tools your business already uses.</p>
          <ul>
            <li><a href="/services/ai-integration/">AI Integration &amp; LLM workflows</a></li>
            <li><a href="/services/ai-automation/">AI Automation &amp; ops pipelines</a></li>
            <li><a href="/services/chatbot-development/">Chatbot Development &amp; lead capture</a></li>
            <li><a href="/process/">Structured delivery process</a></li>
          </ul>
          <a href="/services/ai-automation/" class="card-link">Explore AI automation <span aria-hidden="true">↗</span></a>
        </article>
        <article class="service-card reveal">
          <div class="service-top"><span class="service-number">03 / GROW</span><span class="service-icon" aria-hidden="true">↗</span></div>
          <h3>Search, social<br>&amp; digital growth</h3>
          <p>Bring qualified traffic and clear reporting together so your marketing performs predictably.</p>
          <ul>
            <li><a href="/services/seo/">Technical &amp; content SEO</a></li>
            <li><a href="/services/social-media-management/">Social Media Management</a></li>
            <li><a href="/services/digital-marketing/">Digital Marketing &amp; paid funnels</a></li>
            <li><a href="/quote/">Request a growth roadmap</a></li>
          </ul>
          <a href="/services/digital-marketing/" class="card-link">Explore growth services <span aria-hidden="true">↗</span></a>
        </article>
      </div>
      <div class="services-home-footer">
        <a class="text-link" href="/services/">See all 8 specialist services <span aria-hidden="true">→</span></a>
        <a class="text-link" href="/pricing/">Compare packages &amp; pricing <span aria-hidden="true">↗</span></a>
      </div>
    </section>

    <section class="dark-section" id="work">
      <div class="section-wrap section work-section">
        <div class="section-heading light-heading">
          <div>
            <div class="eyebrow">SELECTED CAPABILITIES</div>
            <h2>Made for real<br><span>workflows.</span></h2>
          </div>
          <p>We focus on practical outcomes: less manual admin, clearer information and digital experiences your customers can actually use.</p>
        </div>
        <div class="work-grid">
          <a class="work-card work-large reveal" href="/portfolio/">
            <div class="work-visual inventory-visual">
              <div class="mock-window" aria-hidden="true">
                <div class="mock-bar"><i></i><i></i><i></i><span>Operations overview</span></div>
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
            </div>
            <div class="work-meta">
              <div>
                <span class="tag">CONCEPT / DEMO</span>
                <h3>Inventory &amp; operations platform</h3>
                <p>A central view of stock, orders and business performance.</p>
              </div>
              <span class="work-arrow" aria-hidden="true">↗</span>
            </div>
          </a>
          <a class="work-card reveal" href="/portfolio/">
            <div class="work-visual automation-visual" aria-hidden="true">
              <div class="flow-node node-one">New enquiry</div>
              <div class="flow-line"></div>
              <div class="flow-node node-two">AI processing <span>✳</span></div>
              <div class="flow-line"></div>
              <div class="flow-node node-three">CRM updated <span>✓</span></div>
            </div>
            <div class="work-meta">
              <div>
                <span class="tag">CONCEPT / DEMO</span>
                <h3>Lead workflow automation</h3>
                <p>Move enquiries into a structured follow-up process.</p>
              </div>
              <span class="work-arrow" aria-hidden="true">↗</span>
            </div>
          </a>
        </div>
        <p class="demo-disclaimer">Illustrative concepts shown. Project examples will be replaced with verified client work and measurable outcomes as they become available.</p>
      </div>
    </section>

    <section class="section section-wrap" id="industries">
      <div class="section-heading">
        <div>
          <div class="eyebrow">WHO WE HELP</div>
          <h2>Built around your<br><span>industry.</span></h2>
        </div>
        <p>We learn how your business operates before recommending technology. These are the sectors we are initially focused on.</p>
      </div>
      <div class="industry-grid">
        <a class="industry-item" href="/quote/"><span>01</span><div><h3>Recruitment &amp; staffing</h3><p>Candidate workflows, document handling and CRM connections.</p></div><b aria-hidden="true">↗</b></a>
        <a class="industry-item" href="/quote/"><span>02</span><div><h3>Wholesale &amp; distribution</h3><p>Stock visibility, order processes and operations reporting.</p></div><b aria-hidden="true">↗</b></a>
        <a class="industry-item" href="/quote/"><span>03</span><div><h3>Professional services</h3><p>Client portals, admin workflows and connected information.</p></div><b aria-hidden="true">↗</b></a>
        <a class="industry-item" href="/quote/"><span>04</span><div><h3>E-commerce &amp; retail</h3><p>Digital storefronts, customer journeys and system integrations.</p></div><b aria-hidden="true">↗</b></a>
      </div>
    </section>

    <section class="process-section">
      <div class="section-wrap section">
        <div class="section-heading">
          <div>
            <div class="eyebrow">HOW WE WORK</div>
            <h2>Clear process.<br><span>Solid delivery.</span></h2>
          </div>
          <p>No unnecessary complexity. We keep the work transparent, collaborative and focused on the result you need.</p>
        </div>
        <div class="process-grid">
          <div><span>01</span><h3>Understand</h3><p>We learn about your goals, users and current process.</p></div>
          <div><span>02</span><h3>Plan</h3><p>We define scope, milestones, timeline and deliverables.</p></div>
          <div><span>03</span><h3>Build</h3><p>We develop, test and share progress throughout.</p></div>
          <div><span>04</span><h3>Improve</h3><p>We launch, hand over and support the next steps.</p></div>
        </div>
        <p style="margin-top:28px;margin-bottom:0;"><a class="text-link" href="/process/">See our full delivery process <span aria-hidden="true">→</span></a></p>
      </div>
    </section>

    <section class="section section-wrap about-section" id="about">
      <div class="about-mark" aria-hidden="true">
        <span>e.</span>
        <div>SMALL TEAM.<br>THOUGHTFUL WORK.</div>
      </div>
      <div class="about-copy">
        <div class="eyebrow">ABOUT ELUXO</div>
        <h2>A hands-on technology<br><span>partner.</span></h2>
        <p>Eluxo is an independent remote technology team working with businesses across the UK. We bring web development, software engineering, AI integration and digital growth together to solve practical business problems.</p>
        <p>We believe good technology should make work simpler, information clearer and growth easier to manage.</p>
        <a class="text-link" href="/about/">More about Eluxo <span aria-hidden="true">↗</span></a>
      </div>
    </section>

    <section class="section testimonials-section" aria-label="Client testimonials">
      <div class="section-wrap">
        <div class="section-heading">
          <div>
            <div class="eyebrow">CLIENT FEEDBACK</div>
            <h2>Built for trust<br><span>and clarity.</span></h2>
          </div>
          <p>Placeholder testimonial slots prepared for verified client reviews once engagements complete.</p>
        </div>
        <div class="testimonials-grid">
        {testimonials_html}
        </div>
        <p class="placeholder-note">Note: Testimonial cards above are clearly marked placeholders; we never publish fabricated reviews or unverified client claims.</p>
      </div>
    </section>

    <section class="faq-section">
      <div class="section-wrap section faq-layout">
        <div>
          <div class="eyebrow">GOOD TO KNOW</div>
          <h2>Questions,<br><span>answered.</span></h2>
          <p>Have a question that isn't covered here? View our full FAQ or send us a note.</p>
          <p style="margin-top:16px;"><a class="text-link" href="/faq/">Read all FAQs <span aria-hidden="true">→</span></a></p>
        </div>
        <div class="faq-list">
          <details>
            <summary>Do you work with UK businesses remotely?<span>+</span></summary>
            <p>Yes. We operate as a remote delivery team and work with UK businesses online, with meetings arranged around UK business hours.</p>
          </details>
          <details>
            <summary>Can you work with our existing software?<span>+</span></summary>
            <p>Often, yes. We assess available APIs and integration options before recommending whether to connect, extend or replace a system.</p>
          </details>
          <details>
            <summary>How do you price projects?<span>+</span></summary>
            <p>Pricing depends on scope, integrations, complexity and support needs. We start with a discovery discussion and provide a written GBP proposal before work begins.</p>
          </details>
          <details>
            <summary>Do you provide ongoing support?<span>+</span></summary>
            <p>Support and maintenance can be agreed separately, with clear response expectations and a defined scope.</p>
          </details>
        </div>
      </div>
    </section>

    <section class="consultation-strip">
      <div class="section-wrap consultation-inner">
        <div>
          <h3>Ready to talk through your project?</h3>
          <p>Book a free 30-minute remote consultation or message us directly on WhatsApp.</p>
        </div>
        <div class="consultation-actions">
          <a class="button button-dark" href="{esc(company["bookingUrl"])}" data-open-booking data-booking-url="{esc(company["bookingUrl"])}" data-booking-configured="{"true" if company.get("bookingConfigured") else "false"}">Book a free consultation <span>↗</span></a>
          <a class="button button-outline" href="{esc(company["whatsappHref"])}" target="_blank" rel="noopener noreferrer">WhatsApp {esc(company["phone"])}</a>
        </div>
      </div>
    </section>

    <section class="contact-section" id="contact">
      <div class="section-wrap contact-layout">
        <div>
          <div class="eyebrow">LET'S BUILD SOMETHING USEFUL</div>
          <h2>Tell us what<br>you need to <span>solve.</span></h2>
          <p>Share a little about your business or project. We'll review your enquiry and get back to you within one UK working day.</p>
          <div class="contact-note">
            <span class="contact-note-icon" aria-hidden="true">↗</span>
            <span><b>Remote team · UK-focused</b><small>Email: {esc(company["email"])} · WhatsApp: {esc(company["phone"])}</small></span>
          </div>
        </div>
        <form class="contact-form" id="contactForm" action="/api/contact" method="post" data-eluxo-form="contact" novalidate>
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
              <option>AI Integration</option>
              <option>AI Automation</option>
              <option>Web Development</option>
              <option>App Development</option>
              <option>Chatbot Development</option>
              <option>SEO</option>
              <option>Social Media Management</option>
              <option>Digital Marketing</option>
              <option>Not sure yet</option>
            </select>
          </label>
          <label>Tell us about your project <textarea name="message" rows="4" required placeholder="What are you trying to build or improve?"></textarea></label>
          <label class="gdpr-check">
            <input type="checkbox" name="gdpr_consent" required />
            <span>I agree to Eluxo processing my enquiry details in accordance with the <a href="/privacy-policy/">Privacy Policy</a> (UK GDPR).</span>
          </label>
          <button class="button button-primary submit-button" type="submit">Send enquiry <span aria-hidden="true">↗</span></button>
          <p class="form-help">Protected against spam. Or message us directly on <a href="{esc(company["whatsappHref"])}" target="_blank" rel="noopener noreferrer" style="text-decoration:underline;">WhatsApp</a>.</p>
          <div class="form-status" role="status" aria-live="polite"></div>
        </form>
      </div>
    </section>'''


def render_stub_body(title: str, phase_label: str, description: str) -> str:
    return f'''    <section class="section section-wrap">
      <div class="eyebrow"><span class="eyebrow-line" aria-hidden="true"></span> {esc(phase_label)}</div>
      <h1>{esc(title)}</h1>
      <p style="max-width:620px;color:var(--muted);font-size:16px;">{esc(description)}</p>
      <div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:24px;">
        <a class="button button-primary" href="/">Back to Home →</a>
        <a class="button button-outline" href="/#contact">Contact Eluxo</a>
      </div>
    </section>'''


def main() -> None:
    site = load_json("site.json")
    services = load_json("services.json")

    build_css()

    # Phase 1: Home page
    render_page(
        rel_path="index.html",
        title="Eluxo — Digital, Software & AI Solutions",
        description="Eluxo is a remote UK digital services partner building AI integrations, automations, websites, apps, chatbots and growth campaigns.",
        body_html=render_home_body(site),
        site=site,
        services=services,
    )

    # Temporary non-404 stubs for Phase 2 & Phase 3 routes so Phase 1 link checks pass cleanly
    upcoming_routes = [
        ("services/index.html", "Services Overview", "Phase 2", "Overview of our 8 specialist digital, AI and marketing services."),
        *[
            (f"services/{s['slug']}/index.html", s["name"], "Phase 2", s["shortDesc"])
            for s in services
        ],
        ("about/index.html", "About Us", "Phase 3", "Our story, mission, values, delivery model and remote UK team."),
        ("portfolio/index.html", "Portfolio & Case Studies", "Phase 3", "Concept work and case study templates across industries."),
        ("pricing/index.html", "Pricing & Packages", "Phase 3", "Transparent GBP packages, comparison table and custom quote option."),
        ("process/index.html", "Our Process", "Phase 3", "How Eluxo scopes, builds, tests and supports client systems."),
        ("blog/index.html", "Blog & Insights", "Phase 3", "Practical articles on AI, software engineering and digital growth."),
        ("faq/index.html", "Frequently Asked Questions", "Phase 3", "Answers about remote UK delivery, pricing, timelines and support."),
        ("careers/index.html", "Careers at Eluxo", "Phase 3", "Remote roles and application form."),
        ("contact/index.html", "Contact Us", "Phase 3", "Direct contact details, enquiry form and UK business hours."),
        ("quote/index.html", "Get a Quote", "Phase 3", "Multi-step GBP project scoping and quote request wizard."),
        ("privacy-policy/index.html", "Privacy Policy (Draft)", "Phase 3", "UK GDPR privacy notice draft pending legal review."),
        ("cookie-policy/index.html", "Cookie Policy (Draft)", "Phase 3", "Cookie usage and consent preferences draft pending legal review."),
        ("terms-of-service/index.html", "Terms of Service (Draft)", "Phase 3", "Draft commercial terms pending legal review."),
        ("accessibility-statement/index.html", "Accessibility Statement (Draft)", "Phase 3", "WCAG 2.2 AA accessibility commitment and contact details."),
        ("thank-you/index.html", "Thank You", "Phase 3", "Enquiry confirmation and next steps."),
    ]
    for rel, page_title, phase, desc in upcoming_routes:
        crumb_root = [("Home", "/")]
        if rel.startswith("services/") and rel != "services/index.html":
            crumb_root.append(("Services", "/services/"))
        crumb_root.append((page_title, ""))
        render_page(
            rel_path=rel,
            title=f"{page_title} | Eluxo",
            description=desc,
            body_html=render_stub_body(page_title, phase, desc),
            site=site,
            services=services,
            crumbs=crumb_root,
        )

    print(f"Built styles.css, index.html, and {len(upcoming_routes)} stub routes.")


if __name__ == "__main__":
    main()
