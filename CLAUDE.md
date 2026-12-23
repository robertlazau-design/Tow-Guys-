# Tow Guys (towguysgresham.com): notes for Claude

The website for Tow Guys 24HR Roadside, a 24/7 towing company in Gresham, Oregon. Robert Lazau (Golden Boy Productions) builds and runs it for the owner, his brother. Read this before changing anything.

## How Robert works

- **Never commit to `main`.** Use a feature branch and open a pull request; Robert merges.
- **Keep commits few.** Vercel has a daily build cap, so bundle related changes into one PR.
- **Show the change first.** For anything visual, send a side-by-side video (now vs. new) and the gzip size difference before opening the PR.
- **Don't invent facts.** No made-up prices, response times, discounts, awards, licenses, review counts or customer stories. If something is unknown, ask.
- **Google profile posts are drafts.** Robert approves each one.

## Stack

- Vite, React 19 and Tailwind CSS 4, hosted on Vercel (project `tow-guys`).
- Pages are prerendered to static HTML by `scripts/prerender.mjs`. `npm run build` builds and prerenders. `npm run lint` type-checks.
- Blog posts come from Soro and are served as real HTML by `api/blog-post.ts` (`/blog` and `/blog?post=<slug>`). The sitemap is `api/sitemap.ts`.
- **IndexNow:** `.github/workflows/indexnow.yml` runs `scripts/indexnow.py`. After a merge to main that changes the site, it waits for Vercel's deploy of that commit, checks the key file is live and sends the site's pages from the live sitemap to IndexNow (Bing and the others that use it), leaving out blog posts. Every day at 14:23 UTC it sends blog posts dated yesterday or today, since Soro publishes them without a code change. Run it by hand from the Actions tab (tick "all" to send every page). The key is `public/3e63cf9b6ead0a02b8cf43e3b229f5d1.txt` and is public by design: it only proves the site owns the submissions. GitHub pauses scheduled runs after 60 days without repo activity; turn it back on from the Actions tab. Google doesn't use IndexNow; it reads the sitemap.

| File | What's in it |
| --- | --- |
| `src/App.tsx` | App shell: header, footer (the yard at noon) and the phone bar |
| `src/film/` | The home page's film and everything cut from it (see below) |
| `src/pages/Home.tsx` | The home page |
| `src/components/SendLocation.tsx` | "Text my location" button, and `openText()` for pre-filled texts |
| `src/pages/ServicePage.tsx` | The six service pages (`/services/<slug>`) |
| `src/pages/ServiceArea.tsx` | The town pages (`/towing/<town>`) |
| `src/data/services.ts`, `src/data/serviceAreas.ts` | Content and SEO text for those pages |
| `src/effects.tsx` | The leaning call button |
| `src/index.css` | Brand tokens and shared styles (`tg-` classes) |

## Design: "One take" (Dec 2026)

The home page opens on a single tracking shot alongside Tow Guys' own trucks. Scrolling moves it on: the phone number on the flatbed, a Gresham police SUV, an excavator, then the wrecker at night. A pole passes the camera to hide each cut. Service pages open on a still from it, and each town page has the town's name on the flatbed. Every truck and load is cut from a real job photo; the only things added are the 3D letters. Don't use stock.

- **Colors** are CSS variables in `src/index.css`, sampled from those photos: `--night` `#0b080a`, `--noon` `#2d5fa4` (footer), `--horizon` `#8bbcfa` (links and small headings on dark), `--peterbilt` `#01388a` (property managers). `--orange` `#ff5500` is only for calling and texting; text on it is `--night`, because white fails contrast.
- **Type:** Saira (`font-display`), slanted and heavy like the lettering on the truck doors, for numbers and headings. Overpass (`font-sans`, `font-mono`), drawn from US road signs, for everything you read. Both are self-hosted, cut-down files in `public/fonts` with their licenses; a character outside basic English needs the files rebuilt.
- **Shapes:** one 4px corner radius. No pills, glows, tickers, icon tiles or gradient text.
- **Logo:** `public/logo-on-dark.webp` is for dark or blue backgrounds (white script, as painted on the Peterbilt). `public/logo.png` stays for search engines.
- **Phone number:** it's a picture on the truck (`public/film/number-*`, `tower-*`) as well as text. If it ever changes, re-render those (`tools/film/README.md`).
- **Review count** (4.9, 69 reviews) was read from Google on Dec 22, 2026. It's in `src/film/OneTake.tsx` and `src/pages/Home.tsx`.

## The film (`src/film`)

| File | What's in it |
| --- | --- |
| `OneTake.tsx` | The film: shot list, cut timing (`CUTS`, in screens of scroll) and the words over each shot |
| `shots.tsx` | The four trucks' measurements and `at()`, which places a picture by its spot in the original photo |
| `road.ts` | The moving road: one small WebGL2 shader, no library |
| `Frame.tsx` | A still frame at the top of service and town pages. `load` is `police`, `dig`, `night`, `wrecker` or `{ word }` |
| `LoadYours.tsx` | "What are we picking up?": the visitor's words in 3D letters on the deck, then into their text |
| `film.css` | All of its styles. Must stay imported at the top of `index.css`, right after Tailwind |

- `--u` is one pixel of the original photo. Everything is sized from it in CSS, so the first frame is right before any script runs.
- Three layouts: wide, tall (`TALL` in `shots.tsx`; the same query is in `film.css`) and a phone on its side.
- Without WebGL the road is a still picture and the rest works. With reduced motion the four shots stack as stills. Without JavaScript the first frame shows and the rest is plain text.
- The later shots' pictures wait until the page has loaded (`data-srcset`).

## Motion rules (the Golden Boy kit, same as RobertLazau.com)

- **What to animate:** only `transform` and `opacity`. The film also moves a `clip-path` edge at each cut, which only repaints. Never animate layout.
- **Reduce motion:** every effect needs a `prefers-reduced-motion` fallback that shows the finished state.
- **Mouse-only effects:** put them behind `(hover: hover) and (pointer: fine)`.
- **Text:** keep all of it in the prerendered HTML, readable by screen readers and without JavaScript. Never hide something that was already on screen at load.
- **The phone number comes first.** Nothing may delay or hide it; people calling may be stranded.
- **Libraries:** don't add animation libraries. `motion` is already in the bundle.
- **Phones:** nothing may make the page scroll sideways (`scrollWidth` must equal the viewport width).

## Other motion

- `MagneticLink` (`src/effects.tsx`): the "Call now" buttons on the home, service and town pages lean toward the cursor.
- `PhoneBar` (`App.tsx`): Call and Text my location, always on screen on phones.

## Lead events and Speed Insights

- `src/leadEvents.ts` counts leads as Vercel Web Analytics custom events (Pro plan): `Call Click`, `Text Click`, `Email Click` and `Directions Click`, from one click listener started in `src/main.tsx`. `SendLocation.tsx` sends `Send Location Click` and `src/film/LoadYours.tsx` sends `Junk Car Quote Click`, both with a `spot` since Dec 2026.
- Each event has two properties at most (Pro's limit): `page` and `spot`. `spot` comes from the nearest `data-spot` attribute (`big-number`, `hero`, `bottom`, `mobile-bar`, `menu`), else `header`, `footer`, the section id, or `page`. The 3D number on the truck is `big-number`. Give a new call button a `data-spot` if you want it counted on its own.
- Never put names, phone numbers, plates or message text in an event.
- Speed Insights (`<SpeedInsights />` in `src/main.tsx`) records real visitors' load speed. It has to be switched on for the project in Vercel too.

