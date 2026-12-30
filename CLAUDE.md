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
- **No articles.** The new site has no blog (Robert, Dec 25, 2026): Soro's automated posts are gone, and `vercel.json` sends every old `/blog` address to the service page it was about. Don't bring back automated articles. The sitemap is `api/sitemap.ts`.
- **IndexNow:** `.github/workflows/indexnow.yml` runs `scripts/indexnow.py`. After a merge to main that changes the site, it waits for Vercel's deploy of that commit, checks the key file is live and sends the pages in the live sitemap to IndexNow (Bing and the others that use it). Run it by hand from the Actions tab. The key is `public/3e63cf9b6ead0a02b8cf43e3b229f5d1.txt` and is public by design: it only proves the site owns the submissions. Google doesn't use IndexNow; it reads the sitemap.

| File | What's in it |
| --- | --- |
| `src/App.tsx` | App shell: header, footer, phone bar, routes |
| `src/pages/Home.tsx` | The home page |
| `src/pages/ServicePage.tsx` | The six service pages (`/services/<slug>`) |
| `src/pages/ServiceArea.tsx` | The town pages (`/towing/<town>`) |
| `src/data/services.ts`, `src/data/serviceAreas.ts` | Content and SEO text for those pages |
| `src/pages/Espanol.tsx`, `src/data/es.ts` | The Spanish pages (`/es`) and all their text |
| `src/lang.tsx` | Which English page matches which Spanish one, and the Español/English switch |
| `src/road/` | The road, Truck 22 and what scrolling does (see below) |
| `src/index.css` | Color tokens, buttons, header, footer |

## Design: "On the way" (Dec 2026)

Every page is one road seen from above. The visitor is in the right lane, Truck 22 is in the other one, coming toward them.

**Home.** It opens on a photo of the shop beside a navy panel that says plainly what Tow Guys is, with the number in one row and the call button (Robert, Dec 30, 2026: a picture of the business and something straightforward first, the animation as you scroll). The road shows at the bottom of the screen (`--peek`), and there's no truck until you scroll. Earlier openings that were turned down: the number painted in the lane beside Truck 22 (up to commit `1e146ab`), digits in three big stacked rows, and the ones in commit `296ab3a`. Then the truck backs up to a stalled car, slides its deck out, winches the car on, then rides along past a real scene for each service, over a rail crossing, under an overpass and past the towns. Then the white wrecker clears a reserved parking spot, the reviews are a crosswalk, and the page ends at the yard.

**Service pages.** The truck rides beside the whole page. Each one shows its own job:

| Page | What happens |
| --- | --- |
| Emergency | What we tow, parked along the way; then the road goes from day into night and the headlights come on |
| Flatbed | What's on the deck changes as you scroll past each line |
| Roadside | Jump start, lockout, flat, out of gas, in the ditch |
| Accident | The crash, the recovery, the police, the yard, what to bring |
| Junk cars | A junker on the deck, and frames showing which three photos to take |
| Impound | The white wrecker instead of Truck 22, and a parking lot |

**Town pages.** The town's name is painted in the lane, then the road crosses that town's own ground (`Place.tsx`): the yard at Gresham, the river at Troutdale, a parking lot at Wood Village, the lake and a rowboat at Fairview, nursery rows at Boring, snow at Sandy, the stone wall at Corbett, a steel bridge at Portland, the freeway at Clackamas.

**Privacy.** The truck beside a sheet of paper. On a phone the paper is full width.

- **Everything is sized in metres.** `--m` in `src/road/road.css` is how many pixels one metre gets. Trucks, lanes, stalls and spacing all use it. `--cl` is where the double line runs; `--lane` is the middle of the truck's lane.
- **Short words go on the road, long ones on an overpass.** A phone's lane fits about 24 letters of body text, so anything longer than a few lines goes in `<Overpass>` (navy, or `pale`). The truck drives under it.
- **Colors** (Robert picked "Concrete" on Dec 25, 2026): pale road, navy words, and orange. `--hot` is only for calling and texting. `--paint` is words on the road, `--slab` is a painted block, `--slab-ink` is words on it. All pairs pass 4.5:1. The two sets he passed on are in commit `ecf3db2`.
- **Type:** the lettering (`.paint`, font "Tow Guys") is Alumni Sans stretched the way letters are painted on a road, and its font size equals the height of a capital. It has capitals, numbers and basic punctuation only (no dashes longer than a hyphen). The big phone number (first screen and footer) has its own font, "Tow Guys Number" (`--digits`): Barlow Semi Condensed cut down to digits, brackets and a dash. Schibsted Grotesk is for everything you read. All self-hosted, with their licenses.
- **`Fit`** sizes each painted line to fill the lane, using letter widths in `src/road/letters.ts`, so it's right in the HTML before any script runs.
- **Lists in `services.ts`:** the part before the `|` is painted big, the rest follows in plain text.
- **Shapes:** square corners. No pills, glows, tickers, icon tiles or gradient text.
- **Speed:** on the home page the shop photo is what Google times as the main image. Keep `fetchPriority="high"` on it, and keep the road's pictures lazy there so they don't load ahead of it. On the service pages it's the truck's soft shadow (`shadow.webp`): keep `fetchPriority="high"` on that and the truck's layers.
- **The shop photo** (`public/images/shop*.avif`, with `.webp` for old browsers) is two crops of `gallery10.jpg`: 1140x900 from (100, 180), and for phones 1000x745 from (110, 255), scaled to 780 wide. The footer uses the same photo.
- **Pictures:** the trucks, cars and ground are 3D models rendered from above (`tools/road`). Truck 22 has the real one's shape, but it's white here (Robert, Dec 30, 2026; the real one is blue). Job photos are Tow Guys' own; don't use stock.
- **Nothing soft or inflated in the pictures** (Robert, Dec 30, 2026: the first set looked "too rounded and AI-ish"). Vehicles get flat panels, tight corners, dark panel gaps and real parts: grilles, lamps, wipers, latches. No balloon shapes, cloudy metal or blurry shadows.
- **The road** is brushed concrete (`road.webp`) with a saw-cut joint every 4.6 m in the truck's lane, drawn in CSS on `.line`. Joints never cross the words: they'd read as a strikethrough. On wide screens there's crushed rock beside it (`gravel.webp`).
- **Review count** (4.9, 69 reviews) was read from Google on Dec 22, 2026. It's in `src/pages/Home.tsx`, twice. Town pages say "50+".
- The other two redesigns from December are on the branches `redesign-24-hours` and `redesign-one-take`.

## Spanish pages (`/es`)

Three pages for people who search "grúa": `/es` (Gresham), `/es/grua-portland` and `/es/compro-carros` (junk cars). Each is the twin of an English page (`PAIRS` in `src/lang.tsx`), and both carry the tags that tell Google so.

- **"Hablamos español" always carries its limit:** "en horario de oficina". Someone answers in Spanish during business hours only (Robert, Dec 29, 2026), and towing is 24 hours, so never promise Spanish at any hour. The exact hours aren't known yet; don't guess them.
- The text uses usted and only facts from the English pages. When a fact changes there (payment, address, areas), change `src/data/es.ts` and `src/pages/Espanol.tsx` too.
- The text-message buttons on these pages write the message in Spanish and English, so whoever reads it at the yard understands it.
- Accented letters live in two small extra font files (`towguys-es.woff2`, `schibsted-grotesk-es.woff2`), built by `tools/road/fonts.py`. A painted line with an accent gets extra room above it (`.fit-up`). Don't put a comma at the end of a painted line that has another under it: it runs into the letters below.

## The road (`src/road`)

| File | What's in it |
| --- | --- |
| `Truck.tsx` | Truck 22 in layers (shadow, chassis, deck, cable, load, cab), everything that can ride on it, and the wrecker |
| `drive.ts` | Home page only: where the truck should be, and the job (deck out, winch, deck home) |
| `Ride.tsx` | Inner pages: the truck riding along, and the pieces they're built from (`Lane`, `Overpass`, `Night`, `Swap`, `Turnoffs`, `Paper`) |
| `Place.tsx` | Each town's own ground |
| `Scene.tsx` | What's waiting at the side of the road for each service |
| `Verge.tsx` | Firs, only at 1100px and wider |
| `Fit.tsx`, `letters.ts` | Painted lines that fill their lane |
| `Roads.tsx` | Keeps names like I-84 in one piece at a line break |
| `road.css`, `pages.css` | Styles. Both are imported at the top of `index.css`, right after Tailwind |

**Keeping the truck smooth.** A phone scrolls the page on one thread and runs scripts on another, so anything a script pins to the page trembles.

- **Inner pages** use no script at all: the truck is CSS `position: sticky` (`.ride-in`). The night truck and the changing loads are copies fixed at the same spot (`.rig`), each seen only through its own stretch of road (`clip-path: inset(0)`), so the line between them wipes across.
- **Home** has one truck (`.run`), fixed to the screen. Scrolling only picks where it should be (`at`: home, low, away) and `glide()` takes it there. Each move is worked out from the truck's position, speed and acceleration at that moment and played as keyframes on the graphics layer, so changing its mind halfway never kicks. Don't go back to CSS transitions for this: they restart at a new speed when interrupted. Never set its position from `scrollY`.
- If it's called back while it's driving off, it either stops short or finishes leaving first; it doesn't turn around mid-screen. It starts below the screen, comes in when the pickup is 20% of a screen from being pinned, and leaves again at 30%, so a small thumb movement can't flip it.
- Every animation on the truck needs `fill: 'both'`. Safari's clock can read a moment ahead during a scroll, and with `forwards` the truck blinks to where it's going for one frame. Chrome never shows this, so test in WebKit too (`webkit2gtk-driver` with Selenium works on Linux).
- The moving truck shows up only when its pictures are decoded.
- `.run-sway` adds a few pixels of drift while riding, from a smoothed copy of the scroll.
- The page holds still for the job (`.stage-pin`). When the pickup doesn't fit on the screen (a phone on its side, very large text) `drive.ts` adds `is-tall` and it scrolls normally, so the button can always be reached.
- The job starts when the pickup is pinned, or 180 ms after someone stops scrolling just short of it. The stalled car is in sight before that, so the truck backs up to where the car is at that moment (`off`) and moves up once when the pickup is pinned. The car is hidden if the truck is ever over its spot.
- A load is only put on or taken off the truck in one step when it's off screen. In sight, it's always winched.
- Measure screen height with `.run-svh` (100svh), not `innerHeight`, which jumps when a phone's address bar hides.
- To test it, look at speed changes from frame to frame, not just trembling, and try slow, normal and stop-and-go scrolling. Drag with real touch events. Chrome's `synthesizeScrollGesture` can silently do nothing.
- Without JavaScript or with reduced motion, `.run` is hidden and parked, loaded trucks show instead (`.ride`), and the wrecker is hidden.
- Truck pictures are 3.5 m by 9.8 m and share one frame. A new load needs its edges in metres added to `LOADS`.

## Motion rules (the Golden Boy kit, same as RobertLazau.com)

- **What to animate:** only `transform` and `opacity`. Never animate layout.
- **Reduce motion:** every effect needs a `prefers-reduced-motion` fallback that shows the finished state.
- **Mouse-only effects:** put them behind `(hover: hover) and (pointer: fine)`.
- **Text:** keep all of it in the prerendered HTML, readable by screen readers and without JavaScript. Never hide something that was already on screen at load.
- **The phone number comes first.** Nothing may delay or hide it; people calling may be stranded.
- **Libraries:** don't add animation libraries. `motion` came out on Dec 26, 2026: it was 44 KB (gzip) for a menu fade and a button hover, which are CSS now.
- **Phones:** nothing may make the page scroll sideways (`scrollWidth` must equal the viewport width).

## Lead events and Speed Insights

- `src/leadEvents.ts` counts leads as Vercel Web Analytics custom events (Pro plan): `Call Click`, `Text Click`, `Email Click` and `Directions Click`, from one click listener started in `src/main.tsx`. `SendLocation.tsx` sends `Send Location Click` and `JunkQuote.tsx` sends `Junk Car Quote Click`, both with a `spot` since Dec 2026.
- Each event has two properties at most (Pro's limit): `page` and `spot`. `spot` comes from the nearest `data-spot` attribute (`big-number`, `hero`, `bottom`, `mobile-bar`, `menu`), else `header`, `footer`, the section id, or `page`. The big number on the first screen is `big-number`, the button under it `hero`; the picker's button is `pickup`. Give a new call button a `data-spot` if you want it counted on its own.
- Never put names, phone numbers, plates or message text in an event.
- Speed Insights (`<SpeedInsights />` in `src/main.tsx`) records real visitors' load speed. It has to be switched on for the project in Vercel too.

