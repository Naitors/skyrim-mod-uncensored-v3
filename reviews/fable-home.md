# fable-home: the large fix 56a1d61 -> 503ac9a read as a whole (how the parts work together)

Reviewer: Fable, did not write it. Read by eye in `review2`; nothing run, nothing changed. Line numbers are `src/papyrus/` at 503ac9a.
I read `diff-home.md` and `diff-folk.md` only after my own pass. Where I reached the same finding on my own it says "also in diff-home/diff-folk"; I checked those against the code again. "New here" = not in the other reports.
Engine facts are my own memory unless stated: most native calls on a game object return on the next frame; `RegisterForSingleUpdate` replaces a pending one; an animatable image-space fade ends by itself.

**Merge: merge after these fixes** (1, 2, 3 below; 4 to 6 are small and safe to take in the same pass). No lost save, no lost item, no screen that stays dark, nobody switched off for good.

## Does it do the eight things?

| | Asked | Verdict |
|---|---|---|
| 1 | Nobody appears, vanishes or jumps where the player could notice | **Mostly.** Ordinary hours: yes (`Free`, `Near`, `Behind`, retry loop). Not on a load inside the house (finding 2), not at the call to the table (finding 1), not for new arrivals farther than 1500 units (finding 7). |
| 2 | One slow fade at home, at once after waiting or sleeping | **The plan yes, the timing probably not** (finding 1). After waiting and sleeping: yes. |
| 3 | Front door unbolts after every raid ending | **Yes.** Every way back to quiet reaches `Unbolt()`: won, lost, "nobody came", walked out (on coming back or wishing home), his lordship done, load. One old rare case shuts the player in for a while (finding 6). |
| 4 | The last night can't go on for ever | **Yes**, twice over: his time up carries over each fall (`Begin(True)`), and 40 minutes in one stretch ends it (`Enough`). Side effects: findings 5 and 9. |
| 5 | Walking out of a raid leaves nothing behind | **Yes** for an ordinary raid (`Rewind` -> `Nights.Clear`). Snow can stay through his lordship's walk (diff-home 11, confirmed, harmless). |
| 6 | Wall pieces pinned again now and then | **Yes**, every 25 s while in the house. Finding 8 is a rare race with the hand. |
| 7 | Haunting changes only unseen; far sounds never from his own room | **Yes** in the script. It now hangs on which way his body faces (`GetHeadingAngle`); whether that follows the headset only the game can show. Beyond 2600 units anything may change, also straight ahead (`TM_Haunt.psc:307`): too far to notice in my view. |
| 8 | Kitchen table never changes while he watches, unless he waited or slept | **Yes**, with one gap: a new day in plain view (finding 3) can set the long supper, and then the table is cleared without asking who watches (`TM_Kitchen.psc:158-161`). |

## Findings, worst first

### 1. Serious. The slow dusk and the call to the table land after the dark, in the light. Also in diff-home 1; confirmed.
`TM_Home.psc:312-314` (start of tick), `:367-371` (timer set at the end of the tick), `:842-854`, `:886-891`, `:1384-1387`; `tools/spec.py:129`.
The screen is black only from 4.2 s to 5.5 s after `NightFall.Apply()`. The 4.6 s wait is registered at the END of the tick that started the fade, after `Castle.Tick`, `TrySupper`, every later room's tick and, every 25 s, `Wall.Pin()` (up to 240 calls with a full wall). Then `Afresh()` runs a whole `Haunt.Dress()` before `Folk.ToTable()` moves eight people.
Steps: stay in the hall with a window in view past 19:00, or sit down at the head of the table with somebody still on her feet. The fade comes, lifts, and then the windows swap and the residents jump to their chairs one by one.
How sure: order certain; that it misses the black: likely; by how much only the game can show.
Smallest fix: (a) in `Sky()` and `BeginSupper()` register the 4.3 s wait first, then set `Falling`, then `Apply()`; and at lines 367-371 leave that timer alone when `Falling > 0` (no second `RegisterForSingleUpdate`). (b) in `InTheDark()` do `ToTable()`/`Supper` before `Afresh()`. (c) lengthen the black: `(.45,1),(.58,1)` -> `(.40,1),(.78,1)`.

### 2. Serious. Loading a save inside the house makes people jump in front of the player. Also in diff-home 4 and diff-folk 1; confirmed.
`TM_Home.psc:210` (`Folk.Settle(True)`), `TM_Folk.psc:458`; reached through `TM_PlayerAlias.psc:10-30` -> `Wake()` -> `Entered()`.
`abDark` skips every "could he see it" test unless her new place is within 280 units of him. It is right at the barrow's door and wrong on a load, where it runs seconds after the picture is back (after `Health.Check`, `Night.Wake`, `Dawn`, `Unbolt`, `Afresh`).
Steps: save in the hall while somebody is on her way or has wandered, load: she is moved at once. Before the change those in view walked.
How sure: path certain; visible: likely.
Smallest fix: `Wake()` calls `Entered(True)`, and line 210 becomes `Folk.Settle(!abLoaded)`.

### 3. Serious (rule 1 and 8). A new day now happens in plain view when he stays home a full day. Also in diff-home 5; confirmed, with one more consequence.
`TM_Home.psc:335-338`.
`Dawn(False)` used to come only with sleep, a night, or coming in. Now the tick calls it after 24 game hours at home. People are safe (`Settle` -> `Free`). Things are not: `Dress()` switches crumbs, brick stacks, chips, the bottle; `Resident.Dawn` relights; and if the dawn sets `Supper = 1`, the next kitchen look clears the table at once (`TM_Kitchen.psc:158-161` asks nobody).
How sure: certain by reading.
Smallest fix: only when he can't see it: add `&& !InWing() && !Main.Occupied()` to line 335; a day spent wholly in the house then gets its dawn at the next sleep or homecoming, or, as diff-home suggests, inside `InTheDark()` once the black is long enough (finding 1).

### 4. Minor. `Falling` and `Calling` outlive a departure. Also in diff-home 8; confirmed.
`TM_Home.psc:227-237`, `:307-309`. Sit down, candles dip, wish away inside 4.6 s: on the next visit everybody is put at the table one second after he comes in. Called off after two minutes; nothing lost.
Fix: `Falling = 0` and `Calling = False` in `Left_()`; `Calling = False` in `Wake()`.

### 5. Minor. His lordship can start a later night already worn out. Also in diff-home 12; confirmed.
`TM_Lord.psc:62-72`, `TM_Night.psc:494`, `:1136`, `:1206`. `UpFor` is only zeroed at the end of phase 5. Leave the barrow during the 22 s before that (only by being carried off) and `Resume(6)` -> `Begin(True)` uses the figure from an earlier night: over 840 he lies down at once.
Fix: zero it in `StartLastDark()` (one line in a small `Lord` function).

### 6. Minor, rare, older than the change. Wishing home with his lordship pending shuts the player in the dark house. In diff-home 13; I checked the path.
`TM_Home.psc:1236-1240`, `TM_Main.psc:366-373`, `:382-385`. `WishHome` sees phase 0, walks him to the hall; `Enter()` -> `PickUp()` starts phase 6, `Entered()` -> `Bell()` bolts the door behind him. It ends by itself when his lordship is done (up to 14 minutes of his time).
Fix: line 1238 `If Night.Phase != 0 || Main.LordPending`.

### 7. Minor. Arrivals may still appear in the open beyond 1500 units. Old line, not touched by the change. Also in diff-folk 8; confirmed.
`TM_Folk.psc:375`. Fix: `|| Behind(spot)` in place of the distance test.

### 8. Minor. New here. The 25-second pinning can catch a piece in the moment it is taken off the wall.
`TM_Display.psc:180-193`, `:119-129`; `TM_Home.psc:354-358`.
`Pin()` reads `Things[i]` several times across frames. HIGGS tells the script about a grab a moment later (`TM_Hands.psc:90-97`); `Grabbed` clears the slot and frees the piece. If that falls between `Pin`'s test and its `SetMotionType(4)`, the piece in his hand is frozen again and is no longer on the list, so nothing ever frees it: let go, and it hangs in the air until he takes it into his pack. Before, pinning only ran on coming in, so this could not meet a hand.
Steps: full wall, take a piece down just as the pass reaches it. A few frames every 25 s.
How sure: certain by reading that the window exists; rare. If a grab event is ever missed altogether (hands not running), the piece is pulled back to the wall every 25 s: only the game can show.
Fix: in `Pin()`, `ObjectReference it = Things[i]`, work on `it`, and before `SetMotionType(4)` and before `SetPosition` ask `Things[i] == it`.

### 9. Minor. New here. More things now wait for "nobody is speaking", and that counter has no watchdog.
`TM_Voice.psc:160-173`, `:210-232`, `:253-276`. Used as a gate by `TM_Folk.psc:578` (hour change), `:603` (wander), `TM_Home.psc:860` (dusk and supper), `TM_Haunt.psc:189`, `TM_Resident.psc:871`, `TM_Servant.psc:462`.
The count-down lives on one chain of single updates. If one is ever lost while a line is counted, `Speaking()` stays above 0: nobody changes place with the hour, no dusk, no supper call, no haunting, no answer to a touch, until the next load (`Hush` mends it). The night script has a heartbeat guard for this very reason (`TM_Night.psc:392`); this has none.
How sure: path certain; that an update is ever lost: only the game can show. Heals on load, so not a save breaker.
Fix: in `Speaking()`: `If Counting` and `Utility.GetCurrentRealTime() - Counted` is more than 5 s or negative, `RegisterForSingleUpdate(TICK)`. And `UnregisterForUpdate()` first in `Hush()` (diff-folk 5).

### 10. Minor. Note for the owner, not a bug: the last night is easier after each fall than it was.
`TM_Night.psc:494`, `:1008`, `TM_Lord.psc:134`, `:234`. With `Begin(True)` his time up is kept, so after a fall he comes back slower (past 9 minutes) and gives up sooner (14 minutes in all, however often the player fell). That is what makes goal 4 true. Other raids are untouched. If "raids keep their difficulty" is meant to cover this night as well, keep `Begin(True)` only in `Resume` and rely on `Enough()`.

### 11. Minor. `OnMenuClose` skips two guards. First half also in diff-home 10.
`TM_PlayerAlias.psc:39-45`. No `Step >= 1`, and `Haunt.Air(True)` snaps the fog even when the wait menu was closed without waiting. Fix: call `h.Afresh()` only if game time moved by more than 0.04 since the menu opened (note the time in `OnMenuOpen`), else nothing.

## How the parts sit together: looked at and in order
- Bell against the new retry loop (`TM_Folk.psc:582-589`): `Night.Begin` sets the phase, then runs the long self-check, then `Home.Bell`. A folk tick still under way is done by then, so nobody is switched back on during a raid. After the raid `Bell()` leaves them off and not hidden, which is exactly what `Out()` and `Settle` pick up. Nobody stays off: the loop asks again every 2 s.
- Only `Resident.Bell` leaves somebody off without `Hidden_` (`TM_Resident.psc:583`), so the loop cannot wake a statue, the lady in the ice, or a spare face.
- Supper states: `Supper` 2 always falls back to 1 on leaving, bell, load, `Settle`, and after two minutes alone. `Sitting`, `ChatNow`, `Order_` are cleared with it. No way to be left at 2 with nobody ticking.
- Load in the middle: `Falling`, `Coming`, `DawnBusy`, `Working`, `Running` are cleared in `Wake()`; the fade ends by itself (animatable, 9.4 s); `Sky()` handles a clock that runs backward. `Rested`, `Looked`, `SkyAt`, `Again`, the moved corner marker are plain saved values and consistent after a load.
- Walking out of a raid: the house stays "shut" until he is back, so mending, arrivals and the haunting's change of scene wait for the next homecoming. Nothing is lost, only later.
- Staff: the place kept for the newcomer never raises the number up at once above the old limit (`TM_Household.psc:96-99`, `:190`, `:283`); coming in places nobody in sight.
- Items: nothing in the change moves, deletes or resets an item. The sorter's new pantry list only chooses another chest.
- Frame rate: nothing new runs per frame. Script time added per 2 s tick: about 8 calls in `Folk.Tick`, up to 60 in `AnyNear` only while the long supper is pending and the seats are out of view, and `Wall.Pin` every 25 s (6 calls per hung piece). That delays the house's own tick by up to 2 to 3 s once in 25 s with a full wall; it is what hurts finding 1 and nothing else.

## Not looked at
`TM_Voice` lending of voices (diff-folk 4), `checks/` and the simulator changes, `TM_Sort` beyond the pantry line, the guard and lady scripts beyond the bell, anything in `build/`.
