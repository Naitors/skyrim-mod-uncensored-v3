VERDICT: merge after fixing 2 things (1 and 2 below; both are a few lines in `TM_Indoors.psc` and its test). 3 is an old fault in a shared script that this help will show him more often. The rest is small.

Read: branch `wt-indoors` f4a4e89 (base 5a92962) against branch review-fixes c85919a. Nothing was run, as told, so nothing here says the tests pass on the merged scripts. Paths are the merged ones; line numbers of `TM_Indoors.psc` and `try_indoors.py` are the branch's, all others are review-fixes'.

**No lost save, lost item, stuck player or stranded person found.** It does what was asked. (SPOILERS below.)

## To fix before the merge

### 1. The refusals reach through the whole castle, and take away the way back he has today (serious, small fix)
`TM_Indoors.psc:22`: `H.Supper == 2 || H.Folk.AtTable() || H.Folk.AnyMoment() || SpokenTo()`. Only the last of the four asks where he is. The help is on by default, and until now `WishInside` refused none of these, so "Back to where you were" gets worse with it, not better. A bell pull goes on working all the while.

**a) The table that waits. Certain in the code, rare in play, but without an end.**
1. The one supper is laid (`Supper = 1`, `TM_Home.psc:566`).
2. `TrySupper` (`:1424`) seats everybody as soon as he is within 1400 of the fireside, in a room that can't see the seats, with nobody near. With today's floor plan only the passage `MC` behind the bedchamber fits (I checked all 30 rooms in `Rooms`/`Bits`/`SeenSeats`); other openings may change that.
3. `Sitting` is now True and stays True. It goes off only when he takes the chair and it is over, comes in anew, sleeps into another day or loads (`TM_Folk.psc:95, 471, 505`). The two-minute limit (`:1055`) counts only for `Supper == 2`.
4. Until then every raising, from the tower to the bath, gets "Somebody here isn't finished with you", also for the way back.

**b) A moment he doesn't feel like. Certain, and commoner.** The builder's report says that a moment "lets go when he walks away". In numbers (`TM_Resident.psc:1019-1023`): not before he is over 1500 units (21 m) from the spot *and* 90 s have gone by, or for the second half 1200 units and 20 s. The hall is 1680 by 2250, so he can cross most of it and the candle stays deaf.

**Smallest fix.** Ask for nearness, as `SpokenTo` does:
- Supper: `H.Supper == 2 && H.PlayerRef.GetDistance(H.Folk.Seats[0]) < 1300.0`, the same 1300 as `TickSupper`. Drop `AtTable()`: with `Supper == 1` nothing has begun, and a bell pull works then too.
- Moments: instead of `AnyMoment()`, a loop over `H.Folk.People`: `Moment != 0` and he is within about 900 of `Lead` or of her. Leaving loses nothing: `LetGo` keeps the moment for another time, and `Rest_` does the same when he leaves the barrow.

**The test holds the fault in place.** `try_indoors.py:78` sets `v_sitting = True` with no supper on, a state the game never has, and demands a refusal. `:77` tries moments only right beside her. This is a rule that changes, not a check made looser. New questions: `Supper = 1` and everybody seated, he is up in the tower, and both roads work; a moment open and he is 1000 away, and both roads work; beside her, still refused.

### 2. It offers the whole castle before he has lit the hearth (minor harm, one line)
Certain in the code. `InWing()` is True as soon as the plaster is down (`Step == 2`). The hall is dark, and taking the candle in hand for light is the natural thing to do there. He has no way back yet (the wish home needs `Step >= 3`: `AskWish`, `TM_Home.psc:1270`). So `Pull` runs at once: the wire sounds at his own ear, and a box lists his bed, the gold, the armory, the stars, the garden and the bath. That gives away the discoveries of the next evenings and lets him jump into them. The bell pulls hang there at that hour as well, but he has to find one and pull it.
**Fix:** `If !Helps || H.Step < 3` in `Wished()`, as with the wish home. Then it does there what it did before.
**Test:** nothing tries `Step == 2`; every question starts from `house.full()`. One question: plaster down, hearth cold, candle up: no box, no sound.

## Shared, old, and shown more often now

### 3. Raising the candle brings back the story's first task (certain in the code; whether the headset shows it, only the game can say)
`TM_Main.psc:268`: `ElseIf Goal == 0` then `SetGoal(10)`. When the story is over `Goal` is 0 (`:1451`), and after every raid it is 0 again (`:1234`). The house only opens at stage 100. So the first raising after each raid calls `SetObjectiveDisplayed(10, True, True)`: "Hold the Warden's Candle and wish to be at work"; and the next raid ticks it off again. It happens before the question of where he is, so indoors too. The quest is flagged complete at stage 100, and whether the game still prints objectives of such a quest I don't know. It is not this branch's fault, but he will raise the candle indoors far more often now.
**Fix, in the shared script:** `ElseIf Goal == 0 && Stage < 20`. **Test:** at stage 100 raise it, and `w.goals` stays as it was.

## Small

### 4. In the middle of a drill (likely harmless; only the game can show)
Nothing asks for `H.Folk.Guard.Drilling`. The game puts the last left-hand item back by itself when somebody changes from a bow to a one-handed weapon (my memory, and a forum post says it of shields; not documented). If the candle was that item, `OnObjectEquipped` fires and a box opens that he didn't ask for, on the one floor where he changes weapons. Leaving by mistake costs him the round, and with the score help a round is worth something. It isn't new outdoors: the old box there hangs on the same event.
**Fix if wanted:** `|| H.Folk.Guard.Drilling > 0` in line 22 (then `drills_and_missing_things` has to change). At least a line in the headset test: candle in the left hand, bow, then sword.

### 5. "Somebody is speaking" only holds with voices made on the PC
Without voice files `Speaking()` is always 0, so as delivered the box opens over a line he is still reading. The builder says so. The haunting already has a way to ask (`Voice.SaidAt`, `TM_Haunt.psc:199`). A bell pull doesn't ask either: leave it, unless the rule was meant for the plain version too.

### 6. From a chair he can't get at the settings either
Line 19 comes before every box, and "A word with the house itself" moves nobody. If he should be able to set the house from his armchair, let the seat refuse only the two roads.

## Against the newer scripts: everything it uses still fits
- All 27 properties and functions it uses (TM_Annex, Home, Folk, Castle, Night, Switch, Main, Walk, Voice) are there with the same names and types. `Main.Wish`, `WishInside`, `Pull` and `AskWhere` are unchanged, letter for letter.
- **Voices:** `Speaking()` now restarts its own clock when it has been lost. That helps here: a voice that never ends can no longer lock the candle.
- **Darkness (`Fall`):** if he raises it while the light changes, he arrives in the dark. If he goes back outside, `Left_` clears it, and the new day comes when he next walks in.
- **Walk:** ways 2 and 5 behave as before; only 3 changed.

## Merging
- **`data/formids.json` merges without a conflict and is wrong.** This branch gives 11518 to `TM_IndoorsMenu`, the slate gives it to `TM_SlateBase`, the score to `TM_S_scoremark1`. `Program.cs:24-27` looks for double names, not double numbers. Keep the integration's file and let the build give the number.
- `checks/house.py` merges cleanly (tried on copies). Keep the "SHARED" line in `wishing_home_and_back`: without it that question takes the wrong button. `help-indoors.md` says there is no such commit; there is one, and it is right.
- Run `checks/try_indoors.py` and all house questions on the merged scripts. The house results are missing in the builder's report. The test has never met the new scripts.
- `refused` and `the_way_back` count *every* line shown. Should one fail with somebody's greeting in "told", that is the test listening to the others. `h.ours()` in the same file is meant for it.

## Looked at and clean
- **Raids:** `Night.Begin` (`TM_Night.psc:323`) refuses while he is on the house side, and the candle only works there. So no bell can go while one of its boxes is open or he is on his way inside. Raids are untouched.
- **Where he lands:** only the nine bell-pull spots or the place of his last wish. All nine count as inside the house, and all exist as soon as the plaster is down. The bricked-up bedchamber is refused by `Pull` itself.
- **Way back:** `ReturnSpot` is set at every wish from outside, so it can't be an old one. `CanGoBack` is cleared only when he really goes, after the last look at `Moving`. The bowls clear it.
- **Hands and controls:** it locks nothing, equips nothing, removes nothing.
- **Two boxes at once:** `Moving` and `Occupied()` are asked first. Scenes of the other mod count as occupied.
- **Loads:** no save can be made while a box is open. On the way the walk finishes after the load, with the way back already used up, as it should be.
- **Follower:** left to the game, exactly as at a bell pull. Whether she follows on the way back, only the headset can show.
- **Water:** the bath notices he is gone at its next look; what he had from it stays.
- **Switched off:** `Wished()` returns False on its first line, and `WishInside` goes on as before. Only its line under "Small helps..." is left, which he needs to switch it on again.
- **Save and frame rate:** one bool; no array, no timer, nothing drawn, nobody up.

## Would the tests really catch it?
Good: every bell pull from every room, side by side with a real pull, and "off" against "never there". Not covered:
- what is under 1, 2 and 3;
- the "fifteen bells" ring with him in the house, which the game never does. They do no harm, and prove little; what protects him is `TM_Night.psc:323`, and `house.not_with_him_inside` already holds that line;
- the "follower" is a figure that never follows, so that question only shows that the script leaves her alone;
- no question runs with script lag, though `house.full(lag=…)` can.
