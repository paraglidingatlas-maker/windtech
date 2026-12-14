# Icaro 2000 homepage mock-ups

Pitch mock-ups for Icaro 2000 (icaro2000.com and icaro-helmets.com), built from their own photos and text.

- Live preview: https://paraglidingatlas-maker.github.io/windtech/mockups/icaro/
- Pages: `index.html` (chooser), `one-brand.html` (Option A), `hang-gliders.html` and `helmets.html` (Option B).
- Edit `build.py`, then run `python3 build.py` here to regenerate the HTML.
- Photos (`img/`) are Icaro's and are not kept on main. Copy them from the `gh-pages` branch
  (`git checkout origin/gh-pages -- mockups/icaro/img`, then unstage) before building locally.

**Important:** the Windtech deploy force-pushes `gh-pages`. Before force-pushing, copy
`mockups/` from the current `gh-pages` into the new build output, or the mock-ups disappear.
