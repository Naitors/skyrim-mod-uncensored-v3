# New tests: kitchen, basket, bath (agent test-kitchen)

Seven new cases, all run against the real scripts. Five pass as the scripts are. Two fail because a script is wrong (1 and 2 below); with the two small fixes they pass. One old test, `hours()`, fails since today and needs two words changed (4 below).

## Scripts that are wrong

### 1. The great supper appears before the player's eyes, and the laid evening table vanishes (serious, but it can happen once per game)
`src/papyrus/TM_Home.psc:335` (OnUpdate, "he has been here since yesterday"), then `TM_Kitchen.psc:158` (`If Taken()` puts the meal away without asking `Watched()`). Reproduced with `dayturn()`.
- When: all six are home, the vigil is won (or more than 12 days since the last arrival), the player has been in the house a full game day without sleeping, and stands in the great hall at that moment. `Dawn` sets `Supper = 1` and dresses the house: the evening meal goes and the great supper stands there, in full light, 500 units in front of him.
- Smallest fix, in that one line: add `&& !Folk.Open(SeenSeats)`. The new day then waits until he steps out of sight of the seats. Coming home and sleeping have their own calls to `Dawn` and are not touched.
- Tried in a copy: the case passes, and two whole simulated lives (`house.life`, seeds 1 and 3) stay fine. I did not run the rest of `house.py`.

### 2. A loaf on the sill that nobody can take (minor, very rare)
`src/papyrus/TM_Kitchen.psc`, `TakeBake`. The `Busy` guard added today closes the ordinary case. One gap is left: a save made in the very frame he takes the loaf. On loading, `Setup` clears `Busy`, and a `Look` can run while the old press is still waiting inside `Sill(False)`. Reproduced only by forcing that order (`between()`); I can't say how often the game would do it.
- Nothing is lost or doubled. But the taken bake lies on the sill again, can't be picked up, and hides the next one until another load puts it right.
- Smallest fix: settle everything before the game is asked for anything. Replace `Sill(False)`, `Baking = -1`, `Done = False` by
  ```
  	Baking = -1
  	Done = False
  	OnSill = False
  	Bakes[aiWhich].DisableNoWait()
  ```

### 3. After waiting, the old meal is there for up to 2 more seconds, then changes in view (minor)
`src/papyrus/TM_PlayerAlias.psc:43`. The windows are told when the wait menu closes, the kitchen only at the next tick of the house. Measured: up to 2.0 s, over 90 waits.
- Smallest fix: `h.Tell(6, 0.0)` after `h.Sky()`. Measured after that: 0.0 s. It calls `Dress` in every later room too, which `TM_Annex` describes as safe at any time.
- `waited()` allows 2.6 s, so it passes with and without this.

## A test that is out of date

### 4. `hours()` in `checks/try_kitchen.py` fails today: "from 7.5 to 8.5 it changed before his eyes"
The script is right, the test is not. It moves the clock by a whole hour in one jump, which now counts as waiting. And it walks him about without turning his head, while the player now has a view cone. Two changes:
- `s.at('TM_HeadSeat', 0); clock(s, b); s.run(12);` becomes `s.at('TM_HeadSeat', 0); creep(s, b - a);`
- `go(s, PLACES[s.r.randrange(len(PLACES))]); s.run(2.4)` becomes `go(s, PLACES[s.r.randrange(len(PLACES))]); s.look('TM_Meal1'); s.run(2.4)`

## How to paste them in
Folder: `/tmp/claude-0/s/307969720112/scratchpad/tests-kb/`
- `new_kitchen.py`: everything between the two marker lines goes into `checks/try_kitchen.py` between `hours()` and `never()`. In `report()`, after `('meals by the hour', hours),` add
  `('waiting at the table', waited), ('standing at the table', unwaited), ('the day turns at the table', dayturn), ('the oven, exactly once', once), ('a load in the middle of taking it', between), ('the basket', basket),`
- `new_bath.py`: goes into `checks/try_bath.py` between `rest()` and `report()`. In `report()`, after `('a rest', rest)` add `, ('the middle of a rest', middle)`.
- Already pasted, with the two changes of point 4: `pasted_try_kitchen.py`, `pasted_try_bath.py`. If the two files in `checks/` haven't changed since 12:50 UTC, copy these over them.
- `mH/` is a copy with all three script fixes; there everything passes. Run there: `cd .../tests-kb/mH && /opt/tmvenv/bin/python checks/try_kitchen.py` (about 35 s), `checks/try_bath.py` (about 7 s).

## What each case does, and whether it can fail
| Case | What it tries | Scripts as they are | Made to fail by |
|---|---|---|---|
| `waited` | 90 waits and sleeps of 1 to 24 hours with the table in view: what that hour asks for is there, it stays, and gives one plate | ok | taking out `later` |
| `unwaited` | 44 places near the table facing away, 136 across the hall facing it: the script must know he would notice. Then 12 times 16 hours of standing there, some with loads and presses | ok | the old 420 rule; a threshold of 0.005 for "has waited" |
| `dayturn` | the day turns while he stands at the laid table | **fails**, see 1 | |
| `once` | 120 bakes, 8 ways of pressing twice (load between, leaving, the clock looking in), also with slow scripts, for putting in and taking out | ok | taking out the `Busy` guards: 6 came out, not 3 |
| `between` | a load in the very middle of taking it | **fails**, see 2 | |
| `basket` | all 115 ingredients the build knows and the oven's fresh food; the pantry handing over and taking back; the stillroom still bricked up, then lit | ok | taking out `Pantry` |
| `middle` (bath) | a load, two loads, a journey, a bell, a wait, a sleep, one step out, the other water, each in the middle of a rest and after it, in both waters, also with slow scripts; then 400 things in any order | ok | no `DispelSpell`; no `Dry()` in `Quiet()`; no `Had` |

The basket sends 4 of the 115 to the food chest: wheat, salt, chicken's egg, garlic. That is all of `Dry`, plus garlic.

## Limits
- The live build changed at 12:49 and no longer fits `review2` (it names `TM_Slate`). I took one snapshot of the live scripts, tools and build at 12:49:53. `TM_Kitchen`, `TM_Sort`, `TM_Bath`, `TM_Folk` and `TM_PlayerAlias` in it are identical to `review2`; `TM_Home` is newer. Line numbers above are those of `review2`.
- The bath case keeps its own count of running effects from the records' durations. That the game itself ends them, only the game can show.
- The simulator treats the seat markers as visible. Whether the game's line of sight works on markers that draw nothing is still open (point 6 in `bath-kitchen.md`). It only matters farther than 600 units from every seat.
- Across the hall and facing away, the meal may still change behind his back. That is how the task words the rule, and I left it.
- Not looked at: waiting while a resident's own moment is running.
