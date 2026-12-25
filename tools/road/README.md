# How the road's pictures were made

Scripts for `public/road/` and `public/fonts/pavement.woff2`. The site doesn't run them. Run them from this folder; working files land in `out/`, which isn't committed.

1. `render.py`: models Truck 22, the white wrecker, the loads, the parked cars and the firs in Blender and renders each one from above (62 degrees). `truck.py` was modeled by eye from Tow Guys' own photos (`public/gallery`, `public/images`): the visor, the five amber lights, the headache rack, the diamond-plate deck. About 13 minutes on two CPU cores. It skips anything already in `out/`, so delete a file there to make it again.
2. `surfaces.py`: asphalt, concrete, gravel, grass and the worn-paint mask.
3. `export.py`: writes the WebP files the site uses.
4. `font.py`: makes "Tow Guys Pavement" from Overpass (open license, `public/fonts/OFL-Overpass.txt`): heavier, capitals and numbers only, 2.15 times as tall. Needs `overpass-latin-wght-normal.woff2` from the npm package `@fontsource-variable/overpass`. If the letters change, update the widths in `src/road/letters.ts`.

Needs Python with `bpy` 5.3, `numpy`, `Pillow`, `fonttools` and `brotli`.
