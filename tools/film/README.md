# How the film's pictures were made

Reference scripts for `public/film/`. The site doesn't run them. Paths point at the workspace they were made in (`/home/claude/film`), so change those first. Everything starts from Tow Guys' own photos in `public/images` and `public/gallery`.

1. `cut.py`, `cut5.py`: cut each truck and load out of its photo (BiRefNet).
2. `up.py`: sharpen the night, police and excavator photos to twice the size (Real-ESRGAN).
3. `plates.py`, then `roadfix.py`: take the truck out of the background, straighten the road and blur it along the direction of travel.
4. `load.py`: model the phone number in Blender through the same camera as the photo and strap it to the deck. **If the number changes, run this again** for the row and the stack.
5. `glyphs.sh`, then `glexp.py`: the single letters for "What are we picking up?" and the town pages.
6. `assets.py`, `export.py`: wheel blur, shadows, and the WebP files in two sizes.

Needs Python with `bpy`, `onnxruntime`, `pymatting` and `opencv-python`, plus Saira cut to 75% and 50% width (italic, 800) as TTF.
