# Пътна помощ Ямбол: website and ranking plan

The new site is in `site/`. It is plain static HTML, so it is very fast and can be hosted for free.

## How to edit and rebuild

- **Business details** (phone, address, social links) are all in the `SITE = {...}` block at the top of `tools/build.py`. Change them there once and every page updates.
- **Page text** is in the functions in `tools/build.py`. Town text is in `TOWNS`.
- **New photos**: put the file in `old-assets/`, add it to `tools/images.py` and to `IMG` in `build.py`, then run:

```
python tools/images.py
python tools/build.py
python tools/check.py
```

---

## 1. Confirm these facts before going live

The site only states facts taken from the old sites, the trucks and the photos. Please check each item:

| Item | Current state |
|---|---|
| Street address | **Left empty.** Online listings show "ул. Обходен път Изток 90" (base) and "ул. Странджа 31" (registered seat). Put the address **exactly as it appears in Google Business Profile** into `SITE["street"]`. |
| Second phone 0876 443 284 | Found on trafik.bg. It is not used on the site. If it's old, have it removed from trafik.bg. |
| Viber / WhatsApp | The site has Viber and WhatsApp buttons. Remove them if he doesn't use these apps. |
| "We tell you the price before we set off" | Used as a selling point. Confirm it's true. |
| Passenger seats in the cab | The site says passengers can ride along. |
| Fleet | Ford Transit, Mercedes Atego, MAN (orange), MAN TGA up to 20 t, DAF XF + low-bed trailer. Add or remove trucks as needed. |
| Oversize permits | The site only *explains* that APİ permits exist. It does not promise to arrange them. If he does arrange them, say so on the site, because that sells. |
| Facebook / Instagram / Google Maps links | Add them to `SITE["same_as"]`. |

## 2. Put the site online (about 1 hour)

1. Create a free **Cloudflare Pages** or **Netlify** account and upload the `site/` folder. The `_headers` and `_redirects` files are already included. For ordinary cPanel hosting, `.htaccess` is included instead.
2. Point **patnapomoshtyambol.com** at the new host. You need the domain login; the old site was built by "Онлайн България ООД".
3. **Keep patnayambol.eu**, because it is painted on the trucks. Set it to permanently redirect (301) to `https://patnapomoshtyambol.com`. Two domains with similar content compete with each other and both rank lower.
4. Check that https works and that `www` redirects to the version without `www`.

## 3. Search engines (day 1)

- **Google Search Console**: add the domain, submit `https://patnapomoshtyambol.com/sitemap.xml`, and use "URL inspection → Request indexing" for the home page and the main service pages.
- **Bing Webmaster Tools**: import the site from Search Console. ChatGPT search and Copilot use Bing's index, so this matters for AI answers.
- **Rich Results Test** (search.google.com/test/rich-results): confirm the business schema is detected.

## 4. Google Business Profile: the most important step

For "пътна помощ ямбол", Google shows the **map listings (the local pack) above the normal results**. Most calls come from there, and the listing depends on the profile and reviews more than on the website.

1. Claim or verify the profile at business.google.com.
2. **Name**: use the real brand, for example "Пътна помощ Ямбол – Бакалов 99". Don't add extra keywords; Google suspends listings for that.
3. **Primary category**: *Пътна помощ* (Towing service). Secondary: *Roadside assistance service*, *Транспорт на тежко оборудване*, *Транспортна услуга*.
4. **Hours**: open 24 hours, all 7 days. Also set special hours for holidays.
5. **Phone**: 0896 920 907. **Website**: https://patnapomoshtyambol.com
6. **Service area**: Ямбол, the Ямбол province municipalities, Сливен, Нова Загора, Карнобат.
7. **Services**: add every service with a short description, copying the wording from the site.
8. **Photos**: 20+ real photos of the trucks with the logo and phone visible, then 2–3 new photos every month.
9. **Posts**: one post a week, for example a photo of a job: "Превоз на сеялка Kuhn от Елхово до Ямбол".
10. **Reviews** (the biggest ranking factor):
    - After **every** job, send the customer the review link by SMS or Viber. Get the link from GBP → "Ask for reviews".
    - Goal: 50+ reviews, then at least 4 new ones a month. Reviews that mention the service and town ("репатрак", "Ямбол", "трактор") help most.
    - Reply to every review, good or bad.
    - Never buy reviews or write fake ones. Google deletes them and can suspend the listing.

## 5. Same details everywhere (citations)

Name, phone and address must be **identical** everywhere. Create or update listings on:
Facebook page, Apple Business Connect (Apple Maps and Siri), Bing Places, trafik.bg, oink.bg, goldenpages.bg, bazar.bg / alo.bg ads (link to the site), Waze (Waze for Cities / local ads), and Bulgarian towing directories.

## 6. Links from local businesses

Get a link to the site from businesses he already works with:
- **Megatron / John Deere Yambol** (the tractor photo was taken at their showroom), plus other machinery dealers. Ask for a "transport partner" link.
- Car repair shops (e.g. the Bi Auto shop mentioned in a customer review), tyre shops, insurance brokers, car dealers.
- Local news sites, by sponsoring a youth sports team or similar.
A few local links beat hundreds of spam links. Never buy link packages.

## 7. AI search (ChatGPT, Gemini, Perplexity, Google AI Overviews)

Already built into the site:
- Full schema: AutomotiveBusiness, Service, FAQPage, BreadcrumbList, ImageGallery.
- `llms.txt`: a summary of the business written for AI models.
- `robots.txt` lets the AI crawlers in.
- Clear question-and-answer content, with consistent facts on every page.

What else feeds AI answers: Bing Places, Google reviews, and mentions on other sites (points 4–6).

## 8. Ongoing (30 minutes a month)

- Add new real job photos to the gallery with descriptive captions.
- Check Search Console → Performance to see which searches bring visitors, and strengthen those pages.
- Check GBP → Performance → Calls.

## Realistic expectations

- **Normal results**: the new site should overtake most competitors within 1–3 months of indexing, because the competing sites are weak (empty meta descriptions, no schema, stock photos).
- **Map pack**: depends mainly on reviews and on how close the searcher is to the business. Steady reviews are the way to reach #1.
- Nobody can honestly guarantee #1. Anyone who does is lying.
