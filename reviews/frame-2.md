# Frame rate, second part: the review's findings

**Not finished. Stopped before the session limit.** Branch `claude/unfinished-frame`, worktree `frame`. All five findings are fixed in code. The view limits hold on the last build that was measured (19:43 to 19:48 UTC). One small change is newer than that build, the walking mesh has to be made again, and the final round of checks has not been run.

## Next steps, in this order

Work in `.claude/worktrees/frame`, with `S` and `P` set as in the task.

1. `$S/w/heavy.sh $P tools/props.py build` (only the duty board changed since the last build, under a minute)
2. `$S/w/heavy.sh $P tools/navmesh.py` (the mesh is from 15:12; since then a bust, a net, a stool's second place and a statue have moved)
3. `bash $S/w/plughere.sh`
4. `$S/w/q.sh frame walk castle full solid view annex house files`, then `$P checks/house.py ask`
5. Fix what they find, commit without "unfinished", push.

I had started steps 1 to 4 as one chain. It was still waiting for a free slot, so I stopped it. Nothing of mine is running.

## The worst views, counted honestly

Every corner of both floors of the hall every 20 units wherever a body fits, also with the head leaning out; a ball round each shape; everybody at home and a follower. 282,260 views. Full run of `checks/view.py` on the 19:43 build:

| Stage | Most triangles | Most draw calls |
|---|---|---|
| 0 | 702,295 | 383 |
| 1 | 789,971 | 420 |
| 2 | 974,588 | 474 |
| 3 | **984,623** at (-3805, 2956, 150), looking 135, up 28 | **484** at (-3577, 2952, 118), looking 150, up 28 |

The aim was 985,000 / 488, the limits are 1,000,000 / 500. The same count on the branch as it was reviewed gave 1,096,496 / 578. Triangles have almost nothing to spare below the aim: 377. To the limits it is 15,377 triangles and 16 draw calls for the twelve paintings and the three helps.

Two things the count can't promise:
- A person is still the guess of 30,000 triangles and 10 draw calls. At most 11 of them are in one view.
- What he hangs on his boards himself (up to 40 things) is not counted.

## The findings

| | Fixed in code | Still to do |
|---|---|---|
| **1** Things vanish at the hall's wall | Borders lie 8 units inside the walls, the passages match. The library passage reaches to x -1832. `sound()` fails for any origin within 2 units of a border, and no longer finds one, the older cases included | Nothing. The last run was clean |
| **2** Faces removed that can be seen | Random points on each triangle, large ones tried once for every 10 square units. The balcony is looked at from its real floor. `stamp()` contains all the functions | The ray test for holes (`$S/fr/seenholes.py`) on the final build |
| **3** Floor and walls on a switch | Collision is in an always-on piece of its own. `Put()` first switches everything on, then off | `checks/house.py ask` was not run |
| **4** View limits | See above | Run `view` again after the last build |
| **5** Looking through the hall's west wall | One flat outer wall with its openings, in the balcony's room | Nothing. Whether it looks right is for the headset |

The smaller ones:
- **6:** done. The lantern was moved and the limit is 3.2 again; the pairs that may touch are named; the night sky is recognized by its texture; the raid is tried at all four stages.
- **7:** partly run, see below.
- **8:** done.
- **10:** knife and fork at his own seat are Skyrim's loose ones again. All the others are still plain steel and part of the table.

## Found on the way

- **The branch had made the walls darker.** Simplifying them removed the bright corners in the middle of a wall: about 6% darker on average, the armory 9%. Fixed; now less than half a percent off.
- **Furniture melted together could be reached by more than the engine's seven lights,** and which ones it leaves out changes as he walks. `glow.py` now checks this, and the pieces are cut to fit.
- **Kitchen and servants' hall** were over their own limits (22 and 20 draw calls). They are inside them again. `reviews/places.md` lists the same as open: this solves it.
- **Things that stood in each other** (a bust, a net, a stool, a statue): moved, with the very lines from the places branch, so they merge.
- **The duty board** in the ruined armory is .048 bright and .050 is the least. It is older than this branch. The board's front now has corners away from its frame. By calculation it comes to about .056. **Not built, not measured.**
- **One spot of floor** was called dark at stage 0 because nine looks happened to fall badly (.047; with 600 looks it is .068). Where nine looks say dark, `tone.py` now takes 400. This changes a check, so please look at it: it can only clear a spot that is really light enough. **Not run yet.**
- **Somebody wrote a wrong picture into the shared build at 19:17:** `/home/user/skyrim-mod/build/png/tm_ember.png` and its `.dds` are much brighter than what the code makes. `tone` and `view` fail on it in every worktree that links there. I left the shared files alone and gave this worktree its own copies of `build/png` and `build/textures`, with the right one. To repair the shared ones, draw that texture again from the code.

## What can be seen, if one looks for it

Least noticeable first. None of it is inside the great hall.
1. The painted sea and sky are 17 flat strips round instead of 34.
2. The hill outside the bath's window: coarser snow, and the thinnest twigs bend once.
3. The icicles on the great walls beside the balcony have 5 sides instead of 7, on the lowest wall 3.

Not visible, but it has to be tried: **the oven's door, the recipe book and the servants' rota** are now drawn with their room, and what he presses is an invisible shape in the same place. That saves three draw calls. I expect the game to take it like any other thing one can press; nothing here can prove it.

## After the second review (`merge-frame-2.md`)

- **What he can see** is cut by the openings' real outlines now (`through` in `tools/rooms.py`), no longer by upright boxes round them. `checks/view.py` looks in 260,000 directions, up to 54 degrees upward in the hall, and everywhere along its far wall; then it proves itself: 410,000 straight lines from his eye to the first thing in the way, and whatever such a line meets has to be among what was counted.
- **Result:** at most 0.92 million triangles and 447 draw calls, with everybody at home and a follower. By the old boxes the same views come to as much as 1.07 million when he looks up at the vault. That the game cuts by the real outline is from memory, not from a document: the headset's frame time decides.
- **Found on the way, older than 3.0:** the long stair had solid side walls only in its middle. He could have stepped through. `checks/walk.py` asks now whether he can get anywhere outside the plan.
- A snowdrift reached through a wall, and a pair of small doors opened into the wall behind them: both moved.

## Checks, on the merged build (29 December, 22:45 to 23:10 UTC)

solid, full, view, castle, house, story, play, nights, odds, voice, files and the kitchen's and servants' own tests pass. annex passes after a fix that has nothing to do with this branch: when the house is full, the household takes turns now, so that nobody misses a whole evening's work. Tone: two boards are too dark at one stage, which the branch "places" mends.

## For the merge with places

- Lights and furniture meet there for the first time. If `glow.py` then says a piece of furniture has more than seven lights, `BLOCK` and `FEW` in `tools/dress.py` are the place.
- `checks/tone.py` and `checks/view.py` changed on both sides. Keep the stricter one of each.

## What only the headset can show

- Whether the oven's door, the recipe book and the rota can be pressed.
- Whether anything flickers at a door frame. If so, try `WIDE` 8 in `tools/rooms.py` first.
- What a person really costs: `tools/look.py cost` on the real PC.
- The balcony's outer wall, and the icicles from close by.
- The fires, chandeliers and garden leaves that the first part of this work made plainer.
