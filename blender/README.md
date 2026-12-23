# The 3D model

Made with Blender 5.3. `build.py` builds the whole scene, then loads `apt.py` (the flat) and, if asked, `film.py` or `web.py`.

## A quick picture

With Blender installed:

```
blender -b --factory-startup -P blender/build.py -- out=blender light=gold apt=1 cams=hero w=960 spp=48
```

Without it, on Python 3.13: `pip install bpy`, then `python tools/run_blender.py light=gold apt=1 cams=hero w=960 spp=48`.

The result is `blender/t_hero_gold.jpg`. Give `out` as a full path if Blender cannot find the scripts.

| Argument | Meaning |
|---|---|
| `light` | `gold` sunset, `day` |
| `apt=1` | build the flat too |
| `cams` | `hero front left right match doll dnevna dnevna2 kujna spalna soba1 soba2 banja1 banja2 hodnik` |
| `w`, `spp` | picture width, samples (48 fast, 256 final) |
| `save=x.blend` | also save the scene |

Room names: dnevna living room, kujna kitchen, spalna main bedroom, soba room, banja bathroom, hodnik hallway, `doll` flat from above.

## Everything for the film and the page

`render_all.py` renders the film (`kadri/`), `render_web.py` waits for it and renders the page (`web_kadri/`). Both continue where they stopped.

```
blender -b --factory-startup -P blender/render_all.py -- /full/path/to/blender
blender -b --factory-startup -P blender/render_web.py -- /full/path/to/blender
```

On an RTX 3050 (4 GB): film about 3 h 40 min, page about 3 h 45 min, falling furniture at 60 pictures a second about 1 h more. Render one thing at a time, two at once do not fit in 4 GB.

To render only one room again, delete its `web_kadri/pano_<room>.jpg` and run:

```
blender -b --factory-startup -P blender/build.py -- out=blender light=gold apt=1 fpy=web.py film=web dir=web_kadri web=pano rooms=dnevna pw=6144 spp=150 thr=.014
```
Then `python tools/page_assets.py`. New furniture also shows from above and in the flight into the flat, so those need new renders too.

## Coordinates

Metres. x along the street, y into the building, z up. In the flat `(u, v, z)`: u into the building, v along the street, z from the floor. `AW((u,v,z))` turns it into scene coordinates. Every piece of furniture starts with `FU('name')`; the film drops the pieces one by one by these names.
