# Profile artwork

Run the commands below from the repository root. Keep Blender renders outside the checkout. Only the finished profile images belong in `assets/`.

## The desktop and phone banners

`studio.py` builds the computer, keyboard, leaves, lights and animation from geometry in Blender 5.2. The scene lasts 192 frames at 24 fps. The camera is fixed, so only the first frame needs a full render. Later frames cover the moving parts, with still poses held between keyframes.

`banner.py` combines the frames, lays out the lettering for each screen size and encodes two looping WebPs and two static alternatives. It requires NumPy and Pillow with WebP support. Set `PROFILE_FONT_ROOT` if your fonts are outside `/usr/share/fonts`. The banner uses `inter/Inter.ttc`, `noto/NotoSerifDisplay-MediumItalic.ttf` and `noto/NotoSansMono-Regular.ttf`.

```bash
studio="$(mktemp -d)"
blender --background --factory-startup --python-exit-code 1 --python tools/studio.py -- "$studio"
python3 tools/banner.py "$studio"
blender --background --factory-startup --python-exit-code 1 --python tools/studio.py -- assets/projects --icons --size 192 --samples 48
```

On a Flatpak installation, use `flatpak run org.blender.Blender` for the Blender command and a working directory visible to the sandbox. The first command that runs Blender also saves `BlushRins.blend` in the chosen directory. Use `--frames 1 90 120` after the directory for a quick review of the face, greeting and heart. A full run generates the frame list required for animation export.

## Keycaps, contact links and diagrams

Edit the templates in `tools/src/`. All nine keys use `keycap.svg.in`. The legends, colors and press timing live in `gen.keycaps()`. The SVG builder outlines type with fontTools 4.68.0 so GitHub does not need to load fonts. It uses Inter and the regular and bold faces of Noto Sans Mono.

```bash
python3 -I tools/build.py
python3 -I tools/build.py --check
```

The check rebuilds into a temporary directory, compares the SVGs with the committed files and checks the README image paths, including the phone and reduced-motion alternatives. CI uses the pinned fonts in `tools/ci-fonts.sh`.

## Contribution panel

The existing daily workflow runs `activity.py` and publishes four SVGs on the `contribution-art` branch. One GitHub GraphQL request supplies the yearly totals and the most recent 112 daily contribution levels. The mint trail passes over the grid without changing any values. Reduced-motion versions omit the trail.

Use an authenticated GitHub CLI to generate a local copy.

```bash
python3 -I tools/activity.py BlushRins "$(mktemp -d)"
```
