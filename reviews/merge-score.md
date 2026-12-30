VERDICT: merge after fixing 3 things

Branch score, `a81ac88` on base `5a92962`, compared with review-fixes `c85919a` and with places `6c35b9c`. Read only: nothing was built, run or rendered. Paths are in the score worktree unless another is named. SPOILERS below.

No way was found to break a save, lose an item, strand anybody or make a raid easier. It does what was asked.

## To fix first

**1. The record numbers clash with the other two helps, and git does not say so. Serious at the merge, easy to avoid. Certain.**
- `data/formids.json`. The builder's report says the new ids are "not committed", but the last commit committed them: 24 numbers, 11518 to 11541.
- Slate and indoors count on from the same 11517. A trial merge of the three files in a scratch folder gave no conflict and left 11518 on three records (`TM_S_scoremark1`, `TM_SlateBase`, `TM_IndoorsMenu`) and 11519 on two (`TM_S_scoremark10`, `TM_Slate`).
- `src/plugin/Program.cs:27` refuses a name used twice, not a number used twice, so the plugin is built with different records under one FormID. No check looks for that. `links()` in `checks/files.py` may stumble over it, with a message that points elsewhere. In the game one of the records would replace the other (my memory of the engine): no slate, no menu for the candle, or missing strokes.
- Fix: for each of the three helps, keep the integration branch's `data/formids.json` at the merge and let the build give out the numbers. Worth one line in `checks/files.py`: no number twice.

**2. From the second raid in one sitting on, the self-check reports a fault that is not there. Minor for the player, but it can turn a check red. Certain from the code.**
- `src/papyrus/TM_Score.psc:163`. `TM_Night.Begin` sets `Phase = 1` (review-fixes, `TM_Night.psc:328`), then runs `Health.Check()` (332), and only then the bell (333). At that moment the board still hangs and `Meant()` is already 0, so `Check()` calls it wrong and `BadWas` becomes 1.
- `BadWas` goes back to 0 only at a check in peace: a load, or walking in from outside. Two raids without either make it 2, and the log says `[TALLOW] PROBLEM: 1 things will not go where they should be in room 9`. `Life.sound()` in `checks/house.py` counts such a line as a failure.
- `checks/try_score.py` misses it, because its `night()` (line 111) rings `H.m_bell()` itself and never goes through `Night.Begin`.
- Fix: `If !Board || H.Night.Phase != 0` / `Return 0` at the top of `Check()`; the bell takes the board down anyway. In `raid()`, begin two nights running through the real `w.night.m_begin(6)` and end with `s.sound()`.

**3. The board hangs in the one corner no lamp reaches. Its place is certain; how dark it looks only the headset can show.**
- `tools/annex_score.py:7` puts it at (-2063, 1485, 788), "under the lamp". The lantern above it (`ar_lamp_` at -2070, stages 2 and 3) is only a mesh. The light for that wall is `TM_L_ArmsPool` at (-1770, 1584, 848), 314 units from the board.
- Its radius is 330 on this branch, so about a tenth of its strength arrives. On places the radius is 287, so nothing does. The windows' lights do not reach the corner either, so this holds by day as well. The duty board beside it is 227 away and stays lit.
- What is left is the room's ambient light (.27 / .29 / .34). Chalk on black keeps its contrast, so it can probably be read close by, but it will look gray under a burning lantern. `looks()` measures only how wide a stroke is, never the light.
- Fix: give the lantern a light. `TM_L_ArmsSeat` exists (radius 150) and is used at stage 1 only; a second one at about (-2070, 1520, 832) on `l23` is 55 from the board. The places agent has this very line open (`annex_arms.py:59`), so it belongs there, together with the count of lights per wall ("three is the most", line 58). Add to `looks()`: at stages 2 and 3 some light reaches the board at under .8 of its radius.

## Smaller

**4. After his best is reached, nothing tells him that the day's edge was earned.** `TM_Score.psc:120`: the words come only with a new best. Once that is ten, a good round says "10 of ten." for ever, and the edge comes silently. The board and the active effects do show it. The builder did this on purpose, by the rule it was given. If you want a word: `ElseIf warm` with "Your arm is warm for the road.", at most once a day. Certain; a matter of taste.

**5. The headset row asks for something awkward.** On the bench he sits with his back to that wall; the board is about 110 degrees to his left and seen at a slant. Ask whether it can be read from the mark in front of the bench (116 units away, about 33 degrees off straight). The comment "low enough for a hand from a chair" is generous too: the lower edge is 1.46 m up. Point-and-press works from the mark, seated or standing.

**6. The builder's report has no results.** `@@VIEW@@` and `@@TESTS@@` were never filled in, and I found no saved output of `try_score`. Run at the merge: `try_score`, `try_guard`, `try_bath` (it handles `m_dispelspell` as well), `house ask`, `files_`, `view_`.

## Against the newer scripts (review-fixes)

- **Everything still fits.** `Guard.Her.Here`, `Guard.OnFloor()`, `H.Night.Phase`, `H.Sw.Shut`, `H.Dawns` and the call `H.Handy[2].Scored(Good)` in `TM_Guard.Finish()` are unchanged. `TM_Annex.psc`, `annex.py`, `annex_arms.py`, `annex_guard.py` and `checks/try_guard.py` are the same in both. It uses nothing of `TM_Arms.psc`.
- The one line in `checks/world.py` merges without a conflict.
- "One blow counts one point" suits it: it hears only the final number.

Two things in `TM_Guard.psc` itself (review-fixes, not this branch), for whoever fixes that one:
- **Line 351, too slow.** `Say(11, ...)` comes before `Wanted = -1`. Speaking lets other calls in (`Mouth.MoveTo` waits), so a blow in that moment counts, and the same call is then counted again as too slow: a round of nine. On the last call `Finish()` runs twice and "N of ten." appears twice. The score survives it: no second edge and no second best. Fix: `Wanted = -1` first, as line 347 has it. Likely, rare.
- **Lines 386 to 398, new with the fix.** `Wanted` is -1 while she speaks, but `Wait` is still used up from the last call. If `OnUpdate` comes just then, she calls the next one, and `Counted()` wipes it: he hits what she called and nothing counts. Fix: `Wait = 2.4` beside `Wanted = -1` in `Struck()`. Likely, now and then; the round still has ten counted calls.

## Looked at and clean

- **More than once a day:** no. Another of the house's days, another calendar day and eight hours are all needed, and are written down before the cast. Two calls at once could at worst renew the same spell. Tested well, including forty mixed days.
- **After switching off:** the effect is dispelled, the board and strokes go, press and score do nothing. Best and day are kept on purpose, so off and on gives no second edge.
- **Raids:** the bell takes the effect off before anybody comes, `Phase` is set before the bell, and `Scored()` refuses in every phase but 0, including the gap between two halves. The other gift with the same strength is a separate spell and is left alone, as before.
- **Save and load:** best, day and hour are saved properties; the board is put right from scratch on every load at home.
- **A drill stopped halfway** (floor, word, bell, leaving) never reaches `Finish()`, so nothing is kept or said.
- **Skill and gold:** none. The dummies and targets are things, not people.
- **Overlaps:** none. 22 units to the duty board, about 7 to the shelf with the oils, the lantern well above; no spot where anybody stands or sits is in the way. `looks()` compares only things with a name of their own, so it would not notice furniture that `dress.py` places; I compared those by their sizes.
- **Cost:** 218 + 110 = 328 triangles and 2 draw calls at most (one shape in each mesh), only in the armory. From all the over-limit places in `build/g_view.txt` (the eight views stand on six spots) the board lies at least 5 degrees outside the armory's doorway, so it adds nothing there. The full-armory count (finding 4 in `frame.md`) grows by 2.
- **Sudden things:** the board is never hung while he is on the floor, except with his own first round or his own press on the switch.
