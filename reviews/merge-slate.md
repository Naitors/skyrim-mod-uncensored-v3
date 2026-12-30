VERDICT: merge after fixing 3 things (findings 1 to 3; none can cost a save, an item or a frame), and with the FormIDs redone at every later merge (finding A)

# Review of `wt-slate` (idea 1, the slate by the door). SPOILERS from "Findings" on

Read: the whole branch against 5a92962, and every script it touches as it stands in `wt-review-fixes` (c85919a). Nothing was compiled, built or simulated. Only the view count was done over, for views that contain the slate, with the frame branch's own code and data in a scratch copy (it gives that branch's own worst view back exactly: 997,545 / 498).

## What it does (spoiler-free, for the player)
A small school slate hangs in the low passage just inside the great hall: on your right as you come in on foot; if you wished yourself home, go to the hall's way out toward the barrow, and it is a few steps in, on your left. Press it once and it tells you in at most four short lines what is waiting: something to collect, somebody who wants a word, somebody new, a repair to go and see, a meal that is out or something done in the oven. If there is nothing, it says so. Reading it uses nothing up. It is on from the start; any bell pull > "A word with the house itself" > "Small helps..." > "The slate by the door, on or off" takes it off the wall altogether, and puts it back.

## Headset test
| What to do | What you should see | What to report if not |
|---|---|---|
| Come in on foot, walk to the end of the low passage, press the slate on the right-hand wall. Go and do the first thing it says, come back, press again. Then switch it off at the bell pull beside that doorway ("A word with the house itself", "Small helps...") and look at the wall; switch it on again | Chalk you can make out as chalk, also after dark; up to four lines, each readable to its last word before the next pushes it away. The second time the thing you did is gone from it. Switched off: a bare wall, no peg. On: it hangs there again | Which line was cut off, or went by too fast; what it said, and what was really there; whether the chalk glows too much or the slate is a black square; whether the pointer finds it easily |

## What it costs, and where
- **2 draw calls, 424 triangles** (`tm_doorslate.nif`: the slate, frame and stubs; the chalk, which gives its own light). No timer, no tick, no light.
- It hangs at (-2030, 1440), its middle 98 units (1.4 m) up, on the north wall of the passage `HW`, 2 m in from the hall's doorway. In the room list of the frame branch it still belongs to `HW` (that room now ends at y 1442, the slate's origin is at 1440).
- **It is not in the hall's worst view** (-3773, 2872, heading 135, looking 28 up): the wall is between. That view stays 997,545 / 498.
- It can be seen from the hall through the passage door. Stage 3, everybody at home and a follower: in the checker's own places in the hall 161 of 1,632 views hold it, the heaviest 881k / 444. In about 6,400 further views I aimed at it from 3,000 places the heaviest are 954k triangles and 482 draw calls (from the hall's west wall opposite the door, looking 28 up). All inside the limits, with the slate counted. `annex_slate.shown()` names it, so `checks/view.py` will count it by itself after the merge.

# Findings, worst first

**A. FormIDs clash with the next two helps, and nothing would notice.** `data/formids.json`. *At the merge, not a fault of this branch. The clash is certain; what the game does with it is from memory.*
`TM_SlateBase` is 11518 here, `TM_IndoorsMenu` is 11518 on `wt-indoors`, `TM_S_scoremark1` is 11518 on `wt-score`; `TM_Slate` is 11519 here, `TM_S_scoremark10` there. The lines stand in different places of the file, so git merges them **without a conflict** (tried with `git merge-tree`). `src/plugin/Program.cs:27` takes the numbers from the file as they are, and `checks/files.py:19-21` looks for double names but not for double numbers. The plugin would hold two different records under one number, and one of them would not exist in the game.
*Fix:* at each of the three merges keep the integration branch's `formids.json` and let the build add the new names. And one line in `checks/files.py` after line 20: any FormID that occurs twice is wrong.
With `wt-review-fixes` itself there is no clash: it adds no ids, and `TM_Kitchen.psc` and `TM_Resident.psc` merge without a conflict.

**1. "The great hall has been mended" can practically never be read.** `TM_Slate.psc:145`, `annex_slate.py:16`. *Certain from the code. Minor, but it is one of the things the slate was promised to say, and the test says it works.*
`Castle.Unseen` is cleared by `TM_Castle.Tick` (`TM_Castle.psc:277-283`, every 2 s) as soon as he is within 1,500 of the hall's middle and in a part of the place from which the hall is seen. The passage is such a part (`SeenHall` = 0x3FEF0B00 has its bit). Walking in, that begins 811 units before the slate, so the hall has told him itself ("News") before he can press; by the candle he lands in the hall. Four of the seven NEWS lines (the odd sums) are dead. `tells()` sets the flag by hand and reads in the same instant, so it passes.
*Smallest fix:* leave the hall out: `isNew += 2 * UnseenBelow`, and three texts instead of seven (below, somebody new, both). The way below is told rightly: that flag lasts until he goes there.

**2. For one of them it promises a thing and she hands over something else, up to about ten times.** `TM_Slate.psc:120-131`. *Certain. Minor.*
"Talk" with Isveig first asks `H.Folk.Lady.Remark()` (`TM_Resident.psc:793`, `TM_Lady.psc:361-392`): one sentence for each stage of the hall, each lit room, each step below, and one a day after that. Only when all of them are told come her queued words and then her gift. She comes late, so there are many at once (she also says one by herself every two minutes while he is near). The slate says "Isveig has something for you." and never that she wants a word; he presses "Talk", hears about the smithy, and the slate still says the same. The other seven are right: Steinvor's remark on last night is counted, and for the rest the words stand on the second line.
*Smallest fix:* a question in `TM_Lady` that only looks (the same four conditions, nothing written down), and `|| (i == 6 && f.Lady.HasRemark())` in line 123. Then both lines stand there and the order explains itself.

**3. The self-check can report trouble where there is none.** `TM_Slate.psc:63-69`. *Likely; only the game can show. It goes to the log only, but that log is what gets read when something is wrong.*
`Night.Begin` sets `Phase = 1` first and then runs the self-check, before the bell has reached the house (`TM_Night.psc:328-333`). So at every bell it is `Check()` itself that takes the slate away, and it asks `IsDisabled()` in the next line. `DisableNoWait` is documented as not waiting until it is done, so the answer may still be "no", and `BadWas` becomes 1. Two raids in one stay, with no load and no coming home between (each of those checks again and clears it), give "1 things will not go where they should be in room 7". The simulator switches at once, so no test can see it.
*Smallest fix:* at the top of `Check()`: `If H.Night.Phase != 0`, `BadWas = 0`, `Return 0`. The bell comes right after and does the work.

**4. The tests try the slate against flags, never against the house.** `checks/try_slate.py`. *Certain.*
They are good at what they do: `looks()` compares everything every script remembers before and after a reading; off, loads, the bell in the middle of a reading and strangers' names are all there, and would be caught. But `tells()` sets each flag by hand and compares with a line chosen by the same flag. `life()` lives 32 days and only counts lines and letters. So a line that is **wrong or stale** is not caught, which is what let 1 and 2 through.
*Fix:* in `life()`, after each reading, hold the lines against the house: whoever stands in the second line has `HasWord()` or `MomentReady()` (or a remark); a meal that is named is standing there (`K.p_meals[k].on`) and pressing it gives a plate; "The kettle" gives a key. And once a week do what the first line says (talk until the gift has come), read again, and it is gone. That also covers a flag changed later in another script.
**No result of any run is written down** (no report; the last commit is "UNFINISHED", and the tests were last changed after the last build). Before the merge is pushed: `try_slate`, `try_kitchen`, `try_household`, `house.py`, `files_`, `solid_`, `tone_`, `view_`.

**5. It hangs where no lamp reaches.** `annex_slate.py:6`. *Certain that none reaches; whether it is too dark needs the check.*
The nearest lamp is 166 away and carries at most 110, and it comes only with the fifth room. The slate and its frame have the bare minimum of light, and only the chalk shines by itself. The player's rule: nothing he can use is darker than about 5% after dark. `checks/tone.py` (`murk`) asks exactly that for every such thing at all four stages; run it at the merge, and again after the places branch, which changes lights. If it fails: more chalk or a paler frame, not a lamp.

**6. Whoever comes home by the candle doesn't see it.** *Certain by the plan. A choice, not a fault.*
The candle puts him down at (-2398, 1962), about 11 m of walking away and facing away from that door; the slate can't be seen from there. For the usual way home, "one press on arriving" is a small detour. A place in the hall itself would cost 2 of the last 2 draw calls if it fell into the worst view. I would leave it and say where it hangs in README and PC-FINISH, as above.

**7. Switching it on can say something untrue.** `TM_Slate.psc:53-61`. *Certain, trivial.* The settings can also be reached by the bug-report power, before the hearth is lit or in the middle of a raid. "The slate is back beside the way into the hall" is then said although it isn't yet. *Fix, if wanted:* say that line only if `Wanted()`, otherwise "The slate will be back when the house is quiet."

## Asked for in particular, and clean
- **A flag set by asking:** none. Everything `Reading()` calls was followed to its end in the newer scripts; only `ReadAt` and `LastQuiet` change, both its own. It rightly doesn't call `MomentReady()`, which speaks and remembers.
- **Switched off:** nothing hangs, nothing answers, no tick, no text. What stays are two questions in `TM_Kitchen` and `TM_Resident` that nobody else asks. It stays off through loads, dawns and raids.
- **In a raid:** gone at the bell, back when the house opens (every way there is to open it calls `Enter`). A bell can't be rung from in there at all (`Night.Begin` refuses while he is in the wing), so four lines can't run into one. Nights are not touched.
- **After a load:** the 8 seconds of silence can't lock it when the game's clock begins again; a reading that was saved in the middle asks once more whether it may speak. A load in a raid leaves it away.
- **Text:** longest line 78 letters (seven names), never a name he hasn't met; the mod already shows longer ones (106). Four long ones in a row in a headset: only the headset shows.
- **Save:** four small values, nothing grows. No new room, person or named switch; the cap of 13 is not touched.
- **Collision and neighbors:** 21 units clear of the board beside it, 3 deep in a passage 96 wide.

## Against the newer scripts, one by one
Everything it uses is there with the same name and type, and nothing has to change to fit:

| Used | In `wt-review-fixes` |
|---|---|
| `TM_Home`: `Step`, `Dawns`, `Supper`, `Sw.Shut`, `Night.Phase`, `Folk`, `Castle`, `SndPen`, `KeyWaiting()`, `Servants()`, `Handy[0].Flip()` | the same. A press while it grows dark (`Fall`) reads yesterday's state for 4 s: harmless |
| `TM_Annex`: `Enter`, `Bell`, `Dress`, `Press`, `Flip`, `Check`, `Helps` | the same |
| `TM_Folk`: `People`, `Guard`, `AnyMoment()`, `AtTable()` | the same meaning |
| `TM_Resident`: `Here`, `Met`, `Moment`, `GiftReady`, `Done`, `MomentDawn`, `Hidden_`, `Place`, `Who`, `MomentSpots`; new `HasWord()` over `QueuedN`, `Famed` | the same. `MomentReady()` still asks exactly what lines 124 and 160 repeat (200 units of height for Steinvor) |
| `TM_Folk.Gift` for 1 and 4 ("only ever something to tell") | still only words |
| `TM_Guard.Remark` | the same |
| `TM_Household`: `Fresh`, `Staff[].Up` | the same; `Fresh` is now also cleared at a bell once he has met her, which makes the line truer |
| `TM_Kitchen`: `Baking`, `Done`, `Since`, `Out`; new `Plate()` over `Had`, `Out` | the same. "Done" by the same hour (0.0416). The table is now also set after 45 s before his eyes: `Out` goes with it |
| `TM_Castle`: `Unseen`, `UnseenBelow` | unchanged (finding 1 is true of both versions) |
