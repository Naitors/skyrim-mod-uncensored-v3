VERDICT: merge after fixing 5 things (1 to 5 below). 6 to 9 before the handover to the player; the rest is polish.

# merge-pc-tools: PC-FINISH.md, its tools, the installer, REPORT.md (SPOILERS in places)

Branch `wt-pc-last` at d2738bc, base 6da85f7, read in `/home/user/skyrim-mod/.claude/worktrees/pc-last`. Nothing run but short read-only snippets. "Certain" = read in the code; "likely" = code plus my memory of the outside program; "only the PC can show" = nobody can know from here.

**The four questions, short**
1. Safety: I found **no command that edits, moves or deletes a game file, a save, another mod or one of MGO's folders**, none that uses sudo, logs in, reads a key, starts the game, or stops a process it didn't start. What comes nearest is 5 (our own profile's lists on a full disk), 10 and 14.
2. PC-FINISH.md: every command, option, file, function and number in it exists (on v3 too, where the scripts are newer). What is wrong or missing: 1, 4, 6, 7, 8, 10, 11, 12.
3. Undo: complete for everything inside Mod Organizer. What stays outside is named to the player. Two small holes: 13.
4. REPORT.md: no spoiler found, no "works in the game". Ten TODO marks, and four sentences that say more than anybody knows: 9.

## Before the merge

### 1. `look.py cost` can't give an answer until the frame branch is in, and its check doesn't notice
`tools/look.py:353-357`, `PC-FINISH.md:319-326`, `checks/gaming_pc.py:55-63`. **Certain.**
- `bill()` needs `by_people` in `build/view.json`. Only `checks/view.py` **on the frame branch** writes it (`frame/checks/view.py:127`). On v3 and on this branch `view.py` doesn't.
- Merged before frame, the session on the PC gets `!! build/view.json is missing or old: run ./build.sh check full first, then this again`, exit 2, every time. "First, then again" is 25 minutes a round, and the text gives no way out.
- `what_she_costs` passes all the same, because it writes its own pretend `build/view.json`. So the suite is green while the step can't work.
- The format matches frame's (`{people in view: [triangles, draw calls]}` of the castle alone, the follower added as the middle person). I checked that every `tm_worn_*.nif` it opens exists for all 15 dressed people. The count is on the safe side (the dearest people are put into every view).
**Fix:** merge frame first. In the check, also ask that the real `view.json` of the last full run has `by_people`. In PC-FINISH: "if it still says missing or old after one full check, leave it and say so".
Also here: the check writes its pretend numbers into the real `build/view.json` and puts the old file back in `finally`. Stopped in between, `[{}]` or 930,000 stays, and `cost` then reports that. Use a file in the temp folder (`bill(C, f=...)`).

### 2. Taking over "only these files" breaks two checks; three more files belong to it, and one must be merged, not copied
**Certain.**
- `PCF-clothes.md` is deleted on this branch, and `checks/gaming_pc.py:313` fails if it exists. v3 still has it.
- `checks/glow.py`: this branch adds `FILL` (line 59, used by `gaming_pc.py:316`), frame adds a skip for the night sky at line 28. Copy either whole and the other is lost: `the_steps` falls over with no `glow.FILL`, or "7 light" fails on frame's vault. Merge it with git.
- `data/house.json`, the two notes in `"skin"` and `"blue"`: v3 still says "lower fill to about 0.25" and "towards 0.30". PC-FINISH.md:257 and 275 say 0.40 at least and "leave `fill` as it is", and `glow.py` refuses below 0.40. A session that believes the note in the file fails step 12.
- `data/voices.json`: one mix (`af_sky` to `af_river`), as the builder says.

### 3. The Wine folder of our own is very likely called "does not start" on its first try
`tools/ownwine.py:11-22` (`ready`). **Likely; only the PC can show** (Wine crashes in the cloud, and both checks use a pretend `wine` that touches `system.reg` at once).
- `ready()` runs `wineboot -i` and then looks for `system.reg`. As far as I remember, wineserver writes the registry files when it ends, a few seconds after the last program has gone; that is why install scripts put `wineserver -w` after `wineboot`. Right after `wineboot` returns, the file is usually not there yet.
- Then `shapes.py make` stops with "Wine does not start on this PC. They keep their own clothes", and PC-FINISH.md:210 says "give it one try". The player asked for "build them in BodySlide if needed", and it would be given up on a false alarm. `voice.py make` makes its first run without lips for the same reason (the next `make` adds them).
**Fix:** after `wineboot`, `subprocess.run([wineserver, '-w'], env=env(), timeout=60)`, then look. Three lines.

### 4. "Use these voices: 1b 2a 7c" means nothing to a new session
`tools/voice.py:414-416` (the page), `PC-FINISH.md:390-391`. **Certain** for the text; how he comes back is his choice.
The session doesn't wait for him (rightly). He listens hours or days later and pastes the line from the page into Claude Code, quite possibly a new session. There is no CLAUDE.md, and the line doesn't say where the instructions are. A fresh session will guess, or ask. The whole voice feature hangs on this one sentence.
**Fix:** let the page make the line `Read PC-FINISH.md, the step Voices, and use these voices: 1b 2a 7c` (one string in the script; `choose` already takes the numbers out of any sentence, and "read" doesn't trip the refusal in `main`).

### 5. Three of Mod Organizer's lists are written in place, not swapped in
`installer/tallowmound_setup.py:383` (`write_list`), used by `add_to_modlist`, `add_to_plugins` (`:483`, when the profile Tallowmound exists and a line is missing) and by `tools/voice.py:391-393` (`enlist`, every first `make` and every `remove`). **Certain** in the code; needs a full disk or a kill in that moment.
`open(p, 'wb').write(...)` empties the file first. If the disk is full, or the session is stopped just then, `modlist.txt` or `plugins.txt` of the profile Tallowmound is left empty or cut short. That profile holds the saves he has played with the mod; Mod Organizer would show every mod unticked, and a save loaded like that is damaged. A copy of the list exists, but nobody is told to look.
`dye.py` and `shapes.py` already do it right (`put`: write `.new`, then `os.replace`).
**Fix:** the same two lines in `write_list`. And in `enlist`: take `--backup` like the others (it always writes to `~/Tallowmound-backup/lists`), and compare the copy before going on.

## Before the handover

### 6. Headset tests the player asked for that are in neither list
- **The three helps** (slate, candle indoors, best score): "Add a headset test for each to PC-FINISH.md" (`PROGRESS.md:780`, P4). Not on this branch, and none of the three help branches touches PC-FINISH.md or REPORT.md. REPORT.md:47 and :129 are TODO lines for them. The same will be due for the next three ideas.
- **An arrival** (PC-FINISH.md:445) and **"New clothes. Are they really worn?"** (:434) have no row in REPORT.md section 6, though :419 says "Everything below is in it too". He can't test what isn't on his list.
- **Drills:** "it ends when I say so or step off the floor" (`PROGRESS.md:584`). Only stepping off is tested (REPORT row 24, PC-FINISH.md:429). Add "or ask her to stop".

### 7. Step 13 copies `dist/` into `release/` whenever it is reached
`PC-FINISH.md:339`. **Certain.** The remark says "not if you took the way out in step 12". It doesn't name the way out of step 2 (:124, "tools can't be had": no `dist/`, the `cp` fails, harmless) or a build that stopped half-way (an old zip beside a new list: the setup script then stops with "missing or damaged in the package", nothing is installed, and `release/` is spoiled).
**Fix:** "only after `./build.sh check full` has passed in this run. Otherwise leave `release/` alone; if you copied by mistake, `git checkout -- release`."

### 8. Smaller things in PC-FINISH.md
- **:101-103, "First action of all".** The first actions are `git switch`, `git pull` and `--help`. They touch only this folder, but the rule is his, word for word. Say so in one line ("these change nothing outside this folder"), or the session may stall on it.
- **:94, starting again.** A session that finds `build/pc/progress.md` skips step 1. If he has played in between, the newest saves are in no backup when it goes on. Every tool that writes makes its own backup first, so nothing is at risk; but say "run `--scan` again if a save is newer than that backup".
- **:76 and :94.** `build/pc/` doesn't exist before the first tool that draws something. `> build/pc/fit.txt` then fails in the shell before the tool starts. Add `mkdir -p build/pc` to step 1.
- **:332-333, the way out of step 12.** `git checkout -- data release` also throws away `data/voices.json` if he has chosen and it wasn't committed yet (:415 says "Commit ... if he has chosen", but not when). Say "commit it right after `choose`".
- **:375-377, Kokoro.** `$T` and `$U` are unquoted (a home folder with a space breaks all three lines), and `curl -L` without `-f` saves an error page under the model's name; `voice.py tools` then says Kokoro is there and it fails to start (cleanly). Quote them, add `-f`. Both addresses answer today (I asked the public server; the tag `model-files-v1.0` has the same two files).
- **:356.** After `git push origin HEAD~1:claude/version-3` the local branch keeps a commit that can never be pushed, and every later push is refused again. Known cause: the package is over 100 MB (builder's point 1).

### 9. REPORT.md
No names, no rooms beyond what he asked for, no story. "passes its automatic checks" and "not been played yet, by you or by anybody" are there. What isn't right yet:
- **Ten TODO marks** (:1, :5, :47, :55, :70, :87 twice with :88, :90, :92, :129). :5 is the sentence he relies on most.
- **:108 "The making was tried here with the real model."** True for Kokoro only. XTTS and both lip programs ran only as pretend ones (`reviews/pc-last.md`). Say "with the real Kokoro model. The more expressive one and the lip programs were only tried as stand-ins."
- **:110 "which Mantella usually brings"** is a guess. "may bring".
- **:151, row 2, "About the same frame rate as in a busy inn in MGO."** Nobody knows that; the count says at most just under the limits, which is far more than an inn. "Write down the number" is enough.
- **Section 2, "nothing else is touched".** Missing: `~/Tallowmound-backup` (a full copy of all saves at every run, the largest thing put on his PC; it is only in section 5), and that the session commits and pushes to his repository from his PC.
- **:77 "byte for byte"** holds until he opens Mod Organizer: it then writes the new folders, unticked, into the lists of his own profile by itself. Harmless, and gone after `--remove`, but say it, or he compares and wonders.

## Polish
10. `installer/tallowmound_setup.py:415`: the backup copies `ModOrganizer.ini` whole. Current Mod Organizer keeps no key in it (memory; old versions did). Nothing prints it. One line in the rules: "never show `ModOrganizer.ini` or its copy".
11. Two sessions at once: every tool looks for open programs and open files first, but there is no lock between two of our own tools. The gap is the moment between that look and the first rename. A lock file in the backup folder would close it.
12. `tools/voice.py:243-251`: `voice.py tools` empties `build/pc/voices/lips` each time. Run while a `make` is going in the background, it takes that run's lip program away (voices stay, mouths don't move). Only create the folder in `make`.
13. Undo, the two holes: (a) `remove()` (`tallowmound_setup.py:530-533`) checks and deletes folder by folder; if the second isn't ours, it stops with the profile already gone. Check all three first. (b) `--remove` leaves `data/wardrobe.json` pointing at dyed or built pieces; a later build expects them. `dye.py undo` and `shapes.py undo` do put that right, so PC-FINISH :463 should say "those two first, then `--remove`".
14. `tools/shapes.py`: BodySlide runs in our Wine folder but can still see the whole disk as `Z:`. Its game folder, output folder and working folder are all ours, so by its public source it writes nowhere else. Never tried with the real program; PC-FINISH.md:210 says so.

## Looked at and clean
- **Backup:** first thing in every run of the setup script, all save folders found plus every profile's files and the ini, each file compared by checksum, refused inside Mod Organizer or the game, stops before anything else when space is short. `--scan` does the same and installs nothing.
- **Never his profile:** the mod is only switched on in the profile `Tallowmound`; his own lists, saves and ini are compared byte for byte at the end of each run.
- **Open programs:** install, remove, `dye.py make/on/undo`, `shapes.py make/on/undo`, `voice.py make/remove` all refuse, twice where they take long. WSL refuses to write. Only ancestors of the tool itself are excepted.
- **Stopping:** only its own children and its own Wine folder (`wineserver -k` with our `WINEPREFIX`, `killpg` of its own group).
- **Cut off and started again:** install (three renames, recovers from each), `dye.py` and `shapes.py` (list written before the first file), `voice.py make`, the BodySlide copy. Tried by the builder; the code agrees.
- **Spaces and umlauts:** paths go as single arguments everywhere in Python; lists are read as UTF-8 with the PC's code page as fallback and written back byte for byte. Only the Kokoro lines in 8 are unquoted.
- **Skin guard** (`look.py:36`) and **glow** (`:122, :232, :233`): both fixed as pcfinish 4 and 5 asked.
- **The checks look at nothing of the player's** (`pack.py run()`, `try_voice.py pc()`, `gaming_pc.py`): pretend home, pretend process list, temp folders. True as PC-FINISH.md:328 says.
- **FaceFXWrapper's arguments** match its public readme (the six-argument form for a 16 kHz file). LipGenerator's are from memory and look right.
- **Voices, household clothes, darkness at three settings, the eighth resident's drills, what a person costs:** each has its step or its row, with the gaps named in 1 and 6.
- Nothing adult, nobody undressed in any picture path, no recording accepted by `voice.py`.
