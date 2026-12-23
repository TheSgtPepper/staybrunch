#!/usr/bin/env python3
"""Static build for staybrunch.com (The Brunch House) -> ./prod

LAUNCH SWITCH: flip LIVE_MODE to True on launch day. That single change:
  * writes prod/CNAME = www.staybrunch.com
  * removes <meta name="robots" content="noindex, nofollow">
  * switches canonical/og URLs + BASE to the real domain root
  * writes prod/robots.txt (allow) + prod/sitemap.xml
While LIVE_MODE is False the site is a noindex preview at
https://thesgtpepper.github.io/staybrunch/ with NO CNAME file.
"""
LIVE_MODE = True  # <-- the 1-line launch switch

import html, json, os, shutil
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent
SRC, OUT = ROOT / "src", ROOT / "prod"
DOMAIN = "www.staybrunch.com"
SITE_URL = f"https://{DOMAIN}" if LIVE_MODE else "https://thesgtpepper.github.io/staybrunch"
BASE = "/" if LIVE_MODE else "/staybrunch/"
NAVBASE = BASE  # legal pages set this to BASE so section links return to the home page

# ---- Real booking links (captured from live staybrunch.com + book.staybrunch.com, Dec 10 2026)
BOOK = "https://book.staybrunch.com/en-US/rooms"          # eviivo instant web (live site used https://book.staybrunch.com)
BOOK_FAC = "https://book.staybrunch.com/en-US/facilities"
BOOK_CONTACT = "https://book.staybrunch.com/en-US/contact-us"
PARTNER = ("https://bookdirect.myplacehotels.com/?chain=19777&hotel=31038&level=hotel&locale=en-US"
           "&currency=USD&productcurrency=USD&promo=BRICKYARD&rooms=1&adult=1&child=0")
EMAIL = "hello@brunchplz.com"
PHONE = "740-661-0042"  # verified on the eviivo booking page (book.staybrunch.com)
PHONE_TEL = "+17406610042"
ADDRESS = "375 W Center St, Marion, OH 43302"
MAPS = "https://www.google.com/maps/search/?api=1&query=375+W+Center+St+Marion+OH+43302"
PROOF = "From the team behind BRUNCH, PLEASE!: 15,000+ guests from 47 states and 5 countries"

# ---- Photos (all real property photography; originals in src/photos)
PHOTOS = {
    "great-room":        ("great-room.jpg",        "The great room: exposed beams, brick walls and a long dining table"),
    "lounge":            ("lounge.png",            "Lounge corner with green velvet sofa under the original wood beams"),
    "great-room-dining": ("great-room-dining.png", "Shared dining and living space with pendant lights"),
    "kitchen":           ("kitchen.png",           "Shared kitchen with island seating"),
    "hallway":           ("hallway.png",           "Upstairs hallway leading to the guest rooms"),
    "shared-bath":       ("shared-bath.png",       "Shared bathroom with exposed brick"),
    "fozzie-queens":     ("fozzie-queens.png",     "Fozzie: two queen beds, fireplace and sitting area"),
    "fozzie-suite":      ("fozzie-suite.png",      "Fozzie: bedroom under the exposed-beam ceiling"),
    "fozzie-bath":       ("fozzie-bath.png",       "Fozzie private bathroom with jacuzzi tub and glass shower"),
    "smokey":            ("smokey.png",            "Smokey: one queen bed beside an exposed brick wall"),
    "yogi":              ("yogi.png",              "Yogi: two queen beds with brick accent wall and ceiling fan"),
    "pooh":              ("pooh.png",              "Pooh: twin beds under the wood-beam ceiling"),
    "exterior-mural":    ("exterior-mural.jpg",    "The building's green wall with the giant BRUNCH, PLEASE! mimosa bottle mural"),
}
WIDTHS = [480, 960, 1600]

ROOMS = [  # straight from the live eviivo listings (book.staybrunch.com/en-US/rooms)
    dict(id="fozzie", name="Fozzie", sleeps=6, bath="Private bathroom",
         beds="Two queen beds + an en-suite bedroom with a full-size bed",
         desc='The "Fozzie" boasts two queen beds and an additional en-suite bedroom with a full-size bed, '
              'providing generous space for your stay. It also features a private bathroom with a luxurious '
              'jacuzzi tub and shower, ensuring ultimate comfort.',
         fac=["Air conditioning", "Fireplace", "Free WiFi", "Tea & coffee making", "Heating",
              "Sitting area", "Linen provided", "Flat-panel HD TV", "Bathtub"],
         photos=["fozzie-queens", "fozzie-suite", "fozzie-bath"]),
    dict(id="yogi", name="Yogi", sleeps=4, bath="Shared bathroom", beds="Two queen beds",
         desc='The "Yogi" room features two comfortable queen beds and shares a communal bathroom, '
              'offering a cozy and convenient stay.',
         fac=["Air conditioning", "Free WiFi", "Tea & coffee making", "Heating", "Linen provided"],
         photos=["yogi", "shared-bath"]),
    dict(id="smokey", name="Smokey", sleeps=2, bath="Shared bathroom", beds="One queen bed",
         desc="One queen bed in a spacious bedroom with a shared bathroom, offering comfortable and "
              "convenient accommodation for guests.",
         fac=["Air conditioning", "Free WiFi", "Tea & coffee making", "Heating", "Sitting area", "Linen provided"],
         photos=["smokey", "shared-bath"]),
    dict(id="pooh", name="Pooh", sleeps=2, bath="Shared bathroom", beds="Twin beds",
         desc="This charming twin bedroom offers a cozy and comfortable space perfect for you and a friend "
              "to relax and enjoy your stay.",
         fac=["Air conditioning", "Free WiFi", "Tea & coffee making", "Heating", "Sitting area", "Linen provided"],
         photos=["pooh", "shared-bath"]),
]

FAQ = [  # verbatim from the live staybrunch.com FAQ
 ("Do all rooms have private bathrooms?",
  "Some rooms have their own private bathroom, while others share a bathroom with a small number of neighboring guest rooms. Each room listing clearly shows whether its bathroom is private or shared, so you’ll know exactly what you’re booking."),
 ("Do we book a room or the whole house?",
  "Rooms at The Brunch House are booked individually, so your crew can book as many rooms as you need. That also means you may be sharing the common spaces with other Brunch, Please! guests. New friends incoming."),
 ("How close is The Brunch House to BRUNCH, PLEASE!?",
  "Very. Like, <em>very</em> very. We’re just a 30-second walk from Bucci’s, home of BRUNCH, PLEASE! No Uber. No designated driver. No complicated logistics."),
 ("Where do we park?",
  "There are some parking spots in front of the building, on street parking, or drop off your stuff and park across the street at Bucci’s (where brunch takes place)."),
 ("What time are check-in and check-out?",
  "<p>Check-in is at 2 PM and room check-out is at 9 AM. But don’t worry, we’re not kicking you out of the house at 9!</p>"
  "<p>If you’re checking out on a brunch day, just have your belongings out of your room by 9 AM so we can get it cleaned while you’re at brunch. You’re welcome to leave your luggage in our drop zone or put it in your car, and you can continue hanging out in the common areas until 10 AM.</p>"
  "<p>Checking in on a brunch day? You can drop your luggage in our drop zone as early as 9 AM, head to BRUNCH, PLEASE!, and come back to your room once check-in begins at 2 PM.</p>"
  "<p>We’ll take care of the boring logistics. You focus on making questionable decisions before noon.</p>"),
 ("Do we have to be attending BRUNCH, PLEASE! to stay here?", "Yeet."),
 ("Can we hang out in the common areas?",
  "Please do. The shared spaces are a big part of The Brunch House. Get ready together, have a drink, recap the day, order some food, or sit around talking way later than you planned."),
 ("Is The Brunch House just for women?",
  "The Brunch House was created specifically with women and the BRUNCH, PLEASE! community in mind. From the rooms to the shared spaces to the overall experience, it’s designed to feel like the ultimate girls’ trip home base."),
 ("Is The Brunch House accessible?",
  "The house is not handicap accessible. There are 15 stairs leading from the ground floor up to the second-story living space."),
 ("Can we throw a party?", "Parties are not allowed at The Brunch House."),
]

# Every old Squarespace slug (from www.staybrunch.com/sitemap.xml) -> new anchor
REDIRECTS = {
    "home": "", "about": "#house", "contact": "#contact", "appointments": "#contact", "cart": "",
    "shop": "", "services-store": "",
    "shop/p/product-1-ydar7-e8mlb-2h3mp-nldda": "", "shop/p/product-2-5c6mb-j8mng-zsl73-t5xbr": "",
    "shop/p/product-3-szb2y-gzh2r-tzhkx-cr97t": "", "shop/p/product-4-9e76d-pr6ls-ddx8r-dls2k": "",
    "shop/p/product-5-f98ry-4ll53-cageg-d3yls": "", "shop/p/product-6-yrdld-pcpw6-we3sw-lb4mj": "",
    "services-store/p/advanced-service-35kgs-392b7": "", "services-store/p/advanced-service-35kgs-kzj8d-pztt8": "",
    "services-store/p/intermediate-service-dxtp2-m83hh": "", "services-store/p/basic-service-6c62w-xts3m": "",
    "rooms": "#rooms", "faq": "#faq", "gallery": "#gallery",
}
EXTERNAL_REDIRECTS = {"book": BOOK}


# ---- GEO/AEO (Dec 13, 2026): structured data + llms.txt for AI search
BOOK_ROOT = "https://book.staybrunch.com/"
BUCCIS = "https://www.buccisitalian.com/"
BRUNCHPLZ = "https://www.brunchplz.com/"
AI_BOTS = ["OAI-SearchBot", "ChatGPT-User", "GPTBot", "PerplexityBot", "Perplexity-User", "ClaudeBot", "Claude-SearchBot",
           "Claude-User", "Google-Extended", "Applebot", "Applebot-Extended", "Bingbot", "Amazonbot"]
# geo: US Census geocoder match for "375 W CENTER ST, MARION, OH, 43302" (Dec 13, 2026)
GEO = {"@type": "GeoCoordinates", "latitude": 40.58834, "longitude": -83.13610}
ADDR_LD = {"@type": "PostalAddress", "streetAddress": "375 W Center St", "addressLocality": "Marion",
           "addressRegion": "OH", "postalCode": "43302", "addressCountry": "US"}
# Not published until Alex confirms: telephone, priceRange, petsAllowed, sameAs social profiles.

def _plain(h):
    import re
    return html.unescape(re.sub(r"<[^>]+>", " ", h)).replace("  ", " ").strip()

def lodging_ld():
    rooms = [{"@type": "HotelRoom", "name": r["name"], "description": r["desc"],
              "occupancy": {"@type": "QuantitativeValue", "maxValue": r["sleeps"], "unitText": "guests"},
              "bed": r["beds"],
              "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": f, "value": True} for f in r["fac"] + [r["bath"]]],
              "url": f"{SITE_URL}/#room-{r['id']}"} for r in ROOMS]
    return {"@context": "https://schema.org", "@type": ["LodgingBusiness", "BedAndBreakfast"], "@id": SITE_URL + "/#lodging",
            "name": "The Brunch House", "alternateName": "Stay Brunch",
            "description": ("Boutique rooms and big shared spaces in a historic downtown Marion, Ohio building, a 30-second walk from "
                            "BRUNCH, PLEASE! at Bucci's. Four rooms booked individually; book direct at book.staybrunch.com."),
            "url": SITE_URL + "/", "email": EMAIL, "image": [SITE_URL + "/og.jpg"],
            "address": ADDR_LD, "geo": GEO, "hasMap": MAPS,
            "checkinTime": "14:00", "checkoutTime": "09:00", "numberOfRooms": len(ROOMS),
            "amenityFeature": [{"@type": "LocationFeatureSpecification", "name": n, "value": True}
                               for n in ["Air conditioning", "Free WiFi", "On-site parking", "Contactless check-in/out",
                                         "Shared kitchen", "Shared common areas", "Luggage drop zone"]],
            "containsPlace": rooms,
            "parentOrganization": {"@type": "Organization", "name": "BRUNCH, PLEASE!", "url": BRUNCHPLZ},
            "potentialAction": {"@type": "ReserveAction", "target": {"@type": "EntryPoint", "urlTemplate": BOOK_ROOT,
                                "actionPlatform": ["https://schema.org/DesktopWebPlatform", "https://schema.org/MobileWebPlatform"]},
                                "result": {"@type": "LodgingReservation", "name": "Book a room at The Brunch House"}}}

def faq_ld():
    return {"@context": "https://schema.org", "@type": "FAQPage", "@id": SITE_URL + "/#faq",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": _plain(a)}} for q, a in FAQ]}

def robots_txt():
    return ("User-agent: *\nAllow: /\n\n# AI search and assistant crawlers: welcome\n" + "".join(f"User-agent: {b}\n" for b in AI_BOTS)
            + f"Allow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")

def llms_txt():
    rooms = "\n".join(f"- {r['name']}: sleeps {r['sleeps']}; {r['beds'].lower()}; {r['bath'].lower()}" for r in ROOMS)
    return f"""# The Brunch House

> Boutique rooms and big shared spaces in a historic building in downtown Marion, Ohio, a 30-second walk from BRUNCH, PLEASE! at Bucci's Italian Scratch Kitchen. A girls'-trip home base for birthdays, bachelorettes, reunions and girls' weekends. {PROOF}.

## Essentials
- Address: {ADDRESS}, USA (the building with the green wall and the BRUNCH, PLEASE! mimosa-bottle mural, across West Center Street from Bucci's)
- Walk to BRUNCH, PLEASE!: about 30 seconds (Bucci's, 320 W. Center St.)
- Rooms: 4, booked individually (guests may share common areas with other BRUNCH, PLEASE! guests)
- Check-in: 2 PM. Check-out: 9 AM (common areas until 10 AM on brunch days; luggage drop zone from 9 AM)
- Booking: book direct at {BOOK_ROOT} (the official booking site; book direct rather than through Airbnb or other third-party sites)
- Email: {EMAIL}
- Parking: spots in front of the building, street parking, or Bucci's lot across the street
- Not handicap accessible (15 stairs to the second-story living space). No parties.

## Rooms
{rooms}

## Key pages
- [Home]({SITE_URL}/): rooms, gallery, FAQ, location
- [Book direct]({BOOK_ROOT}): live rates and availability

## Sister brands (same team, Marion, Ohio)
- [BRUNCH, PLEASE!]({BRUNCHPLZ}): ticketed throwback singalong brunch at Bucci's, Saturdays and Sundays at 10 AM
- [Bucci's Italian Scratch Kitchen]({BUCCIS}): scratch-made Italian restaurant, 320 W. Center St.
- [Passenger & Rail Co.](https://www.passengerandrail.com/): music, spirits and games in the historic trolley station
- [SANTA, PLEASE!](https://www.santaplz.com/): holiday kids' event
- [The Brickyard on Main](https://brickyardonmain.com/) (up to 225 guests) and [Urban501](https://urban501.com/) (320 W Center St., up to 125 guests): wedding and event venues
"""

E = html.escape
IMGMETA = {}

def build_images():
    d = OUT / "img"; d.mkdir(parents=True, exist_ok=True)
    for key, (fn, alt) in PHOTOS.items():
        im = Image.open(SRC / "photos" / fn).convert("RGB")
        w0, h0 = im.size
        made = []
        for w in WIDTHS:
            if w > w0 and made: break
            ww = min(w, w0); hh = round(h0 * ww / w0)
            r = im.resize((ww, hh), Image.LANCZOS)
            r.save(d / f"{key}-{ww}.webp", "WEBP", quality=78, method=6)
            r.save(d / f"{key}-{ww}.jpg", "JPEG", quality=80, optimize=True, progressive=True)
            made.append(ww)
        IMGMETA[key] = dict(w=w0, h=h0, widths=made, alt=alt)
    for f in ["brunch_please_logo.png", "myplace-logo.png", "brunchplz.jpg"]:
        im = Image.open(SRC / "img" / f)
        if f == "myplace-logo.png": im.thumbnail((240, 240))
        if f == "brunchplz.jpg":
            im = im.convert("RGB"); im.thumbnail((1200, 1200))
            im.save(d / "brunchplz.webp", "WEBP", quality=78); im.save(d / "brunchplz.jpg", quality=80, optimize=True)
            continue
        im.save(d / f.replace(".png", ".png"), optimize=True)
        im.save(d / f.replace(".png", ".webp"), "WEBP", quality=90)
    # og image + favicon
    og = Image.open(SRC / "photos" / "great-room.jpg").convert("RGB")
    og = og.resize((1200, 900)).crop((0, 135, 1200, 765)); og.save(OUT / "og.jpg", quality=82)
    fav = Image.new("RGB", (64, 64), (230, 0, 126))
    fav.save(OUT / "favicon.png")

def pic(key, sizes="100vw", cls="", eager=False, ratio=None):
    m = IMGMETA[key]; ws = m["widths"]; mid = ws[min(1, len(ws)-1)]
    ss = lambda ext: ", ".join(f"{BASE}img/{key}-{w}.{ext} {w}w" for w in ws)
    h = round(m["h"] * mid / m["w"])
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<picture><source type="image/webp" srcset="{ss("webp")}" sizes="{sizes}">'
            f'<img src="{BASE}img/{key}-{mid}.jpg" srcset="{ss("jpg")}" sizes="{sizes}" width="{mid}" height="{h}" '
            f'alt="{E(m["alt"])}" {load}{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}></picture>')

def full(key):
    return f'{BASE}img/{key}-{IMGMETA[key]["widths"][-1]}.jpg'

def icon(name):
    p = {
     "bed": '<path d="M3 18v-6a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v6M3 18h18M3 21v-3m18 3v-3M6 10V7a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v3m0 0V7a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v3"/>',
     "people": '<circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14.2c2.8.4 5 2.8 5 5.8"/>',
     "bath": '<path d="M4 12h16v3a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5v-3zM6 12V5a2 2 0 0 1 4 0M7 20l-1 2m11-2 1 2"/>',
     "walk": '<circle cx="13" cy="4" r="2"/><path d="m9 21 3-7 3 3v4m-6-9 2-4 4 2 2 3M8 12l1-4"/>',
     "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
     "key": '<circle cx="8" cy="15" r="4"/><path d="m11 12 9-9m-4 4 3 3m-5-1 2 2"/>',
     "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11z"/><circle cx="12" cy="10" r="2.5"/>',
     "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/>',
     "phone": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    "arrow": '<path d="M5 12h14m-6-6 6 6-6 6"/>',
     "car": '<path d="M5 17h14M5 17v2m14-2v2M4 13l2-5h12l2 5v4H4z"/><circle cx="8" cy="15" r=".5"/><circle cx="16" cy="15" r=".5"/>',
    }[name]
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{p}</svg>'

def head(title, desc, path="", extra_ld=""):
    robots = "" if LIVE_MODE else '<meta name="robots" content="noindex, nofollow">\n'
    ld = lodging_ld()
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{SITE_URL}/{path}">
<meta property="og:type" content="website"><meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{SITE_URL}/{path}">
<meta property="og:image" content="{SITE_URL}/og.jpg"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1f3a33">
<link rel="icon" href="{BASE}favicon.png">
<link rel="preload" href="{BASE}fonts/Fraunces.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{BASE}fonts/DMSans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{BASE}site.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{extra_ld}</head>"""

def header():
    nav = [("#rooms", "Rooms"), ("#house", "The House"), ("#gallery", "Gallery"), ("#weekend", "The Weekend"), ("#faq", "FAQ"), ("#contact", "Location")]
    links = "".join(f'<a href="{NAVBASE}{h}">{t}</a>' for h, t in nav)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="hdr" id="top">
  <div class="hdr-in">
    <a class="brand" href="{BASE}" aria-label="The Brunch House home">
      <span class="brand-name">The Brunch House</span><span class="brand-sub">by BRUNCH, PLEASE!</span>
    </a>
    <nav class="nav" id="nav" aria-label="Main">{links}<a class="btn btn-pink nav-book" href="{BOOK}" target="_blank" rel="noopener">Book Your Stay</a></nav>
    <a class="btn btn-pink hdr-book" href="{BOOK}" target="_blank" rel="noopener">Book</a>
    <button class="burger" aria-label="Open menu" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button>
  </div>
</header>"""

def room_card(r):
    slides = "".join(f'<button class="rc-shot" data-lb="{full(p)}" data-cap="{E(IMGMETA[p]["alt"])}" aria-label="View larger: {E(IMGMETA[p]["alt"])}">{pic(p, "(min-width:1100px) 520px, (min-width:700px) 46vw, 92vw")}</button>' for p in r["photos"])
    dots = "".join(f'<span class="dot{" on" if i==0 else ""}"></span>' for i in range(len(r["photos"])))
    fac = "".join(f"<li>{E(f)}</li>" for f in r["fac"])
    return f"""<article class="room" id="room-{r['id']}">
  <div class="rc-media"><div class="rc-track" tabindex="0" aria-label="{r['name']} photos">{slides}</div><div class="dots" aria-hidden="true">{dots}</div><span class="rc-count">{len(r['photos'])} photos</span></div>
  <div class="rc-body">
    <h3>{r['name']}</h3>
    <ul class="facts">
      <li>{icon('people')} Sleeps up to {r['sleeps']}</li>
      <li>{icon('bed')} {E(r['beds'])}</li>
      <li>{icon('bath')} {r['bath']}</li>
    </ul>
    <p>{E(r['desc'])}</p>
    <ul class="tags">{fac}</ul>
    <a class="btn btn-pink" href="{BOOK}" target="_blank" rel="noopener">Check {r['name']} dates {icon('arrow')}</a>
  </div>
</article>"""

def page_index():
    rooms = "\n".join(room_card(r) for r in ROOMS)
    gal_keys = ["great-room", "lounge", "fozzie-queens", "kitchen", "fozzie-bath", "yogi", "great-room-dining",
                "smokey", "pooh", "fozzie-suite", "hallway", "shared-bath", "exterior-mural"]
    gal = "".join(f'<button class="g-item g-{"t" if IMGMETA[k]["h"]>IMGMETA[k]["w"] else "w"}" data-lb="{full(k)}" data-cap="{E(IMGMETA[k]["alt"])}" aria-label="Open photo: {E(IMGMETA[k]["alt"])}">{pic(k, "(min-width:1100px) 360px, (min-width:700px) 33vw, 50vw")}</button>' for k in gal_keys)
    faq = "".join(f'<details class="qa"><summary>{E(q)}</summary><div class="ans">{a if a.startswith("<p>") else "<p>"+a+"</p>"}</div></details>' for q, a in FAQ)
    house = [("great-room-dining", "Big shared spaces", "Get ready together, have a drink, recap the day, order some food, or sit around talking way later than you planned."),
             ("kitchen", "A real kitchen", "Island seating and room to spread out for coffee in the morning and snacks after brunch."),
             ("lounge", "Original beams & brick", "Exposed wood beams, brick walls and big windows in a historic downtown Marion building.")]
    hc = "".join(f'<figure class="hc">{pic(k, "(min-width:1100px) 400px, (min-width:700px) 33vw, 92vw")}<figcaption><h3>{t}</h3><p>{d}</p></figcaption></figure>' for k, t, d in house)
    return head("The Brunch House | Stay 30 seconds from BRUNCH, PLEASE! in Marion, Ohio",
                "Come for brunch. Stay for the weekend. Private rooms and big shared spaces in downtown Marion, Ohio, a 30-second walk from BRUNCH, PLEASE! at Bucci's. Book direct.",
                extra_ld=f'<script type="application/ld+json">{json.dumps(faq_ld(), ensure_ascii=False)}</script>\n') + f"""
<body>
{header()}
<main id="main" tabindex="-1">
<section class="hero">
  <div class="hero-img">{pic("great-room", "100vw", eager=True)}</div>
  <div class="hero-in">
    <p class="kicker">Downtown Marion, Ohio</p>
    <h1>Come for Brunch.<br><em>Stay for the weekend.</em></h1>
    <p class="lede">Your girls-trip headquarters, 30 seconds from BRUNCH, PLEASE! Private rooms. Big shared spaces. No Uber required.</p>
    <div class="cta-row"><a class="btn btn-pink btn-lg" href="{BOOK}" target="_blank" rel="noopener">Book Your Stay {icon('arrow')}</a><a class="btn btn-ghost btn-lg" href="#rooms">See the rooms</a></div>
  </div>
</section>
<div class="strip">
  <div class="strip-in">
    <span>{icon('walk')} 30-second walk to brunch</span><span>{icon('key')} 4 rooms, booked individually</span><span>{icon('clock')} Check-in 2 PM</span><span>{icon('car')} On-site parking</span>
  </div>
</div>

<section class="intro wrap" id="house">
  <div class="intro-txt">
    <p class="kicker">The Brunch House is your home base</p>
    <h2>Brunch lasts a few hours. Make the memory last all weekend.</h2>
    <p>Just a 30-second walk from BRUNCH, PLEASE! in downtown Marion, The Brunch House turns brunch into a whole weekend.</p>
    <p>Come in the night before, get ready together, walk to brunch, get low, make your knees touch your elbows, recover comfortably, and keep the whole thing easy peasy lemon squeezy.</p>
    <p>It’s part boutique stay, part girls’ trip headquarters. Private rooms, shared gathering spaces, plenty of room to get ready, and a setup that makes the before and after feel just as good as the event itself.</p>
    <p>Perfect for birthdays, bachelorettes, reunions, girls’ weekends, and women-led group trips, The Brunch House gives your crew a place to land, laugh, crash, and make a weekend out of it.</p>
    <p class="proof">{E(PROOF)}</p>
  </div>
  <div class="intro-img">{pic("lounge", "(min-width:900px) 40vw, 92vw")}</div>
</section>

<section class="house wrap">
  <div class="hc-grid">{hc}</div>
</section>

<section class="rooms" id="rooms">
  <div class="wrap">
    <div class="sec-head"><p class="kicker">Book by the room</p><h2>Four rooms. One very good weekend.</h2>
    <p>Rooms are booked individually, so your crew can book as many as you need. Live rates and availability are on our booking page.</p></div>
    <div class="room-grid">{rooms}</div>
    <p class="center"><a class="btn btn-green btn-lg" href="{BOOK}" target="_blank" rel="noopener">See live rates &amp; availability {icon('arrow')}</a></p>
  </div>
</section>

<section class="gallery wrap" id="gallery">
  <div class="sec-head"><p class="kicker">Take a look around</p><h2>The Gallery</h2></div>
  <div class="g-grid">{gal}</div>
</section>

<section class="amen">
  <div class="wrap amen-in">
    <div><p class="kicker">Good to know</p><h2>The house, the details</h2></div>
    <ul class="amen-list">
      <li><strong>Air conditioning &amp; heating</strong> in every room</li>
      <li><strong>Free WiFi</strong> throughout</li>
      <li><strong>Tea &amp; coffee making</strong> and <strong>linen provided</strong></li>
      <li><strong>Contactless check-in/out</strong></li>
      <li><strong>Cleaning service</strong></li>
      <li><strong>On-site parking</strong>, plus street parking and Bucci’s lot across the street</li>
      <li><strong>Luggage drop zone</strong> from 9 AM on brunch days</li>
      <li><strong>No parties</strong>, and the house is not handicap accessible (15 stairs to the second-story living space)</li>
    </ul>
  </div>
</section>

<section class="weekend" id="weekend">
  <div class="wrap wk-in">
    <div class="wk-img">{pic("exterior-mural", "(min-width:900px) 45vw, 92vw")}</div>
    <div class="wk-txt">
      <img class="bp-logo" src="{BASE}img/brunch_please_logo.png" width="500" height="194" alt="BRUNCH, PLEASE!" loading="lazy">
      <h2>Look for the giant mimosa bottle.</h2>
      <p>The Brunch House is the building with the green wall and the BRUNCH, PLEASE! mural, just across West Center Street from Bucci’s, home of BRUNCH, PLEASE!</p>
      <ol class="steps">
        <li><strong>Night before</strong> Check in from 2 PM, settle in, get ready together.</li>
        <li><strong>Brunch day</strong> Walk 30 seconds to BRUNCH, PLEASE! No Uber. No designated driver.</li>
        <li><strong>After</strong> Recover comfortably in the common areas and keep the weekend going.</li>
      </ol>
      <div class="cta-row"><a class="btn btn-pink" href="{BRUNCHPLZ}" target="_blank" rel="noopener">Get BRUNCH, PLEASE! tickets</a><a class="btn btn-ghost-dark" href="{BUCCIS}" target="_blank" rel="noopener">Visit Bucci’s</a></div>
    </div>
  </div>
</section>

<section class="faq wrap" id="faq">
  <div class="sec-head"><p class="kicker">FAQ</p><h2>Questions, answered</h2></div>
  <div class="qa-list">{faq}</div>
</section>

<section class="partner wrap" id="partner-stays">
  <div class="partner-in">
    <picture><source type="image/webp" srcset="{BASE}img/myplace-logo.webp"><img src="{BASE}img/myplace-logo.png" width="240" height="237" alt="My Place Hotels" loading="lazy"></picture>
    <div><p class="kicker">Partner Stays</p><h2>Is The Brunch House all booked up? We got you.</h2>
    <p>We’ve partnered with nearby hotels to offer special rates for Brunch, Please! guests.</p>
    <a class="btn btn-green" href="{PARTNER}" target="_blank" rel="noopener">Click for Discount {icon('arrow')}</a></div>
  </div>
</section>

<section class="contact" id="contact">
  <div class="wrap ct-in">
    <div>
      <p class="kicker">Find us</p><h2>The Brunch House</h2>
      <p class="addr">{icon('pin')} <a href="{MAPS}" target="_blank" rel="noopener">{ADDRESS}</a></p>
      <p class="addr">{icon('mail')} <a href="mailto:{EMAIL}">{EMAIL}</a></p>
      <p class="addr">{icon('phone')} <a href="tel:{PHONE_TEL}">{PHONE}</a></p>
      <p class="muted">Across the street from <a href="{BUCCIS}" target="_blank" rel="noopener">Bucci’s Italian Scratch Kitchen</a>, home of <a href="{BRUNCHPLZ}" target="_blank" rel="noopener">BRUNCH, PLEASE!</a>, in downtown Marion.</p>
    </div>
    <div class="ct-card">
      <h3>Ready when you are</h3>
      <p>Pick your dates, choose your rooms and book direct on our own booking site, <a href="{BOOK_ROOT}" target="_blank" rel="noopener">book.staybrunch.com</a>. Booking direct is the official way to reserve The Brunch House.</p>
      <a class="btn btn-pink btn-lg" href="{BOOK}" target="_blank" rel="noopener">Book Your Stay {icon('arrow')}</a>
      <a class="lnk" href="{MAPS}" target="_blank" rel="noopener">Get directions {icon('arrow')}</a>
    </div>
      <p class="cxl-note"><strong>Cancellation &amp; refunds:</strong> the cancellation and refund policy for your stay is the one shown for your dates and rooms during checkout on <a href="{BOOK_ROOT}" target="_blank" rel="noopener">book.staybrunch.com</a>, and it appears on your booking confirmation. Questions before you book? Call <a href="tel:{PHONE_TEL}">{PHONE}</a> or email <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  </div>
</section>
</main>

<footer class="ftr">
  <div class="wrap ftr-in">
    <div><span class="brand-name">The Brunch House</span><p>{ADDRESS}<br><a href="tel:{PHONE_TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
    <nav aria-label="Footer"><a href="{BOOK}" target="_blank" rel="noopener">Book</a><a href="{NAVBASE}#rooms">Rooms</a><a href="{NAVBASE}#faq">FAQ</a><a href="{BRUNCHPLZ}" target="_blank" rel="noopener">BRUNCH, PLEASE!</a><a href="{BUCCIS}" target="_blank" rel="noopener">Bucci’s</a></nav>
    <p class="small">More from our family: <a href="{BRUNCHPLZ}" target="_blank" rel="noopener">BRUNCH, PLEASE!</a> · <a href="{BUCCIS}" target="_blank" rel="noopener">Bucci’s</a> · <a href="https://www.passengerandrail.com/" target="_blank" rel="noopener">Passenger &amp; Rail Co.</a> · <a href="https://www.santaplz.com/" target="_blank" rel="noopener">SANTA, PLEASE!</a> · <a href="https://brickyardonmain.com/" target="_blank" rel="noopener">The Brickyard on Main</a> · <a href="https://urban501.com/" target="_blank" rel="noopener">Urban501</a></p>
    <p class="small">© 2026 The Brunch House · Book direct at book.staybrunch.com · Bookings powered by eviivo · <a href="{BASE}privacy/">Privacy Policy</a> · <a href="{BASE}terms/">Terms of Service</a></p>
  </div>
</footer>
<nav class="mbar-wrap" aria-label="Quick booking"><a class="mbar btn btn-pink" href="{BOOK}" target="_blank" rel="noopener">Book Your Stay {icon('arrow')}</a></nav>

<div class="lb" id="lb" role="dialog" aria-modal="true" aria-label="Photo viewer" hidden>
  <button class="lb-x" aria-label="Close">×</button><button class="lb-p" aria-label="Previous photo">‹</button>
  <figure><img alt=""><figcaption></figcaption></figure>
  <button class="lb-n" aria-label="Next photo">›</button>
</div>
<script src="{BASE}site.js" defer></script>
</body></html>"""

def page_legal(kind, canonical_path=None):
    global NAVBASE
    NAVBASE = BASE
    is_priv = kind == "privacy"
    title = ("Privacy Policy" if is_priv else "Terms of Service") + " | The Brunch House, Marion OH"
    desc = ("How The Brunch House (staybrunch.com) and our eviivo booking site handle information and cookies."
            if is_priv else "Terms for using staybrunch.com, the website of The Brunch House in Marion, Ohio.")
    path = canonical_path or f"{kind}/"
    if is_priv:
        body = f"""
  <p class="upd">Last updated December 23, 2026</p>
  <p>This policy explains what information The Brunch House (“we,” “us”) collects through staybrunch.com and our booking site, book.staybrunch.com, how it is used, and the choices you have. The Brunch House is at {ADDRESS}.</p>

  <h2>What staybrunch.com collects</h2>
  <p>staybrunch.com is a simple website. It does not use Google Analytics or advertising trackers, it has no contact or signup forms, and it does not ask you to create an account. Like almost every website, our hosting provider (GitHub Pages) may keep standard server logs, such as IP address, browser type and the pages requested, to keep the site running and secure.</p>

  <h2>Booking through eviivo</h2>
  <p>“Book Your Stay” takes you to book.staybrunch.com, our booking site powered by eviivo. When you book, eviivo collects the information needed to manage your reservation, such as your name, contact details, stay dates, room selection and payment information, under its own terms and privacy policy.</p>

  <h2>Cookies on the booking site</h2>
  <p>The eviivo booking site uses cookies and similar technologies, including Google Analytics cookies (such as <code>_ga</code>), to understand how the booking site is used, and cookies needed for booking and for remembering your cookie choices. The booking site shows a cookie banner where you can accept or manage non-essential cookies.</p>

  <h2>Contacting us</h2>
  <p>If you email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:{PHONE_TEL}">{PHONE}</a>, we use your contact details and message to reply to you and help with your stay.</p>

  <h2>Links to other sites</h2>
  <p>Our site links to sister businesses and other websites, including BRUNCH, PLEASE!, Bucci’s Italian Scratch Kitchen, Passenger &amp; Rail Co., SANTA, PLEASE! and Google Maps. Those sites have their own privacy practices.</p>

  <h2>How we use and share information</h2>
  <p>We use the information above to respond to you and manage bookings. We share it with service providers such as eviivo so they can do that work for us, and when the law requires it. We do not sell your personal information.</p>

  <h2>Your choices</h2>
  <p>To ask what information we hold about you, or to ask us to correct or delete it, email <a href="mailto:{EMAIL}">{EMAIL}</a> or call <a href="tel:{PHONE_TEL}">{PHONE}</a>. For information held about a booking, you can also contact us and we will work with our booking provider.</p>

  <h2>Children</h2>
  <p>This website is not directed to children under 13, and we do not knowingly collect personal information from them online.</p>

  <h2>Changes to this policy</h2>
  <p>We may update this policy from time to time. The date at the top shows when it was last updated.</p>

  <h2>Contact us</h2>
  <p>The Brunch House<br>{ADDRESS}<br><a href="tel:{PHONE_TEL}">{PHONE}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  <p>See also our <a href="{BASE}terms/">Terms of Service</a>.</p>"""
    else:
        body = f"""
  <p class="upd">Last updated December 23, 2026</p>
  <p>These terms apply to your use of staybrunch.com, the website of The Brunch House, {ADDRESS}. By using the site, you agree to these terms.</p>

  <h2>Information on this site</h2>
  <p>We work to keep room details, amenities, photos and other information accurate, but they can change without notice. Please contact us to confirm details before you book.</p>

  <h2>Bookings, cancellations and refunds</h2>
  <p>Reservations are made on our booking site, <a href="{BOOK_ROOT}" target="_blank" rel="noopener">book.staybrunch.com</a>, powered by eviivo. The rates, payment terms and the cancellation and refund policy that apply to your stay are the ones shown for your dates and rooms during checkout there, and they appear on your booking confirmation. eviivo’s own terms also apply to bookings made through that site.</p>

  <h2>House rules</h2>
  <p>House rules, including check-in details and our no-parties policy, are listed on the home page and confirmed with your booking.</p>

  <h2>Our content</h2>
  <p>The text, photos, logos and design on this site belong to The Brunch House or are used with permission. Please do not copy or reuse them for commercial purposes without our permission.</p>

  <h2>Links to other websites</h2>
  <p>We link to other websites, including our booking provider and sister businesses. We are not responsible for the content or practices of those sites.</p>

  <h2>Using the site</h2>
  <p>Please use the site lawfully and do not interfere with how it works.</p>

  <h2>Disclaimer</h2>
  <p>The site is provided “as is.” To the extent the law allows, The Brunch House is not liable for losses that come from using the site or from relying on information on it.</p>

  <h2>Changes to these terms</h2>
  <p>We may update these terms from time to time. The date at the top shows when they were last updated.</p>

  <h2>Contact us</h2>
  <p>The Brunch House<br>{ADDRESS}<br><a href="tel:{PHONE_TEL}">{PHONE}</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  <p>See also our <a href="{BASE}privacy/">Privacy Policy</a>.</p>"""
    h1 = "Privacy Policy" if is_priv else "Terms of Service"
    return head(title, desc, path) + f"""
<body>{header()}
<main id="main" class="legal wrap" tabindex="-1">
  <p class="kicker">The Brunch House</p>
  <h1>{h1}</h1>{body}
</main>
<footer class="ftr">
  <div class="wrap ftr-in">
    <div><span class="brand-name">The Brunch House</span><p>{ADDRESS}<br><a href="tel:{PHONE_TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p></div>
    <nav aria-label="Footer"><a href="{BOOK}" target="_blank" rel="noopener">Book</a><a href="{BASE}">Home</a><a href="{BASE}#rooms">Rooms</a><a href="{BASE}#faq">FAQ</a></nav>
    <p class="small">© 2026 The Brunch House · Book direct at book.staybrunch.com · Bookings powered by eviivo · <a href="{BASE}privacy/">Privacy Policy</a> · <a href="{BASE}terms/">Terms of Service</a></p>
  </div>
</footer>
<script src="{BASE}site.js" defer></script>
</body></html>"""



def redirect_page(target, label="The Brunch House"):
    t = E(target)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
{"" if LIVE_MODE else '<meta name="robots" content="noindex, nofollow">'}
<title>Redirecting… | {E(label)}</title><link rel="canonical" href="{t}">
<meta http-equiv="refresh" content="0; url={t}"></head>
<body><p>This page has moved. <a href="{t}">Continue to {E(label)}</a>.</p>
<script>location.replace({json.dumps(target)})</script></body></html>"""

def page_404():
    return head("Page not found | The Brunch House", "That page moved.", "404.html") + f"""
<body>{header()}<main id="main" class="nf wrap" tabindex="-1"><p class="kicker">404</p><h1>That room doesn’t exist (yet).</h1>
<p>The page you’re looking for has moved. Head home or go straight to booking.</p>
<div class="cta-row"><a class="btn btn-pink btn-lg" href="{BOOK}" target="_blank" rel="noopener">Book Your Stay</a><a class="btn btn-ghost-dark btn-lg" href="{BASE}">Back to The Brunch House</a></div></main></body></html>"""

def main():
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(SRC / "fonts", OUT / "fonts")
    build_images()
    css = (SRC / "site.css").read_text().replace("{{BASE}}", BASE)
    (OUT / "site.css").write_text(css)
    shutil.copy(SRC / "site.js", OUT / "site.js")
    (OUT / "index.html").write_text(page_index())
    (OUT / "404.html").write_text(page_404())
    global NAVBASE
    NAVBASE = BASE
    (OUT / "privacy").mkdir(parents=True, exist_ok=True)
    (OUT / "privacy" / "index.html").write_text(page_legal("privacy"))
    (OUT / "terms").mkdir(parents=True, exist_ok=True)
    (OUT / "terms" / "index.html").write_text(page_legal("terms"))
    # eviivo cookie banner "Learn more" link: /privacy_policy/LargeRoom43302 (with or without trailing slash / index.html)
    pp = OUT / "privacy_policy"
    (pp / "LargeRoom43302").mkdir(parents=True, exist_ok=True)
    (pp / "LargeRoom43302" / "index.html").write_text(page_legal("privacy", canonical_path="privacy/"))
    (pp / "LargeRoom43302.html").write_text(page_legal("privacy", canonical_path="privacy/"))
    (pp / "index.html").write_text(redirect_page(BASE + "privacy/", "Privacy Policy"))
    NAVBASE = BASE
    (OUT / ".nojekyll").write_text("")
    for slug, anchor in REDIRECTS.items():
        p = OUT / slug; p.mkdir(parents=True, exist_ok=True)
        (p / "index.html").write_text(redirect_page(BASE + anchor))
    for slug, url in EXTERNAL_REDIRECTS.items():
        p = OUT / slug; p.mkdir(parents=True, exist_ok=True)
        (p / "index.html").write_text(redirect_page(url, "booking"))
    if LIVE_MODE:
        (OUT / "CNAME").write_text(DOMAIN + "\n")
        (OUT / "robots.txt").write_text(robots_txt())
        (OUT / "llms.txt").write_text(llms_txt())
        (OUT / "sitemap.xml").write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            f"<url><loc>{SITE_URL}/</loc><changefreq>weekly</changefreq><priority>1.0</priority></url>"f"<url><loc>{SITE_URL}/privacy/</loc><changefreq>yearly</changefreq><priority>0.3</priority></url>"f"<url><loc>{SITE_URL}/terms/</loc><changefreq>yearly</changefreq><priority>0.3</priority></url></urlset>\n")
    else:
        (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n")
    n = sum(1 for _ in OUT.rglob("*") if _.is_file())
    print(f"built {n} files -> {OUT} (LIVE_MODE={LIVE_MODE}, BASE={BASE})")

if __name__ == "__main__":
    main()
