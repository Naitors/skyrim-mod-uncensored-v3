# pc-last: the path for the gaming PC, voices, REPORT section 6 (SPOILERS in places)

Branch `wt-pc-last`, worktree `/home/user/skyrim-mod/.claude/worktrees/pc-last`, commits a364859 to 29a72ea on top of 6da85f7. Nothing pushed.

## Results
- Passed on this branch: `checks/gaming_pc.py`, `checks/try_voice.py`, `checks/glow.py`, `checks/pack.py` (whole). Not run: the rest of the suite, and nothing against your newer tree.
- `files.texts()` names two spellings, "Tirdas" in a folk record and in line TMSayLinn...052. Both are texts I never touched.
- **Never tried with the real thing:** BodySlide, Wine (it crashes on this machine), XTTS, lip programs, his Mod Organizer. All of them only with pretend ones. PC-FINISH and REPORT say so.

## You must do
1. **The package is 102 MB. GitHub refuses files over 100 MB.** Shrink it before releasing. `tools/package.py` prints the warning.
2. **Rebuild `release/`.** Its setup script and data list are older than `installer/`. Step 1 of PC-FINISH already uses `--profile` of the new one.
3. `REPORT.md` starts from your draft. Your TODO marks are all still in it. I also changed "Do this first", sections 2, 3 and 5 where the draft no longer matched the tools (BodySlide, dyes, removal, who picks voices when).
4. `data/voices.json`: only the one mix changed. If you rebuild voice-lines.json on the merge, nothing of mine is lost.
5. `PC-FINISH.md` can't be free of names: it tells the session who wears what. They stand below the STOP page as before. REPORT.md has none.

## pcfinish.md, 24 points: all looked at
Done as you decided, plus:
- 2: the text now allows `fill` 0.40 to 0.55 (now 0.42), and `glow.py` tests every face at both ends. With the painted skin on, `fill` stays as it is: her face gets its blue only from there. The old advice (0.25 and 0.30) failed the check.
- 9: the list is written before the first dyed file. Tried by stopping at every step.
- 14, 15, 16, 21: a wrong mods folder, WSL, odd encodings and a full disk stop cleanly. `--scan` names open programs.
- 19: `--remove` takes voices, dyes and shapes too.
- 23 is point 2 above.
- `checks/gaming_pc.py` failed before I began (missing file, old numbers). It also reads PC-FINISH.md now: step numbers and names, every file, command and option in it.

## BodySlide: `tools/shapes.py plan|make|on|undo`
Works on a copy, tells it the game is an empty folder, builds one group, ten minutes at most, takes over only whole shapes nobody else has, into `Tallowmound - local shapes`. It never guesses between two projects or presets. After an install the setup script says `STILL TO DO` if dyes or shapes aren't switched on.

## fable-voices.md
- 1: two models side by side, each with its own Python and folder. If XTTS doesn't start, Kokoro says everything. Without Kokoro, whispers stay wordless and `make` finishes. Tested through the real `voice_engine.py` with pretend packages. His pick is stored as the voice itself (`picked`), so another engine doesn't change it.
- 3: three voice steps in "Voices" and REPORT row 17.
- 4: what each sound was made of now lies in the voices folder (`tallowmound-voices.json`), and `make` takes whole sounds back from there. Also found and fixed: with `--who`, other people's lines whose words had changed were laid out again with the old sound. They stay silent now.
- 7: `af_river` in place of `af_sky`. 8, 9: done.
- Table point 7: `try`, he picks, then `make`. The session doesn't wait for him, so **no voices exist until he answers.**
- 2, 5 and 6 are in `TM_Voice.psc`: yours.

## REVIEW-b.md
8, 11, 31, 40, 41, 59, J: done. 37: replaced by `shapes.py`, one sentence in the final message. 39: only the fisher's outfit is dyed as shipped; PC-FINISH says to dye whatever is still more than 10 away, REPORT says plainly that this is only partly what he asked.

## Headset steps
REPORT section 6 is now three tables, 26 rows (first / people / rooms). PC-FINISH step 15 says for each what a "no" means and which function to change, with a table of its own for the household (five tests). The two values: `tools/spec.py`, the line beginning `'AmbientColors'` (356), swap `dn` and `up`.

## Decided against
- Making all voices with the first candidate before he picks (your point 7).
- `--quiet` for BodySlide: only its newest version knows it.
- His Proton or Wine folder for anything.
- Repeating REPORT's list word for word in PC-FINISH.

## For your scripts, if you want
- `TM_Arms.Lay`: gems and keys like books, or the "Take one" button of fable-arms 4. The gem test exists because of it.
- `spec.py step()` and `fade()`: a number for every multiplier (fable-tone 4). Until then the darkness test asks whether gentle and strong keep their colors.
- fable-household says the player's question about the creature mod has no answer yet. I put nothing about it anywhere.
