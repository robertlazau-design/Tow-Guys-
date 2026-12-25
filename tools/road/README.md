# How the road's pictures and lettering were made

Scripts for `public/road/`, `public/fonts/towguys-*.woff2` and `src/road/letters.ts`. The site doesn't run them. Run them from this folder; working files land in `out/`, which isn't committed.

1. `render.py`: models Truck 22, the white wrecker, the loads, the parked cars and the firs in Blender and renders each one from above (62 degrees). `truck.py` was modeled by eye from Tow Guys' own photos (`public/gallery`, `public/images`): the visor, the five amber lights, the headache rack, the diamond-plate deck. About 13 minutes on two CPU cores.
2. `scenes.py`: what's waiting at each service: the car with its hood up, the flat tire, the wreck, the police SUV, the junk car in the weeds, the classic, the cone and the rail crossing.
3. `surfaces.py`: the three roads (pale concrete, blacktop, truck blue).
4. `export.py`: writes the WebP files the site uses. Parked cars and firs lose most of their color here, so Truck 22 is the one that stands out.
5. `fonts.py`: makes the three letterings from open-license fonts (Alumni Sans, Big Shoulders, Anybody; licenses are in `public/fonts`), cut down to capitals and numbers and stretched like letters painted on a road. Font size equals the height of a capital. It also writes the letter widths to `src/road/letters.ts`. Needs the npm packages `@fontsource-variable/alumni-sans`, `big-shoulders` and `anybody` installed in this folder.

`render.py` and `scenes.py` skip anything already in `out/`, so delete a file there to make it again.

Needs Python with `bpy` 5.3, `numpy`, `Pillow`, `fonttools` and `brotli`.
