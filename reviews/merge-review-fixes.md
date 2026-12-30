VERDICT: merge after fixing 2 things (findings 1 and 2; both are one-line repairs)

Branch `wt-review-fixes` at c85919a against base f4a0f35. Read by eye: every changed function whole in the 18 changed scripts, the changed tool lines, and the built `build/spec.json` / `navmesh.json` for the numbers quoted. Nothing was built or run except short read-only look-ups. The last commit on the branch says its own checks were not finished; I ran none, so "the checks pass" is not claimed here.
Engine behaviour is from my own memory unless I say otherwise; nothing was looked up.
"Certain" = the code does it. "Likely" = the code does it if the engine does what I remember. "Game" = only the game can show.
SPOILERS: none beyond what the reports this answers already name; residents are given by number.

No finding loses an item of the player's, locks hands or controls, strands anybody, or leaves a flag set for ever. Details of what I tried are at the end.

---

## Must fix before merging

### 1. SERIOUS (rule: nobody appears or vanishes in sight). The new "floor between them" test never excepts the great hall, because `HallRoom` is never set
`src/papyrus/TM_Folk.psc:74` (`int Property HallRoom = 0 Auto`), `:367-370` (`Storeys`), used at `:334-336` (`Near`) and `:361-363` (`Behind`). `tools/house_spec.py:144` builds the `TM_Folk` script without `HallRoom`; `build/spec.json` has no `HallRoom` anywhere. Room numbers follow `castle.ZONES`, where index 0 is `P2` (part of the barrow) and the great hall `H` is index 17.
- `Storeys` is meant to say "he is upstairs and that is downstairs, with a floor between. Not from the hall: its gallery is open." With `HallRoom == 0` the hall is never excepted.
- The hall has a walkable gallery: 186 navmesh corners at z about 650 to 672 inside the hall's own box (`build/navmesh.json`, house part, x -3588..-2190, y 739..2945). The hall floor is at z about 0. The difference is more than the 400 that `Storeys` asks for.
- In the game: the player stands on the gallery and looks down into the hall. For every spot on the hall floor more than 800 units from him, `Behind` returns True whichever way he faces, so `Seen(place)` (`TM_Resident.psc:551-560`) is False. For every person on the hall floor more than 800 units from him, `Near` falls back to the game's line of sight only. So at the stroke of an hour, at a new day, at `Settle`, or on the 2-second retry (`TM_Folk.psc:603-609`), somebody who is hidden, switched off or in another room is simply put at her seat or corner in the hall below him, in plain view; and somebody on the hall floor at the edge of his view may be moved away. The same the other way round for a spot on the gallery seen from the hall floor.
- Before this branch `Behind` and `Near` had no such test, so from the gallery the whole hall counted as seen. This is a hole the fix opened.
- How sure: certain in the code and the built data. How often: every hour change while he is on the gallery (or anybody is, with him below).
- Smallest fix: `HallRoom=C.ZONES.index('H')` in the `script('TM_Folk', ...)` call at `tools/house_spec.py:144` (today that is 17), and a line in a check that `Rooms[HallRoom*4..]` is the hall's box. Changing the default in the script to 17 also works but breaks silently if `ZONES` is reordered.

### 2. SERIOUS (he is told something untrue about a thing of his). Taking a piece off a hall board by pressing it now ends in "Something is missing from the wall ... You didn't take it, and nobody here did."
`src/papyrus/TM_Display.psc:187-189` (new message in `Pin`), `:173` (`Gone`: deleted, switched off, or not in the boards' cell). The only way the boards learn that he took a piece is the HIGGS grab event (`TM_Hands.psc:94` -> `Grabbed`, `TM_Display.psc:118-128`). The pack listener (`TM_ArmsPocket.psc:6-10`) tells the armory only.
- In the game: without HIGGS, or with it but taking the piece the ordinary way (point and press, which the player's rule says must always work), the piece goes into his pack and no script is told. Up to 25 seconds later (`TM_Home.psc:374-378`), or on the next homecoming or load, `Pin` finds the piece "gone" and says the sentence above, naming the piece he is carrying. Before this branch the place was cleared without a word, which was right for this case.
- Nothing is lost. But the mod's one promise is that nothing stored is ever lost, and this sentence says the opposite every time he takes something down by pressing. `it.GetBaseObject()` on a piece that the game has deleted may also be None; then the name is empty and one error goes into the log.
- How sure: certain in the code. That pressing gives no grab event without HIGGS: certain; with HIGGS at arm's length: game.
- Smallest fix: in `TM_ArmsPocket.OnItemAdded`, when `akItemReference` is given, also call `Arms.H.Wall.Forget(akItemReference)` (it clears only if the board holds exactly that piece). Then the message is left for the cases it was written for. A second belt: in `Pin`, say nothing when `PlayerRef.GetItemCount(base) > 0`.

---

## Should fix, small and safe (not blocking)

### 3. MINOR, GAME. A voice lent to somebody whose own record has no voice may never be given back in that session
`src/papyrus/TM_Voice.psc:110-121` (`Lend`), `:124-143` (`Owns`). The old first line refused anybody for whom `Owns` gave None. That guard was taken out so that somebody whose voice is already ours after a load can still speak. But `fable-voices.md` 3 counted 81 of 82 people in the plugin with no voice in their own record (it comes from a template). For those `Owns` now stores None, `Lend` sets ours, and giving back is `SetVoiceType(None)`, which SKSE ignores (my memory of its source, not looked up). So her record keeps our voice until the game is restarted; `Hush` cannot put it right either (`:270-276` also sets None).
- What he would notice: probably nothing, if the game takes the voice from the template whatever the record says. If it does not, her ordinary game lines are silent for the rest of that session. Never in the save: a restart mends it.
- Smallest fix: in `Lend`, `If !own` return False (as before), and keep the new path only for `own == Real`. `fable-voices.md` 2 asked for exactly this half ("store only when own is not None").

### 4. MINOR, certain, very rare. `RoundHer` can ask for doorway number -1
`src/papyrus/TM_HouseNights.psc:248-252`, `:464-473`. The new branch runs when `PostThere` and the stand-in is switched on, also when `Post` is -1. `PostSpots[-1]` is an error in the log and reads as height 0; raiders in the middle lane south of y 0 are then moved to a side lane. `Post` becomes -1 only by pressing the board in the armory (`TM_Guard.psc:507-512`), which he cannot reach during a night, so I found no real path. One word closes it: `ElseIf Post >= 0 && PostThere && ...`.
- Also: `RoundHer` changes only `Lane`. The raider keeps walking to the middle waypoint he was already sent to and takes the side lane from the next one on (`TM_Raider.psc:484`). If the stand-in is between him and that waypoint he still meets her once; the general unsticking rule frees him. So `fable-newcomers.md` 7 (second half) is partly answered. Raid length: a side lane for the rest of the way instead of the middle; I found nothing that makes a night shorter or easier.

### 5. MINOR, certain, rare. One blow can still start a call that is thrown away
`src/papyrus/TM_Guard.psc:380-397` (`Struck`), `:336-341` (`OnUpdate`). `Struck` now sets `Wanted = -1` first (good: one blow is one point). But `Wait` still holds the old value, which is nought or less, until `Counted` runs after `Say`. If the half-second timer comes in between and she is not yet counted as speaking, `OnUpdate` sees `Wanted < 0 && Wait <= 0` and makes the next call at once; `Counted` then wipes that call. He hears a call that nobody scores. Fix: `Wait = 99.0` on the same line as `Wanted = -1` in `Struck` and in the block branch of `OnUpdate`.

### 6. MINOR, likely. After waiting, the table and the haunting's air can miss the news
`src/papyrus/TM_Home.psc:862-868` (`Waited`), `:908-914` (`Sky`). `Waited` asks whether game time has moved since `SkyAt`. If the home's own 2-second tick runs first after the menu closes, `Sky()` has already set `SkyAt` to now (and snapped the windows itself), so `Waited` does nothing: no `Haunt.Air(True)`, no `Tell(6)`. The kitchen table then keeps the old meal until he looks away, or for 45 seconds (finding 8). Nothing changes in view because of it. Fix: note the time in `OnMenuOpen` in `TM_PlayerAlias` and compare with that, as `fable-home.md` 11 suggested.

### 7. MINOR, GAME. What is done "in the dark" may not fit into the dark
`tools/spec.py:131`: the fade is black from 4.23 s to 7.05 s; the timer is 4.3 s (`TM_Home.psc:877-881`, `TM_Walk.psc:25-33`). That leaves about 2.7 s.
- Supper (`TM_Home.psc:890-896`): up to eight people are let go, moved, switched on, dressed and given a package (`TM_Folk.psc:1005-1022`), then servants sent to bed, and only then `Afresh()` with the whole of `Haunt.Dress()`. The people come first now, which is right; the windows may still change as the light comes back.
- New day at home (`:897-899`) and the morning after (`TM_Folk.psc:974-990`): the whole `Dawn` runs after `Afresh()`. People are safe (they go through `Free`). Crumbs, chips, papers and the like may appear as it gets light.
- Order is certain; whether it shows, only the game. Put on the headset list: sit at the head of the table with two of them still standing; stay home a full day in the hall.
- One more, certain and very rare: `Fall` can be reached from a press (`TM_Home.psc:1033` -> `BeginSupper`) while a tick is at its last line. The tick has already read `Falling == 0` and then registers 2 s over `Fall`'s 4.3 s (`:389-392`). People are then seated 2 s into the fade, before it is black. Fix: in `Fall`, set `Falling` before registering, and in the tick read `Falling` again after `RegisterForSingleUpdate` and register 4.3 again if it is set.

### 8. FOR THE PLAYER TO DECIDE. The meal now appears while he looks at the table, after 45 seconds
`src/papyrus/TM_Kitchen.psc:170-184`. This answers `fable-rooms.md` 1 ("the food never comes while he waits for it"): after 45 s of watching an empty table at a meal hour the dishes fade in, with a sound and a line of text. It is slow and announced, so it is not a jump; but it is a change in view, against "the kitchen table never changes while he watches unless he waited or slept" (`fable-home.md`, point 8 of the table). The two wishes pull against each other; the code chose the first. Say so in the report to him.

### 9. MINOR. `ImageSpaceModifier.RemoveCrossFade` takes away whatever is cross-fading, not only ours
`src/papyrus/TM_Haunt.psc:160-180`. If another mod of the list uses a cross-faded picture change (night-eye or survival effects do), choosing gentle or strong removes theirs, and theirs removes ours while `Stepped` still says it is on, until the next entry. Nothing sudden: both fade. Game. No fix needed; one sentence for the headset list.

### 10. MINOR, certain. The hall boards may hang another thing of the same kind
`src/papyrus/TM_Display.psc:237-246`. When the game hands back nothing for a dropped thing, the nearest thing of that kind within 300 units is hung, unless the boards already hold it. Nothing asks whether the armory holds it (`TM_Arms.Theirs` asks the boards; the boards do not ask back) or whether it is switched off. Boards and armory are on different floors, so only a loose thing of the same kind lying nearby can be taken for it. Nothing lost: the dropped one lies at his feet. Fix: skip `it.IsDisabled()`.

---

## (1) Does each fix cure what was found? By report

Checked for: save and load in the middle, leaving the cell, waiting or sleeping, a follower, a None.

**fable-arms.md**
- 2 (a look-alike picked up erases a missing one): cured. `TM_Arms.psc:845-857`: a named thing that is not ours is ignored unless one of ours never got a name; `Heard` only for un-named news.
- 3 (free pieces from a half-dropped heap): cured. `:652-656` takes the number that really left the tray; the rest stays in the tray and goes to the next place or back to him. A `Clean` running at the same moment cannot make the number too large for a single blade (it stays 1) and a heap is always dropped whole.
- 4 (one gem or key counts as a heap): cured for keys and soul gems (`:961-963`). A real stack of them laid by hand without the counting plugin is written down as 1; "Take everything back" still moves the whole stack, because the thing itself is moved (`:506-521`); only a replacement after a theft would be one piece.
- 5 (`Seek` takes anybody's thing): cured (`:582-596`).
- 6 (second hand writes over a place): cured (`:967-974`).
- 7 (things wait in the tray): cured. `Leave` (`:121-127`) hands them back with a line; `Bell` too unless a window is open (`:116-118`); `OnUpdate` asks again every half second while he is choosing (`:1017-1020`; no timer fires inside a menu, so this is not a busy loop). If the bell goes with the window open, what he chose is hung during the night or goes back at `Leave`: never lost.
- 9 (boards guess which of two; silent when nothing comes back): cured (`TM_Display.psc:231-249`), with finding 10.
- A1 of REVIEW-a (refused blade sent into the pack by script): cured. `LetGo` never picks anything up (`:1001-1004`).
- 1: NOT answered, see (3).

**fable-home.md**
- 1 (dusk and the call to the table land in the light): cured in order: the timer is set first and nothing replaces it (`TM_Home.psc:877-881`, `:389-392`), people before sky (`:890-896`), black 2.8 s instead of 1.2. See finding 7 for what is left.
- 2 (load at home makes people jump): cured. `Wake` -> `Entered(True)` -> `Settle(False)` (`:189`, `:215`).
- 3 (a new day in plain view): cured. In the house it waits for `MayFall()` and happens inside the fade (`:342-351`, `:897-899`). `LastDawn` only moves when `Dawn` really ran, so a bell or a load in between just means it is tried again. No endless run of fades: `Dawn` sets `LastDawn` before anything else.
- 4 (`Falling`, `Calling` outlive a departure): cured (`:183-184`, `:234-235`).
- 5: cured (`TM_Lord.psc:61-64`, `TM_Night.psc:1139-1141`). `Nights.Clear()` in place of `OffPost()` there also answers `saves.md` S3 for that walk.
- 6: cured (`TM_Home.psc:1284`). 7: cured (`TM_Folk.psc:393`, `TM_Lady.psc:102`, `TM_Guard.psc:154`), but see finding 1, which is in the function they now call.
- 8 (pinning catches a piece in the hand): cured (`TM_Display.psc:183-200`).
- 9 (no watchdog on "somebody is speaking"): cured (`TM_Voice.psc:166-173`, `:262-265`). After a load `Hush` stops the saved timer first.
- 11: cured, with finding 6.

**fable-household.md**: 2 cured in the props (side cards added, `tools/annex_household_props.py`; picture not opened). 3 cured (`TM_Servant.psc:258-262`; also right if the bell's `Sleep_` came first). 4 cured (`TM_Household.psc:286-296`; `Began` is cleared at bell and on a new yes). 5 cured (650 units). 6 cured (`TM_Servant.psc:103`). 1: see (3).

**fable-newcomers.md**: 1 cured (`TM_Guard.psc:135-137`, `:256-259`; `Stand` refuses while he could see it and is tried again every 8 s; not called during a night). 3 cured (`TM_Lady.psc:81-90`, `TM_Resident.psc:986-991`). 4 cured, with finding 5. 5 half done on purpose (the place is kept, `TM_Household.psc:91`; `Come` does not ask `MayRise`, which is the safe half). 7 cured for the first half (`TM_HouseNights.psc:416-418`), partly for the second (finding 4). 8, 9 cured. 2: see (3).

**fable-rooms.md**: 1 answered, see finding 8. 2 cured (`TM_Folk.psc:646-667`: whoever lives there and has settled takes the turn; with one person she is at the pot; no division by nought, because the one asked is always counted). 3 cured (`TM_Kitchen.psc:75`, `:151-153`). Bath findings 4 to 6: not in this branch.

**fable-tone.md**: 4 cured (`TM_Haunt.psc:160-180` cross-fade over 4 s; every other number of the two records now written out, `tools/spec.py`; mist fades). 1 to 3: see (3).

**fable-voices.md**: 2 cured for a wrong voice written down (`TM_Voice.psc:268-278`), with finding 3. 5, 6 cured. 1, 3: see (3).

**REVIEW-a**: F1, F2, F4 cured as above. F3 cured (`TM_Walk.psc:25-33`, `:72-78`: the long fade, hour and her place set in the dark). E6 cured: the landing spot moved 280 units, onto walking floor, 32 units from the east wall of the hall (`tools/house_layout.py:349`; whether that is too close to the wall for comfort, game). E12 cured (`TM_Walk.psc:55-62`). E13 partly (a line of text now; the wait is the same). E14 cured (`TM_Touch.psc:37-56`; nine candles, arrays of 64). A2, A6, A11 cured. A15: `Bell` now hands the tray back, which answers it better than a message.

**REVIEW-b**: A cured. B cured. C cured (`TM_Resident.psc:973-974`). D cured. F cured (four left, was seven). G cured (`TM_Servant.psc:111-120`). I cured (`TM_Folk.psc:603-609`, third clause). 28 cured (dish hull 3 high). 36 cured (`TM_Folk.psc:644`). E and H: see (3).

**haunting.md**: 2 and 4 cured (`TM_Haunt.psc:338-340`, `:160-180`). 9 partly (`:305-308` doorway case). 11 partly. The other minors I did not check one by one.

## (2) New holes hunted for

- **Loses a thing of the player's:** none. The armory still deletes nothing; every new path ends with the thing in the world, in the tray or in his pack. `Leave` and `Bell` hand the tray back by `RemoveItem` to him and make up any shortfall (`TM_Arms.psc:670-676`).
- **Locks hands or controls:** none. No new control lock anywhere in the diff. The long fade for one kind of walk moves him at 4.3 s and is called off if he leaves or the bell goes (`TM_Walk.psc:55-62`).
- **Strands a person:** none found. `Order_` now keeps one resident out of `Settle`, `Shift`, the retry and `Keep`; it is cleared by the morning itself, by the walk being called off, by leaving and by the bell (`TM_Folk.psc:497-515`, `:989`), and a walk whose timer was lost is started again on load. `Dim` is set and cleared inside one function with no way out between. Statues: finding 1 of fable-newcomers is closed and `Check` still mends "both at once".
- **A flag set for ever:** `Falling`, `Calling`, `Called`, `Rang`, `Woken`, `Began`, `Dim`, `Order_` each have a way back on load, on leaving and at the bell. `Called` counts up while a supper is laid and nobody called; it is set to 0 whenever it matters.
- **More than thirteen:** in the dark of the supper the two who rest as stone or ice get up without asking for room (`TM_Resident.psc:472`), and `Trim` sends as many servants to bed in the same dark (`TM_Household.psc:124-132`). It skips a newcomer waiting to be seen and one who has said yes; with both of those up and a full house it can be one over for that evening. Rare; say so or leave it.
- **With a follower:** nothing new looks at followers. `fable-arms.md` 1 stays as it was.
- **None:** `Seek` and `Theirs` are guarded; `Tray.GetNthForm` holes are stepped over (`TM_Arms.psc:680-690`); `Pin` see finding 2; `RoundHer` see finding 4.
- **Frame rate:** nothing per frame. `Chore` now loops six people per call and is called from `Meant`, which `Tick` calls for up to eight people every 2 s: about 100 property reads, no game calls of weight. `Something` in the haunting tries each head or thing once, a few times an hour.
- **Adult content, clothes:** nothing in the diff touches either, beyond the rank rule for a servant's dress.

## (3) Critical or serious findings of those reports that this code does not answer

No report had a critical finding. Serious ones still open in this branch:

| Report, number | What | Why it is open |
|---|---|---|
| fable-arms 1 (also saves A2) | A follower or raider who picks up a hung thing: it comes back plain, a heap as one piece | Needs the player's choice (switch hung things off during a raid, or not). Not asked yet. The hall boards at least say so now |
| fable-household 1 | No headset list for the household (pressing each servant, marks after a shift, work animations, bumping, line of sight) | `PC-FINISH.md` is not touched by this branch |
| fable-newcomers 2 | The headset test for the drills that the player asked for by name | same |
| fable-voices 1 | With the more expressive speech model neither `try` nor `make` can finish | `tools/voice.py` is not touched |
| fable-voices 3 | No headset test for voices | `PC-FINISH.md`, `REPORT.md` not touched |
| fable-tone 1, 2, 3 | Dark with pools of light, and day against night, only true in the great hall; the 5% check | Lighting work; belongs to the places branch, nothing of it here |
| engine 7 (REVIEW-a E7, REVIEW-b 5) | With the optional scene mod a resident is dressed again every two seconds and may walk off | `TM_Folk.OnUpdate` still does not ask `Main.Scenes.Running()`. REVIEW-b says the main session left it on purpose; no document says so |
| household-bugs 5 (REVIEW-b 11) | One servant may not answer a press at all | No change, and no line in a headset list |
| REVIEW-a M6 | "Put the rest back" can put quest ingredients into a chest | `TM_Sort.psc` and its button text not touched |
| REVIEW-b 8 | After an update, voices say the old sentence under new words | installer not touched |

Smaller ones still open: REVIEW-b E (the same joke twice, `tools/house_texts.py:87` and `:112`), REVIEW-b H (one servant dressed anew every 8 s out of sight, `TM_Servant.psc:195-209` unchanged), engine 15 and 16, REVIEW-a M8 and M10, REVIEW-a A5 (a sentence for the report), haunting 5 to 8, 10, 12 not checked, the documents and tests rows 37 to 49 of REVIEW-b, and the words rows 50 to 65 of REVIEW-b apart from D and F. `words.md` beyond those rows was not compared line by line.

## Not looked at
`checks/*` and the simulator changes (whether the tests still mean what they say); `data/voice-lines.json` and `voice-notes.json`; pictures; `TM_Raider` beyond the lane lines; the words beyond the four rows named.
