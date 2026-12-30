# Hanging the twelve paintings (branch wt-hang, pushed as claude/unfinished-hang)

## Spoiler-free
Twelve framed oil paintings hang in the castle, each with an engraved brass plate that can be read up close. One of them always shows the castle as it is at the moment. Two others are not quite the same every time, but that is slow, rare, and never happens while you look. In the ruin some hang crooked and two are still wrapped. They share the castle's one big texture, so they cost almost nothing in frame rate. `previews/paintings.jpg` shows all twelve.

---
SPOILERS BELOW

## Where they hang
| Plate | Name in the code | Where | In the ruin | Light after dark | How light, at its darkest * |
|---|---|---|---|---|---|
| The House, Late in the Day | castle | gallery, east, by the northern candle tree | crooked | high lamp from stage 2 | .079 |
| The North, as far as known | northmap | gallery, east, in the middle | in sacking | none reaches it; candle tree beside it. It is the palest of the twelve | .082 |
| Fast in the Ice | iceship | gallery, east, by the southern candle tree | crooked | high lamp from stage 2 | .077 |
| Heavy Weather off the Point | stormsea | servants' hall, beside their hearth | crooked | their fire, from stage 1 | .062 |
| The Night Sky, Cleaned Once | constellations | observatory, beside the stove | in sacking | new candle plate with a real lamp, from stage 1 | .132 |
| Last Light, Early Snow | stag | grand stair, western flight | crooked | none that counts; new candle plate beside it | .077 |
| Nobody at the Door | ownchoice | grand stair, eastern flight | straight | new candle plate with a real lamp, from stage 1 | .073 |
| The Lights Over the Fjord | aurora | bedchamber, over the bath, by the fire | crooked | the chimney fire | .071 |
| The Sea, Closed for Winter | frozensea | the bath, by the way in | crooked | none; new candle plate beside it. A pale one | .080 |
| After Supper | longtable | well room | straight | the well lamp; new candle plate round the corner | .054 |
| The Seat, Lately Vacated | emptythrone | wine cellar, east wall | crooked | the cool cellar lamp | .112 |
| The Track in the Forest | winterforest | still-room | straight | the candle plate that hung there before, with a real lamp after dark from stage 2 | .072 |

\* average brightness of the canvas from 0 to 1, after dark, on the strongest setting of the haunting, at the darkest stage it hangs. The rule asks for more than .05.

- Middle of the canvas 1.7 to 1.8 m above the floor, 1.36 m wide or 1.0 m for the upright ones. `winterforest` is a tenth smaller, because that wall has no more room.
- Three on the gallery, two on the stair, four in the six rooms, one in the observatory, two in the new rooms (servants' hall, bath). None in the great hall itself: he never named it, and every bare pier there has a column in front of it.
- `frozensea` and `stormsea`, `castle` and `stag` are never in one view. `aurora`, the hardest to see in the dark, has the strongest fire near it.
- Pointing shows the title of the plate. Pressing says one short line.
- The two on the stair hang level, each on its own flight.

## What I had to change my mind about
1. **Twice I hung two behind columns.** First between the west windows of the gallery, then, after I had fixed that, on the west wall of the great hall. The second time my test said ok, because for each distance it took the best of five spots beside each other. This report then said the test "wants to see all of it from 1.6, 2.4 and 3.3 meters", and that wasn't true for straight on. Now it stands exactly in front of each canvas at those three distances, at all four stages, prints from how many of those spots each one isn't whole, and fails as soon as more than half of a canvas is hidden from one of them. Today **eleven of the twelve are seen whole from every one of those spots**. The twelfth is `emptythrone`, with one percent of its edge behind the shelves beside it from three spots of twelve.
2. **Where the two from the hall went.** I searched every wall of the castle by program, about 16,000 places, with the same rules. `stormsea` now hangs in the servants' hall beside their hearth, and the fire falls on the wave. `constellations` hangs in the observatory beside the stove, where the real sky is. `frozensea` was in the servants' hall before and moved to the bath, because the two seas may not share a room.
3. **The armory still has no painting.** It has one free wall, and by day the big window washes everything out there: the best canvas would lose 7.7 % to plain white, the others 10 to 32 %. The limit is 5 %. **The kitchen has none either:** no free wall that is wide enough at eye height (tiles, the bell pull, shelves).
4. **None of the two that change hangs in the servants' hall.** A canvas that changes is a thing of its own, so one more draw call, and that room is at its limit of 20.
5. **Lamps.** No wall piece may be reached by more than three. Within that, three got a small real lamp at their candles: `constellations` (.08 to .16 with it), `ownchoice` (.09 to .14) and `winterforest` (.09 to .15, only after dark from stage 2, because by day that wall has its three). For the others I worked it out and there is none: `northmap`, `longtable` and `frozensea` hang on walls that have three already, and for `stag` only one so small would be allowed that it adds .002. `castle` and `iceship` have none before stage 2. **So `northmap`, `stag` and `frozensea` have only candles for show beside them, and so do `castle` and `iceship` before stage 2.** By the numbers all are light enough. Only the headset can say.
6. **One was too loud.** In `longtable` 10.4 % of the canvas was strong and bright at once, and the house allows 10 %. All canvases now go on the sheet under a thin old varnish that holds back only the strongest firelight. It changes nothing but the glow of that one candle: by less than 2 of 255 on average, 45 at most, and no spot gets darker. The painting's own file is as it was. The test compares what hangs there with the original, so the varnish counts against it.
7. **One cutout is wider than it has to be.** `tone` measures every picture file by itself, also the small part of `winterforest` that differs in its second state. That part is almost only snow, so alone it was "too light" (.74), while the whole canvas has .34. I left the check alone and cut the part wider, 234 x 74 instead of 38 x 68 pixels, with some of the dark trees beside it. That costs next to nothing. To measure a changed canvas as a whole would be the better question, but that is for whoever owns the check.

## What changes
- **castle**: four canvases, on the hall's stages `s0` to `s3`, like the garden. No script. It changes with the hall, while he is out.
- **longtable, winterforest**: two more entries in what `TM_Haunt` moves, so every rule that holds there holds for them (behind his back, more than 600 units away, or while he is out; not on a raid night). On top of that: at most one change of a painting in three days, never on the gentle setting, never while he sleeps or within ten meters of his bed. Set to gentle while one is different, it goes back while he is out, three days after the last change at the earliest.
- Tried at every chance for forty days: 0, 12 and 12 changes (gentle, normal, strong). In real play it will be fewer.
- No new named switch.
- **A raid at stage 2:** while the bell rings, everything on `s2` is off, so the castle painting and its frame are gone too. Nobody can see it, because the house is bolted then, and it comes back with the rest. That is older than the paintings and I left it as it is. The test now takes its list for a raid from the switches themselves and says the same.

## Sheet and size
- All in `tm_sheet`: 17 pictures at one scale (912 x 670), the second states as patches with a soft edge, twelve plates (capitals 13 to 14 mm high), three carved patterns for the frames. 9.0 million pixels, 13 % of the sheet.
- Packed with lzma as in `tools/package.py`: `tm_sheet.dds` 10.11 to 14.42 MB (**+4.31 MB**), `tm_sheet_n.dds` 11.97 to 12.34 MB (**+0.37 MB**). Together **+4.7 MB**. The finished package is **98.26 MB**; before the paintings it was 93.48. The build stops above 99.0.
- Painted by the build, three at a time, about four minutes once. After that they come from `build/paintings`, by the checksum of each file. Built twice from nothing, all 69 files are the same byte for byte.
- The canvas is flat in the relief and doesn't shine.

## Frame rate
The worst view of the whole castle is as heavy as before: **441 draw calls and 908,130 triangles** with the paintings, 442 and 911,054 without, each time with nine people at home (limits 500 and 1,000,000). Those two numbers can't be compared more closely than that, because the days of the household run a little differently in the two versions, and a person counts as 30,000 triangles. The fair comparison is the same view without people. In the 2,219 views that both runs have in common, the paintings add **0 to 4 draw calls and at most 2,300 triangles**.

Frame, plate and canvas are melted into the furniture next to them: 74 to 314 triangles each. More draw calls only where something really is separate: the canvas that changes and the candle flames in the well room and the still-room (two each), one in the wine cellar, and at stage 1 one each in the observatory and the bath. In the whole castle that is 3, 7, 5 and 4 more pieces at stages 0 to 3. None on the gallery, on the stair, in the bedchamber or in the servants' hall.

## Tests
`checks/try_paintings.py` (runs with the others as `annex_`): each once at every stage and in one played life, with loads, raids and nights away; the two that change, by the haunting's rules, for forty days on each setting; bare wall, nothing before it, room to stand, seen straight on; every canvas read back from the finished meshes and the finished sheet against the painting; every plate against the title he is shown; light by day and after dark; weight.

Last run, all on the finished build:
| Group | Result |
|---|---|
| `solid_`, `files_`, `castle_`, `full_`, `house_`, `pack_` | pass |
| `annex_` with all six questions about the paintings | passes, except "how they come and go: Halla never got round to 1". Not from the paintings, see the ledger |
| `walk_`: navigation and light | pass, at most 3 lights on a piece of wall |
| `walk_`: tone | only the four known lines about `maud`, `riverpearl` and `wgold` |
| `view_` | **one line in the ruin that is not from the paintings and that I left standing**, see the ledger. Triangles, draw calls and everything else pass |

**Can they fail?** I put one mistake at a time into the code and ran them again:
| Mistake | What the test says |
|---|---|
| two stages of the castle swapped; every stage one too high; the two states of `longtable` or of `winterforest` swapped | fails each time, by name and stage. On those spots each canvas is at least ten times nearer to its own state than to another |
| the wrong picture on the sheet (castle 3 where 2 belongs, the first state where the second belongs) | fails each time |
| the two back on the hall's west wall | fails: "from 2.4 m straight ahead 100% of it is behind" a column |
| the rule "never near his bed" taken out of the script | fails: "it changes when he is by his bed". Before, it couldn't fail, because he stood with his face to the canvases |
| the rules for sleep, three days, gentle, distance, looking | fails each time |

## Changes in shared files (each in a commit of its own, "SHARED:")
- `tools/sheets.py`: the new stamps and where they lie. `tools/annex.py`: one name in the list.
- `tools/annex_haunt.py`, `src/papyrus/TM_Haunt.psc`: the two canvases and their stricter rules.
- `tools/dress_rooms.py`: one candle plate in the still-room is there as soon as the room is lit.
- `checks/tone.py`: really looks at the paintings and at the three boards, and only from the front. Before, it skipped all of them, also the boards that were in it long before the paintings. Two came up at once: the tally board in the armory (.024 in the ruin) and the bell board in the servants' hall (.044), where no lamp reaches either one.
- `tools/annex_arms_props.py`, `tools/annex_servants_props.py`: so the tally board is whitewashed now, with dark holes in pale strips, and the blue of the bell board is lighter. Both are above .05 at every stage.
- `tools/annex_servants.py`: the brooms that sweep by themselves at stage 3 hung just where one stands to look at `stormsea`. They now sweep half a meter further on, in front of the rack they came from.
- `tools/annex_haunt.py`: eleven night lamps instead of ten. The eleventh is the one by `winterforest`.
- `checks/try_haunt.py`: counts that no more small things are moved than `TM_Haunt.Lies` has room for (14 of 16 today).
- `tools/rooms.py`: one number, and not because of the paintings. In the secret passage below the garden the border between two room markers lay half a meter behind the doorway it stands for, so a strip of ceiling would have gone missing when he looks up steeply in that corner. `view` picks its places at random and only met it now.

## What only the headset can show
- Whether the ones without a lamp are light enough at night: `northmap`, `stag`, `frozensea`, and `castle` and `iceship` in the first two stages.
- Whether the plates can be read from 60 cm. In numbers a capital is 13 to 14 mm high.
- Whether the canvases look like paint and not like a screen: no light may slide over them when you move your head.
- Whether 1.36 m is the right size for the gallery.

## Headset test (one row)
| What to do | What you should see | What to report if not |
|---|---|---|
| After dark, walk once along the east side of the gallery and down the grand stair. Stop at each painting, one and a half meters away, then step up to its plate. Point at it and press. | Five framed paintings, straight and flat on the wall, each recognizable without a torch. The plate can be read up close, pointing shows the same title, pressing says one short line. The first one by the northern candles shows the castle as it is now. | Which painting is too dark to make out, whether a plate is blurred, whether a canvas flickers or shines, and whether the castle in the picture is not the one you live in. |

## For the ledger
- **3.1 wants a new game.** After an update in the middle of a game the frames of `longtable` and `winterforest` would stay empty for good, and pressing any painting would do nothing: `TM_Haunt.Moved` and `TM_Home.Annex` are kept in the save as they were. Nobody has played yet, so no save is in danger, but the readme should say it. It belongs to "After a later update" in `REVIEW.md`.
- **The package has 0.74 MB left** before the build stops. The next sound or texture has to fit into that. All canvases at 820 instead of 912 pixels would give back about 0.8 MB.
- **Not from the paintings: "how they come and go" is a matter of luck.** With 32 different seeds the same question fails 20 times without the paintings and 13 times with them. The one line that shows up now ("Halla never got round to 1") comes 4 times in 32, with and without. So it says nothing about this branch, but somebody should look at the question itself.
- **Not from the paintings: `view` can now and then say "tm_o_000 in the room TO is seen and not counted" in the ruin.** It does so now, once in 408,924 lines. The line goes from the western gallery up through the hole in the hall's roof and meets the hidden back of a vault rib of the observatory, a few centimeters deep in its wall. That exact line meets it in the state before my work as well. The places are drawn at random and shift with every change to the furniture, so it comes and goes: without the paintings the check's 700 places miss it, and 7,000 places find it twice, together with two more spots that are not from here either (`d_ue0_s0` in the hall, `d_q2bxac_house_` in the passage). On screen nothing is wrong: the observatory has no outside, and he sees sky there, as he should. From about 6 % of the places on that gallery the same is true, and near the one door through which the observatory would be drawn the hole should be out of sight, so nothing should pop up either (worked out from the plan, not tried). The check knows this case for windows already (`outdoors()` in `checks/view.py`: painted sky, nothing else is drawn), only not for the hole. **I did not change the check, because that would be an exception and not mine to make.** If you want it: in `outdoors()`, at stage 0, also return True when the line crosses the hall's vault where `C.hole('H', x, y)` is true.
- `maud`, `riverpearl` and `wgold` (four lines in `tone`) were known before and aren't touched here.
