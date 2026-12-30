# Servants and haunting: the change 56a1d61..503ac9a (TM_Household, TM_Servant, TM_Haunt, their tests)
Read in review2. "Run" = tried by me in a scratch copy with the simulator, short single runs. Line numbers are review2's.
Nothing critical: no lost save, item or stuck player found. The live build has moved on (TM_Slate, TM_Score, TM_Indoors), so my runs used the live scripts except these three files and TM_Folk (identical).

## Serious

### 1. Beyond 2600 units everything may appear in plain sight. Certain (run)
`TM_Folk.psc:345` (`Behind`: `If d > 2600 Return True`, before room, wall or angle is asked), used by `TM_Household.psc:190` (newcomer), `:269` (`Unseen`), `TM_Servant.psc:396` (jump to the goal) and the residents. Same in `TM_Haunt.psc:307`.
- The garden, its passage and the hall make one straight line about 3400 long. 9.7 % of the garden's floor, 8 % of the pool room and 4.6 % of the study room (ST) can see the meeting place from more than 2600. For task 21 (hall, -3108,2680) it is 11 % of the garden.
- Run: the player in the garden, looking straight at the meeting place (angle 0, clear line, 3082 units): the newcomer switches on in front of him. She stands in the good light on purpose.
- Run, `nobody_comes_or_goes` with an extra observer, seeds 1 to 8: residents are "put there" 7 times at 2764 to 3933 units, 4 to 43 degrees off the middle of his view, clear line. The test says PASSES each time.
- How much he notices at 40 m through the fog: only the game can show. The rule is broken either way.
- Smallest fix: in `Behind`, `If d < 800 False`; then for d > 2600 still ask `Abs(angle) > 75`, or `!Open(...)` first (the callers already do that). For `TM_Haunt.Unseen`: drop the 2600 line or add `Abs(angle) > 75` to it. Costs nothing in frequency worth having.

### 2. While he sits facing the fire, the household stops changing shifts. New with this change. Certain in the simulator (run), likely in the game
`TM_Household.psc:269`, `:279`, `:283`, `:291`.
- All eight beds are marked as visible from the whole hall (`BedSeen` errs toward yes: one spot in the hall is enough). So `Open` is always true there and only `Behind(bed)` is left, which wants more than 75 degrees. The servants' room lies behind the hearth wall: facing the fire is facing the beds, through solid stone.
- Run, player at (-2500,1842) facing the hearth from 10 to 21 o'clock (33 real minutes): at 13 to 15 o'clock Hem, Aslaug and Cinder are still up, standing by their beds; Tove and Tuck should be up and never rise; from 17 on Berrit, and later Halla and Drift, never rise either. With the old script in the same seat I compared one hour, 17: nobody late, only Cinder missing.
- At the long table facing south and in the hall turning about: only the usual delay (one game hour), a few longer.
- The same standstill happens in the kitchen (beds nearer than 800) and the whole time he is upstairs in the armory (`RoomOf` ignores height, so there he "is in" the kitchen, or in no room, and the beds are 700 to 900 off). Those two were already so before the change.
- It mends itself once he goes elsewhere. No crowd: the cap holds.
- Smallest fix, two parts:
  a) going to bed, `:291`: `ElseIf !s.Seen() && (s.There || Unseen(...))`. She stands at the bed; if she can't be seen, neither can the bed. This frees the places.
  b) getting up, `:283`: the sleeping figure is a real, enabled thing, so ask the game about it when it is in front of him: allow it also when `d > 800`, other room, `!s.Nap.IsDisabled()`, `Abs(angle) < 45` and `!PlayerRef.HasLOS(s.Nap)`. (Between 45 and 75 keep refusing.)
  c) if wanted, for the armory: in `Near` and `Behind`, he is in another room if the heights differ by more than 400 and he isn't in the hall.

### 3. The new tests pass with most of the bugs still in. Certain (run)
- **`house.py:302 nobody_comes_or_goes`** looks no further than 1350 units (`world.py`, `Ref.seen`) and forgives up to 24 changes at 790+ and 70+ degrees. Results with bugs put back:
  - the old `Unseen` in TM_Household (the original finding): seeds 1 and 2 both PASS.
  - `Behind` broken so that everything beyond 1350 counts as unseen: both PASS.
  - the complete old Household and Servant: fails for seed 1, only because two jumped at 506 and 522 units.
  - Its text says "nobody and no statue": the watchers' heads and the small things of TM_Haunt are not watched, only the guard's statue and the lady's shape. No newcomer ever comes in it, because everybody is set to "here".
  - Only 4 to 8 events happen per seed. Fix: record to 4000 units; fail anything with a clear line and less than 75 degrees at any distance; watch `TM_Head*`, `TM_Moved*`; run 6 seeds (3 s each).
- **`try_household.py arriving`** has him look straight at her spot every time (`s.look(b)`), so the "behind his back" way in is never used. The old script, without the place kept for the newcomer, passes it (seeds 1 and 31): "a newcomer always gets her place" is not tested. Fix: lady and guard present, everybody else up, then demand she is there within some minutes of him being out of the hall.
- **`try_household.py a_day`** draws the line at 900 in clear view, the script at 800 in another room. It passes with seed 31 and fails with seeds 1 and 7 on correct behavior (Halla goes at 875 and 885, behind him). It will go red by itself one day. Use one number in both.
- **`try_haunt.py`**: I took six rules out of TM_Haunt at once (own-room check, 120 degrees made 101, the eight quiet seconds, "overhead is overhead", 700 units round the great bed, high lamps out at the bell). All four reports stay OK. Its `walkabout` also skips anything beyond 2500, which is hole 1. The old line-of-sight bug it does catch.
  Fix: `quiet()` should stand in the kitchen, in the bedroom 500 from the great bed, and right after a line; `light()` should count lamps after the bell.
- `try_haunt.walkabout` calls `Turn` and `Shift` itself, so it cannot notice that they never come up on their own (see 4).

## Minor

### 4. Stone heads now hardly ever turn while he is at home. Certain for the arithmetic, estimate for his habits
`TM_Haunt.psc:257-268`, `:310`, `:316-332`. A refused attempt costs the whole pause (7 minutes by night, 15 by day, times 0.7 to 1.4). Before stage 2, four of the six heads it may pick aren't there at all; the first five small things not before stage 1.
Per real hour at home, spread over the rooms, facing anywhere (counted by dice, 20000 tries; checked with 3 simulated hours each):

| setting | sounds | heads, stage 0/1 | heads, stage 2+ | things, stage 1 | things, stage 2+ |
|---|---|---|---|---|---|
| gentle, night | 3 to 4 | 0 | 0 | 0 | 0 |
| normal, night | about 5 | 0.08 | 0.3 | 0.4 | 0.6 |
| normal, day | about 2.5 | 0.04 | 0.15 | 0.2 | 0.3 |
| strong, night | 8 to 12 | 0.2 | 0.8 | 0.9 | 1.5 |
| strong, day | about 6 | 0.1 | 0.4 | 0.45 | 0.7 |

So sounds are fine, things are rare but alive (and one or two always move when he goes out), a head turns once in 3 hours at best and once in 12 early on, in normal. If he only stays in the hall it is a quarter less.
Smallest fix: in `Notice`, start at a random head/thing and take the first that says True; if none does, `Wait = 20.0`. The rules for unseen stay as they are.

### 5. "Gentle" chosen while he is out of the house
`TM_Haunt.psc:425-438`, `:92`. Heads and doors are now only set straight in `Leave`. Set to gentle outside (the power works anywhere): the next homecoming can still have the door ajar and turned heads, and it stays so until he has gone out again. Certain, small. Fix: in `SetMuch`, `If Much == 0 && !Main.InBarrow()` call `Tame()`.

### 6. A servant can be left standing on a night if the bell rings while she is being switched on
`TM_Servant.psc:241-250`, `TM_Household.psc:283-285`, `:354-366`. `Quiet()` is asked before `Rise`. `Rise` sets Up, then `MoveTo` waits; if `Sleep_(True)` runs just then, it finds the body still disabled and leaves it, and `Rise` goes on and enables her: body on, Up False, all night. The new check at the top of the loop in `Enter` narrows this but doesn't close it. Rare (a fraction of a second), only the game can show; the self-check or the next bedtime mends it. Fix: last line of `Rise`: `If !Up` / `Body.DisableNoWait()`.

### 7. From a doorway he can hear steps in the very room he looks into
`TM_Haunt.psc:289`, `mine < 0` lets everything through. In the door of the hall, a sound point in the hall more than 1450 off is allowed. Rare. Fix: remember the last room that wasn't -1 and use that.

### 8. Bell cut into a greeting
`TM_Household.psc:394`: if the bell rings in the nine seconds after she has greeted him, she is "not hailed" again and introduces herself a second time next day. Fix: in `Bell`, `If Hailed && Fresh >= 0` then `Fresh = -1`.

### 9. Two idles in the same moment
`TM_Servant.psc:256-258`: `IdleForceDefaultState` and directly after it `OffsetStop`. Whether the second is taken while the first is still running, only the game can show. Worth one line in the headset test: does a servant who swept walk off with empty hands.

### 10. Everything now hangs on his heading
`Behind` (75 degrees) and `TM_Haunt.Unseen` (120) use `GetHeadingAngle`, which reads the player's body angle. From memory, in VR that follows the headset; I have not confirmed it. If it only follows the stick, turning round on his feet would make all of this wrong. Headset test: look at something, turn round bodily, check with `player.GetAngle Z` in the console.

## Clean, checked
- Angle maths: -180..180 with `Abs` is right everywhere; left/right of the heads fits their order. `Shift`'s third place: never lands on the same spot, for pairs and for the helmet that only turns.
- Cap: Most 5, less lady, less guard, less one for an absent newcomer. `<=` for her and `<` for the rest fit together, no deadlock; at most 6+2+5 = 13. Highest seen in my runs: 11 people, 4 servants.
- The newcomer does get in, but never while he is in the hall, the kitchen or the two north rooms, and seldom from the bedroom (15 %). It takes a walk to the south rooms, the baths or outside. A place is held for her that long, which is meant.
- Every task spot, bed and the meeting place lies inside a numbered room, so `Behind` can come true for all of them.
- `Left` only counting at the goal, with 180 seconds as a way out: nobody hangs. Mouths, `Trail`, `Stands`, `Fresh = -1`: no None or bad index found.
- Sounds: from every room at least one far point fits, also for steps overhead.
- The high lamps come back after a night, through `Enter`.

## Not looked at
The residents' own part of TM_Folk and TM_Resident (other reviewer), except where it shares `Behind`. Clothes. `coming_home`, `somebody_with_him`, `rank` in try_household.
