merge after fixing 3 things

Reviewed: `wt-places` (83bdb46) against `wt-frame`, and what is left of it on top of version 3 (b92dec8). That merge is clean and changes only 11 files: `checks/glow.py`, `solid.py`, `tone.py`, `tools/annex_arms.py`, `annex_bath.py`, `annex_haunt.py`, `annex_kitchen.py`, `annex_servants.py`, `dress.py`, `house_layout.py`, `props.py`. No script, no line of text, no budget. Line numbers are those of `wt-places`. All light numbers come from the project's own light model.

# Fix before the merge

**1. The kitchen's work table and the bread oven stand in no light at all, day and night, at every stage.** `tools/annex_kitchen.py` 44 and 47.
- How I know: the light that reaches the table was 1.36 before this branch and is 0.00 now; the oven had 2.36 (stage 0: 1.11) and has 0.00. The fire's light shrank from radius 283 to 185, and the oven is 189 from it. In the pictures the middle of the kitchen is black between two pools. Nothing falls under 5% (oven 7.7 to 9.1%), so no check notices, but this is the room where he cooks.
- Fix, measured: `KitchenFire` radius 203, strength 5.0, at (-1730, 2025, 100), and one higher for the second (that is 27 units farther out). `KitchenSmall` at stage 0: radius 203, strength 3.0, same place. Then the table has .66 and the oven .90 (stage 0: .39 and .54), walls stay at 3 lights, `glow.py` has nothing to say, night stays 16% dark and 43% bright (the marks are 15 and 45), light on whoever cooks from 99 and 74 degrees. Day against night stays 1.3.

**2. The branch fails its own new check: two rooms glare by day.** `checks/tone.py` 71; `tools/house_layout.py` 25 (`RoomDay` 3.1), `tools/annex_bath.py` 71 (`Day` 3.1).
- How I know: `q_places_walk.txt`, and again in my own run: linen room 3.03%, bath 3.11%, limit 3%. It comes from the floor by the candle tree and by the lantern at the corner of the pool, where lamp and day add up.
- Fix, measured: `RoomDay` 2.8 gives 2.54% and 1.77 times the night; `BathDay` 2.5 gives 2.47% and 1.93 times. For the bath a few percent less is not enough: 2.9 still gives 3.01%.
- The other lines of that failure (`maud`, `riverpearl`, `wgold` too loud or too light) are textures of another branch in the shared picture folder, not this one.

**3. The slate with the count of days in the armory is below 5% after dark, and the new sandbag foot stands where he has to stand to read it.** `tools/annex_guard.py` 11 (`SLATE`), `tools/annex_arms.py` 45, `checks/tone.py` 83 to 88, `tools/props.py` 863.
- How I know: `TM_DutySlate` measures 4.2 to 4.6% at night at stages 0 and 2 (merged tree). The branch says that everything he can use has been looked at except one hidden box; that is not so: `_uses()` leaves out everything of the kind `BOOK`. I looked at all 37 books and papers in the home at stage 2: this one is the only one below 5%; the next are 5.6 and 5.7%. The slate was as dark before; the claim is new. The foot is at (-2056, 2400), 48 in front of the slate at (-2104, 2400). It is only 9 high and does not stop him.
- Fix: add `'BOOK'` to the kinds in `props.used()` (up to a quarter lighter, which should be just enough: measure it) and in `tone._uses()`, and move the foot out from under the slate. It was put there because the floor in that corner is the darkest in the room and the foot is pale, and there is a target on either side, so run `full` and `tone` again after moving it.

# Worth doing, not a reason to wait

**4. Before a room is lit, day is stronger than the branch's own mark allows, and nobody checks it.** `checks/tone.py` 64: `days()` only looks at stage 2; its upper mark is 2.4.
- Day against night at stage 0: treasury 2.78, stillroom 2.72, bath 2.71, servants' hall 2.54, cellar 2.48. All five are over the mark.
- An unlit room full of snow is brighter by day than the same room with its lamps lit at night: stillroom .177 against .119, cellar .279 against .167, treasury .221 against .158, smithy .149 against .128. Lighting a room after dark makes it 1.5 to 2 times as bright; by day only 1.2 to 1.35. That takes something from the best moment there is. In the cellar two bright patches stand on bare walls of a room without a window.
- Fix, measured: `StDay` 1.8, `TDay` 3.0, `SvDay` 4.1, `CrDay` and `CrDay2` 4.0, with `RoomDay` 2.8 and `BathDay` 2.5 from point 2. Stage 0 comes down to 2.29 to 2.49, stage 2 stays at 1.69 to 1.93. Let `days()` look at stage 0 too, with 2.5 as its mark there.

**5. In the bedchamber the daylight, not the fire, makes the brightest spot on a wall.** `tools/house_layout.py` 25 and 235 (`RoomDayBed`, strength 6.2).
- It hangs by the wall with the door (-1681, 2673, 243), while the only window is in the north wall. On that wall it makes a white round spot of 3.9; the fire's best spot is 2.5. The bed, the chairs and the fireside stay warm (bed: warm 2.0 to 2.5, cold 0). The rule in `glow.py` only looks at faces, so it passes.
- The same, weaker, in the servants' hall (2.6 against 2.2) and the cellar (2.7 against 1.7); point 4 helps both a little.
- I tried 220 other places for this light: only 5 keep all rules, and none gets beyond 1.25 times the night. So it is spot or brightness. Strength 5.0 gives 1.46 times and less than half of the glare; 4.0 gives 1.40, and then the spot is about as bright as the fire's. I would take 5.0 and write 1.45 as this room's mark. It is a matter of taste: ask the player, or leave it.

**6. Small things.**
- `checks/try_haunt.py` 85 still counts nine high lamps, there are ten now (`annex_haunt.NIGHTLAMPS`): the treasury's tenth is not tested. Use the constant. `v3/expansion-build.md` 460 still says `TM_HighLamp0..8`.
- The slate by the door (`TM_Slate`, version 3) gets no light from any lamp at any stage, before and after. It measures 6.3%, so it can be read, and the open question in `REVIEW.md` is answered with that.
- `tools/house_layout.py` 285: the cellar's candle light (-2332, 3720, 150) burns at night at stage 0 too, when there is no flame anywhere near it. Older than this branch. A candle that burns there from the start would explain it.
- `tools/annex_arms.py` 62: the moon in the armory hangs on the stage only, so before the repairs it shines by day too.
- `data/formids.json` in the worktree has the new lights and is not committed. Commit it with the build at the merge.
- `reviews/places.md` 84 and `places-2.md` 39 are out of date (see budgets below).

# The questions

**Bedchamber, smithy, kitchen: is the reason good?** Yes. Walls there have exactly three lights by day, so only the one daylight can move. Bedchamber: see 5. Smithy: of 220 places tried only one keeps the rules, with 1.41; the branch has 1.58. Kitchen: the fires of the hall and the bedchamber really reach the walls round the hearth. Of 2361 arrangements 22 keep the rules and light the table; the six I rendered give 1.25 to 1.39. There is no simple way to 2 without giving up the rule of three or putting out a fire.

**The budgets.** The branch does not change them: `try_servants.py` still allows 20 and `try_kitchen.py` 22 draw calls and 90,000 triangles, the same as `wt-frame` and version 3. The report's 24 and 27 are from before the last merge. Now it is exactly 20 and exactly 22: passing, with nothing to spare.

# Checked and right

Brightness of the whole room at stage 2, night, day, and how many times; then stage 0:

| Room | Night | Day | Times | Stage 0 | Darkest floor | Darkest thing |
|---|---|---|---|---|---|---|
| Great hall | .122 | .239 | 1.96 | 2.02 | see below | 5.5% |
| Linen room | .150 | .274 | 1.82 | 2.38 | 5.7% | 6.0% |
| Bedchamber | .167 | .257 | 1.54 | 2.13 | 6.3% | 9.1% |
| Stillroom | .108 | .193 | 1.79 | 2.72 | 5.2% | 5.4% |
| Smithy | .122 | .193 | 1.58 | 2.01 | 7.0% | 5.9% |
| Cellar | .137 | .271 | 1.98 | 2.48 | 9.0% | 9.1% |
| Well room | .155 | .260 | 1.68 | 2.00 | 8.9% | 6.2% |
| Garden | .110 | .211 | 1.92 | 2.32 | 5.5% | 7.6% |
| Treasury | .127 | .243 | 1.91 | 2.78 | 6.0% | 5.9% |
| Observatory | .183 | .334 | 1.83 | 2.22 | 5.9% | 24.8% |
| Tower | .102 | .177 | 1.73 | 2.06 | 6.3% | 7.9% |
| Kitchen | .102 | .133 | 1.31 | 1.40 | 5.4% | 8.7% |
| Servants' hall | .104 | .200 | 1.93 | 2.54 | 6.5% | none |
| Bath | .106 | .221 | 2.08 | 2.71 | 5.9% | 7.1% |
| Armory | .158 | .272 | 1.72 | 2.18 | 5.3% | 6.3% (the slate: 4.2%) |
| Balcony | .085 | .185 | 2.18 | 2.33 | 6.7% | 12.8% |
| Passage | .062 | .067 | 1.08 | 1.08 | 6.9% | 7.3% |

- Stages 1 and 3 differ from stage 2 by .05 at most. By day, too, no floor and no thing he can use is below 5% (but for the slate, which I only measured by night). One weapon rack in the armory (`TM_ArmsRack4`) is darker by day than at night, 5.7 against 25%, because a lamp near it goes out by day; the same goes for the floor under the cellar's candle light, 30 against 68%. Stairs: 5.9% at least. One spot of 3088 on the floor, in the great hall at (-2479, 2616), came out at 4.6 to 4.8% in my quick look; the longer look of `tone.py` puts it above 5%. The branch does not touch it.
- The lamps of the great hall at night are untouched.
- Lights: at most 3 on a wall at home, 5 below, 7 on furniture, in all 64 mixtures of lit and unlit rooms, four stages, day and night, also in the merged tree. No light flickers. Day and night change only where he does not see it, or in the slow fade.
- Bed, fireside, long table: warm light wins by day too (fireside 2.69 against .34, seats at the table 1.76 against 1.57). Cold wins only at two servants' beds far from their fire.
- Both small boards in the armory: duty board 1.34 of light (before .37) and 27 to 31% bright from the first repairs on; chalk board .93. At stage 0 at night 5 to 6%.
- `full`, `solid`, `view`: clean. Nothing stands in anything, floats or blocks a path; all 80 seats, beds and chests can be reached. At most 0.92 million triangles and 447 draw calls.
- Frame rate: light passes over walls and furniture at stage 2 go down at night (585 to 529) and up by 8% by day (635 to 684).
- `tone.py` got stricter, not looser. The three lower marks by day are written down with true reasons.
- Text: all changed lines came with the review fixes and are already in version 3. Straight quotes, American spelling, no spoiler outside the game. One weak answer there: `house_texts.py`, about line 54, "What's it for?" gets "Not yet. I only like to know that it's there."
- Saves: no script, no item, no person is touched by what is left to merge.
- Two failures not of this branch: `house` (lives 19 and 47) is an old check that version 3 has mended; I ran all 48 lives in the merged tree, no failure. "Drift: 4 different answers" is mended in version 3 as well.
- Not run: `full` and `solid` on the merged tree (that needs a new build). Run both after the merge.

# Only the headset can say

- Whether daylight without a window (cellar, treasury, stillroom, smithy) feels like day or like a lamp nobody can find.
- Whether the kitchen's fire, whose light starts well in front of the hearth, looks like it comes from the fire, and how hard the edges of its pool are.
- Whether the round bright spot over the bedchamber's door bothers anybody.
- Whether 5 to 6% is really enough to see by in the headset, above all with the darker setting (4.2%).
- Whether lighting a room by day still feels like something.
