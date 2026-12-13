# Agent guide

This repository publishes the mechanical design of a 3D-printed case for the Silkscreen e-reader (4.26-inch screen). See [INTENT.md](INTENT.md) for scope and decisions.

## Repository rules

- The default branch is `main`, here and in any new repository.
- The license is CERN-OHL-S v2, matching the upstream projects. Keep [LICENSE](LICENSE) and [NOTICE](NOTICE) as they are; the copyright holder is 310weber.
- The Onshape document is the source of truth. This repository holds its exports in plain Git, no LFS: STEP files in `step/`, 3MF files in `3mf/<screws>/<debug>/` (`self tapping` or `threaded inserts`; `debug port` or `no debug`).
- Name 3MF files `silkscreen_case <version> - <screws> - <debug> - <buttons>.published.3mf`, with `<version>` the Onshape version such as `V71 (r1.0)`; `<screws>` one of `self tapping`, `threaded inserts`; `<debug>` one of `debug port`, `no debug`; `<buttons>` one of `all buttons`, `left buttons`, `right buttons`, `one-per-side buttons`, `power button only`. All 20 combinations ship.
- 3MF files are OrcaSlicer projects with the parts assembled and no printer-specific settings.
- Ask before committing, pushing, creating the GitHub repository, or any other change outside this folder.

## Hero images

README hero shots live in `images/` and are rendered from the Onshape screen captures in `~/Pictures/screenshot_20261213_*-region.png`:

| Image | Capture |
| --- | --- |
| `hero-front.png` | `095022` (front, screen up) |
| `hero-back.png` | `095130` (back, logo and wordmark) |
| `hero-cover.png` | `095244` (slip cover fitted) |

### Look

- Case body: matte charcoal 3D-printed plastic with a soft, visible grain. Not smooth, and not crisp high-contrast print lines. Large flat faces, such as the back, stay smooth with only a subtle grain.
- Logo mark: the real Silkscreen mark, as in `hero-cover.png` and the CAD captures: a rounded parallelogram drawn as a double outline, around a page with evenly spaced lines and a curled corner. The image tool often invents a different mark; check it against the capture.
- Accents in matte off-white (cream pulled toward white, about RGB 227, 222, 218): logos, wordmark, all buttons, the bottom button caps, and the three lines under the screen.
- Slip cover: inverted, so an off-white cover with a charcoal logo.
- Backdrop: bright, airy, very light with a slight cool blue tint, soft daylight glow from the upper left, soft contact shadow. Never warm or orange.
- Bottom buttons (front view): entirely off-white. The cap protrudes slightly beyond the case front with a rounded top edge and a small shadow under it; below the cap the face is flat and flush with the case front, with thin dark seams around it. The face stops a little short of the bottom of its opening, leaving a small dark gap below the button. See `hero-front.png`; the slip cover view shows the same buttons.
- Front screen: e-paper light grey showing the Silkscreen page (logo mark, "silkscreen" wordmark, the tagline "An open board for the reader you want to build" in italic, the intro paragraph from silkscreenreader.com, and "silkscreenreader.com"), set in EB Garamond.

### Method

The image tool makes the base renders in `images/src/`; [tools/hero/hero.py](tools/hero/hero.py) does everything after that. `python3 tools/hero/hero.py all` rebuilds every hero image from its base render.

1. Render the capture with the image tool, keeping its geometry, camera angle, and framing exactly. Ask for a blank light grey screen; the tool garbles long text and may refuse book text.
2. Fix details with targeted edits that change only the named parts. Pass the current render, not an earlier one. Edits can drift the surface texture; when they do, keep the render with the right texture and move the corrected part into it with `hero.py transplant`.
3. Save the result in `images/src/` and run `hero.py all`. For each image, `finish`:
   - matches the off-white to the target in code (never re-render to fix color);
   - draws the Silkscreen page onto the front's screen, through the same perspective, supersampled; if a new front render moves the screen, update its corners in `IMAGES`;
   - corrects perspective: the captures are isometric, so the far end looks too wide; the far side shrinks to 85% with a warp that keeps vertical lines vertical (never a top-to-bottom keystone, which flares the corners);
   - outputs at 2× and crops to the render's aspect ratio with about 8% margin around the device.
4. Inspect every result at full size before showing it, and show the first image of a set for approval before rendering the rest.
