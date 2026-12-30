# Ledger: what became of every finding (SPOILERS)

Written 29 December 2026, 17:47 UTC, by a fresh reader. Looked at: `v3` at b943756, `pc-last` at ea62d44, `places` at 29f2c7d plus two files not committed there, `help-score` at 6447205 (all three small helps are merged into `v3`).
Method: every finding of the 29 reports, and of the two tables REVIEW-a and REVIEW-b, was looked up in the code as it is. No build, no check and no picture was run. "Fixed" means the cause is gone in the code. Whether the tests pass is not judged here.
Line numbers without a branch are in `v3`; a `TM_*.psc` without a folder is in `src/papyrus/`. Rows "of the headset list" are in `pc-last/REPORT.md`, section "What only the headset can show".

**291 findings** once the same things are put together (2 of them hold something I found myself): **169 fixed** (5 of them another way), **37 fixed on a branch that isn't merged**, 24 being worked on, 19 left on purpose, 12 that only the game can show, and **30 not fixed, partly fixed or in doubt** (15 not, 14 partly, 1 in doubt).

**One thing to know before the `reviews/` folder is taken away** (PROGRESS.md, E4): for some findings left on purpose the reason stands only there. They are marked "reason only in". If they matter, one line each in `PROGRESS.md` or `expansion-build.md`.

---

# 1. Not fixed, partly fixed or in doubt, worst first

### 1. The last night can still go on forever when his lordship keeps catching you, and the old man stays standing about after you walk out of it
**NOT FIXED.** Source: saves S2; REVIEW-a S2; found by me. Where: `src/papyrus/TM_Lord.psc:62` and `:114`
- What still goes wrong: Two functions are both called `Reset()`. The fix for diff-home 12 brought the one at `:62` (one line: `UpFor = 0.0`). The one at `:114` is the real one (stop the timer, hide him, back to his place, shut the slab, `Mode = 0`). The compiler keeps the first and says nothing. The simulator keeps the last. So every test passes, and the game gets the wrong one. Seen in the compiled `TM_Lord.pex` of help-score, help-slate, help-indoors, places and frame: `Reset` has one instruction. The older builds (pc-last, voices, tone-rooms) have the real eleven. What happens: each time he catches the player (`TM_Night.psc:996`, then `T = 0.0` and `Lord.Begin(True)` at `:1008`) his patience (540 s at `TM_Lord.psc:139`, 840 s at `:239`) starts at nought again, and so does the 40 minute limit (`TM_Night.psc:1216`). It never adds up, which is what S2 was about. After walking out (`TM_Night.psc:1065`) he isn't hidden and the slab stays open, and at the next start he doesn't rise from it. No item and no save is lost. The present REVIEW.md, row 4, says "Fixed": not true in the compiled mod.
- Smallest fix: Rename `:62-64` to `Function Fresh()`. In `StartLastDark` (`TM_Night.psc:1141`) call `Lord.Reset()` and then `Lord.Fresh()`. Do not put `UpFor = 0.0` into the real `Reset`, or `:996` breaks S2 again. In `checks/files.py`, `scripts()`, fail when a script has two functions or events of one name in the same state. It is the only such pair in `src/papyrus`.

### 2. The package in `release/` is older than all the fixes, and a new one would be too big for GitHub
**NOT FIXED.** Source: pcfinish 23. Where: `release/` (last commit 508d3dd, 05:45 UTC on 29 December), `tools/package.py:4`
- What still goes wrong: Whoever installs today gets none of the fixes below. The setup script in `release/` is 41,510 bytes, the one on the PC-tools branch almost 48,000. The new zip there is 101.9 MB, GitHub's limit is 100. `VERSION` still says 3.0. PROGRESS.md has it open (E2, E3).
- Smallest fix: After the last merge: full checks, `VERSION = '3.1'`, build, bring the zip under 99 MB, copy to `release/`.

### 3. After a raid the hall boards may say that something is missing from the wall while it hangs there
**In doubt.** Source: found by me; fable-arms 1. Where: `src/papyrus/TM_Display.psc:193`, `:178`, `:205-211`
- What still goes wrong: `Pin()` switches the put-away pieces on with `EnableNoWait()` and in the same call asks `Gone()`, which counts `IsDisabled()` as gone. If the game hasn't finished switching them on by then, every piece on the boards is announced as missing and struck from the list. Nothing is lost, but the piece is no longer held still or watched and lies on the floor after a load. The armory does the same thing with `Enable()`, which waits (`TM_Arms.psc:794`). The simulator switches on at once, so no test can see it.
- Smallest fix: `Enable()` instead of `EnableNoWait()` at `:193`. One word.

### 4. After a later update of the mod, rooms could be in the wrong state in a running save
**NOT FIXED.** Source: saves M8; REVIEW-a M8. Where: `src/papyrus/TM_Switch.psc:19-37`
- What still goes wrong: The start states are copied once, by position in the list. A new switch anywhere but at the end shifts all the others in a save that is already running. No danger today, because nobody has a save. It matters from the first update after he starts to play. I found no check that looks at the order.
- Smallest fix: New switches only at the end, and a check that compares the names in order with the last release (as `data/formids.json` does for numbers).

### 5. Outside a raid, a companion can still pick up something that hangs in the armory, and it is replaced by a plain one
**Partly fixed.** Source: fable-arms 1; saves A2; REVIEW-a SA2. Where: `src/papyrus/TM_Arms.psc:113-128` (bell), `:793` (back again), `:818-833`
- What still goes wrong: In a raid everything that hangs is switched off and back on afterward, so nobody can take it: that part is fixed. Outside a raid nothing stops a follower whose own mod lets her pick things up. He is told by name within about 40 seconds, and a plain one is put into the chest.
- Smallest fix: None in the script that is worth it. One sentence in the report, or ask him whether hung things should be switched off while a follower is in the house.

### 6. Wishing yourself home still does nothing for a few seconds before the picture fades
**Partly fixed.** Source: engine 13; REVIEW-a E13. Where: `src/papyrus/TM_Home.psc:1284-1304`
- What still goes wrong: He gets a line of text now and can't wish twice. The wait is as long as it was: the new day, the bolt, everybody's place and the notes are all done before `Walk.Go`.
- Smallest fix: `Walk.Go` first and the rest in the dark, at least when no new day is due.

### 7. On the morning after a night with the seventh or the eighth, she still walks away about eight seconds after her line
**Partly fixed.** Source: diff-folk 2. Where: `src/papyrus/TM_Folk.psc:989-990`, `:693`
- What still goes wrong: She no longer walks out in the moment the light comes back. But `Order_` is set back to -1 straight after `her.Say(10, 0)`, so the next look at the clock sends her to her post, maybe before he has read the line.
- Smallest fix: Clear `Order_` at the next full hour, or 60 seconds later, instead of there.

### 8. The two small boards in the armory are a little too dark to read, and it isn't known whether any light reaches the slate by the door
**NOT FIXED.** Source: merge-score 3; merge-slate 5. Where: `tools/annex_score.py` (BOARD), `tools/annex_guard.py:23`, `tools/annex_slate.py:6`
- What still goes wrong: The tone check measures .044 and .049 at the two boards where .05 is the least (PROGRESS.md, table, help 3). A small lamp is planned with the lighting branch. I found no such lamp there yet, and no line that measures the slate.
- Smallest fix: One small warm lamp between the two boards. Add both boards and the slate to `looks()` and to `checks/tone.py` after the lighting branch is merged.

### 9. Hand gestures may still react a little slower than meant
**Partly fixed.** Source: engine 14; REVIEW-a E14. Where: `src/papyrus/TM_Touch.psc:37-55`, `:85-90`
- What still goes wrong: The candles' places are read once now, which was most of it. While a gesture is under way it still asks for the nearest candle and the nearest person every quarter of a second. Only the game can show whether that matters.
- Smallest fix: While `Asked` is set, skip `CandleNear()` and `Nearest()`.

### 10. For a few minutes one more than thirteen people can be up, on the day the seventh first stands up
**Partly fixed.** Source: fable-newcomers 5. Where: `src/papyrus/TM_Household.psc:91`, `src/papyrus/TM_Lady.psc:100`
- What still goes wrong: A place is kept for her now, but `Come()` doesn't ask whether it is free yet. One of the staff goes to bed soon after. merge-review-fixes calls this the safe half: asking as well could make her wait forever.
- Smallest fix: None needed. If wanted: in `Come()` wait for `MayRise()`, but at most three visits.

### 11. One single gem or potion laid down by hand counts as a heap, so "Take everything back" leaves it
**Partly fixed.** Source: fable-arms 4; REVIEW-a M4. Where: `src/papyrus/TM_Arms.psc:964-974`
- What still goes wrong: Weapons, armor, keys and soul gems count as one now. A gem or potion still counts as "unknown how many" if the counting plugin (PO3) isn't there. It can be taken by pointing at it. Nothing is lost.
- Smallest fix: None in the script. Row 6 of the new headset list tries it.

### 12. One of the staff still shows an open neck that doesn't fit what she is made of
**Partly fixed.** Source: household-rules 11; REVIEW-b 23. Where: `data/house.json:20`
- What still goes wrong: Tuck has hand wraps now. The neck is ordinary skin above the robe. Hem's hood covers hers.
- Smallest fix: A robe or collar that closes at the neck, or one of our own made pieces.

### 13. Only one borrowed outfit is always aged to the colors of the house
**Partly fixed.** Source: household-rules 10; REVIEW-b 39. Where: `data/wardrobe.json:99`; pc-last `PC-FINISH.md` step 11, `REPORT.md:109`
- What still goes wrong: The others are chosen by the nearest color and dyed only if even that is far off. This is now said openly in both documents of the PC-tools branch.
- Smallest fix: None without his PC. It is a step there.

### 14. Two people still both ask you over to the light when you come home
**NOT FIXED.** Source: words 1c; REVIEW-b 63. Where: `tools/house_texts.py:11`
- What still goes wrong: Eira still says "Come here where the light is", next to Maud's "Come where I can see it". The new words stand in PROGRESS.md under "Words to change", and that point is ticked (A4), but they were never put in, on any branch.
- Smallest fix: "There you are. Stand still a moment. No, I'm not measuring. I'm only looking." Then the voice list again.

### 15. A line says a statue has crossed to the other side, and it hasn't
**NOT FIXED.** Source: order-notes 4. Where: `tools/guard_texts.py:101`, `tools/annex_guard.py:9`
- What still goes wrong: The second place (-2560, 930) is on the same side of the hall as the plinth (-2612, 1536), about nine meters further along. The planned words are in PROGRESS.md and were not used.
- Smallest fix: "One statue stands on the other side of the way in. Its plinth is where it always was, and cleaner."

### 16. Two scenes still describe a hand in nearly the same words
**NOT FIXED.** Source: words 3.8; REVIEW-b 64. Where: `tools/house_texts.py:83`, `:457`
- What still goes wrong: "cool and very clean" beside "cool and very strong". Also planned, and never put in.
- Smallest fix: Line 83: "It is cool and smells of soap."

### 17. One person stands guard in another one's words
**Partly fixed.** Source: words 1b; REVIEW-b 62. Where: `data/voice-lines.json`, Azhkarr028 and Steinvo043
- What still goes wrong: The night greeting and the wake-up joke are changed. "Your traps are wound and your door is shut. I checked." is as it was.
- Smallest fix: Bearable. If wanted, drop "I checked."

### 18. "Mm" and "Hm" may be spelled out or swallowed by a made voice
**NOT FIXED.** Source: words 5; REVIEW-b 65. Where: `data/voices.json` (`say`), EiraXXX048, GudrunX041
- What still goes wrong: No entry for either, on any branch. Nobody has listened yet.
- Smallest fix: Listen in `voice.py try` first, then two entries.

### 19. One British spelling is left in a message
**Partly fixed.** Source: words 4; REVIEW-b 95. Where: `src/papyrus/TM_Home.psc:1224`
- What still goes wrong: "the wall is a different colour behind it". The only one left in anything he reads in the game.
- Smallest fix: "color"

### 20. The design document still quotes lines that were changed in the game
**Partly fixed.** Source: words 4; REVIEW-b 94. Where: `expansion-build.md:1565`
- What still goes wrong: "Six of us. In my day that was a quiet household." The game says it right. A few old quotes of Linn stand there too.
- Smallest fix: Take the new lines over, with the other document work (PROGRESS.md D3).

### 21. Three tests are looser than the scripts they test
**Partly fixed.** Source: diff-staff 3. Where: `checks/try_household.py:197`, `:221-222`; `checks/try_haunt.py`
- What still goes wrong: The big one is mended (`checks/house.py:318-343` now watches statues and small things too, up to 4500 units, with six seeds). Left: `arriving` always looks straight at her spot, so the way in behind his back is never tried; `a_day` draws the line at 900 units where the script has 800, with one seed; `try_haunt.py` doesn't stand in the kitchen or the bedroom, doesn't ask right after a line, and doesn't count the lamps after the bell.
- Smallest fix: Look away in half of the runs of `arriving`; 800 and three seeds in `a_day`; the three cases in `try_haunt.py`.

### 22. The pretend game is still kinder than the real one in two ways
**Partly fixed.** Source: engine, "Where the simulator is kinder"; REVIEW-a, last paragraph. Where: `checks/world.py:319-320`, `checks/house.py:345`
- What still goes wrong: It has a field of view now and watches for sudden jumps. But nobody in it ever sits or sleeps, and the test of dusk and dawn never runs with slow scripts, which is where the first version of that fix would have failed. And it can't see what the compiler does with two functions of one name (see the first finding).
- Smallest fix: `fuzz=.05` for one more run of `the_light_goes`; the check for double names.

### 23. Nine gaps are still marked in the final report
**Partly fixed.** Source: merge-pc-tools 9. Where: pc-last `REPORT.md:1, 5, 55, 63, 78, 98, 99, 101, 103`
- What still goes wrong: The four sentences that said too much are put right. Left are the numbers that only the last full run can give: version, places counted, views, triangles, draw calls, difficulty, and the rows of the next three helps.
- Smallest fix: Fill in after the last run. A check that no `[TODO` is left before packing.

### 24. Nothing keeps two of our own PC tools from running at the same moment
**NOT FIXED.** Source: merge-pc-tools 11. Where: pc-last `installer/tallowmound_setup.py:556-566`, `tools/dye.py`, `tools/shapes.py`
- What still goes wrong: Each looks for open programs first, but not for the other. The gap is a moment. Harm: a list written twice. There is a backup.
- Smallest fix: A lock file in the backup folder.

### 25. In some passages there is no lamp at all, only even gray
**NOT FIXED.** Source: fable-tone 8. Where: `checks/tone.py`, the passages HF, HL, HS, HP, HN, HC and others
- What still goes wrong: They pass the 5 percent line on the general light alone. Whether that looks like darkness or like murk, only the headset shows.
- Smallest fix: One small lantern in each of the long ones. First look (row 3 of the new headset list).

### 26. By day the great hall is lit partly by haze
**NOT FIXED.** Source: fable-tone 5. Where: `tools/layout.py:217`
- What still goes wrong: Unchanged. If it looks milky in the headset, the numbers are named in the report.
- Smallest fix: Half the day haze, more light from `TM_L_HallDayHigh`.

### 27. By day the fireside is only a little lighter than at night
**NOT FIXED.** Source: fable-tone 6. Where: `checks/tone.py`, `pictures()` allows 1.45
- What still goes wrong: Unchanged. He asked for about twice.
- Smallest fix: Raise the limit to 1.6 and the day light at the fireside with it.

### 28. Some reds and blues still look rather clean by day
**NOT FIXED.** Source: fable-tone 7. Where: `checks/tone.py:16-19`
- What still goes wrong: Unchanged; each picture is aged, and the check looks at each alone. A matter of taste.
- Smallest fix: First look, then a lower limit.

### 29. The low mist lies only in the hall, the garden, the bath and one room below
**NOT FIXED.** Source: fable-tone 10. Where: `tools/annex_haunt.py`, `Mists`
- What still goes wrong: Unchanged. His words were "the big rooms". Each sheet costs frame rate.
- Smallest fix: After the frame rate has been seen on his PC.

### 30. Stepping outside finishes a bake at once
**NOT FIXED.** Source: fable-rooms 5. Where: `src/papyrus/TM_Kitchen.psc:58`
- What still goes wrong: Unchanged and harmless: he gains an hour.
- Smallest fix: None.

---

# 2. The complete list

The same numbers as in the new REVIEW.md. State, then where the present code (or text) shows it.

## Not fixed, partly fixed, or in doubt (30)

Details in part 1.

1. The last night can still go on forever when his lordship keeps catching you, and the old man stays standing about after you walk out of it. **NOT FIXED**. See part 1. [saves S2; REVIEW-a S2; found by me]
2. The package in `release/` is older than all the fixes, and a new one would be too big for GitHub. **NOT FIXED**. See part 1. [pcfinish 23]
3. After a raid the hall boards may say that something is missing from the wall while it hangs there. **in doubt**. See part 1. [found by me; fable-arms 1]
4. After a later update of the mod, rooms could be in the wrong state in a running save. **NOT FIXED**. See part 1. [saves M8; REVIEW-a M8]
5. Outside a raid, a companion can still pick up something that hangs in the armory, and it is replaced by a plain one. **partly fixed**. See part 1. [fable-arms 1; saves A2; REVIEW-a SA2]
6. Wishing yourself home still does nothing for a few seconds before the picture fades. **partly fixed**. See part 1. [engine 13; REVIEW-a E13]
7. On the morning after a night with the seventh or the eighth, she still walks away about eight seconds after her line. **partly fixed**. See part 1. [diff-folk 2]
8. The two small boards in the armory are a little too dark to read, and it isn't known whether any light reaches the slate by the door. **NOT FIXED**. See part 1. [merge-score 3; merge-slate 5]
9. Hand gestures may still react a little slower than meant. **partly fixed**. See part 1. [engine 14; REVIEW-a E14]
10. For a few minutes one more than thirteen people can be up, on the day the seventh first stands up. **partly fixed**. See part 1. [fable-newcomers 5]
11. One single gem or potion laid down by hand counts as a heap, so "Take everything back" leaves it. **partly fixed**. See part 1. [fable-arms 4; REVIEW-a M4]
12. One of the staff still shows an open neck that doesn't fit what she is made of. **partly fixed**. See part 1. [household-rules 11; REVIEW-b 23]
13. Only one borrowed outfit is always aged to the colors of the house. **partly fixed**. See part 1. [household-rules 10; REVIEW-b 39]
14. Two people still both ask you over to the light when you come home. **NOT FIXED**. See part 1. [words 1c; REVIEW-b 63]
15. A line says a statue has crossed to the other side, and it hasn't. **NOT FIXED**. See part 1. [order-notes 4]
16. Two scenes still describe a hand in nearly the same words. **NOT FIXED**. See part 1. [words 3.8; REVIEW-b 64]
17. One person stands guard in another one's words. **partly fixed**. See part 1. [words 1b; REVIEW-b 62]
18. "Mm" and "Hm" may be spelled out or swallowed by a made voice. **NOT FIXED**. See part 1. [words 5; REVIEW-b 65]
19. One British spelling is left in a message. **partly fixed**. See part 1. [words 4; REVIEW-b 95]
20. The design document still quotes lines that were changed in the game. **partly fixed**. See part 1. [words 4; REVIEW-b 94]
21. Three tests are looser than the scripts they test. **partly fixed**. See part 1. [diff-staff 3]
22. The pretend game is still kinder than the real one in two ways. **partly fixed**. See part 1. [engine, "Where the simulator is kinder"; REVIEW-a, last paragraph]
23. Nine gaps are still marked in the final report. **partly fixed**. See part 1. [merge-pc-tools 9]
24. Nothing keeps two of our own PC tools from running at the same moment. **NOT FIXED**. See part 1. [merge-pc-tools 11]
25. In some passages there is no lamp at all, only even gray. **NOT FIXED**. See part 1. [fable-tone 8]
26. By day the great hall is lit partly by haze. **NOT FIXED**. See part 1. [fable-tone 5]
27. By day the fireside is only a little lighter than at night. **NOT FIXED**. See part 1. [fable-tone 6]
28. Some reds and blues still look rather clean by day. **NOT FIXED**. See part 1. [fable-tone 7]
29. The low mist lies only in the hall, the garden, the bath and one room below. **NOT FIXED**. See part 1. [fable-tone 10]
30. Stepping outside finishes a bake at once. **NOT FIXED**. See part 1. [fable-rooms 5]

## Only the game can show (12)

31. Whether anybody still appears in the corner of your eye when you turn only your head. **only the game can show**. `src/papyrus/TM_Folk.psc:352-365` works from the body's heading. Row 11 of the headset list (pc-last `REPORT.md:176`). [diff-staff 10; REVIEW-b J; household-bugs 1; engine 2]
32. Whether all that happens in the dark of a slow fade fits into its 2.8 seconds. **only the game can show**. `src/papyrus/TM_Home.psc:878-902`, `tools/spec.py:131` (black from 4.23 to 7.05 s). Rows 10 and 21. [merge-review-fixes 7; REVIEW-a F1, F2]
33. Whether the fire creature among the staff answers when pressed. **only the game can show**. `tools/annex_household.py:110-111`. Nothing changed. Row 13. [household-bugs 5; REVIEW-b 11]
34. Whether swings with a hand controller count on the dummies, and whether the shield call works. **only the game can show**. `src/papyrus/TM_ArmsDummy.psc:19`, `TM_Guard.psc:339`. If not: a dull round, no harm. Rows 22 and 23. [fable-newcomers 6; fable-rooms 6]
35. Whether her stand-in in the doorway really turns raiders away. **only the game can show**. `src/papyrus/TM_HouseNights.psc:250` (no more doorway -1), `:418`, `:464-473`. A raider already on the way keeps going to the next turn. On no list of tests. [fable-newcomers 7; merge-review-fixes 4]
36. Whether a companion who walks into the warm pool finds the way out. **only the game can show**. The walking paths leave both pools out; one ramp each. Rows 18 and 19. [fable-rooms 4, 7; bath-kitchen headset 1]
37. Whether a new part of the castle ever stands where you, a companion or a dropped thing is. **only the game can show**. `src/papyrus/TM_Castle.psc:105-144`. Not compared with the shapes by anybody. Row 9. [saves M10; REVIEW-a M10]
38. Whether the change of brightness gets on with another mod that also fades the picture. **only the game can show**. `src/papyrus/TM_Haunt.psc:160-180` (`RemoveCrossFade` takes away any). Nothing sudden either way. On no list of tests. [merge-review-fixes 9; haunting 4]
39. Whether two work movements of the staff ever run into each other. **only the game can show**. `src/papyrus/TM_Servant.psc:266-272`. Row 14. [diff-staff 9]
40. A thing held in one hand and let go with the other, with HIGGS. **only the game can show**. `src/papyrus/TM_Arms.psc` (`Lay`). Not lost; at worst it goes back to the rack. On no list of tests. [fable-arms 10]
41. Whether the counting plugin (PO3) goes by the expected name in its VR build. **only the game can show**. `src/papyrus/TM_Arms.psc:964-974`. If not, a heap counts as uncounted, which is the safe way. On no list of tests. [fable-arms 11]
42. Whether more than three lights on one wall piece flicker when somebody carries one more. **only the game can show**. `checks/glow.py` counts placed lights only. The reviewer remembers a limit of seven. On no list of tests. [fable-tone 12]

## Fixed on a branch of its own, not part of version 3 yet (37)

PC tools: `claude/unfinished-pc-tools`, reviewed, findings fixed, waits for the frame-rate branch.

43. The full check couldn't pass on the real PC, and nothing said what to do then. **fixed on its own branch**. pc-last `checks/pack.py:46`, PC-FINISH.md step 12. [pcfinish 1]
44. Steps 4 to 7 of PC-FINISH.md made step 9 fail. **fixed on its own branch**. pc-last `checks/glow.py:59`, `checks/gaming_pc.py:69`. At the merge: the `FILL` line, the two notes in `data/house.json:27-28`, and `PCF-clothes.md` goes away. [pcfinish 2; merge-pc-tools 2]
45. The setup script couldn't be told which profile you really play. **fixed on its own branch**. pc-last `installer/tallowmound_setup.py:544` (`--profile`). [pcfinish 3]
46. The guard against pictures of bare skin had a hole. **fixed on its own branch**. pc-last `tools/look.py:36-37`. [pcfinish 4]
47. Whoever has a glow was treated as the blue one. **fixed on its own branch**. pc-last `tools/look.py:36-37`. [pcfinish 5]
48. Making lip movements used your own Wine folder. **fixed on its own branch**. pc-last `tools/ownwine.py` (own folder, `wineserver -w`). [pcfinish 6; merge-pc-tools 3]
49. The session would have shown you spoilers on the screen. **fixed on its own branch**. pc-last PC-FINISH.md, "The rules, in force throughout". [pcfinish 7]
50. The two instruction files contradicted each other. **fixed on its own branch**. pc-last one file now, PC-FINISH.md steps 3 to 11. [pcfinish 8]
51. A dyeing run that was interrupted blocked itself for good. **fixed on its own branch**. pc-last `tools/dye.py:285` (compares what is there with what was there before). [pcfinish 9]
52. Two things you asked for weren't in the instructions. **fixed on its own branch**. pc-last PC-FINISH.md. [pcfinish 10]
53. Wrong words about Ubuntu, and commands that run longer than allowed. **fixed on its own branch**. pc-last PC-FINISH.md steps 1, 2 and 12. [pcfinish 11, 12]
54. Nothing said that built files may differ in the last digits on another processor. **fixed on its own branch**. pc-last PC-FINISH.md step 12. [pcfinish 13]
55. A mod folder that isn't where the ini says was guessed without a word. **fixed on its own branch**. pc-last `installer/tallowmound_setup.py`, about :408. [pcfinish 14]
56. Under WSL it would have written with Mod Organizer open. **fixed on its own branch**. pc-last `installer/tallowmound_setup.py:188-194`, `:546`. [pcfinish 15]
57. "If it says a program is open": it never said so on a first look. **fixed on its own branch**. pc-last `installer/tallowmound_setup.py:564`. [pcfinish 16]
58. One step wanted xEdit, which the session can't click. **fixed on its own branch**. pc-last PC-FINISH.md, sentence gone. [pcfinish 17]
59. The last words to you claimed more checks than may have run. **fixed on its own branch**. pc-last PC-FINISH.md step 16. [pcfinish 18]
60. Undo forgot the dyed clothes and could stop halfway. **fixed on its own branch**. pc-last `installer/tallowmound_setup.py`, `remove()`, about :530 (looks at everything first); `REPORT.md:147`. [pcfinish 19; merge-pc-tools 13]
61. Backup on a full disk, files that aren't UTF-8, and a push that fails. **fixed on its own branch**. pc-last PC-FINISH.md:110; `installer/tallowmound_setup.py:50`, `:574-576`. [pcfinish 20, 21, 22]
62. "The three AMBIENT values" could mean two things. **fixed on its own branch**. pc-last PC-FINISH.md. [pcfinish 24]
63. The cost of real people can't be measured until the frame-rate branch is in. **fixed on its own branch**. pc-last `tools/look.py:351-357`, `checks/gaming_pc.py:58-60`. Needs `by_people` from the frame branch's `checks/view.py`; its test fails on purpose until then. [merge-pc-tools 1]
64. "Use these voices: 1b 2a 7c" meant nothing to a new session. **fixed on its own branch**. pc-last `tools/voice.py:419`. [merge-pc-tools 4]
65. Three lists of Mod Organizer were written in place instead of swapped in. **fixed on its own branch**. pc-last `installer/tallowmound_setup.py`, `write_list` :383-396. [merge-pc-tools 5]
66. Headset tests you asked for were in neither list, and smaller gaps in the instructions. **fixed on its own branch**. pc-last `REPORT.md:161-204` (29 rows), PC-FINISH.md steps 13 to 15. [merge-pc-tools 6, 7, 8]
67. The backup copies Mod Organizer's ini whole; two smaller notes on tools. **fixed on its own branch**. pc-last PC-FINISH.md (rule), `tools/voice.py:242-249`, `tools/shapes.py`. [merge-pc-tools 10, 12, 14]
68. With the better speech model neither trying nor making voices could finish. **fixed on its own branch**. pc-last `tools/voice.py`, `engines()` and `Speaker`. [fable-voices 1]
69. No headset test for the voices. **fixed on its own branch**. pc-last `REPORT.md:182` (row 17). Whether the swap takes, whether the file is looked up in time and whether a hidden speaker is heard, only the game can show. [fable-voices 3; REVIEW-b 41]
70. Making one voice again after a cleanup took away all the others. **fixed on its own branch**. pc-last `tools/voice.py`, `back()`. [fable-voices 4]
71. One of the voices to choose from was built on a disputed likeness. **fixed on its own branch**. pc-last `data/voices.json` (`af_sky` gone; still at v3 `data/voices.json:637`). [fable-voices 7]
72. The tool looked for the speech model in the wrong folder, or in the whole home folder. **fixed on its own branch**. pc-last `tools/voice.py`. [fable-voices 8, 9]
73. After an update, voices would say old words under new subtitles. **fixed on its own branch**. pc-last `installer/tallowmound_setup.py:501-512`. [voices 3; REVIEW-b 8]
74. Words could flash past unread if a sound file is missing, and nobody was told what to do. **fixed on its own branch**. pc-last PC-FINISH.md step 14, `REPORT.md`. [voices 4; REVIEW-b 31]
75. Two words in capitals could come out wrong with voices. **fixed on its own branch**. pc-last `tools/voice.py:124`; v3 `tools/voice.py:123` still has the old rule. [words 5; REVIEW-b 59]
76. Building clothes in BodySlide had been left out without telling you. **fixed on its own branch**. pc-last `tools/shapes.py`, PC-FINISH.md step 6, `REPORT.md:107`. [household-rules 5; REVIEW-b 37]
77. Bath, beds and kitchen had no line in the headset list. **fixed on its own branch**. pc-last `REPORT.md:188-190` (rows 18 to 20). [REVIEW-b 40; bath-kitchen headset 2, headset 3, headset 4, headset 5; fable-rooms 7]
78. The household had no list of what to look at in the headset. **fixed on its own branch**. pc-last `REPORT.md:178-181` (rows 13 to 16). [fable-household 1]
79. No headset test for the drills you had asked for by name. **fixed on its own branch**. pc-last `REPORT.md:192-194` (rows 22 to 24). [fable-newcomers 2]

## Being worked on (24)

Rooms: `claude/unfinished-places`, on top of the frame-rate branch, two files not committed yet, not reviewed. Frame rate: `claude/unfinished-frame`; the reports `merge-frame.md` and `frame.md` are somebody else's work just now, so I did not judge these.

80. Darkness with pools of light was only true in the great hall. **being worked on**. places `checks/tone.py`, `pools()` asks it of every large room; lights in kitchen, stillroom, linen room, forge, armory and treasury made smaller. Not finished, not reviewed. [fable-tone 1]
81. Day and night were the same light in most other rooms. **being worked on**. places `checks/tone.py`, `days()`, not committed yet. Lamps for the day in the rooms are also in v3 (`tools/spec.py`). [fable-tone 2]
82. The 5 percent rule can be fooled, and isn't measured at the strong setting. **being worked on**. places `checks/tone.py`, not committed yet: prints the number at the strong setting, but doesn't ask for 5 percent there. Rows 3 and 4 of the headset list ask for the rest. [fable-tone 3]
83. Some furniture stands in other furniture, some corners are too dark at night. **being worked on**. places commit 29f2c7d for the overlaps, corners in work. [present REVIEW.md, row 18]
84. Three things on the hall's east wall vanish, one just when you use it. **being worked on**. frame branch, somebody else is on it. [merge-frame 1]
85. Large faces that can be seen through a gap were taken away. **being worked on**. frame branch, somebody else is on it. [merge-frame 2]
86. Part of the hall's floor and walls hangs on the switch for its stages. **being worked on**. frame branch, somebody else is on it. [merge-frame 3]
87. The limits weren't met yet by the branch's own count. **being worked on**. frame branch, somebody else is on it. [merge-frame 4]
88. From the balcony one looks through the hall's west wall. **being worked on**. frame branch, somebody else is on it. [merge-frame 5]
89. A few checks got looser. **being worked on**. frame branch, somebody else is on it. [merge-frame 6]
90. Four large checks still have to run there. **being worked on**. frame branch, somebody else is on it. [merge-frame 7]
91. The end of the way behind the cellar vanishes from one side. **being worked on**. frame branch, somebody else is on it. [merge-frame 8]
92. What a person costs is still a guess. **being worked on**. frame branch, somebody else is on it. [merge-frame 9]
93. Knives and forks can't be picked up any more. **being worked on**. frame branch, somebody else is on it. [merge-frame 10]
94. A few things in the hall look plainer. **being worked on**. frame branch, somebody else is on it. [merge-frame 11]
95. The count missed the worst place. **being worked on**. frame branch, somebody else is on it. [frame 1]
96. Sleepers were counted as people. **being worked on**. frame branch, somebody else is on it. [frame 2]
97. People are counted too cheaply for a modded game. **being worked on**. frame branch, somebody else is on it. [frame 3]
98. What you hang up isn't counted. **being worked on**. frame branch, somebody else is on it. [frame 4]
99. Boxes are tested instead of balls. **being worked on**. frame branch, somebody else is on it. [frame 5]
100. Companions, your own hands and meals aren't counted. **being worked on**. frame branch, somebody else is on it. [frame 6]
101. Four people are drawn twice because of their shimmer. **being worked on**. frame branch, somebody else is on it. [frame 7]
102. One thing would be in no room at all. **being worked on**. frame branch, somebody else is on it. [frame 8]
103. The twelve proposed cuts. **being worked on**. frame branch, somebody else is on it. [frame, table of cuts]

## Left as it is, on purpose (19)

104. With the optional scene mod, a resident is dressed again every two seconds during a scene. **left on purpose**. Reason: `REVIEW.md:34`. Code: `src/papyrus/TM_Folk.psc:575-580`. [engine 7; household-rules 1; REVIEW-a E7; REVIEW-b 5]
105. If that mod is only half installed, a yes leads to nothing. **left on purpose**. Reason: `REVIEW.md:35`. Code: `src/papyrus/TM_OStim.psc:87, :98, :109`. [engine 16; REVIEW-a E16]
106. Only two of the eight in the household can be asked; OCreatures isn't used. **left on purpose**. Reason: `REVIEW.md:36`, `expansion-build.md`, "The household". [household-rules 9; REVIEW-b 38]
107. Only weapons can be lifted off a stand by hand. **left on purpose**. Reason: `REVIEW.md:37`; also pc-last `REPORT.md`, section 1. [armoury 5; REVIEW-a A5]
108. If you sit and watch an empty table at a meal hour, the food appears in front of you after 45 seconds. **left on purpose**. `src/papyrus/TM_Kitchen.psc:170-184`. Two of his wishes pull against each other. FOR HIM TO DECIDE. The reason stands only in `reviews/`. [merge-review-fixes 8]
109. More than two companions make more than thirteen people. **left on purpose**. Reason: pc-last `REPORT.md:71`. [fable-household 7]
110. Stolen and honest things in one heap may come back all as one or the other. **left on purpose**. Reason only in `reviews/armoury.md`, 7: no fix worth it. [armoury 7c; REVIEW-a A7]
111. Of three equal things with two missing at once, one may not be replaced. **left on purpose**. Rarer now, `src/papyrus/TM_Arms.psc:850-861`. Reason only in `reviews/REVIEW-a.md`. [armoury 13; REVIEW-a A13]
112. The mod is told about everything that ever goes into your pack. **left on purpose**. Each time it returns at once, `src/papyrus/TM_ArmsPocket.psc`. Reason only in `reviews/fable-arms.md`, 8. [fable-arms 8]
113. The last night is meant to get easier after each fall. **left on purpose**. Reason only in `reviews/fable-home.md`, 10. In the compiled script it doesn't (see the first finding). [fable-home 10]
114. A candle that lights itself in the distance gives no light of its own. **left on purpose**. `tools/annex_haunt.py`. Reason only in `reviews/fable-tone.md`, 9: light limits and frame rate. [fable-tone 9]
115. The "somebody is speaking" refusal of the candle only works with voices. **left on purpose**. Reason: comment in `src/papyrus/TM_Indoors.psc`. [merge-indoors 5]
116. The candle refuses from a chair, also for the settings. **left on purpose**. Comment in `src/papyrus/TM_Indoors.psc:21-23`: the game can't move somebody who sits. The settings could be let through; trivial. [merge-indoors 6]
117. Whoever comes home by the candle doesn't walk past the slate. **left on purpose**. Reason: row 27 of pc-last `REPORT.md` says where it hangs. [merge-slate 6]
118. The bucket and the tray are simpler than they sound. **left on purpose**. Movements of the base game. Reason only in `reviews/fable-household.md`, 8. [fable-household 8]
119. She speaks of moss in her hair, and only the statue has it. **left on purpose**. Reason: `expansion-build.md`, the chapter about her: told, not shown. [order-notes, "Told, never shown"]
120. One of them was in a well and also in the ice. **left on purpose**. "All water is one water" in the text covers it. No reason written outside `reviews/REVIEW-b.md`. [words 4; REVIEW-b 57]
121. One of them is never unnerving in words. **left on purpose**. That is how she is written, `reviews/REVIEW-b.md`. [words 2; REVIEW-b 66]
122. Very short lines may glitch with voices. **left on purpose**. Nothing to do until somebody has listened; `tools/voice.py` checks the length. [words 5; REVIEW-b 67]

## Fixed (169)

123. Your own enchanted blade could be destroyed and a plain one given back if the pack wouldn't take it. **fixed**. `TM_Arms.psc:514-528`. [armoury 4; saves A1; REVIEW-a A4, SA1]
124. An artifact or a scripted weapon fell to the floor, and a plain copy hung in its place. **fixed**. `TM_Arms.psc:486-497, 587-599, 657-672`. [armoury 2; REVIEW-a A2]
125. One more copy of a lost thing every 40 seconds, forever, all in the save. **fixed**. `TM_Arms.psc:818-833`. [armoury 3; saves A2; REVIEW-a A3, SA2]
126. A heap laid down by hand lost all but one piece. **fixed**. `TM_Arms.psc:964-974, 1009-1012`. [armoury 1; REVIEW-a A1]
127. "Take everything back" made up missing arrows out of nothing. **fixed**. `TM_Arms.psc:658-664`. [fable-arms 3]
128. Picking up something of the same kind wiped out the note about a missing thing. **fixed**. `TM_Arms.psc:854`. [fable-arms 2]
129. A missing thing could be replaced by somebody else's. **fixed**. `TM_Arms.psc:602-604`. [fable-arms 5]
130. More than 32,767 of one thing couldn't be counted, and filled and empty soul gems were mixed. **fixed**. `TM_Arms.psc:646-664`. [armoury 7; REVIEW-a A7]
131. The wrong one of two alike went up, on the racks and on the boards. **fixed**. `TM_Arms.psc:242-244, 336-339; TM_Display.psc:260-277`. [armoury 6; fable-arms 9; REVIEW-a A6; merge-review-fixes 10]
132. A quest or scripted blade hung on a board just fell down. **fixed**. `TM_Display.psc:260-277`. [REVIEW-a A2]
133. Two hands, or hand and menu, in the same second: one thing hung there and wasn't written down. **fixed**. `TM_Arms.psc:532-548, 975-982`. [armoury 11; saves M2; fable-arms 6; REVIEW-a A11, M2]
134. After something was taken off a board by pressing, you were told it had gone missing. **fixed**. `TM_ArmsPocket.psc:8-11; TM_Display.psc:204-209`. [merge-review-fixes 2]
135. Things on the hall wall lay on the floor after some loads. **fixed**. `TM_Home.psc:373-378`. [saves S4; REVIEW-a S4]
136. The regular look could catch a thing in the moment you take it off the wall. **fixed**. `TM_Display.psc:200-221`. [fable-home 8]
137. Two hands letting go at the wall at once: one thing fell after a load. **fixed**. `TM_Display.psc:43, 92-105`. [saves M5; REVIEW-a M5]
138. A book laid in a case opened in your face, and later there were two. **fixed**. `TM_Arms.psc:969`. [armoury 9; saves A3; REVIEW-a A9, SA3]
139. A press on a stand often did nothing, without a word. **fixed**. `TM_Arms.psc:152-173, 782-785`. [armoury 8; REVIEW-a A8]
140. The house's own things could be put away, and another key turned up. **fixed**. `TM_Arms.psc:471`. [armoury 10; REVIEW-a A10]
141. Something taken on the way out was copied at the next visit. **fixed**. `TM_Arms.psc:846-848`. [armoury 12; REVIEW-a A12]
142. One unknown thing in the tray hid everything behind it. **fixed**. `TM_Arms.psc:622-630, 686-698`. [armoury 14; REVIEW-a A14]
143. What you were putting up when the bell rang seemed gone until morning. **fixed another way**. `TM_Arms.psc:113-135, 1025-1028`: it goes back into his pack at the bell and when he leaves, with a line. [armoury 15; fable-arms 7; REVIEW-a A15]
144. Giving somebody a hat could cost you your best helmet. **fixed**. `TM_Main.psc:864, 884-905`. [armoury 16; REVIEW-a A16]
145. A bucket laid on a shelf by hand was gone later. **fixed**. `TM_Arms.psc:932-936, 1001-1006`. [saves M1; REVIEW-a M1]
146. After "Take everything back" a really lost thing wasn't noticed. **fixed**. `TM_Arms.psc:263-266, 863`. [saves M3; REVIEW-a M3]
147. A heap taken from a case was noted as one piece. **fixed**. `TM_Arms.psc:964-974`. [saves M4; REVIEW-a M4]
148. "Put the rest back" could put quest things into a chest. **fixed another way**. `tools/house_texts.py:699`: the button says "(favorites stay)"; pc-last `REPORT.md` says to mark quest things. [saves M6; REVIEW-a M6]
149. A missing chest would have swallowed what was sorted. **fixed**. `TM_Sort.psc:108`. [saves M7; REVIEW-a M7]
150. The mod did work at every change of place anywhere in the world. **fixed**. `TM_Castle.psc:109-114`. [saves M9; REVIEW-a M9]
151. After every raid the front door of the home stayed bolted. **fixed**. `TM_Home.psc:247-250, 209, 329, 1300`. [saves S1; REVIEW-a S1]
152. After walking out of a raid it snowed indoors and a statue stood in a doorway. **fixed**. `TM_HouseNights.psc:179-185; TM_Night.psc:1028-1030`. [saves S3; REVIEW-a S3]
153. Snow indoors went on through his lordship's walk. **fixed**. `TM_Night.psc:1139`. [diff-home 11]
154. His lordship could start a later night already worn out. **fixed**. `TM_Lord.psc:62-64, TM_Night.psc:1141 (works in the compiled mod too; what it broke is the first finding)`. [diff-home 12; fable-home 5]
155. The first bell took the eighth one's statue away for good. **fixed**. `TM_Guard.psc:135-137, 256-259`. [fable-newcomers 1]
156. Your hands stayed locked for a second or two after walking between candles in a raid. **fixed**. `TM_Home.psc:857; TM_Walk.psc:73-77`. [diff-home 2]
157. Somebody of the household could still be up in the first seconds of a raid. **fixed**. `TM_Servant.psc:258-262; TM_Household.psc:382`. [household-bugs 12; diff-staff 6; fable-household 3; REVIEW-b 20]
158. Nine lamps you can't see burned on through every raid. **fixed**. `TM_Haunt.psc:119-123`. [haunting 12; REVIEW-a H12]
159. The peg stayed in a doorway after the night it was for. **fixed**. `TM_HouseNights.psc:570-571`. [fable-newcomers 9]
160. The raid nights hadn't been measured with the two newest. **fixed**. `PROGRESS.md, A8 (commit 2d26641): 250 nights of each of the three later crews, with and without them, inside the targets. In the simulator`. [fable-newcomers 7]
161. At the stroke of an hour, or after waiting, residents appeared or vanished a few steps away. **fixed**. `TM_Resident.psc:399-404, 407-469; TM_Folk.psc:476, 696`. [engine 2; bath-kitchen 1; REVIEW-a E2; REVIEW-b 1]
162. Servants vanished or jumped in the room you stood in as soon as you looked away. **fixed**. `TM_Servant.psc:409, 421; TM_Household.psc:202, 279-282`. [household-bugs 1; REVIEW-a EP2; REVIEW-b 2]
163. Farther than 37 meters everything could appear in plain sight. **fixed**. `TM_Folk.psc:352-370; tools/house_spec.py:144 (the hall and its gallery count as one room)`. [diff-staff 1; merge-review-fixes 1]
164. Loading a save inside the house made people jump to another place in front of you. **fixed**. `TM_Home.psc:189, 215`. [diff-home 4; diff-folk 1; fable-home 2; REVIEW-a F4; REVIEW-b B]
165. Called to the table or at dusk, people and windows moved as the light came back. **fixed**. `TM_Home.psc:878-902, 389-396, 1435-1448`. [diff-home 1; fable-home 1; diff-folk 11; engine 3; REVIEW-a E3, F1, F2]
166. The morning after a night with one of them, she jumped away and back, and the windows changed in view. **fixed**. `TM_Walk.psc:25-34, 74-77; TM_Folk.psc:474, 983-989`. [engine 5; diff-home 3; REVIEW-a E5, F3]
167. A new day happened in plain view when you stayed at home all day. **fixed**. `TM_Home.psc:342-351, 899-910`. [diff-home 5; fable-home 3]
168. The one great supper appeared before your eyes, and the laid table vanished. **fixed**. `TM_Home.psc:899-910 (all of it in the dark)`. [test-kitchen 1]
169. Leaving in the middle of the great supper lost it for good. **fixed**. `TM_Folk.psc:466-470, 503-510, 1051-1059`. [engine 4; REVIEW-a E4]
170. The great supper could begin without one of them, who then spoke from an empty chair. **fixed**. `TM_Resident.psc:478; TM_Folk.psc:1010-1022`. [diff-folk 3]
171. Following somebody's lead, she could appear at arm's length. **fixed**. `TM_Resident.psc:1018`. [engine 1; REVIEW-a E1]
172. Wishing home by day, you stood nose to nose with somebody. **fixed**. `TM_Folk.psc:532-549; tools/house_layout.py:349 (the landing spot has four clear meters)`. [engine 6; REVIEW-a E6]
173. Day never became night while you stayed at home. **fixed**. `TM_Home.psc:856-870, 912-946`. [haunting 1; REVIEW-a H1]
174. Waiting a whole day at home never made a new day. **fixed**. `TM_Home.psc:342-351`. [engine 10; REVIEW-a E10]
175. Statue heads turned while you looked straight at them. **fixed**. `TM_Haunt.psc:338-340`. [haunting 2; REVIEW-a H2]
176. Then they hardly ever turned while you were at home. **fixed**. `TM_Haunt.psc:272-297`. [diff-staff 4]
177. Four statues had no heads after a short sleep. **fixed**. `TM_Castle.psc:126`. [haunting 3; REVIEW-a H3]
178. Loading a save in the bathhouse mended the castle around you. **fixed**. `TM_Home.psc:212`. [bath-kitchen 2; REVIEW-b 4]
179. The brightness of the gentle and strong settings jumped, and went out of the door with you. **fixed**. `TM_Haunt.psc:161-180, 429-434; TM_Main.psc:404; tools/spec.py:122-128`. [haunting 4; fable-tone 4; REVIEW-a H4]
180. After a raid by day the air would jump from night to day. **fixed another way**. `TM_Haunt.psc:127-135`: day air is only wanted when he is in the home; after a raid he is below, so it changes slowly. [fable-tone 11]
181. After a raid the sky in the porch could change in one blink. **fixed**. `TM_Home.psc:387`. [diff-home 6]
182. The change could come at the start of the fade. **fixed**. `TM_Home.psc:878-883, 886-902`. [diff-home 7]
183. A dusk or a call to the table outlived your leaving. **fixed**. `TM_Home.psc:183-184, 234-235`. [diff-home 8; fable-home 4]
184. You sat down at the head of the table and nothing happened. **fixed**. `TM_Home.psc:359-366`. [diff-home 9]
185. Waiting in the barrow early on could leave a day sky at night. **fixed**. `TM_PlayerAlias.psc:41-51`. [diff-home 10; fable-home 11]
186. Wishing home with his lordship still up locked you in the dark house. **fixed**. `TM_Home.psc:1286`. [diff-home 13; fable-home 6]
187. A note about having slept wasn't cleared on a raid night. **fixed**. `TM_Home.psc:198`. [diff-home 14]
188. New arrivals could appear in the open, 21 meters off. **fixed**. `TM_Folk.psc:393; TM_Lady.psc:102; TM_Guard.psc:154`. [diff-folk 8; fable-home 7]
189. The eighth one could appear at last time's corner in your view. **fixed**. `TM_Resident.psc:484-488`. [diff-folk 7]
190. After the fourth moment the seventh walked at the door you had just shut for her. **fixed**. `TM_Lady.psc:81-90; TM_Resident.psc:992-994`. [fable-newcomers 3]
191. Her chair could be turned while she sat in it. **fixed**. `TM_Lady.psc:195`. [fable-newcomers 8]
192. The lady sat in her chair before the story let her. **fixed**. `TM_Resident.psc:544`. [order-notes 2]
193. 14 people instead of 13 when you came home in the evening with two companions. **fixed**. `TM_Household.psc:389`. [household-bugs 7; household-rules 2; REVIEW-b 12]
194. In the evening the last newcomer of the staff never appeared and held up all after her. **fixed**. `TM_Household.psc:97-100, 202`. [household-bugs 2; REVIEW-b 6]
195. The household stopped changing shifts while you sat facing the fire. **fixed**. `TM_Household.psc:298, 302, 310, 329`. [diff-staff 2]
196. They worked facing whichever way they had arrived. **fixed**. `tools/annex_household.py:88`. [household-bugs 3; REVIEW-b 9]
197. Somebody walked through the hall still sweeping. **fixed**. `TM_Servant.psc:266-272`. [household-bugs 4; REVIEW-b 10]
198. The slow one arrived and turned round without working. **fixed**. `TM_Servant.psc:396`. [household-bugs 11; REVIEW-b 19]
199. Some of them stopped dead in a doorway in front of you. **fixed**. `TM_Servant.psc:333, 340`. [household-bugs 8; household-rules 8; REVIEW-b 16]
200. A newcomer pressed too early did nothing, or was never counted as met. **fixed**. `TM_Household.psc:453-457`. [household-bugs 9; REVIEW-a EP1; REVIEW-b 17]
201. Her first moment could pass unnoticed. **fixed**. `TM_Household.psc:219`. [fable-household 5]
202. After one question she turned her head after you for good. **fixed**. `TM_Servant.psc:273`. [household-bugs 10; REVIEW-b 18]
203. The line for the morning after a raid was gone by the morning. **fixed**. `TM_Household.psc:438-445`. [household-bugs 6; REVIEW-b 15]
204. After a yes, she stayed without her guard until the next morning. **fixed**. `TM_Household.psc:286-295`. [fable-household 4]
205. The bell could cut into a greeting. **fixed**. `TM_Household.psc:422`. [diff-staff 8]
206. After an update of a clothes mod, somebody could wear something else altogether. **fixed**. `tools/house_spec.py:121; TM_Wardrobe.psc:71`. [household-rules 3; REVIEW-b 13]
207. A servant could be dressed finer than her mistress. **fixed**. `TM_Servant.psc:111-120`. [household-rules 4; REVIEW-b 14, G]
208. Boots, gloves or a collar that something took off stayed off. **fixed**. `TM_Servant.psc:189-209`. [household-rules 6; REVIEW-b 21]
209. One of them was dressed over and over out of sight. **fixed**. `TM_Servant.psc:212-224`. [REVIEW-b H]
210. A dress without a shape for her face went on all the same. **fixed**. `tools/wardrobe.py`. [household-rules 7; REVIEW-b 22]
211. With a borrowed dress the safety net might always have chosen her own. **fixed**. `TM_Servant.psc:103`. [fable-household 6]
212. In the dark, from the side, two households couldn't be told apart. **fixed**. `tools/annex_household_props.py:114, mark_quintilla`. [fable-household 2]
213. The seventh or eighth could be asked only once an hour to go to bed, and others stayed up in the hall. **fixed**. `TM_Folk.psc:606`. [diff-folk 9; REVIEW-b I]
214. A meal never came while you sat and watched the table. **fixed**. `TM_Kitchen.psc:170-184 (see also "Left as it is")`. [fable-rooms 1]
215. After waiting at the table, the old meal stayed until you looked away. **fixed**. `TM_Kitchen.psc:149-153; TM_PlayerAlias.psc:41-51; TM_Home.psc:867-870`. [bath-kitchen 5; test-kitchen 3; merge-review-fixes 6; REVIEW-b 26]
216. After a raid the meal was laid in front of you. **fixed**. `TM_Kitchen.psc:75, 151`. [fable-rooms 3]
217. Most meals were cooked by nobody until the house was nearly full, and the same two cooked three running. **fixed**. `TM_Folk.psc:643-678`. [fable-rooms 2; bath-kitchen 3; REVIEW-b 24]
218. While a supper was laid and nobody sat, nobody cooked, bathed or ate. **fixed**. `TM_Folk.psc:644`. [REVIEW-b 36]
219. Salt, flour, eggs and garlic went to the stillroom, not to the pantry by the pot. **fixed**. `TM_Sort.psc:154`. [bath-kitchen 4; REVIEW-b 25]
220. A meal could appear or vanish while you looked from the far end of the table. **fixed**. `TM_Kitchen.psc:128 (farther than 600 units only the game can show)`. [bath-kitchen 6; REVIEW-b 27]
221. A dish was laid into something you had put on the table. **fixed**. `tools/annex_kitchen_props.py:558`. [bath-kitchen 7; REVIEW-b 28]
222. A loaf on the sill that nobody could take. **fixed**. `TM_Kitchen.psc:300-311`. [bath-kitchen 8; test-kitchen 2; REVIEW-b 29]
223. She could say a stock greeting of the game before her own first line. **fixed**. `tools/spec.py:184-190; tools/house_spec.py:67`. [engine 8; REVIEW-a E8]
224. Somebody moved in while you were out, and her bed and things were missing. **fixed**. `TM_Home.psc:238-240; TM_Folk.psc:463-465`. [engine 9; REVIEW-a E9]
225. Sent to another corner, she stayed put or stirred the air. **fixed**. `TM_Resident.psc:514-516 (whether she sets off, only the game can show)`. [engine 11; REVIEW-a E11]
226. If you walked out on an invitation, you were pulled back to bed anyway. **fixed**. `TM_Walk.psc:56-62`. [engine 12; REVIEW-a E12]
227. Two residents were missing in the bug report. **fixed**. `TM_Health.psc:103`. [engine 15; REVIEW-a E15]
228. People who weren't there could chat. **fixed**. `TM_Folk.psc:442, 728`. [diff-folk 6]
229. "They wait two minutes" was five. **fixed**. `TM_Folk.psc:73, 570-583`. [diff-folk 10]
230. The seventh and the eighth could be cut off in the middle of a line. **fixed**. `TM_Resident.psc:495`. [diff-folk 12]
231. One swing counted twice in a drill, and a blow could start a call that was thrown away. **fixed**. `TM_Guard.psc:347-362, 384-407`. [fable-newcomers 4; merge-review-fixes 5; merge-score, "Against the newer scripts"]
232. Her gifts didn't match her words. **fixed**. `TM_Guard.psc:533, 540`. [order-notes 1]
233. She promised a warm stone in the bed, and it never got there. **fixed another way**. `tools/guard_texts.py:75`: she says "by your bed" now, where it is. The comment at `tools/annex_guard.py:36` is old. [order-notes 3]
234. A line about the snow promised more than the script does. **fixed**. `tools/lady_texts.py, tonight`. [order-notes 5]
235. Whispers reached you in your own bed. **fixed**. `TM_Haunt.psc:301`. [haunting 5; REVIEW-a H5]
236. Statues turned once when you left and never again that way. **fixed**. `TM_Haunt.psc:355-358`. [haunting 6; REVIEW-a H6]
237. A far sound could come in the middle of somebody's words. **fixed**. `TM_Haunt.psc:199-203`. [haunting 7; REVIEW-a H7]
238. A third of the small changes couldn't be seen. **fixed**. `TM_Haunt.psc:376-379, 389`. [haunting 8; REVIEW-a H8]
239. Sounds came from the room you stood in, or looked into. **fixed**. `TM_Haunt.psc:304-308, 321`. [haunting 9; diff-staff 7; REVIEW-a H9]
240. The same door stood ajar at every other homecoming. **fixed**. `TM_Haunt.psc:109`. [haunting 10; REVIEW-a H10]
241. Choosing gentle straightened everything in front of you, or did the wrong thing while you were out. **fixed**. `TM_Haunt.psc:464-469`. [haunting 11; diff-staff 5; REVIEW-a H11]
242. Two seconds after a gesture another line landed on top of her answer. **fixed**. `TM_Resident.psc:883, 955, 985`. [voices 1; REVIEW-b 3, C]
243. With voices, perhaps nobody would ever have spoken, and nothing said why. **fixed**. `TM_Voice.psc:86-107 (whether it takes, only the game can show)`. [voices 2; REVIEW-b 7]
244. With voices, somebody could lose her ordinary game voice, or get a wrong one for good. **fixed**. `TM_Voice.psc:128-154, 280-290`. [voices 5; fable-voices 2; diff-folk 4; merge-review-fixes 3; REVIEW-b 32]
245. With voices, a line was cut off when the hour struck. **fixed**. `TM_Folk.psc:598, 625; TM_Resident.psc:418; checks/try_voice.py, cut()`. [voices 6; REVIEW-b 30]
246. Two lines for one person in the same instant: one vanished. **fixed**. `TM_Voice.psc:60-65`. [voices 7; REVIEW-b 33]
247. After a load a talk menu could open by itself or before the house was awake. **fixed**. `TM_PlayerAlias.psc:12, 21; TM_Voice.psc:273`. [voices 8; diff-folk 5; REVIEW-b 34, A]
248. A second press on a servant put the next line over the first. **fixed**. `TM_Servant.psc:475-478`. [voices 9; REVIEW-b 35]
249. A press in the instant she ended was held for up to 30 seconds. **fixed**. `TM_Voice.psc:208-213`. [fable-voices 5]
250. Without voices each line asked one question too many. **fixed**. `TM_Voice.psc:59`. [fable-voices 6]
251. If "somebody is speaking" ever got stuck, half the house would have waited forever. **fixed**. `TM_Voice.psc:176-183`. [fable-home 9]
252. The slate could practically never say that the hall had been mended. **fixed**. `tools/annex_slate.py, NEWS; TM_Slate.psc, UnseenBelow`. [merge-slate 1]
253. The slate promised something from one of them, and she handed over something else. **fixed**. `TM_Lady.psc:395-409`. [merge-slate 2]
254. Self-checks reported faults that weren't there. **fixed**. `TM_Slate.psc:66-79; TM_Score.psc:154`. [merge-slate 3; merge-score 2]
255. The slate was tested against flags, never against the house. **fixed**. `checks/try_slate.py:168, 184-200`. [merge-slate 4]
256. Switched on by the bug-report power, the slate could say something untrue. **fixed**. `TM_Slate.psc:50-64`. [merge-slate 7]
257. The candle's refusals reached through the whole castle and took your way back away. **fixed**. `TM_Indoors.psc:50`. [merge-indoors 1]
258. The candle offered the whole castle before the hearth was lit. **fixed**. `TM_Indoors.psc:11`. [merge-indoors 2]
259. Raising the candle brought back the story's first task. **fixed**. `TM_Main.psc:268`. [merge-indoors 3]
260. The candle could be raised in the middle of a drill. **fixed**. `TM_Indoors.psc:23`. [merge-indoors 4]
261. The same record numbers were used by the three helps. **fixed**. `checks/files.py:19-22; data/formids.json`. [merge-score 1]
262. After your best round nothing told you that you had earned the day's edge. **fixed**. `TM_Score.psc:130`. [merge-score 4]
263. The board hung where you had to look for it. **fixed**. `tools/annex_score.py, BOARD (beside the mark)`. [merge-score 5]
264. The builder's report on the drills had no results. **fixed**. `PROGRESS.md, table, help 3: run at the merge`. [merge-score 6]
265. One forecast could be read as if the attackers were already inside. **fixed**. `tools/house_texts.py:349`. [words 3.12; REVIEW-b D, 93]
266. One of them told the same joke twice. **fixed**. `tools/house_texts.py:111-112`. [REVIEW-b E, 68; words 2]
267. "Four thousand years" was said seven times. **fixed**. `data/voice-lines.json, GudrunX005, Quintil000`. [words 3.6; REVIEW-b F, 55]
268. Two nearly equal answers: "Nothing, yet". **fixed**. `data/voice-lines.json, EiraXXX039`. [words 1d; REVIEW-b 50]
269. Two nearly equal answers: "Good. I wanted that understood". **fixed**. `data/voice-lines.json, Azhkarr033`. [words 1d; REVIEW-b 51]
270. "Nobody ever did this before you" closed a dozen lines. **fixed**. `data/voice-lines.json, EiraXXX024, Azhkarr047; the others stay, as planned in PROGRESS.md`. [words 3.1; REVIEW-b 52, 86]
271. "We don't speak of it" ended nine lines. **fixed**. `data/voice-lines.json, LinnXXX004, Quintil009, GudrunX012`. [words 3.3; REVIEW-b 53]
272. "Don't tell X" ended three answers. **fixed**. `data/voice-lines.json, EiraXXX040`. [words 3.5; REVIEW-b 54]
273. Rain in a place where it snows. **fixed**. `data/voice-lines.json, LinnXXX031; two old memories of rain stay`. [words 4; REVIEW-b 56]
274. One of them had stood in two places at once. **fixed**. `data/voice-lines.json, Steinvo009`. [words 4; REVIEW-b 58]
275. A quote inside a line fell flat when read aloud. **fixed**. `data/voice-lines.json, GudrunX014`. [words 5; REVIEW-b 60]
276. The same whim with plants and icicles three times. **fixed**. `data/voice-lines.json, IsveigX022, IsveigX030; two are left, which is bearable`. [words 2; REVIEW-b 61]
277. Two were cozy or all charm from the first word, one gave a feeling away. **fixed**. `tools/house_texts.py:166, 318; tools/guard_texts.py:5`. [words 2; REVIEW-b 69, 70, 71]
278. A scene explained its own mood. **fixed**. `tools/house_texts.py:238`. [words 2; REVIEW-b 72]
279. Two of them shared "one" for "I". **fixed**. `data/voice-lines.json, IsveigX003, 008, 023, 086, 094`. [words 1a; REVIEW-b 73]
280. One word marked one of them, and others used it too. **fixed**. `data/voice-lines.json, EiraXXX030, 049, 059; IsveigX036; GudrunX023`. [words 1c; REVIEW-b 74, 75, 77]
281. The same small sentences from two people ("It tickles", "Leave it there", "And then?"). **fixed**. `data/voice-lines.json, GudrunX021, Quintil029, Quintil060`. [words 1d; REVIEW-b 76, 78, 85]
282. The same joke or picture from two or three people. **fixed**. `data/voice-lines.json, MaudXXX003, LinnXXX001, Azhkarr017, IsveigX022, Quintil000, GudrunX022`. [words 1d; REVIEW-b 79, 80, 81, 82, 83, 84]
283. Turns of phrase used by several ("I've never been so", "Mind the", "I'm not an animal", "a very patient"). **fixed**. `data/voice-lines.json, Azhkarr031, Steinvo035; tools/house_texts.py:342`. [words 3.2, 3.4, 3.7; REVIEW-b 87, 88, 89]
284. One joke told twice, and contractions from somebody who has none. **fixed**. `data/voice-lines.json, MaudXXX020, Azhkarr003, 027, 057`. [words 3.9, 3.10; REVIEW-b 90, 91]
285. Four words from our own world, and brambles under snow. **fixed**. `data/voice-lines.json, GudrunX025, Azhkarr020, LinnXXX052, Quintil016, EiraXXX006`. [words 3.11, 4; REVIEW-b 92, 96]
286. Four lines that were lost or odd when spoken. **fixed**. `data/voice-lines.json, Azhkarr013, LinnXXX042, IsveigX078, EiraXXX028`. [words 5; REVIEW-b 97, 98, 99, 100]
287. No test held that at most 13 are up when you come home, that the mistress is dressed finest, or that a number still means the same piece. **fixed**. `checks/try_household.py`. [REVIEW-b 42]
288. No test held the household's opinions of the two newest, or that no two of them share a face. **fixed**. `checks/try_household.py:34-38`. [REVIEW-b 43, 44]
289. In the long simulated lives a rest in the pool gave no bonus. **fixed another way**. `checks/world.py:157, 252`: the command exists there now and does nothing; `checks/try_bath.py` counts it. [bath-kitchen, "Test gap"; REVIEW-b 49]
290. A test of the kitchen was out of date, and new ones had to go in. **fixed**. `checks/try_kitchen.py; checks/try_bath.py`. [test-kitchen 4]
291. The design document promised things nobody had built: silent steps, making way, a joke told otherwise, beds in use on a raid night, two who are never in one room. **fixed**. `expansion-build.md:1135-1186 (commit 1bece8b)`. [order-notes 6, 7, 8; REVIEW-b 45, 46, 47, 48]
