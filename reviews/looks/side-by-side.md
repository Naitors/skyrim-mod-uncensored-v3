# All eight side by side (29 December 2026, about 19:40 to 20:10 UTC)

SPOILERS.

A fresh reviewer who made none of it. Read: the player's order, "How the eight look", the eight sheets, the wardrobe, the eight reviews, `rules.md`, `data/house.json`, the look tools, the three text files. Looked at: every worn piece by itself (`tools/look_piece.py`), all eight head sets at one width (64), then 17 closer pictures. Measured: every piece, the check's own distances pair by pair (`checks/looks.py`), and what stands above the brow, pair by pair. No figure was drawn. Nothing was changed but this file.

**Stopped early, on the coordinator's word. Not looked at:**
- `reviews/looks/outfits-facts.md` and `faces-bodies-howto.md`: headings only, not read through.
- Closer pictures of: Azhkarra's horn caps, Gudrun's visor and chalk, the second tenant (`linn_lodger_left`), six of the seven snow crystals, the right hand's frost. Two pictures were made and not opened (`e_lodl.png`, `e_visor.png`).
- `PC-FINISH.md` and the scripts (`TM_Resident.psc`, `TM_Guard.psc`): not read. Whether "Plainer, please", "Another face" and "Another outfit" do what the rules say is not judged here.
- None of the fixes below was tried. The sheet numbers in findings 1 to 3 were put through the check's own distance formula; nothing else was.

**Short verdict.** Five of the eight are strong and can't be mixed up with anybody: Gudrun, Maud, Linn, Quintilla, Azhkarra. Steinvor is safe by height and stillness. The two weakest are **Eira** and **Isveig**. The automatic check passes, but three of its four distances pass by a hair (color 22 of 18, face 3.04 of 3, body 0.61 of 0.6), and all three hairs involve Eira.

**One slip of mine, to undo.** My first render was started inside `tools/` instead of the project folder. It failed, and left seven files in `tools/build/pieces/` (`24176_eira_needles.nif` and six more). Commit `2627439` swept them in a minute later. They are not part of anything. To remove: `git rm -r tools/build`. I left them, because I may change nothing here.

## Findings, worst first

### 1. Eira, Quintilla and Azhkarra are one cluster: pale or ashen, black hair pinned up, dark dress

- Eira and Quintilla: both very pale, both black hair up, both thin high black brows, both long narrow faces with narrow noses, both slim, both in a dark dress, both with their signature behind the head. Face distance 3.04, the limit is 3. Ages 34 and 32. Heights 1.00 and 1.03.
- Their light is the same sentence twice: left, warm, one candle, at brow height and at cheekbone height.
- Eira and Azhkarra: black and dark ash-grey are 22 apart, and in the dark they are one color. Azhkarra's second outfit (`Maid Clothing Elsa Dress Black`) has no `"dye": true`, so there she is plain black like Eira.
- What still separates them in the dark: the tall comb, the horns and white band, and Eira having nothing above her head at all. That is enough to tell them apart. It is not enough for Eira to stand out.

Fixes:
- `data/looks/Eira.json`, face shape: `eyes_apart` -0.5 to 0.5, `cheekbones` 0.5 to -0.5, `brow_arch` 1 to 0.5, `eyes_large` 0 to -0.5. Her words still hold (long fine oval, thin high brows, heavy lids). The distance to Quintilla becomes 3.77.
- `data/looks/Quintilla.json`, light: `"side": "right"`, `"high": "at her collarbone"`, so that the chain and the stone get it first and the brow stays in shadow. Then no two sheets share a light.
- `data/wardrobe.json`, Azhkarra, second outfit: add `"dye": true`.
- Eira's hair color is not fixed by the order ("black and gold" may be read as her clothes). A very dark brown would separate three black heads into two and one. That is for the player to decide; I would ask him.

### 2. Linn has every mark of youth at once, on the slightest body in the house

Her sheet says "plainly a grown woman", and the numbers pull the other way: eyes at the top of the scale (2), chin -1.5, jaw -1, a short flat nose, and the body at weight 10 with bust -0.4 and hips -0.6, at height 0.98. Large eyes with a small chin and a short nose are what makes any face read young. The player's rule is "clearly adult". From here nobody can see her; by the numbers she is the one to worry about. Maud is second (round face, large eyes, short nose, freckles, dimples, the smallest), but her body is a woman's (weight 70, hips 0.5).

Fixes:
- `data/looks/Linn.json`, face: `chin` -1.5 to -0.5, `eyes_large` 2 to 1.5, `cheekbones` 0 to 1. Keep `eyes_apart` 2 and `mouth_wide` 2: those make her strange without making her young.
- `data/looks/Linn.json`, body: `weight` 10 to 25, `hips` -0.6 to -0.3, `bust` -0.4 to -0.2. She stays the slightest.
- So that Eira doesn't land on her: `data/looks/Eira.json`, body: `weight` 30 to 45, `shoulders` -0.5 to -0.2, `arms` -0.4 to -0.1, `bust` -0.5 to -0.2, `waist` -0.5 to -0.3, `hips` -0.5 to 0, `thighs` -0.5 to -0.2. Still a narrow column.
- `data/looks/Maud.json`, face: `eyes_large` 1 to 0.3 (they are behind linen anyway), `cheekbones` -0.5 to 0.3.
- With all of the body changes in this report the nearest two bodies are 0.79 apart instead of 0.61.
- Her main color hangs on the wash alone (layer 4, "risky"): the robe is dark and may not be dyed. With the wash off she is a dark hooded figure, the third dark one. PC-FINISH should say plainly: if the wash can't be used, she wears the blue fallback robe, not the dark one.

### 3. Isveig has the weakest signature, and the frost on her hands reads as scales

- **The ice.** From the front it is the smallest thing any of them carries above the brow (308 of my picture's dots; Eira 556, the others 1,070 to 3,380). It is on one side only, clear, and thin. Beautiful from the side, with the snowdrop at its root in the last stage, which is a lovely touch. From the front, across a hall, it is not there.
- **The hands** (`isv_frost_left`; the right one not looked at). Twelve lozenges overlapping like roof tiles. That is a patch of scales or a pine cone, not frost; and scales are Linn's mark. The "standing needles on each knuckle" are a few specks that float up to a unit beside the patch at its top corners, touching nothing.
- **The crystal** (`isv_snow0`) is the best small piece in the house: clean, six-armed, 4 cm, a new one each day. It is made of `riverpearl`, Linn's material, and comes out warm beige in candlelight.
- Body: 0.61 from Quintilla's, at the limit.

Fixes:
- `tools/annex_lady_props.py`, `lady_ice3` (and 2): put two more blades on, pointing up and outward (to about x -22, z 20), so that the sweep shows past the head from the front; double the width of the pale rim on every blade.
- `tools/look_isveig.py`, `_hand`: five or six ferns instead of twelve lozenges. Each a thin midrib from the wrist toward a knuckle with side barbs at 60 degrees, which `_crystal`'s arm code already draws. Put the needles on the midribs' ends, not beside the patch.
- `tools/look_isveig.py`, `_crystal`: material `crystal` instead of `riverpearl`.
- `data/looks/Isveig.json`, body: `weight` 40 to 55, `shoulders` 0 to 0.3, `bust` 0.1 to 0.3, `hips` 0.1 to 0.4. Stately, where Quintilla is long and thin.

### 4. Steinvor is the tallest woman, and the third-tallest outline

Top of the head: Steinvor 207 cm, Isveig 199.5, Gudrun 196, Quintilla 194, Azhkarra 192. With what they carry: Quintilla's comb 226, Azhkarra's horns 215, Steinvor's crown 212. Her crown is the lowest and smallest headpiece of the eight (8 units high). Side by side she is plainly the tallest. Alone at the end of a hall, the comb stands higher.

Fixes, either or both:
- `data/house.json` and her sheet: `scale` and `height` 1.10 to 1.12 (crown top 216).
- `tools/look_quintilla.py`, line 20: `top = lambda x: 31. - …` to `27. - …`. The comb then ends at about 221 cm and is still the tallest thing any of them wears.

Since commit `2627439` she stands watch as herself. Then:
- `tools/guard_texts.py` 97, "The braid alone took a winter": true only if her face has a braid round the head. None of her three borrowed faces is known to. Either the line waits for a made face, or it changes.
- `tools/guard_texts.py` 96, "One of several": she now stands among carvings in other armor. Worth one look in the game.
- `tools/guard_texts.py` 48, "That's the moss": the moss was on the carving's shoulder. She has none as herself.
- Her habit is `IdleSalute`, a whole arm. The order says "no body movement, hardly moves when idle". It is also the nearest habit to another's: Azhkarra's `IdleSnapToAttention`. Take the habit off her (`data/house.json`, and let `checks/looks.py` allow one of them to have none).
- `murmerlon` has gold in it (`fgold`, 180 triangles). On PC: does the wash dull it? "No shine."

### 5. From straight ahead, Azhkarra's horns and Linn's fins are the same V

Both: two things from the top of the head, back and outward, tips 13.4 and 14 from the middle, 27.5 and 28 above the head bone. The player asked for "like horns", so this is by order, and from the side they are nothing alike (a thin curve, a broad sail). Colors, the white band, and 8 cm of height separate them too. In the dark, from the front, they are the closest two outlines of the eight. Far enough: just.

Fix: `tools/look_linn.py`, `ray(s, u)`: turn each fan about 25 degrees about its own root, front edge outward, so that from the front one sees about 8 units of skin between the rays instead of a blade on edge. Tips then stand wider than the horns'.

### 6. Two of them can stand in the same blue robe

Linn's own clothes are `ClothesRobesBlue`. Isveig's on request ("robes, folded away since") are `ClothesRobesBlue` too.

Fix: `data/wardrobe.json`, Isveig, second outfit: another robe that isn't blue and isn't the witch's cut. I don't know the game's list well enough to name one with certainty; `ClothesMonkRobesColorGrey` should exist but shares its cut with Maud's.

### 7. Maud and Gudrun: the two warm ones share a hair color in practice

- `tm_maud` averages (123, 85, 47), `tm_hairwheat` (155, 118, 62). In my pictures the curls and the plaits are both golden brown. Both hang in two bunches beside the face. Both sheets ask for the warmest light. Colors of the sheets: 22 apart.
- They are still safe: seven flames against a visor, 0.96 against 1.04, curls to the shoulder against plaits to the waist.
- "Long loose hair" is not there yet: `maud_hair` is seven curls each side, 18 units, ending at the shoulder, nothing at the back. On a borrowed face (short dark hair) they hang from under the linen with dark hair above them.

Fixes:
- `tools/worn_textures.py`, `tm_hairwheat`: paler and less orange, about (185, 160, 105) on average. `tm_maud`: more russet, about (130, 72, 36).
- `tools/look_maud.py`, `maud_hair`: lengthen to z -26 (below the collarbone, onto the chest), still only in front of and beside the ears.

### 8. Quintilla: the two curls hang from nothing, and the chain looks like iron

- `tools/look_quintilla.py` 19: the curls begin at z 4.6, about 1.4 units under the hair's lower edge, beside the ear. Start them at 6.4 (`4.6 - 15.5 * t` to `6.4 - 17.3 * t`).
- The hair's lower edge is a saw of points all round. At the nape that is right. On the brow it is a fringe of teeth. For the PC: look at her hairline from the front.
- `quin_chain` is `steel`, (61, 67, 75): dark iron. The order says silver. A lighter material of its own, about (170, 175, 180), like the new river pearl. The stone is orange in warm light rather than crimson; one look on the PC.
- `weight` 25 with `waist` -0.6 and `belly` -0.6: "never gaunt" is at risk. `weight` 35.
- The corkscrew is there, silver, ring on her right and worm on her left, and it is funny. Good.

### 9. Eira: the knot is not smooth, and nothing of hers carries across a room

- The knot is a ball of about ten flat sides with five pointed locks standing up from its upper edge like a tulip. The review says they begin inside the hair now. In the piece they still stand free by 2 to 3 units. On a head they may lie against it; that is for the PC. "Smooth, not a strand loose" it is not yet. `tools/look_eira.py` 15: twice the sides round the knot, and end the five locks 1.5 units earlier.
- The needles are 37 units from tip to tip and about half a unit thick: a fine gold X from close by, nothing across a hall. Their heads are `fpearl`, which is still the lead-gray picture (72, 79, 89). Heads in gold or garnet, shafts half as thick again.
- Her detail (the thread through the earlobe with its needle) is 2 mm thick. It is the smallest detail of the eight. Good, and only from an arm's length.
- The tools at the hip are well made: brooch, three chains, three spools, hook, scissors.

### 10. Azhkarra's collar and writing (uncertain: may be the picture tool)

In the picture the collar is coarse blocks of gray and the writing is gold flecks of the same size among them: not writing, and not red. The game smooths pictures that this tool doesn't, and the red comes from an effect, so this may be nothing. If it shows in the game: a plain collar (`azh_collar`, one flat color) so that the nine signs each side are the only pattern on it. The seal is excellent: red wax, a gate in flames, two ribbons.

### 11. The nest (uncertain, the same way)

In the picture it is bright orange and looks like a short stack of planks. The code grays it through vertex color (`look_steinvor.py`, last line, to about (52, 46, 39)), which the picture tool seems not to draw. Its shape is a low drum with 34 straws; from two steps it will read as a block. More straws sticking out (every second instead of every fourth) would make it a nest. On PC: is it gray, and does the stone wash cover it or leave it?

### 12. Papers that don't agree

- Linn's habit: `IdleComeThisWay` on her sheet, `IdleLookAround` in `data/house.json`. The check compares heights only.
- Gudrun's light: `"high": "a hand above her eyes"`, and the reason beside it says "it comes low and from the side".
- The light on the sheets: I found no tool and no check that reads it (only the look tools, `checks/looks.py` and `reviews/session/eight.py` open the sheets). "Light for each face" exists as eight paragraphs. Only Linn's is known to match a lamp that stands.
- `reviews/looks/isveig.md` says the hem's frost is under `hem` in `data/wardrobe.json`. There is no such key.
- Numbers in the reviews against the pieces now: `azh_collar` 192 triangles (review 384), `quin_chain` 1,586 (review 1,874).
- `reviews/looks/linn.md`, point 6: the picture tool has been corrected since; point 2 is done (`riverpearl` exists, and her pearls are pearls).
- `tools/faces.py` and `tools/bodies.py`, named in every sheet, are not in this worktree.

## The eight questions

**1. Could two be mixed up?**

| By | Closest pair | Far enough in the dark, across a hall? |
|---|---|---|
| Outline, front | Azhkarra and Linn (the V) | Just. See 5 |
| Outline, side | Azhkarra and Quintilla (check: 55% shared shadow) | Yes: horns lean back and are thin, the comb is a fan |
| Main color | Eira and Azhkarra (22); then Maud and Gudrun (22) | No for the first by color alone; yes by outline |
| Face | Eira and Quintilla (3.04) | Not by face. By comb, yes |
| Hair | Eira, Azhkarra, Quintilla: all black, all up | By shape yes (low knot, flat, piled high); by color no |
| Signature | Quintilla's comb, Linn's fins, Isveig's ice: three fans of rays | Yes: upright behind, two upward, one sideways |
| Stance | Azhkarra (hands behind back) and Steinvor (still) | Yes, by 12 cm |
| Habit | Azhkarra (snaps to attention) and Steinvor (salutes) | No. See 4 |
| Height | Azhkarra 1.02 and Quintilla 1.03, 1.9 cm | No, and it doesn't need to: nothing rests on it |
| Body | Eira and Linn, Quintilla and Isveig, both 0.61 | At the limit. See 2 and 3 |

**2. Beautiful, healthy, expressive, adult; one face eight times?** On paper, no: the eight sheets differ in every one of nose, jaw, mouth, brow and age (28, 30, 32, 34, 37, 39, 41, 44; the smith the oldest, as ordered). Best sheets: Gudrun (a nose set by herself, a singed brow, laughter lines), Quintilla (one brow higher, a mark that moves), Azhkarra (the cut through the brow). Least character: Eira ("without a mark on it", and she looks down). Youth: see 2. Maud's eyes, the most expressive thing a face has, are behind linen; that is her story, and her mouth has to do the work. None of this can be seen from here: the faces don't exist yet.

**3. One detail nobody asked for?** All eight have one, and all eight are good ideas.

| | Detail | Visible? | Good? |
|---|---|---|---|
| Eira | thread through the earlobe, needle still on | at arm's length only | yes, the quietest |
| Azhkarra | brass caps on the horn tips | yes, two warm points (seen at width 64 only) | yes, and funny |
| Maud | a moth asleep in the wreath | close by, over her left ear; reads as a leaf with two eyes | yes |
| Gudrun | chalk behind the right ear | yes, white on blonde, from several steps | the best of the eight |
| Quintilla | the last pin is a corkscrew | from two steps | yes |
| Linn | a tenant in one of two shells | 2 to 4 cm; found, not seen | yes, the most charming |
| Isveig | a new snow crystal each day | yes, 4 cm at the collar | yes; wrong material |
| Steinvor | last year's nest | from behind only | yes; the shape needs work |

**4. Each paragraph, word for word.** What is missing or different:
- *Eira:* nothing missing. "Smooth" knot: see 9.
- *Maid:* second outfit not toned (see 1). "Elsa Dress Black" is a guess, as the wardrobe says. Her third face (`true`) can wear neither outfit (`faces: [0, 1]`); PC-FINISH should say what "Another outfit" does on that face.
- *Witch:* "long loose hair" is shoulder length at the sides (see 7). Item names unknown.
- *Smith:* nothing missing.
- *Vampire:* "silver" chain is iron gray; "never gaunt" at weight 25; curls float (see 8). Item names unknown.
- *Water lady:* all there. Item names unknown. Aqua rests on the wash (see 2).
- *Lady:* "clear ice at her head" is there and too slight (see 3). Frost on the hem exists only as a plan for the PC. Item names unknown.
- *Sentinel:* its own boots are in the outfit by default; the order reads the other way round (carved Nordic unless its own are heavy and flat). "Clearly the tallest": see 4. "No body movement": the salute. Watch as herself: done in `2627439`, not reviewed by me.
- *Faces, bodies:* the tools are not here (see 12). Not judged.

**5. Are the pieces well made?**

| | Triangles, draws at most | Judgment |
|---|---|---|
| Eira | 10,402, 6 | tools fine; knot coarse; needles thin; heads lead-gray |
| Azhkarra | 4,560, 6 | horns and caps good; horn roots are cut flat under the band and go 2.5 into the skull (3%); seal excellent; collar see 10 |
| Maud | 10,758, 6 | wreath, drips, bow and tails good; curls short |
| Gudrun | 11,968, 6 | the best set: visor, cloth, knot, plaits, chalk. Nothing wrong at width 64 |
| Quintilla | 11,278, 6 | comb fine and thin; hair goes 3.1 into the skull on purpose; curls float; chain dark |
| Linn | 11,900, 6 | fins and net beautiful; pearls are pearls now; strands good; tenant good |
| Isveig | 9,428, 6 | ice good from the side; hands poor; crystal excellent |
| Steinvor | 4,450, 4 | crown solid and right; nest see 11 |

Nothing floats except: Isveig's knuckle needles, Quintilla's two curls, and (as far as a piece alone can say) Eira's ear thread and Gudrun's chalk, which are meant to touch an ear nobody has measured.

**6. Light.** Different enough in kind: one candle (Eira), an even wall lamp (Azhkarra), her own flames (Maud), the forge (Gudrun), one candle (Quintilla), a low pale lantern (Linn), a cool window with one candle (Isveig), a raking lamp (Steinvor). Right for each face, as reasoned on the sheets, with two faults: Eira and Quintilla share theirs, and five of eight come from the left. And none of it is built or checked, as far as I found (see 12).

**7. Words in the game against a look.**

| Where | Line | Problem |
|---|---|---|
| `guard_texts.py` 97 | "The braid alone took a winter." | needs a braid on her own head now |
| `guard_texts.py` 48 | "That's the moss." | no moss on her as herself |
| `guard_texts.py` 96 | "One of several." | she no longer looks like the several |
| `house_texts.py` 185 | "…put out my work candle with her sleeve" | the dark robe's sleeves are unknown |
| `house_texts.py` 156, 490 | "She unties the apron", "Is that a new apron?" | under or over a steel breastplate? Unknown until the dress is seen |
| `house_texts.py` 23 | "The long sleeves?" | the black gown must have long sleeves; likely, not confirmed |
| `house_texts.py` 331 | "a second pair of gloves" | the maroon dress may leave her hands bare |
| `house_texts.py` 499 | "This gown was sewn for a coronation." | now said of a leather dress |

Agreeing, and worth keeping: "Crown's one merlon short", "frost has drawn back to her hands and her hem", "Wet. Barefoot.", "I have some in my hair", "Horns included. This is regulation."

**8. The two weakest.**
- **Eira.** She is nearest to somebody in face, in color and in body at once, her light is another's, and her signature is the thinnest thing in the house. What would make her stand out: the face numbers in 1; more gold where it is seen from the front (gold or garnet heads on thicker needles, and the gold net over the knot catching the candle); a truly smooth knot; a body of her own (see 2); and a light of her own once Quintilla's has moved.
- **Isveig.** Her signature is hardly there from the front, her hand frost is the one poor piece, and until the last stage she wears somebody else's dress. What would make her stand out: an ice that shows past her head from the front; ferns on her hands; a crystal that is ice; a statelier body. Her color and height already do half the work, so she needs less than Eira.

## All eight

| | Outline in the dark | Color | Head, top in cm | Age | Height | Stance, habit | Strongest thing | Weakest thing |
|---|---|---|---|---|---|---|---|---|
| Eira | narrow, nothing above the head | black | 201 | 34 | 1.00 | studies, examines | the tools at her hip | everything is fine and thin |
| Azhkarra | square, two horns, white band | dark ash | 215 | 37 | 1.02 | hands behind back, snaps to attention | horns, seal | second dress is black |
| Maud | small, bell, seven lights | honey, russet | 197 | 28 | 0.96 | warms hands, hand on chin | the flames | hair short; reads young |
| Gudrun | broad, two ropes of hair, a second brow | ember | 200 | 44 | 1.04 | arms crossed, wipes brow | all of it | hair color near Maud's |
| Quintilla | long, a tall fan | maroon | 226 | 32 | 1.03 | drinks, slow clap | comb, corkscrew | curls float, chain dark |
| Linn | slight, two sails | aqua by wash | 207 | 30 | 0.98 | looks far, looks around | fins, net, tenant | reads young; color at risk |
| Isveig | tall, pale, long hair | silver, violet | 206 | 39 | 1.06 | prays, welcomes | the crystal | ice from the front; hands |
| Steinvor | tallest, square, still | stone | 212 | 41 | 1.10 | still, salutes | height, stillness | lowest headpiece; the salute |

## Only on his PC or in the headset

- Every face. None exists yet: the borrowed ones are the game's own (several are bandits and may bring dirt or paint), the made ones wait for his presets. Whether each is beautiful, adult, and not one face eight times can only be seen there. Linn and Maud first.
- Every outfit from another mod: seven of them have no item names yet, none is measured, and whether anybody is fully clothed in each, standing, walking and sitting, is unknown. The damaged battle dress first.
- Whether the washes work at all (stone, frost, aqua), what they do to gold, glass, pearls and the nest, and whether Linn is aqua or gray.
- Horns, fins, comb, needles and crown against real hair, a real hood and real doorways. Hair of the made faces against our knots, piles and plaits (two knots, four plaits).
- Whether the ear thread, the chalk, the seal, the chain, the crystal and the tools at the hip lie on her or beside her.
- Whether Linn's strands, hung from her back, part from the net when she turns her head.
- Whether the writing reads as writing, and is dark in her four moments.
- Whether 1.10 reads as the tallest beside 1.06, and beside a comb.
- Whether curls, plaits and strands that don't swing look right from an arm's length.
- `IdlePray`, `IdleDrink` and `IdleOffsetArmsCrossedStart` held as a stance: how each looks for minutes on end.
- Light: all eight, in the rooms as built.

## Pictures

In `/tmp/claude-0/s/307969720112/scratchpad/judge/`: `w_*.png` (the eight head sets at width 64), `c_*.png`, `d_*.png`, `e_*.png` (closer), `pairs.py` and `tops.py` (the distances). Pieces only.


# What was done about it (the same evening)

| Finding | Done |
|---|---|
| 1 | Eira's face and Quintilla's light changed as proposed (nearest two faces 3.6 now, bodies .8); Azhkarra's second dress is toned too. Eira's hair stays black: his order says black and gold, and by outline she is alone |
| 2 | Linn's face and body, Maud's face, Eira's body as proposed. The robe if the wash fails: on the PC list |
| 3 | Two more blades up and outward, rims nearly twice as wide, ferns with barbs instead of lozenges, needles on their ends, the crystal is crystal, a statelier body |
| 4 | Steinvor 1.12, the comb 2.8 units lower, three lines changed (braid, one of several, moss). She fidgets no more; the salute stays, by the player's word: once a day for a greeting and once for a report (`Salute()` in TM_Guard) |
| 5 | The fins are turned outward by 25 degrees |
| 6 | Isveig's robes on request are gray |
| 7 | Gudrun's hair paler, Maud's redder and half as long again |
| 8 | The curls begin inside the hair; the chain and the corkscrew are silver, a picture of their own; weight 35 |
| 9 | The knot has twice the sides, its locks lie closer, gold thread is wound through it instead of the net over it, the needles are half as thick again with garnet heads |
| 10, 11 | The nest has twice as many straws standing out. The collar and the gray of the nest: on the PC list |
| 12 | Linn's habit and Gudrun's light agree now; the light of all eight is checked against the lamps (`lit()` in `checks/looks.py`); the hem is point 4 of `after-the-merges.md` |
| Lines | the apron, the gloves, the gown: words that are true in every dress |
