"""Fixed text for the Swapnil Fashion site (both languages).

Products are not here: the owner manages them at /admin, which saves to
data/catalogue.json. Run `python3 src/build.py` to build into _site/.
"""

PHONE_LOCAL = "01346060769"
PHONE_INTL = "8801346060769"
FACEBOOK_PAGE = "https://www.facebook.com/61588451975304"
FB_POST = "https://www.facebook.com/61588451975304/posts/{}/"
MAPS_URL = "https://www.google.com/maps/search/?api=1&query=Azir+Market+Beanibazar+Sylhet"
SITE_URL = "https://swapnilfashion.sitesake.co.uk/"

# Products and categories live in data/catalogue.json, which the owner edits
# from /admin. Photos are in src/photos/.

# The admin page talks to this Cloudflare Worker (worker/). Set after deploy.
ADMIN_API = "https://swapnil-admin.sitesake.workers.dev"

T = {
    "bn": {
        "lang": "bn", "title": "স্বপ্নীল ফ্যাশন | বিয়ের শাড়ি, গাউন ও ফারসি — বিয়ানীবাজার, সিলেট",
        "meta": "বিয়ের শাড়ি, রেডি ব্লাউজ শাড়ি, ব্রাইডাল গাউন ও ফারসি। আজির মার্কেট, বিয়ানীবাজার, সিলেট। WhatsApp-এ অর্ডার করুন, সিলেটের ভেতরে ডেলিভারি।",
        "name": "স্বপ্নীল ফ্যাশন", "name_alt": "Swapnil Fashion",
        "other_lang": "English", "other_href": "en/", "home": "./",
        "tag": "আপনার সৌন্দর্যে স্বপ্নীল ছোঁয়া",
        "cats": "বিয়ের শাড়ি, গাউন, ফারসি ও ট্রেল · বিয়ানীবাজার, সিলেট",
        "order": "WhatsApp-এ অর্ডার করুন", "see_new": "নতুন কালেকশন দেখুন",
        "new_title": "নতুন কালেকশন",
        "new_intro": "আমাদের নতুন পোশাকগুলো দেখুন। যেটা পছন্দ, তার নিচের বোতাম চাপুন — WhatsApp-এ দাম ও বিস্তারিত জানিয়ে দেবো।",
        "count": "টি", "ask_price": "দাম জানতে WhatsApp করুন", "offer": "অফার মূল্য ৳", "price": "দাম ৳",
        "offer_badge": "অফার", "sold_badge": "বিক্রি হয়ে গেছে", "sold_note": "এটি বিক্রি হয়ে গেছে",
        "ask_similar": "এরকম আরও আছে?",
        "wa_similar": "আসসালামু আলাইকুম। এই পোশাকটি বিক্রি হয়ে গেছে দেখলাম: {name}। এরকম আর কিছু আছে?",
        "card_order": "অর্ডার করুন", "see_fb": "ফেসবুকে দেখুন",
        "wa_msg": "আসসালামু আলাইকুম। আমি এই পোশাকটি নিতে চাই: {name}। দাম ও বিস্তারিত জানাবেন?",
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
        "new_title": "New collection",
        "new_intro": "Browse our latest pieces. Tap the button under any piece and we'll send you the price and details on WhatsApp.",
        "count": "", "ask_price": "Ask for the price on WhatsApp", "offer": "Offer price ৳", "price": "Price ৳",
        "offer_badge": "Offer", "sold_badge": "Sold out", "sold_note": "This piece has sold",
        "ask_similar": "Ask for similar",
        "wa_similar": "Hello, I saw this piece has sold: {name}. Do you have anything similar?",
        "card_order": "Order", "see_fb": "See it on Facebook",
        "wa_msg": "Hello, I'm interested in this piece: {name}. Could you send me the price and details?",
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
