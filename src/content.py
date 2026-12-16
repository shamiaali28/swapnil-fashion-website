"""All text and product data for the Swapnil Fashion site.

To add a new month's products: put the photo in src/photos/, add an entry to
PRODUCTS (newest dates show first in each category), then run:
    python3 src/build.py
"""

PHONE_LOCAL = "01346060769"
PHONE_INTL = "8801346060769"
FACEBOOK_PAGE = "https://www.facebook.com/61588451975304"
FB_POST = "https://www.facebook.com/61588451975304/posts/{}/"
MAPS_URL = "https://www.google.com/maps/search/?api=1&query=Azir+Market+Beanibazar+Sylhet"
SITE_URL = "https://shamiaali28.github.io/swapnil-fashion-website/"
MONTH = {"bn": "ডিসেম্বর", "en": "Dec"}

# Categories in display order.
CATEGORIES = [
    ("saree", {"bn": "বিয়ের শাড়ি", "en": "Wedding sarees"}),
    ("ready", {"bn": "রেডি ব্লাউজ শাড়ি", "en": "Ready-blouse sarees"}),
    ("gown", {"bn": "ব্রাইডাল গাউন", "en": "Bridal gowns"}),
    ("farshi", {"bn": "ফারসি গাউন", "en": "Farshi gowns"}),
]

# crop = (left, top, right, bottom) as fractions of the source photo; the build
# trims it to exactly 3:4 around its centre so nothing can look stretched.
PRODUCTS = [
    {"slug": "orna-saree", "cat": "saree", "day": 10, "post": "122137039647281732",
     "src": "122137039647281732_og.jpg", "crop": (0, .26, 1, 1),
     "bn": "প্রিমিয়াম ওড়না ম্যাচিং শাড়ি", "en": "Premium orna-matching saree",
     "desc_bn": "লাল–মেরুনের ওপর সোনালি ফ্লোরাল এমব্রয়ডারি আর ভারী পাড়।",
     "desc_en": "Gold floral embroidery on red-maroon, with a heavy border."},
    {"slug": "peach-saree", "cat": "saree", "day": 12, "post": "122137221687281732",
     "src": "122137221687281732_og.jpg", "crop": (.52, .28, 1, .8),
     "bn": "পিচ রঙের এমব্রয়ডারি শাড়ি", "en": "Peach embroidered saree"},
    {"slug": "green-saree", "cat": "saree", "day": 13, "post": "122137260717281732",
     "src": "122137260717281732_og.jpg", "crop": (.2, .4, .9, 1),
     "bn": "পেস্তা রঙের কারুকাজ শাড়ি", "en": "Pistachio embroidered saree"},
    {"slug": "ivory-ready", "cat": "ready", "day": 3, "post": "122136454575281732",
     "src": "122136454575281732_og.jpg", "crop": (0, .08, 1, .8),
     "bn": "অফ-হোয়াইট রেডি ব্লাউজ শাড়ি", "en": "Off-white ready-blouse saree"},
    {"slug": "gold-ready", "cat": "ready", "day": 7, "post": "122136794691281732",
     "src": "122136794691281732_og.jpg", "crop": (0, .08, 1, .8),
     "bn": "সোনালি সিকুইন রেডি ব্লাউজ শাড়ি", "en": "Gold sequin ready-blouse saree"},
    {"slug": "mint-ready", "cat": "ready", "day": 14, "post": "122137349031281732",
     "src": "122137349031281732_og.jpg", "crop": (0, .1, 1, .82),
     "bn": "মিন্ট রেডি ব্লাউজ শাড়ি", "en": "Mint ready-blouse saree",
     "offer": "৮,১৮০", "offer_en": "8,180"},
    {"slug": "pink-ready", "cat": "ready", "day": 15, "post": "122137458777281732",
     "src": "122137458777281732_og.jpg", "crop": (.08, 0, .92, .85),
     "bn": "গোলাপি রেডি ব্লাউজ শাড়ি", "en": "Pink ready-blouse saree"},
    {"slug": "maroon-gown", "cat": "gown", "day": 7, "post": "122136792285281732",
     "src": "122136792285281732_og.jpg", "crop": (0, .24, 1, 1),
     "bn": "মেরুন ব্রাইডাল গাউন", "en": "Maroon bridal gown",
     "desc_bn": "মেরুন রঙের গভীরতা আর সোনালি কারুকাজের ছোঁয়া।",
     "desc_en": "Deep maroon with rich gold work."},
    {"slug": "tail-gown", "cat": "gown", "day": 9, "post": "122136977757281732",
     "src": "122137222071281732_og.jpg", "crop": (.1, .54, .78, 1),
     "bn": "পাকিস্তানি ডাবল পার্ট টেইল গাউন", "en": "Pakistani double-part tail gown"},
    {"slug": "red-gown", "cat": "gown", "day": 14, "post": "122137347339281732",
     "src": "122137347339281732_og.jpg", "crop": (.08, 0, .92, .82),
     "bn": "লাল-সোনালি ব্রাইডাল গাউন", "en": "Red and gold bridal gown"},
    {"slug": "farshi-gown", "cat": "farshi", "day": 8, "post": "122136871317281732",
     "src": "122136871317281732_og.jpg", "crop": (0, .3, 1, 1),
     "bn": "মেরুন ফারসি গাউন", "en": "Maroon farshi gown"},
]

T = {
    "bn": {
        "lang": "bn", "title": "স্বপ্নীল ফ্যাশন | বিয়ের শাড়ি, গাউন ও ফারসি — বিয়ানীবাজার, সিলেট",
        "meta": "বিয়ের শাড়ি, রেডি ব্লাউজ শাড়ি, ব্রাইডাল গাউন ও ফারসি। আজির মার্কেট, বিয়ানীবাজার, সিলেট। WhatsApp-এ অর্ডার করুন, সিলেটের ভেতরে ডেলিভারি।",
        "name": "স্বপ্নীল ফ্যাশন", "name_alt": "Swapnil Fashion",
        "other_lang": "English", "other_href": "en/", "home": "./",
        "tag": "আপনার সৌন্দর্যে স্বপ্নীল ছোঁয়া",
        "cats": "বিয়ের শাড়ি, গাউন, ফারসি ও ট্রেল · বিয়ানীবাজার, সিলেট",
        "order": "WhatsApp-এ অর্ডার করুন", "see_new": "নতুন কালেকশন দেখুন",
        "new_title": "ডিসেম্বরের নতুন কালেকশন",
        "new_intro": "এই মাসে আমাদের ফেসবুক পেজে আসা সব নতুন পোশাক। যেটা পছন্দ, তার নিচের বোতাম চাপুন — WhatsApp-এ দাম ও বিস্তারিত জানিয়ে দেবো।",
        "count": "টি", "ask_price": "দাম জানতে WhatsApp করুন", "offer": "অফার মূল্য ৳",
        "card_order": "অর্ডার করুন", "see_fb": "ফেসবুকে দেখুন",
        "wa_msg": "আসসালামু আলাইকুম। আমি এই পোশাকটি নিতে চাই: {name} ({date}-এর পোস্ট)। দাম ও বিস্তারিত জানাবেন?",
        "wa_general": "আসসালামু আলাইকুম। আমি স্বপ্নীল ফ্যাশনের পোশাক সম্পর্কে জানতে চাই।",
        "how_title": "কীভাবে অর্ডার করবেন",
        "steps": ["পছন্দের পোশাকের নিচে “অর্ডার করুন” চাপুন।",
                  "আমরা WhatsApp-এ দাম, রং ও মাপ জানিয়ে দেবো।",
                  "শোরুম থেকে নিয়ে যান, অথবা হোম ডেলিভারি নিন।"],
        "delivery": "ডেলিভারি শুধু সিলেটের ভেতরে।",
        "visit_title": "শোরুমে আসুন",
        "visit_text": "হাতে তুলে দেখলেই বোঝা যায় কাজটা কতটা ভরাট।",
        "addr": ["আজির মার্কেট, ১ নং লেন", "বিয়ানীবাজার, সিলেট"],
        "map": "Google Maps-এ দেখুন", "call": "কল করুন", "phone_disp": "০১৩৪৬-০৬০৭৬৯",
        "promise": "দামে সাশ্রয়ী, কোয়ালিটিতে আপোসহীন",
        "fb": "ফেসবুক পেজ", "copy": "© ২০২৬ স্বপ্নীল ফ্যাশন",
        "bar_wa": "WhatsApp", "bar_call": "কল",
        "shop_alt": "স্বপ্নীল ফ্যাশনের শোরুমে সাজানো শাড়ি",
        "hero_alt": "লাল-সোনালি ব্রাইডাল গাউন",
    },
    "en": {
        "lang": "en", "title": "Swapnil Fashion | Wedding sarees, gowns and farshi — Beanibazar, Sylhet",
        "meta": "Wedding sarees, ready-blouse sarees, bridal gowns and farshi gowns at Azir Market, Beanibazar, Sylhet. Order on WhatsApp, delivery within Sylhet.",
        "name": "Swapnil Fashion", "name_alt": "স্বপ্নীল ফ্যাশন",
        "other_lang": "বাংলা", "other_href": "../", "home": "./",
        "tag": "A dreamy touch to your beauty",
        "cats": "Wedding sarees, gowns, farshi and trail gowns · Beanibazar, Sylhet",
        "order": "Order on WhatsApp", "see_new": "See the new collection",
        "new_title": "New this December",
        "new_intro": "Everything new on our Facebook page this month. Tap the button under any piece and we'll send you the price and details on WhatsApp.",
        "count": "", "ask_price": "Ask for the price on WhatsApp", "offer": "Offer price ৳",
        "card_order": "Order", "see_fb": "See it on Facebook",
        "wa_msg": "Hello, I'm interested in this piece: {name} (posted {date}). Could you send me the price and details?",
        "wa_general": "Hello, I'd like to know more about Swapnil Fashion's collection.",
        "how_title": "How to order",
        "steps": ["Tap “Order” under the piece you like.",
                  "We'll reply on WhatsApp with the price, colours and sizes.",
                  "Collect from the showroom, or get it delivered to your home."],
        "delivery": "We deliver within Sylhet only.",
        "visit_title": "Visit the showroom",
        "visit_text": "Hold it in your hands and you'll see how rich the work is.",
        "addr": ["Azir Market, Lane 1", "Beanibazar, Sylhet"],
        "map": "Open in Google Maps", "call": "Call", "phone_disp": "01346-060769",
        "promise": "Fair prices, no compromise on quality",
        "fb": "Facebook page", "copy": "© 2026 Swapnil Fashion",
        "bar_wa": "WhatsApp", "bar_call": "Call",
        "shop_alt": "Sarees laid out in the Swapnil Fashion showroom",
        "hero_alt": "Red and gold bridal gown",
    },
}
