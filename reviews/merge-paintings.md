# Review before the merge: the twelve paintings (`wt-hang` into `wt-merge`) (SPOILERS)

Fresh reader, wrote none of it. Read: the order (points 1 to 8), the tone rules, the brief, `reviews/hanging.md`, all changed files, and `TM_Home`, `TM_Castle`, `TM_Switch`, `TM_PlayerAlias`, `TM_Main` for when things are called.
Looked at the branch at fab9b10 and 21725ab. The builder was still filling in the report, and his last round of checks was running; I read his results where they existed and started no check group, build or render myself. "Shown" means a short script of mine did it (`/tmp/claude-0/s/307969720112/scratchpad/paintrev/`). "Read" means from the code only.

**Verdict: merge after small fixes.** Nothing here can break a save, lose a thing, block a way or strand anybody, and it costs almost nothing in frame rate. The paintings hang right today. What is wrong is mostly in the tests: two of them can't notice the very thing they are there for, and the tone check doesn't look at the paintings although the report says so. One matter is for the player to know (4), one for whoever builds next (3).

## Findings that matter, worst first

### 1. The tone check never looks at the paintings it was told to look at (point 8)
- **Where:** `checks/tone.py:104` (`sw=None`) with `:115` (the `continue`). The branch adds `'painting'` to `READ` in line 99.
- **What happens:** `_boards()` hands over its boards and paintings with `sw=None, id=None`. Line 115 then skips everything whose switch or name isn't on, and for these that name is an empty string. So all of them are skipped, every time. The three boards that were in `READ` before (`ar_tally_`, `ar_count_`, `svbell_board_`) are skipped as well. That is older than this branch, but `PROGRESS.md` says they are measured now.
- **Shown:** 13, 15, 14 and 14 boards and paintings found at stages 0 to 3, 0 of them looked at. The number of looks agrees: 502 before the branch, 550 after. The difference is exactly 12 paintings x 4 stages, and those come from the unseen shapes he presses, not from `READ`.
- **Why that isn't enough:** for something to press, the check takes the brightest of four sides, also from behind the wall and from along it, and a hit may be 81 units off. By my rays, ten of the twelve can be "seen" from behind that way. The two in the hall can't be seen from the front at all at stages 2 and 3, because a column is in the way (finding 4), so for them only the wall behind or beside counts.
- **What still holds:** `light()` in `try_paintings.py` works out how light each canvas is, and all are over .05 (the darkest is `longtable`, .054). That is a formula without shadows, not a look at the finished room.
- **Fix:** in line 104 `sw=i['st']` instead of `sw=None`. Then run `walk_` once. Something may come up that nobody has seen yet, the boards included: two of those once measured .044 and .049.

### 2. "What hangs there is what was painted" can't tell one state from another
- **Where:** `checks/try_paintings.py`, `seen()`: the average difference over 41 x 41 points has to be under 4 of 255.
- **What happens:** the states of a painting differ less than that. Castle: stage 0 to 1 is 1.9, 1 to 2 is 2.5, 2 to 3 is 2.6. `longtable` 1.4. `winterforest` 0.0, because the grid never hits the spot that changes. If a later change of the sheet (`PATCH`, `_hang`) put the wrong part on a canvas, the check would still say ok.
- **Shown:** I gave the test the wrong stage of the castle on purpose (one too high, one too low), and swapped both states of the two that change. It passed all three times.
- **Today they are right:** I read the finished meshes and the finished sheet back pixel by pixel, only where the states differ. Each of the four castle canvases and the four others shows its own state (off by 0.0 there, against 11 to 87 for any other state). No join is visible: at most 3 of 255 anywhere on a canvas.
- **Fix:** also sample inside the `PATCH` boxes, only at points where the states differ by more than 14, and ask that the canvas is nearest to its own state.

### 3. The package has 0.8 MB left
- **Where:** `tools/package.py:64` stops above 99.0 MB.
- **What happens:** the package in the branch (`dist/`, 01:43) is 98.23 MB. Before the paintings it was 93.48. So +4.75 MB, as the report says, but it doesn't say how little is left. The looks don't make it larger (about 0.1 MB smaller, estimated from their meshes). The three next ideas, any new sound and any new texture have to fit into 0.77 MB, or the build stops at the very end.
- **Shown** (file sizes, both packages compared file by file: 4.31 + 0.37 MB are the sheet and its relief).
- **Fix:** nothing in this branch. Write it down in `PROGRESS.md` before the merge, and decide where the next megabytes come from. Easiest here: all canvases at 820 instead of 912 pixels, about 0.8 MB less. That is under the 880 of the brief. Or look up whether GitHub's limit is 100 MB or 100 MiB (104.9 MB): I believe the second, but have not checked it.

### 4. The two paintings in the great hall hang right behind columns
- **Where:** `tools/annex_paintings.py:18`. `stormsea` is at y 1170 and `constellations` at y 2517, both on the west wall (x -3848). The hall's columns stand at x -3648, y 1167 and 2517, 34 thick each way: 200 units in front of the canvas, exactly in the middle.
- **What happens:** seen straight on they are hidden completely from 2.4 m at stages 2 and 3, and from 3.3 m at stages 0 and 1. From 4.7 m he sees about half from either side. From the open hall 9 to 13 m away, half or more is hidden from about half to six in ten of the places he can stand, and from two or three in ten he sees them whole. They can be looked at properly only from the aisle between the columns and the wall, up to about 2 m away, or at a slant.
- **Shown** (rays against the finished rooms).
- **Why the test says ok:** `places()` takes the best of up to five positions beside each other for each distance. The report says it "wants to see all of it from 1.6, 2.4 and 3.3 meters", which reads as if that were straight ahead. The mistake it describes for the gallery (hung behind half-columns) is here in a milder form.
- Nothing is blocked, and there is room to stand. It is a matter of taste, but he will notice it on the first evening. He also never named the hall in his order (point 5: gallery, stair, rooms, new rooms).
- **Fix:** none that is small. Every bare pier of that wall has its column. Either leave them and say so in the report, or find other walls for those two. If they stay, let the test print from where each one can't be seen.

### 5. The test "never near his bed" can't fail
- **Where:** `checks/try_paintings.py`, `shy()`, the line `note('he is by his bed')`.
- **What happens:** he is put by his bed with the heading left over from the step before (270 or 180). From there both paintings lie 20 to 70 degrees off his nose, so the rule "only behind his back" already refuses, and the bed rule is never asked.
- **Shown:** I took the bed rule out of the script in the simulator, and the test still passed. The other rules are really tested: without the one about sleep, the three days, gentle, the distance or looking away, it fails each time.
- **The rule itself is right** (`TM_Haunt.MayPaint`), and both canvases are 27 and 40 m from the bed anyway.
- **Fix, tried:** turn him to heading 35 for that step (`p.h = 35.`), then back. Then the test fails without the rule and passes with it.

## Smaller, worth a line each
6. **Four paintings have no light that reaches them, two more have none before stage 2** (point 6: "readable at night by a nearby candle"). The report says so openly, and by numbers they are light enough (.072 to .082). But the candles beside them are only for show. The player should hear that in one sentence, because only his headset can judge it. `ownchoice` and `winterforest` could get a small lamp each; the builder tried that.
7. **Of the four new rooms only one has a painting** (the servants' hall). Armory, kitchen and bath have none, with good reasons (glare, no bare wall). Worth telling him.
8. **After an update in the middle of a game** two frames would stay empty for good (`longtable`, `winterforest`), and pressing a painting would do nothing. `TM_Haunt.Moved` and `TM_Home.Annex` are kept in the save as they were, so the new canvases are never switched on (`Moved_`) and `Annex[...]` has no place for the new module. Read, not tried. Nobody has played yet, so no save is in danger today. It is one more case of point 4 in `REVIEW.md` ("After a later update"). It would only be real for somebody who starts with the 3.0 that is still in `release/`. Fix: name the paintings there, and say in the readme that 3.1 wants a new game.
9. **A raid at stage 2:** the switch `s2` is the only one of the stages that isn't marked to stay (`stay: False`; `s0`, `s1`, `s3` stay). So while the bell rings at stage 2, the castle painting and its frame are gone, with everything else on `s2`. Nobody can see it, because the house is bolted, and it comes back with the rest. Older than this branch. But `moods()` in the test writes its own list for a raid, with `s2` on, and so says something untrue. Fix: take that list from `HL.SW[...]['stay']`, or make `s2` stay.
10. **Room for small things:** `TM_Haunt.Lies` has 16 places, and with the two canvases 14 are used. No check counts them. Whoever adds a third thing gets one that never moves and errors in the log. Fix: one line in `try_haunt.py`: `len(MOVED) <= 16`.
11. **`reviews/hanging.md`** still had its placeholders when I read it (`@@PACK@@`, `@@DET@@`, `@@VIEW@@`, `@@TESTS@@`). Its first "before" and "after" for the frame rate were not taken with the same people at home (10 and 9), so please use the new pair. The headset row has to go into `PC-FINISH.md` at the merge.

## Point by point: does it do what he asked?
| Point | |
|---|---|
| 1 one file each, old northern oil, varnish, cracks, frame | yes |
| 2 twelve subjects, no two alike | yes, all twelve |
| 3 no faces, no full figures, no copies, no spoilers | yes. Two tiny hooded figures from behind (castle; `winterforest` in its second state). Words on a canvas only on the map: "Sea of Ghosts", "The Pale", "Ice", "Nobody came back to say". No person's name anywhere, no modern word on plates, map or in the lines. `frozensea` is not the Friedrich: open water, no wreck, other composition and colors |
| 4 castle at the current stage, two others change | yes |
| 5 bare walls: gallery, stair, rooms, new rooms; brass plates | mostly: three, two, four, one, and two in the hall behind columns (4, 7). Plates: letters 13 to 14 mm, the same title when pointing |
| 6 shared sheet, merged, limits kept, aged, readable by a candle | yes, except the candle for four of them (6) |
| 7 a fresh look at each painting | was done before (`fable-paintings*.md`) |
| 8 preview, tone check, emptiness check | preview yes; emptiness yes (they count there without a change, and it passes); tone check only in name (1) |

## Looked at and found sound
- **The two that change.** `Shift`, `MayPaint`, `Restore`, `Leave` read line by line, and the rules tried with each one taken out. Only behind his back (more than 120 degrees) and more than 600 units off, or when he has left the place; never two within three days, going back included; never on a raid; never on gentle, except that one that is already different goes back while he is out. `Leave()` is only called when he is outside. Waiting and sleeping run no `Tick`, and what follows them (`Afresh`, `Waited`, `Dawn`) only puts things where they already belong.
- **Exactly one canvas.** Which one is a number in the script (`Lies`), and `Dress()` puts the three places right on every entry, every load, every change of light and every self-check. A save in the middle of a swap mends itself. Between the two calls of a swap there may be a frame with both or none, behind his back.
- **Both canvases lie exactly in their frames** (shown, to 0.01), at the same depth, although the second is put down 6 units aside.
- **The castle.** One switch per stage, so exactly one canvas from any stage on, also after the repair power (`Fix`) and after a load. New ones come on before old ones go. It changes only while he is out, asleep, or in the barrow with the hall out of sight.
- **In the way of nothing.** What he points at sticks out 14 units, as far as the frame. His runs of `solid_`, `castle_`, `full_`, `files_`, `annex_` are clean, so are navigation and lights in `walk_`. (`tone` names only the three pictures of the looks that are known.)
- **Frame rate.** Counted in the finished meshes of both branches: 3, 5, 5 and 4 more shapes in the whole castle at stages 0 to 3, 1,800 to 2,800 more triangles. No new real light, no new switch, no script that polls. The sheet is as large as before, so no more memory. The worst view was 441 draw calls and 0.91 million triangles before the branch (`view` on the merge branch), and 441 and 0.91 in his middle run after it. The last run was still going. At most 7 lights on anything a painting is melted into, 2 on the two loose canvases.
- **Numbers.** No old number in `formids.json` changed, none is used twice.
- **The rest.** The changed border in `tools/rooms.py` fits the wall there (-637, now -633). The line for each painting belongs to the right one, and fits it in both states. The preview shows nobody but the tiny walker on the ice.

## Only the headset can show
- Whether `northmap`, `stag`, `ownchoice` and `winterforest` can be made out at night, and whether their plates can. No check measures a plate in the dark.
- Whether the two in the hall bother him behind their columns.
- Whether a canvas looks like paint when he moves his head, and whether the plates are sharp from 60 cm.
- Whether his hand bumps into nothing in front of the canvas: the unseen shape stands up to 18 cm before it.
