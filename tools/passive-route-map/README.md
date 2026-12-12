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

## 1.0 tree (render_10.py)

Path of Building ships the 1.0 tree as `tree.lua`, and its node ids are now display names. `luadata.py` reads the Lua file as plain data (it never runs it). `render_10.py` maps Build Planner ids through the 0.5 `tree.json` by numeric node id, bridges nodes new in 1.0 with the shortest path (drawn dashed), and supports any class start.

```
python3 luadata.py <PoB>/src/TreeData/1_0/tree.lua tree10.json
TREE10=tree10.json TREE05=<PoB>/src/TreeData/0_5/tree.json python3 -c "exec(open('render_10.py').read()); ..."
```

Starts: Huntress 50459, Mercenary 50986, Druid 61525, Witch 54447. `render(..., rs=0.6)` shrinks the allocated node circles for wide, zoomed-out maps. Checked against the planner's "Next node" hints: about 95% of nodes match by name.
