# Review: the optional voices (reviewer `voices`)

Read: TM_Voice, TM_VoiceFiles, every caller, the record side, tools/voice.py, voice_engine.py, voices.json, PC-FINISH section 10, installer, try_voice.py, world.py; SKSE's and Mantella's public source for the voice swap.
Nothing critical. No path that costs a save, and nothing that waits for ever: every wait is polled, counted down or capped.
"Certain" = follows from the code. "Only the game can show" = depends on the engine.

## Serious

### 1. Two seconds after he takes her hand in a moment, another line lands on top of her answer
`src/papyrus/TM_Touch.psc:241-245` and `:164-169`, `src/papyrus/TM_Resident.psc:832-850`, `:900`. **With and without voices.**
1. The moment asks for her hand (verb 1: 14 of the 32 moments). His hand is on hers for 2 s, `TickVerb` calls `TurnMoment()`.
2. He picks an answer in the box. She begins her reply, `Say(13/14/15)`, the line the whole moment is about.
3. `Want(None)` has set `Asked = False` and `Held = 0`; `Quiet` is still 0. In VR his hand is still where it was asked to be. `OnUpdate` goes on every 0.25 s into `Reach()`, and 8 steps later calls `Touched(True)`.
4. `Touched` looks only at its own 25 s limit, never at the moment that has just ended, and calls `Say(5, 0)` or `Say(4, n)`.
   - No voices: `Speaking()` is 0, so `akMouth.Say()` starts a second line on the mouth that is still holding up her reply. Her reply's subtitle is replaced, or the new line is lost.
   - Voices: she is not cut off, but the text of a line nobody says pops up in the corner over her most important sentence. The line she has for holding hands is used up unheard.

Certain up to the second `Say`; which of the two silent lines wins, only the game can show. The simulator never leaves a hand resting on hers.
**Fix:** in `TurnMoment()`, next to `Done = m + 1`: `TouchedAt = Utility.GetCurrentRealTime()`. And first thing in `Touched()`: `If Main.Voice.Speaking(Mouth) > 0.0` / `Return` (before `TouchedAt = now`), so any touch while she talks waits instead of popping up. The second part does nothing without voices.

### 2. The swap may not take for anybody, and then nobody ever speaks
`src/papyrus/TM_Voice.psc:75-81`. Every speaker's base (residents, servants, Hildrun, Hrodgir, the raid leaders) is a record of ours with a vanilla template and `TemplateFlags: Traits`, one of Azhkarra's three faces excepted. "Use Traits" is what hands down the voice type (Creation Kit wiki).
The script swaps the voice on `GetActorBase()`. The same wiki says to use `GetLeveledActorBase()` for actors that may be templated from a list. If the engine gives these actors a temporary base, `akBody.GetVoiceType() == Real` is false, `Aloud` returns False, and every line is silent for good, with a full voices folder and no message. That fallback is safe, but the feature would be dead and nobody would know why.
Only the game can show it; my own guess is that a plain, not levelled, template needs no temporary base and it works. The simulator can't tell: `m_getactorbase` and `m_getvoicetype` use the same object.
**Fix (cheap insurance):** if `can` is False, put `own` back and try once more with `akBody.GetLeveledActorBase()`. If that fails too, one `Debug.Trace`, so the bug report says so.

### 3. After an update of the mod, voices say the old words under the new subtitles until `make` is run again
`tools/house_spec.py:90`, `tools/spec.py:265`, `installer/tallowmound_setup.py:458`. A line is known by its place in her list (`TMSay<name><number>`), and chats and table talk come after her own lines. One line added to a resident moves every later one down: same topic, same number, same file name, other words. The old voices folder stays switched on after an install, and the game's table only knows numbers, so she says one sentence and the subtitle shows the next. The installer mentions it in one sentence of its report. If `make` can't run that day (Mod Organizer open, no model), it stays like that. Certain, but only after an update that changes the words.
**Fix:** in `voices_too()`, take `Scripts/TM_VoiceFiles.pex` out of that folder (it is marked as ours; `make` always writes it anew, and does not remake sound that still fits). Then every line is silent and right until `make` has run. Say so in the report line.

## Minor

### 4. A file missing on the disk: the words can't be read either
`TM_Voice.psc:54-65`. If the table lists a line and the .wav is gone (deleted by hand, a half-copied folder), the script sends her to a file that isn't there and never falls back to the silent one. A subtitle without a sound file flies past (known behaviour, the reason Fuz Ro D'oh exists), so the line is lost. The player asked for "the silent one when it doesn't" exist. Papyrus can't look for the file; `voice.py check` finds it, but only if somebody runs it. Certain that the script can't notice.
**Fix:** no script fix worth having. One sentence in PC-FINISH section 10 and REPORT.md: "If words flash past unread, run `voice.py make`, or switch voices off".

### 5. Her voice type can stay swapped until the game is restarted
`TM_Voice.psc:79-89`. SKSE's `SetVoiceType` writes straight into memory; it is not in the save and a load does not undo it (checked in SKSE's source). There are about six engine calls between the swap and the way back.
- He loads another save within that window without leaving the game: the base stays on `TM_VoxReal`. From then on `own == Real`, so `If own != Real` never puts it back.
- Mantella does the same trick on the same women (character sheets for them are in the package). If the two overlap, each can save the other's temporary voice as "own" and restore that. Mantella also reports her voice type to its program, which may then pick another voice for her.

Effect: her ordinary game voice is silent for that session, and Mantella may sound wrong. Our lines still work. Nothing vanilla is touched: every speaker has a base of her own, so no copy and no vanilla actor shares the change. Certain that it can happen, rare.
**Fix:** remember each base's own voice type the first time it is seen (two arrays: base, voice; ignore `Real`), and always put that one back, whatever was read just now.

### 6. A line can still be cut off by the clock
`TM_Folk.psc:506-508` with `:567-583`, `TM_Resident.psc:396-407`. The four who rest unseen are disabled on the spot when the hour turns and he isn't looking at them; others are moved. A chat in the hall is heard from up to 1000 units away without looking, so at 23:00 (and the other changes) somebody can stop in the middle of a word. `Wander()` (`:523`) can do it too. The raid bell does the same (`TM_Resident.psc:543`), but there it is his own doing.
Certain that a disabled speaker is cut; short window. `cut()` in `checks/try_voice.py` only finds a line that begins on top of another, never a speaker who is taken away.
**Fix:** `If hr != HourWas && !Sitting && Main.Voice.Speaking() == 0.0`, and the same on the `Nudge` line. Always true without voices. Add to `cut()`: a speaker disabled before `till[...]` is a failure.

### 7. If two scripts ask the same person to speak in the same instant, one line vanishes
`TM_Voice.psc:46-69`. Both pass the first `Speaking()` check (the script lets go of its lock at `IsDead()` and at the length lookup). The second then finds `long > 0` but `Speaking(akMouth) > 0`: it neither speaks, nor uses the silent file, nor writes the text when subtitles are on, and returns its own length as if it had spoken. Certain by reading; needs a press and a timer within a few frames.
**Fix:** when `long > 0.0` and `Speaking(akMouth) > 0.0` at the second check, do what the top does: notification and `Return Speaking(akMouth)`.

### 8. After a load, a box can open before the mod has woken up
`TM_PlayerAlias.psc:11` -> `Hush()` -> `Tell(True)` -> `Voiced()` -> `Afters[...].Show()`. If he saved in the seconds between his answer and her last word, the box opens as the very first thing in `OnPlayerLoadGame`; the self-check, `Night.Wake()` and `Rooms()` wait until he presses it. If the loading screen is still up, a box may not show at all and is lost. Voices only. The order is certain, the rest only the game can show.
**Fix:** clear the counters first as now, but call `Tell(True)` last in `OnPlayerLoadGame`.

### 9. A second press on a servant shows the next line's text over the first
`TM_Servant.psc:406-418`, `:394-404`. Residents queue a press (`After`), servants don't: with voices, pressing her again while she talks counts up `Told` and puts the next sentence in the corner, never spoken. Certain, harmless.
**Fix:** in `OnActivate`: `If Mouth && HH.Main.Voice.Speaking(Mouth) > 0.0` / `Return`.

## Only the game can show (one look each, first evening)
- **When the file is looked up.** `TM_Voice.psc:83-88` gives her own voice back in the very next call after `Say`. Mantella does the same, but with several calls in between. If the engine looks for the file later than that, every voiced line is silent and its subtitle flies past. PC-FINISH section 10 tells nobody to look for this. Add: "Greet one resident. Voice heard, subtitle stays: good. Subtitle flashes: switch voices off and report it." If it happens, give the voice back in the first `OnUpdate` instead.
- **Drowsy lines** (`TM_Resident.psc:698`, kind 16) are the only ones said by somebody asleep. If she won't speak in her sleep, add `akBody.GetSleepState() == 0` at `TM_Voice.psc:82`; the hidden mouth then says it with the same file.

## Checked and clean
- **No voices, or switched off:** `Speaking()`, `Utter()` and `After()` give 0 / False at once, and all callers then take their old path. Finding 1 is the only trouble there, and it isn't caused by the voices.
- **File names:** quest name 10 letters, topic exactly 15 for all 676, record number as 8 digits without load order, `_1`; all 676 silent files are in the build under the names in `voice-lines.json`. Folder = voice type's name. The plugin is a full one, so the 24-bit number is right. The .wav with a .lip beside it needs no .fuz.
- **Table:** 676 lines, longest drawer 492 of 1000 letters. The number can't match inside another one.
- **Load, wait, sleep, fast travel, walking out:** the counter is cleared on load, runs down in real time otherwise, and a press is dropped if he has gone more than 500 units away. "Still talking to me" clears itself after 30 s at worst.
- **Tool:** writes only its own folder and one line in the profile `Tallowmound` (after a copy); refuses a folder it didn't make; the table goes in last, so a stopped `make` leaves the old state; downloads nothing itself. Both model links in PC-FINISH answer. Spaces in paths and Windows encodings are handled. XTTS and the lip programs are untried, as the documents say.
- **Rules:** built-in model voices only, no way in for a recording, everybody described as an adult.
