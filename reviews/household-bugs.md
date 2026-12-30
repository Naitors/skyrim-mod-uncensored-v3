# household-bugs: script bug hunt, the household

SPOILERS (names the servants). Line numbers are those of the review copy (db4fa74). Nothing was run except short read-only look-ups in `build/spec.json`.

**Critical: none found.** Nothing here can cost a save, an item, or leave the player stuck.

## Serious

### 1. Servants can vanish, or jump away, in the room the player is standing in, as soon as he looks the other way
`TM_Servant.psc:355-357` (`Seen`), `:343-344` (the jump), `TM_Household.psc:258-261` (`Unseen`), `:282-283` (off to bed), `:357-361` (`Enter`), `:186`

"Not seen" means: more than 420 units away and `PlayerRef.HasLOS()` says no. In the real game, `HasLOS` called on the **player** also says no for anything outside the camera's view, even with nothing in between. The simulator gives him eyes all round (`checks/world.py:232`), so `try_household.py` a_day (gone/there "all at once", "jumps") cannot see this.

What happens:
- End of a shift (13, 14, 19, 21, 23 h and so on). He sits in the hall, she is 450 units away. First turn: she is sent to bed, `Going = True`. Next turn, about 8 seconds later: he happens to be facing the other way, and her bed is more than 900 units off behind walls (true from nearly the whole hall: 940 and more from `TM_HomeSpot`), so line 282 is true and she is switched off **in the middle of the hall**. He turns back and she is gone. She does not have to be anywhere near her bed.
- A long walk. After 50 seconds under way she is moved to her goal if he isn't looking at that moment (line 343). For Drift this is routine, not a rescue: she walks at 56 percent (45 units a second by the simulator's own walking figure), and the straight line between her bed or the hall and her work is 2400 to 2900 units, so 54 to 65 seconds before any detour through doors.

It is never within 420 units, so it isn't sudden near him, but it breaks "nobody ever sees them come or go", and in a headset one looks round all the time.

A second half of the same thing: `HasLOS` is also asked of bare markers (`Bed`, `Meet`, `TaskAt`, `Goal`). The project's own note at `TM_Folk.psc:304` doubts that the game knows about those. If it always answers no for them, `Unseen()` is true for any spot over 900 units away in full view, and somebody can appear at the far end of the hall while he looks at the spot.

Sure? The code path: certain. The camera rule: likely (stated in the Creation Kit notes for HasLOS as mirrored by papyrus.bellcube.dev, seen through a search result; the page itself could not be opened; also my own memory). Markers: only the game can show.

Smallest fix, using what is already there: `Folk.RoomOf(x)` says which part of the place somebody is in. Never let anybody come, go or jump in the part he is in himself.
- `Seen()`: also true if `Folk.RoomOf(Body) >= 0` and equal to `Folk.RoomOf(PlayerRef)`. Then she really walks out of the room before she goes.
- The "far and not in sight" way out in `Unseen()` (`:260`) and for `Meet` (`:186`), and the jump in `Work()` (`:343`): only if `RoomOf(the spot) != RoomOf(PlayerRef)` as well.
- Do **not** simply drop that way out and rely on `Open()` alone: every `BedSeen` includes the hall (I decoded all eight), so with him in the hall nobody could get up or go to bed any more.
- In the simulator, let `m_haslos` say no for the player beyond about 55 degrees to either side, at least in this test.

### 2. A new servant cannot appear in the evening once the household is nearly full, and she holds up everybody after her
`TM_Household.psc:183-192` with `:87-97` and `:104-116`

`Newcomer` waits for `HowManyUp() < MostNow()`, but nothing makes room for her: `Spare()` only sends somebody to bed when there are **more** than `MostNow()`. Worked out from the shifts in the built spec and the hours of the lady and the guard, with the other seven here:

| who is new | hours at which she can't appear (lady and guard both here) | with the lady only |
|---|---|---|
| Drift, Halla | 7-11, 17-21 | 11, 17-18 (Drift 17-20) |
| Tove, Tuck | 7-11, 19-22 | Tove 11, 21-22; Tuck 19-22 |
| Berrit | 7-11, 19-21 | 11 |
| Hem, Aslaug | 11, 17-22 | 17-22 |
| Cinder | 11, 19-21 | none |

Somebody who comes home in the evening never meets the last ones. While one waits, `Dawn()` returns at line 160, so no other can come either. Not lost, but "each arrival gets a short moment I can see" may not happen for many visits, with nothing to tell him why.
The test passes because it tries 8, 11, 15, 18 and 21 h by chance over 46 days.

Certain, from the code and the data. Smallest fix: keep a place free for her. In `MostNow()`, before `Return`: `If Fresh >= 0 && !Staff[Fresh].Up` then `n -= 1`; and in `Newcomer` line 186 `HowManyUp() <= MostNow()`. `Spare()` then sends one to bed by itself.

### 3. They do their work facing whichever way they happened to arrive
`tools/annex_household.py:88`: `k.P(f'TM_SrvGo{i}', k.X, ...)`

`TM_SrvGo0..7` is the marker their packages walk to, moved from task to task. It is a plain XMarker (`00003B`). Every other walking target of the residents and the older staff is an XMarkerHeading (`000034`; I counted 85 against these 8). In the game a person who arrives at an XMarkerHeading turns to its arrow; a plain XMarker gives no direction. So the carefully worked out headings in `TASKS` are lost whenever she walks there: stirring with her back to the pot, wiping the air, cupping a candle that is behind her, standing with her face to the wall. It is right only when she was put there out of sight.
The simulator turns people for any kind of marker (`checks/world.py`, `live`: `elif d > 0: a.h = g.h`).

Record difference: certain. Effect: likely (forum sources agree on the XMarkerHeading behaviour, and it matches my memory). Fix: `k.XH` instead of `k.X` on that line. One letter.

### 4. Nothing ends most of her work animations before she walks off
`TM_Servant.psc:215-217`

`Send` plays only `Still`, which is `OffsetStop`. That ends the carried things (3 basket, 4 tray, 6 bucket). The others are full-body loops: 1 `IdleLooseSweepingStart`, 2 `BarCounterWipe`, 5 `IdleWarmHandsStanding`, 7 `IdleLookAround`, 9, 10 `IdleHandsBehindBack`, 11 `IdleStudy`. Those are ended in the base game with `IdleForceDefaultState` or `IdleStop_Loose`. If walking does not break the loop by itself, she glides through the hall still sweeping, broom in hand, until the cell is loaded again.

Only the game can show (modders report both outcomes). Cheap insurance, everything is already in the array: in `Send`, if `Doing` is not 0, 3, 4, 6 or 8 and `Body.GetSitState() == 0`, first `Body.PlayIdle(Does[0])`. `TM_Resident` never stops her idles either, so if the residents walk normally on the PC, this is fine too. Worth one line in PC-FINISH.md.

### 5. Cinder may not answer at all when she is pressed
`tools/annex_household.py:110-111`, `data/house.json:21` (race `AtronachFlameRace`)

`OnActivate` (`TM_Servant.psc:406`) needs the game to accept her as something one can press. For living creatures that depends on the race's "Allow PC Dialogue" setting, which as far as I remember the atronach races don't have. Then there is no name under the crosshair, no event, and four of her five lines can never be read. The goat in the older part is an activator, so there is no earlier case in the mod that proves a creature works. The simulator fires `onactivate` for anybody.

Only the game can show. Put it on the PC list ("press Cinder; does she answer?"). If not: a race of our own, copied from hers with that box ticked, and her record without the Traits template. While the race is open in xEdit, also check its Actor Effects: UESP lists a flame cloak of 10 points a second for opponents in reach. She doesn't inherit the template's spells (only Traits), so it matters only if it sits on the race.

## Minor

6. **The line for the morning after a raid is gone by the morning.** `TM_Household.psc:392-398`, `TM_Home.psc:467-477`. The raid's end calls `Dawn(True)`, and `TellAt = Dawns`. He goes to bed for 8 hours; `OnSleepStop` makes it another dawn (0.333 of a day), `Dawns` is one more, and `TellAt[k] == H.Dawns` is false. So "You'll be stiff this morning" can only be heard in the minutes before he sleeps, never after. The same if he goes out and comes home the next day. Certain; no test looks at it (`try_household.py` only sets it to 0). Fix: `TellAt[k] > 0 && H.Dawns - TellAt[k] <= 1`, still set to 0 once said.

7. **14 people instead of 13 between 19 and 22 h.** `TM_Household.psc:348`: `Enter` fills up to `Most` (5), not `MostNow()`. From 19 to 22 h four are on duty and only three are allowed, because lady and guard are both about: six residents, those two, four servants and his two followers make 14. The spare one is sent to bed on her next turn, but it happens at every arrival, load and raid's end in those hours, and she may still be crossing the hall a minute later. Certain (counted for each hour; at all others it is 13 or fewer). The test never calls `Enter` at those hours with followers. Fix: `n < MostNow()`.

8. **The sewn ones can stop dead in a doorway.** `TM_Servant.psc:269-275`. `Hold(5.0)` starts wherever she is when he looks at her, and doorways are part of her way. Counted in steps of 2 seconds or more it lasts 6 to 8 seconds, she is a ghost nobody can push, and the doorway is 96 wide. The candlestick bow (`:276-288`, 3.5 s) can do the same near a door. The test for doorways only looks when `There` is true. Certain in the code; how much it is in the way, only the game can show. Fix: in both, also want `HH.H.Folk.RoomOf(Body) >= 0` (it is -1 in a doorway).

9. **A newcomer pressed before she has been "seen" does nothing at all.** `TM_Household.psc:202-203` and `:405-408`. The greeting needs him between 280 and 900 units away, on camera, at the moment of a tick (about every 2 to 3 seconds). Somebody running covers those 620 units in about 2 seconds, or comes round a corner looking elsewhere. Then he stands in front of her, presses, and `Asked` returns without a sound; she also stays there and blocks the next arrival (see 2) until he steps back and looks. Certain. Fix: in `Asked`, for `k == Fresh`: if `!Hailed`, do what lines 204 to 208 do, then return.

10. **After one question she looks at him for good.** `TM_Servant.psc:395-397`. `Refer` calls `SetLookAt(PlayerRef)`. `ClearLookAt` is only ever called for kinds 0 and 3 (`:263`, `:300`). Maud's two, Cinder and Drift keep their heads turned to him across the hall from then on, and so does a sewn one whose `Send` came during a hold (`:223` sets `Held` to 0, so line 263 never runs). It also blurs Berrit's and Halla's own habit, the turned head. Certain in the code; whether a new package clears it, only the game can show. Fix: in `Send`, `If Kind != 3` then `Body.ClearLookAt()`.

11. **The walk uses up the work.** `TM_Servant.psc:333`: `Left` (70 to 130 seconds) runs from the moment she is sent. Drift needs 54 to 65 seconds or more per walk, so she often has only seconds at the place, or turns round before she gets there. "She minds the towels" becomes "she walks past". Likely. Fix: count `Left` down only when `There`, with an upper limit for the walk (for instance `Since > 180`) so that nobody walks for ever.

12. **The bell in the same second as an `Enter`.** `TM_Household.psc:340-372`, `:273-277`. `Quiet()` is only asked at the top of `Tick`, and in `Enter` not at all. Papyrus lets another thread in at every outside call. If `Enter` is still working through its list (up to four changes of clothes) when he rings again straight after a raid, `Bell` puts all of them away, and `Enter` then goes on and raises one or two: they are switched on during the raid, against "not there at all on a night". Nobody ticks them until it is over, then everything rights itself. Unlikely, because `Night.Begin` runs the whole self-check before the bell reaches the house, and the wing is bolted. Fix: `If !Quiet()` / `Return` inside the loop of `Enter` and before both `Rise` calls in `Newcomer` and `One`. `Enter` is also called from `WishHome` while he is still elsewhere, where `Quiet()` is false because of `InBarrow()`, so for `Enter` ask only `H.Sw.Shut || H.Night.Phase != 0`.

## Looked at and clean
- Records against scripts: every property of `TM_Household` and of the eight `TM_Servant` aliases is filled under the right name with something that exists; the only empty ones are meant to be (`Mouth` for the three who don't speak, `Own` for Cinder). All task lists have 46 entries, shifts 16, the rest 8. Quest starts with the game, aliases are forced to persistent references with no enable parent.
- Save and load in the middle of an arrival, a walk, a hold, a meal or a scene: all state is in saved variables; `Check()` on every load puts a body or a sleeper that is out of step right. A `Hold` that a load interrupts goes on; nobody stays on "stand still", because every `Rise` is followed by a `Send`.
- Leaving, waiting, sleeping, fast travel: no timers of their own; everything hangs on `TM_Home`'s single update, which ends when he leaves and is started again on every entry and load. Waiting 24 hours only changes who is on duty. The place never resets (`NeverResets`).
- Raid lost, won, or abandoned by walking out: all three lead back through `Reopen` and `Enter`. A newcomer sent away by the bell comes back and greets again.
- Hurt, angered, robbed, recruited: essential, ghost, invulnerable, no factions, no items, unaggressive, "helps nobody", normal activation blocked. Set again at every `Ready`.
- Followers: two are always allowed for in the count; none of ours uses their beds. If a follower takes a seat at the servants' table, she stands beside it and goes on afterwards.
- Optional mods: without PLANCK, OStim or the clothing mods nothing is called that needs them, apart from one harmless log line if PLANCK was taken out between two saves.
- The optional choice: today's yes ends at dawn, on leaving, and at the bell; nobody else can be used.
