# Swapnil Fashion (স্বপ্নীল ফ্যাশন)

One-page site for a bridal clothing shop in Azir Market, Beanibazar, Sylhet. It is built to open fast on cheap phones and slow connections: plain HTML, no framework, small WebP photos, and one trimmed heading font.

- `index.html`: Bangla page. `en/index.html`: English page.
- Both are generated. Edit `src/content.py` (text and products), then run `python3 src/build.py`.
- Product photos come from `src/photos/` and are cropped to 330×440 WebP in `img/p/`.
- The build trims `src/TiroBangla-Regular.ttf` to only the letters used in headings (`fonts/tiro.woff2`). Re-run the build after any heading or product-name change, or new letters will fall back to the phone's font.

Needs Python 3 with Pillow and fonttools (`pyftsubset`, `brotli`).
