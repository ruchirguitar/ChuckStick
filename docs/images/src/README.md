# How the pictures are made

1. `blender -b -P docs/images/src/render_3d.py -- OUT 32 SCENE...` renders the 3D scenes. The scene names are at the end of the script.
2. `node scripts/band_table.js | python3 docs/images/src/draw.py OUT SVG_DIR` adds the labels and makes the diagrams.
3. `python3 docs/images/src/to_png.py docs/images SVG_DIR/*.svg` turns them into PNG files.
4. `python3 scripts/make_blueprints.py` makes the band blueprints from the planner page.

The parts are simple models with estimated sizes.
