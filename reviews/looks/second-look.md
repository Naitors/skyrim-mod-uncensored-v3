SPOILERS.

# A second look: the pieces nobody had seen, and the ones changed since (29 December 2026)

A fresh reviewer who made none of it. Looked at: every piece on the list by itself, with `tools/look_piece.py` and with a closer camera. Read: `side-by-side.md`, `rules.md`, the eight sheets, `data/house.json`, `data/wardrobe.json`, the eight look tools, `TM_Resident.psc` and `TM_Guard.psc` whole, and what they call.

**23 findings, 11 of them matter (marked M).** Nothing in the project was changed. "Tried" means: the fix was put on a copy in memory, drawn and measured, and the line given here is the one that worked. "Not tried" means exactly that.

**Why finding 1 and 3 were never seen.** The picture tool draws both sides of every face. The game doesn't: everything lit is written with `Shader Flags 2 = 32801` (`tools/meshlib.py` 383), which lacks the two-sided bit (16). Light and frost (the effect materials, line 375, flags 48) have it. I redrew all 41 worn pieces with the faces that look away left out. Only the pieces in findings 1, 3 and 7 are the wrong way round. All others are clean. The built files in `build/meshes/tallowmound` have the same flags. Worth keeping as a check: for each lit part, the share of its outline where a face looking away lies in front. Good pieces have 0 to 3 percent; the insides of bands and cloths (`gud_visor`, `maud_wreath`) have more and are covered by the head.

## Findings, worst first

### 1. (M) `azh_seal` and `azh_collar`: inside out. In the game the wax seal is not there

- **What one sees:** no red wax. The gate in flames and the two ribbons hang in the air with a thin red line round them, and the front of the black collar is missing, so the signs float before her neck. One sees the far inside of the collar instead. This is her signature piece at arm's length.
- **Where:** `tools/look_azhkarra.py` 29 (the wax) and 38 (the band). Both rings run the wrong way round. Share of the outline looking away: wax 56 percent on average, 92 from above; collar 56, 100 from the side.
- **Fix, tried:** line 29 `for i in range(25)` to `for i in range(24, -1, -1)`. Line 38 `for a in A]` to `for a in A[::-1]]`. Both are whole then, and the seal is excellent.

### 2. (M) `maud_hair`: the longer curls run through her shoulders and chest

- **What one sees:** the curls go into her at the collarbone and don't come out. 187 of the 342 corners below the neck lie inside the measured body, up to 3.6 units (5 cm) deep, before she has anything on.
- **Where:** `tools/look_maud.py` 65. They were made half as long again, and kept the old forward swing.
- **Fix, tried:** `y + (2.6 - .25 * y) * t ** 1.4 +` to `y + np.clip(12. - 1.1 * abs(x - 5.1) - y, 3., 10.) * t ** 1.05 +`. No corner is inside then, and the nearest is 1.7 units off the skin, which leaves room for a robe.

### 3. (M) `linn_net`, `linn_strands`: both shells and every hanging drop are inside out

- **What one sees:** the shells look like dented foil: one looks through the near wall at the far one. The drops lose their shine on the wrong side. 27 percent of the pearl in the net looks away, 44 in the strands.
- **Where:** `tools/look_linn.py` 19 (`tear`), 77 and 79 (`shell`).
- **Fix, tried:** line 19: turn the list of points round, `[(0, -h), (r * .84, -h * .88), (r * .92, -h * .66), (r * .30, -h * .30), (0, 0)]`. Line 77: `G` to `G[:, ::-1]` and `np.linspace(0, 1, 8)` to `np.linspace(1, 0, 8)`. The lip (`L`, built just before line 79): `for x in b]` to `for x in b[::-1]]`. All three are at 0 to 1 percent then, and both lodgers sit in real shells.

### 4. (M) The sentinel on watch: nobody looks after a statue's clothes, and there is a way to nothing at all

- **The path to nothing on.** It needs a borrowed outfit measured on his PC, so it can't happen today. He doesn't know her yet (`Here` is False).
  1. `TM_Guard.Stand(True)` > `Hold(i)` > `Her.Ready()` > `TM_Resident.Clothe()`. This doesn't ask for `Here`, so `Closet.Choose(7, Face, -1)` puts the borrowed dress on. What of her own it covers stays in her pocket.
  2. He saves, takes that mod out, and loads.
  3. `TM_Home.Wake` > `TM_Folk.Wake` > `TM_Resident.Wake`: line 146 `If Here && Me` is False. No `Ready`, no `Clothe`.
  4. `Entered(True)` > `Tell(1)` > `TM_Guard.Enter` > `Stand(True)`: `Held == want` already, so no `Hold`. `Again()` only repeats the pose.
  5. `OnLoad` (420), `Straighten` (407) and `Decent` (414) all ask for `Here` and `!Hidden_`. None of them runs.
  6. She stands there with nothing on, unless the game dresses her again by itself. I can't tell that from here, so I wouldn't rely on it.
- **After she has come** a load is safe: line 147 `Ready()` dresses her. But while she is on watch `Hidden_` is True, so if the game puts her back into her first outfit, or something takes the dress, it stays that way until the next change.
- **Second hole, same place:** `Clothe` line 329 asks `GetWornForm(4)` without asking `Is3DLoaded()`. `TM_Servant.Clothe` 103 does ask, and says why. Somebody just enabled may be put back into her own clothes for no reason. `OnLoad` repairs that for the others, not for a statue.
- **Fix, not tried:** in `TM_Guard.Settle`, inside the block at 184, before `ClearLookAt` (188): `Her.Clothe()`. `Again()` sets `Still` to 1 at every entry and every load, so it always comes by there. For what happens later on watch: `TM_Resident` 414, `Here && Me && !Hidden_` to `Me && (Here && !Hidden_ || Watching())`. `TM_Folk` 585 asks everybody, also those who haven't come, but only while he is in the wing (582); see the next point. And 329: `If Me.Is3DLoaded() && !Me.GetWornForm(4)`.
- **Everybody else:** I found no way to nothing on. New goes on before old comes off, all is asked for twice, her own is never taken from her, and `Decent` looks every two seconds while he is in the wing. Elsewhere in the castle nobody looks between two loads of a room: `TM_Folk` 589 skips it. **Fix, not tried:** move the loop at 583 to 587 out of the `If H.InWing()`; it costs one question to each of the eight every five seconds.

### 5. (M) Asked in front of the statue, the menu changes somebody else

- **What happens:** he stands before the sentinel on watch and says "Plainer", "Another face" or "Another outfit". Another woman changes, perhaps three rooms away, and he is told nothing.
- **The path:** `TM_Home.Bug` 1360 > `TM_Folk.Nearest` 447 counts only `About()`, which asks for `!Hidden_` (`TM_Resident` 480). On watch `Hidden_` is True. There is no limit to the distance (444: 99999). The menu says "Whoever is nearest is the one meant", and `TM_Guard`'s header says she can be "asked for plainer".
- **Fix, not tried:** in `Nearest`: `If People[i].About() || (People[i].Here && People[i].Watching())`, for the first three buttons only. `NextOutfit` 430: `Hidden_` to `(Hidden_ && !Watching())`. After "Plainer", if she is on watch: `Folk.Guard.Stand(True, True)`, so that the carving takes her place at once. `Turn` handles the watch already (1193 to 1210). And beyond about 700 units: "Nobody is near enough."

### 6. (M) `isv_frost_left`, `isv_frost_right`: fish bones, not frost

- **What one sees:** four straight stalks with evenly spaced thorns, one to each finger, cut off square at the wrist. On the back of a hand it reads as the bones of a skeleton glove. Both hands have the same plan. The needles on the knuckles are specks.
- **Where:** `tools/look_isveig.py` 13 to 25.
- **Fix, not tried** (about 460 triangles are free at her last stage): three ribs that don't aim at fingers. Start them at different heights, z .1 to 2.5. Taper the root too: width .03 at the wrist, .15 at a third, 0 at the tip. Bow of .25 to .8. Turn each barb by up to 12 degrees and vary its length .5 to 1.2. Leave the needles out and spend them on small barbs on the barbs. Give the second hand another plan, not only another seed.
- For the PC: frost is an unlit material. Look whether it glows in a dark room.

### 7. (M) `isv_snow0` to `isv_snow6`: beautiful shapes, the color of lead, and the plates are inside out

- **What one sees:** dark pewter. The picture used averages (65, 71, 80), is darker than what was there before, and gets no reflection. The six-sided plates look away (up to 49 percent in `isv_snow1`), so one looks into a dish and sees the arm lying in it. They are also thinner in the middle, where the text says thicker.
- **Where:** `tools/look_isveig.py` 32 to 45.
- **Fix, tried on 1 and 4:** material `'crystal'` to `'fstarch'` in all four places, with `sc=400.` in the rod and the sheet. In `plate`: `k * TAU / 6` to `- k * TAU / 6` in both places in `R`, and `F * thick * .5` to `F * thick * 1.1` in both caps. White, crisp, still one draw. A tint isn't possible (finding 12).
- `isv_snow3` only: the outermost pair of branches, `(1.16, .16)`, runs into the end plates. Take it out.

### 8. (M) Worn gold looks like cork: Eira's needles and thread, Azhkarra's caps

- **What one sees:** brown and grainy, like sandstone. The picture averages (86, 69, 43), and its surface is about four times as rough as the silver's. From the front across a room Eira shows a thin brown X: the knot is hidden behind her head. The player wants fine gold that stands out.
- **Careful:** in the game gold also mirrors the room (.85), which the picture tool leaves out. It will be brighter than what I saw. The dark ground and the grain stay.
- **Fix, not tried:** a picture of its own for worn gold, made like `tm_fsilver` in `tools/worn_textures.py` 26: about 8c6420 to d8b060, average near (176, 134, 66), `nk` 1.5. Then look at it on his PC before anything else is done to her.

### 9. (M) `gud_plaits`: they begin in the air under the head cloth

- **What one sees:** a blunt open end at z 3.6, while the cloth above ends at 4.9: 2 cm of nothing. Hair pokes through the cloth wraps in large patches at both ends of each plait.
- **Where:** `tools/look_gudrun.py` 35 to 40.
- **Fix, tried:** the first two points `(s * 6.4, -2.8, 3), (s * 7.6, -2.2, -2.6)` to `(s * 5.9, -2.6, 6.4), (s * 7.4, -2.4, -1.5)`. Pinch the plait under the wraps: after `f = along(…)` multiply by `(1 - .30 * exp(-((i - 5) / 3)²) - .30 * exp(-((i - 69) / 3)²))`, and in the wraps use `f[j] / .70`. They come out from under the cloth then and are bound tight. Nearest corner 1.1 off the skin.

### 10. (M) `azh_horns`: the caps and the roots

- **What one sees:** (a) the black end of the horn pokes through the waist of each cap. (b) The cap's outline, a long shaft with a ridge and a round head, reads as something it shouldn't. (c) The roots are open pipes: wider than the horn, with a hard step, hanging out below the band, and they cut the white band to a point at each horn.
- **Where:** `tools/look_azhkarra.py` 18 to 20.
- **Fix, tried:** the horn one ring shorter, `[:-7]` to `[:-8]` in both places. The cap: `[(.36, 0), (.60, .10), (.56, .30), (.42, .42), (.40, .8), (.24, 1.25), (.16, 1.45), (.34, 1.65), (.42, 1.95), (.34, 2.25), (.16, 2.42), (.01, 2.46)]`, a small bed knob. The root: `((.12, 2.05), (.6, 2.05), (1.4, 1.95), (2.4, 1.6))`. The band is whole then, and only a sliver of root shows under it from the side.

### 11. (M) `azh_script`: gold flecks, not writing

- **What one sees:** each stroke is bright in the middle and fades to nothing at both ends, so no sign holds together. The collar's weave is so coarse that it looks like pixels.
- **Where:** `tools/look_azhkarra.py` 43 to 49, and 38 for the weave.
- **Fix, tried:** let the picture run across the stroke, not along it: with `vm = (v0 + v1) / 2; dv = (v1 - v0) * .06`, `uv=((u0 + .03, vm + dv), (u1 - .03, vm + dv), (u1 - .03, vm - dv), (u0 + .03, vm - dv))`. The collar: `sc=9.` in its `sheet`. It is a real script then, and a fine cloth.
- In the game the signs are dull red (`tint`), which the picture tool doesn't show.

### 12. Color through vertex colors doesn't exist: `murnest`, `lady_ice3`

- A mesh here keeps one brightness for each corner, and the file gets that number three times (`meshlib.py`, `_weld` and `_shape`). Three numbers, as in `C * (.42, .54, .82)`, don't make gray: they darken the first, second and third corner of each triangle differently. In the file red, green and blue are the same in all 2,599 corners of the nest.
- **What one sees:** the nest is as brown in the game as in the picture, not "gone gray", with faint patches. The snowdrop's stem isn't green but gray, with patches. The warning that such gray looks brown only in the tool is a mistake.
- **Where:** `tools/look_steinvor.py` 19, `tools/annex_lady_props.py` 188.
- **Fix:** one number each. Nest `C * .6` (tried: smooth, and still straw). Stem .21, rime .65, edges .49 (not tried). A gray nest or a green stem needs a strip of its own in a picture.

### 13. `eira_needles`: two stubs and a hairpin

- The outer two of the five locks begin in the air, about 3 units outside the skull, and stand beside the knot like two small ears. **Fix, tried:** `tools/look_eira.py` 22 `for k in range(5)` to `for k in range(1, 4)`. The knot is clean then.
- The loose thread stands behind the knot as a narrow V, about 2 units off it. **Fix, not tried:** line 31, `K + [0, -5.4, -4.6]` to about `K + [0, -4.6, 2.2]`, and the side points `(±2.5, -2.2, -7.6)` to `(±5, -1.6, -6)`.

### 14. `maud_hair` reads as roots or driftwood

- Seven thick, even, orange-brown strands on each side. From the front they make two narrow bunches. "Redder" was hardly done: the average went from (123, 85, 47) to (124, 85, 49).
- **Fix, not tried:** about ten strands of half the width (r .5 to .65), 5 sides, 15 rings, a wider curl. Colors 5e2c16 to b0703c. Do it together with finding 2.

### 15. The red stones of `quin_comb` and `quin_chain` look like glazed dates

- They use the picture of the wax seal: lumpy, orange-brown, nine sides. **Fix, not tried:** a smooth deep crimson of its own, about (96, 10, 16), without bumps, and 12 sides for the stone at her neck.

### 16. `quin_comb`: the scrolls hang on the wrong line

- The outermost ones lie on or outside the outer rib and end in the air. The two curls at her neck wave the same way instead of mirroring each other. **Fix, tried:** `tools/look_quintilla.py` 28 `mx * .69` to `mx * (.59 + .12 * t)`; line 19, put `s *` before `(.25 + .75 * t) * np.cos(t * 15)`.

### 17. `gud_visor`: the chalk looks like a bundle of sticks

- The cloth's weave is stretched along it. **Fix, tried:** `tools/look_gudrun.py` 27, add `around=.004` to the rod. It is chalk then. The iron rim looks a little like bark; I would leave it.

### 18. `linn_net`: the last drops look afloat

- The whiskers are .02 thick at the end and vanish at two steps. **Fix, not tried:** `tools/look_linn.py` 69, last radius `.02` to `.06`. There is also a small blue knob at the front of each fin's root.

### 19. "Another outfit" with a face that can't wear any

- For the maid's third face `Closet.After` finds nothing and returns 0, `NextOutfit` 434 returns False, and he reads "There is nothing else in her wardrobe. The log says what was looked for." The log then says that every piece is there. **Fix:** say "Not with this face." when an outfit is whole and only `Fits` says no.
- The rest is right: she goes back to her own clothes, `Asked` is kept, and the dress returns with a face that can wear it.

### 20. An outfit counts as fitting all three made faces until somebody says otherwise

- `tools/house_spec.py` 123, `w.get('made', range(3))`. If a dress has no shape for such a face's kind, the game counts it as worn and draws nothing. `GetWornForm(4)` is satisfied, so no safety net catches it, and she would look undressed. I did not check whether the measuring on the PC covers the made faces.
- **Fix:** `w.get('made', ())`, and let the measuring write it in.

### 21. A change of face can bring her up in the middle of a raid

- `Turn` 1204 asks only `!Hidden_`, and `Bell` sets `Hidden_` to False (684). A save made in a raid, loaded without the plugin of her made face: `Wake` 149 > `Turn(0)` > `EnableNoWait`. The same with `Dawn` > `BestFace` > `Turn(3)`. `Entered` > `Bell` sends her off again a moment later. **Fix:** `If !Hidden_ && H.Night.Phase == 0`.
- Asked for during a raid, all three requests do nothing at all: everybody is away, so `Nearest` returns None. Safe, and silent.

### 22. The struck-out clause overrules his choice of face

- `TM_Folk.Seeming` 206: written back in, face 2 always goes to `First()`, also when he had picked another before. And `Turn` 1190 returns when she isn't here yet, so a clause struck before she comes is never shown. **Fix:** remember the face at the strike, and give that one back; look at `NineStruck` in `Arrive`.

### 23. Small things

- `maud_wreath`: the runs of wax end as cut tubes. Last radius .30 to .02.
- `murnest`: stands 1.3 off the wall. `tools/look_steinvor.py` 13, y -5.9 to -6.9.
- `lady_ice3`: the rims look beaded where the frost passes through them.
- `quin_chain`: turns from links into plain wire at x ±4.7. Seen only from the side.
- `TM_Home.psc` 40: the comment lists the buttons in an old order. The code is right.

## The three requests, against `rules.md`

- **"Plainer, please": right.** It takes off the second and third layer, the lights, the crystal of the day and the washes on her skin. It leaves the first piece and the clothes. A made face stays, and that is right, as it isn't a piece of ours that is worn.
- **"Another face, please": right.** Made ones first, then the three borrowed, round and round. On watch she is taken down and put back.
- **"Another outfit, please": right.** Three choices at most, her own always among them. A missing plugin, a wrong name or a stage not reached yet is skipped.
- **After save and load:** face, plain and outfit are all remembered. A face whose plugin is gone becomes the first borrowed one.
- What isn't right is in findings 4, 5 and 19 to 22.

## Good, one line each

- `gud_visor`: the glass, the rim, the cloth and the knot are excellent.
- `linn_lodger_right`: a hermit crab leaning out of its door. Charming, and seen at two steps.
- `linn_lodger_left`: the shy one, behind its claws. Differs from the other exactly as it should.
- `isv_snow1` to `isv_snow6`: six different shapes, exact, each one recognizable. Only finding 7 stands between them and very good.
- `lady_ice2`: reads as ice that has grown, and shows past her head from the front.
- `lady_ice3`: the same, thinner and nearly gone. The snowdrop is the best small thing here.
- `quin_comb`: tall, thin, elegant. The corkscrew reads from two steps, and the curls are attached now.
- `quin_chain`: silver now, and really made of links. Lies .1 off the skin and never in it.
- `linn_net`: the fins are beautiful and open from the front. The healed nick shows.
- `maud_wreath`: candles, linen, leaves and a moth. Warm, and nobody else's.
- `eira_needles`: the wound gold on the black knot is just what was asked for, seen from behind.
- `murnest`: a nest at first sight now, and it sits in the gap.
- `azh_horns`: the curve and the rings are convincing.
- `azh_seal`: excellent, as soon as it is the right way round.
- Pairs: horns, plaits, shells and needles match. Lodgers and shell contents differ as they should. The two hands should differ more (finding 6).

## Not got to

- Anything only the game can show: how the unlit frost looks in the dark, how gold mirrors the hearth, whether the game dresses somebody again whose borrowed dress has gone.
- Whether the measuring on the PC covers the made faces (finding 20).
- `linn_strands` and `eira_chatelaine`: only measured for sides, and a glance.
- Other things in the castle built with the same one-sided sheets. I tested only what is worn.
- None of the script fixes was compiled.
- `outfits-facts.md`: read in part. `faces-bodies-howto.md` and `PC-FINISH.md`: not read.

## What was done about it (29 December 2026, evening)

| Finding | Done |
|---|---|
| 1, 3, 7 | Turned the right way round. New in `checks/looks.py`: `away()` looks at every lit piece from eight sides, level and from above, and says how much of it has its back to the eye. The old seal gives 70 percent and the old collar 91; now nothing is over 8 (Gudrun's head cloth, open on top and full of hair, 20). |
| 2, 14 | `maud_hair` new: ten strands on each side, half as thick, falling forward by the formula that was tried; darker and redder. |
| 4 | `TM_Guard.Settle` dresses her before she is held; `Tick` asks `Decent` while she stands there (before anybody has moved in, nobody else asks); `Decent` and `OnLoad` ask statues too, everywhere below and not only in the wing; `Clothe` asks `Is3DLoaded` first. |
| 5 | `Nearest(True)` counts her on watch, for the first three buttons. Beyond 1000 units: "Nobody is near enough." Plainer puts the carving there at once. |
| 6 | Both hands new: ferns with long leaves and leaves on the leaves, two plans, no rib aims at a finger. 338 and 406 triangles. |
| 8, 15 | Pictures of their own: `tm_wgold` (average 182, 142, 67) and `tm_wgarnet` (103, 12, 20), materials `wgold` and `wgarnet`, only on people. The castle's gold and wax stay as they are. |
| 9, 10, 11, 13, 16, 17, 18, 23 | As tried or proposed. |
| 12 | One number for each: nest .6, stem .21, rime .65, edges .49. |
| 19 | "What else there is doesn't fit this face. Another face may wear it." |
| 20 | Nothing counts as fitting a made face until the measuring on his PC has written `"made"` into `data/wardrobe.json`. **The faces tool or `look.py fit` has to do that**: see `after-the-merges.md`. |
| 21 | `Turn` asks for `H.Night.Phase == 0`. |
| 22 | The face he had is remembered at the strike and given back; struck before she comes, she comes with the third one. |

New test `closet` in `checks/try_guard.py`, two more questions in `all_the_faces` in `checks/house.py`.
