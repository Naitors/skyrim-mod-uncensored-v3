# The PC side of the looks: faces, bodies, clothes, dye (30 December 2026)

Briefs: `reviews/briefs/faces-tool.md`, `reviews/merge-faces.md` (the review with seven findings) and `reviews/looks/after-the-merges.md`. Branch: `claude/unfinished-faces`, up to date with the looks branch at f12c1f5.
**The tools are finished and pass their tests. Every test ran on pretend files made here by code. No real preset, body, outfit mod or OBody has been seen, and nothing was looked at in a headset.**

## What was tried here, and what came out

All on the merged state, plugin and scripts built anew with the list for the dress in them.

| What | Result |
|---|---|
| `checks/try_faces.py`: faces, and the dress for the maid's third face | 192 tests, all pass, about 2 minutes |
| `checks/try_bodies.py`: both OBody versions | 93 tests, all pass, 50 seconds |
| `checks/gaming_pc.py`: names, colors, dye, frost, fit in three postures, shapes, the steps of PC-FINISH.md and every command in them | all 23 questions pass, 50 seconds |
| `checks/house.py ask`, with the real scripts: the dress on loan and "Face 2 of 5." are two of them | all 60 pass, and 24 whole lives in the house |
| `checks/run.py`: `pack_`, `looks_`, `annex_` | pass. In `pack_` a second install with our own profile selected is new |
| `checks/run.py`: `files_` | all but one. "4 scripts" says: `TM_Guard.psc:182 lets go of somebody who may be the player: Loosen(who)`. That line came with the looks branch and is the same there. `who` is herself in that function, so either the line says `Her.Body()` or the check learns it. I left both alone |
| `view_`, `play_`, `story_`, `nights_`, `solid_`, `walk_` | not run here. Nothing they look at was changed on this branch |

Broken off in the middle: `faces.py` in 14 places while making and at every step of `undo`, `bodies.py` in 14 places, `shapes.py` at both steps of its `undo`. Each time it went on, or was taken back whole.

## The review: each finding, and what was done

| Finding | Done |
|---|---|
| **1** The local plugin could push his list over the limit of 254 | `plugin_places` in the setup script counts what is on. `dye.py on`, `faces.py on` and `check` and the installer all use it. No place left: the plugin is written light if Skyrim VR ESL Support is on, otherwise one sentence and no change. The installer says when only one place is left |
| **2** A folder that Mod Organizer listed by itself counted as "switched off on purpose" | It is his choice only if our own list says that we had switched it on before. Otherwise `-` becomes `+`, after the backup, and `undo` takes it back. The same in `dye.py`, `shapes.py`, `bodies.py` and in what the installer says is still to do |
| **3** A black, gray or purple face picture passed as whole | The whole face is measured, skin times picture, against the grown women of the same race in his game, and against its own neck. Seven bad pictures are on the pretend shelf. The limits (lightness 15, hue 18, face against neck 15) are mine and were tried on pretend heads only: `see` on his PC may refuse a good one, never the other way round without a picture to look at |
| **4** `faces.py undo`, stopped in the middle, left the third face with a dress she can't wear | `data/wardrobe.json` first, our own list last, and `undo` is stopped at every place in the tests. The same order now in `shapes.py undo`. **And the better way:** the list `TM_MadeReach` is empty in our plugin and filled by the local one. `TM_Wardrobe.Pieces` asks it for every outfit marked `reached`, so without the local plugin she is in her own dress at once, with no new build. Tested with the real scripts: `a_dress_on_loan` in `checks/house.py` |
| **5** After a new choice, what was measured belonged to the faces from before | `make` forgets `made` for whoever's faces have changed, and `check` ends with `STILL TO DO` until it is measured again. The headset row says so too. For the borrowed faces the same: the file remembers on which faces an outfit was measured (`seen`) |
| **6** Nothing about saves, and a wrong sentence about bodies | Both sentences are in step 15 ("What stays in a save") and in `REPORT.md`, and `bodies.py undo` prints its own. The rows about Linn and Maud and about undoing are right now |
| **7** The document led him to the wrong face | The game says "Face 2 of 5." (`FaceCount` in `TM_Resident`, tested with 0 to 3 made ones). Step 15 has the table from his count to the number, `wardrobe.py who` prints it for each of them, and the rows say that the made ones come first |
| The backup was made after the first change | copied first, and a test opens the copy |
| The list of words missed joined ones | "babygirl", "14yo", "Age 15", "Lil Mia" and others are refused; "Lilith", "Age 25" and "Miggyluv 14" are not |
| One face under two names, two presets of one name | told by the contents of the head; "several are called that", with the long names |
| The tests didn't notice two things | a second color at the neck is on the shelf, and the copy of the lists is read |
| OBody's menu may hide our presets | `bodies.py see` says how the switch stands, and the row in step 15 names it |
| `check` was missing after the install | in step 13 |

## The points a to e

| Point | Done |
|---|---|
| **a** Fit standing, walking and sitting | `look.py fit` bends the installed skeleton by the clothes' own weights: standing; walking 30 forward and 20 back, both ways round; sitting 85 and 90. In all three: covered, skin through cloth, gaps, our own pieces, and what is on her head against her hair and clothes. `--write` sets `measured` only for what is whole in all three, for the faces it was measured on, and takes it back otherwise. Tests: five dresses, one that fails only walking, one only sitting. It says what it can't see: cloth physics, hands, chair, the game's own animations. **A decision of mine:** below the hip cloth counts as cover up to 45 units away, or a wide gown would count as bare |
| **b** Frost on the hem | `dye.py`: from the hem up about a hand and a half, uneven, matte, by the height of each spot on the mesh. Only with `"allowed": true`; step 11 says where to look on the mod's page. It refuses if the hem's piece of the picture is worn higher up as well |
| **c** Step 4 and what depends on it | rewritten: what to put in, original and build, which plugin wins, what to leave out, the word for BodySlide; then the names; then what to look at for each. Steps 3, 5, 7, 8, 11, 13, 15, 16 and 17 follow from it. Cloth physics in the profile `Tallowmound` only, with the frame rate before and after |
| **d** `_mods` | 24 mods, each with what to know. A test takes every chosen outfit all the way: found, chosen, measured, built in, and left out when half of it is missing |
| **e** The report of the PC session | `wardrobe.py who` prints who wears what and why not, and which face is which. Step 17 has the words for him, without names |
| The watch (point 11, added later) | "The watch" in step 13, one row in step 16, one in `REPORT.md` |

**Found on the way.** My count of plugin places had taken the name of an older function in the setup script, so it no longer looked for Mod Organizer by itself. Put right; `nothing_twice` in `checks/gaming_pc.py` now looks for that in 13 tools. `wardrobe.py who` called outfits "as planned" that nobody had measured. The color tool would have swapped pieces that are fixed by name (`"choose": false` now).

## For the merge

- **Shared:** the commit that begins with "SHARED:". `TM_Wardrobe` has two new properties (`Reached`, `Lent`), `TM_Resident` one function, `TM_Home` one line, `tools/house_spec.py` the list. `TM_MadeReach` is number 13002 here, given by the build on top of the looks branch's numbers.
- `installer/tallowmound_setup.py`, `tools/pc.py`, `checks/pack.py`, `checks/run.py` (group `faces_`), `PC-FINISH.md`, `REPORT.md`, `data/wardrobe.json`.
- `release/` was not touched: it needs a new package after the merge.

## What only his PC can show

- **Whether his presets are whole heads.** If they are settings only, `see` refuses all of them, and there are no made faces.
- How his .jslot files spell plugin and number. `Plugin.esp|hex` is expected.
- The real settings file and schema of OBody. 4.4.3 stops the game when the settings don't match, so the copy is checked against the schema on his PC first.
- Whether his body has sliders the tool can use, and whether the places it measures are found on it.
- How many plugin places are free. Up to five of the outfit mods take one each, and ours up to three.
- Everything about the outfit mods: names, numbers, whether they cover her. Three of the eight are called revealing. Whoever's doesn't cover her wears her own.
- Whether the maid's two dresses really lack her race, and whether they fit once it is added.
- What the authors allow. Only one page is known: it says no.
- How long it takes. `fit` looks at three postures for every face: on pretend bodies seconds, on real ones minutes.

## What only the headset can show

- **Whether each face reads as a clearly grown woman, Linn and Maud first.** One that doesn't is dropped. The tools catch the plain cases only, by name and by measure.
- Black or gray faces, a line at the neck, blinking, speech, hair through crowns and hoods.
- Whether the statue holds still, in a natural pose, and walks again.
- Whether a dress that only the local plugin makes wearable is really drawn, from neck to feet.
- Whether OBody gives them their bodies, and whether the one of stone is still.
- Cloth physics, and what it costs.
- Whether a face is lovely, and unlike the other seven.
