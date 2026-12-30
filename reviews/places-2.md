# The rooms' light: where it stands (branch `wt-places`, pushed as `claude/unfinished-places`)

Stopped on 29 December to save the session's limit. The full report is `places.md`; both files are in the branch and, the same, in the `v3` worktree. Nobody has reviewed this branch yet.

## Done

- `wt-review-fixes` and `wt-frame` merged in, as they were that morning (ee9fa75).
- Overlaps clean.
- Nothing he can use and no floor below .05 after dark at any stage.
- Daylight in every room; warm pools given back as far as the rule for the nights allows; the night of the great hall as it was.
- The lantern in the armory's corner burns with a light of its own.
- Built once more on the last state of the lights (9151ce5).

## Half done, with the next step

1. **`tone.py` on the last state.** It was killed twice for lack of memory: it runs two workers of about 4.5 GB each, and the machine has 16 GB for everybody. Next step, in the places worktree, about ten minutes, with one worker: `$S/w/heavy.sh /opt/tmvenv/bin/python $S/w/tone_one.py` (if the scratch folder is gone: replace the two `Pool(2)` with `Pool(1, maxtasksperchild=1)` for the run). It was clean at 938b643. What could still be found: too much or too little dark in the kitchen or the servants' hall, or the kitchen by day under its mark of 1.2 (I get 1.31 by the light sum).
2. **`walk_`, `full_`, `solid_`, `view_` on the last state.** Next step: `checks/run.py` with each of the four names. The last three were clean at 938b643 and only lights changed since; `walk_` I have no result for.
3. **A fresh reviewer**, then merge into `v3`. Expect conflicts in `tools/house_layout.py`, `checks/glow.py` and `tools/dress*.py` with the newer frame branch. After the merge add to `looks()` in `checks/try_score.py` that some light reaches the board at under .8 of its radius at stages 2 and 3.

A warning: if the machine runs out of memory in the middle of `tone.py`, one of its workers may be killed and the check then waits for ever and keeps one of the two places for heavy jobs. That happened to my own listing.

## Last numbers

**Both boards, by the lantern `TM_L_ArmsSeat` (radius 128, strength 2.6; stages 1 to 3):**

| Board | Place | Distance, as a share of the radius | Brightness after dark |
|---|---|---|---|
| Chalk board | (-2063, 1485, 788) | .67 to .68 | .044 before the lantern; about .10 now, worked out (+.06), **not measured** |
| Duty board | (-1972, 1487, 805) | .43 to .44 | .049 before; **.061** measured, stage 2 |

**The darkest after dark, measured on the last state:** things .050 / .053 / .054 / .053, floors .051 / .052 / .052 / .052 at stages 0 to 3.

**Night and day at stage 2, last state:** kitchen .104 / .135 (1.31 times), servants' hall .103 / .196 (1.91), armory .154 / .264 (1.72), great hall .123 / .239 (1.95). All rooms are in `places.md`.

**The heaviest view (938b643):** 997,273 triangles, 498 draw calls.

## Fails, and not from this branch

- Kitchen: 27 draw calls where its test allows 22; servants' hall: 21 or more pieces where it allows 20. Both come from the frame branch's smaller pieces.
- `try_household`, "Drift: 4 different answers": already fixed on `v3`.
- `tools_`: fixed on the PC tools' branch.
