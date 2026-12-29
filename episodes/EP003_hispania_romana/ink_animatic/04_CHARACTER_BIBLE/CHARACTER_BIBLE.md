# CHARACTER BIBLE — EP003_INK «¿Por qué Roma tardó 200 años en Hispania?»
Style: Historical Ink Animatic V1 (01_MASTER_STYLE). Every figure is code-drawn (vector rig, sketch line that "boils" at 8 poses/s).
All historical people are **artistic reconstructions** (no verified portraits exist for most of them).

## Colour coding (one accent per side)
| Side | Accent | Use |
|---|---|---|
| Rome | Dusty Indigo `#596C87` | tunics, shields, map wash, seals |
| Peoples of Hispania (íberos, celtíberos, lusitanos, cántabros) | Muted Sepia `#9B8064` | cloaks, shields, map wash |
| Carthage | Charcoal `#505050` + Ash | map hatching only |
Base for everything: Ink `#292929`, Stone `#858585`, Ash `#B7B7B7`, Warm Paper `#E9E5DB`, Night `#303B4B`.

## Proportions (all characters)
Head ≈ 1/3.6 of height, oval; eyes = dots with a white catch; brows + mouth carry expression; hands = mitten + thumb; joints at shoulder/elbow, hip/knee (2-bone IK).

| ID | Name | Real / reconstructed | Role in EP003 | Look (locked) | Must not change | Variants |
|---|---|---|---|---|---|---|
| CHAR_LEGIONARY_A_01 | Legionario romano | Recurring extra | Marching, landing, aging montage, sieges | Montefortino helmet (stone grey, crest-knob), indigo tunic to knee, ash mail shirt (hatched), oval scutum indigo with sepia boss, pilum, caligae | helmet shape, indigo tunic, scutum | `age=0` young (no beard) / `age=1` grey stubble / `age=2` white beard; silhouette crowd |
| CHAR_LEGIONARY_B_01 | Legionario (rival faction) | Recurring extra | Civil-war shots (Sertorius, César vs Pompeyo) | Same kit, crest plume black, shield **night blue** | — | — |
| CHAR_CESAR_01 | Julio César | Real (reconstructed) | P0 hook (on horseback, small) | Laurel-less general: red-less indigo paludamentum cloak, short dark hair, clean shaven, grey horse | cloak + horse | — |
| CHAR_SCIPIO_AFR_01 | Publio Cornelio Escipión «Africano» | Real (reconstructed) | P2 | Young, clean shaven, muscled cuirass ash, indigo cloak, crested helmet under arm | — | later |
| CHAR_CELTIBERIAN_A_01 | Guerrero celtíbero | Recurring extra | P0 Segeda, Numancia, guerrilla | Sepia hooded sagum cloak, round caetra shield sepia/ink, falcata, braided hair, beard | sepia sagum | crowd silhouettes |
| CHAR_LUSITANIAN_VIRIATO_01 | Viriato | Real (reconstructed) | P6 | Shepherd cloak sepia, curly hair, beard, crook→spear | — | later |
| CHAR_SENATOR_01 | Senador romano | Recurring extra | Senate, consuls | Toga ash with indigo stripe, bald/short grey hair | — | later |

Model sheet for the test: `04_CHARACTER_BIBLE/model_sheet_v01.png` (rendered by `09_ANIMATION/anim.py sheet`).

## Expressions available in code
neutral · determined · worried · tired · surprised · grim — via brows (lift, inner angle), eyes (open / half / closed), mouth (line, open, frown, grit).
## Poses / actions available in code
stand · march (2-step cycle on threes) · point · shield-up · raise pilum · look back · age morph · silhouette.

## Sources / caveats
Montefortino helmet and oval scutum are standard for Republican legions (3rd–1st c. BC). Celtiberian caetra + falcata/sword and the sagum cloak follow archaeological finds (Numancia, Spanish museum reconstructions). Faces are illustrative only.
