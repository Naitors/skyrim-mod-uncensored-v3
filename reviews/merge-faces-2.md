# Second review of the PC side (faces, bodies, reach, dyes, shapes, setup)

Spoilers. Read at c064d92 on wt-faces, by somebody who wrote none of it. Nothing in the project was changed except this file. No builds, renders or check groups were run. Short scripts ran the real tools on a pretend Mod Organizer in a scratch copy. One of them left copies of pretend lists in `~/Tallowmound-backup` on the cloud machine; that folder and the scratch copy are deleted again.

**Result: three findings matter (1, 2, 3), three are small (4, 5, 6).** Nothing found lets a tool touch his game files, his saves, other mods, MGO's folders or another profile. The seven findings of the first review are fixed in the code, with two gaps: finding 5 comes back through the save (1 below), and the way back of finding 4 has a hole once the dress is dyed (2 below).

## 1. The outfits are baked into his save, so a second round never arrives in it. Fix before the merge

**Where:** `src/papyrus/TM_Wardrobe.psc:8-26` (`Whose`, `Starts`, `Fits`, `Reached`, `Wish`, `From`, `Plugins`, `Numbers`, `Labels`: all `Auto`), filled by `tools/house_spec.py:114-127` and put on the quest of the household at `:152`. That quest starts with the game (`tools/spec.py:281`), so its values are in the very first save.

**What happens:** the project's own law says it: "Property values are baked ... numbers, references, and whole arrays ... Editing those in the plugin changes nothing for an old save" (`expansion-build.md:314`). `Afresh()` runs on every load (`TM_Home.psc:185`) but only clears `Missing`.

**How he gets there:** by following PC-FINISH.md.
- Step 4 (lines 160-167): his clothes mods are missing, so the run is finished without them. He installs, plays, saves, adds the mods and says "dress them". Everything is measured, built and installed. In his save **none of the outfits he chose exists**. `wardrobe.py who`, `look.py` and all checks say that they do.
- Step 15 (line 565): one new face, he looks at it in the game, then "make the rest", then build and install. In a save from between, `Fits` still has the old bits for faces 3 to 5. Either the made faces wear only their own clothes for good, or an outfit measured on the earlier made face counts for the new one. The second is finding 5 of the first review again.
- Step 16 (line 616): "nothing comes through" fails, so `wardrobe.py own NAME "why" --write`, rebuild, install. In that save **she still puts the withdrawn outfit on by herself**. Only "Another outfit, please" helps. This is the case that touches the rule that everybody stays fully clothed.

Nothing tells him to start over: the note at line 440 is about an older version, and a second build has the same version number, so the setup script says nothing either.

**How sure:** very. It is a well-known rule of the engine, and the project keeps `TM_CarvedG` as a constant global for this very reason. It can't be shown here: `load()` in `checks/world.py:677` only fires the load event and never puts old property values back, so no check can see it.

**Smallest fix:** let the build write the nine lists into a small generated script of global functions (code is not baked; `tools/ids.py` and `TM_VoiceFiles` already work that way), and copy them into the properties in `Afresh()`. There are 61 pieces today and an array holds 128. `Wearing` and what he asked for are kept by number, so after a change a number can mean another outfit of the same person. That is harmless, because `Whole()` is asked again. Add a check: arrays of build A in the "save", build B loaded, B's outfits have to be there and a withdrawn one has to be gone.

**The same, smaller:** `Stitches`, `Wash`, `Blue`, `Much` in `TM_Skin.psc:8-11` (step 9). Switched on in a later round, they don't arrive in an old save. Nothing breaks. Same fix, or one sentence in step 9.
`Most` in `TM_Household.psc:40` is fine: `AutoReadOnly` is code.

## 2. Once the maid's dress is dyed "for her", `faces.py undo` no longer takes it off her third face

**Where:** `tools/dye.py:324` copies the list of races from the record that wins, and that is the one `reach.py` made. `tools/faces.py:978-990` (`undo`) and `tools/wardrobe.py:247` then find that the dyed copy fits by itself. PC-FINISH.md, line 604.

**What happens:** the dyed piece in `Tallowmound - local dyes.esp` carries the extra race itself. `wardrobe.py fix` drops `reached`, so the script no longer asks for `TM_MadeReach`. The headset row says: "Bare skin, a hole, or nothing: `faces.py undo`. She is in her own dress on that face from the next start of the game." She is not. She keeps the faulty dress, and the next build keeps it too.

**How one gets there:** step 7 (`reach.py make`), then step 11. Both outfits of resident 2 are marked to be dyed, and the tool chooses `--for her` by itself if a plugin or rule hands the pieces to other people, as the original of her maid's dress does.

**How sure:** shown with the real tools. reach, fix, dye `--for her`, fix, both `on`, `faces.py undo`, fix: `faces` is still `[0, 1, 2]`, pieces from the local dyes. Only `dye.py undo` and another `fix` make it `[0, 1]`.

**Smallest fix:** let `faces.py undo` look for outfits whose `dyed_from` pieces are in its own `reach` list and say that `dye.py undo` is needed as well. Put the same into line 604. Or let `dye.py` leave out a race that only our local plugin added: then she wears her own dress there, and undo is true again.
**Not** this: listing the dyed copies in `TM_MadeReach`. The faces plugin would then need the dyes plugin as a master, and `dye.py undo` would leave the game unable to start.

## 3. The way out in step 12 is only right in the first run

**Where:** PC-FINISH.md, lines 411-416.

**What happens:** "Give him the package that passed in the cloud: `shapes.py undo; dye.py undo; faces.py undo`, then `git checkout -- data release`." Step 13 commits `data/` and `release/` as built on his PC. In a later run ("dress them", "make the rest") the checkout therefore brings back **that** package, with outfits that need the shapes just removed. The dyed ones fail safely: plugin gone, her own dress. An outfit whose shape is gone does not. The record exists, so she puts it on, and `Decent()` (`TM_Resident.psc:425`) only asks whether something is worn. That leaves a hole where her body should be. The setup script stays silent, because a missing folder is skipped (`to_switch_on`, line 529). The sentence for him, "in it everybody wears clothes from the game itself", is untrue then.

**How sure:** the text and each step are read, not played through. It needs a failed check in a later run, and an outfit that had to be built in BodySlide. The remark "only what was made in this run" softens it, but `undo` always takes out everything, also from earlier runs.

**Smallest fix:** two cases in the text. First run: as it stands. Later run: undo nothing, `git checkout -- data release`, don't install, and say that the version from last time stays in. If this run had picked other faces, the old pick goes back in first (`faces.py pick`, `make`), because the measurements that come back belong to those. If the cloud's package is really wanted, take `data` and `release` from its commit by number.

## 4. A dress of which only one piece was dyed: she never wears it on the third face, and every tool says she does

**Where:** `TM_Wardrobe.psc:96`, against the list written by `tools/faces.py`.
If a piece has nothing on it to dye, it stays as it is. The outfit is then half dyed copies, half originals, and `reached` stays `[2]`. `TM_MadeReach` holds only the originals, so `Lent.HasForm(dyed copy)` is false and she stays in her own dress. `faces.py check` says "the maid's third face can wear it", and `wardrobe.py who` says "as planned". There is no `MAID'S THIRD FACE:` line, though he asked to be told.

**How sure:** the data were made with the real tools (pieces `local dyes:802` and `Aprons:803`, list `Aprons:801, 803`); the script's side is read. It fails safely.
**Smallest fix:** let `check` compare the outfit's present pieces with the list and say so. The second way out under 2 would mend this as well.

## 5. "Somebody did that by hand" is sometimes wrong

**Where:** `installer/tallowmound_setup.py:473-476` (`by_hand`), `tools/dye.py:470-471` (`enter`).
It compares only path and name in our own list, and that list is written before his. Two ways, both tried with `faces.py`:
- `on` is cut off between our list and `modlist.txt`, where Mod Organizer has the folder unticked. The next `on` refuses: "it was on before. Somebody did that by hand".
- He deletes the profile in Mod Organizer, and the setup script makes a new one from his usual list, which has our folders unticked. `on` refuses in the same way, and the setup script no longer says `STILL TO DO: ... on`. With shapes that means clothes without their shapes, as in 3. For shapes this is read, not tried.

Unlikely, and nothing is damaged: ticking it in Mod Organizer mends it. **Smallest fix:** write a mark into our list after the last of his lists is written, and let `by_hand` count only with it. Empty `lists` when the setup script makes a fresh profile.

## 6. Small

- `tools/faces.py:888`: if only the dress was made and no face, `make` ends with 1 and says "No face was made. They keep the borrowed ones." Step 13 (line 432) runs it for exactly that case. The commands are joined with `;`, so nothing breaks, but it reads like a failure. It should say that the dress was made, and end with 0.
- `installer/tallowmound_setup.py:61`: `by_list` writes its shortened list straight into the file. A full disk at that moment leaves a broken list, and `undo` then can't read it. Use `.new` and replace, as everywhere else.
- `tools/dye.py:356` (`put`) has no `fsync`, unlike the setup script. After a power cut one of the lists could be empty. The copy in `~/Tallowmound-backup` is there.

## Looked at and found sound

**The first review's findings, in the code**
- 1, the limit of 254: counted in `enter`, `on`, `check`, `make` and the setup script.
- 2, a folder he switched off stays off: apart from 5 above.
- 3, sick or painted faces: lightness, hue, spots, face against neck, one single color.
- 4, order of `undo`: the data file first, our own list last, so a second undo finishes the rest. Apart from 2 above.
- 5, measurements are forgotten with new faces: right in the files, not in a save, see 1.
- 6, the sentences about what stays in a save: there, and printed by `bodies.py undo`.
- 7, "Face 2 of 5" and the table in step 15 agree for none to three made faces.
- The smaller ones (copy before the first change, two heads of one name, OBody's switch, check after the install) are done.

**His files**
- Outside the repository the tools write only to our own mod folders, the three lists of the profile `Tallowmound` (only if our mark is in it), `~/Tallowmound-backup`, the tools folder, a small lock and the pages for him. Links and folders that aren't ours are refused.
- The copy of the lists is written and read back before the first change. Open programs are looked for at the start and again before writing. The setup script leaves a margin of 500 MB.
- 400 made-up lists, 2152 steps of on and undo in random order, straight on the functions that write the lists: Windows and Unix line ends, with and without a mark at the start and a last line end, names in two encodings, paths with spaces, quotes and umlauts. No line of his changed or moved, and none of ours was in twice. If Mod Organizer had listed one of our folders by itself, that unticked line stays after an undo. That is harmless.
- `look.py`, `wardrobe.py` and `pc.py` write only into the repository.
- `--remove` takes only marked folders and refuses while the profile is selected.

**A save, with the local plugin there, gone, and there again**
- Nobody can become nobody: the aliases are only ever filled with placed people of our own plugin.
- No black face from a missing plugin: the spare people have a borrowed face in our own plugin.
- `TM_MadeReach` and the lists of made faces are never changed by a script, so they follow the plugins and not the save. Empty means her own dress.
- An outfit whose plugin is gone, or whose number now belongs to something else, is refused by name, and she wears her own.

## Only his PC or headset can show

Whether light plugins with faces work in VR, how a real BodySlide and OBody behave, and what the save does with 1. After the fix, try that last one on purpose: save, change one outfit, build, install, load.
