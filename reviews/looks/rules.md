**Layers, as before.** Each is safe without the one above it.
1. *Certain:* a borrowed face of the game's own, her own clothes out of the game, and her signature piece with her small detail in it. This alone gives each her outline, and it needs no other mod.
2. *On top:* her other handmade pieces, and the clothes from other people's mods, linked by name and number, never copied.
3. *Made on his PC, never uploaded:* up to three faces of her own out of the presets he has, painted with the marks on her sheet, and a body of her own through OBody NG.
4. *Risky:* washes over the whole of her, skin drawn through RaceMenu.

"Plainer, please" takes off what is above the first layer and is ours. "Another face, please" goes round the faces that are there: the made ones first, then the borrowed three. "Another outfit, please" goes round at most three choices, her own always among them. All of it is remembered in the save.

**Faces made on his PC.** `TM_Resident.Faces` holds six of each: three with a borrowed face and three that wait. Until his PC has made them, the three that wait look like the first three and are never used (`TM_Made<Name>` is an empty list, and the script counts it). The small local plugin fills that list. If it goes away again, whoever had such a face gets a borrowed one back the moment the game is loaded. One name, one resident: a preset called the same under two races is taken to be the same woman and goes to one of them only. A face is never used when one of its files is missing.

**Clothes that wait.** An outfit may say from which stage of the castle on it exists (`from` in the wardrobe). Isveig's silver leaves come with the last stage; until then the wedding dress nobody came back for belongs to her story. The two lines about that dress are never said in another (`of_dress` in `data/house.json`).

**Things that are not always there.** `glows`: lit only while she is at work, dark in every moment between the two of them. `daily`: a list, one a day, changed at Dawn. Both go with "Plainer, please".

**What it may cost.** All that one of them can have on of ours at once: 12,000 triangles and six draw calls at the most.

**Pictures.** Pieces by themselves (`tools/look_piece.py`), never a figure, not even a wooden one. The wooden figures that were used to compare the first six are gone. Whether something fits is measured.
