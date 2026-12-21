# Swapnil Fashion (স্বপ্নীল ফ্যাশন)

Site for a bridal clothing shop in Azir Market, Beanibazar, Sylhet:
https://swapnilfashion.sitesake.co.uk (Bangla) and /en/ (English).
Built to open fast on cheap phones: plain HTML, no framework, small WebP photos,
one trimmed heading font.

## The owner edits the catalogue himself

- **/admin**: Bangla editor for his phone (password login). He can add a
  product with a photo, edit it, mark it sold out, delete it, and add or rename
  product types. Prices are optional ("দাম জানতে WhatsApp করুন" if empty).
- Each save goes to **worker/** (Cloudflare Worker `swapnil-admin`,
  https://swapnil-admin.sitesake.workers.dev). It checks the password and
  commits the change to `data/catalogue.json` (+ the photo in `src/photos/`).
- Every push to `main` runs **.github/workflows/publish.yml**, which runs
  `src/build.py` and publishes `_site/` to GitHub Pages. About 1 minute.

## Files

- `data/catalogue.json`: products and categories (written by /admin).
- `src/content.py`: fixed text in both languages, phone, address, links.
- `src/build.py`: builds everything into `_site/` (not committed).
- `admin/index.html`: the editor (`%API%` and `%SITE%` filled in by the build).
- `worker/`: the editor API. Deploy with `cd worker && bunx wrangler deploy`.
  Secrets (`bunx wrangler secret put NAME`): `GITHUB_TOKEN` (fine-grained,
  this repo only: Contents read/write, Actions read), `ADMIN_PASSWORD`,
  `SESSION_SECRET` (changing it logs everyone out).

## Build locally

    pip install -r requirements.txt
    python3 src/build.py
    cd _site && python3 -m http.server 8765

The build trims `src/TiroBangla-Regular.ttf` to the letters the headings and
product names use. Keep the `dist/calt/rclt` layout features in the subset or
"ম্যাচিং শাড়ি" loses its space.
