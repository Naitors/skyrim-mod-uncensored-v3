SPOILERS.

# Looks branch, before it goes into version 3 (30 December 2026, a fresh reviewer)

Read: the whole diff `wt-merge...HEAD` of the scripts, `house_spec.py`, `spec.py`, `annex_guard.py`, `house_people.py`, the checks and both data files; `TM_Resident`, `TM_Guard`, `TM_Folk`, `TM_Wardrobe` whole; what they call in `TM_Home`, `TM_Household`, `TM_Servant`, `TM_Lady`, `TM_OStim`, `TM_Touch`, `TM_Skin`, `TM_Health`, `TM_PlayerAlias`. HEAD 9348102; since then only 395d86d has come on top (form numbers, see "sound"), so every line number still holds. Nothing in the project was changed. "Reproduced" means: a short script of mine in the simulator, with the project's own sources. No check group, build or render was started.

**Nothing found that breaks a save, loses something of his, or leaves anybody without clothes.** Seven findings matter. 1 to 4 should be fixed before the merge, 5 to 7 are one-line things or a page in PC-FINISH.md. All are small.

**What became of it (30 December, 01:35 UTC):** 1 to 6 and the small things are fixed, each with a test that fails without it (`late`, `closet`, `salute` in `checks/try_guard.py`, `other_clothes` and `rank` in `checks/try_household.py`, `clothes_that_wait` in `checks/house.py`). 7 goes into PC-FINISH.md with the faces tool. `Decent` outside the wing stays: a person is dressed everywhere.

## Findings that matter, worst first

### 1. She can stay stone after her watch is over: at her place of work, or on the plinth
`src/papyrus/TM_Resident.psc:513` (in `Be`), after `Rises` (`:507`, `:574`)

- **What happens in the code.** `Be(3, False)` asks `Rises`, and that already calls `Guard.Stand(True)`. She is put on her spot and held (`Held` = 0 or 2). Then line 513 asks `H.Folk.Near(Me)`. That question was meant for the place she leaves, but by now `Me` stands on the statue's spot. If the answer is yes, `Be` returns before `Hidden_ = True` and before `Place = 3`. She is held, restrained and without AI, and written down as up and working.
- `Near` says yes when he is within 920 units, wall or no wall (from the room WL to the lady's door), and also from anywhere on that floor when the spot lies 45 to 76 degrees beside his view (`TM_Folk.psc:361-362`). `CanStand` allows both.
- **How the player gets there.** He is near her when her hour turns, so she can't go yet. The usual case is the hall at 22:00. Then he goes to another room. `Keep` sends her within 8 seconds, and that is always this path (`abNow` False). Reproduced: she went on watch 1637 times this way, from random places and with random directions of view. 228 times (14 percent) she was written down wrongly.
- **What he sees.** If he turns his head or walks on, it mends itself within 8 seconds. If he goes to bed or waits without doing so, it doesn't. In all 228 cases she was still frozen a minute after her hour had come.
  - From the door she is even moved to the training floor (`:582-586`) and stands there as a statue all morning. Pressing her gives "A sentinel in the castle's own gray stone…". No talk, no drill.
  - From the plinth she stays on it from 14 to 17.
  - Meanwhile `About()` is True: she takes part in the hall's chats as a statue, can be led to the supper table frozen, and answers a touch.
- **It ends** at the next change to rest (12, 17 or 22 o'clock), at a bell, or on a load (`TM_Guard.Check`). So not for good, but for half a day.
- **How sure:** certain from the code, reproduced.
- **Smallest fix, tried:** line 513 `If !abNow && !Me.IsDisabled() && (…)` to `If !abNow && !Watching() && !Me.IsDisabled() && (…)`. `Rises` has asked everything already. With it: 0 of 1950.
- **A net, if wanted:** the three lines of `TM_Guard.Check` (351 to 356) also in `Tick`. Then set `Her.Place = 0` as well. Otherwise she is let go with errand number 99, `Keep` thinks she is where she belongs, and she stands about until the next hour of hers.
- **Test that is missing:** `watched()` in `checks/try_guard.py` always sends him to (-300, 1000) and never lets him look past the spot. Wanted: he stands by her at 22:00, goes to the bedroom with the door 60 degrees to the side, sleeps till 8. She has to be at work with AI on and not restrained.

### 2. "Another outfit, please" no longer works on those who work here, unless a resident happens to be near
`src/papyrus/TM_Home.psc:1360-1364`

- The new question "is anybody within 1000 units" is only asked about residents, and it is asked before the servant is looked for (`:1373-1379`). He stands in front of a servant, asks, and reads "Nobody is near enough."
- **How to reach it:** any servant at work while no resident is within 14 m. That is common, as residents and servants are mostly in different rooms.
- **How sure:** certain, reproduced. Before this branch it worked at any distance. The tests don't see it, because `other_clothes` in `checks/try_household.py` has a resident 853 units away by luck.
- **Smallest fix:** look for `near` before the first `If`. For `b == 2`, a servant within 1000 is enough. In the branch below ask `near && (!who || …)`, because `who` can be None then.
- **Test:** move the residents away in `other_clothes`.

### 3. Two checks are red on this branch, and no file says so
`checks/try_household.py:305` (`other_clothes`) and `:343` (`rank`)

- `other_clothes` reports 139 problems ("Aslaug puts on 0, not 1…"), `rank` reports 7 ("Hem wears her own with everything there…").
- **Cause:** every outfit now carries `"measured": false`, and `house_spec.wardrobe` leaves those out. `checks/house.py:568` takes the mark away for its questions. These two were forgotten. `wt-faces` has not changed them either.
- The scripts are right: with the mark taken away `other_clothes` and `rank` both report nothing (I ran both).
- **Fix:** `o.pop('measured', None)` where both fill in the plugins.
- It also means that the group `annex_` has not been run since. The result in `build/g_annex.txt` is from 29 December, 08:16, and holds only the armoury. **Run all of `annex_`, `house_`, `files_`, `looks_` and `view_` once more after the fixes.**

### 4. In front of the carving, all three requests still go to somebody else, and "Plainer" can't be taken back there
`src/papyrus/TM_Folk.psc:458` (`Nearest`), `TM_Resident.psc:209` (`Watching`), `TM_Home.psc:1360-1374`

- Finding 5 of `second-look.md` is fixed for herself on watch, not for the carving. The carving is what stands there after "Plainer", whenever `"watch": "carving"` is chosen, and whenever thirteen are up.
- **What happens:**
  - He asks the statue for "Plainer": the carving comes at once. He changes his mind and asks again on the same spot: "Nobody is near enough.", or, if one of the others is within 14 m, *she* becomes plainer and he is told nothing. He can only take it back in the hours when she is up.
  - With the carving chosen: "Another face", asked in front of it at 18:00, changed Eira.
- **How sure:** certain, both reproduced.
- The new test `closet` steps around it: `ask(1) if k.m_about() else setattr(k, 'p_plain', False)` (`checks/try_guard.py`). That line should be `ask(1)` and nothing else.
- **Smallest fix:** a function in `TM_Guard` that gives what stands there (`Her.Body()` if `Held >= 0`, else the carving that is enabled, else None). `Nearest(True)` and the distance in `Bug` measure to that for number 7 when she is `Here && Hidden_`. "Another outfit" can then say that she is stone just now, instead of "There is nothing else in her wardrobe".

### 5. From the first evening of the story a living person stands in the closed wing, also during the raids
`src/papyrus/TM_Guard.psc:241-243` (`Enter`), `:114` (`Herself`); `TM_Home.psc:409` (`Bell`)

- `Entered` calls `Tell(1)` at any step, so `Enter` > `Stand(True)` > `Hold(3)` already runs when he first comes in (stage 50, step 0; reproduced).
- Before step 2, `Tell(5)` is never called, so `Settle` never freezes her: she stays there with AI on. And `TM_Home.Bell` returns at `Step < 2`, so `Guard.Bell` never sends her away.
- **What the player gets:** nothing to see, as the plaster is in between. But in all four story nights there is one more thinking person in the cell than before. The brief says raids stay as they are, and the script itself says that the night has stones of its own.
- **How sure:** that she is there: certain. What it costs, and whether she makes a sound or runs through her reactions to a fight behind the wall: a guess. She is a ghost, cowardly, helps nobody and is restrained, so I expect no harm to the fight.
- **Smallest fix:** `Herself()`: `Return CarvedG.GetValueInt() == 0 && !Her.Plain && H.Step >= 2`. The carving stands there until the wing is open, and `Tick` changes the two when he can't see it.

### 6. The salute when she greets him is given behind a box
`src/papyrus/TM_Resident.psc:879-882` (`Answer`)

- `Greet()` starts the salute and the next line opens the message box. A box stops the world. He sees at most the first frame, reads, chooses, and the salute runs when he has closed it, together with whatever she says next. After a raid `Comment()` starts it a second time in the same moment.
- He asked for it "when she greets me". Only the very first meeting (`Hail`, `:715`) shows it properly. The two reports (after drills, after a raid) are right.
- **How sure:** that the box comes at once: certain. That it stops the world: known.
- **Smallest fix:** greet him as he comes in, not when he presses. In `TM_Guard.Tick`: if she is `Here`, not `Hidden_`, `Hailed`, `Place > 0`, `Moment == 0`, not drilling, nobody is speaking, and he is within 620 and has her in view: `Greet()`. It keeps count of the day by itself. Leave the call in `Answer` for when he comes from behind.

### 7. Nobody on his PC is told to look at the watch, or how to choose the carving
`PC-FINISH.md` here and on `wt-faces`; `data/house.json:29`

- `data/house.json` says "PC-FINISH.md says when." It doesn't: neither version has a word about it.
- This is the one piece of the branch that stands entirely on what the game does, and the simulator can't say anything about it. Wanted as one row for the headset and one step for the PC:
  1. She stands there in a natural pose, not with her arms spread. Look when he comes in, after a load right in front of her, and after he has been outside.
  2. She doesn't breathe, blink or follow him with her eyes.
  3. After her watch she really walks (7, 14 and 19 o'clock), also after a load during the watch.
  4. Another outfit, asked of the statue, is really seen on her.
  5. If 1 or 2 fails: `"watch": "carving"` in `data/house.json`, build again. The global is a constant, so the console can't do it, and the save takes it over at the next load.
- After each load in front of her she comes alive for about four seconds and freezes again (`Again`, `Settle`). That is by design; he should be told, or he will report it.

## Small things

- **The wrong post for a moment.** `Stand(True, True)` in `TM_Resident.Turn` (`:1216`) and in `Bug` (`TM_Home.psc:1372`) takes `Post()`, not the place where she stands. If he has kept her at the lady's door past 7 o'clock by looking at her, and asks for another face or "Plainer", she vanishes there and appears in the hall. Fix: remember `Held` before `Drop` and use that place. Certain, rare.
- **The bell while she is being put there.** `Hold` waits in `MoveTo`. If the bell falls into that moment, she is enabled and restrained afterwards all the same, and can stand on the plinth through that raid, behind the bolted door. Made to happen in the simulator; afterwards everything was in order again. Fix: in `Stand`, `If H.Night.Phase != 0 && H.Night.Phase != 9` return False. Very rare, harmless.
- **Dressed with her AI off.** `NextOutfit` and `Decent` can change her clothes while `Still == 3`. Whether the game redraws somebody whose AI is off is a guess on my side (I think so). Cheap insurance: after either of them, on watch, `Guard.Again()`: she dresses, poses and freezes anew.
- **`clothes_that_wait` in `checks/house.py`:** the second question compares `m_choose` with itself whenever the outfit has to wait, so it can't fail there. It should say `!= k`. (`m_whole` in the first question is really tested, and `Choose` uses it, so nothing is hidden by it.)
- **`Decent` now works outside the wing too** (`TM_Folk.psc:593-597`). That was wanted. With the optional scene mod it means that somebody is dressed again every five seconds there as well. The ledger (104) says this is left on purpose for the wing; it should be known that it is everywhere now.
- `TM_Resident.psc:20-22`: the explanation of `Glows` hangs on `WithOwn`. Only a comment.
- Not from this branch: `Chat`, `ChatText` and `ChatWho` of `TM_Folk` have 160 entries. The plugin fills them, no script makes them. The limit of 128 is for arrays a script makes, as far as I know, and nothing here changed it.

## Whether the fixes for `second-look.md` are really there (scripts only)

| Finding | In the code |
|---|---|
| 4 statue's clothes | Yes: `Settle` dresses her, `Tick`, `Decent` and `OnLoad` ask statues, `Clothe` asks `Is3DLoaded`. I ran the test `closet`: it passes |
| 5 the menu means somebody else | For herself yes. For the carving no: finding 4. And it broke the servants: finding 2 |
| 19, 20 outfits and faces | Yes. Nothing fits a made face unless `made` says so |
| 21 a face change during a raid | Yes, `Turn` asks for the phase |
| 22 the struck clause | Yes, both halves |

## Looked at and found sound

- **Saves.** Every property that can be None is asked first (`Glows`, `WithOwn`, `Made`, `OfDress`, `Crown`, `Earned`); empty lists are really empty lists. `Faces` has six entries everywhere, and all 48 people exist. No new list longer than 128, no new loop without an end, no new registration for updates. The guard still has one single timer, for the drill only.
- **The new form numbers (395d86d).** 107 names added, no old one changed or gone, no number given twice, and none of them means something else in `origin/claude/version-3`. A save keeps what it has.
- **An optional mod gone.** An outfit, a face or RaceMenu missing: each leads back to her own clothes or a borrowed face at the load. `Missing` is started anew on every load.
- **Let go again,** apart from finding 1: stepping down for the first time, change of plinth and door, crown mended, plinth turned, bell, supper in the dark, "Everybody home", another face while held (the old body is let go before the alias changes), face plugin gone while held, carving chosen between two sessions. `Ready` lets go a second time, after she has been enabled.
- **Save and load while she is held,** leaving and coming back, waiting through a change of watch when he isn't in the way of finding 1: held again, dressed, on the spot. The tests `statue`, `posts`, `watch`, `closet`, `drill` and `salute` pass (I ran these six).
- **The optional scene** at 22:00 with her in it: she isn't sent away, because he is near her. **Staying the night:** `Order_` and `Rests_` keep her out of it.
- **Clothes.** New goes on before old comes off, also for the face that comes in. The collar that goes only with her own dress, the seal's writing, the crystal of the day and the lodgers are abilities with a picture on a bone, not things she wears. They can't push a dress off, be doubled, or get lost with an outfit. The writing is dark in all four moments and once she has signed.
- **Thirteen people.** She counts while she is held (`MayRise`), the household keeps one place free for her all the time (`MostNow`), whoever would be the fourteenth is the carving. 2 + 8 + 3 = 13 at the most.
- **Carving and herself at once:** I found no way except for the frame in which one goes and the other comes.
- **Checks that were loosened with a good reason:** `HELD` in `checks/files.py` (two exact lines, and a new rule that nobody but her is ever let go), `once` in `try_guard`, `amiss` and the skipped wardrobe question in `Life.sound` (only for a body nobody has seen yet), `as_it_ships` (the list by name went, the expectation is worked out now).
- **What was asked:** U2 done, with finding 6. U5 done, with the table above. "Herself, held perfectly still, not a carving", with the carving as the way out: built as he wrote it. Her own dress stays with the lady until the last stage. At most three outfits. U3, U4 and U6 are looks and faces: not judged here.

## Not looked at

- The pieces themselves, `checks/looks.py` as a run, draw calls in the views: `view_` has to be run once with everybody's new pieces on.
- How it goes together with `wt-faces`. Its `TM_Resident`, `TM_Home` and `TM_Wardrobe` differ in a few lines only; lines 513 and 1360 are the same there, so both fixes have to go there too.
- `data/formids.json` will collide with `wt-faces`: all 107 new names have another number there, and each of the 107 numbers belongs to another name there. Don't merge that file by text. Take one side whole and let the build give the other side's new names fresh numbers. `checks/files.py:22` finds a number given twice, but not a name whose number changed. Harmless as long as nobody has a save with either; do it before he installs anything.
- Until `tools/look.py fit` from `wt-faces` is in, nothing writes `measured`: with this branch alone nobody can ever wear an outfit from another mod. It harms nothing, as long as both are in before his PC is used.
