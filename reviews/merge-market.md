VERDICT: merge after one real fix (1) and two one-line texts (2 and 3), all in `TM_Market.psc`. I could not make it sell anything he hadn't put in the sack and said yes to, lose or double a thing, or pay twice. But the promise "until the next morning you can have it back" is false: his things can be gone an hour after the yes, in the afternoon.

Read: branch `wt-market` 5329bf2 against base 562e56e. Line numbers are `src/papyrus/TM_Market.psc` unless another file is named. No worktree was changed.
(SPOILERS below.)

"Shown" means I ran it in the simulator from a scratch copy, with the module's own better boxes. The simulator isn't the game.
"Read" means it follows from the code. "Guessed" means it hangs on something about the real game that I couldn't settle.

Fixes for 1 to 4 are tried: `/tmp/claude-0/s/307969720112/scratchpad/rev-market/fixes.diff` (script and `checks/try_market.py`). It compiles, and all 16 questions pass with it, one of them new.

## To fix before the merge

### 1. A dawn isn't a morning: the time to change his mind can be over at once (shown)
`:103-107`. `Dawn()` sells at the house's next dawn. That dawn comes eight hours after the last one, as soon as he walks in or has slept an hour (`TM_Home.psc:208, 542`; `TM_PlayerAlias.psc:58-63`). It is not tied to the morning. A night he has kept always brings one too (`TM_Main.psc:1237`).

| What he does | What the box said | What happens |
|---|---|---|
| Home since 8:00. Yes at 17:00. Out of the door and back in at 17:20 | "It goes before morning, and until then you can have it back" | Sold at 17:20. The press offers nothing back |
| Same, but a nap of an hour and a half | the same | Sold at 18:36 |
| Home at 23:00. Yes. Sleeps from 23:18 to 6:30 | "in this chest by morning" | No gold in the morning. It comes about 18 hours later if he stays in |
| Sleeps three times in one day | "no more to give than that in one day" | 2250 gold in one day |

This is the only one that costs him something: the clause meant for the README says the same thing, and it isn't kept. It also breaks "a daily limit". The builder's report mentions the 2250, not the rest. The third row also makes the headset test fail for no reason.

**Fix (tried):** remember the day of the yes, counted from five in the morning (`SaidOn`), and let `Dawn()` go on only when that day is over. `Tick`, `Enter` and `Opened` call `Dawn()` too, so the gold no longer waits for the house's own dawn. Now all four rows are true, and there is one sale a day.
**Tests:** they forced dawns without moving the clock, so they couldn't see it. The diff moves the clock with every dawn and adds the question `morning_`, which fails on the script as it is.

### 2. "Nothing goes today" can be false (shown, very rare)
`:339`. If he has something on its way, chooses "Look through it again..." and has 128 or more things marked or worn, he reads "Nothing goes today." The old yes stands, and it is sold in the morning.
**Fix:** end the line with "It stays as it was."

### 3. "What you have marked as a favorite stays with you" holds once (shown for the code; that the game drops the mark is the builder's assumption, and I found nothing for or against it)
`:371`, `:595`. The thing comes back to his pack without its mark, or taken off. He isn't told. If he puts the same sword in by mistake a week later, nothing holds it back: it is in the question's count, without a name, and after a yes it is sold.
**Fix:** say so: "What you had on or marked doesn't go. You have it back. Mark it again."

## Small

### 4. The wait before the window and before the question (shown; the seconds are an estimate)
`:326-377`, `:457-539`. In the game most calls cost a script one picture. Neither `GetNthForm` nor `IsObjectFavorited` is exempt in SKSE's source (read). The range is: only the calls that surely cost that, up to all of them.

| | Window after the press | Question after the window shuts |
|---|---|---|
| 60 kinds in the pack, 5 put in, 90 fps | 1.4 to 1.8 s | 0.6 to 1.3 s |
| 100 kinds, 15 put in, 45 fps | 4.5 to 5.7 s | 1.2 to 5.0 s |
| 200 kinds, 40 put in, 45 fps | 8.9 to 11.0 s | 2.3 to 12.2 s |

- Up to 100 kinds nothing tells him that anything is going on. More presses on the chest do nothing, silently, for that time.
- If he walks off meanwhile, the window opens by itself wherever he is (shown at 851 units, 5 s after the press).
- If something new comes into his pack while the marks are written down, one marked thing can slip past (shown in 30 of 40 tries if the game puts a new row first; which end it uses is a guess). He would still have to put it in the sack and say yes.

**Fix (tried):** the line from 40 kinds on; no window if he is more than 600 away; count again if the number of rows has changed.
**Not tried:** a "Hold on." for a press in that time.

### 5. Things under way are out of his reach if he takes the mod out (read)
The README says to take his things along before removing it. What is in the sack between the yes and the morning can't be seen anywhere but in this chest's box.
**Fix:** one sentence under "Remove": "If something is on its way to the market, say you've changed your mind first."

### 6. A save in the middle of being paid could give him the gold and some of the things (read; I could not make it happen)
`:243-265`. A copy that starts after a load finds the price crossed out, takes that for "no sale", and puts the rest in the chest. In about 150 loads at that moment it never came to that: with a full sack paying takes 1.4 s at 90 fps and 2.8 s at 45, and the house only gets to it 1.9 s and 3.6 s after a load. That is not a wide gap, but it can only go in his favor.
**Fix, if wanted:** a fourth step ("paid, the things are still to go"), set right after `Due = 0`, that takes the things without asking for a price.

### 7. Another mod that empties boxes by itself (shown)
If one takes the things out of the sack before the morning, he has them and is paid all the same. Nothing is lost. I would leave it.

## At the merge
- **`data/formids.json` merges without a conflict and is wrong.** 13186 and 13187 then belong to two things each: the sack and the box of the pack-filling help, and two boxes. As with the other helps: keep the integration's file and let the build number the new names. `checks/files.py` would notice.
- **The README has changed since.** The sentence the builder's clause was written for is gone. After "What you keep in the house is never thrown away: ..." I would add, once 1 is fixed: "The one thing that leaves is what you put out for the market yourself and say yes to, and until five the next morning you can have that back too."
- The scripts merge cleanly. The basket's help can't see the sack, so it takes nothing out of it. I haven't run the two together, because that needs a new build.
- **The headset row should also ask for this:** save first, then put a sharpened thing he has *marked* in the sack with the rest. Is it still sharpened in his pack, and is the mark gone? What is refused goes back by `RemoveItem`, not by the call that "I've changed my mind" uses, and the row as written only tries the second.

## Tried, and found right
- **150 random lives** (2713 presses, 513 times yes, 168 times paid), with every call costing a picture at 30, 45 or 90 fps, and loads, bells, leaving, dawns, switching off and on, double presses and another mod's things thrown in at any moment. Each time I counted every thing, every coin and every yes: nothing lost, doubled, sold without a yes or paid twice. No flag stayed set, and nothing was left in the sack that nobody asked for. 240 more lives with the fixes: the same.
- **`try_market.py`** in the worktree: 15 of 15, 23 s.
- **Sale without a yes:** only the second button of the second box leads there. If the question is missing or can't come up (0 or -1), everything goes in the chest.
- **Never sold:** keys, gold, the mod's own things (by number, wherever the plugin stands in the list), what is marked or worn, the last copy of a book, things without a price, Azura's Star and the like. The arrows on the string do go, on purpose.
- **Prices:** right to the coin, also for very large heaps. No division by nothing.
- **Off:** the chest is only a chest, and whatever was under way is his again, also if he switches it off from afar.
- **Raid, leaving, several days, nobody to send:** all end in the chest or in one payment. If he leaves before the question comes, everything waits in the sack and is in the chest when he is back, with one line. A favorite he had put in by mistake is then in the chest, not in his pack.
- **The box's numbers:** `Show` takes them as it is used here, and `%.0f` is the right way to write them (Creation Kit wiki, through search summaries).
- **Rows that move when something is taken out:** counted from the last to the first, so none is missed.
- **Frame rate:** nothing drawn, one question to the sack every two seconds.
- **The order:** own module, own switch, only what he put in by hand. That is the safer of the two ways in the brief.

## Not settled (guessed)
- Whether a sharpened or enchanted thing stays that when `RemoveItem` moves it. A forum thread is about just that loss, but I could only see its question. The basket and the armory lean on the same call.
- A weapon in a holster on his body (a VR body mod) is probably neither worn nor marked for the game. If he puts it in the sack, nothing holds it back, although he sees it on his hip.
- Whether the window of a box that can't be seen opens. The armory's tray needs the same.

Sources: SKSE source, github.com/ianpatt/skse64 (`PapyrusGame.cpp`, `PapyrusObjectReference.cpp`, `PapyrusForm.cpp`), read. Creation Kit wiki (`Show`, native functions and frames) and the Nexus forum: only through search summaries, because those sites can't be opened from here.
