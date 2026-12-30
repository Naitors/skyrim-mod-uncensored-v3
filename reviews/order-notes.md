# order-notes: where the CODE (or a line the player reads) should change, not the text (SPOILERS)

Read at review2 (503ac9a). Paths relative to it. "Certain" = follows from script and data; nothing was run in the game or the simulator.
`order-patch.py` describes the code as it is today. If you make one of the changes below, take back the wording named under it.

## A line says one thing, the game does another
1. **The guard's gifts don't match her words.** `src/papyrus/TM_Guard.psc:511-526`, lines in `tools/guard_texts.py` ('gift'). Certain. At 12:55 both were already corrected, uncommitted, in the live worktree (agent-aefb2...); the patch already speaks of the septim.
   - First gift: "Nine arrows." He gets 6. Fix: 9 in the first `AddItem`.
   - Fourth gift: "One septim. Stood on it ninety winters. It's a bit flat." He gets 4 arrows (`Return 3` after `Arrows[last], 4`). Same again for every third gift after the pebble. Fix: give one gold piece there (`H.Castle.Gold`, which `TM_Castle` already holds).
2. **The lady sits in her chair before she ever has.** `TM_Resident.psc:526` (`PickCorner`), `:497` (`Code`), `tools/house_layout.py:41` (her row in `CORNER` has stage 0). Certain. Corner 0 is her chair, and she may be sent there from Restored on. After the second moment the box says "Then, for the first time, she sits down in it." Fix: in `PickCorner`, `If k == 0 && (H.Castle.Stage < CornerFrom || (Who == 6 && Done < 2))`; the two standing places take over. If done: in the patch, "Places" of Isveig, "(sitting in her chair, or standing near it)" becomes "(standing near her chair, and after the second moment sitting in it)".
3. **The warm stone never gets into the bed.** `TM_Guard.psc:178`, one reference on the chest (`tools/annex_guard.py`, `STONE`, whose own comment says "At night it is in it"). Her line: "There'll be a stone in your bed, nights." Certain. Fix: a second reference in the bed, the two swapped in `Dress` by the hour when he is out of the bedchamber; or change her line to "on the chest by your bed". If built: take "Nothing moves it" out of the patch.
4. **"One statue stands on the other side of the hall."** `tools/guard_texts.py` ('notices'), `tools/annex_guard.py` (`STATUES`). Certain from the numbers: plinth (-2612, 1536), second place (-2560, 930); the hall runs from x -3848 to -2168. She is on the same side, 6 m further along, across from the way in. Fix the line ("One statue stands on the other side of the way in.") or move the second place west of the nave.
5. **The snow and the whispering.** The lady: "whatever they'd been whispering to keep it up, they won't say it again." `TM_HouseNights.LetItSnow` stops them and takes 1 Nerve, no more. Certain. A small true version: no `Shake(2)` in `TM_Raider` ("a person is a relief") for that party for the rest of the night. That touches how hard nights are, so measure them again; or shorten her line.

## Rules of the household that no script keeps
6. **The sewn servants can be heard.** They wear `ClothesFarmBoots01`. Hem and Tuck were meant to be silent, and it would suit the tone. Way: boots of our own whose armor addon has no footstep set (a vanilla mesh is only referred to). Only the game can show whether that is quite silent. If done: put "without a footstep" back.
7. **Nobody steps out of the lady's way, and nobody walks round the guard.** No script for either; the patch says it is told. A cheap version: in `TM_Household.One`, when the lady is within 300 units of a servant who is at work and he can see neither, `Next(k)`. Not needed.
8. **Cinder and Drift share the servants' hall between nine and eleven at night.** `tools/annex_household.py` `TASKS`: (4, 18-23, at -1234, 2067) and (7, 21-24, at -1352, 1557), 7.5 m apart. The old text said never nearer than a room apart; the patch says "the length of a room", which is true of these two spots and of their beds, though their ways may cross for a moment. To get the old sentence back: end Cinder's at 21 and begin Drift's at 24.

## Told, never shown. Left as story, marked in the patch where it read like a feature
- Aslaug and Tove pinching out the taper; Azhkarra's one fault a day; the flames that stand up straight near the lady; the lady going round him in the dance; the minute at the guard's post (it is five seconds near her).
- The braid and the moss are on the guard's statues only. Walking, she has the borrowed face's hair, and still says "That's the moss" when touched. A piece of moss as a worn piece (`more` in `data/house.json`) would make it true.

## In the early half of the file (outside the task)
- Patched, because a later session could get it wrong: who may take part in adult content (table in section 1, limit 3) and how many people may be up.
- Not patched: limit 5 and section 3 (old saves) are void; "Version 3: the castle" says so. Section 5's plan is history, as it says itself.

## Soon out of date
- The three small helps that are being built (`TM_Slate`, `TM_Indoors`, `TM_Score`) are in neither the file nor the patch. When they are merged they need a short section of their own, a word in "Bell pulls" and "The setting" (the settings menu gets one more entry), and their scripts in section 11.

## Not looked at
- Sections 8 to 10 line by line (moments of the six, crews, odd nights), the six's own chapters, and every number in "Compared" (section 7).
