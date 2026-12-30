# pcfinish: PC-FINISH.md, PCF-clothes.md and the tools they call

Read as the session on the gaming PC. Paths are relative to the review copy. "Tried" = I ran the real function on a tiny made-up folder in the scratchpad.
Nothing found that loses a save or an item: the setup script backs up and verifies first, never touches the current profile, and an interrupted install recovers.
What I found is a session that cannot finish, and a few places where it goes against the player's rules.

## Serious

### 1. The full check cannot pass on the real gaming PC, and nothing says what to do then
`checks/pack.py:114` and `:116`, PC-FINISH.md:179-182. **Certain** (tried both halves).
- "Finds it by itself" (`pack.py:116`) runs the setup script without `--mo2`. `places()` (`installer/tallowmound_setup.py:64`) always looks in `/1TBSSD_SATA/skyrim/skyrimvr` and in every folder under `/`. On that PC it finds the real Mod Organizer as well as the pretend one. Both paths contain "mgo", so it answers "Found more than one", code 2. The check wants 0.
- "No saves anywhere" (`pack.py:114`) deletes the pretend saves and expects "--no-saves". `save_folders()` (`:139-145`) then searches all of `/home` and the disks, 15 levels deep, and finds the player's **real** saves. The pretend install goes through, and the real saves are copied twice into `/tmp` (in memory on many Arch systems). Only read, but the check fails.
- If Mod Organizer or the game is open, every pretend install returns 3, because `busy()` looks at the whole machine. More failures.

So "12 clean removal" always fails there. The text says "Everything must pass" and "change the choice, not the check". The session has nothing to change, and it is one step before the install.
**Fix:** in `pack.py run()` set `S.places = lambda: [f'{t}/home']`. Replace `S.busy` by one that only sees the processes the check started, or say in step 9 that Mod Organizer must be closed for the check.
Add to step 9: "If a check fails and it isn't one of your choices, put `data/` and `release/` back (`git checkout`), install the package as it came, and say so."

### 2. Doing steps 4 to 7 as written makes step 9 fail
**Certain** for a to c (read the check, did the sums), d from the code.
- a) PC-FINISH.md:163 "lower `fill`'s last number to about 0.25" (also in `data/house.json`, "skin"). `checks/glow.py:68` refuses anything below 0.30.
- b) PC-FINISH.md:154 "lower it towards 0.30". `glow.py:74` wants strength 0.18 on every face: a Breton face passes from 0.39, a Nord from 0.40. Two of her three faces are those, so there is almost no room below today's 0.42. `checks/gaming_pc.py:66` wants three BLUE from the real `fill` on a pretend face, and at 0.30 I get NOT BLUE too.
  The same sums say that a pale face at 0.25 is NOT BLUE in `look.py skin`, so ":163 still BLUE" can't come true either: the paint never touches the face.
- c) Step 6 tells the session to choose new faces. `checks/gaming_pc.py:60` has her present second face written in by name (`EncWarlockIce02BretonF`). If that face is replaced, the pretend game doesn't have it, `L.person()` gives None, and check 16 falls over.
- d) PC-FINISH.md:116, 134, 135, 137 say "take the outfit out of the file". `gaming_pc.py:31-36` and `house.py:421, 492` count on the first outfit of each being there. PCF-clothes.md:76 says so itself: don't delete, use `wardrobe.py own`.

**Fix:** a, b) let `glow.py` allow 0.20 when `skin.blue` is on and test only the first face for the lower bound, or drop both numbers from the text. c) take the name from `H['people']['Linn']['faces'][1]`. d) in the table write `wardrobe.py own NAME "why" --write` in all four places.

### 3. The setup script can't be told which profile he really plays
PC-FINISH.md:102 says "Use the profile he really plays: `--profile NAME` if the current one isn't it". The setup script has no `--profile` (`tallowmound_setup.py:486`; tried: "unrecognized arguments"). It compares with and copies whatever Mod Organizer has selected (`:105`, `:441`).
If that isn't the one he plays, all measuring is done on one profile and the install made from another: wrong mods, wrong load order, perhaps wrong saves. Nothing warns. **Certain** in the code; needs the wrong profile to be selected.
**Fix:** add `--profile` to the setup script (set `mo.current` and `mo.prof` as `tools/pc.py:40` does) and name it in steps 1 and 9.

### 4. The guard against pictures of bare skin has a hole
`tools/look.py:35`, `SKINTEX`. The second half, meant to catch every picture under `actors\character\`, has twice as many backslashes as it needs and can never match. Tried: `textures\actors\character\female\astridbody.dds`, `...\vampire\body_1.dds` and `...\character assets\skin.dds` all come out as "not skin".
A body part inside an outfit's mesh whose picture has such a name, and whose shader isn't the skin one (type 5), is then drawn by `look.py pieces`, counts as **cloth** in `fit`, and could be dyed by `dye.py`. That breaks "never make a picture of a body without clothes" and can call an uncovering outfit covered. The check (`gaming_pc.py`, `nobody_undressed`) only tries `femalebody` names.
Regex **certain**; how often a real mod does this: rare, only the PC can show.
**Fix:** `r'(female|male)(body|hands|feet)|\\actors\\character\\'`, and one of those three names in the check.

### 5. Whoever has a "glow" is treated as the blue one
`tools/look.py:121, 231, 232`. Steinvor has `"glow": "TM_StoneShader"`. `look.py skin` without a name tests her for BLUE with Linn's wash, and `look.py faces` paints **her face blue** in the pictures the session has to judge. It will reject good faces, or change `"blue"` for the wrong person. **Certain.**
**Fix:** ask for `s.P[who].get('glow') == 'TM_BlueShader'` in all three places.
Related: steps 4 to 7 don't know the seventh and eighth at all. "How the six look" has no line for them, the closing table in PCF-clothes.md lacks both, and "Five of the six" is old. Say in step 6 what their faces and washes should be like, or "leave these two alone".

### 6. Making lips uses the player's own Wine folder
`tools/voice.py:237`. `wine` is started without `WINEPREFIX`, so it takes `~/.wine`: creates it, or updates the one he has. That is outside everything the text says is written, and nothing undoes it.
A new prefix may also put up a "Mono is missing" window; the call then waits out its 60 s, and after five of those lips are off without a word about why. Missing prefix **certain**, the window **likely**.
**Fix:** `WINEPREFIX=KEEP/wine`, `WINEDLLOVERRIDES=mscoree,mshtml=`, `DISPLAY` empty; make the prefix once before the first line.

### 7. The player will read spoilers on the screen while the session works
PC-FINISH.md:53 covers messages, commit subjects and file names. But the commands themselves have names in them (`look.py candidates Eira`, `wardrobe.py own Berrit "..."`, `look.py fit Hem Tuck Aslaug ...`), and nearly every tool prints names, kinds and clothes. Claude Code shows commands, results and changed lines of `data/*.json` to whoever sits there. **Certain.**
A clash is worse: "report what it said" (:188) means repeating record names and mesh names such as `TM_...Eira`.
**Fix, three lines in "The rules":** the first message warns him that what scrolls past has spoilers and that he may look away until you say you're done. Send tool output to files in `build/pc/` and run without names where the tool allows it. When you pass on a stop or a clash, name the other mod only, never our side.

### 8. The two texts contradict each other where they meet
- PCF:8 "**Two** things here write to Mod Organizer" replaces a paragraph (PC-FINISH.md:71-72) that also names `tools/voice.py`. After the merge the text denies that voices write there. It's three.
- "Take it out of the file" against "don't delete": see 2 d.
- Numbers: PCF inserts two steps and calls the last one "step 10", but 10 is Voices now and 11 is "Tell him". "steps 2 to 7, which only read", "steps 3 and 9", "step 6" shift as well, and the dye step in between does write to Mod Organizer. Give the steps names, or renumber everything in one go.
- PCF:137 says an unknown light plugin is refused by name. `TM_Wardrobe.psc` (`Loaded`) now tries the number as well.

### 9. An interrupted `dye.py make` blocks itself for good
`tools/dye.py:321-330`. The files are written first, the list `tallowmound-dyes.json` last. If the disk fills up or the session is stopped in between, the folder is there without its list. From then on `make`, `on` and `undo` all say "this tool didn't make it" (`:271`; tried). The rules forbid the session to delete folders, so it is stuck and the leftovers stay in his mod folder. **Certain.**
**Fix:** write the list, with all the names it is about to use, before the first file.

### 10. Two things the player asked for are not there
- **The headset test for the drills / sparring** "in PC-FINISH.md either way" (`PROGRESS.md:519`). No word of it in PC-FINISH.md, PCF-clothes.md or REPORT.md.
- **"Build them in BodySlide if needed"** (`PROGRESS.md:443`). Both texts say never to build and hand the work to him (PC-FINISH.md:137, PCF:61-62). That may be the right choice, but it is a choice against his words. Say so openly in the final message, with the reason, or build into a mod folder of our own.

## Less serious

11. **Step 2 is wrong about Ubuntu, and its way out doesn't work.** "No root needed. On Ubuntu 24.04 `tools/bootstrap.sh` will do" (:86): that script needs root for its packages and for `/opt` (`bootstrap.sh:8-14`), and Python 3.13, which 24.04 doesn't have. `python` = `$TM_TOOLS/tmvenv/...` is empty there too. Name only `bootstrap-nosudo.sh`.
    ":95 If the tools can't be had, do steps 3 and 9": step 3 needs numpy (`tools/pc.py:4`), step 9 needs the build. Only the setup script works. Certain.
12. **Time and resuming.** A command in the foreground is stopped after ten minutes at most; the build takes about ten, the check fifteen, bootstrap and `voice.py make` longer. Say "run these in the background". Each command is a new shell, so `source env.sh` belongs in front of every one.
    Nothing records how far the session got. A second session starts at 1 with a full new copy of all saves, and in step 2 `cmp` now always differs because `data/` was changed, with "find out why before you change anything". Let it write finished steps to `build/pc/progress.md`, and skip `cmp` if `git status` shows changed data.
    `git pull` also stops if a commit from last time couldn't be pushed and the branch has moved on.
13. **`cmp` may differ on another processor** (last digits of sums in pictures and sound; only the PC can show). Set a limit: scripts and plugin must be the same, a few pictures or sounds may differ, go on.
14. **A mod folder that isn't where the ini says is guessed silently.** `mod_directory=D:/...` on Linux becomes `/...`; if that isn't there, `MO2.__init__` (`:102`) takes `<root>/mods`, existing or not. Tried: the scan then sees no mod at all, says that nothing clashes, and `install` creates a `mods` folder Mod Organizer never looks at. Unlikely with MGO. Fix: stop if `mo.mods` isn't a folder.
15. **WSL:** `busy()` reads `/proc`, where Windows programs don't show, so it would write into `/mnt/c/...` with Mod Organizer open. The text assumes Linux without saying so (`./build.sh`, `source`). Unlikely (`sealed-build.md:773` says CachyOS). Fix: stop, or ask `tasklist.exe`, if `/proc/version` contains "microsoft"; one line for Windows: only `release/tallowmound_setup.py`.
16. **:82 "If it says a program is open"**: `--scan` never looks (`main`, `elif a.scan` comes before `busy`). Fix: let `--scan` print it.
17. **xEdit (:191).** A window program nobody can click for the session, and as far as I remember it puts a cache folder into the game's Data. Drop the sentence.
18. **Honest at the end?** ":248 It passes automatic checks" is to be said in any case, also when the tools couldn't be had and no check ran there. Add "or, if you couldn't run them here: passed them in the cloud, not on this PC".
    `REPORT.md` still says "It is not installed yet" and "Nothing" under "What was installed", and nobody is told to change it. `PROGRESS.md` is written in the last step, after the only commit. Add: bring `REPORT.md` (spoiler-free) up to date, then commit and push again.
19. **Undo is not complete in what he is told.** `REPORT.md` section 5 and the readme in the mod don't know the dyes folder; `--remove` leaves it (`:479`). Also nowhere: `~/.local/share/tallowmound-tools` (4 to 5 GB), `~/Tallowmound-voices`, `build/`, and one full copy of all saves for every run of the setup script. Let `--remove` take the dyes folder too (it has its own list), and list the rest in the last step.
20. **Backup on a full disk:** the script stops cleanly with "Not enough space". The text doesn't mention `--backup FOLDER`. One line.
21. **Crashes instead of a clean stop** (nothing damaged): `plugins.txt` that isn't UTF-8 (`:270`, `pc.py:50`; I remember Mod Organizer writing that file in the system's code page), and a full disk in `keep_copy` after a finished install, which then leaves no report and no "byte for byte" line. Read with a fallback to cp1252; catch `OSError` in `main`.
22. **If git can't push** (:196): say why it matters. From his first save on, `data/formids.json` on that PC is the one that counts. A later cloud build without it could give his records other numbers. Put that in the message to him.
23. `release/tallowmound_setup.py` in this copy is older than `installer/` (no voices folder in `--remove`, and `scan` would take the voices folder for a clash). Step 1 and the emergency way both use it, so rebuild `release/` before handing over.
24. :200 "the three `AMBIENT` values": in `tools/layout.py:213-214` that can mean three numbers or three lines (`AMBIENT`, `AMBIENT_UP`, `AMBIENT_DOWN`). Name them.

## Clean
- Every command, option and file named in the two texts exists, apart from those above. The download addresses for the voices answer.
- Setup script: saves first and checked, symlinks and non-ASCII folder names fine, refuses folders it didn't make, looks for open programs twice, recovers from being cut off, played saves are backed up before `--remove`.
- `voice.py` and `dye.py` add only their own folder and line, after a copy of the list. No sudo, no logins, no keys read, no antivirus, the game is never started.
