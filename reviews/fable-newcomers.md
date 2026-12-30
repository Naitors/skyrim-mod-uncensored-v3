# Review: the seventh and the eighth resident (fable-newcomers)

Read: `review2` at 503ac9a. `TM_Lady.psc`, `TM_Guard.psc`, `TM_Resident.psc` (whole), the parts of `TM_Folk.psc`, `TM_HouseNights.psc`, `TM_Household.psc`, `TM_Home.psc`, `TM_Touch.psc`, `TM_ArmsDummy/Target.psc` that serve them, `tools/annex_lady.py`, `tools/annex_guard.py`, their records in `build/spec.json`, `build/navmesh.json`.
One 10-second simulator run for finding 1; otherwise nothing was run. Every other finding is from reading the code and the built numbers. Paths are relative to `review2`.
Reviewer model: Fable 5.2.

**Verdict: keep after these fixes** (both features). Nothing found that can break a save, lose an item, start a crime or give endless skill. Fixes 1 to 3 are small; 4 is one paragraph in a file.

---

## Findings, worst first

### 1. SERIOUS. Before she has stepped down, the first bell removes her statue and nothing puts it back
- `src/papyrus/TM_Guard.psc:212-220` (`Bell` switches off all four statues, whoever she is at the time), `:134-159` (`Enter`/`Along`: no branch puts one back), `:223-247` (`Check` only acts on "more than one" or "one and she is walking"; none at all counts as fine). `TM_Home.psc:381-391` rings every annex's `Bell` once the house exists (`Step >= 2`).
- In the game: the player has the house, she has not stepped down yet (`Moved` 0 or 1, `Her.Here` false). The statue stands by the ice in the garden (`TM_Sentinel3`, the only one switched on in the plugin), or on the plinth, or across the hall. The bell rings for any night. All four go off. After the night `Enter()` calls `Along()`:
  - `Moved == 0`, the lady still in the ice: no branch matches. No statue anywhere until the lady is out and two days old. If the castle stays at its first stage for a long time, that is for as long.
  - `Moved == 0`, the lady out less than two days: the same, up to two days.
  - `Moved == 1`: no statue until she steps down (a dawn or two). The notice "she stands on the other side" (`:265`) needs line of sight to a statue that is switched off, so it never comes.
- What the player loses: the part of point 1 he asked for by name ("at first I may not notice that one of them is her"), and the lines for looking at her (`Watch`), because there is nothing to look at. Nobody is stranded and the story still moves on: she still steps down later.
- How sure: certain. Read in the code, then tried once in the simulator against the live worktree's code (13:03 UTC, one 10-second run, nothing written): house open, statue by the ice on; `Bell()`; no statue on; `Enter()` and four slow ticks later still none; `Check()` answers 0 both times. That a bell can ring before she steps down: near certain (she needs the lady out plus at least three dawns).
- Smallest fix: in `TM_Guard.Tick`, inside the 8-second block, before `Along()`: `If !Her.Here && Moved < 2` then `Stand(True)`. `Stand` already picks the right one (`Post()`), and already refuses while the player could see it appear. The same line at the top of `Enter()`. Alternative: in `Bell()` leave the statues alone when `!Her.Here` (the comment there says she "gets up from wherever she is", which is only true once she can).
- `checks/try_guard.py` does not cover it: its "she is nowhere" test (`:54`) runs only with her in the house.

### 2. SERIOUS (a rule of the player's, in a file). No headset test for the drills in `PC-FINISH.md`
- The order, point 3 of the eighth: "Put a headset test for it in PC-FINISH.md either way." `PC-FINISH.md` has no line with drill, training floor, dummies, sparring, statue or the eighth, in `review2` and in the live worktree (searched both). The only headset test I found is in the draft report: `/tmp/claude-0/s/307969720112/scratchpad/reviews/REPORT.new.md:154` (row 13).
- It matters more than usual because the two things the drills rest on are exactly what only the game can show (see 6 and 7 below).
- How sure: certain for the file as it is now.
- Smallest fix: one entry in `PC-FINISH.md`: ask for the drill, hit the called dummy with a one-handed and a two-handed weapon and count that each swing is one point; shoot the called target; raise the shield on "block"; step off the floor; say stop; check the skills page before and after; check no bounty.

### 3. MINOR to SERIOUS (spoils the last moment). After the fourth moment the lady walks at the door the player has just shut for her
- `src/papyrus/TM_Folk.psc:210-212` (pressing the thing shuts the balcony door: `Lady.Close(True)`), `src/papyrus/TM_Resident.psc:983` (`Be(2, False)` at the end of every moment), `build/spec.json`: her place 2 `TM_R6_stand` is at (-4085, 1462), out on the balcony; the moment's spot `TM_M6_3` is at (-3764, 1330), inside; the shut leaf `TM_SeaShut` is at (-3848, 1392), between them. `src/papyrus/TM_Lady.psc:182-185`: the door only opens again by itself when the player cannot see it.
- In the game: fourth moment, the player presses the latch or the door, the leaf shuts, the answer is given. `TurnMoment` then sends her to "stand", which is the balcony, with the player a metre from the shut leaf and looking at it. She sets off into the door. Up to 8 seconds later `Keep` sends her where the hour says; if that is the balcony again (21 to 23 h, and one day slot in three) she stays against the door until the player looks away. Any of the others who are out there at that moment cannot come in while he watches, either.
- The player himself is never shut in or out: pressing the leaf opens it (`TM_Lady.psc:318-319`), from either side.
- How sure: the route is certain; what she does at a shut leaf (push, stop, turn round) only the game can show. It assumes the shut leaf is solid, which it must be to be a door.
- Smallest fix: in `TM_Lady.Meant`, while `Shut_` is true, return 4 (the throne end) wherever it would return 2; and in `TM_Resident.TurnMoment` use `Be(H.Folk.Meant(Who), False)` for `Who == 6` in place of `Be(2, False)`.

### 4. MINOR. One swing can count twice in a drill
- `src/papyrus/TM_Guard.psc:372-386`. `Struck` adds the point, then speaks (`Say`, a call into other scripts), and only afterwards clears `Wanted` inside `Counted`. While it is speaking a second `Struck` can come in and finds `Wanted` unchanged.
- In the game: the engine can send more than one hit event for one blow (enchanted weapons, some two-handed swings; from my memory of the engine, not looked up). Then one blow gives two points and uses up two calls; at the end of a round "N of ten." can appear twice, and she can say the closing line twice.
- Harm: a wrong count, nothing else. No skill, no item.
- How sure: likely with enchanted weapons; only the game can show how often.
- Smallest fix: at the top of the counting part of `Struck`: `int w = Wanted`, `Wanted = -1`, then compare against `w`. The same two lines before `Say` in the block branch of `OnUpdate` (`:339-342`).

### 5. MINOR. The lady's first coming does not ask whether there is room for a thirteenth
- `src/papyrus/TM_Lady.psc:96-107` (`Come`), against `TM_Guard.psc:149` which does ask `MayRise()`. `TM_Household.psc:87-96` only keeps a place free for her once she is `Here`.
- In the game: on the day the castle reaches its second stage, with a full house and five of the staff up, she stands up as one more. One of the staff then goes to bed as soon as nobody is looking. For those minutes: at most one over, and only if all six and five staff are up at that moment.
- How sure: certain from the code; how often it can happen depends on how early that stage comes, likely rare.
- Smallest fix: in `TM_Household.MostNow` take one off as well while `H.Folk.Lady.Due()`, and add `&& H.Folk.MayRise()` to the condition in `Come`. Both, or neither: with only the second she could wait for ever.
- The daily rising of both is strict: `TM_Resident.psc:472` asks `MayRise()` every time, and `try_lady.py:17`, `try_guard.py:15` count the crowd.

### 6. ONLY THE GAME CAN SHOW. Whether dummies and targets report a hit at all, and whether the shield call works with a headset
- `TM_ArmsDummy.psc:19-20`, `TM_ArmsTarget.psc:20-21`: the count hangs on the hit event of a thing that is not a person. `TM_Guard.psc:339`: the shield call hangs on the game's own "is blocking" flag, which with a headset is set by how the shield is held.
- If hits are not reported: every call ends as "too slow" after 8 seconds, the round takes about 100 seconds and ends "0 of ten". Dull, not harmful, and over as soon as the player says so or steps off.
- If the flag is never set: only the shield calls fail (one call in five, only with a shield on).
- Fix: none from here; it is what the headset test in finding 2 is for. If the shield flag fails there, take `k = 6` out of `Call()` (`:359-361`).

### 7. ONLY THE GAME CAN SHOW. The stand-in in the doorway
- `src/papyrus/TM_HouseNights.psc:411-421`: it is put there when the player is more than 500 units away and `HasLOS(spot)` is false. `spot` is a bare marker, and the code elsewhere says the game may not know about bare markers (`TM_Folk.psc:305`), so in practice the rule is "more than 500 away". The player can see a statue appear at the far end of a straight passage.
- `:446-455`: only raiders who are in play at that moment are told to step round her. One who comes later keeps the middle lane and meets a solid statue. `TM_Raider.psc:364-368` has a general unsticking rule, so nobody stays there for good; it may add seconds to that night.
- Length: each of them waits 5 s plus 3.5 s for each one ahead (`:453`), so the sixth waits 22.5 s. Whether the nights are still inside their targets with a doorway chosen I did not measure; `PROGRESS.md` M5 "nights measured again" is not ticked.
- Smallest fix for the first: use the floor-plan test the rest of the house uses, or a distance of 1500. For the second: in `TM_Raider`, when a raider comes into play and `Nights.PostThere`, give it lane 0 or 2.

### 8. MINOR. The chair can be turned while she sits in it
- `src/papyrus/TM_Lady.psc:191-198`. After the second moment the chair and its seat marker are moved as soon as the player cannot see them. Nothing asks whether she is sitting there (`Her.Place == 4 && Her.Corner == 0`).
- In the game: she may be left sitting in the air beside the chair, or be stood up, once. Only the game can show.
- Smallest fix: add `&& !(Her.Place == 4 && Her.Corner == 0)` to the condition in `:191`.

### 9. MINOR. The peg stays in a doorway after the night it was for
- `src/papyrus/TM_HouseNights.psc:554` sets `Post = -1` when a night is kept; the peg is only moved by `TM_Guard.SetPeg` (`TM_Guard.psc:197`, `:496`), which that does not call. Until the next `Dress()` the board shows a doorway that is no longer held.
- Smallest fix: `H.Folk.Guard.SetPeg()` after `Post = -1`.

### Already reported by another reviewer, still true, not repeated
- The two do not come to the supper if it is called while they are out of sight, and speak their toast from where they rest: `diff-folk.md:29-31` (same folder). For the guard that is the plinth beside the table.

---

## The player's points, one by one

### Seventh resident
1. Who, frozen in the ruin, thaws by stage, four looks: **done as asked in the scripts.** Stage 0: the shape in the ice and a voice (`TM_Lady.psc:256-269`, `:323-352`). From stage 1 she stands up (`:91-107`). One look per stage through `Thaw`/`ThawSkin` (`TM_Resident.psc:184-203`; 4 and 3 entries in the plugin). How the looks look: not opened, by the brief.
2. Full resident: **done**: outline and colour not checked (pictures); own voice entry (`data/voices.json`); 54 lines as a resident plus 28 of her own; four moments under the shared rules (same `TM_Resident` code, one a day); raid help (`TM_HouseNights.psc:242`, the latch); three faces (`TM_Isveig0..2`); own outfit (`TM_Outfit_Isveig`). Signature piece: I found no separate record under that name for her; not verified.
3. Places: **done.** Garden, balcony, throne end; all at floor level in the plugin (z = 2), so no stairs for her. No new room. `HowMany()` counts only the six (`TM_Folk.psc:147-157`), so the hall's stages are untouched.
4. There from the first night, reacts to every repair, the others know her: **done** (`Remark`, `TM_Lady.psc:357-388`: stages, six rooms, the other rooms, the way below; `About` lists 9 and 10 for the others).
5. Story: not judged here (the words were reviewed elsewhere). Nothing in these scripts writes to the story's own state.
6. Limits: **done, with finding 5.** One fewer servant while she is about (`TM_Household.psc:87-96`). Frame rate: her tick is a handful of distance tests every 2 s and a line-of-sight test; nothing heavy.
7. Voice plan, wardrobe file: **present** (`data/voices.json`, `data/wardrobe.json` both name her). Tone check and swap test: `checks/voices.py` reads all of `house_texts.PEOPLE`; I did not run it. Spoiler files: not checked here.

### Eighth resident
1. Who, still as a statue, not noticed at first: **done, with finding 1** (the statue is lost at the first bell).
2. Full resident: **done**: 55 lines as a resident plus 46 of her own, four moments, three faces (`TM_Steinvor0..2`), own outfit, an earned piece after the fourth moment (`TM_WornSteinvorEarned`), voice and wardrobe entries.
3. Sparring: **done as the fallback the player allowed** (drills, not a fight), and safe as far as code can say:
   - only on the training floor, only when asked (`CanDrill`, `:291-293`; her menu button);
   - nobody hurt, nobody joins, no crime: she is a ghost who ignores friendly hits (`TM_Resident.psc:150-153`), and the things hit are not people;
   - no skill: nothing is damaged, nothing is cast on the player, and no skill is ever added by script. Certain for the scripts; that hitting a thing teaches nothing is the engine's rule, from memory;
   - ends when he says so (`TM_Resident.psc:755-758`), off the floor (`:328`), at the bell and on leaving (`:208-213`);
   - counts and tells him how he did (`Finish`, `:397-414`); remarks on the last raid (`Saw`/`Comment`, `:442-477`).
   - A save in the middle of a round: the round's numbers and its timer are in the save; if the timer were lost, talking to her ends the round (`TM_Resident.psc:755`), and leaving the place clears it. No way to be stuck in a drill.
   - **Not done: the headset test in `PC-FINISH.md`** (finding 2).
4. Raid nights, one doorway he chooses: **done** (`Board`, `:481-497`; `HoldThePost`). Length and difficulty: not measured by me (finding 7).
5. History with the lady, opinions both ways: **present** (`About` holds 9/10 on both sides). Words not reviewed here.
6. Limits: **done.** Off duty she is a stone and her body is switched off, so she does not count (`TM_Folk.psc:131-144`); rising asks `MayRise()` every time; one fewer servant while she is up. The stand-in at night is a plain object.
7. Story, voice plan, wardrobe, checks: as for the seventh.

---

## What I hunted for and found clean
- **Save and load in the middle of a moment:** `TM_Resident.Wake` (`:124-137`) drops the moment and the leading; the lady behind the ice comes back through `Keep` (`Hides(1) != Hidden_`). Through the ice at stage 0 (no body yet): `TurnMoment` never touches the missing body. Clean.
- **Stone to person and back:** each change is one run of one function; statue on/off, body on/off and `Hidden_` are all in the save. `Check` (`TM_Guard.psc:223-247`, `TM_Lady.psc:220-231`) repairs "both at once" on the next self-check. The one gap is "none at all" before she steps down (finding 1).
- **After a raid, in the house:** both bodies are switched off at the bell and `Hidden_` cleared; afterwards `Settle` and `Out()` (`TM_Folk.psc:586-590`) put each back, as stone or in the ice if the hour says so, every 2 s until it can be done unseen. Nobody is left as a stone. Clean once she has stepped down.
- **Locked out of a moment for ever:** no. The guard's first two moments are upstairs (7 to 12, 14 to 17 h), the last two downstairs (19 to 22 h); `MomentReady` (`TM_Resident.psc:894-905`) refuses across floors and says when to come back. Every verb can also be done by pressing her; the lady's two "thing" moments have a pressable thing within reach (70 and 149 units from the spot, limit 260).
- **Walking where she can't:** the armoury has walking paths of its own in `build/navmesh.json` (185 corners above z 600 inside its walls). Between floors she never walks: `Rises` (`TM_Resident.psc:478-483`) moves her only while unseen, and waits otherwise. Her upstairs moments open on the spot she works at.
- **More than thirteen:** only finding 5.
- **Lost items:** neither takes anything from the player. Gifts are added, never removed. `Sweep` only empties her own pockets.
- **Frame rate:** two ticks of a few distance tests each; the drill timer runs twice a second only during a round; faces not in use are switched off.
- **Adult content:** none in these files.

## Not looked at
- Pictures, outlines, colours, faces (by the brief). The words. `checks/try_lady.py` and `checks/try_guard.py` beyond what is quoted. The packages in the plugin that make them walk and sit. The spoiler rule in the report files. The uncommitted changes in the live worktree.

**keep after these fixes** (1, 2 and 3 before merging; 4, 5, 8, 9 small and safe; 6 and 7 go on the headset list)
