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
| `src/pages/Home.tsx` | The home page |
| `src/components/SendLocation.tsx` | "Text my location" button, and `openText()` for pre-filled texts |
| `src/pages/ServicePage.tsx` | The six service pages (`/services/<slug>`) |
| `src/pages/ServiceArea.tsx` | The town pages (`/towing/<town>`) |
| `src/data/services.ts`, `src/data/serviceAreas.ts` | Content and SEO text for those pages |
| `src/effects.tsx` | Motion effects (see below) |
| `src/index.css` | Brand tokens and effect styles (`tg-` classes) |

## Design: "24 hours" (Dec 2026)

The home page runs like a shift: the wrecker at night in the rain, overcast in the middle, the yard at noon in the footer. Every photo is Tow Guys' own. Keep that order when adding sections, and don't use stock.

- **Colors** are CSS variables in `src/index.css`, sampled from those photos: `--night` `#0b080a`, `--overcast` `#e9ebf0`, `--noon` `#2d5fa4`, `--horizon` `#8bbcfa` (links and small headings on dark), `--peterbilt` `#01388a` (row hover). `--orange` `#ff5500` is only for calling and texting; text on it is `--night`, because white fails contrast.
- **Type:** Saira (`font-display`), slanted and heavy like the lettering on the truck doors, for numbers and big headings. Overpass (`font-sans`, `font-mono`), drawn from US road signs, for everything you read. Under about 24px use Overpass bold, not slanted Saira. Both are self-hosted, cut-down files in `public/fonts` with their licenses; a character outside basic English needs the files rebuilt.
- **Shapes:** one 4px corner radius. No pills, glows, tickers, card grids or gradient text.
- **Logo:** `public/logo-on-dark.webp` is for dark or blue backgrounds (white script, as painted on the Peterbilt). `public/logo.png` stays for search engines.
- **Photos:** `hero-night*.webp` and `yard-noon*.webp` have their own phone crops. Service row photos also need a `-400.webp`.
- **Review count** (4.9, 69 reviews) was read from Google on Dec 22, 2026. It's in two places in `Home.tsx`.

## Motion rules (the Golden Boy kit, same as RobertLazau.com)

- **What to animate:** only `transform` and `opacity`, plus small paint-only touches (a text color glint, a card light). Never animate layout.
- **Easing:** `--tg-ease-cut` (`cubic-bezier(0.76, 0, 0.24, 1)`) for things that open or close.
- **Reduce motion:** every effect needs a `prefers-reduced-motion` fallback that shows the finished state.
- **Mouse-only effects:** put them behind `(hover: hover) and (pointer: fine)`.
- **Text:** keep all of it in the prerendered HTML. Never hide content until JavaScript runs, and never hide something that was already on screen at load.
- **The phone number comes first.** Nothing may delay or hide it; people calling may be stranded.
- **Libraries:** don't add animation libraries. `motion` is already in the bundle.
- **Phones:** nothing may make the page scroll sideways (`scrollWidth` must equal the viewport width).

## Effects in `src/effects.tsx` (styles in `index.css`)

| Effect | Where | What it does |
| --- | --- | --- |
| `.tg-beacon` + `.tg-glint` | Home hero | The truck's amber lights flash three times after load and the phone number catches each pass. Readable from the first frame. |
| `Letterbox` | Home: the police SUV photo | Widescreen bars open the first time it scrolls into view. If the photo already peeks into the first screen on load, it stays as is. |
| `MagneticLink` | "Call now" buttons: home hero, service pages, town pages | The button leans toward the cursor. |
| `PhoneBar` (`App.tsx`) | Phones, every page | Call and Text my location. On the home page it slides in once the hero's own buttons have scrolled away. |

## Lead events and Speed Insights

- `src/leadEvents.ts` counts leads as Vercel Web Analytics custom events (Pro plan): `Call Click`, `Text Click`, `Email Click` and `Directions Click`, from one click listener started in `src/main.tsx`. `SendLocation.tsx` sends `Send Location Click` and `Home.tsx` sends `Junk Car Quote Click`, both with a `spot` since Dec 2026.
- Each event has two properties at most (Pro's limit): `page` and `spot`. `spot` comes from the nearest `data-spot` attribute (`big-number`, `hero`, `bottom`, `mobile-bar`, `menu`), else `header`, `footer`, the section id, or `page`. Give a new call button a `data-spot` if you want it counted on its own.
- Never put names, phone numbers, plates or message text in an event.
- Speed Insights (`<SpeedInsights />` in `src/main.tsx`) records real visitors' load speed. It has to be switched on for the project in Vercel too.

