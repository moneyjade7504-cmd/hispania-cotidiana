# SCENE / ENVIRONMENT BIBLE — PV01_victoria_1522

| Environment ID | Location | Int/Ext | Period | First scene | Recurs? |
|---|---|---|---|---|---|
| ENV_SEA_01 | Open Atlantic at dawn, lone battered nao | Ext | Sept 1522 | SC01 | Yes (SC06 flashback variant, sepia) |
| ENV_PORT_01 | Guadalquivir mouth, Sanlúcar de Barrameda | Ext | 6 Sept 1522 | SC02 | Yes (SC03 crop on the ship) |
| ENV_DECK_01 | Main deck of the Victoria, looking to the bow | Ext | 1522 | SC04 | Yes (SC07; soft-focus CU variant SC05, SC09) |
| ENV_SEVILLA_01 | Street to a late-gothic church, Sevilla, dawn | Ext | 8 Sept 1522 | SC15 | Yes (SC16 push to the door) |
| ENV_MAP_01 | World map, Natural Earth, approximate route | Map | — | SC08 | Yes (SC10 zoom to Cabo Verde) |

Props / graphics (code-drawn, `06_PROPS/`): PROP_LOGBOOK_01 (diario de a bordo, julio 1522), GFX_DAYS_01 (a bordo / en tierra), GFX_GLOBE_01 (westward diagram).

## Notes
- ENV_SEVILLA_01 v01 had **fleur-de-lis banners** (French royal arms, wrong for Seville) → v02 has the emblems removed (`10_EDIT/prep_assets.py`). The church is generic late-gothic; it is not modelled on Santa María de la Victoria (Triana), which no longer stands.
- ENV_PORT_01: v02 = ship removed (the ship is now PROP_SHIP_VICTORIA_01); v03 = church tower redrawn as an early-16th-c. gothic-mudéjar square tower (the v01/v02 baroque lantern was anachronistic). Town and castle remain an approximation.
- ENV_SEA_01 v02: baked-in ship removed (sprite sails instead).
- Screen direction: the ship and the procession move left → right (homeward); the map route runs westward.
