# Real estate project

Interactive 3D tour of a building and an 89 m² first-floor flat. Turn the building, fly above it, enter the flat and look around every room in 360°. Macedonian and English, desktop and phone.

![The building at sunset](renders/building-sunset.jpg)

## What is where

| Folder | What it holds |
|---|---|
| `docs/` | the finished web page: `index.html`, `app.js` and its pictures and clips |
| `blender/` | the 3D model, written as Python scripts, and `building.blend` to open and look around |
| `tools/` | scripts that turn renders into the page and the film, and the page tests |
| `renders/` | finished pictures and the 1080p film |

## Start

```
git clone https://github.com/viktorshaurek/real-estate-project.git
cd real-estate-project
python -m http.server 8000 -d docs
```

Open http://localhost:8000. Opening `index.html` by double-click does not work, the page has to come from a server.

## Working together

1. Get the latest version: `git pull`
2. Make a branch for your change: `git checkout -b new-sofa`
3. Save it: `git add -A`, then `git commit -m "New sofa in the living room"`
4. Send it: `git push -u origin new-sofa`
5. Open a pull request on GitHub, let the other person look, then merge

Tell each other before both of you change `apt.py`, `build.py` or `building.blend`. A `.blend` file cannot be merged: the last one saved wins.

## Common changes

| Change | Where |
|---|---|
| Text, facts about the flat, languages | `T` at the top of `docs/app.js` |
| Colours and layout of the page | `<style>` in `docs/index.html` |
| Which way a room faces when you enter | `LOOK` in `docs/app.js` (and in `tools/page_assets.py` for the button pictures) |
| Furniture, walls, room materials | `blender/apt.py` |
| Facade, roof, street, trees, light | `blender/build.py` |
| Camera path of the film | `KN` in `blender/film.py` |
| Views of the page, room camera points | `RK`, `AK`, `CK`, `PN` in `blender/web.py` |

Text and layout changes show at once. Anything in 3D has to be rendered again, see [blender/README.md](blender/README.md).

**The scripts are the original, `building.blend` is made from them.** A change made by hand in the `.blend` does not reach the page. Put it in the scripts, then make the file again:

```
python tools/run_blender.py light=gold apt=1 cams=none save=building.blend
```

## Put it online

Settings → Pages → Deploy from a branch → `main`, folder `/docs`. The page is then at https://viktorshaurek.github.io/real-estate-project/ and updates after every push to `main`.

## Good to know

- The back of the building, the roof details, the neighbours and the street are approximate, there were no photos of them.
- The model is slightly larger than 89 m²; dimensions were estimated from photos and a sketch. Furniture and finishes are a proposal.
- Raw render frames (about 1 GB with everything) are not here. They are on the computer that rendered them, in `kadri` and `web_kadri`.
