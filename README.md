# Eluxo website starter

A responsive static agency website draft using HTML, CSS and vanilla JavaScript. No build step is required.

## Preview locally

Open `index.html` in a browser. For a local server, run:

```bash
python -m http.server 8000
```

Then visit `http://localhost:8000`.

## Before public launch

1. **Brand clearance:** Search UK IPO trademarks and Companies House. An online search surfaced another UK company using the ELUXO name in IT services; do not assume the name is legally clear.
2. Confirm the domain is controlled by your team and configure DNS/HTTPS with your hosting provider.
3. Create and verify `hello@eluxo.co.uk`, or replace `CONTACT_EMAIL` in `script.js` with an inbox you control.
4. The contact form currently opens the visitor's email application (mailto). It does not submit to a server. For production lead capture, connect a secure form endpoint/provider and test delivery.
5. Replace concept/demo portfolio panels with genuine project screenshots and accurate case studies. Do not present concept projects as client work.
6. Add a legally reviewed privacy notice, business identity and any required company details before collecting personal data.
7. The site describes the team as a remote technology team serving UK businesses; do not add a UK office address unless you genuinely have one.

## Deploy

This is a static site and can be deployed to Netlify, Vercel (static output), Cloudflare Pages or ordinary web hosting. Upload `index.html`, `styles.css`, `script.js` and the `assets/` folder to the web root.
