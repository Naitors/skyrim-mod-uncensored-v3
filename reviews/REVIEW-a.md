# REVIEW, half a: armory, saves, residents and home, haunting

Checked against `review2` (commit 503ac9a) by reading the code, 2026-12-29 12:48-13:00 UTC. Nothing was run. Line numbers are in `review2/src/papyrus/` unless a path is given.
Sources: `armoury.md` (A1-A16 here), `saves.md` (S, SA, M), `engine.md` (E1-E16, EP = "passed on"), `haunting.md` (H1-H12).
State: **fixed** = the cause is gone in the code. **partly** = some of it is left. **not fixed** = the code is as it was. Nothing in these four reports is recorded as left on purpose in the code or a document.

**Count: 63 findings. 43 fixed, 13 partly, 7 not fixed.**
Not looked at: M10 against the geometry; whether the test suite passes. Everything else in the four reports has a row.

---

## Fixes that need another look

Found while checking. None of them can lose an item or a save. All four are about something changing in plain view, which is the player's own hard rule.

**F1. The slow dusk can miss its own darkness.** `TM_Home.psc:333`, `:339-371`, `:889-891`. Order certain; how late, only the game can show.
The nine-second fade (`TM_NightFall`) is fully black from 4.23 to 5.45 s (`tools/spec.py:129`). It is started inside `Sky()` near the top of the home's tick. The 4.6 s timer is only set at the very end of that tick (`:367-371`), after `Castle.Tick`, every later room's tick, and the wall's pinning. `armoury.md` 8 put one armory tick alone at 1.5 to 3 s in a full room. If the rest of the tick takes more than 0.85 s, windows, lamps and air change after it has begun to get light again. It gets worse the more he hangs up.
The same at the table: if he sits down while a tick is running, the end of that tick (`:367-371`) replaces the timer set at `:1387` and pushes it back.
*Smallest fix:* note `FellAt = Utility.GetCurrentRealTime()` where the fade is applied (`:891`, `:1386`), and at `:369` use `next = 4.4 - (now - FellAt)`, at least 0.1. Better also: straight after `Sky()`, `If Falling > 0`, register and return, leaving the rest of the tick for next time.

**F2. The supper: people are seated only after the sky has been seen to.** `TM_Home.psc:848-850`. Order certain; visible or not, only the game can show. **SPOILER** (without: "At a once-only evening, people may still be seen changing places.")
`InTheDark` calls `Afresh()` first. That runs `Haunt.Dress()`, 67 objects asked one by one, plus switches and air. `ToTable()` comes after it, with at most 0.85 s of black left. `engine.md` 3 asked for no slow calls before the move.
*Smallest fix:* swap them: `ToTable()` first, then `Afresh()`.

**F3. The morning after: she arrives later than before, and the windows turn from night to day in view.** `TM_Walk.psc:64-67`, `TM_Folk.psc:941-946`. Order certain; how visible, only the game can show. **SPOILER** (without: "One kind of morning at home: the light may jump just after the picture comes back.")
The walk fade is black from 0.40 to 0.85 s. Before, she was put in place at about 0.75 s, inside the black. The new `Afresh()` at `TM_Walk.psc:66` now runs before that 0.3 s timer is even set, so she is placed after the black, one meter from him. Then the clock jumps, the whole `Dawn` runs, and only then the windows change (`:946`), or on any home tick in between.
*Smallest fix:* at `TM_Walk.psc:63`, for `How == 3`, set the hour and place her before `Afresh()`, all in the dark (a small `Folk.Later()` holding lines 937-942), and leave `Dawn` for after. For all other walks, set the 0.3 s timer before `Afresh()`.

**F4. A load made at home moves people even while he is looking at them.** `TM_Home.psc:210`, `TM_Folk.psc:458`. Certain in code; how long after the loading screen, only the game can show.
`Settle(True)` assumes he is only just coming in. `Entered()` also runs on every load inside (`TM_Home.psc:183-184`), after the self-check, so he may be looking already. Anybody walking somewhere, or away from where the hour wants her, and with a goal more than 280 units from him, is simply put there. The old code at least left whoever he was looking at.
*Smallest fix:* `Folk.Settle(True)` only when he came through the door. From `Wake()` call it with `False`: whoever he can't see still jumps, everybody else walks.

---

## Still open, worst first

| What the player would have noticed | Source | State | Proof | Smallest fix |
|---|---|---|---|---|
| Lays a bundle down by hand in the armory and gets one piece back | A1 | **partly** (rare, but the rest would be gone for good; only the game can show it): solved for arrows, gems, ingots and potions. Several equal weapons or armor pieces dropped as one bundle still count as 1, and are sent into the pack by a script when refused or when there's no room | `TM_Arms.psc:933-934`, `:970-972`; fixed part `:935-940`, `:704-707` | In `Lay`, ask `GetRefCount` for blades and armor too when that plugin is there. In `LetGo`, never `Activate`: let it lie, like everything else |
| Hangs a quest or scripted blade on a hall board and it just falls down | A2 | **partly**: armory fixed (it looks for the thing and writes it down). The hall boards still trust the game | Fixed `TM_Arms.psc:468-478`, `:568-580`, `:636`; open `TM_Display.psc:221-224` | In `TM_Display.Put`, if nothing usable came back, look with `FindClosestReferenceOfTypeFromRef` as `Seek` does; otherwise say it lies at his feet |
| SPOILER: everybody pops into a chair around him at the supper. *Without:* at one special evening, people appear out of nowhere | E3 | **partly**: now behind a slow fade, but see F1 and F2 | `TM_Home.psc:1378-1388`, `:848-850` | F1 and F2 |
| At home it never got dark or light, not even after sleeping | H1 | **partly**: waiting, sleeping, long stays and entering all work. One special morning still changes in view (F3), and dusk can miss its dark (F1) | `TM_Home.psc:831-839`, `:863-897`; `TM_PlayerAlias.psc:40-60` | F1 and F3 |
| With the optional scene mod: she is dressed again every two seconds, and may walk off mid-scene | E7 | **not fixed** | `TM_Folk.psc:554-561`, `:568-615`: no question about a running scene (the household has it, `TM_Household.psc:274`, `:330`) | At `TM_Folk.psc:551`: `If Main.Scenes.Running()`, register again and return |
| Wishes home by day and stands nose to nose with somebody | E6 | **partly**: she no longer gets the same corner every time, so it is rarer. The place itself has not moved: still 78 units (1.1 m) from the landing spot | Corner rule `TM_Resident.psc:536`. Positions in `build/spec.json`: `TM_R2_corner1` to `TM_HomeSpot` 78; seats 5 and 2 at 244 and 271 | Move that corner to 300 units or more away (`tools/house_layout.py:348` and its data). Add a check of every standing place against `TM_HomeSpot` |
| After wishing home, nothing happens for some seconds, and a step through a door is taken back | E13 | **partly**: the wish can't be made twice now. The wait is the same | `TM_Home.psc:1242-1252`: `Dawn`, `Unbolt`, `Settle` and `Tell` still come before `Walk.Go` | Start the fade first and do the work in the dark, or keep the quick path (`Walk.Go` first) when no `Dawn` is due |
| Presses a rack or board with one of two equal blades, and the wrong one goes up | A6 | **partly**: armory asks which. The hall boards still let the game choose | Fixed `TM_Arms.psc:223-225`, `:317-320`; open `TM_Display.psc:220-221` | In `TM_Display.Put`: if he carries more than one, say so and hang nothing. By hand it always works |
| Only weapons can be lifted off by hand; helmets, books and gems can't | A5 | **not fixed**: can't be in Papyrus, and nobody tells him. Nothing on the armory in `PC-FINISH.md`, and `REPORT.md:57` only says that pressing always works | `TM_Arms.psc:550`, `:772` | One line in `REPORT.md`, "Weapons lift off by hand; for everything else, point and press", and a headset test: one single thing out of the middle of a full case |
| Two hands, or hand and menu, in the same second: one thing hangs there but isn't written down, and falls after a load | A11, M2 | **partly**: when the menu is second, it steps aside. When the hand is second, it still writes over the other | Fixed `TM_Arms.psc:513-528`; open `:918-944` (place chosen, then several game calls, then written without looking again) | Just before `:942`: `If Base[i] && Things[i] != akRef`, take `NearestFree` again, and `LetGo` if there is none |
| Quest ingredients, soul gems or ore go into a chest with "Put the rest back", and a quest stalls | M6 | **not fixed**; the button doesn't say so | `TM_Sort.psc:203-214`; button text `tools/house_texts.py:698` | Button: "Put the rest back (favorites stay)", and one line in the report: mark quest things as favorites |
| Hands feel slow: a gesture takes longer than it should | E14 | **not fixed** (script unchanged) | `TM_Touch.psc:69-72`, `:92-103` | Read the candle positions once in Setup; while `Asked`, skip `CandleNear` and `Nearest` |
| Something put up at the moment the bell rings seems gone until morning | A15 | **partly**: every message now names the thing. Nothing is said about what waits in the tray, or about an empty peg in its first 20-40 s | `TM_Arms.psc:505`, `:716`, `:797`; bell `:112-116` | In `Bell()`, if the tray isn't empty after `Unload`: "What you were putting up is in safe hands until morning." |
| Brightness jumps when the setting is changed, and after each raid (gentle and strong only) | H4 | **partly**: outside is right at once, and after a load. The jump inside is still there | Fixed `TM_Main.psc:402-403`, `TM_Home.psc:186`; open `TM_Haunt.psc:159-173`, `:425-427` | Low. Change it only in the dark of a fade (`InTheDark`), or on the next entry |
| Three equal things up, two of them missing at once: one is not replaced | A13 | **partly**: rarer, because a missing thing is settled after one round | `TM_Arms.psc:816-833` | None worth it. Say "left on purpose" |
| Stolen and honest goods in one heap come back all as one or the other | A7 (third point) | **not fixed**; the report itself said no fix is worth it. The other two points, soul gems and heaps over 30,000, are fixed | Fixed `TM_Arms.psc:622-628` | Say "left on purpose" |
| The optional scene mod is only half installed: she agrees, and then nothing happens | E16 | **not fixed** (script unchanged) | `TM_OStim.psc:87`, `:98`, `:109` | A second later ask whether a scene is running; if not, take the older way, the fade |
| After a later version of the mod: rooms in the wrong state in a running save | M8 | **not fixed**. No danger today (no old saves); it matters from the first update on | `TM_Switch.psc:19-37` copies by position; `TM_Home.psc:169` only sets the version number | Add new switches only at the end, and let a check compare the order with the last release. Or, when the number changes, call `Castle.Put` and `PutBelow` |
| After sleeping, a new piece of the castle stands where he, a follower or a dropped thing is | M10 | **not fixed**, not looked at by anybody. Only the game can show | `TM_Castle.psc:105-125` | One line for the headset list: look round with a follower at each new state of the hall |

(In the count A7 is partly fixed, and A11 and M2 are two findings.)

---

## Fixed, worst first

| What the player would have noticed | Source | State | Proof |
|---|---|---|---|
| His own enchanted blade is replaced by a plain one and the real one destroyed, if his pack won't take it | A4, SA1 | fixed: nothing is ever deleted. The real one lies at his feet and he is told | `TM_Arms.psc:495-509`; there is no `Delete` left in the script |
| One more copy of a lost thing every 40 seconds, for ever, all in the save | A3 | fixed: once, into the chest, with a message | `TM_Arms.psc:783-798` |
| A blade that vanished is silently replaced by a plain copy | SA2 | fixed: it looks for the real one first, then says by name that this one is plain | `TM_Arms.psc:786-797`, `:700-717` |
| After every raid the front door of the home stays bolted | S1 | fixed, with a test for a night kept, lost and walked out of | `TM_Home.psc:240-243`, called at `:203`, `:322`, `:1248`; `checks/house.py:344` |
| SPOILER: the last night never ends if his lordship catches him again and again. *Without:* one long night could go on for ever | S2 | fixed: he remembers how long he has been up, there's a limit of 40 minutes, and a lost timer is started again. Low health from another cause still counts as being caught, but no longer starts the clock over | `TM_Lord.psc:62-72`, `:86-102`; `TM_Night.psc:494`, `:1008`, `:1214-1219` |
| SPOILER: after walking out of a raid, the guard is there twice and it snows indoors. *Without:* leftovers of a raid stay in the house | S3 | fixed, both when the night is wound back and before the next one | `TM_HouseNights.psc:179-185`; `TM_Night.psc:1028-1030` |
| She asks him along, and then stands beside him from nowhere | E1 | fixed | `TM_Resident.psc:1003-1010` |
| At the turn of the hour, after waiting or sleeping, people pop up in plain view | E2 | fixed: at once only if he would see her neither go nor come; otherwise on foot, or later. One new gap on loading: F4 | `TM_Resident.psc:399-404`, `:435-451`; `TM_Folk.psc:319-352`, `:458`, `:654`; test `nobody_comes_or_goes` |
| SPOILER: leaves the table and the only great supper is over for good. *Without:* a once-only evening is lost if he leaves in the middle | E4 | fixed: it is held again another evening; if he only steps away they wait two minutes | `TM_Folk.psc:448-452`, `:485-492`, `:984-993` |
| SPOILER: the morning after, she jumps away and back beside him. *Without:* one kind of morning at home begins with a jump | E5 | fixed as reported: she stays put while the others go about the morning. But see F3 | `TM_Folk.psc:456`, `:942-945` |
| SPOILER: statue heads turn while he looks at them. *Without:* something in the hall changes while he looks at it | H2 | fixed: only behind his back beyond 600 units, or beyond 2,600. Whether turning only his head counts is for the headset, and is on no list yet | `TM_Haunt.psc:305-311` |
| SPOILER: four statues without heads after a short sleep. *Without:* the hall's new state is missing pieces after a short sleep | H3 | fixed | `TM_Castle.psc:126` |
| Things on the hall wall lie on the floor after some loads | S4 | fixed: held up again every 25 seconds while he is in the home | `TM_Home.psc:353-358`; `TM_Display.psc:177-194` |
| Presses a stand and nothing happens | A8 | fixed: the regular look round no longer locks the stands | `TM_Arms.psc:133-154`, `:747-750` |
| Lays a book in a case, it opens in his face, and later there are two | A9, SA3 | fixed | `TM_Arms.psc:933-934`, `:968-976` |
| Puts a key of the house away and gets another | A10 | fixed: nothing of the house's own can be put up | `TM_Arms.psc:452` |
| Lays a bucket on a shelf by hand and it is gone later | M1 | fixed: only what a pack can hold stays up | `TM_Arms.psc:896-900`, `:960-965` |
| A heap taken from a case is noted as one piece | M4 | fixed: counted if a plugin can, otherwise marked as uncounted and never moved by a script | `TM_Arms.psc:932-941`, `:704-710` |
| SPOILER: gives somebody a hat and it was his best helmet. *Without:* gives a helmet away and it was his best one | A16 | fixed: named first; worn and favorite ones only when there is no other | `TM_Main.psc:863`, `:883-905` |
| A second copy after grabbing something on the way out | A12 | fixed | `TM_Arms.psc:808-813` |
| One unknown thing in the tray hides everything behind it | A14 | fixed | `TM_Arms.psc:598-606` |
| After "Take everything back", a really lost thing isn't noticed | M3 | fixed: three seconds without listening | `TM_Arms.psc:244-247`, `:827` |
| Two hands let go at the wall at once, and one thing falls after a load | M5 | fixed: up to four at a time | `TM_Display.psc:26`, `:77-104` |
| A missing chest would have swallowed what was sorted | M7 | fixed: it goes back to him | `TM_Sort.psc:108` |
| The mod works on every change of place anywhere in the world | M9 | fixed: it stops at once when there is nothing to mend | `TM_Castle.psc:109-114` |
| Somebody new greets him with a stock line of the game first | E8 | fixed | `tools/spec.py:188`, `tools/house_spec.py:67`; `TM_PkStayQuiet` has flags 64 in `build/spec.json` |
| Somebody moved in while he was out, and her bed and things are missing | E9 | fixed | `TM_Home.psc:231-233`; `TM_Folk.psc:445-447` |
| Waits a whole day at home and it is never a new day | E10 | fixed | `TM_Home.psc:335-338` |
| She should change places but stays put, or stirs the air | E11 | fixed in code; whether she sets off, only the game can show | `TM_Resident.psc:430-431`, `:508-510`, `:591`; `tools/house_spec.py:62` |
| Walks out on an invitation and is pulled back to bed anyway | E12 | fixed | `TM_Walk.psc:46-52` |
| Two residents missing in the bug report | E15 | fixed | `TM_Health.psc:103` |
| A new servant isn't noticed as met, and nobody else ever comes | EP1 | fixed enough: pressing her counts too. Being seen still needs 4 to 13 m | `TM_Household.psc:207`, `:419-424` |
| A servant pops up at her work in plain view | EP2 | fixed | `TM_Servant.psc:396` |
| Hears whispers lying in his own bed | H5 | fixed: measured from the bed itself, 700 units | `TM_Haunt.psc:272` |
| SPOILER: statues turn once and never again. *Without:* something that should change while he is out stops changing | H6 | fixed | `TM_Haunt.psc:326-329` |
| A far door or a hum in the middle of somebody's subtitles | H7 | fixed: eight seconds of quiet after every line | `TM_Haunt.psc:192-196`; `TM_Voice.psc:75` |
| A third of the small changes can't be seen | H8 | fixed | `TM_Haunt.psc:348-351`, `:360-362` |
| Sounds from the room he is standing in, "overhead" from below | H9 | fixed | `TM_Haunt.psc:275`, `:287-289` |
| The same door ajar at every other homecoming | H10 | fixed: one in six, or one in three | `TM_Haunt.psc:108` |
| Choosing the gentle setting straightens everything in front of him | H11 | fixed for heads and doors: next time he goes out. Mist and brightness still change at once, which he asked for | `TM_Haunt.psc:425-437`, `:92-95` |
| Nine lamps he can't see cost frame rate in every raid | H12 | fixed | `TM_Haunt.psc:118-122` |

`engine.md` also listed where the simulator is kinder than the game. Done: the player's field of view, a watch for sudden jumps, a new test that walks round the house. Open: time passes in scripts only when a test asks for it (`checks/world.py:529-531`). `the_light_goes` in `checks/house.py` does not ask. That is why it cannot see F1 to F3: a test of the fades with slow scripts switched on would.
