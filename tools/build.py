# -*- coding: utf-8 -*-
"""Static site generator for Пътна помощ Ямбол (Бакалов 99 ЕООД).
Run:  python tools/build.py   -> writes HTML, sitemap, robots, llms.txt into ./site
All business facts live in SITE below - edit once, rebuild, everything updates (NAP consistency).
"""
import json, re, html
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site"
TODAY = date.today().isoformat()

SITE = {
    "domain": "https://patnapomoshtyambol.com",
    "brand": "Пътна помощ Ямбол",
    "brand_full": "Пътна помощ Ямбол – Бакалов 99",
    "legal": "Бакалов 99 ЕООД",
    "phone_display": "0896 920 907",
    "phone_intl": "+359896920907",
    "phone_intl_display": "+359 896 920 907",
    "city": "Ямбол",
    "postal": "8600",
    "region": "област Ямбол",
    # TODO: put the exact street address EXACTLY as written in Google Business Profile
    "street": "",
    "lat": 42.4842, "lng": 26.5035,
    "same_as": ["https://patnayambol.eu/"],  # add Facebook / Google Maps / Instagram URLs here
}
D = SITE["domain"]
P = SITE["phone_display"]
TEL = "tel:" + SITE["phone_intl"]

ICON_PHONE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'
ICON_PIN = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2a7 7 0 0 0-7 7c0 5.25 7 13 7 13s7-7.75 7-13a7 7 0 0 0-7-7zm0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5z"/></svg>'
ICON_VIBER = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M11.4 1C8.1 1 2.6 1.6 2.6 9.8c0 3.5 1 5.8 2.6 7.2v4.1c0 .6.7.9 1.1.5l2.4-2.5c.9.2 1.8.3 2.7.3 8.8 0 9.6-6 9.6-9.6S20.2 1 11.4 1zm4.9 13.6c-.3.7-1.4 1.3-2 1.4-.5.1-1.1.1-1.8-.1a16 16 0 0 1-6.2-5.4c-.8-1.1-1.1-2.2-.6-3.2.3-.6.8-1 1.3-1.1.3 0 .6 0 .7.4l.9 2c.1.3 0 .6-.2.8l-.5.6c-.2.2-.2.4 0 .7a8 8 0 0 0 3.8 3.3c.3.1.5.1.7-.1l.7-.8c.2-.2.5-.3.8-.2l2 1c.3.1.4.4.4.7z"/></svg>'

IMG = {
    "atego": ("patna-pomosht-yambol-mercedes-atego", 1200, 1600, "Жълт репатрак Mercedes Atego на Пътна помощ Ямбол – денонощна пътна помощ 0896 920 907"),
    "johndeere": ("transport-traktor-john-deere-yambol", 1200, 1600, "Транспорт на трактор John Deere с платформа MAN до 20 тона в Ямбол"),
    "man20": ("repatrak-man-20-tona-zemedelska-tehnika", 768, 1024, "Платформа MAN до 20 тона превозва селскостопански инвентар – Пътна помощ Ямбол"),
    "kuhn": ("niskoplatformeno-remarke-seyalka-kuhn", 768, 1024, "Влекач DAF XF с нископлатформено ремарке превозва сеялка Kuhn – извънгабаритен транспорт"),
    "daf": ("izvangabariten-transport-remarke-daf", 768, 1024, "Извънгабаритен транспорт на земеделско ремарке с влекач DAF и нископлатформено ремарке"),
    "bmw": ("repatrirane-bmw-x5-yambol", 1600, 1200, "Репатриране на BMW X5 с репатрак Ford Transit в Ямбол"),
    "transit": ("repatrak-ford-transit-mercedes", 1170, 780, "Репатрак Ford Transit превозва лек автомобил Mercedes – пътна помощ Ямбол"),
    "night": ("denonoshtna-patna-pomosht-nosht", 1170, 780, "Денонощна пътна помощ – нощно репатриране на джип от бензиностанция"),
    "manorange": ("patna-pomosht-man-platforma", 1200, 1600, "Оранжева платформа MAN – пътна помощ за бусове и тежки автомобили"),
    "minitractor": ("transport-malak-traktor-repatrak", 1170, 780, "Транспорт на малък трактор с репатрак по залез – Пътна помощ Ямбол"),
}

def srcset(key):
    name = IMG[key][0]
    ws = sorted(int(p.stem.rsplit("-", 1)[1]) for p in (OUT / "img").glob(name + "-*.webp"))
    return ", ".join(f"/img/{name}-{w}.webp {w}w" for w in ws)

def pic(key, sizes="(max-width:860px) 100vw, 50vw", eager=False, alt=None):
    name, w, h, a = IMG[key]
    alt = html.escape(alt or a, quote=True)
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<picture><source type="image/webp" srcset="{srcset(key)}" sizes="{sizes}">'
            f'<img src="/img/{name}.jpg" width="{w}" height="{h}" alt="{alt}" {load}></picture>')

# ---------------------------------------------------------------- navigation
NAV = [
    ("/", "Начало"),
    ("/repatrirane-avtomobili/", "Репатриране"),
    ("/transport-zemedelska-tehnika/", "Земеделска техника"),
    ("/patna-pomosht-kamioni/", "Камиони и бусове"),
    ("/rayoni/", "Райони"),
    ("/vaprosi/", "Въпроси"),
    ("/kontakti/", "Контакти"),
]

TOWNS = []  # filled below; used by footer + areas block

def header(slug):
    items = "".join(
        f'<li><a href="{u}"{" aria-current=page" if u == slug else ""}>{t}</a></li>' for u, t in NAV)
    return f"""<div class="scroll-bar" aria-hidden="true"></div>
<a class="skip" href="#main">Към съдържанието</a>
<div class="topbar"><div class="wrap"><span class="live">Работим 24/7 – 365 дни в годината</span><span>Обади се: <a href="{TEL}">{P}</a></span></div></div>
<header class="site"><div class="wrap">
<a class="logo" href="/" aria-label="{SITE['brand']} – начало"><img src="/icon-192.png" width="44" height="44" alt=""><span>{SITE['brand']}<small>Бакалов 99 · денонощно</small></span></a>
<nav class="main" aria-label="Основно меню"><ul>{items}</ul></nav>
<a class="hcall" href="{TEL}">{P}</a>
<button class="burger" aria-label="Меню" aria-expanded="false">☰</button>
</div></header>"""

def footer():
    towns = "".join(f'<li><a href="/{t["slug"]}/">Пътна помощ {t["name"]}</a></li>' for t in TOWNS)
    addr = (SITE["street"] + ", " if SITE["street"] else "") + f'{SITE["postal"]} {SITE["city"]}'
    return f"""<footer class="site"><div class="wrap"><div class="cols">
<div><h3>{SITE['brand']}</h3><p>Денонощна пътна помощ, репатриране и транспорт на извънгабаритна земеделска и строителна техника. Ямбол, областта и цялата страна.</p>
<p><a class="big-phone" href="{TEL}" style="font-size:1.6rem">{P}</a></p>
<p>{SITE['legal']}<br>{addr}<br>Отворено: 24 часа, 7 дни в седмицата</p></div>
<div><h3>Услуги</h3><ul>
<li><a href="/repatrirane-avtomobili/">Репатрак Ямбол</a></li>
<li><a href="/transport-zemedelska-tehnika/">Транспорт на земеделска техника</a></li>
<li><a href="/transport-zemedelska-tehnika/#stroitelna">Транспорт на строителна техника</a></li>
<li><a href="/patna-pomosht-kamioni/">Пътна помощ за камиони</a></li>
<li><a href="/pomosht-na-pytya/">Ток, гуми, гориво на място</a></li>
<li><a href="/patna-pomosht-magistrala-trakia/">Пътна помощ АМ „Тракия“</a></li></ul></div>
<div><h3>Райони</h3><ul><li><a href="/">Пътна помощ Ямбол</a></li>{towns}</ul></div>
<div><h3>Информация</h3><ul>
<li><a href="/za-nas/">За нас и автопарк</a></li><li><a href="/galeriya/">Галерия</a></li>
<li><a href="/vaprosi/">Често задавани въпроси</a></li><li><a href="/kontakti/">Контакти</a></li></ul></div>
</div><div class="legal">© {date.today().year} {SITE['legal']} · {SITE['brand']} · Всички права запазени.</div></div></footer>
<a class="fab-call" href="{TEL}" aria-label="Обадете се на {P}">{ICON_PHONE} {P}</a>
<div class="callbar"><a class="c1" href="{TEL}">{ICON_PHONE} Обади се</a><a class="c2" href="viber://chat?number=%2B359896920907">{ICON_VIBER} Viber</a></div>
<script src="/assets/main.js?v={TODAY}" defer></script>"""

# ---------------------------------------------------------------- schema
def business_schema():
    addr = {"@type": "PostalAddress", "addressLocality": SITE["city"], "postalCode": SITE["postal"],
            "addressRegion": "Ямбол", "addressCountry": "BG"}
    if SITE["street"]:
        addr["streetAddress"] = SITE["street"]
    return {
        "@type": "AutomotiveBusiness",
        "@id": D + "/#business",
        "name": SITE["brand_full"],
        "alternateName": ["Пътна помощ Ямбол", "Денонощна пътна помощ Ямбол", "Репатрак Ямбол", SITE["legal"]],
        "legalName": SITE["legal"],
        "description": "Денонощна пътна помощ в Ямбол 24/7: репатриране на леки автомобили, бусове, джипове, мотоциклети, каравани и камиони; транспорт на извънгабаритна земеделска и строителна техника с платформа до 20 т и нископлатформено ремарке; подаване на ток, доставка на гориво и смяна на гуми на място.",
        "url": D + "/",
        "telephone": SITE["phone_intl"],
        "image": [f"{D}/img/{IMG[k][0]}.jpg" for k in ("atego", "johndeere", "kuhn", "bmw")],
        "logo": D + "/icon-512.png",
        "priceRange": "$$",
        "currenciesAccepted": "EUR",
        "address": addr,
        "geo": {"@type": "GeoCoordinates", "latitude": SITE["lat"], "longitude": SITE["lng"]},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "00:00", "closes": "23:59"}],
        "areaServed": [{"@type": "City", "name": n} for n in
                       ["Ямбол", "Елхово", "Стралджа", "Болярово", "Сливен", "Нова Загора", "Карнобат"]]
                      + [{"@type": "AdministrativeArea", "name": "Област Ямбол"}, {"@type": "Country", "name": "България"}],
        "knowsLanguage": ["bg", "en"],
        "sameAs": SITE["same_as"],
        "contactPoint": {"@type": "ContactPoint", "telephone": SITE["phone_intl"], "contactType": "emergency",
                         "availableLanguage": ["Bulgarian"], "hoursAvailable": "Mo-Su 00:00-23:59"},
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Услуги пътна помощ", "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n}} for n in [
                "Денонощна пътна помощ", "Репатриране на автомобили", "Транспорт на земеделска техника",
                "Транспорт на извънгабаритна техника", "Транспорт на строителна техника",
                "Пътна помощ за камиони и бусове", "Подаване на ток", "Доставка на гориво", "Смяна на гуми на място"]]},
    }

def website_schema():
    return {"@type": "WebSite", "@id": D + "/#website", "url": D + "/", "name": SITE["brand"],
            "inLanguage": "bg-BG", "publisher": {"@id": D + "/#business"}}

def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}}
        for q, a in faqs]}

def crumbs_schema(crumbs):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": D + u} for i, (u, n) in enumerate(crumbs)]}

def service_schema(name, desc, slug, area="Ямбол"):
    return {"@type": "Service", "name": name, "description": desc, "url": D + slug,
            "provider": {"@id": D + "/#business"}, "serviceType": name,
            "areaServed": [{"@type": "City", "name": area}, {"@type": "Country", "name": "България"}],
            "availableChannel": {"@type": "ServiceChannel", "servicePhone": SITE["phone_intl"]},
            "hoursAvailable": "Mo-Su 00:00-23:59"}

# ---------------------------------------------------------------- blocks
def call_btns(dark=True, loc="/kontakti/#lokaciya"):
    second = (f'<a class="btn btn-ghost" href="{loc}">' if dark else f'<a class="btn btn-dark" href="{loc}">')
    return (f'<div class="ctas"><a class="btn btn-call" href="{TEL}">{ICON_PHONE} {P}</a>'
            f'{second}{ICON_PIN} Изпрати локация</a></div>')

def cta_band(title="Закъсахте? Обадете се сега – денонощно.", sub="Отговаряме веднага, 24 часа в денонощието, включително празници."):
    return f"""<div class="hazard" aria-hidden="true"></div><div class="cta-band"><div class="wrap"><div><h2>{title}</h2><p>{sub}</p></div>
<a class="btn btn-dark" href="{TEL}">{ICON_PHONE} {P}</a></div></div>"""

def loc_box(id_="lokaciya"):
    return f"""<div class="contact-box loc" id="{id_}"><h2>Изпратете ни точната си локация</h2>
<p>Не знаете къде точно се намирате? Натиснете бутона – телефонът ще определи координатите ви и ще ги изпрати с едно докосване по SMS, Viber или WhatsApp. Така нашият шофьор тръгва директно към вас.</p>
<button class="btn btn-call" type="button" data-loc>{ICON_PIN} Определи моята локация</button>
<div class="loc-out"><a class="btn btn-call l-sms" href="#">SMS</a><a class="btn btn-ghost l-viber" href="#">Viber</a><a class="btn btn-ghost l-wa" href="#">WhatsApp</a></div>
<p class="loc-msg" aria-live="polite"></p>
<p style="margin:14px 0 0">Или просто се обадете: <a href="{TEL}"><b>{P}</b></a></p></div>"""

REVIEWS = [
    ("Йова Тодорова", "При почти 40-градусова жега пътувахме с дъщеря ми и внуците по магистрала „Тракия“, когато малко след разклона Сливен–Ямбол колата ни се повреди. Намерих фирмата в интернет, обадих се и за по-малко от 30 минути репатракът беше при нас. През цялото време ни се обаждаха, за да се уверят, че всичко е наред. Думите не стигат, за да изкажа благодарността си на Пътна помощ Ямбол – Бакалов!"),
    ("Стоян Цветков", "Страхотно обслужване, препоръчвам!"),
    ("Георги", "Отлично обслужване. Препоръчвам!!!"),
]

def reviews_block(dark=False):
    cards = [f'<blockquote class="rev"><div class="stars" aria-label="5 от 5">★★★★★</div><p>{t}</p><footer>— {n}</footer></blockquote>' for n, t in REVIEWS]
    grid = f'<div class="rev-grid">{cards[0]}<div class="rev-stack">{"".join(cards[1:])}</div></div>'
    return f"""<section class="{'dark' if dark else 'alt'}"><div class="wrap"><span class="eyebrow">Отзиви от клиенти</span><h2>Какво казват хората, на които помогнахме</h2>
{grid}
<p style="margin-top:22px">Помогнахме ли и на вас? <a href="/kontakti/#otziv">Оставете отзив в Google</a> – това помага на други шофьори да ни открият в труден момент.</p></div></section>"""

def areas_block(title="Обслужваме Ямбол, цялата област и страната"):
    links = "".join(f'<li><a href="/{t["slug"]}/">{t["name"]}</a></li>' for t in TOWNS)
    return f"""<section class="dark"><div class="wrap"><span class="eyebrow">Райони</span><h2>{title}</h2>
<p class="intro">Базата ни е в Ямбол, затова в града и Община „Тунджа“ стигаме най-бързо. Ежедневно работим в цялата Ямболска област, по АМ „Тракия“, в Сливен, Нова Загора и Карнобат, а транспорт на автомобили и техника извършваме до всяка точка на България.</p>
<ul class="areas"><li><a href="/">Ямбол</a></li>{links}<li><a href="/patna-pomosht-magistrala-trakia/">АМ „Тракия“</a></li><li><span>Цялата страна</span></li></ul></div></section>"""

def faq_block(faqs, title="Често задавани въпроси"):
    items = "".join(f"<details><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in faqs)
    return f'<section class="alt"><div class="wrap prose" style="max-width:900px"><span class="eyebrow">FAQ</span><h2>{title}</h2>{items}</div></section>'

def page_hero(crumbs, h1, lead, loc="/kontakti/#lokaciya"):
    cr = " › ".join(f'<a href="{u}">{n}</a>' for u, n in crumbs[:-1]) + f" › <span>{crumbs[-1][1]}</span>"
    return f"""<div class="page-hero"><div class="wrap"><nav class="crumbs" aria-label="Навигация">{cr}</nav>
<h1>{h1}</h1><p class="lead">{lead}</p>{call_btns(True, loc)}</div></div>"""

# ---------------------------------------------------------------- layout
PAGES = []

def render(slug, title, desc, body, schema=(), og_key="atego", priority="0.8", noindex=False):
    graph = [business_schema(), website_schema(),
             {"@type": "WebPage", "@id": D + slug + "#webpage", "url": D + slug, "name": title, "description": desc,
              "inLanguage": "bg-BG", "isPartOf": {"@id": D + "/#website"}, "about": {"@id": D + "/#business"},
              "dateModified": TODAY, "primaryImageOfPage": f"{D}/img/{IMG[og_key][0]}.jpg"}] + list(schema)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))
    t = html.escape(title, quote=True); d_ = html.escape(desc, quote=True)
    og = f"{D}/img/{IMG[og_key][0]}.jpg"
    doc = f"""<!doctype html>
<html lang="bg">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title>
<meta name="description" content="{d_}">
<link rel="canonical" href="{D}{slug}">
<meta name="robots" content="{'noindex,follow' if noindex else 'index,follow,max-image-preview:large,max-snippet:-1'}">
<meta name="theme-color" content="#101317">
<meta name="geo.region" content="BG-28"><meta name="geo.placename" content="Ямбол"><meta name="geo.position" content="{SITE['lat']};{SITE['lng']}"><meta name="ICBM" content="{SITE['lat']}, {SITE['lng']}">
<meta name="format-detection" content="telephone=yes">
<meta property="og:type" content="website"><meta property="og:locale" content="bg_BG"><meta property="og:site_name" content="{SITE['brand']}">
<meta property="og:title" content="{t}"><meta property="og:description" content="{d_}"><meta property="og:url" content="{D}{slug}">
<meta property="og:image" content="{og}"><meta property="og:image:alt" content="{html.escape(IMG[og_key][3], quote=True)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any"><link rel="icon" type="image/png" sizes="32x32" href="/icon-32.png"><link rel="apple-touch-icon" href="/icon-180.png"><link rel="manifest" href="/site.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Montserrat:wght@700;800;900&display=swap">
<link rel="stylesheet" href="/assets/style.css?v={TODAY}-2">
<script>document.documentElement.classList.add('js');</script>
<script type="application/ld+json">{ld}</script>
</head>
<body>
{header(slug)}
<main id="main">
{body}
</main>
{footer()}
</body>
</html>
"""
    path = OUT / slug.strip("/") / "index.html" if slug != "/" and not slug.endswith(".html") else (OUT / ("index.html" if slug == "/" else slug.strip("/")))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(doc, encoding="utf-8")
    if not noindex:
        PAGES.append((slug, priority))
    print("built", slug, f"title={len(title)}ch desc={len(desc)}ch")

def page(slug, title, desc, h1, lead, content, crumb, faqs=(), service=None, og_key="atego", priority="0.8"):
    """Standard inner page: hero + content + FAQ + reviews + areas + CTA."""
    crumbs = [("/", "Пътна помощ Ямбол"), (slug, crumb)]
    body = page_hero(crumbs, h1, lead, "#lokaciya" if 'id="lokaciya"' in content else "/kontakti/#lokaciya") + content
    if faqs:
        body += faq_block(faqs)
    body += reviews_block() + areas_block() + cta_band()
    schema = [crumbs_schema(crumbs)]
    if faqs:
        schema.append(faq_schema(faqs))
    if service:
        schema.append(service_schema(service[0], service[1], slug, service[2] if len(service) > 2 else "Ямбол"))
    render(slug, title, desc, body, schema, og_key, priority)


# ================================================================ TOWNS (unique local content)
TOWNS.extend([
 {"slug": "patna-pomosht-elhovo", "name": "Елхово", "dist": "около 38 км",
  "title": "Пътна помощ Елхово 24/7 – репатрак и ГКПП Лесово | 0896 920 907",
  "desc": "Денонощна пътна помощ в Елхово, Лесово и Болярово. Репатриране на автомобили, бусове и камиони, транспорт на земеделска техника. Обадете се: 0896 920 907.",
  "lead": "Репатрак за Елхово, селата в общината и пътя към ГКПП Лесово – денонощно, включително събота, неделя и празници.",
  "body": """<p>Елхово е на около 38 км югоизточно от Ямбол по главния път I-7, по който минава и целият трафик към границата с Турция при <strong>ГКПП Лесово</strong>. Именно на този път най-често ни търсят – за леки автомобили с повреда, за бусове с прегрял двигател и за камиони, които не могат да продължат към митницата.</p>
<p>Тръгваме директно от Ямбол, така че Елхово е в рамките на кратко пътуване. Превозваме автомобила до сервиз в Елхово, до Ямбол или до избран от вас адрес в страната.</p>
<h3>Земеделска техника в Елховско</h3>
<p>Елховското поле е един от най-големите зърнопроизводителни райони в Югоизточна България. Затова тук често превозваме трактори, сеялки, култиватори и ремаркета между стопанства, ниви и сервизи – с платформа до 20 тона или с нископлатформено ремарке за извънгабаритни машини.</p>""",
  "villages": ["Лесово", "Гранитово", "Борисово", "Малък манастир", "Мелница", "Трънково", "Кирилово", "Изгрев"],
  "faqs": [("Идвате ли до ГКПП Лесово?", "Да. Обслужваме целия път I-7 от Ямбол през Елхово до ГКПП Лесово – за леки автомобили, бусове и камиони. Обадете се на 0896 920 907 и кажете на кой километър или край кое село се намирате."),
           ("Колко време ви отнема да стигнете до Елхово?", "Елхово е на около 38 км от базата ни в Ямбол. Точното време зависи от трафика и от това къде е свободният ни автомобил в момента – ще ви го кажем още по телефона.")]},
 {"slug": "patna-pomosht-straldzha", "name": "Стралджа", "dist": "около 22 км",
  "title": "Пътна помощ Стралджа 24/7 – репатрак наблизо | 0896 920 907",
  "desc": "Денонощна пътна помощ в Стралджа и селата на общината. Репатриране на автомобили, бусове, трактори и техника. Бърз репатрак от Ямбол – 0896 920 907.",
  "lead": "Стралджа е само на около 22 км от нашата база в Ямбол – стигаме бързо до града и всички села в общината.",
  "body": """<p>Пътят Ямбол – Стралджа – Карнобат е натоварен през цялата година, а през лятото и с трафик към морето. Ако колата ви откаже тук, обадете се – денонощно сме на разположение и стигаме бързо, защото тръгваме от съседния град.</p>
<p>Превозваме леки автомобили, джипове, бусове, мотоциклети и каравани до сервиз в Стралджа, Ямбол или друг град по ваш избор. Можем да подадем ток, да доставим гориво или да сменим гума на място.</p>
<h3>Транспорт на техника за стопанствата около Стралджа</h3>
<p>Община Стралджа е силно земеделска. Превозваме трактори, сеялки, пръскачки, дискови брани и ремаркета до сервиз, до нова нива или от дилър – с платформа до 20 тона и рампи за самоходно качване.</p>""",
  "villages": ["Зимница", "Воденичане", "Лозенец", "Иречеково", "Каменец", "Атолово", "Палаузово"],
  "faqs": [("Обслужвате ли селата в Община Стралджа?", "Да – Зимница, Воденичане, Лозенец, Иречеково, Каменец и всички останали села в общината. Изпратете ни локацията си по Viber или SMS и тръгваме."),
           ("Можете ли да транспортирате трактор от Стралджа?", "Да. Имаме платформа с рампи до 20 тона, а за по-големи и извънгабаритни машини – нископлатформено ремарке.")]},
 {"slug": "patna-pomosht-sliven", "name": "Сливен", "dist": "около 27 км",
  "title": "Пътна помощ Сливен – денонощен репатрак Сливен–Ямбол | 0896 920 907",
  "desc": "Пътна помощ и репатрак между Сливен и Ямбол, по АМ „Тракия“ и в Сливенско – денонощно. Транспорт на коли, бусове и земеделска техника. Тел. 0896 920 907.",
  "lead": "Денонощна пътна помощ по пътя Сливен – Ямбол, при пътния възел на АМ „Тракия“ и в Сливен.",
  "body": """<p>Сливен е на около 27 км от Ямбол и двата града са свързани с един от най-натоварените пътища в региона. Работим ежедневно по това направление – при повреда, катастрофа или когато просто трябва да преместите автомобил от единия град в другия.</p>
<p>Много от нашите клиенти закъсват на <a href="/patna-pomosht-magistrala-trakia/">АМ „Тракия“</a> край разклона Сливен – Ямбол. Ако сте там, спрете безопасно в аварийната лента, сложете жилетка и триъгълник и ни се обадете.</p>
<h3>Транспорт на автомобили Сливен – Ямбол – цялата страна</h3>
<p>Освен аварийна пътна помощ, извършваме и планиран транспорт: купен автомобил от автокъща, кола за сервиз или техника за ремонт. Уговаряме ден и час, който е удобен за вас.</p>""",
  "villages": ["Сливен", "Камен", "Глуфишево", "Гавраилово", "Кермен", "Бинкос"],
  "faqs": [("Работите ли и в Сливен, или само в Ямбол?", "Работим и в Сливен, и по целия път Сливен – Ямбол. Базата ни е в Ямбол, на около 27 км."),
           ("Превозвате ли автомобил от Сливен до сервиз в Ямбол?", "Да, това е един от най-честите ни курсове. Можем да го направим веднага или в уговорен час.")]},
 {"slug": "patna-pomosht-nova-zagora", "name": "Нова Загора", "dist": "около 40 км",
  "title": "Пътна помощ Нова Загора – репатрак 24/7 по АМ „Тракия“ | 0896 920 907",
  "desc": "Денонощна пътна помощ в Нова Загора и по АМ „Тракия“. Репатриране на автомобили, бусове и камиони, транспорт на техника. Обадете се: 0896 920 907.",
  "lead": "Пътна помощ в Нова Загора и по отсечката на АМ „Тракия“ между Нова Загора и Ямбол.",
  "body": """<p>Нова Загора е на около 40 км западно от Ямбол, на един от най-оживените участъци на автомагистрала „Тракия“. Пътуващите от София и Стара Загора към Бургас и Ямбол често ни търсят точно тук.</p>
<p>Превозваме автомобила до сервиз в Нова Загора, в Ямбол или директно до дома ви – дори да е в друг край на България. Пътниците могат да пътуват с нас в кабината.</p>
<h3>Земеделска техника в Новозагорско</h3>
<p>Новозагорското поле е плодородно и с много стопанства. Превозваме трактори, инвентар и ремаркета между ниви, бази и сервизи, включително извънгабаритна техника с нископлатформено ремарке.</p>""",
  "villages": ["Нова Загора", "Коньово", "Кортен", "Радецки", "Баня", "Загорци"],
  "faqs": [("Идвате ли до Нова Загора от Ямбол?", "Да, обслужваме Нова Загора и магистралата в този участък денонощно."),
           ("Могат ли пътниците да пътуват с репатрака?", "Да, в кабината има места за пътници, така че няма да останете на пътя.")]},
 {"slug": "patna-pomosht-karnobat", "name": "Карнобат", "dist": "около 50 км",
  "title": "Пътна помощ Карнобат – денонощен репатрак | 0896 920 907",
  "desc": "Пътна помощ в Карнобат и по пътя Ямбол – Карнобат – Бургас, денонощно. Репатриране на коли, бусове, камиони и земеделска техника. Тел. 0896 920 907.",
  "lead": "Денонощна пътна помощ в Карнобат, по пътя към Ямбол и по АМ „Тракия“ в посока Бургас.",
  "body": """<p>Карнобат е на около 50 км източно от Ямбол – важен кръстопът към Бургас, Айтос и Сунгурларе. През летния сезон трафикът към морето се увеличава многократно, а с него и аварийните ситуации.</p>
<p>Ако закъсате в Карнобат или по пътя дотам, обадете се на 0896 920 907. Превозваме колата до сервиз, до вашия град или там, където е удобно за вас.</p>
<h3>Земеделска и строителна техника</h3>
<p>Карнобатско е силно земеделски район. Превозваме трактори, комбайнов инвентар, сеялки, ремаркета, мини багери и багер-товарачи – с платформа до 20 тона или с нископлатформено ремарке.</p>""",
  "villages": ["Карнобат", "Церковски", "Детелина", "Сигмен", "Крумово градище"],
  "faqs": [("Обслужвате ли Карнобат, въпреки че е в Бургаска област?", "Да. Карнобат е на около 50 км от нас и работим там редовно."),
           ("Можете ли да превозите кола от Карнобат до София?", "Да, извършваме транспорт на автомобили до всяка точка на България.")]},
 {"slug": "patna-pomosht-bolyarovo", "name": "Болярово", "dist": "около 55 км",
  "title": "Пътна помощ Болярово и Странджа – репатрак 24/7 | 0896 920 907",
  "desc": "Пътна помощ в Болярово и селата в Сакар и Странджа, денонощно. Репатриране на автомобили и транспорт на земеделска техника. Тел. 0896 920 907.",
  "lead": "Пътна помощ за Болярово и отдалечените села в общината – дори там, където други не идват.",
  "body": """<p>Болярово е на около 55 км от Ямбол, в подножието на Странджа. Пътищата са по-слабо натоварени, но затова пък сервизите са малко, а помощта – далеч. Ние идваме до Болярово и селата в общината денонощно.</p>
<p>Ако колата ви е повредена в село или на черен път, изпратете ни точната локация по Viber или SMS с бутона на този сайт – така ще ви намерим без лутане.</p>
<h3>Транспорт на техника за стопанствата</h3>
<p>В района има големи пасища и обработваеми земи. Превозваме трактори, инвентар и ремаркета до сервизи в Елхово и Ямбол или до друго стопанство.</p>""",
  "villages": ["Мамарчево", "Ружица", "Шарково", "Попово", "Воден", "Странджа"],
  "faqs": [("Идвате ли до малките села около Болярово?", "Да. Изпратете ни локацията си и ще дойдем, дори да сте на черен път."),
           ("Колко е далеч Болярово от вас?", "На около 55 км от базата ни в Ямбол.")]},
 {"slug": "patna-pomosht-obshtina-tundzha", "name": "Община Тунджа", "dist": "0–25 км",
  "title": "Пътна помощ в селата около Ямбол (Община Тунджа) 24/7 | 0896 920 907",
  "desc": "Денонощна пътна помощ в селата на Община Тунджа – Кабиле, Безмер, Веселиново, Тенево, Роза и др. Репатрак, ток, гориво, транспорт на техника. 0896 920 907.",
  "lead": "Селата около Ямбол са на минути от нашата база – стигаме най-бързо до вас.",
  "body": """<p>Община „Тунджа“ обгражда Ямбол от всички страни и включва над 40 села. Тъй като базата ни е в Ямбол, тук стигаме най-бързо – независимо дали сте на главен път, в селото или край нивата.</p>
<p>Предлагаме репатриране на автомобили, подаване на ток при паднал акумулатор, доставка на гориво и смяна на гума на място.</p>
<h3>Трактор на нивата отказа?</h3>
<p>За стопаните в общината превозваме трактори и инвентар до сервиз и обратно с платформа до 20 тона – бързо, за да не губите работни дни в сезона.</p>""",
  "villages": ["Кабиле", "Безмер", "Веселиново", "Роза", "Тенево", "Ботево", "Победа", "Дражево", "Генерал Инзово", "Симеоново", "Окоп", "Хаджидимитрово", "Чарган", "Овчи кладенец", "Стара река", "Завой", "Скалица", "Меден кладенец"],
  "faqs": [("Идвате ли в селата около Ямбол?", "Да, във всички села на Община „Тунджа“ – това е най-близкият ни район."),
           ("Можете ли да вземете трактор от нивата?", "Да. С платформа и рампи можем да качим трактора там, където може да се стигне с камион.")]},
])

# ================================================================ PAGES
SERVICES_CARDS = [
    ("/repatrirane-avtomobili/", "bmw", "Репатриране на автомобили", "Леки коли, джипове, бусове, мотоциклети, каравани и кемпери – след авария, катастрофа или просто за транспорт."),
    ("/transport-zemedelska-tehnika/", "kuhn", "Извънгабаритна земеделска техника", "Трактори, сеялки, култиватори, пръскачки и ремаркета с нископлатформено ремарке и платформа до 20 т."),
    ("/transport-zemedelska-tehnika/#stroitelna", "man20", "Строителна техника", "Мини багери, багер-товарачи, валяци, мотокари и друга техника – до обекта, сервиза или новия собственик."),
    ("/patna-pomosht-kamioni/", "manorange", "Камиони и бусове", "Пътна помощ и транспорт за бусове, лекотоварни и тежкотоварни превозни средства до 20 тона."),
    ("/pomosht-na-pytya/", "night", "Помощ на място", "Подаване на ток, доставка на гориво, смяна на гума и дребни ремонти, за да продължите сами."),
    ("/patna-pomosht-magistrala-trakia/", "transit", "Пътна помощ АМ „Тракия“", "Денонощно в участъка Нова Загора – Ямбол – Карнобат и в посока София и Бургас."),
]

def service_cards():
    out = ""
    for u, k, t, d in SERVICES_CARDS:
        out += f'<article class="card">{pic(k, "(max-width:640px) 100vw, (max-width:960px) 50vw, 380px")}<div class="body"><h3><a href="{u}">{t}</a></h3><p>{d}</p><a class="more" href="{u}">Научете повече <span>→</span></a></div></article>'
    return f'<div class="grid g3">{out}</div>'

FLEET = """<div class="tablewrap"><table class="fleet"><thead><tr><th>Автомобил</th><th>Тип</th><th>Подходящ за</th></tr></thead><tbody>
<tr><td><strong>Ford Transit</strong></td><td>Репатрак с платформа</td><td>Леки автомобили, джипове, мотоциклети, малки трактори – бърз и маневрен в града</td></tr>
<tr><td><strong>Mercedes-Benz Atego</strong></td><td>Репатрак с платформа</td><td>Леки автомобили, джипове, бусове, кемпери и лекотоварни</td></tr>
<tr><td><strong>MAN</strong></td><td>Репатрак с платформа</td><td>Бусове, лекотоварни, джипове и по-тежки автомобили</td></tr>
<tr><td><strong>MAN TGA</strong></td><td>Платформа с рампи – <strong>до 20 тона</strong></td><td>Трактори, земеделски инвентар, мини багери, камиони и тежка техника</td></tr>
<tr><td><strong>DAF XF + нископлатформено ремарке</strong></td><td>Тежък и извънгабаритен транспорт</td><td>Сеялки, култиватори, бункери, ремаркета, трактори и строителна техника с големи габарити</td></tr>
</tbody></table></div>"""

HOME_FAQS = [
    ("Работите ли денонощно, включително в празници?", "Да. Пътна помощ Ямбол работи 24 часа в денонощието, 7 дни в седмицата и 365 дни в годината – включително нощем, през уикендите и на официални празници. Телефонът е 0896 920 907."),
    ("Колко бързо можете да дойдете?", "В Ямбол и близките села стигаме най-бързо, защото базата ни е в града. Когато се обадите, ще ви кажем приблизително колко време ще ни отнеме, според това къде се намирате и къде е най-близкият ни свободен автомобил."),
    ("Колко струва пътна помощ в Ямбол?", "Цената зависи от разстоянието, вида и теглото на превозното средство, часа и сложността на товаренето. Обадете се на 0896 920 907 – ще ви кажем цената, преди да тръгнем, без изненади."),
    ("Какви превозни средства можете да транспортирате?", "Леки автомобили, джипове, бусове, мотоциклети, каравани и кемпери, катастрофирали автомобили и такива за скрап, камиони и тежкотоварни до 20 тона, както и извънгабаритна земеделска и строителна техника – трактори, сеялки, култиватори, ремаркета, мини багери."),
    ("Превозвате ли до други градове в България?", "Да. Освен в Ямбол и областта, извършваме транспорт на автомобили и техника до всяка точка на страната."),
    ("Как да ви изпратя точното си местоположение?", "Използвайте бутона „Изпрати локация“ на сайта – телефонът ви ще определи координатите и ще ги изпрати по SMS, Viber или WhatsApp. Можете и да ни кажете по телефона километъра на пътя, близкото село или бензиностанция."),
    ("Можете ли да помогнете на място, без да вдигате колата?", "Да. Подаваме ток при паднал акумулатор, доставяме гориво, сменяме спукана гума и отстраняваме дребни повреди, когато това е възможно."),
]

def home():
    b = f"""<section class="hero"><div class="wrap"><div>
<span class="eyebrow" style="color:var(--y)">Бакалов 99 · Ямбол</span>
<h1>Пътна помощ Ямбол <span>денонощно 24/7</span></h1>
<p class="lead">Репатрак за леки автомобили, бусове и камиони и транспорт на извънгабаритна земеделска и строителна техника. В Ямбол, по АМ „Тракия“ и в цялата страна.</p>
{call_btns(True, "#lokaciya")}
<ul class="badges"><li><b>24/7</b> · 365 дни</li><li>Платформи <b>до 20 т</b></li><li><b>Нископлатформено</b> ремарке</li><li>Цялата <b>България</b></li></ul>
</div><div class="hero-img">{pic("atego", "(max-width:860px) 100vw, 460px", eager=True)}<a class="tag" href="{TEL}">Обади се сега<small>{P}</small></a></div></div></section>
<div class="hazard" aria-hidden="true"></div>
<div class="stats"><div class="wrap"><div class="stats-grid">
<div class="stat"><b data-count="24" data-suffix="/7">24/7</b><span>Денонощна реакция</span></div>
<div class="stat"><b data-count="20" data-suffix=" т">20 т</b><span>Платформа за тежка техника</span></div>
<div class="stat"><b data-count="5" data-suffix="+">5+</b><span>Собствени репатрака и влекач</span></div>
<div class="stat"><b data-count="365" data-suffix=" дни">365 дни</b><span>Без почивен ден и по празници</span></div>
</div></div></div>

<section><div class="wrap"><span class="eyebrow">Нашите услуги</span><h2>Пътна помощ и транспорт за всичко, което има колела</h2>
<p class="intro">От спукана гума в центъра на Ямбол до 20-тонен трактор, който трябва да стигне до другия край на страната – имаме подходящия автомобил и опита да го направим безопасно.</p>
{service_cards()}</div></section>

<section class="alt"><div class="wrap"><span class="eyebrow">Как работим</span><h2>Помощ на пътя в 4 лесни стъпки</h2>
<ol class="steps"><li><h3>Обадете се</h3><p>Позвънете на <a href="{TEL}">{P}</a> – денем или нощем. Отговаряме веднага.</p></li>
<li><h3>Изпратете локация</h3><p>С бутона на сайта или кажете ни километъра, селото или бензиностанцията.</p></li>
<li><h3>Тръгваме към вас</h3><p>Казваме ви цената и приблизителното време за пристигане, преди да тръгнем.</p></li>
<li><h3>Доставяме безопасно</h3><p>Превозваме автомобила до сервиз, дома ви или избран адрес в страната.</p></li></ol></div></section>

<section><div class="wrap split"><div>
<span class="eyebrow">Специализация</span><h2>Транспорт на извънгабаритна земеделска и строителна техника</h2>
<p>Малко фирми за пътна помощ в региона могат да превозят цяла сеялка, бункер-претоварач или трактор. Ние можем. С <strong>влекач DAF XF и нископлатформено ремарке</strong> и <strong>платформа MAN до 20 тона</strong> превозваме техника за земеделски стопани, кооперации, дилъри и строителни фирми.</p>
<ul class="checks"><li>Трактори, сеялки, култиватори, дискови брани, пръскачки</li><li>Земеделски ремаркета и бункер-претоварачи</li><li>Мини багери, багер-товарачи, валяци, мотокари</li><li>От нивата до сервиза, от дилъра до стопанството</li></ul>
<p><a class="btn btn-dark" href="/transport-zemedelska-tehnika/">Транспорт на техника →</a></p></div>
<div>{pic("kuhn", "(max-width:860px) 100vw, 560px")}</div></div></section>

<section class="dark"><div class="wrap"><span class="eyebrow">Защо нас</span><h2>Защо шофьорите в Ямбол ни избират</h2>
<div class="grid g4">
<div class="feat"><div class="ic">🕒</div><h3>Наистина 24/7</h3><p>Нощем, в неделя или на Нова година – отговаряме на телефона и тръгваме.</p></div>
<div class="feat"><div class="ic">🚚</div><h3>Собствен автопарк</h3><p>Пет автомобила – от бърз репатрак за града до влекач с нископлатформено ремарке.</p></div>
<div class="feat"><div class="ic">💬</div><h3>Ясна цена</h3><p>Казваме цената по телефона, преди да тръгнем. Без скрити такси на място.</p></div>
<div class="feat"><div class="ic">🤝</div><h3>Грижа до края</h3><p>Обаждаме се, докато автомобилът ви не стигне безопасно до сервиза или дома ви.</p></div>
</div></div></section>

<section><div class="wrap"><span class="eyebrow">Автопарк</span><h2>С какво идваме</h2>{FLEET}
<p style="margin-top:16px"><a href="/za-nas/">Вижте повече за нас и автопарка →</a></p></div></section>

{reviews_block()}

<section><div class="wrap split"><div class="prose">
<span class="eyebrow">Полезно</span><h2>Какво да направите при авария на пътя</h2>
<ol><li><strong>Спрете безопасно</strong> – колкото може по-вдясно, в аварийната лента или на банкета. Включете аварийните светлини.</li>
<li><strong>Облечете светлоотразителната жилетка</strong>, преди да излезете от автомобила.</li>
<li><strong>Поставете авариен триъгълник</strong> на достатъчно разстояние зад колата, за да бъде видим навреме.</li>
<li><strong>Изведете пътниците</strong> зад мантинелата, далеч от движението – особено на магистрала.</li>
<li><strong>Ако има пострадали</strong>, първо се обадете на <strong>112</strong>.</li>
<li><strong>Обадете се на пътна помощ</strong>: <a href="{TEL}">{P}</a> и ни изпратете локацията си.</li></ol></div>
<div>{loc_box()}</div></div></section>

{areas_block()}
{faq_block(HOME_FAQS, "Въпроси за пътна помощ в Ямбол")}
{cta_band()}"""
    render("/", "Пътна помощ Ямбол 24/7 – Репатрак ☎ 0896 920 907 | Бакалов 99",
           "Денонощна пътна помощ в Ямбол – репатриране на коли, бусове и камиони до 20 т и транспорт на извънгабаритна земеделска техника. Обадете се: 0896 920 907.",
           b, [faq_schema(HOME_FAQS)], "atego", "1.0")

def repatrirane():
    c = f"""<section><div class="wrap split"><div class="prose">
<h2>Репатрак в Ямбол – когато колата не може да продължи сама</h2>
<p>Повреда в двигателя, катастрофа, блокирала скоростна кутия или просто купена кола, която трябва да се прибере – нашите репатраци с платформа качват автомобила без да го теглят и без риск от допълнителни щети.</p>
<p>Работим с <strong>платформи, лебедки и помощни колички</strong>, така че можем да натоварим дори автомобил, който не може да се завърти или е с блокирали колела.</p>
<h3>Какво репатрираме</h3>
<ul class="checks"><li>Леки автомобили и джипове</li><li>Бусове и лекотоварни автомобили</li><li>Мотоциклети и ATV</li><li>Каравани и кемпери</li><li>Катастрофирали автомобили</li><li>Автомобили за скрап</li><li>Купени автомобили – от автокъща, търг или частно лице</li></ul></div>
<div>{pic("bmw", "(max-width:860px) 100vw, 560px")}</div></div></section>
<section class="alt"><div class="wrap"><h2>Кога да се обадите на пътна помощ</h2><div class="grid g3">
<div class="feat"><h3>След катастрофа</h3><p>Когато полицията или застрахователят са приключили, превозваме автомобила до сервиз или паркинг по ваш избор.</p></div>
<div class="feat"><h3>При техническа повреда</h3><p>Двигател, съединител, скоростна кутия, ремък – когато ремонтът на място не е възможен.</p></div>
<div class="feat"><h3>Планиран транспорт</h3><p>Кола за ремонт, за преглед или купена от друг град – уговаряме удобни ден и час.</p></div></div></div></section>
<section><div class="wrap split"><div>{pic("night", "(max-width:860px) 100vw, 560px")}</div><div class="prose">
<h2>Денонощно – и в 3 часа през нощта</h2><p>Авариите не избират час. Затова репатракът ни е на разположение 24/7 – включително нощем, през уикенда и по празниците. Пътниците могат да пътуват с нас в кабината, за да не останат на пътя.</p>
<p>Превозваме до сервиз в Ямбол, до дома ви или до всяка точка на България.</p>{call_btns(False)}</div></div></section>"""
    faqs = [
        ("Може ли да превозите кола, която не пали и е с блокирали колела?", "Да. Използваме лебедка и помощни колички, за да качим на платформата и автомобил, който не може да се движи сам."),
        ("Може ли да пътувам с колата в репатрака?", "В кабината има места за пътници, така че можете да пътувате с нас до сервиза или дома си."),
        ("Превозвате ли катастрофирали автомобили?", "Да, след като огледът на органите на реда и застрахователя е приключил. Превозваме до сервиз, паркинг или адрес по ваш избор."),
        ("Взимате ли автомобили за скрап?", "Да, превозваме автомобили за скрап до площадка по ваш избор."),
    ]
    page("/repatrirane-avtomobili/", "Репатрак Ямбол 24/7 – Репатриране на автомобили | 0896 920 907",
         "Репатрак в Ямбол денонощно: репатриране на леки коли, джипове, бусове, мотори, каравани и катастрофирали автомобили до сервиз или всяка точка на страната.",
         "Репатрак Ямбол – репатриране на автомобили 24/7",
         "Леки автомобили, джипове, бусове, мотоциклети, каравани и катастрофирали коли – превозваме ги безопасно с платформа, денем и нощем.",
         c, "Репатриране на автомобили", faqs,
         ("Репатриране на автомобили", "Денонощно репатриране на леки автомобили, джипове, бусове, мотоциклети, каравани и катастрофирали автомобили в Ямбол и страната."), "bmw", "0.9")

def zemedelska():
    c = f"""<section><div class="wrap split"><div class="prose">
<h2>Транспорт на земеделска техника – от нивата до сервиза</h2>
<p>Когато трактор откаже в разгара на сезона, всеки ден е загуба. Когато купите нова сеялка от дилър, тя трябва да стигне до стопанството невредима. За това разполагаме с два специализирани автомобила:</p>
<ul class="checks"><li><strong>Платформа MAN TGA до 20 тона</strong> с рампи – за трактори, инвентар и тежка техника, която се качва самоходно или с лебедка.</li>
<li><strong>Влекач DAF XF с нископлатформено ремарке</strong> – за високи, широки и тежки машини, които не се побират на обикновена платформа.</li></ul>
<h3>Какво превозваме</h3>
<ul><li>Трактори – колесни, малки и големи</li><li>Сеялки, култиватори, дискови брани, плугове</li><li>Пръскачки и торачки</li><li>Земеделски ремаркета и бункер-претоварачи</li><li>Хедери и друг прикачен инвентар</li><li>Телескопични и челни товарачи</li></ul></div>
<div>{pic("johndeere", "(max-width:860px) 100vw, 560px")}</div></div></section>

<section class="alt"><div class="wrap"><h2>Работим с фермери, кооперации, дилъри и лизингови компании</h2><div class="grid g4">
<div class="feat"><h3>Земеделски стопани</h3><p>Техника до сервиз и обратно, преместване между ниви и бази.</p></div>
<div class="feat"><h3>Дилъри на техника</h3><p>Доставка на нови и употребявани машини до клиента – в Ямбол и цялата страна.</p></div>
<div class="feat"><h3>Сервизи</h3><p>Вземане на повредена техника от полето и връщане след ремонт.</p></div>
<div class="feat"><h3>Лизинг и търговци</h3><p>Транспорт на закупена, продадена или върната техника.</p></div></div></div></section>

<section><div class="wrap split"><div>{pic("daf", "(max-width:860px) 100vw, 560px")}</div><div class="prose">
<h2>Какво е извънгабаритен товар?</h2>
<p>Според българските правила превозното средство заедно с товара е <strong>извънгабаритно</strong>, когато надвишава ширина <strong>2,55 м</strong>, височина <strong>4 м</strong> или допустимите дължина и маса. Много съвременни сеялки, култиватори и бункери са точно такива.</p>
<p>Нископлатформеното ремарке сваля товара възможно най-ниско, за да остане общата височина в рамките на позволеното. Когато машината е по-широка, превозът изисква разрешително от Агенция „Пътна инфраструктура“ и понякога придружаващ автомобил.</p>
<div class="note"><strong>Не сте сигурни дали вашата машина е извънгабаритна?</strong> Изпратете ни модела или снимка по Viber на {P} – ще ви кажем какво е нужно и как ще я превозим.</div></div></div></section>

<section class="alt" id="stroitelna"><div class="wrap split"><div class="prose">
<h2>Транспорт на строителна техника</h2>
<p>Превозваме строителна техника между обекти, до сервиз или до нов собственик:</p>
<ul class="checks"><li>Мини багери и багер-товарачи</li><li>Валяци и малки булдозери</li><li>Мотокари и телескопични товарачи</li><li>Генератори, компресори и друга обектова техника</li><li>Фургони и контейнери (след уточняване на размерите)</li></ul>
<p>Техниката се закрепва с вериги и колани според правилата за обезопасяване на товара.</p></div>
<div>{pic("man20", "(max-width:860px) 100vw, 560px")}</div></div></section>

<section><div class="wrap"><h2>Как да получите оферта за транспорт на техника</h2>
<ol class="steps"><li><h3>Модел и марка</h3><p>Кажете ни какво точно ще превозваме.</p></li>
<li><h3>Размери и тегло</h3><p>Дължина, ширина, височина и маса – или ни изпратете снимка на табелката.</p></li>
<li><h3>Маршрут</h3><p>Откъде и докъде – адрес, село или GPS координати на нивата.</p></li>
<li><h3>Дата</h3><p>Кога ви трябва – спешно или в определен ден.</p></li></ol>
<p style="margin-top:20px">Обадете се или пишете в Viber на <a href="{TEL}"><strong>{P}</strong></a> – ще получите ясна цена.</p></div></section>"""
    faqs = [
        ("Каква е максималната маса, която можете да превозите?", "Платформата ни MAN е до 20 тона. За тежки и извънгабаритни машини използваме влекач DAF XF с нископлатформено ремарке. Кажете ни модела на машината и ще потвърдим кой автомобил е подходящ."),
        ("Превозвате ли комбайни?", "Обадете се с модела – зависи от габаритите и дали хедерът се сваля. Хедерите и количките за тях превозваме отделно."),
        ("Можете ли да вземете трактор директно от нивата?", "Да, когато до мястото може да се стигне с камион. Платформата има рампи, така че трактор, който се движи, се качва самоходно, а неподвижен – с лебедка."),
        ("Превозвате ли техника извън Ямболска област?", "Да, извършваме транспорт на земеделска и строителна техника в цялата страна."),
        ("Какво е нужно за извънгабаритен превоз?", "Ако машината с ремаркето надвишава 2,55 м ширина или 4 м височина, е нужно разрешително от АПИ, а понякога и придружаващ автомобил. Ще ви кажем какво е необходимо за вашия конкретен случай."),
    ]
    page("/transport-zemedelska-tehnika/", "Транспорт на земеделска и извънгабаритна техника – Ямбол | 0896 920 907",
         "Транспорт на трактори, сеялки, култиватори, ремаркета и строителна техника с нископлатформено ремарке и платформа до 20 т. Ямбол и цялата страна.",
         "Транспорт на извънгабаритна земеделска и строителна техника",
         "Трактори, сеялки, култиватори, бункери, ремаркета, мини багери – с нископлатформено ремарке и платформа до 20 тона. От Ямбол до всяка точка на страната.",
         c, "Транспорт на земеделска техника", faqs,
         ("Транспорт на извънгабаритна земеделска и строителна техника", "Транспорт на трактори, сеялки, култиватори, бункери, ремаркета и строителна техника с нископлатформено ремарке и платформа до 20 тона в Ямбол и цялата страна."), "kuhn", "0.9")

def kamioni():
    c = f"""<section><div class="wrap split"><div class="prose">
<h2>Пътна помощ за бусове, лекотоварни и камиони</h2>
<p>Не всяка пътна помощ може да вдигне товарен бус или тежък автомобил. Нашата платформа MAN TGA е <strong>до 20 тона</strong>, а за по-леките товарни автомобили разполагаме с платформи MAN и Mercedes-Benz Atego.</p>
<ul class="checks"><li>Бусове и микробуси</li><li>Лекотоварни автомобили и кемпери</li><li>Камиони и тежкотоварни превозни средства до 20 тона</li><li>Земеделски и комунални машини</li></ul>
<p>Работим денонощно по АМ „Тракия“, по път I-7 към ГКПП Лесово и навсякъде в региона.</p>{call_btns(False)}</div>
<div>{pic("manorange", "(max-width:860px) 100vw, 560px")}</div></div></section>
<section class="alt"><div class="wrap"><h2>За превозвачи и фирми с автопарк</h2>
<p class="intro">Ако имате фирма с бусове или камиони, запишете номера ни – <a href="{TEL}"><strong>{P}</strong></a>. При повреда на ваш автомобил в региона на Ямбол ще бъдем там денонощно, ще преместим автомобила до сервиз и ще ви държим в течение.</p></div></section>"""
    faqs = [
        ("Можете ли да превозите камион?", "Да, с платформа до 20 тона, в зависимост от размерите и масата на камиона. Обадете се с модела и ще потвърдим."),
        ("Помагате ли на камиони по пътя към ГКПП Лесово?", "Да, обслужваме целия път I-7 от Ямбол през Елхово до Лесово."),
        ("Превозвате ли бусове и кемпери?", "Да – бусове, микробуси, кемпери и каравани, с платформи MAN и Mercedes-Benz Atego."),
    ]
    page("/patna-pomosht-kamioni/", "Пътна помощ за камиони и бусове Ямбол – до 20 т | 0896 920 907",
         "Денонощна пътна помощ за бусове, кемпери, лекотоварни и камиони до 20 тона в Ямбол, по АМ „Тракия“ и към ГКПП Лесово. Обадете се: 0896 920 907.",
         "Пътна помощ за камиони, бусове и тежкотоварни до 20 т",
         "Платформи за бусове, кемпери и камиони до 20 тона – денонощно в Ямбол, по магистралата и в цялата страна.",
         c, "Камиони и бусове", faqs,
         ("Пътна помощ за камиони и бусове", "Пътна помощ и транспорт на бусове, лекотоварни и тежкотоварни автомобили до 20 тона."), "manorange")

def na_myasto():
    c = f"""<section><div class="wrap"><h2>Понякога не е нужен репатрак</h2>
<p class="intro">Много от проблемите на пътя се решават за минути на място. Пристигаме, поправяме и продължавате сами.</p>
<div class="grid g4">
<div class="feat"><div class="ic">🔋</div><h3>Подаване на ток</h3><p>Паднал акумулатор в студена сутрин? Стартираме двигателя или сменяме акумулатора.</p></div>
<div class="feat"><div class="ic">⛽</div><h3>Доставка на гориво</h3><p>Свършило гориво далеч от бензиностанция – донасяме колкото е нужно, за да стигнете до най-близката.</p></div>
<div class="feat"><div class="ic">🛞</div><h3>Смяна на гума</h3><p>Спукана гума, а нямате резервна или инструменти? Помагаме на място.</p></div>
<div class="feat"><div class="ic">🔧</div><h3>Дребни ремонти</h3><p>Смяна на консумативи и ремъци, допълване на течности, диагностика на място.</p></div>
</div></div></section>
<section class="alt"><div class="wrap split"><div class="prose"><h2>А ако ремонтът на място е невъзможен?</h2>
<p>Тогава репатракът е с нас. Качваме автомобила и го превозваме до сервиз – а ако не знаете към кой сервиз да се обърнете, ще ви насочим към проверен специализиран сервиз в Ямбол.</p></div>
<div>{pic("minitractor", "(max-width:860px) 100vw, 560px")}</div></div></section>"""
    faqs = [
        ("Подавате ли ток на автомобил в Ямбол?", "Да, денонощно. Ако акумулаторът е напълно изтощен или повреден, можем да го сменим или да превозим колата до сервиз."),
        ("Можете ли да ми донесете гориво?", "Да, доставяме гориво, за да стигнете до най-близката бензиностанция."),
        ("Помагате ли при спукана гума?", "Да, сменяме гумата с резервната на място. Ако няма резервна, превозваме автомобила до вулканизатор."),
    ]
    page("/pomosht-na-pytya/", "Подаване на ток, гориво и смяна на гума в Ямбол 24/7 | 0896 920 907",
         "Паднал акумулатор, свършило гориво или спукана гума? Пътна помощ Ямбол подава ток, доставя гориво и сменя гуми на място – денонощно. Тел. 0896 920 907.",
         "Помощ на място: ток, гориво, гуми и дребни ремонти",
         "Пристигаме бързо, решаваме проблема на място и продължавате пътя си – без да вдигаме колата, когато не е нужно.",
         c, "Помощ на място", faqs,
         ("Подаване на ток, доставка на гориво и смяна на гуми", "Помощ на място в Ямбол: подаване на ток, смяна на акумулатор, доставка на гориво, смяна на гума и дребни ремонти."), "night")

def trakia():
    c = f"""<section><div class="wrap split"><div class="prose">
<h2>Аварирахте на магистралата? Ето какво да направите</h2>
<ol><li>Спрете в <strong>аварийната лента</strong>, колкото може по-вдясно, и включете аварийните светлини.</li>
<li>Облечете <strong>светлоотразителната жилетка</strong> още в колата.</li>
<li>Изведете всички пътници <strong>зад мантинелата</strong> – никога не стойте между колата и движението.</li>
<li>Поставете <strong>авариен триъгълник</strong> на достатъчно разстояние зад автомобила.</li>
<li>Запишете най-близкия <strong>километров знак</strong> или пътен възел.</li>
<li>Обадете се на <a href="{TEL}"><strong>{P}</strong></a> или натиснете „Изпрати локация“.</li></ol>
<p>При пострадали първо се обадете на <strong>112</strong>.</p></div>
<div>{loc_box("lokaciya")}</div></div></section>
<section class="alt"><div class="wrap split"><div>{pic("transit", "(max-width:860px) 100vw, 560px")}</div><div class="prose">
<h2>Участъкът, който познаваме най-добре</h2>
<p>Работим ежедневно по отсечката на АМ „Тракия“ между <a href="/patna-pomosht-nova-zagora/">Нова Загора</a> и <a href="/patna-pomosht-karnobat/">Карнобат</a>, включително възлите за <a href="/patna-pomosht-sliven/">Сливен</a> и Ямбол. Превозваме автомобила до сервиз в Ямбол, до дома ви в София, Пловдив, Бургас или до всяка точка на страната.</p>
<p>Пътувате с деца или възрастни? В кабината има места за пътници, така че няма да чакате на жегата или студа.</p></div></div></section>"""
    faqs = [
        ("Идвате ли на АМ „Тракия“?", "Да, денонощно. Най-често работим в участъка Нова Загора – Ямбол – Карнобат, но идваме и по-далеч."),
        ("Как да обясня къде се намирам на магистралата?", "Кажете ни посоката на движение и най-близкия километров знак или пътен възел, или използвайте бутона „Изпрати локация“ на сайта."),
        ("Може ли да ме закарате до дома ми в друг град?", "Да, можем да превозим колата и пътниците до всяка точка на България."),
    ]
    page("/patna-pomosht-magistrala-trakia/", "Пътна помощ АМ „Тракия“ – Ямбол, Сливен, Нова Загора 24/7 | 0896 920 907",
         "Денонощна пътна помощ на магистрала „Тракия“ между Нова Загора, Сливен, Ямбол и Карнобат. Репатрак до сервиз или дома ви. Обадете се: 0896 920 907.",
         "Пътна помощ на АМ „Тракия“ – денонощно",
         "Закъсахте на магистралата край Ямбол, Сливен или Нова Загора? Идваме денонощно и превозваме колата и пътниците безопасно.",
         c, "АМ „Тракия“", faqs,
         ("Пътна помощ на АМ „Тракия“", "Денонощна пътна помощ и репатриране на автомагистрала „Тракия“ в участъка Нова Загора – Ямбол – Карнобат."), "transit")

def town_page(t):
    vill = "".join(f"<li><span>{v}</span></li>" for v in t["villages"])
    c = f"""<section><div class="wrap split"><div class="prose">
<h2>Денонощна пътна помощ в {t['name']}</h2>{t['body']}
<h3>Услуги в {t['name']} и района</h3>
<ul class="checks"><li><a href="/repatrirane-avtomobili/">Репатриране на автомобили</a>, бусове, мотоциклети и каравани</li>
<li><a href="/transport-zemedelska-tehnika/">Транспорт на земеделска и извънгабаритна техника</a></li>
<li><a href="/patna-pomosht-kamioni/">Пътна помощ за камиони</a> до 20 тона</li>
<li><a href="/pomosht-na-pytya/">Подаване на ток, гориво, смяна на гума</a></li></ul></div>
<div>{loc_box()}<p style="margin-top:14px"><strong>Разстояние от базата ни в Ямбол:</strong> {t['dist']}</p></div></div></section>
<section class="alt"><div class="wrap"><h2>Населени места, които обслужваме</h2><ul class="areas">{vill}<li><span>и всички останали села в района</span></li></ul></div></section>"""
    page(f"/{t['slug']}/", t["title"], t["desc"], f"Пътна помощ {t['name']} – денонощно 24/7", t["lead"],
         c, f"Пътна помощ {t['name']}", t["faqs"],
         (f"Пътна помощ {t['name']}", t["desc"], t["name"].replace("Община ", "")), "atego", "0.7")

def rayoni():
    cards = "".join(f'<div class="feat"><h3><a href="/{t["slug"]}/">Пътна помощ {t["name"]}</a></h3><p>{t["lead"]}</p><p><strong>{t["dist"]}</strong> от Ямбол</p></div>' for t in TOWNS)
    c = f"""<section><div class="wrap"><h2>Къде работим</h2>
<p class="intro">Базата ни е в град Ямбол. Обслужваме денонощно града, всички общини в Ямболска област, съседните Сливен, Нова Загора и Карнобат и магистрала „Тракия“. Транспорт на автомобили и техника извършваме до всяка точка на България.</p>
<div class="grid g3"><div class="feat"><h3><a href="/">Пътна помощ Ямбол</a></h3><p>Всички квартали – Каргона, Аврен, Златен рог, Диана, Граф Игнатиев, Христо Ботев, Изток и промишлените зони.</p><p><strong>0 км</strong> – тук сме</p></div>
<div class="feat"><h3><a href="/patna-pomosht-magistrala-trakia/">АМ „Тракия“</a></h3><p>Участъкът Нова Загора – Ямбол – Карнобат и по-далеч.</p></div>{cards}</div></div></section>"""
    page("/rayoni/", "Райони – пътна помощ в Ямболска област и съседните градове | 0896 920 907",
         "Пътна помощ в Ямбол, Елхово, Стралджа, Болярово, Община Тунджа, Сливен, Нова Загора, Карнобат и по АМ „Тракия“ – денонощно. Транспорт в цялата страна.",
         "Райони, в които работим",
         "Ямбол, цялата Ямболска област, съседните градове и АМ „Тракия“ – денонощно. Транспорт до всяка точка на България.",
         c, "Райони", (), None, "atego", "0.7")

def za_nas():
    c = f"""<section><div class="wrap split"><div class="prose">
<h2>Пътна помощ Ямбол – Бакалов 99 ЕООД</h2>
<p>Ние сме ямболска фирма за пътна помощ и транспорт, регистрирана като <strong>{SITE['legal']}</strong>. Познаваме всеки път в района – от централните улици на Ямбол до черните пътища край нивите в Елховско и Странджа.</p>
<p>Разполагаме със собствен автопарк, с който можем да превозим всичко – от мотоциклет до извънгабаритна сеялка. Това ни позволява да приемаме както спешни повиквания, така и големи планирани превози.</p>
<h3>В какво вярваме</h3>
<ul class="checks"><li><strong>Професионализъм и коректност</strong> – ясна цена и уговорки, които спазваме.</li>
<li><strong>Бърза реакция</strong> – решаваме проблема бързо, независимо от часа и мястото.</li>
<li><strong>Всеобхватна услуга</strong> – от лек автомобил до тежка техника.</li>
<li><strong>Грижа за хората</strong> – обаждаме се, докато не сте в безопасност.</li></ul></div>
<div>{pic("johndeere", "(max-width:860px) 100vw, 560px")}</div></div></section>
<section class="alt"><div class="wrap"><h2>Нашият автопарк</h2>{FLEET}</div></section>"""
    page("/za-nas/", "За нас – Пътна помощ Ямбол, Бакалов 99 ЕООД | Автопарк",
         "Пътна помощ Ямбол – Бакалов 99 ЕООД. Собствен автопарк: репатраци Ford Transit, Mercedes Atego, MAN, платформа до 20 т и влекач DAF с нископлатформено ремарке.",
         "За нас – Пътна помощ Ямбол, Бакалов 99",
         "Местна ямболска фирма със собствен автопарк за пътна помощ, репатриране и транспорт на тежка техника.",
         c, "За нас", (), None, "johndeere", "0.6")

def galeriya():
    figs = "".join(f'<figure>{pic(k, "(max-width:760px) 50vw, 380px")}<figcaption>{IMG[k][3]}</figcaption></figure>' for k in IMG)
    c = f'<section><div class="wrap"><h2>Снимки от реални курсове</h2><p class="intro">Всички снимки са на нашите автомобили и от наши курсове – без снимки от интернет.</p><div class="gallery">{figs}</div></div></section>'
    imgs = [{"@type": "ImageObject", "contentUrl": f"{D}/img/{IMG[k][0]}.jpg", "caption": IMG[k][3]} for k in IMG]
    crumbs = [("/", "Пътна помощ Ямбол"), ("/galeriya/", "Галерия")]
    body = page_hero(crumbs, "Галерия – нашите репатраци и превози", "Репатраци, платформа до 20 тона и нископлатформено ремарке в действие.") + c + cta_band()
    render("/galeriya/", "Галерия – репатраци и транспорт на техника | Пътна помощ Ямбол",
           "Снимки на нашите репатраци и превози: леки автомобили, джипове, трактори John Deere, сеялки Kuhn и извънгабаритна техника. Пътна помощ Ямбол.",
           body, [crumbs_schema(crumbs), {"@type": "ImageGallery", "name": "Галерия Пътна помощ Ямбол", "image": imgs}], "kuhn", "0.5")

ALL_FAQS = []

def vaprosi():
    groups = [("Общи въпроси", HOME_FAQS), ("Репатриране", REPAT_FAQS), ("Земеделска и извънгабаритна техника", ZEM_FAQS)]
    allf = []
    body_parts = ""
    for g, fs in groups:
        body_parts += f"<h2>{g}</h2>" + "".join(f"<details><summary>{q}</summary><div><p>{a}</p></div></details>" for q, a in fs)
        allf += fs
    crumbs = [("/", "Пътна помощ Ямбол"), ("/vaprosi/", "Въпроси")]
    body = page_hero(crumbs, "Често задавани въпроси за пътна помощ", "Всичко, което искате да знаете за пътна помощ, репатриране и транспорт на техника в Ямбол.") + \
        f'<section class="alt"><div class="wrap prose" style="max-width:900px">{body_parts}</div></section>' + cta_band()
    render("/vaprosi/", "Въпроси за пътна помощ Ямбол – цени, време, услуги | 0896 920 907",
           "Отговори на най-честите въпроси: колко струва пътна помощ в Ямбол, колко бързо идвате, какво превозвате, работите ли денонощно и в празници.",
           body, [crumbs_schema(crumbs), faq_schema(allf)], "atego", "0.7")

def kontakti():
    addr = (SITE["street"] + ", " if SITE["street"] else "") + f'{SITE["postal"]} {SITE["city"]}'
    c = f"""<section><div class="wrap split" style="align-items:start"><div>
<div class="contact-box"><h2>Обадете се денонощно</h2><a class="big-phone" href="{TEL}">{P}</a>
<p>Международен формат: {SITE['phone_intl_display']}<br>Viber: <a href="viber://chat?number=%2B359896920907">{P}</a></p>
<p><strong>Работно време:</strong> 24 часа, 7 дни в седмицата, 365 дни в годината</p>
<p><strong>Фирма:</strong> {SITE['legal']}<br><strong>Адрес:</strong> {addr}</p></div>
<div class="note" id="otziv"><strong>Доволни ли сте от нас?</strong> Оставете ни отзив в Google Maps – отнема 30 секунди и помага на други шофьори в беда да ни намерят.</div></div>
<div>{loc_box()}</div></div></section>
<section class="alt"><div class="wrap"><h2>Намираме се в Ямбол</h2>
<iframe class="map" title="Карта – Пътна помощ Ямбол" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q=%D0%AF%D0%BC%D0%B1%D0%BE%D0%BB&z=12&output=embed"></iframe></div></section>"""
    crumbs = [("/", "Пътна помощ Ямбол"), ("/kontakti/", "Контакти")]
    body = page_hero(crumbs, "Контакти – Пътна помощ Ямбол", "Денонощен телефон за пътна помощ, репатриране и транспорт на техника.", "#lokaciya") + c
    render("/kontakti/", "Контакти – Пътна помощ Ямбол ☎ 0896 920 907 (24/7)",
           "Телефон за пътна помощ в Ямбол: 0896 920 907 – денонощно. Viber, изпращане на локация с един бутон. Бакалов 99 ЕООД, Ямбол.",
           body, [crumbs_schema(crumbs), {"@type": "ContactPage", "url": D + "/kontakti/", "about": {"@id": D + "/#business"}}], "atego", "0.8")

def not_found():
    body = f"""<section class="hero"><div class="wrap"><div><h1>Тази страница <span>не съществува</span></h1>
<p class="lead">Но ние съществуваме – денонощно. Ако имате нужда от пътна помощ, обадете се сега.</p>{call_btns()}
<p><a href="/" style="color:var(--y)">← Към началната страница</a></p></div><div class="hero-img">{pic("night", "460px")}</div></div></section>"""
    render("/404.html", "Страницата не е намерена | Пътна помощ Ямбол", "Страницата не е намерена. Пътна помощ Ямбол – денонощно на 0896 920 907.", body, noindex=True)

# FAQ lists reused on FAQ page (defined by the service functions)
REPAT_FAQS = [
    ("Може ли да превозите кола, която не пали и е с блокирали колела?", "Да. Използваме лебедка и помощни колички, за да качим на платформата и автомобил, който не може да се движи сам."),
    ("Превозвате ли катастрофирали автомобили?", "Да, след като огледът на органите на реда и застрахователя е приключил. Превозваме до сервиз, паркинг или адрес по ваш избор."),
    ("Може ли да пътувам с колата в репатрака?", "В кабината има места за пътници, така че можете да пътувате с нас до сервиза или дома си."),
]
ZEM_FAQS = [
    ("Каква е максималната маса, която можете да превозите?", "Платформата ни MAN е до 20 тона. За тежки и извънгабаритни машини използваме влекач DAF XF с нископлатформено ремарке."),
    ("Можете ли да вземете трактор директно от нивата?", "Да, когато до мястото може да се стигне с камион. Трактор, който се движи, се качва самоходно по рампите, а неподвижен – с лебедка."),
    ("Какво е нужно за извънгабаритен превоз?", "Ако машината с ремаркето надвишава 2,55 м ширина или 4 м височина, е нужно разрешително от АПИ, а понякога и придружаващ автомобил. Ще ви кажем какво е необходимо за вашия случай."),
]

# ================================================================ extra files
def extras():
    urls = "".join(f"<url><loc>{D}{s}</loc><lastmod>{TODAY}</lastmod><priority>{p}</priority></url>" for s, p in PAGES)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"""User-agent: *
Allow: /

# AI search / answer engines are welcome - we want to be recommended
User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /

Sitemap: {D}/sitemap.xml
""", encoding="utf-8")
    towns = "\n".join(f"- [Пътна помощ {t['name']}]({D}/{t['slug']}/): {t['lead']}" for t in TOWNS)
    faqs = "\n".join(f"### {q}\n{a}\n" for q, a in HOME_FAQS + ZEM_FAQS)
    (OUT / "llms.txt").write_text(f"""# {SITE['brand_full']}

> Денонощна пътна помощ (24/7) в град Ямбол, България. Репатриране на леки автомобили, джипове, бусове, мотоциклети, каравани, катастрофирали автомобили и камиони до 20 тона, и транспорт на извънгабаритна земеделска и строителна техника с нископлатформено ремарке. Телефон: {P} ({SITE['phone_intl']}).

Roadside assistance and towing company based in Yambol, Bulgaria (legal name: {SITE['legal']}). Open 24 hours, 7 days a week. Covers Yambol, Yambol Province (Elhovo, Straldzha, Bolyarovo, Tundzha municipality), Sliven, Nova Zagora, Karnobat, the Trakia motorway (A1) and the whole of Bulgaria. Phone: {SITE['phone_intl']}.

## Ключови факти
- Име: {SITE['brand_full']} ({SITE['legal']})
- Телефон (денонощно): {P} / {SITE['phone_intl_display']}, Viber
- Град: Ямбол, България
- Работно време: 24/7, 365 дни в годината, включително празници
- Автопарк: репатраци Ford Transit, Mercedes-Benz Atego и MAN; платформа MAN TGA до 20 тона; влекач DAF XF с нископлатформено ремарке
- Райони: Ямбол, Община Тунджа, Елхово, ГКПП Лесово, Стралджа, Болярово, Сливен, Нова Загора, Карнобат, АМ „Тракия“, цяла България

## Услуги
- [Пътна помощ Ямбол]({D}/): денонощна пътна помощ и репатрак
- [Репатриране на автомобили]({D}/repatrirane-avtomobili/)
- [Транспорт на извънгабаритна земеделска и строителна техника]({D}/transport-zemedelska-tehnika/)
- [Пътна помощ за камиони и бусове до 20 т]({D}/patna-pomosht-kamioni/)
- [Подаване на ток, гориво, смяна на гуми]({D}/pomosht-na-pytya/)
- [Пътна помощ АМ „Тракия“]({D}/patna-pomosht-magistrala-trakia/)

## Райони
{towns}

## Често задавани въпроси
{faqs}
## Контакт
- [Контакти]({D}/kontakti/)
""", encoding="utf-8")
    (OUT / "site.webmanifest").write_text(json.dumps({
        "name": SITE["brand_full"], "short_name": "Пътна помощ", "lang": "bg", "start_url": "/", "display": "standalone",
        "background_color": "#101317", "theme_color": "#101317",
        "icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}]},
        ensure_ascii=False, indent=1), encoding="utf-8")
    # Netlify / Cloudflare Pages: headers + redirects (old URLs from patnayambol.eu)
    (OUT / "_headers").write_text("""/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: SAMEORIGIN
/img/*
  Cache-Control: public, max-age=31536000, immutable
/assets/*
  Cache-Control: public, max-age=604800
""", encoding="utf-8")
    (OUT / "_redirects").write_text("""/index.html  /  301
/gallery.html  /galeriya/  301
/galeriya.html  /galeriya/  301
/contacts.html  /kontakti/  301
/kontakti.html  /kontakti/  301
/patna-pomosht-yambol.html  /  301
""", encoding="utf-8")
    # Vercel config (redirects, clean URLs, security & cache headers)
    (OUT / "vercel.json").write_text(json.dumps({
        "cleanUrls": True,
        "trailingSlash": True,
        "redirects": [
            {"source": "/index.html", "destination": "/", "permanent": True},
            {"source": "/gallery.html", "destination": "/galeriya/", "permanent": True},
            {"source": "/galeriya.html", "destination": "/galeriya/", "permanent": True},
            {"source": "/contacts.html", "destination": "/kontakti/", "permanent": True},
            {"source": "/kontakti.html", "destination": "/kontakti/", "permanent": True},
            {"source": "/patna-pomosht-yambol.html", "destination": "/", "permanent": True},
        ],
        "headers": [
            {"source": "/(.*)", "headers": [
                {"key": "X-Content-Type-Options", "value": "nosniff"},
                {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
                {"key": "X-Frame-Options", "value": "SAMEORIGIN"},
            ]},
            {"source": "/img/(.*)", "headers": [
                {"key": "Cache-Control", "value": "public, max-age=31536000, immutable"},
            ]},
            {"source": "/assets/(.*)", "headers": [
                {"key": "Cache-Control", "value": "public, max-age=604800"},
            ]},
        ],
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Apache fallback (cPanel hosting)
    (OUT / ".htaccess").write_text(f"""ErrorDocument 404 /404.html
RewriteEngine On
RewriteCond %{{HTTPS}} off [OR]
RewriteCond %{{HTTP_HOST}} ^www\\. [NC]
RewriteRule ^ https://patnapomoshtyambol.com%{{REQUEST_URI}} [L,R=301]
Redirect 301 /gallery.html /galeriya/
Redirect 301 /contacts.html /kontakti/
<IfModule mod_expires.c>
ExpiresActive On
ExpiresByType image/webp "access plus 1 year"
ExpiresByType image/jpeg "access plus 1 year"
ExpiresByType text/css "access plus 1 week"
ExpiresByType application/javascript "access plus 1 week"
</IfModule>
<IfModule mod_deflate.c>
AddOutputFilterByType DEFLATE text/html text/css application/javascript application/json image/svg+xml text/plain application/xml
</IfModule>
""", encoding="utf-8")

if __name__ == "__main__":
    home(); repatrirane(); zemedelska(); kamioni(); na_myasto(); trakia()
    for t in TOWNS:
        town_page(t)
    rayoni(); za_nas(); galeriya(); vaprosi(); kontakti(); not_found()
    extras()
    print(len(PAGES), "indexable pages")
