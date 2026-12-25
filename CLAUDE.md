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
| `src/App.tsx` | App shell: header, footer, phone bar, routes |
| `src/pages/Home.tsx` | The home page |
| `src/pages/ServicePage.tsx` | The six service pages (`/services/<slug>`) |
| `src/pages/ServiceArea.tsx` | The town pages (`/towing/<town>`) |
| `src/data/services.ts`, `src/data/serviceAreas.ts` | Content and SEO text for those pages |
| `src/road/` | The road, Truck 22 and what scrolling does (see below) |
| `src/index.css` | Color tokens, buttons, header, footer, blog styles |

## Design: "On the way" (Dec 2026)

The home page is one road seen from above, and scrolling drives it. The visitor is in the right lane with the phone number painted on the pavement in front of them; Truck 22 comes toward them in the other lane. It leaves the first screen, winches up a stalled car, rides along past the services, under an overpass and past the towns. Then the white wrecker clears a reserved parking spot, the reviews are a crosswalk, and the page ends at the yard. Service and town pages open on the same road, with the page's own words painted in the lane.

- **Everything is sized in metres.** `--m` in `src/road/road.css` is how many pixels one metre gets. Trucks, lanes, stalls and spacing all use it. `--cl` is where the double yellow line runs; `--lane` is the middle of the truck's lane.
- **Colors:** asphalt, road-paint white (`--paint`), center-line yellow (`--yellow`), concrete, and the truck's own blue. `--orange` `#ff5500` is only for calling and texting; text on it is `--ink`, because white fails contrast.
- **Type:** "Tow Guys Pavement" (`.paint` for worn white paint on asphalt, `.stencil` for ink on concrete) is Overpass stretched the way letters are painted on a road. It has capitals, numbers and basic punctuation only. Overpass itself is for everything you read. Both are self-hosted with their license.
- **`Fit`** sizes each painted line to fill the lane on phones, using letter widths in `src/road/letters.ts`, so it's right in the HTML before any script runs.
- **Shapes:** square corners. No pills, glows, tickers, icon tiles or gradient text.
- **Pictures:** the trucks and cars are 3D models rendered from above (`tools/road`). Truck 22 is modeled on the real one. Job photos are Tow Guys' own; don't use stock.
- **Review count** (4.9, 69 reviews) was read from Google on Dec 22, 2026. It's in `src/pages/Home.tsx`, twice.
- The other two redesigns from December are on the branches `redesign-24-hours` and `redesign-one-take`.

## The road (`src/road`)

| File | What's in it |
| --- | --- |
| `Truck.tsx` | Truck 22 in layers (shadow, chassis, deck, load, cab), and the four loads with their sizes |
| `drive.ts` | What scrolling adds: the hero truck pulls away, the deck loads, the truck leaves after the last town, the wrecker clears the spot |
| `RoadTop.tsx` | The first screen of service and town pages |
| `Verge.tsx` | Grass and firs, only at 1100px and wider |
| `Fit.tsx`, `letters.ts` | Painted lines that fill their lane |
| `road.css`, `pages.css` | Styles. Both are imported at the top of `index.css`, right after Tailwind |

- The driving itself is CSS `position: sticky` on `.ride-in`, so the truck can't jitter and it works without JavaScript. Don't replace it with script.
- Without JavaScript or with reduced motion, every truck is parked and loaded, and the wrecker is hidden.
- Truck pictures are 3.5 m by 9.8 m and share one frame. A new load needs its edges in metres added to `LOADS`.

## Motion rules (the Golden Boy kit, same as RobertLazau.com)

- **What to animate:** only `transform` and `opacity`. Never animate layout.
- **Reduce motion:** every effect needs a `prefers-reduced-motion` fallback that shows the finished state.
- **Mouse-only effects:** put them behind `(hover: hover) and (pointer: fine)`.
- **Text:** keep all of it in the prerendered HTML, readable by screen readers and without JavaScript. Never hide something that was already on screen at load.
- **The phone number comes first.** Nothing may delay or hide it; people calling may be stranded.
- **Libraries:** don't add animation libraries. `motion` is already in the bundle.
- **Phones:** nothing may make the page scroll sideways (`scrollWidth` must equal the viewport width).

## Lead events and Speed Insights

- `src/leadEvents.ts` counts leads as Vercel Web Analytics custom events (Pro plan): `Call Click`, `Text Click`, `Email Click` and `Directions Click`, from one click listener started in `src/main.tsx`. `SendLocation.tsx` sends `Send Location Click` and `JunkQuote.tsx` sends `Junk Car Quote Click`, both with a `spot` since Dec 2026.
- Each event has two properties at most (Pro's limit): `page` and `spot`. `spot` comes from the nearest `data-spot` attribute (`big-number`, `hero`, `bottom`, `mobile-bar`, `menu`), else `header`, `footer`, the section id, or `page`. The number painted on the road is `big-number`; the picker's button is `pickup`. Give a new call button a `data-spot` if you want it counted on its own.
- Never put names, phone numbers, plates or message text in an event.
- Speed Insights (`<SpeedInsights />` in `src/main.tsx`) records real visitors' load speed. It has to be switched on for the project in Vercel too.

