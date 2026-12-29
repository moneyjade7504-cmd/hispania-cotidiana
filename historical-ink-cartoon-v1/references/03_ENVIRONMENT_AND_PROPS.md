# 03 — Scene World, Historical Locations and Props

## Modular stage types
| Kit | Layers and use |
|---|---|
| parchment_stage | paper base, optional ink wash, floor shadow; narrator/exposition |
| medieval_street | sky, distant roofs, buildings, street, foreground signs/carts |
| medieval_court | wall/arches, windows, throne/platform, furniture, actors, banners |
| church_interior | arches, pillars, altar/lectern, candles, foreground architecture |
| domestic_interior | plaster/wood wall, hearth, table, pottery, textiles, actors |
| marketplace | stalls, baskets, goods, crowd rows, foreground items |
| countryside | sky, hills, fields, paths, trees, figures |
| archive_desk | paper stack, quill, inkpot, seals, ledger, hands/objects |
| map_stage | period base map, water, borders, labels, overlays, routes |
| battle_aftermath | terrain, silhouettes, standards, abandoned equipment, smoke if justified |
These are illustrative kits, not one-size-fits-all medieval Europe. Adapt region, century, climate, social class and material culture. No modern signage, electricity, printed objects, weapons or clothing unless historically appropriate.

## Layer depths
z0 paper/background, z10 distant landscape, z20 architecture, z30 furniture/far props, z40 far actor, z50 main actors, z60 near props, z70 foreground occluders, z80 graphics, z90 editorial text, z100 subtitles. Assign stable unique IDs and explicit z per scene. Parallax relative to camera: distant 0.15–0.3, mid 0.4–0.7, actor plane 1.0, foreground 1.1–1.25; tune to avoid visible gaps. Extend artwork outside frame by 8–15% for intended pan/zoom. Maintain ground line and perspective.

## Environment deliverables
Wide establishing plate 16:9 + optional wider overscan; clean plate without people or text; separated foreground/midground/background for parallax; alternate time-of-day only if story needs. Props separately transparent PNG. Maintain visual scale: door height vs character, table height vs hands, chair and foot placement. Avoid floating furniture.

## Prop categories
Political: crowns, seals, decrees, coins, heraldic banners (historically checked).
Daily life: vessels, tools, bread, clothing, carts, beds, candles, keys.
Architecture: doors, stairs, arches, tiles, columns, windows.
Religion: period-appropriate vestments, books, church furnishings; contextual and respectful.
Military: period-appropriate shields, standards, armor; non-graphic educational depiction.
Graphic: scroll, frame, pointer, question mark, stamp, arrow, date tag, chart panels.
Each prop manifest records historical date/region, dimensions, anchor, front/side view, optional held state, source status and reuse rules.

## Object interactions
Grip anchors: hand and prop contact point coincide for all frames. Feet use ground contact; sitting uses seat anchor; door rotates around hinge; scroll unfolds from roll anchor; coins fall to surface with small settle. Build occlusion and depth order changes for passes behind doors/tables. Never use arbitrary animation unrelated to the object.
