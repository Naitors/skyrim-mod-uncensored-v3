# Isveig: her final look (29 December 2026)

SPOILERS.

**Made.** Frost on the back of each hand (`isv_frost_left`, `isv_frost_right`), hung from the hand bones: fronds from the wrist to the knuckles, a few standing needles on each knuckle. A snow crystal at her collar, seven of them, one for each day (`isv_snow0..6`, `daily`). Her third ice looks the same in three draw calls instead of six.

| | Triangles | Draws |
|---|---|---|
| ice, by stage | 7,448 / 4,752 / 6,604 | 3 |
| two hands | 1,056 | 2 |
| the day's crystal | 516 to 924 | 1 |

**Kept.** Her stages, her own dress wherever the story needs it, the washes of frost on her skin that fade as the castle heals. The Silverleaf dress is offered only from the third stage on (`from` in data/wardrobe.json).

**Frost on the hem** can't hang from a bone: a hem moves with the legs. It is painted on the PC, into the local copy of the dress's own picture, by the height of each spot on the mesh (`hem` in data/wardrobe.json, done by tools/dye.py). Without the tool the hem has only the pale edge of the wash.

**For the PC.** Whether the dress has gloves or long cuffs: then the hand frost lies under them, leave it out with that dress. Whether the crystal lies on skin or cloth at 105.6 units of height.

**Only the headset.** Whether the frost on her hands stays on the skin when she closes them: it is bound to the hand, not to the fingers, and ends at the knuckles.
