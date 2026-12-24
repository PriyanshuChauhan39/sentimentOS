# SentimentOS website

Static multi-page site generated from the design export
`SentimentOS homepage design - SentimentOS Book a Demo v2.html`.

## Run locally

```bash
cd site && python3 -m http.server 4173
```

Open http://localhost:4173. Any static host (Netlify, Vercel, GitHub Pages, S3) can serve the `site/` folder as-is —
there is no build step. Pages must be served over http(s), not opened via `file://`.

## Pages

| File | Page |
|---|---|
| `index.html` | Home (hero, live dashboard preview, integrations, FAQ…) |
| `analytics.html` | Product / analytics features |
| `pricing.html` | Plans, monthly/annual toggle, comparison table |
| `about.html` | About |
| `resources.html` | Blog, Documentation, Help Center (new — not in the original design) |
| `book-a-demo.html` | Demo request form → time-slot picker → confirmation + `.ics` download |
| `sign-in.html` | Sign in (mock) → redirects to the dashboard |
| `dashboard.html` | Interactive product dashboard (also embedded on the home page) |
| `terms.html`, `privacy.html` | Legal |

## How it's built

Each page is HTML with `{{ }}` template bindings and a `<script type="text/x-dc">` component class,
rendered at runtime by `assets/js/dc-runtime.js` on top of React 18 (`assets/js/`). Fonts (Inter, Manrope,
JetBrains Mono; SIL OFL) are self-hosted in `assets/fonts/`.

`tools/unbundle.py` extracts the pages from the bundled design export; `tools/wire_links.py` maps the design's
placeholder `#` links to real pages. Both were run once — edit the files in `site/` directly from now on.

## Not wired to a backend

- The demo form and sign-in are front-end only: nothing is sent or stored. Hook the demo form's `submit`
  handler (in `book-a-demo.html`) to your CRM/scheduling API, and replace sign-in with real auth.
- Footer social icons point to x.com / linkedin.com / youtube.com home pages — swap in your profile URLs.
- Blog/docs cards on `resources.html` link to the relevant product sections, not to real articles.
