# diff-home: bug hunt in the change 56a1d61 -> 503ac9a, the home and night scripts

Line numbers: `src/papyrus/` in worktree `review2` (503ac9a). Read by eye; `build/spec.json` only looked at.

**Critical: none found.** No save, item or stuck player. No screen that stays dark: `TM_NightFall` (9.4 s) and `TM_WalkFade` (1.25 s) both end by themselves.

**One fact 1 to 4 lean on.** In the real game a native call normally comes back only after the next frame; a listed group of "non-delayed" ones is the exception. Found through a web search (search summaries of the Creation Kit wiki's "Threading Notes" and the Fallout wiki's "Performance (Papyrus)"); I could not open the pages (ck.uesp.net is outside this session's network), so I have **not** confirmed that `IsDisabled`, `GetPositionX`, `GetDistance` and the like are ordinary, slow ones. That part is my memory. The simulator lets most of them through in no time (`checks/world.py:200-217`), so `the_light_goes` cannot see this.

**Measured.** I ran commit 5a92962 (the reviewed code plus the three small helps) from a copy in my scratch folder, with one frame charged for each of 17 common native calls. One run each, one seed. So these times are a model, not the game: they stand or fall with the paragraph above.

| | 90 frames | 45 frames |
|---|---|---|
| dusk: light swaps after the fade began (black 4.23 to 5.45 s) | 4.88 s, in the dark | 5.27 s, in the dark, just |
| supper: first and last of them jump to their chairs | 5.44 and 6.00 s | from 6.47 s |
| walk between candles in a raid: hands locked | 1.58 s | 2.42 s |
| the same walk without the new `Afresh()` | 0.78 s | not run |
| load in the house: somebody 4 m in front of him jumps away | 5.6 s after | 11.1 s after |

The main session was already changing these files while I worked. Everything below is about the code as committed.

---

## Serious

### 1. Called to the table, they jump to their chairs when the light is already coming back. The slow dusk only just makes it
`TM_Home.psc:367-371`, `:842-854`, `:886-891`, `:1386-1387`; fade in `tools/spec.py:129`

The screen is fully black from 4.23 s to 5.45 s after `NightFall.Apply()`: 1.2 s. The work is meant to start at 4.6 s, so there is 0.85 s to do it in. Two things eat that:

- **The clock starts late.** `Sky()` starts the fade early in `OnUpdate` (line 333). The 4.6 s are only registered at the very end of that same tick (line 371), after `Castle.Tick`, `TrySupper`, `Tell(5)` (every later room's tick: dozens of native calls) and, one tick in twelve or so, `Wall.Pin()` at line 357 (about 7 calls for each thing hung up: 20 things = 140 frames = 1.5 to 3 s). The same happens to `BeginSupper` when he presses the chair while a tick is under way: that tick overwrites the 4.6 s with a new 4.6 s counted from its own end.
- **The order in the dark.** `InTheDark` calls `Afresh()` first. That sets both skies to "unknown", so `Haunt.Dress()` always runs in full: 67 `IsDisabled` calls (18 heads, 36 small things, 2 doors, 2 mists, 9 lamps) = 0.75 to 1.5 s. Only then `Folk.ToTable()` begins, about 60 more calls for eight people.

In the game: the light comes back and the residents then jump to their chairs one after the other in front of him, which is what the change was written to prevent. The dusk came out inside the dark in the model, with 0.2 to 0.6 s to spare; a tick with `Wall.Pin()` in it and many things on the wall would push it out.

How sure: order of events certain; the supper missing the black likely (see the table); the dusk only on a bad tick. How much, only the game can show.

Smallest fix, three small steps:
1. In `Sky()` and in `BeginSupper()`: `RegisterForSingleUpdate(4.3)` first, then `Falling = ...`, then `NightFall.Apply()`. At line 367-371: register `next` only `If Falling == 0`. (Registering replaces the pending tick, so this also closes item 7. Don't measure with `GetCurrentRealTime` instead: it runs on in menus, the fade doesn't.)
2. In `InTheDark()`: `ToTable()` and `Supper` before `Afresh()`.
3. Give it more black: `(.45, 1), (.58, 1)` -> `(.45, 1), (.75, 1)` = 2.8 s; and the matching pair in `checks/world.py:242`.

### 2. A walk from candle to candle DURING A RAID now does all the sky work first, and his hands are locked meanwhile
`TM_Walk.psc:62-67`, `TM_Home.psc:831-839`

`Main.WalkFrom` is allowed in a raid (`TM_Main.psc:599` only refuses phases 4 and 5). Step 0 now calls `Afresh()` before it registers the last 0.3 s. `Afresh()` asks whether he is inside and whether the plaster is down, not whether there is a night on. So in the middle of a raid it throws the porch sky, runs `Haunt.Dress()` (67 calls and more) and sets the fog. Until that is done `Walk.Moving` stays True, and `MayPinch`, `MayLight`, `WalkFrom` and `Main.Press` (`:559, :577, :599, :633`) all refuse without a word.

Before: free again after 0.78 s, while it is still dark. Now: 1.6 s at 90 frames, 2.4 s at 45 (model), the fade being over at 1.25 s. He arrives at a candle, sees raiders, and for up to a second pinching does nothing. That is a change in raid difficulty, and work for the scripts in the busiest minutes.

Path certain, reproduced in the model; length likely.
Fix: register first, then the sky, and only on quiet days:
```
PlayerRef.MoveTo(Dest)
RegisterForSingleUpdate(0.3)
If Main.Night.Phase == 0
	TM_Home.Get().Afresh()
EndIf
```
A guard `Night.Phase != 0 -> Return` in `Afresh()` itself is worth having too; no caller wants it at night.

### 3. After a night spent with one of them, the light, her place and the room change after the fade has ended
`TM_Folk.psc:932-949`, `TM_Walk.psc:59-67`

`GoSoon`/`Go` with 3 uses the short fade: black from 0.40 to 0.85 s. Then: move at 0.45, `Afresh()` (item 2, a second or so, and useless here: the hour hasn't been changed yet), 0.3 s more, and only then `InTheMorning` sets the hour, puts her in place, runs a whole `Dawn(True)` (every switch, everybody settled: several seconds) and at the very end `H.Afresh()`. The bedroom has a window in its view (`SeenWindow` has bit 19, the room round `TM_BedSpot`).

He is in bed, the light is on, and then she jumps, things in the room change, and night turns to day in one frame. Before this change her jump fell just inside the dark (0.75 s) and the window waited until he looked away.

Order certain; that it is after the fade: certain for the last `Afresh`, likely for her.
Fix: for `How == 3` use the long fade (`H.NightFall.Apply()` and 4.3 s instead of `WalkFade` and 0.45 s), no `Afresh` in step 0, and in `InTheMorning` the order: hour, `her.Be(6, True)`, `H.Afresh()`, then `Dawn(True)`.

### 4. Loading a save inside the house: people more than four meters away jump to another place in front of him
`TM_Home.psc:210` (`Folk.Settle(True)`), `TM_Folk.psc:458`; reached by `TM_PlayerAlias.psc:10-30` -> `Wake()` -> `Entered()`

`abDark` means "he is only just coming in, there is nothing to see yet". True at the front door. Not true on a load: `Entered()` runs after `Health.Check()` (which asks every switch, over two hundred calls, `TM_Switch.Wrong`), hands, extras and `Night.Wake()`, so probably seconds after the picture is there. `abDark` then skips `Free()` and only asks whether her **new** place is more than 280 units from him, not whether she herself stands in front of him.

Who jumps: anybody whose place isn't what the hour says. `Wander()` does that to somebody every 200 s; `Resident.Wake()` does it to whoever had a moment open (`Place` 6 becomes 0): she vanishes in mid-conversation. The old code used `!watched` here and let them walk. So this is new, and against "nobody comes or goes in sight".

Reproduced in the model (a resident 4 m in front of him, sent elsewhere by `Wander`'s kind of move, then a load). Path certain; how many seconds later, only the game can show.
Fix: `Entered(bool abLoaded = False)`, `Wake()` passes True, and line 210 becomes `Folk.Settle(!abLoaded)`.

---

## Minor

### 5. A new day in plain view when he stays at home
`TM_Home.psc:335-338`. New: `Dawn(False)` from the tick once a full day has gone by. `Dawn` calls `Dress()`: `Change*`, `Drying*`, `Open4_*`, `Puddle*`, the heaps of bricks, chips and what "stays" all switch at once while he looks at them. Before, a dawn only came with sleep, a night, or coming in. People are fine (`Free`), things aren't. It also doesn't ask `Main.Occupied()`, so it can run while the other mod's scene is on, and tells the partner to go elsewhere (`Settle` only spares `Order_`, which isn't set for those: `TM_Folk.psc:914-917`).
Certain. Fix: add `&& !Main.Occupied()`, and do it in the dark that comes at seven anyway: in `InTheDark()` after `Afresh()`, `If Utility.GetCurrentGameTime() - LastDawn >= 1.0` -> `Dawn(False)`; in the tick only `If !InWing()`.

### 6. After a raid the sky in the porch can change in one blink
`TM_Home.psc:865-868`. `SkyAt` stands still during a night (the tick skips `Sky()`). A raid of more than about 2.9 minutes at the usual clock speed is more than 0.04 of a day, so the first quiet tick treats it as "he has waited" and swaps at once, without asking whether he sees it. The porch can be seen from the whole length of the barrow (`SeenPorch`: rooms 0 to 6 and 12 to 15), which is where he is standing. Only when 7:00 or 19:00 fell inside the raid. Before, it waited until he looked elsewhere.
Certain. Fix: in the `Else` at line 364-366 add `SkyAt = Utility.GetCurrentGameTime()`.

### 7. The change can come at the start of the fade
`TM_Home.psc:312`, `:1384-1387`; `TM_PlayerAlias.psc:43`. `Falling` is set before the timer is moved. (a) `BeginSupper`: `Falling = 2`, then `Apply()` waits a frame; if the ordinary tick falls due just then, `InTheDark` runs at once: everybody jumps to the table, and then it gets dark for nothing. A couple of frames in every two seconds. (b) `Sky()` called from the menu event can set `Falling = 1` (after two minutes of looking at the wrong sky, wait menu opened and closed again); nothing there moves the timer, so the pending tick does it within 2 s, in half-light.
Certain by reading, rare. Fix: step 1 of item 1.

### 8. `Falling` and `Calling` stay set when he leaves
`TM_Home.psc:227-237`. `Wake()` clears `Falling`; `Left_()` doesn't, and line 307-309 leaves before `InTheDark` can. For 1 (dusk) it is harmless on the way back. For 2 (supper): he sits down, the candles dip, he wishes himself away in those 4.6 s; on his next visit, one second after coming in, all of them jump to the table and the supper starts without him. It is called off after two minutes, nothing is lost.
Certain, rare. Fix: `Falling = 0` and `Calling = False` in `Left_()`; `Calling = False` in `Wake()` as well.

### 9. He sits down at the head of the table and nothing happens
`TM_Home.psc:343-347`, `:1390`. With somebody in the middle of something, `BeginSupper` only sets `Calling`. The next tick drops it if `GetSitState()` is still 0. The press comes before the chair has him, so a tick in that first moment forgets the call. He sits, everyone stands about, and he has to get up and sit down again to find out.
Path certain; how long the state is 0, only the game can show. Fix: let it survive one tick (count to 2 before clearing).

### 10. Waiting in the barrow before the plaster is found can leave a day sky at night
`TM_PlayerAlias.psc:43`. `OnMenuClose` calls `h.Sky()` without the `Step >= 1` that the tick (line 332) and `Afresh()` have. Before `Step` 1 nothing else ever touches the porch sky (it starts as day). Wait into the night: night sky; from then on it stays night, also at noon, until the next wait or `Step` 1.
Certain. Fix: `h.Afresh()` instead of `h.Sky()` and `h.Haunt.Air(True)`: it does both and has the guard.

### 11. Snow indoors goes on through his lordship's walk
`TM_Night.psc:1139`. `StartLastDark()` calls `OffPost()`, not the new `Clear()`. `SnowOff` is only looked at in phase 2. If the last candle goes out within the 24 seconds of snow, it keeps falling until his lordship has gone back to bed.
Certain. Fix: `House().Nights.Clear()` on that line.

### 12. His lordship may start a night already out of patience
`TM_Lord.psc:62-72`, `TM_Night.psc:494`. `UpFor` is only reset by `Begin()` without the flag, at the end of phase 5. If phase 5 is broken off (carried out of the barrow in those 22 seconds), `Resume(6)` calls `Begin(True)` with the number from an **earlier** night. Over 840 he sighs and goes home at the first look.
Certain by reading; needs something else to carry him off, since every way out is shut then. Fix: `Lord.Reset()` or `UpFor = 0` in `StartLastDark()`.

### 13. Same rare case: wishing home with his lordship still up locks him in the dark house (older than this change)
`TM_Home.psc:1238-1251`, `TM_Main.psc:375-385`. After being carried off in phase 5 or 6: `LordPending` is set, phase is 0, so `WishHome` takes him to the hall. `Enter()` then calls `PickUp()` -> phase 6, and `Entered()` -> `Bell()`: house dark, bolt on, he is behind it. `WishInside` refuses in any phase but 0 and the bell pulls refuse while `Shut`. With nobody lighting candles his lordship takes up to about 25 minutes to be done.
Path certain by reading, not run; occasion rare. Fix: line 1238 `If Night.Phase != 0 || Main.LordPending`.

### 14. `Castle.Rested` isn't cleared when he comes in on a night
`TM_Home.psc:206` sits in the quiet branch only. After item 13's kind of arrival a whole visit goes by with `Rested` still True, and `Mend()` on leaving returns early: rooms that became whole, the surprise in them and the tidying wait for one more visit. Stage and depth are not affected.
Certain, rare. Fix: `Castle.Rested = False` as the first line of `Entered()`.

---

## Looked at and found in order
- The bolt: every way back to quiet goes through `Unbolt()`; `Bolt` is a `Stay` switch, so it is really thrown. No door left shut, apart from item 13.
- `Coming`, `DawnBusy`, `Working`, `Running`: cleared in `Wake()`, and no path returns between set and clear.
- `Order_`: cleared by leaving, bell, `NoStay` and the morning. The new way out in `TM_Walk` clears `Moving` and `Dest`; the fade ends by itself.
- `Kitchen.Busy`: cleared at the end of `Press` and in `Setup`. The new `later` can only fire after a wait, a sleep or a night.
- `HouseNights.Clear()` from `Begin()`: `PostDone` is set back afterwards. `Enough()` and `Heart()`: the clock starts again with each attempt, and `UpFor` covers that.
- Dawn from the tick against the bell: the self-check before the bell takes longer than what is left of `Settle`, and `Settle`, `Arrivals` and `Dress` all ask first.
- Properties: every `Auto` property of Home, Haunt, Folk, Castle, Switch, Sort, Kitchen and Walk is filled in `build/spec.json` (`NightFall`, `Pantry`, `GreatBed` included); six numbers of HouseNights are left to the defaults in the script. Pull menu button 5 is the new one and 6 is "stay". (`build/` is ahead of 503ac9a: it already has a small helps button.)

## Not looked at
TM_Household, TM_Servant, TM_Resident, TM_Voice and TM_Haunt beyond what these paths touch. The project's own checks were not run. Items 3 and 5 to 14 are from reading alone.
