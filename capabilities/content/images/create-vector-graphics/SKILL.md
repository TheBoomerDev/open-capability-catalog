---
name: create-vector-graphics
description: "Draws or cleans SVG: icons, illustrations, technical figures and original logos, with simple geometry, accessible and checked at several sizes. Use it to generate vectors, SVG, icons or trace a bitmap (illustration, inkscape)."
---

# Create vector graphics

## Before

Use, minimum size, allowed colours and whether it will be animated. A 16-pixel icon and a poster are different drawings. Characters, logos and other people's works are not copied; make something of your own.

## Build

1. `viewBox` with comfortable numbers, such as 24, 100 or 512, and margins.
2. **Basic shapes first:** rectangles, circles, lines and arcs. Curves with few points.
3. Draw in named layers: background, masses, detail, text.
4. Compute repeated coordinates. For rosettes, gears or grids, generate the SVG with a script.
5. Reuse with `<symbol>` and `<use>`; colours in variables or `currentColor`.
6. Constant stroke. Decide whether it should scale or stay fixed.
7. Important text stays text. Convert it to outlines only in logos or if the font will not travel.

## Look

Export to PNG at the smallest and largest size. On light and on dark. Is the silhouette recognisable without colour? Is anything outside the frame, a gap or a clogged stroke? Fix and repeat. **Code that looks right often draws something else.**

## From an image

Automatic tracing works with few colours and sharp edges. With a photo it yields thousands of points: redraw. Simplify afterwards and compare with the original.

## Deliver

- `<title>` and description if it conveys information; hidden from screen readers if decorative.
- No editor metadata or repeated identifiers.
- **No scripts or external resources.** Someone else's SVG may carry them: clean it before embedding.
- For cutting, embroidery or print, confirm real units, thickness and colour profile.
