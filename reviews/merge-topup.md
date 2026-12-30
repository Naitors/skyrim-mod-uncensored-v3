VERDICT: merge after two small fixes in `TM_TopUp.psc` (1 and 2 below). 3 to 6 are small and optional. Nothing found that loses, doubles or makes an item, breaks a save, gets stuck, or costs frame rate.

Read: branch `wt-topup` 5a850f9 against base 562e56e. `wt-merge` has only documents on top of that base, so the scripts still fit. Line numbers are `TM_TopUp.psc` unless another file is named. The worktree was not changed.
(SPOILERS below.)

"Shown" means I ran it in the simulator from a scratch copy. The simulator isn't the game. In particular it answers every engine call at once, so I made each call cost one picture (why: see 1).

The fixes for 1, 2, 4 and 5 are tried in the scratch copy: `/tmp/claude-0/s/307969720112/scratchpad/rev-topup/fixes.diff`. It compiles, and all 11 questions of `try_topup.py` pass with it.

## To fix before the merge

### 1. He presses, walks out of the door, and it is silently not done (shown; how long it takes in the game is an estimate)
`:105-108`, `:431-433`. Leaving sets `Job = 0` without a word. The basket stands by the door, and the idea is that he is dressed for the road, so walking out right after the press is the normal way to use it.

In the simulator counting looks quick. In the game most engine calls cost a script about one picture each (Creation Kit wiki, read through a search summary), and SKSE's own source doesn't exempt `GetNthForm`, `GetNumItems` or `GetName` (read). With that cost put in:

| Pack | Counting, 90 fps | Counting, 45 fps | Filling an empty pack, 90 / 45 fps |
|---|---|---|---|
| 15 kinds in 80 rows | 3.9 s | 6.5 s | 1.7 / 2.9 s |
| 30 kinds in 150 rows | 7.3 s | 12.3 s | 3.1 / 5.1 s |
| 45 kinds in 300 rows | 13.5 s | 22.9 s | 4.3 / 7.7 s |

- **"This is what I carry", out after 3 s:** nothing said, nothing remembered. If there was an old list, it silently stays. He finds out on his next visit, or never.
- **"Top me up", out after 1 s:** 20 of 30 kinds, nothing said. He believes he is packed.

Stopping on leaving is what was ordered. Not telling him isn't, and it breaks "brings exactly what is missing".

**Fix:** `Leave()` says one line if something was running, he is out and no raid is on ("You were gone before it had finished counting." / "... packing."), and `OnUpdate` calls `Leave()` instead of setting `Job = 0`. The bell stays silent; I checked that with the real chain.
**If you want it quicker as well:** `GetContainerForms()` gives all rows in one call, so the second round and the moving rows disappear. It is in `build/imports`, but those come from the SKSE for the flat game. Check that SKSEVR has it first. Not tried.
**Test:** `the_bell` can't see this. Its `ours()` only knows lines that begin in a listed way, so any new line passes unnoticed. For "leaving" it should ask for exactly this one line.

### 2. A double press can open the basket behind the box (shown if the game counts a message box as a menu; sources disagree on that)
`:48` comes before `:52`. The second press asks `IsInMenuMode()` first. If the box from the first press is already up and that answers yes, `Opened` returns False and `TM_Home:989` opens the basket behind the box. The guard for "twice in one breath" is never reached.

- Shown with the second press 0 to 0.3 s after the first: one box, basket opened once, every time. With the answer "no" it is right every time.
- The wiki says menu mode is whenever the game is paused. A modder's widely copied script says message boxes don't count. I could not settle it.
- Nothing is lost; he has two windows on top of each other.

**Fix:** ask the menu and combat questions first, keep the answer, then look at `Asking`, and only then return False. The order matters: both questions can make the script wait, so nothing may come between the look at `Asking` and setting it.
**Test:** `twice` lets the box stand open without setting `w.inmenu`. It should set it.

## Small

### 3. "It won't forget one of them" isn't true for his own brews (shown for the code; how the game numbers brews is memory)
`:199`. A potion he brewed himself is dropped from the list once its last bottle is gone (`:371-381`). The next batch of the same potion is another form if its strength differs, and strength rises with his skill. With nine new bottles in the chest it says "Still short of Potion of Health.", brings none, and forgets it.
**Fix:** end the line at "Counted. N kinds of things.", and give the README one sentence: a brew of your own counts only as long as that batch lasts. The builder's report names the case of two brews sharing a number, but not this commoner one.

### 4. The same name twice in one line (shown; that the names are the same in the game is memory)
`:354-361`. Empty and filled soul gems are different things with the same name, and so are two of his own brews. He can read "Still short of Grand Soul Gem, Grand Soul Gem and 1 more."
**Fix:** skip the second name if it equals the first. Then it reads "Grand Soul Gem, Iron Arrow and 1 more."

### 5. The last line can come twice after a load (shown only if asking for the time makes a script wait)
`:427`. `Enter` calls `Begin(Job)`, which asks for the time and then writes the old `Job` back. If the copy from before the load finishes in between, the job starts again. 5 of 240 runs with 3384 loads said the line twice; the items were right every time.
**Fix:** in `Enter` set `Since` and the timer only, and leave `Job` alone. Then 0 of 240.

### 6. What the tests don't try
- **The living house: yes.** Nearly everything goes through the real basket and `TM_Home.Press` in a full house, and 48 days are lived.
- **The bell: only by setting its flags by hand.** I pulled the real chain in the middle of counting and of filling: both stop, nothing is said, nothing more moves, the basket opens without a box in the raid.
- **Waiting: only at three of the engine calls it uses.** I made eight of them wait one picture each and loaded 1267 times in the middle: no wrong count, nothing lost, never two lines.

## Looked at and found right
- **Items:** one `RemoveItem` from his chest to him, never more than the chest has or he is short of. If the sorter moves a thing in between, less arrives, and the last line is counted from his pack, so it stays true. The known gap (one or two kinds in the sorter's hands) is as the builder says, and harmless.
- **Two copies after a load:** each number is taken before anything can interrupt, so no kind is brought twice. There is only one timer.
- **Stuck flags:** `Job` lets go after 30 s, `Asking` after one second and at every load, and the wait for the basket and for the other copy both end by themselves.
- **`Message.Show` returning -1:** the basket opens.
- **Array contents:** None, number 0, a reused number and another kind of thing under that number are all handled before the thing is used.
- **Off:** no box, the basket opens as before, a running job stops. The list is kept.
- **Raid:** nothing asked, said or moved. Only if a bell went while the box stood open and he then chose "Put things in" could the sorter still say "Put away"; the game is paused while the box is open, so this needs a mod that unpauses menus.
- **Frame rate:** no new things standing, one small call at a time, no timer when nothing runs.
- **The order:** own module, own switch, no box when off, at most 64 kinds with one line about it, one line at the end. "Still short of" instead of "the house is out of" is the more honest wording. Arrows in the quiver count, which is right.

## Not settled
- Whether a stolen thing stays marked as stolen. It is the same call the sorter uses; the headset test asks for it.
- Whether a press that comes late shows a second box after the first is closed. The headset test asks for that too.

Sources: SKSE source, github.com/ianpatt/skse64 (`PapyrusObjectReference.cpp`, `PapyrusForm.cpp`), read. Creation Kit wiki pages on performance, `IsInMenuMode` and `RegisterForSingleUpdate`, and the Nexus forum on message boxes: only through search summaries, because those sites can't be opened from here.
