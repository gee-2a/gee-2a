# How the scenes were made

The pictures in `assets/*.webp` are 3D scenes modelled and lit in Blender, then animated as looping WebP files. They do not change, and nothing here needs to run for them to show. `assets/still` holds one still frame of each scene for visitors who ask their device for reduced motion.

## The Marauder's Map

`draw_map.py` writes live GitHub numbers onto a rendered sheet of parchment (`map/*.jpg`) and saves `assets/marauders-map.webp`. The workflow in `.github/workflows/marauders-map.yml` runs it once a day. It commits a new map only when a number has changed or the map is a week old.

Run the workflow by hand from the Actions tab: **Redraw the Marauder's Map**, then **Run workflow**.

## Fonts

`fonts` holds Cinzel Decorative and IM Fell English, both under the SIL Open Font License included beside them.

## Older files

`draw_art.py`, `ink.py`, `glyphs.json` and `assets/*.svg` belong to the earlier illustrated version. The README no longer uses them.
