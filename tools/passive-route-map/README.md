# Passive route map

Draws a passive tree route as an SVG for the build cards: the shortest path from a class start to chosen notables or keystones, colour-coded by leveling phase.

## How it works

- Reads the passive tree from Path of Building's PoE2 data (`src/TreeData/<version>/tree.json` in [PathOfBuilding-PoE2](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2)).
- Builds the node graph (skipping Ascendancy nodes and other class starts) and finds shortest routes with breadth-first search.
- `render.py` currently draws the Oracle card's route: Druid start, Wasting Casts (refunded later), Wildsurge Incantation, Ancestral Bond. Edit the node ids at the top of `render.py` for another build.

## Run

```
POE2_TREE_JSON=/path/to/PathOfBuilding-PoE2/src/TreeData/0_5/tree.json python3 render.py
```

Writes `route.svg` and `counts.json` (points per phase). Paste the SVG into the card.

Shortest routes are a guide, not gospel: re-run against the newest tree data after each major patch.
