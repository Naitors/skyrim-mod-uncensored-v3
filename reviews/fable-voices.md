# Review: the optional voices (reviewer `fable-voices`, model Fable)

Code read: `/home/user/skyrim-mod/.claude/worktrees/review2` (commit 503ac9a) and its `build/`.
Read in full: `src/papyrus/TM_Voice.psc`, `TM_VoiceFiles.psc`, `tools/voice.py`, `tools/voice_engine.py`, every caller of `Main.Voice`, `data/voices.json`, `PC-FINISH.md` section 10, the voice lines of `REPORT.md`, the voice part of `installer/tallowmound_setup.py`.
Read in part: `checks/try_voice.py` (what it covers, not every assertion), `data/voice-lines.json` and `data/voice-notes.json` (by script: counts, fields, agreement with the build).
Nothing was run except short read-only snippets. One fact was looked up (FaceFXWrapper's arguments, on its own project page).
"Certain" = follows from the code. "Only the game can show" = depends on the engine.

**Verdict: keep after these fixes.** Nothing found that costs a save, an item or strands the player. Every failure I found ends in "silent, readable" or "the tool stops", except finding 2.

Already fixed since the earlier report `voices.md` (checked, not repeated): its 1, 2, 5 (in part, see my 2), 6, 7, 8, 9.
Still open from `voices.md`: its 3 (after an update of the mod, old voices say old words under new subtitles until `make` runs again). `installer/tallowmound_setup.py:458-459` still only prints a sentence. Its fix stands: remove the voices folder's `Scripts/TM_VoiceFiles.pex` on install.

## The player's eight points

| # | Asked | Done as asked? |
|---|---|---|
| 1 | Every spoken line exported with id, speaker, text, delivery note | **Yes.** 676 lines, 18 speakers (8 residents, 5 older characters, 5 servants). Every line has mood, pace, volume. Texts and numbers agree with the built plugin (0 mismatches). |
| 2 | A voice description each, no two alike, built-in voices only | **Yes**, with one caution (finding 7). No two candidates share mix, pitch and speed. No way in for a recording. |
| 3 | `tools/voice.py`: one file per line, Kokoro by default, a more expressive one if there, right format and name, redo one speaker or line, skip unchanged | **Partly.** The Kokoro path is as asked. The "more expressive one" path cannot finish (finding 1). Redoing one speaker or line can delete everybody else's voices in one case (finding 4). |
| 4 | Real file when it exists, silent when not, subtitles stay, timing by real length, on/off setting | **Yes in the code.** A file that is listed but missing on disk cannot be noticed by the script (known, `voices.md` 4). Whether the real file is found at all is unproven (finding 3). |
| 5 | Mouths: simplest reliable way, or still and say so | **Yes.** She says the line herself; lip files only from a program already on the PC. `REPORT.md:62` says it is untested. The FaceFXWrapper call is the documented six-argument form with a 16 kHz file. |
| 6 | Whispers and far-off voices, very quiet, never near | **Yes.** Only beyond 1450 units and in another room, never near the bed, peak about -23 dB, only on the two eerier settings in the dark. |
| 7 | PC-FINISH: check MGO's tools, three candidates by ordinary greeting, let me pick, then generate everything, report the count | **Mostly.** The order differs: `PC-FINISH.md:227-234` makes everything with the first voice before the player has picked, then remakes those he changes. Nothing is lost by it. No headset step (finding 3). |
| 8 | Tests: with and without files, missing or broken file, changed line, no line cut off | **Yes** on the tool side and in the simulator. Not covered: the XTTS path (the pretend model is always Kokoro), and anything about the real engine. |

## Serious

### 1. With the more expressive model on the PC, neither `try` nor `make` can finish
`tools/voice.py:182` with `:136`, `:321`, `:412`; `tools/voice_engine.py:25-38`.
1. `engine()` picks XTTS and returns its Python and its model folder.
2. Each speaker has one or two XTTS voices; the rest of the three candidates are Kokoro's (`settings()`, `:134-136`). The whispers are always Kokoro (`:321`).
3. For a Kokoro job, `Speaker.start('kokoro')` starts `voice_engine.py kokoro` with the XTTS Python and the XTTS folder. There is no Kokoro model in that folder, the import of `kokoro` fails, and `start` raises `Stop`.
4. `try`: stops at the first speaker's third candidate. `listen.html` is written after the loop, so there is no page.
5. `make`: all lines are made, then `whisper()` raises at `:412`, before `lay()` at `:414`. Nothing reaches the game folder. The message is "The speech model does not start".

Certain by reading. Harm: none to the game; the player's "a more expressive one if the PC has it" does not work. `PC-FINISH.md:219-220` says the path was never tried and gives `--engine kokoro` as the way out, so the fallback works.
**Smallest fix:** in `Speaker.start`, for a job whose engine differs from the one found, look up that engine's own Python and folder (`engine()` with `a.engine='kokoro'`). In `whisper()`, catch `Stop` and return `None`, so whispers stay wordless instead of stopping `make`.
Related, same path: `chosen` is a position in a list that depends on the engine found (`:134-136`). A pick made while listening with one engine means another voice after `--engine kokoro`. Store the pick as the voice itself, or say in PC-FINISH to run `try` again after changing engine.

### 2. A wrong "her own voice" is written into the save for good
`src/papyrus/TM_Voice.psc:122-142`, `:245-250`.
`Owns()` writes down each speaker's voice type the first time it sees her, in `Bases`/`Theirs`. These are script variables, so they are in the save, and nothing ever clears them.
- **Mantella.** `voices.md` 5 says Mantella swaps the voice type on the same people while it talks to them. If the player speaks to a resident through Mantella before her first voiced line in that save, `:131` reads Mantella's temporary voice and `:139` stores it as hers. From then on `:103` sets her to Mantella's voice after every line, in every later session. Her ordinary voice is gone in that save, and Mantella may choose its voice for her from the wrong starting point.
- **None.** If the game answers `None` the first time (see finding 3, templates), `:138-139` stores `None`, and `Lend()` (`:110`) refuses her for ever in that save, even if a later version of the mod gives her a voice of her own.
- `Hush()` does not put a voice back after a load in the same session (`voices.md` 5, first case): she keeps `TM_VoxReal` until her next voiced line.

That the table is saved and never cleared is certain. The Mantella case is likely if the player uses Mantella on a resident early; the None case only the game can show.
**Smallest fix:** in `Hush()` (runs on every load): for each filled slot with a voice, `Bases[i].SetVoiceType(Theirs[i])`, then empty both arrays. In `Owns()`, store only when `own` is not `None`. A fresh game start reads the plugin's own values again, so a wrong entry lasts one session at most.

### 3. Nothing in the headset list tests voices, and the way they fail loses lines
`PC-FINISH.md` section 10 and `REPORT.md` section 6 have no voice step. Three things only the game can show, and each fails as "subtitle flashes past, nothing heard", which loses the line:
- **Whether the swap takes at all.** All speakers' records have no voice of their own (`Voice: None`, template with `Traits`, 81 of 82 NPC records in `build/spec.json`). If the game does not copy the template's voice into the record, `Lend()` fails for everybody: safe, silent, one line in the Papyrus log. The whole feature would do nothing.
- **Whether the file is looked up before the voice is given back** (`TM_Voice.psc:98-103`). If the game looks later, it finds no file for her ordinary voice.
- **A speaker who is not to be seen** (`TM_Voice.psc:99-100`): the hidden mouth speaks "as" a disabled person. If the game refuses that, exactly the lines from the ice and from other rooms are lost. `TM_Resident.psc:635-640`.

**Smallest fix:** three lines in PC-FINISH section 10 and REPORT section 6: "Greet one resident. Voice heard and the words stay up: good. Words flash and are gone: switch voices off ('Magic, haunting, voices') and report it. Do the same once with somebody who speaks without being seen." And in `Switch()` nothing changes; the off switch is the complete remedy.

## Minor

### 4. Redoing one speaker or one line after `build/` was deleted takes away everybody else's voices
`tools/voice.py:23` (`KEEP = ROOT/build/pc/voices`), `:392-395`, `:281-283`, `:294-295`.
1. Somebody deletes `build/` (a common cure for a bad build) and runs `./build.sh`. The store of made sound and `laid.json` are gone.
2. `voice.py make --who 7` (or `--line ID`). For everybody else the store file is missing, so `lay()` skips them (`:283`), and `:294-295` deletes their files from the game folder. The table lists only speaker 7.
Result: everybody else is silent and readable until a full `make` has made all 676 again. Certain by reading; no save harm.
**Smallest fix:** in `lay()`, when the store file is missing but the file already in the game folder is whole (`wav()` and `wrong()` pass), keep it and list it with its own length. Or keep the store outside `build/` by default.

### 5. A press in the instant she ends is held for up to 30 seconds
`src/papyrus/TM_Voice.psc:178-188`. `After()` reads `akHer.Mouth` and `akHer.Who` (calls to another script, so the lock is let go). If the last `OnUpdate` runs in that gap, `Tell()` finds nobody waiting, then `After()` writes her down and returns True. Nobody calls `Tell()` again until somebody's next voiced line ends, or a load. `TM_Resident.psc:697`: she does not answer presses for up to 30 s. `:974`: the box after a moment comes late, with the next voiced line anybody finishes.
Certain by reading; needs a press within a frame or two of her last word. Voices only.
**Smallest fix:** at the end of `After()`: if `Speaking(akHer.Mouth) == 0.0`, clear the entry and return False.

### 6. Without voice files, each line asks one question more before it is said
`src/papyrus/TM_Voice.psc:58-59`. `akBody.IsDead()` is asked before `Seconds()` finds that there are no voices. Same words, same mouth, same file; possibly a frame later than before. The player's "exactly as now" is met in everything that can be seen or heard, as far as I can read.
**Smallest fix:** `If On && TM_VoiceFiles.Lines() > 0 && akBody && !akBody.IsDead()`.

### 7. One candidate voice is built on a model voice with a disputed likeness
`data/voices.json:637`: `af_sky:40+af_aoede:60`, a second or third candidate for one resident. From my own memory, not checked: Kokoro's `af_sky` is named after a commercial voice that was publicly said to resemble a real actress. It is a model's built-in voice, so the letter of the rule is kept; the spirit ("never any real person") is safer without it.
**Smallest fix:** replace `af_sky` in that one mix with another of the model's voices. The XTTS names in the file are that model's own studio speakers, as far as I remember its list.
Nothing else found: no recording can be passed in (`voice.py:438`, `voice_engine.py:13`), Piper, xVASynth and XTTS servers with voice folders are refused, all ages 33 to 81.

### 8. PC-FINISH installs Kokoro to a fixed folder, the tool looks in `$TM_TOOLS`
`PC-FINISH.md:214` writes to `~/.local/share/tallowmound-tools/voices`; `tools/voice.py:149`, `:168` look in `$TM_TOOLS/voices`. The same place only if the tools were installed to the default folder. Otherwise `voice.py tools` says there is no model.
**Smallest fix:** `T=$TM_TOOLS/voices` in that line.

### 9. With the maker's own Kokoro package, the whole home folder is searched
`tools/voice.py:176` hands `HOME` as the model folder; `voice_engine.py:25` then walks all of it looking for `kokoro*.onnx`. Slow on a home folder with a game library in it, and it may pick up a stray model. Only on that branch (package `kokoro`, not `kokoro-onnx`).
**Smallest fix:** hand over the folder the `.pth` was found in.

## Checked and clean
- **Save safety when files are added, removed or remade:** `TM_VoiceFiles` has no variables and only global functions; the remade one has the same shape, only three constants and sixteen strings differ. `Hush()` on every load clears who is speaking. Removing the folder returns the package's own empty table. Apart from finding 2, nothing voice-related in the save depends on the files.
- **Nobody stuck:** every gate on `Speaking()` runs down by `OnUpdate`, which re-registers before it tells anybody; a lost update heals on the next load. The slowest case is a loading screen in the middle of a line: everybody waits out the rest of that line's length.
- **Two at once / cut off:** same mouth is guarded twice (`:51`, `:60`), and `Keep()` comes before the swap. Hour changes, nudges, chats, the haunting, the old man and the walk all wait for `Speaking() == 0`.
- **Format and names:** mono, 16 bit, 44100 Hz, same as the package's 676 silent files; folder `tm_voxreal` under `tallowmound.esp`; names agree with the build. No conditions on any line, so the speaker herself may say it.
- **The table:** numbers and drawers agree between `voice.py:248` and `TM_Voice.psc:149-156`; a number cannot match inside another.
- **The player as speaker by mistake:** every caller passes the speaker or a marker, never the player.
- **Lip program arguments:** the six-argument form with a 16 kHz mono file is the documented one.
- **Adult content:** none in this feature.

## Not looked at
- Whether residents, who carry a game voice through their template, say the game's own greetings or battle cries in a game actor's voice. That is outside the voice feature but touches the player's rule; worth one look by whoever owns the people.
- `checks/try_voice.py` line by line; `checks/world.py`'s model of `Say`.
- The 666 hand-written notes for tone and spoilers; `tools/audio.py`.
- Mantella's source (I relied on `voices.md` for what it does to voice types).
