merge after fixing 7 things

Reviewed: `wt-faces` at 5a750d5 against `wt-pc-last`. Nothing was changed in any worktree. "Tried" means that I ran it on the pretend PC of the project's own tests, in a copy in my scratch folder. "Read" means that it follows from the code or from the public source of the other program.

No way was found in which these tools touch his saves, the game's files or a mod folder of somebody else. The seven things are about his load order, about one dress, about what may pass as a whole face, and about sentences that aren't true.

## To fix before the merge

**1. The local plugin can push his list over the plugin limit.** `tools/faces.py:743`, `on` at `849-865`; `installer/tallowmound_setup.py:336-337`
- The plugin is always written as a full one (flags 0). `on` never counts. The installer stops when there is no place for our own plugin, but doesn't know that one more is coming.
- Tried: a list with 254 full plugins, ours included. `make`, `on` and `check` all ended with 0, `check` said "all whole and up to date", and the list then had 255 of 254.
- His list is a very large one, so it may well be close to full. Over the limit the game doesn't start or leaves plugins out, and a save made like that can be damaged. The facts file says it (`faces-bodies-howto.md:58`): "If his list is full, set the flag". `dye.py:233,320` does; `faces.py` doesn't.
- Fix: count in `on` and in `check`, the way the installer counts. If there is no place: write the plugin light when Skyrim VR ESL Support is on (the numbers start at 0x800, so the face files keep their names), otherwise refuse with one sentence. The installer should say so when it leaves only one place. The best spot for the count is `D.enter`, so that `dye.py on` has it too.

**2. A folder that Mod Organizer itself listed is taken for "somebody switched it off on purpose".** `tools/faces.py:863-864` and `882`, `tools/bodies.py:311` and `328`, `installer/tallowmound_setup.py:462` and `521`
- When Mod Organizer is opened, it adds every folder it doesn't know to the list, switched off (`-Name`; read in its source, `Profile::refreshModStatus`). `REPORT.md:93` says the same to the player. `reach.py make` in step 7 creates the folder long before the install, and step 6 even tells him to open BodySlide through Mod Organizer. The new profile is copied from that list.
- Tried, with that one line in the list: the installer prints no `STILL TO DO`. `on` says "Somebody did that on purpose, so it stays", puts the plugin into plugins.txt all the same, and ends with 0. `check` ends with 1 and names no way out. `data/wardrobe.json` still says `[0, 1, 2]`, so the maid's third face would put on a dress that the game doesn't draw on her. That breaks "everyone stays fully clothed".
- Fix: it is his choice only if our own list (`was['lists']`) says that we had switched it on before. Otherwise turn `-` into `+`, after the backup, and note it for `undo`. `to_switch_on` has to test for `+`, not only for the name. If it really was his choice, `check` must say what to do, and for the dress it must say "build again without it". The tests `switched_on` (`try_faces.py`) and `later` (`try_bodies.py`) now demand the old behaviour. `dye.py on` has the same flaw from before.

**3. A black, grey or purple face picture passes as whole.** `tools/faces.py:314-318`
- Only the ring at the neck is compared with the body, and the body's color is taken from that same picture. So a picture that is wrong all over agrees with itself.
- Tried: pictures that were all black, all grey (60), all white and all purple: `see` says `whole` each time. Black and purple were made as well, and `check` says "all whole and up to date" (light 0.41 instead of 0.63; hue 318). A picture that is black except for the neck is `whole` in `see` and is made; only `check` finds that one.
- Somebody looks at a picture before choosing, so there is a second net. But the rule is "no black or grey faces", and `see`, `make` and `check` are what the document trusts.
- Fix: in `whole`, measure skin times picture over the whole face, not only at the neck. Hold it against the grown women of the same race in his game, as is done for the eyes (`B.women`). Refuse when lightness or color is far off, or when face and neck are far apart. Add black, grey, purple and "only the neck is right" to the pretend shelf.

**4. `faces.py undo`, stopped in the middle, leaves the third face with a dress she can't wear.** `tools/faces.py:910-921`
- The order is: lines out of the lists, files deleted together with our own list, and only then `data/wardrobe.json`.
- Tried, stopped after the second: the next `undo` says "There is nothing of this tool's here", `check` says "No face has been made on this PC yet" with 0, and the file still says `[0, 1, 2]`. After the next build she stands there without that dress. The author's tests stop `make` in 14 places, but never `undo`.
- Fix: write `data/wardrobe.json` first and delete our list last. Stop `undo` at every place in the tests, as with `make`.
- Better still, make the dress depend on the plugin. Nothing in the game asks whether it is there: `TM_Wardrobe.psc:84` only looks at the number in `Fits`. If he only unticks the folder, she wears a dress that isn't drawn. The made faces already have the right pattern: a list of ours, empty in our plugin and filled by the local one (`TM_Made...`). One such list for the dress, asked in `Pieces`, and the third face falls back to her own dress by herself, with no new build.

**5. After a new choice, the list of what sits on the made faces belongs to the faces from before.** `tools/faces.py:794` (`make`), `895-897`; `PC-FINISH.md:497`
- Tried: two faces made and measured, the first one then dropped. The second moves to number 3, `make` leaves `"made": [0, 1]` as it was, and `check` says "all whole and up to date". The same with "none". An outfit measured on one face now counts for another, and skin may come through.
- The headset row tells the reader to do exactly this ("`pick 6 ...` with only the good ones, `make`") and says nothing of measuring again.
- Fix: `make` drops `made` for everybody whose faces have changed (then she wears her own, which is safe), and `check` says that the measuring is still to do. Add `check --fit --write`, build, install to that row.

**6. What happens to a save is nowhere said, and about the bodies the document says something wrong.** `PC-FINISH.md` step 15, last row of its table, and line 497; `tools/bodies.py:335`
- Faces: the scripts are sound. If the local plugin is gone, she goes back to a borrowed face where he doesn't see it, and the other way round. But when a save was made with the plugin and it is off later, the game asks at loading whether to go on without content that is no longer there. Nobody warns him. Neither PC-FINISH nor REPORT has a word about it.
- Bodies: "Everything is as it was before this step" is not true for anybody he has met. OBody leaves everybody alone who has a body already (read, `GenerateActorBody` in 4.4.3 and 5.2.0), and the body is kept in the save. So "If it isn't the face but the body: `bodies.py undo`" (line 497) changes nothing in his save. It is the row about Linn and Maud, the one that matters most.
- Fix: two sentences in step 15 and in REPORT. (a) "If a save was made with the new faces and they are taken out, the game says once that something is missing. It is these faces. Say yes: everybody has a borrowed face again." (b) "A body once given stays in the save. After `undo`, load a save from before he met her, or give her another body in OBody's own menu." Change the text `undo` prints as well.

**7. The document leads him to the wrong face.** `PC-FINISH.md:485`, `497`, `499`, `549`; `REPORT.md:162`
- It says that "Another face, please" goes round "the borrowed ones first". It is the other way round: `TM_Resident.psc:169-174` starts with number 3, the made one. So whoever has a made face wears it from the start, and "Another face, please", which the last message is to recommend, takes it away and shows a borrowed one. He would then judge the wrong face.
- REPORT asks "which one, counted from the first". With made faces the first is made face 1, then come the other made ones, then the borrowed 1, 2, 3. Nobody tells him or the reader, and the game shows no number. The wrong one could be thrown out, and the one that looks too young could stay.
- "Resident 2's third face" is the third no longer once she has a made one.
- Fix: say it as it is, with a small table from his count to the number. Safer: let the game say "face 2 of 5" when he asks for another one.

## Smaller, can follow later

- **The backup is made after the first change.** `tools/faces.py:860-861`, `tools/bodies.py:312`: when our own line has to move, it is taken out first and the list copied away afterwards. Tried: the file in the backup isn't the list as it was. With a backup folder that is refused it says "Nothing was changed", and our line is gone from the list all the same (tried). Only our own line is concerned. Copy first.
- **The word list misses joined words.** `tools/faces.py:137`: "babygirl", "Catgirl", "smallgirl", "14yo", "Age 15", "Lil Mia" pass (tried). Look for `girl` anywhere in a word, and for `lil`, `yo` and an age under 20.
- **One face under two names goes to two residents** (tried). Compare the contents of the .nif files too, not only names (`faces.py:472`).
- **Two presets of one file name in two folders:** the short name gets "there is no preset of that name" (`faces.py:464`), although there are two. Say "several are called that". The long name works.
- **The tests don't notice two things.** With the comparison of the colors at the neck taken out (`faces.py:318`), `looked_over` still passes: no pretend preset has a second skin color. And no test opens the copy of the lists that `on` makes.
- **OBody's menu may hide our presets.** They are on the list of those not given to strangers, and 4.4.3 shows those only if `blacklistedPresetsShowInOBodyMenu` is true (read). Then `PC-FINISH.md:486` leads nowhere: `bodies.py check` finds nothing wrong. Let `bodies.py see` say how that switch stands, and put it into that row.
- **`check` is missing after the install** (`PC-FINISH.md:360-365`). `on` ends with 0 even when it did nothing. Add `python tools/faces.py check; python tools/bodies.py check`.
- **For the merge:** the tools need `TM_Made...` and the actors 3 to 5, which are on the other branch only, and `pack.py` has to be run again afterwards.

## Checked and found right

1. **His PC.** `see`, plain `pick` and plain `check` only read. Everything that writes asks first whether the game or Mod Organizer is open, and only one tool of ours runs at a time. Written is: the two folders of our own, one line in each list of the profile `Tallowmound`, `data/wardrobe.json`, and the backup. Tried and fine: a path with spaces, quotes, brackets, `%` and umlauts; the mods folder being a link to another drive; our folder being a link (refused, nothing touched); a folder inside ours being a link (refused, nothing touched); a disk that is full in the middle of `make` (the old faces stay whole, `make` and `undo` both work afterwards); a second run; somebody else's file in our folder (stays). WSL is refused.
2. **Saves.** No made person is ever placed in the world. Those who stand there belong to our own plugin and have a borrowed face of their own beneath, so nothing vanishes with the local plugin. It goes right behind the last plugin it builds on, and no other line in his lists is moved.
3. **Bad presets, tried one by one.** Refused, each with the right reason: picture cut off, cut to its header, or empty; head empty or cut off; a man's head; brows, eyes, mouth, hair or hairline missing; parts of another race; a plugin that isn't there. Head and picture from two different mods are never mixed. Bodies: outline too narrow, thin bust, wrong body mod, broken slider file: nothing is made.
4. **The third face.** A copy of just the records of that dress, with one race more. The dress mod isn't touched and his own patch is kept. It is measured on her before it says yes, and when it can't be done there is one honest sentence and she keeps her own dress. Sound, once 2 and 4 are done.
5. **PC-FINISH.md.** The backup comes first. The order of steps 7, 13 and 15 works. The numbers of the residents are right (6 and 3 are the two he should see first), and those two lead both headset lists. Tools stop with a sentence that says what to do next, except where named above.
6. **The tests.** As they are: 142 for faces and dress, 85 for bodies, all pass. Broken on purpose, one at a time: missing pictures let through (caught), neck allowed to stand off (caught), `undo` not putting the dress right (caught), a body that isn't grown let through (caught), our bodies given to strangers (caught), two colors at the neck let through (not caught).
7. **OBody.** Reserving our bodies doesn't stop them from being given to our own people. The place for our file from version 5.0 on is right. A settings file that is broken stops the game, and the tool checks its copy for that before it writes it.

## Only his PC or the headset can answer

- How many plugin places are free in his list.
- Whether his presets come with finished heads and pictures, and how many of them are whole.
- Whether the game takes the face from the local plugin for people it already knows from a save, and whether a light plugin with faces works with Skyrim VR ESL Support.
- Whether each face looks clearly adult near by, and Linn's and Maud's before all others. The numbers for the eyes catch plain cases only.
- Blinking, speaking, the neck in motion, and hair under crown and veil.
- Whether the dress is really drawn on the third face, from neck to feet.
- Which OBody he has, whether his body has the sliders, and whether the one of stone keeps still.
