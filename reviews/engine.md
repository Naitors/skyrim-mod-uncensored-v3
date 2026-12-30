# Residents and the home: script bug hunt (reviewer `engine`)

Scope: TM_Home, TM_Folk, TM_Resident, TM_Lady, TM_Guard, TM_Walk, TM_Wardrobe, TM_Skin, TM_OStim, TM_Hands, TM_Touch, TM_HomePress, TM_PlayerAlias, their records in `build/spec.json`, and `checks/world.py`. All script paths are under `/home/user/skyrim-mod/.claude/worktrees/review/src/papyrus/`. 70 units = 1 m.

Read and traced only. Nothing was run in the game, and no build or check was run.

Basis for the engine claims: the CK wiki could not be opened from this session (`ck.uesp.net` is outside the allowed network hosts). What I say about `HasLOS` (called on the player it is clipped to the camera, so it is False for anything behind the player even with a clear line) comes from a search-result summary of the CK wiki page, not the page itself. Anything marked "from memory" is my own knowledge.

No critical findings (no lost save, lost item, crash or permanent lock) in this area.

## The common cause of 1, 2, 3 and 5

The scripts ask "is she being looked at?" before moving someone. They rarely ask "can the place she is going to be seen, or is the player standing next to it?" The simulator hides this because its `HasLOS` ignores which way the player faces (`checks/world.py:232`). One helper would close most of it: `bool Function MayAppear(ObjectReference akSpot, int aiPlace)` = the player is more than 900 units from the spot AND the spot is not open to view (`Seen(aiPlace)`, which already exists at `TM_Resident.psc:523`). Use it before every `MoveTo` of a resident.

## Serious

### 1. Following her lead: she can appear at arm's length
`TM_Resident.psc:964-965`
- While she leads (Moment 1), after 25 s, if she is more than 200 units from the meeting place and not in the camera, she is moved straight onto it. Neither the player's distance to that place nor the view of it is checked.
- The walks are long. Straight-line distances from kitchen, bath and far hall corners to the meeting places are 2,000 to 4,600 units; at about 80 units/s (the simulator's walking speed) that is 25 to 58 s, more by the real path.
- So: she asks the player along, the player walks ahead and waits at the place, looking around. At second 25 she is there, next to the player. Or the player follows, glances aside for one tick, and she is gone.
- Breaks "nothing sudden near them".
- Sure: certain in code and data; that it will be common is likely.
- Fix: `Since > 60.0` and `PlayerRef.GetDistance(Lead) > 900.0` and the place not open to view. Otherwise only `EvaluatePackage()`.

### 2. People appear in plain view when the hour turns, after waiting and after sleeping
`TM_Folk.psc:574-575` (Shift), `TM_Folk.psc:400-401` (Settle), carried out in `TM_Resident.psc:415-437`
- Shift checks only that the destination is more than 700 units (10 m) away, not that it is out of sight. Settle checks nothing about the destination.
- Case a: the player stands in the hall as 19:00 comes, or waits (T) from afternoon to evening. Whoever is out of camera is placed in her chair at once. From 75% of the hall floor at least one chair is beyond 700 units; from 47% all eight are. Up to eight people appear across the hall.
- Case b: the player sleeps in the great bed. `OnSleepStop` -> `Dawn` -> `Settle`. Resident 1's work place is 178 units (2.5 m) from the bed, and she is moved there after the player's eyes are open, while the scripts work through `Mend` and `Dawn`.
- Case c: someone hidden at her rest is enabled on the spot itself, because `abNow` skips the "start where it can't be seen" branch (`TM_Resident.psc:418`).
- Sure: certain in code and data. How long after waking case b shows: only the game can show.
- Fix: in Shift replace the 700 test with `!People[i].Seen(want)`. In Settle pass `!watched && !(player in the barrow and People[i].Seen(want))`. In `Be`, let the hidden branch choose an unseen start even with `abNow`. For the bed, move her work place, or let her walk in.

### 3. The great supper: everyone appears around the player
`TM_Home.psc:1261-1274`, `TM_Folk.psc:877-891`
- `TrySupper` is meant to seat them while the player can't see the chairs. The view mask covers rooms 16-19 and 21-28, and room 29 is past the 1,400-unit limit, so it can only succeed from room 20 (a closet) and some doorways.
- Outside 19-23h the player therefore usually takes the head chair with the table empty, and `BeginSupper` -> `ToTable` moves everyone into chairs 1.5 to 4 m away in full view.
- In the evening they already sit there and it is fine.
- Sure: certain in code and data.
- Fix: in `BeginSupper`, if `!Folk.AtTable()`, call `Main.Walk.Fade()` and `Utility.Wait(0.5)` first, so they are moved in the dark. The fade is black from 0.40 to 0.85 s, so move them all with no slow calls between; better, lengthen the black for this one.

### 4. Leaving in the middle of the supper spoils a scene that happens only once
`TM_Folk.psc:479-480`, `924`; only a load repairs it (`TM_Folk.psc:96-98`)
- `H.Supper == 2` is not reset in `Rest_` (418), `Bell` (427) or `Settle` (390).
- Step by step: the player walks out, fast travels, or a raid begins mid-supper. On coming home `Settle` sends everyone to work, but `OnUpdate` still runs `TickSupper`. The remaining table lines are spoken from wherever each woman stands, the toast menu opens wherever the player is, and the supper is marked done for ever.
- The same happens without leaving the barrow: `TickSupper` has no distance check, so walking downstairs mid-supper opens the toast menu there.
- Saving and loading is handled.
- Sure: certain.
- Fix: `If H.Supper == 2`, set it to 1 and `ChatNow = -1` in `Rest_`, `Bell` and `Settle` (`SupperOver` sets 3 first, so it is safe), and don't advance `TickSupper` while the player is more than about 1,200 units from the table. No test leaves during state 2.

### 5. The morning after staying the night, she jumps away and back one metre from the player
`TM_Folk.psc:853-868`
- `Order_ = -1` comes first, then `her.Be(6, True)`, then `H.Dawn(True)`, whose `Settle` treats her like everyone else and moves her to her work place (or sets her walking), then `her.Be(6, True)` moves her back, about 70 units from where the player stands.
- `Dawn` does a great deal of work and the fade is only 1.25 s, so this is likely to happen in full view.
- Sure: order certain; how visible depends on script speed.
- Fix: clear `Order_` after `Dawn`, have `Settle` skip `i == Order_`, and drop the second `Be`.

### 6. Resident 2 is always 1.1 m from where the wish home lands the player
`TM_Folk.psc:461` with `TM_Resident.psc:510`; `TM_Home.psc:1145-1149`
- Her hall corner 1 is at (-2476, 1960); the landing place `TM_HomeSpot` is at (-2398, 1962): 78 units.
- It is not one chance in three. The hour rule `(Dawns + 2i + hr/2) % 3 == 0` and the corner rule `(Dawns + i + hr/2) % 3` cancel out, so in daytime each resident only ever gets one corner: 0 -> 0, 1 -> 2, 2 -> 1, 3 -> 0, 4 -> 2, 5 -> 1 (computed for 59 days, hours 6-18; the kitchen and bath turns are separate, and residents 0 and 3 alternate between 1 and 2 until the stage opens their corner 0). For resident 2 it is always the one by the landing place.
- Two effects: about one daytime wish in three ends face to face with her, against the 4 m rule; and "not the same one two days running" (comment above `PickCorner`) never happens.
- Evening chairs 5 and 2 are 244 and 271 units from the landing place, just inside 4 m.
- Sure: certain from code and data.
- Fix: `k = ((H.Dawns + Who * 2 + hr / 2) / 3 + Who) % 3` spreads all three corners evenly (checked with the same count). Also move resident 2's corner 1 to at least 300 units from `TM_HomeSpot`, and check every standing place against `TM_HomeSpot` and `TM_BedSpot` in the layout checks.

### 7. With the optional scene mod installed: she is dressed again every two seconds
`TM_Folk.psc:484-489` -> `TM_Resident.psc:325-329`; also 531-533
- `Decent()` runs for all residents without asking whether a scene is running. `Fidget`, `Glance`, `Straighten`, `Shift` and `Wander` go on as well, so she can be sent elsewhere when the hour turns.
- The household has the guard (`TM_Household.psc:321`); the residents don't.
- Sure: certain in code. The effect needs that mod.
- Fix: skip `Tick` and `Decent` for residents while `Main.Scenes.Running()`.

## Likely, or smaller

8. **She may say a stock greeting before her own first line.** `tools/spec.py:188`: `TM_PkStay` has InterruptFlags 0xFEFF, against 64 for `sit` and the walking packages. From memory, those bits allow hellos and idle chatter. `Variable01 = 0` uses this package, which is what a new arrival has while she waits to be seen (`TM_Resident.psc:322`). Flags certain, sound only the game can show. Fix: a stay package with flags 64 for residents.

9. **An arrival while the player leaves isn't dressed into the house.** `TM_Home.psc:219` and `TM_Folk.psc:395` ignore the result of `Arrivals()`; only `TM_Folk.psc:511` calls `H.Dress()` after it. On coming back within eight hours (no `Dawn`) her own things (`home0`, `home2`, `home3`: beds and belongings) are missing until the next `Dress`. Certain. Fix: `If Folk.Arrivals()` -> `Dress()` in both places.

10. **Waiting never makes a new day.** `Dawn` comes from sleeping (`TM_PlayerAlias.psc:45`), entering, wishing home or a finished night. Waiting 24 hours or more inside gives no arrivals, gifts or new moments. Certain. Fix: in `TM_Home.OnUpdate`, with Step >= 3 and Phase 0, `Dawn(False)` once `now - LastDawn >= 1.0`.

11. **Changing corner may not move her, and she may stir the air.** `TM_Resident.psc:409-412, 440-442`: a new corner moves the marker, but `Variable01` stays 4, so the same package stays chosen. From memory, a running travel package that has arrived doesn't always set off again. The servants alternate two packages for this reason. `Fidget` (554-556) plays the stirring idle by corner number, also while she is still on her way. Likely / only the game can show. Fix: two visit codes used in turn; stir only if `Me.GetDistance(Where(Place)) < 120`.

12. **The walk doesn't look again before it moves the player.** `TM_Walk.psc:27-57`: `GoSoon` waits 4.5 s, up to about 35 s with voices, then moves the player whatever has happened. Leave the barrow or start a raid in that time and the player is pulled to the bed. Certain in code, rare. Fix: for How 3, cancel (Moving = False, `Order_ = -1`) if `!Main.InBarrow()` or `Night.Phase != 0`.

13. **Wishing home seems to do nothing for a few seconds.** `TM_Home.psc:1139-1149` does Dawn, Reopen, Settle and Tell before `Walk.Go`. `Walk.Moving` is still False, so the wish can be made twice, or the player walks through a door and is pulled away. Likely. Fix: set a busy flag, or start the fade first and do the work in the dark.

14. **Hand timings may run slow.** `TM_Touch.psc:61-103`: each 0.25 s pass reads the positions of up to nine fixed candles and asks eight aliases for a distance, also while a gesture is under way. From memory, many native calls wait for a frame, and the holds are counted in passes, so they would take longer than written. Only the game can show. Fix: read the candle positions once in Setup; while `Asked`, skip `CandleNear` and `Nearest`.

15. **The bug report leaves out residents 6 and 7.** `TM_Health.psc:103` stops at 6. Certain. Fix: loop to `h.Folk.People.Length`.

16. **Optional scene mod half installed.** `TM_OStim.psc:87, 98, 109`: if its plugin is there but its script isn't, the failed call returns 0 (from memory), `>= 0` counts as started, and nothing happens. Low confidence. Fix: ask `OThread.IsRunning` or similar a second later before counting it as started.

## Where the simulator is kinder than the game

- `HasLOS` ignores facing (`checks/world.py:232`), so "not looked at" is almost never true near the player in a test. This hides 1, 2 and 5. Add a view cone of about 100 degrees when the player asks.
- No test watches for jumps. `first_seen_from_afar` (`checks/house.py`, about 173-186) only spies on `Arrive`. Add: no enabled resident may be moved or enabled within 280 units of the player, or anywhere open to the view, unless the fade is black.
- The supper test (`checks/house.py`, about 141) goes through the path in finding 3 without noticing.
- `MoveTo`, `EnableNoWait` and native calls take no time, which hides 5 and 13.
- Nobody ever sits or sleeps, so the sitting packages and the sit guard in `Fidget` have never been tried.
- `Is3DLoaded` equals enabled, and distance across cells is always 1e9. In the game the distance across cells is not reliable (forum reports).

## Checked and clean

- Save and load during a moment, a gesture, the walk, the supper and a drill.
- Leaving during a lead or a moment: `LetGo` sends her back. The loops in this area stop after the player leaves.
- Array lengths for eight residents, press kinds and message button order against `spec.json`; no property in these quests is None.
- Resident flags: essential, ghost, invulnerable, unaggressive, helps nobody, no factions. Pressing is blocked, so no pickpocketing.
- Missing HIGGS, PLANCK, RaceMenu, the optional scene mod or clothing plugins: all guarded, apart from 16.
- A follower: nothing in the scripts breaks. Whether one takes a resident's chair only the game can show.

## Outside my area, passed on

- `TM_Household.psc:203`: a new servant counts as seen only if the camera has her at 4 to 13 m on a tick; until then no later one can come.
- `TM_Servant.psc:343`: she is moved to her goal after 50 s using `HasLOS` on a bare marker and a 420-unit limit; same weakness as finding 1.
