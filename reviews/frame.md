# Frame rate, every view with everyone at home: review by `frame`

Counted on my own copy of the live tree (taken 12:14 UTC, stage 3 unless said). T = triangles, D = draw calls. "In the worst view" means the hall's north-west corner, (-3821, 2920) heading 135. My scripts are in `reviews/frame/live/` (`cnt.py` counter, `final2.py` counter with cuts, `variant.py` room layouts, `geo.py` ray-cast truth, `each.py` one cut at a time).

**Short answer.** Without people no view the checker looks at is over; one corner it never looks at is over by a hair (1,007k T, 500 D). With people the hall is over at stages 2 and 3. Everything seen through a doorway fills under 1% of the picture and costs 578k T and 213 D of the hall's 944k and 474. That is where to cut. The recommended set at the end needs no closed curtain and no fewer people. What a player could notice: tableware in the hall can no longer be picked up, and some lamps and chairs are slightly plainer.

---
## 1. Is the counting right?

### Serious
1. **The checker misses the worst place** (`checks/view.py:75-92`: 26 points in the hall, 12 headings). 2,212 points with 24 headings and 3 pitches find **1,007,302 T / 499 D before anybody is added** at (-3821, 2920) heading 135; the checker's own worst is 944k / 474. With its people that is 1.40M / 630. Certain. Fix: 24 headings, and always the four corners of H on both floors.
2. **It counts sleepers as people** (`checks/where.py:23`, `t.p_nap.form`). The eight sleeping stand-ins are still meshes of 180 T and 1 D, but cost 30,000 / 10 each here. 7,972 of the 12,024 times a household member is "seen", it is the stand-in. Awake at once: 7 to 11, never 13 or 14. Certain. Fix: give the stand-in its own number (id 200+i, cost 180 / 1).
3. **People are too cheap for a modded game, above all in draws.** See the table below. Likely; only the game can show.
4. **What the player hangs up or shelves is not counted.** The armoury takes up to 120 pieces (`tools/annex_arms.py:111`), the boards 40 (`src/papyrus/TM_Display.psc:2`). At the checker's own price for a weapon (2,000 / 2) a full armoury is **+240k T and +240 D**. The armoury's worst view is already 594k / 293, so full it is about 830k / 530: over on draws with nobody in it. Certain that it isn't counted; the price is a guess. Fix: count 120 weapons in AR. If over, melt the armoury's own racks further, or draw a wall's weapons only in the bay the player faces.

### Minor
5. **Boxes instead of balls.** The check tests turned boxes against box-shaped openings. The engine tests a ball around each shape against the opening's outline (my memory; the documentation only says that a room's things go by their centre and that a room is drawn when its portal is in view). At the caller's view: boxes 903k / 459 with exact openings, balls per mesh 947k / 488, balls per shape 944k / 474. The checker's 1.42M / 651 has two errors that roughly cancel (openings too generous, places too few). **Balls per shape is the honest test**; I checked it against ray casting from 60 places as built and 150 with the new rooms. It flagged only backs of walls and things behind the unlit window panes, in the views I followed up, plus the pieces named in 8.
6. **Not counted:** a follower, the player's own body and hands in VR, meal things (1.4k to 2.1k T, 2 to 12 D). Effects, mist, sunbeams, embers and vanilla furniture are counted. There are no shadow-casting lights in the plugin, so no second pass for shadows. Nothing is counted twice.
7. **Body-wide shaders** (Linn, Steinvor, Isveig, Drift) make the engine draw each part of that person a second time (memory). Count their D and T double, about +12 to 18 D each.
8. **One thing has no room if the rooms are split as I propose:** `bellpull`. The curtains `d_hk_house_` and `d_hn_house_` have their centre in the passage but hang on the hall's side. Move those origins to the hall side of the wall or they blink out at the edge of the picture. `roseleaves_open` (FG) also lost a few points at a portal's edge: check it.

### People, one by one
What is documented: a CBBE body has 13,554 vertices by its mod page, over 20,000 by a forum post; that is roughly 26k to 40k T for the naked body. Old modders' advice for a whole vanilla-style body is 14k to 22k. I found no published figures for modded heads, hair or outfits. **Everything in the "whole" column is my estimate.** What they wear from this mod is measured from the built meshes.

| who | worn, ours (T / D) | whole, estimate (T / D) |
|---|---|---|
| Eira | 21,312 / 8 | 66k / 21 |
| Azhkarra | 4,848 / 2 | 50k / 15 |
| Maud | 20,940 / 10 | 66k / 23 |
| Gudrun | 27,376 / 7 | 72k / 20 |
| Quintilla | 24,384 / 3 | 69k / 16 |
| Linn | 38,348 / 5 | 83k / 18, shader pass on top |
| Isveig | 4.8k to 7.4k / 3 to 6 | 52k / 16, shader pass on top |
| Steinvor | 2,938 / 3 | 48k / 16, shader pass on top |
| Hem, Tuck | 6,818 / 9 each | 47k / 21 |
| Aslaug, Tove | 5,512 / 8 each | 46k / 20 |
| Berrit, Halla | 2,964 / 5 each | 43k / 17 |
| Drift | 4,328 / 3 | 44k / 15, shader pass on top |
| Cinder | 0 / 0 | 8k / 5 (a vanilla atronach: the only creature) |

So 30,000 / 10 is too much for Cinder and the sleepers, and **half of what a modded person probably costs**. An unmodded person would be 10k to 12k / 10. PC-FINISH should measure one resident with the real body, head and outfit (NifSkope block counts, or RenderDoc) and put that number in `PERSON`. All results below are given for both prices: **guess** = 30,000 / 10, **fair** = the table, with a 60k / 15 follower.

---
## 2. Where it goes, and what each cut saves

Caller's view, by room: hall 366k / 261; garden 98k / 32; bath 72k / 19; kitchen 53k / 8; store by the garden (ST) 52k / 15; library (LQ) 48k / 29; WL 45k / 35; servants 40k / 7; T 37k / 10; TO 32k / 10; FG 31k / 16; armoury 29k / 7; balcony 29k / 13. Ray casting: the hall fills 92 to 95% of the picture, the garden 0.3%, the library up to 0.35%, all others 0 to 0.01%.

Each cut alone, T / D taken off three of the worst views. The room cuts are cumulative (each on top of the one before).

| # | cut | NW corner | (-3677, 2920) 150 | caller's | what one sees |
|---|---|---|---|---|---|
| 1 | passage rooms | -97k / -42 | -18k / -10 | -50k / -26 | nothing |
| 2 | openings as wide as the hole (`rooms.py:16` WIDE 16 to 4) | -51k / -15 | -3k / -10 | -109k / -35 | nothing if 8. is done |
| 3 | tableware and food as our own melted pieces | -34k / -68 | -35k / -68 | -35k / -68 | plates can't be picked up |
| 4 | simplifier, error 0.2 | -73k / 0 | -68k / 0 | -70k / 0 | nothing (3 mm) |
| 5 | triangles nobody can ever see | -71k / 0 | -65k / 0 | -67k / 0 | nothing |
| 6 | 14 light furnishings made plainer | -48k / 0 | -47k / 0 | -48k / 0 | rounder things a little less round |
| 7 | sky panes, flames, "home" pieces, shell patches melted | 0 / -50 | 0 / -50 | 0 / -50 | nothing |
| 8 | what is melted in the other rooms cut into lots of 5,000 | -86k / +35 | -74k / +30 | -102k / +30 | nothing |
| 9 | buttress and hoards lighter | -21k / 0 | -21k / 0 | -21k / 0 | nothing |
| 10 | one fire in the hall instead of three vanilla ones | -2k / -8 | -2k / -8 | -2k / -8 | needs own flames for two |
| 11 | kitchen curtain really closed | -53k / -10 | -94k / -17 | -98k / -22 | kitchen no longer glimpsed |
| 12 | curtain HS, HP, HL or HF closed | -53k / -16, -46k / -38, -47k / -27, -31k / -13 | the same | the same | the same for that room |

**Details to build from**

1. **Passage rooms.** The hall's box (`rooms.py:10`) reaches out to -2104, 600 and 3031 and so takes in every wall passage, which leaves one opening where there are two. Shrink H to its own walls and make a small room of each passage: HF, HW (hall end), HK, HL, HS, HP, HG, GW, HN, HC, Q2 (hall end), and HT, HR, HO above. Two openings in a row cut far more. Also split the single 2,340 by 1,620 opening from balcony to hall (`rooms.py:29`) into the ten real windows and doors: at one place by the balcony rail 727k / 412 becomes 468k / 188, the balcony's own worst view 734k becomes 692k, nothing changes in the hall. A passage GB between garden and bath helps by 1k.
2. **Width.** 16 units each side lets whole rooms in. Keep 4.
3. **Tableware** in the hall is about 70 D: 12 knives, 11 forks, 11 plates, 12 bowls, 6 cups and the goblets, jugs, platters, candlesticks and food, each a loose vanilla item. Cheapest half-measure: melt knives, forks and plates only (34 D).
4. **Simplifier.** `meshoptimizer` 0.2.30a0 is installed in `/opt/tmvenv` and on PyPI, MIT licence, and `meshlib` already uses it. `simplify_with_attributes` keeps the texture seams, normals and hard edges. Its Python wrapper forgets the argument types: set `lib.meshopt_simplifyWithAttributes.argtypes` and `.restype` by hand, or it fails on argument 13. Use `SIMPLIFY_ERROR_ABSOLUTE`, attribute weights divided by the mesh's extent, and `SIMPLIFY_LOCK_BORDER` for shell pieces.

   | what | T | error 0.1 | 0.2 | 0.3 |
   |---|---|---|---|---|
   | melted furniture | 2,898k | -4% | -7.5% | -12% |
   | shell | 243k | -19% | -29% | -32% |
   | own single things | 260k | -10% | -13% | -17% |
   | worst view, all | 1,007k | about -45k | -73k | -96k |

   Weak on furniture, because the boxes are already lean and every hard edge is a seam. Strong on what people wear: error 0.05 leaves 64% (-64k over all sixteen), 0.02 leaves 81%.
5. **Never seen.** `occ.py` finds 9 to 15% of a melted piece that no eye in the room can see (undersides, backs, insides); `dress.in_sight` (`tools/dress.py:76`) takes out only about 1% because it tests facing, not hiding. I reckoned 10%. Risk: the sample must include crouching, sitting, the stairs and the view through every opening.
6. **Dear for what they show** (T each, how many in the hall): `chandelier_` 3.1k x10, `candelabrum` 689 x42 (29k in all), `armlow` 992 x11, `oak_chair` 924 x11, `railgreen` 932 x10, `bookcase` and `bookcase_b` 1.2k to 1.34k x12, `planter` 594 x13, `lantern_` 373 x20. I reckoned each at 55 to 60%. For candelabrum and chandelier that means 3-sided arms and 5-sided stems and dishes, candles with 4 sides; chairs: turned legs with 5 sides. Not worth touching: loosening `fineness` twofold saves 0.4%.
7. **Draw calls that melt with no loss** (hall H is 264 D: vanilla 85, shell 73, melted 67, own things 39): the 15 unlit sky panes to one per region (-14); the lit flames `d_*_s23_lit`, `_s3_lit` to two (-12); `d_he0_home0..5` and `d_he2_home0..5`, one mesh "all six home" beside the single ones (-9 in these views, 12 in all); the 17 `tm_h_*_s123` patches into the shell piece they lie on, one shell per stage (-15). The shell pieces may only be merged where `checks/glow.py` still finds few enough lights; the unlit ones freely.
8. **Lots of 5,000.** Outside the hall a room is one or a few melted meshes, so one table leg in the doorway draws the whole kitchen. 46 pieces become 174 compact ones, split at the median along the axis that keeps them smallest. Costs draws inside those rooms (none there is near 500). At 12,000 it saves nothing, at 3,000 it saves 169k T but costs 52 D.
9. **Buttress**: 6,244 T each, three of them (`tools/house_layout.py:189`), of which 7 triangles are visible from indoors: 2,000 will do. **Hoards**: `hoard4` 8.8k and `hoard3` 7.5k (`tools/place_props.py:253-255`): halve the coins below the surface. Others that are dear in their own rooms: kitchen quarter `kix1` 44k in one mesh, `house_bottlerack` 5.8k x4, `trellis_` 2k x8, `treebloom` 6.3k, `bathpress` 5.3k, `stones_bath` 5k, `snowhill_bath` 5.2k.
11. **Closing curtains.** The seven low doorways have curtains drawn aside that hide a third of the hole; only 2 to 13% of each hole is seen through from the worst places. Really closed, with no portal behind them, they bring the hall to 651k / 345 with only cut 1 done, and 951k / 445 with people at the guess: the strongest single cut there is. The price: no more glimpses into lit rooms, and walking through the cloth the next room appears only as the head passes the plane, a likely dark flash of 10 to 15 units. Only the game can show how bad. I would hold it in reserve.

**Looked at and not recommended.** Gallery as its own rooms: -18k, and it breaks sight lines from the gallery (whole walls went missing in the ray test). A room under the grand stair's landing: -80k in one view, 0 to 6k in two others. The garden in two storeys: 0. Occlusion planes: reports of them are contradictory.

**Fewer people in the hall.** Each one costs 30k / 10 at the guess, 45k to 83k / 15 to 23 at the fair price. Six or more residents are in the hall in 255 of 1,503 moments (meals). In the worst view it is nine people, Cinder and three sleepers. Three people fewer at the worst moment save 90k / 30 (guess) or about 165k / 54 (fair).

What they wear: all sixteen together have about 90 D of our own pieces; on the shared sheet it would be 25 or so.

---
## 3. The recommended set

Build in this order and count after each step. No curtain closes and nobody is sent away. Only step C can be noticed at all (tableware fixed in place, plainer lamps and chairs).

| step | cuts | hall's worst view, no people |
|---|---|---|
| today | | 1,007k / 500 |
| A. rooms and openings | 1, 2, and the origins in finding 8 | 897k / 447 |
| B. meshes that lose nothing visible | 4 (error 0.2), 5, 7 | 770k / 397 |
| C. lighter and melted things | 3, 6, 9, 10 | 685k / 321 |
| D. other rooms in lots of 5,000 | 8 | **611k / 354** |

Counted over 11,088 hall, balcony and doorway views at stage 3:

| after A to D | T | D | views over |
|---|---|---|---|
| no people | 611k | 354 | 0 |
| everybody at home, guess | 889k | 452 | 0 |
| and one follower, guess | **919k** | **462** | **0** |
| everybody and a follower, fair price | 1,172k | 510 | 5.8% |

Every other room at stage 3 (24,264 views, after A to C): worst 518k / 282 without people, 747k / 301 with everybody and a follower at the guess, 996k / 345 at the fair price. None over at either price. Not in this: a full armoury (finding 4).

Stage 2 (11,088 hall, balcony and doorway views, after A to C only): 656k / 302 without people, 965k / 410 with everybody and a follower at the guess, none over. As built, stages 0 and 1 were under in every one of the checker's own views, people included (771k / 352 and 888k / 453); I did not search them more densely.

After A to C, without lots, everybody and a follower come to 994k / 429: under, but with 6k to spare. So D is not optional if anything is added later.

**The one thing that can still break it is the real price of a person.** After A to D the worst view has room for the ten awake people in it and a follower at up to **35k T and 13 D each**, with what they wear included. Measure on the gaming PC before building more. If they cost more than that, in this order:
1. What they wear, from this mod, at error 0.05 and on the shared sheet (already in the "fair" line: about -64k T and -65 D over all sixteen).
2. Three people fewer in the hall at the worst moment: about -165k / -54 at the fair price, which brings 1,172k to about 1,007k.
3. The kitchen's curtain really closed, then HS and HP: about 75k to 160k less before lots, less after. With all seven closed (and no lots) the fair price with a follower gives 1,038k / 366, 0.9% of views over.

Not proved here: the real cost of people, whether the engine culls by balls as I assume, and whether 4 units of margin is enough for both eyes of a headset. If something flickers at the edge of a doorway in the game, raise WIDE to 8 first.

What is estimated rather than built: cut 5 (I took 10% flat), cut 6 (55 to 60% of today's), cut 9. Cuts 1, 2, 4, 7, 8 are computed from the built meshes and the real room test; for 3 I took 90 T per plate or knife.

**Change the checker with it** (`checks/view.py`): balls per shape, 24 headings, the corners, sleepers at 180 / 1, Cinder at 8k / 5, a follower added to every view, 120 weapons in the armoury, shader people twice.

