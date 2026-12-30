# saves — storage, castle stages, raid nights

Reviewed from `/home/user/skyrim-mod/.claude/worktrees/review` (read only). One short simulator run was made (finding S1), from the build worktree because the review copy has no `build/`; nothing was written.
Not read in full: `TM_Kitchen.psc`, `TM_Haunt.psc`, `TM_Lady.psc`, `TM_Bath.psc`, the second half of `TM_Servant.psc`/`TM_Guard.psc`, most of `TM_Resident.psc`. They were only searched for item removal, PlaceAtMe, Delete and timers. Treat those as not cleared by me.

Checked and found sound (one line each):
- The cell is one interior, zone `NeverResets`, owner PlayerFaction; no container has a respawn flag; the tray and armoury chest are in the same cell as the holders, so `Gone()` cannot be true merely because of where the tray drops things.
- All 13 sorting chests are single references (no per-stage copies); a stage change or raid only hides them, contents stay. Holders hang on `house_`, which survives raids.
- Switch lists are 128 + 127 names against arrays of 128; `tools/house_spec.py:132` asserts the limit.
- No unbounded PlaceAtMe growth found (torches, raiders, gossip candle, replaced staff are all deleted). `LeaveBook` (`TM_Main.psc:1009`) drops one more copy of a book each time waves 15-19 recur: slow, harmless.
- Residents and servants are ghosts with activation blocked; `Bell` disables them and `Settle`/`Enter` bring them back once the phase is 0. No path found that leaves them hostile or killable.

---

## Critical
None proven. A1 and A2 below are the two places where a stored item's tempering/enchantment could be replaced by a plain copy; both need something else to go wrong first.

## Serious

### S1. After every kept night the house door stays bolted while the house is open again — CERTAIN (reproduced)
`TM_Home.psc:348` sets `Bolt` on at the bell. The only place it is cleared is `DressAll`, `TM_Home.psc:590-592`, and only `If !Sw.Shut`.
1. Night won: `TM_Night.psc:949-951` Phase = 0, `Main.NightWon` -> `Morning()` (`TM_Main.psc:1218`) -> `h.Dawn(True)` -> `Dress()`. The house is still shut at that moment, so the bolt is left wanted.
2. Two ticks later `TM_Home.psc:296-303` reopens (`Sw.Reopen`, `Settle`, `Pin`, `Tell(1)`). No `Dress`. `Sw.All()` re-enables the bolt because it is still wanted.
3. `Entered()` has the same order problem: `Dawn(False)` at line 187 runs before `Sw.Reopen()` at line 190, so a Dawn on re-entry does not clear it either. Same after a lost night, after "Nobody came" (`TM_Night.psc:529-534`) and after walking out mid-raid.
Result: `TM_Bolt` at the wing entrance (-742, 1392; collision box 96 x 176, `tools/house_props.py:88-92`) stands shut. The player is outside (a night cannot start from inside the wing) and cannot walk to the chests, wall or armoury until some later `Dress()` happens with the house open: sleeping 8 game hours, signing something, or a resident arriving. Wishing home gets in, but the door is still shut behind.
Simulator: `house.full(11)`, `kept()`, then 30 s: `Shut False`, `IsOn("Bolt") True`, `TM_Bolt` enabled; one `Dress()` clears it. `checks/house.py:294` only tests that it IS bolted during the night; nothing tests that it opens.
Fix: `Sw.Set("Bolt", False)` straight after each `Sw.Reopen()` (`TM_Home.psc:190`, `:299`, `:1146`), or inside `TM_Switch.Reopen`'s callers via one helper. Add the check to `the_bell_shuts_it`.

### S2. Phase 6 has no clock of its own, and every failure resets his lordship's patience — CERTAIN by reading; this is my explanation of seed 5045
`TickLord` (`TM_Night.psc:1207-1218`) ends only on `Lord.Done`. I found no hard hang; the walk is bounded per attempt: give up at `UpFor > 840` (`TM_Lord.psc:212`), home within 300 (`:320`), wait up to 600 for candle 7 then light it himself (`:352`), 9.5 + 8 to lie down = about 1760 s worst case. Three things make it unbounded:
1. `Lord.Begin()` sets `UpFor = 0.0` (`TM_Lord.psc:69`). Begin is called again after every gutter in phase 6 (`TM_Night.psc:1004-1008`) and after every leave-and-return (`Abandon` -> `LordPending` -> `Resume(6)`, `TM_Night.psc:1055-1069`, `:489-494`). Each time all seven candles are also put out (`:997`, `:1068`). A player who is caught again and again never gets nearer the end; nothing gets easier. Stage 85 cannot advance any other way, and the debug `Skip()` refuses while Phase != 0.
2. `Guttering()` in `TickLord` (`:1208`) fires for low health from any cause, not only his swing (poison, a fall, another mod's damage over time), with the same reset.
3. `Considering` -> `Waiting` (`TM_Lord.psc:359-362`) sets `T = 0` every time candle 7 goes out, restarting the 600 s.
The story check allows 2000 s of meddling then 2000 s calm (`checks/story.py:155-156`); the bot itself still walks into him during the calm half (`checks/bot.py:85-99`), so one or two catches (2 x 1760 s) pass 4000 s with stage 85, phase 6. That fits the report.
Also: the night relies wholly on the Lord alias's own update chain. If that one registration is ever lost, `TickLord` waits for ever; only a reload or leaving the cell restarts it. Raiders revive the director's heartbeat (`TM_Raider.psc:186`); nothing revives his.
Fix (small): do not zero `UpFor` in `Begin()` when coming from a gutter or a resume (zero it in `Rise()` from `TickLastDark` only), and in `TickLord` add `If T > 2400.0` -> force the end (`Lord.Reset()`, then the `Lord.Done` branch), plus `If now - Lord.Last > 6 s` -> `Lord.Wake()`.

### S3. Walking out of a raid leaves the statue on post and the indoor snow switched on — CERTAIN by reading
`TM_HouseNights.Lost()` (`:461-467`) and `Over()` (`:501-502`) are the only cleanup. `Abandon()` -> `Rewind()` (`TM_Night.psc:1046-1083`, `:1022-1043`) calls neither, and `Begin()` (`TM_HouseNights.psc:178-196`) zeroes `SnowOff`/`PostThere` without switching anything off.
In the game: ask the guard to hold a post or lift the latch, ring the bell, leave (or load another save's cell, or be carried off) after the snow starts or the statue is placed. On return the house reopens, the guard is enabled as a person by `Settle`, and her statue still stands in the doorway: two of her. Snow keeps falling indoors. Both last until the next night is finished or lost. `TM_Guard.Check()` does not look at `PostStatue`.
Fix: in `TM_Night.Rewind()` add `If House()` -> `H.Nights.OffPost()` and `H.Nights.Snowing(False)` (make a small `Clear()` in HouseNights and call it from `Begin()` too).

### S4. Things on the wall boards are pinned once on entry and never again — ONLY THE GAME CAN SHOW
`TM_Display.Pin()` (`TM_Display.psc:160-177`) is called only from `TM_Home.Entered()` and the after-raid reopen. `Entered()` runs from `OnLocationChange`/`OnPlayerLoadGame`, when the cell's 3D may not be loaded; `SetMotionType(4)` then fails with a log line and the thing is an ordinary loose object again. The armoury re-checks every 20 s (`TM_Arms.Mind`); the wall never does. Likely result: after some loads, wall things lie on the floor, and are only lifted back at the next entry. Nothing is lost.
Fix: call `Wall.Pin()` from the Home tick every 20 s or so while in the wing (it is cheap: 40 slots), or have Pin skip and retry when `!Is3DLoaded()`.

### A1. `Return_` deletes the original if `AddItem(reference)` has not landed by the next line — ONLY THE GAME CAN SHOW
`TM_Arms.psc:486-501`. `PlayerRef.AddItem(akIt, ...)` then at once `GetItemCount`. If the count has not risen (engine delay under script load, or the pick-up refused), line 494 gives plain copies and lines 495-499 disable and delete the thing itself. A tempered, enchanted or named piece becomes a base one. Used by `Back()` (take everything down), the quest-item path of `Hang()` and `FromTray()`.
Fix: never delete here. If the count is short and `!Gone(akIt)`, leave the thing where it is, keep its line, and say "it would not come down"; give copies only when the reference really is gone.

### A2. `Again()` remakes a missing thing from its base form, silently — LIKELY (by design, but it breaks the rule as the player would read it)
`TM_Arms.psc:708-730`, reached from `Mind()` after two looks (`:671-679`). Whenever a hung reference is not in the cell for about 20 s and no pick-up was heard, a plain copy is hung. If the original was tempered/enchanted/named/stolen-flagged, that is lost, with only a log line. Causes that fit: a follower or another mod's script taking it into an inventory; a mod that deletes or moves loose objects; `OnItemAdded` not arriving (the alias is filled but the event is filtered by another mod). Also `Back()` line 644 does the same.
Fix: store "was changed" at `Put` time (`akIt.GetEnchantment()`, `GetItemHealthPercent() > 1.0`, `GetDisplayName() != base name`), and if so do not remake silently: tell the player what is missing and put the copy in the chest. At least show a notification, not only a trace.

### A3. Laying a book on a case or cabinet by hand opens it, and a skill book is read — LIKELY
`TM_Arms.Lay()` `:863-867`: anything that is not a weapon or armour is `Activate`d by the player to count it. For a book in the world the default activation is reading, not taking: the book menu opens, a skill book gives its point, `n` stays 0. The same `Activate` at `:832` and `:853` (refused / no room) opens it too.
Fix: `If f as Book` -> `n = 1`, skip the activate; for the refusal paths use `PlayerRef.AddItem(akRef, 1, True)`.

## Minor

- M1. `TM_Arms.Lay()` accepts things that are not inventory items (HIGGS can hold a bucket or other loose clutter). Later "Take everything back" -> `Return_`: AddItem fails, a base copy cannot be added, lines 495-499 delete the object. Fix: in `Lay`, refuse forms that are not Weapon/Armor/Ammo/Potion/Ingredient/Book/MiscObject/SoulGem/Scroll/Key/Light.
- M2. `TM_Arms.Lay()` picks its place at `:848` and writes it at `:881`, with many engine calls between and no `Take()`. An `Unload` or `Hang` running at the same time can take the same place; one of the two things is then hanging but not written down (not lost; it drops at the next load). Fix: `Take()`/release around the body of `Lay`, re-queue in `Laid` if busy.
- M3. `TM_Arms.Press` sets `BusyTill = 0.0` (`:196`) as soon as `Empty` returns, but the `OnItemAdded` events it caused arrive later; `Took` (`:761`) then records a "heard" for any form that still hangs elsewhere. For two sweeps, a second real loss of that form is cleared instead of remade. Fix: keep `BusyTill = now + 3` after `Empty`.
- M4. `TM_Arms.Lay()` `:871-873`: if the activate adds nothing, a heap is recorded as 1 while the reference holds many. Taking it back is still right (the reference carries its own count); only a remake gives 1. Fix: in that case do not record a count the script did not see; refuse to hang it and leave it loose.
- M5. `TM_Display.Let()` keeps one `Fresh` (`TM_Display.psc:73-83`). Two hands letting go within a third of a second: the first is frozen but never kept, and falls at the next load. Fix: a small array, as the armoury has.
- M6. `TM_Sort.PutBack()` (`TM_Sort.psc:197-208`) moves every unfavourited, unworn item of that kind from the pack to the chest by script, which also moves quest items the game's own window would refuse (quest ingredients, soul gems, ore). They can be taken out again, but a quest that counts them may stall meanwhile. Likely. Fix: say so in the menu text, or keep a short FormList of forms never to move.
- M7. `TM_Sort.Empty()` `:107/:110`: if a `Chests[to]` entry were ever None the items would be destroyed (RemoveItem with no target). All 13 are filled in the built spec; add `If Chests[to]` -> else back to the player.
- M8. `TM_Switch.Setup()` copies the start states once and afterwards trusts positions. If the plugin is rebuilt with a switch added anywhere but the end, a save made before maps every stored wish to the wrong name; `Dress` repairs most but not the stage switches (`s*`, `l*`, `b*`), which are only set on a stage change. Fix: in `TM_Home.Wake` call `Castle.Put(!Castle.Unseen)` and `PutBelow` when `VersionG` changes, or freeze the order.
- M9. `TM_Castle.Mend()` runs on every location change in the world once the hearth is lit (`TM_PlayerAlias.psc:50-56`), including `Tidy()` over all `Ware` and six `ShowWonder`s. Cheap, but it is the only part of the mod that does work everywhere. Fix: return early when `Stage >= Earned() && Depth >= EarnedBelow()` and the player was not in the barrow.
- M10. Stage steps while he sleeps in the house (`TM_PlayerAlias.psc:40-46`): new solid pieces appear while the player, a follower or a dropped thing may stand where they go. Not checked against the geometry; worth one look in the game at each of the three steps with a follower in the hall.

## Areas
- Armoury: no proven loss on the ordinary paths (hang, pack window, take back, load, raid). A1-A3 and M1-M4 are the edges.
- Basket and chests: clean apart from M6, M7.
- Wall: S4, M5.
- Castle stages: no trapped or removed belongings found; M8-M10.
- Raid nights: S1, S2, S3.
