# Nano Merit Ceramics Website

Static, responsive B2B product website for USA Nano Merit Porcelain. The site
presents advanced ceramic powders, application areas, technical capabilities,
downloadable data sheets, and a client-side request-for-quotation workflow.

[View the live website](https://nanomeritceramics.com/)

## Highlights

- Responsive single-page layout with mobile navigation
- Filterable 20-product catalog
- Multi-product RFQ selection and email handoff
- Accessible image text and stateful navigation/filter controls
- Search metadata, canonical URL, structured data, sitemap, and robots file
- Cloudflare security headers
- Dependency-free HTML, CSS, and JavaScript

## Run locally

```bash
python3 -m http.server 8000
```

Open `http://localhost:8000`.

## Validate

```bash
python3 -m unittest discover -s tests -v
xmllint --noout sitemap.xml
```

The automated suite checks local links and assets, duplicate IDs, image alt text,
metadata, sitemap/robots consistency, responsive-control accessibility state,
and whether every published asset is used by the page.

## Deployment

The directory is deployable as-is on Cloudflare Pages, GitHub Pages, Netlify, or
any static web server. No build command is required; publish the repository root.

The RFQ form intentionally does not send data to a backend. It constructs a
`mailto:` draft in the visitor's email client. A production CRM integration can
replace that handler without changing the form markup.

## Repository boundary

This repository contains only the public website and the assets it references.
Internal planning documents, source catalogs, duplicate deployment bundles, and
unused files are deliberately excluded.

## License and brand content

The original source code is available under the MIT license. Brand names, logos,
product images, and PDF data sheets are excluded from that license; see
[`NOTICE.md`](NOTICE.md).
