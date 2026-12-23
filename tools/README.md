# Tools

`pip install opencv-python numpy OpenEXR playwright`, and `ffmpeg` on the path. Folders are set in `paths.py`.

## Renders to page

| Script | Makes in `docs/` |
|---|---|
| `page_assets.py` | turning pictures, 360° rooms, button pictures, `top.jpg`, `data.js` |
| `turns.py` | the 60 fps turns between the views, `m-*.mp4` |
| `clouds.py` | flight above the clouds, `sky*.mp4` |
| `aerial.py` | aerial flight, `up*.mp4` |
| `enter.py` | flight into the flat, `enter*.mp4` |

`aerial.py` and `enter.py` use the exact position of every point for the in-between pictures. Render the positions first (about 0.7 s a picture, no graphics card needed):

```
python tools/run_blender.py light=gold apt=1 fpy=web.py film=web web=geo dir=../work/geo/aer dev=cpu
python tools/run_blender.py light=gold apt=1 film=ext geo=enter lay=a w=1920 dir=../work/geo/enter dev=cpu
python tools/run_blender.py light=gold apt=1 film=ext geo=enter lay=b w=1920 dir=../work/geo/enter dev=cpu
```

## Film

`assemble_film.py SRC OUT.mp4 1920 1080 20 18`, where SRC holds `shot_*.mp4` and `pan_*.jpg`.

## Tests

```
python tools/test_page.py docs      walks through the page on desktop and phone size, saves screenshots
python tools/test_sheets.py         puts them on three sheets
python tools/test_sizes.py docs     does the side panel fit on four screen sizes
```
They expect Chrome at `/usr/bin/google-chrome`; change `executable_path` on Windows or Mac.
