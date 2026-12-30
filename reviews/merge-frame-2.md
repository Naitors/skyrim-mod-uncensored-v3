VERDICT: merge after fixing 3 things

Branch `claude/unfinished-frame`, `f0dadfe..3328917`, against the build of 21:33 to 21:34 UTC. I changed, built and rendered nothing there. Numbers are from my own short Python on a private copy of `tools`, `checks`, `data` and `build`. (Somebody is working in the worktree: by 22:15 there were uncommitted changes to `checks/view.py` and to `dress`, `meshlib`, `props`, `rooms` and `shell` in `tools`. I haven't read them; what follows is about the commit.)

Nothing I found can break a save, lose an item, or leave a floor or wall without collision.

## To fix before the merge

**1. The view limits don't hold on this build, by the branch's own check.** `checks/view.py`, `look()`; `tools/rooms.py`, `seen()` and `flat()`.
- `reviews/frame-2.md` says 984,623 triangles and "limits ok". That was before the walking mesh was made again. The people stand elsewhere now, and the check run at 21:43 fails: six views over a million, the worst **1,002,139 / 475** at stage 3, (-3709, 2952), looking 135 and up 28. Draw calls are at most 485.
- The check looks only level and 28 degrees up, and densely only in the four corners. By its own way of counting, along the hall's north wall (my sample, stage 3):

| Looking up | Most triangles | Most draw calls |
|---|---|---|
| 28 | 1,024,220 | 484 |
| 35 | 1,055,527 | 508 |
| 42 | **1,073,675** at (-3355, 2913), looking 145 | 514 |
| 49 | 1,065,548 | 512 |

- **Most likely this is the count and not the castle.** `flat()` puts an upright box round every opening on the picture. With the head tilted, a doorway is a slanted shape and its box is much larger, so whole rooms behind it are counted that nobody sees: at the worst spot the kitchen, the servants' hall, the bedchamber and part of the way below. I counted the same views again with the openings' real outlines: **at most 920,681 triangles and 441 draw calls**, none over, in about 50,000 views at stage 3 (north wall, all corners, 330 places all over the castle, up to 60 degrees up). At stage 2 along the north wall, where the boxes give 1,060,720, it is at most 913,105 and 427 in 21,284 views. I tested that count with 1.1 million looks from the eye at stage 3: 3,421 met something it leaves out. 109 of them are the older case in point 7; the others I followed up went through the painted night sky, which my looks pass through and the player's don't.
- What happens to the player: by the real outlines nothing. By the boxes he is up to 7 percent over when he looks up at the vault from the north wall.
- Sure: certain for both counts. That the game cuts by the real outline is from memory, not documented anywhere I could reach.
- Smallest fix: in `rooms.seen` cut each opening by the edges of the one before it instead of by boxes; look up 0, 14, 28, 42 and 56 degrees in the hall; add the strip along its north wall to the dense places. This is more exact, not looser, as long as the test with looks from the eye goes in with it. If you would rather keep the boxes, about 75,000 triangles and 15 draw calls have to go.

**2. The observatory's windows still have holes: they are judged from the rooms below.** `tools/dress.py`, `rooms_of()` and `stamp()`.
- The five windows have their own height at 0 and their stone at 1560 to 1990. `rooms_of()` asks which room their origin is in and gets the hall (two windows), the way below (two) or the cellar (one). The observatory's own name `O` is no room either (the room is `TO`). So every face that can't be seen from down there was taken out.
- Measured from where he can stand up there, looks at a window's stone that meet a missing face:

| Window | Ruin | From the second stage on |
|---|---|---|
| (-2716, 3206) | 19 to 24% | 10 to 16% |
| (-2716, 3556) | 9 to 14% | 4 to 11% |
| the three on the north side | 3 to 9% | 1 to 3% |

  The largest missing face is 818 square units. Through it he sees what is 5 to 20 units behind: the reveal, or sky.
- Everything else is good now: 0.17 to 0.18 percent of all looks at furniture from close by, and nearly all of that is these windows and tiny faces. The dresser, the map table, the beds and the balcony have no holes.
- Sure: certain (rays on the built meshes). Bad: small to middling, in one room.
- Smallest fix: in `rooms_of()` ask with the middle of the thing's box (`footprint(i)`) instead of its origin. **In the same edit** put `REACH`, `named` and `footprint` into the list in `stamp()`. They are not in it, so a corrected `REACH` box would rebuild nothing and old holes would stay. That is the same trap as the first review's finding 2.

**3. The rota's box in the plugin lies on the floor, its shape to press is 70 units higher.** `tools/props.py`, `_one()`, the `else` branch after `if m.parts` (about line 883).
- For a thing with nothing to draw, the box is made from the half sizes only and leaves out where the shape is. The rota gets (-19, -13, 0) to (19, 13, 3), its shape is at 69 to 82. The recipe book is right, the oven's door is off by half a unit.
- What happens: unknown. The box belongs to the record the game reads. Before this change it was right, because it came from the visible page. If the game uses it for picking, the rota can't be read.
- Sure: certain for the wrong box, unsure whether it matters.
- Smallest fix: take each shape's middle into the box (`c[1]` minus and plus the half sizes, turned). One line.

## May wait

**4. Lights are counted with boxes, views with balls.** `checks/glow.py`, `furniture()` and `test()`. The new rule "at most seven lights on melted furniture" holds with boxes. With the ball round each shape, as `view.py` counts, 48 of 587 pieces are reached by more than seven, at most 26 (`d_ue0_s23`), and among the walls 17 of 102, at most 29 (`tm_h_201_s12`). If the game asks by balls (my memory says so, not documented), some of the hall's furniture changes its light as he walks. I don't know whether this is new: I tried to count two other builds the same way and got neither to run. Smallest step: have `glow.py` print the number by balls too, and put "does furniture in the hall or on the gallery change its light while you walk" on the headset list.

**5. A person is still a guess** (30,000 / 10, at most 11 in one view), as the report says openly. By the boxes one draw call more for each person puts it at about 495. By real outlines there is room for two more people of 30,000 triangles.

**6. Four things may be stood in without looking pressable or not:** the oven's door, the recipe book, the rota, and the voices' markers, which now draw nothing at all. Geometry is good: from standing places near them a look meets the shape first in 86, 100 and 92 percent, what is drawn has no solid of its own in the way, and shape and picture hang on the same switch, also in a raid. The two books can't be taken, so no picture stays behind without its book. That the game accepts a thing with no picture is for the headset. Test the voices in the hall in the same visit: if one is silent, give the marker its speck back.

**7. Older, not from this branch:** the forge's surprise (`roseleaves_open`, -1560, 1328) opens its leaves through the wall, 25 units into the passage. They belong to the forge, so they are drawn only while the forge is. Looked at straight from the passage they were left out in all 1,893 looks, from the hall in 450 of 1,097. Once he has opened them, their outer half is missing for him in the passage. Fix: put the open leaves' origin a few units inside the passage.

**8. For old saves only.** The loose tableware went from 112 to 79 pieces, and their numbers were given out in order, so a number can now mean another plate or cup. It matters only for a save made with an earlier build. No form number changed its owner in `data/formids.json`, and none was used twice.

## The first review's findings

| | Really fixed? | How I know |
|---|---|---|
| 1 things vanish at the hall's wall | **Yes** | about 176,000 looks from all over (stage 3 and the ruin): nothing missing but the case in point 7. No origin within 2 units of a border, lights and markers included |
| 2 visible faces removed | **Almost** | Point 2 above |
| 3 floor and walls on a switch | **Yes** | Only two pillars, one box each, are still switched, as before the branch. What is always there gives a whole floor in every room and on the gallery at every stage. `Put()` first switches on, then off. `house.py ask` has been run since: ok |
| 4 view limits | **No**, by its own count | Point 1 above |
| 5 through the hall's west wall | **Yes** | looks from the balcony, 400,000 in the ruin and 150,000 at the last stage (with the closed door leaf taken away): none goes through where wall should be, only through windows and doors |
| 6 looser checks, 8 the end corner behind the cellar | **Yes** | 6 read (table below); 8 by the same looks as 1 |
| 7 checks still to run | Run at 21:34 to 21:45 by the other queue | castle, full, house and solid ok, navigation and light in `walk` too. `view` fails (point 1). `annex` and `files` have the older failures the report names. `tone` complains about two pictures (`tm_maud`, `tm_riverpearl`) that this branch's code doesn't make and the `looks` branch does; they aren't in this branch's build now |
| 9 a person's cost | **No**, still a guess | Point 5 above. Needs the real PC |
| 10 knives and forks can't be picked up | A choice, not a fault | He has to be told. See point 8 for old saves |

## The checks: looser or stricter

| Check | Change | Judged |
|---|---|---|
| `tone.py` | A spot that nine looks call dark gets 400 looks | Looser in one direction, justified: same measure, more exact. It can't clear a spot that is really dark. Better: ask again for everything below .06, so that it can also catch a lucky one |
| `view.py` | Balls, dense corners, leaning out, everything a script shows, weapons, border test, `reach()` | Stricter |
| `view.py` | Of some things only one at a time counts (`ONE`); some never at the last stage (`ONLY`); the wake only near him | Looser, justified. I checked meals, sheets, bricks and wake against the scripts: right, and the wake's distance is on the strict side |
| `view.py` | From a corner, looking away from the hall is skipped | Looser, harmless |
| `solid.py` | Lantern 3.2 again, pairs named, last-stage pieces skipped only if nothing but light is in them | Stricter |
| `solid.py` | Window panes, light, and the outer wall aren't asked what they stand on | Looser, justified |
| `house.py` | One star picture instead of four | The same |
| `glow.py` | Furniture at most seven, raid at four stages, night sky by its texture | Stricter (but see 4) |
| `full.py` | Seven more named pairs may touch; leaning and scattered things measured as they are; what draws nothing no longer counts as something to look at | Partly looser by name, justified; otherwise stricter |

## The count: what is left out

Named in the report: a person's real cost, what he hangs up himself. Not named: a second follower, the few callers from outside, things he drops, looking up more than 28 degrees, and the hall's walls away from the corners. Shadows are none of its business: there are no shadow lights.

## `TM_Castle.psc`

- Saved in the middle of `Put()`: the game keeps the place in the loop and goes on; both states are there for a moment, which does no harm. `TM_Switch` remembers what is wanted, and throws again if two wishes cross.
- Two calls crossing (his "nothing moves" switch during a change of stage): I went through the orders, all end right.
- Leaving the cell: only switching on and off, nothing waits for a loaded thing.
- A form that is None: an error line in the log, the loop goes on. As before.
- The stars: right for none, some, and more raids than stars; the new picture comes before the old one goes.

## Not looked at

How anything looks. The merge with places (lights and furniture meet there), and `formids.json` when two branches have each given out new numbers: that has to be made again after the merge, not merged by hand. The bath's, well's and garden's changed meshes, beyond looking for holes. The lights' warmth. Stage 1's view limits beyond the branch's own check; stage 2 by real outlines away from the north wall (its north-west corner by boxes: 1,040,595 / 508).

## My own mistake

At 21:56:40 UTC I copied the shared cache `build/read` (about 14 GB) into my scratch folder, and it filled the disk. I deleted my copy at 21:57:54.
- One trial run failed with "No space left on device" (`fr4/try.py` in the session's scratch folder). It was started again at 21:58.
- The shared `build/read` was then cleared of older files at 21:58:16, not by me but most likely because of this. It fills itself again; the checks are slower until then.
- I looked for files cut short in that time and found none left.

Not from this, but found on the way: `agent-aefb2fbe7a5118064/build/meshes/tallowmound/tm_d_kixaa_s2.nif` has 0 bytes. The build of the props there was stopped at 21:54:11, before my copy began. It has to be run again before anything is checked or packed from that folder.
