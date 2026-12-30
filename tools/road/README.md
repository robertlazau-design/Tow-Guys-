# How the road's pictures and lettering were made

Scripts for `public/road/`, the lettering in `public/fonts` and `src/road/letters.ts`. The site doesn't run them. Run them from this folder; working files land in `out/`, which isn't committed.

1. `render.py`: models Truck 22, the white wrecker, the loads, the parked cars and the firs in Blender and renders each one from above (62 degrees). `truck.py` was modeled by eye from Tow Guys' own photos (`public/gallery`, `public/images`): the visor, the five amber lights, the square grille, the headache rack, the diamond-plate deck. It's painted white (`M['body']`); the real one is blue.
2. `scenes.py`: what's waiting at each service on the home page: the car with its hood up, the flat tire, the wreck, the police SUV, the junk car in the weeds, the classic, the cone and the rail crossing.
3. `service_cars.py` and `junk_load.py`: more of the same for the service pages: jump start, lockout, out of gas, in the ditch, the box truck, and the loads that ride on the deck.
4. `ground.py` and `snowy_fir.py`: what the towns stand on: rock bank, stone guard wall, bridge rail, steel truss, nursery rows, the rowboat, a fir with snow on it.
5. `surfaces.py`: the pale concrete road and the crushed rock beside it. `tiles.py`: river water, snow and the headlight beams. All of them repeat without a seam.
6. `export.py`: writes the WebP files the site uses. Parked cars, firs and nursery rows lose most of their color here, so Truck 22 is the one that stands out.
7. `fonts.py`: makes the lettering from Alumni Sans (open license, in `public/fonts`), cut down to capitals and numbers and stretched like letters painted on a road. Font size equals the height of a capital. It also writes the letter widths to `src/road/letters.ts`. It writes the Spanish letters (Á É Í Ó Ú Ü Ñ ¿ ¡) to files of their own, `towguys-es.woff2` and `schibsted-grotesk-es.woff2`, so pages without them don't pay for them. Needs the npm packages `@fontsource-variable/alumni-sans` and `@fontsource-variable/schibsted-grotesk` installed in this folder.
8. `number_font.py`: the phone number's font, `towguys-number.woff2`, from Barlow Semi Condensed (open license). It prints the row widths that `road.css` and `index.css` use. Needs the npm package `@fontsource/barlow-semi-condensed` installed in this folder.

The Blender scripts skip anything already in `out/`, so delete a file there to make it again. They use the graphics card if there is one: about 8 seconds a picture on an M2 MacBook, after a minute or two the first time. Run one script at a time, since two at once run an 8 GB Mac out of graphics memory.

`kit.py` has the shapes. `Car` and `Cabin` make a body and its windows with real shoulders and flat tops, `rsec` a panel with straight sides and a small corner, `prism` a shape drawn from above, `frame` square steel tube, and `drape` and `line` lay lamps, badges and panel gaps on a finished shape. Reach for `ball` and `Body` last: they're what made the first set look inflated.

Needs Python with `bpy` 5.3, `numpy`, `Pillow`, `fonttools` and `brotli`.
