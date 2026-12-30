# PROGRESS (SPOILERS: if this mod was made for you, close this file)

For whoever continues this build: read `sealed-build.md` first, then this file.
User-facing messages, commit subjects, `README.md` and `REPORT.md` stay spoiler-free, because the user is the player.
Status words: "passes automatic checks", "not yet played". Never more than that.

# START HERE: version 3.1 is finished, checked and packaged (2026-12-30). Nothing is half done. What comes next happens on the gaming PC: `PC-FINISH.md`

**The player's newest message, word for word (for the run at 12:33 am his time, 21:33 UTC, which is going on now):**

> Don't start work on this now. Add it to PROGRESS.md for the 12:33 run.
>
> 1. Usage: no more Fable agents. Use Opus for reviews, and only for larger changes or anything that could harm a save. At most three agents at once.
> 2. Sentinel: give her salute back, when she greets me and when she reports. "No body movement" meant no bouncing. Otherwise she stays still.
> 3. Eira: her hair stays black, with fine gold thread wound through the knot so she stands out across a room.
> 4. Maid: one of her three faces can't wear either new dress. Find out whether that can be solved on my PC. If not, tell me before I choose a face.
> 5. Have the pieces the side-by-side reviewer didn't get to looked at.
> 6. The water lady and the witch must read as clearly adult. Put their faces first on the headset list.
> 7. Keep the merge order you wrote down. Push previews/new-rooms.jpg and previews/paintings.jpg when they exist.
>
> Spoiler-free replies.

**What that means, point by point:**

- [x] U1 (kept from the start of the run) This replaces every older line in this file about Fable agents, about how many agents run, and about "each new feature and each larger fix gets one Fable reviewer". A fresh reviewer is an Opus agent (`model: opus`), only for larger changes and for whatever could harm a save. Three agents at once at the most, two heavy jobs at once as before.
- [x] U2 (done on `claude/unfinished-looks`: `TM_Guard.Salute()`, `Greet()`, the test `salute`; comes over with that merge) Steinvor, on `claude/unfinished-looks`: `IdleSalute` was taken out of `data/house.json` (`habit`) after the side-by-side review; both `stance` and `habit` are `IdleForceDefaultState` now. The salute comes back only as an answer: once when she greets him, once when she reports (after a raid, after drills). Never as a fidget, never while she stands watch as herself. Test for all three in `checks/try_guard.py`. Correct the row for finding 4 in `reviews/looks/side-by-side.md` and "How the eight look" (`eight.py`).
- [x] U3 (done on the same branch: the gold goes round and between the three locks of the knot, 11,968 triangles, checks/looks.py passes for her) Eira, same branch, `tools/look_eira.py`: gold thread (`fgold`) wound through the black knot, seen from the front as well as from behind. She has 10,646 triangles and the most draw calls allowed (6) already: it has to go into the gold part that is there. Then `checks/looks.py`, and a picture of the piece alone.
- [x] U4 (answer so far: that face is of the race DremoraRace, which the two dresses most likely don't list. His PC can most likely solve it, by naming the race in the small local plugin that is never uploaded; only his PC can confirm it. `tools/dresses` part and the step are being made on `claude/unfinished-faces`. **He was told in the chat at 23:45 UTC.**) Azhkarra's third face
- [x] U5 (done on `claude/unfinished-looks`: `reviews/looks/second-look.md`, 23 findings, all fixed, table at its end; a new check sees pieces built inside out) What the side-by-side reviewer hadn't got to.
- [x] U6 (done on `claude/unfinished-faces`, comes over with that merge) Linn's and Maud's faces come first in the headset list in PC-FINISH.md, with the question whether each reads as clearly adult, and a face that doesn't is dropped. Nothing about their sheets may go back toward younger.
- [x] U7 (both are pushed and were sent to him; the order was kept) The order of merging below stays. `previews/new-rooms.jpg` and `previews/paintings.jpg` are pushed as soon as they exist.

**His message before that, word for word (done, except that the work goes on after the reset):**

> The session limit is at 87% and resets at 12:30 am my time. Save first, then slow down.
>
> 1. Now: commit and push everything, finished or not. Finished work goes to claude/version-3, unfinished work to its own claude/unfinished-* branch. Tell every running subagent to do the same.
> 2. Start no new subagents. Let the running ones finish only if they are nearly done, otherwise have them push and stop.
> 3. Write in PROGRESS.md what is done, what is half done and the exact next step for each, so the work can continue from there. Push that too.
> 4. After that, do only small single jobs, and push after each one.
> 5. Don't start rebuilding release/ before the reset.

(12:30 am his time is 21:30 UTC.) What stands behind it is still his order of this afternoon, below, and after that "The final looks of all eight residents" further down.

## What is done, what is half done, and the exact next step

**Done and in `claude/version-3`:** the review fixes, the helps slate, indoors and score, and everything in the list below.

**Merged since, in this order:**

1. **Frame rate: merged** (b92dec8), checked, pushed. What was done and measured: `reviews/frame-2.md`. With it came a small change of the household: when the house is full, they take turns (`GivesWay` in `TM_Household`), because whoever got up first kept the place all evening.
2. **PC tools: merged** right after it; `checks/gaming_pc.py` and `checks/try_voice.py` pass.
3. ~~The rooms' light~~ **Merged** (version 3, 30 December, 00:45 UTC) after a fresh review (`reviews/merge-places.md`): its three findings and nearly all smaller ones fixed. The kitchen's table and oven have light, no room glares by day, and what can be read is now measured too. `previews/new-rooms.jpg` is made. *Known and left:* `7 tone` names three pictures (`maud`, `riverpearl`, `wgold`): they belong to the looks, lie in the picture folder that all worktrees share, and are on the looks' own list (`aged.FRESH`), so the lines go with that merge. A candle's light in the cellar burns at night before the first repairs, with no flame near it: a ruin that is haunted may.
4. **Paintings: merged** (30 December, 04:20 UTC), after the review `reviews/merge-paintings.md` and its fixes. All twelve hang, `previews/paintings.jpg` is there, they are in the tone check and the emptiness check. *Only the headset can judge:* `northmap`, `stag`, `frozensea` (and `castle` and `iceship` before stage 2) have no lamp of their own. The two that hung in the hall hang in other rooms now, because the hall has no draw calls left. The armory and the kitchen have no free wall for one.
5. **The looks of all eight: merged** (04:28 UTC). With them went the three pictures the tone check used to name.
6. **Faces and bodies made on his PC: merged** (04:49 UTC). Reviews: `reviews/merge-faces.md`, `reviews/merge-faces-2.md`.

*Found and fixed on the way:* the household test depended on luck (it set the clock back on its first day); servants could go minutes without their habit; one was called away on the way to supper; a hole in the ruin's roof was missing from the count of what can be seen, and three small heaps lay over a doorway; and a distance I had made larger kept the sentinel from stepping down in the morning when he stood on another floor (`TM_Folk.Behind`: 800 with a floor between, 920 on the same floor).
*Checks on the whole after all six:* every group that touches them passes (`pack` and `tools` were still running when this was written, the long `odds` comes with the full checks at the end); at most 0.91 million triangles and 446 draw calls in 260,284 views, everybody at home and a follower with him.

**Done since:** ideas 4, 9 and 6 (see B5); the plan's open items; a clean build in a fresh folder, every check on it, the numbers in REPORT.md, the order of the switches frozen, version 3.1 packaged and in `release/`.

**Half done or not begun:** nothing.

The ten `claude/unfinished-…` branches on GitHub are all contained in `claude/version-3` (checked one by one). They can be deleted; nobody was asked yet.

## His order of this afternoon, word for word

> The session has reset. Carry on from the "next three steps" in PROGRESS.md. There is no deadline: quality comes first, and if this takes until tomorrow, that's fine.
>
> 1. Start now, all at once: one reviewer for each of the six finished branches (review-fixes, pc-tools, slate, indoors, score, frame). They only read and report, with no builds. Use Fable for review-fixes and pc-tools, and your own model for the rest.
> 2. At the same time, one agent finishes the rooms' lighting on the places branch, and one finishes the twelve paintings. Each painting gets a fresh look and goes back until it's good enough to hang.
> 3. As each review comes back, fix everything it found and merge that branch. Merge one at a time, with the checks for what it touched, and push after each. You do the merging yourself.
> 4. Once the reviews are in, run three or four agents. No more than two heavy builds, checks or renders at once.
> 5. If a check keeps failing, find the real cause. Don't loosen the check, and don't leave the piece out without telling me.
> 6. When all of that is merged, build the next three ideas from SUGGESTIONS.md: "top me up" (4), "send things to market" (9) and "choose who you face tonight" (6). Same rules as the first three: own module, own on/off setting, own tests, a fresh reviewer before merging.
> 7. Then finish the plan's open items, run the full checks and rebuild release/.
>
> Push often and keep PROGRESS.md current, so nothing is lost if my session runs out. Full reports go in files, with two lines back to you. Save previews/new-rooms.jpg and previews/paintings.jpg when they're ready. Tell me when release/ is rebuilt. Spoiler-free replies.

**Order of merging:** review fixes, slate, indoors, score (all done), frame rate, PC tools (its `look.py cost` needs the frame-rate branch), places (it stands on top of the frame-rate branch, because the lights depend on the walls), paintings; then ideas 4, 9, 6; then D and E. Merge reviews are in `reviews/merge-<name>.md`.
(The helper scripts, briefs, drafts and painting sources of those two days were in `reviews/session`, `briefs`, `drafts` and `paint`. They are in the history up to the commit before version 3.1 was packaged. Paintings live in `tools/paintings/`.)

| Piece | Branch | State |
|---|---|---|
| Fixes for the review findings (scripts and tests) | `claude/unfinished-review-fixes` | **Merged.** Reviewed by a fresh Fable agent, everything it found is fixed (`reviews/merge-review-fixes.md`), all its checks pass: files, house, annex, voice, odds, nights, play, story, castle |
| Help 1, slate | `claude/unfinished-slate` | **Merged.** Reviewed, findings fixed; files, house, annex, light and paths pass with all three helps in |
| Help 2, candle indoors | `claude/unfinished-indoors` | **Merged**, the same |
| Help 3, drills that count | `claude/unfinished-score` | **Merged**, the same, and the raid nights measured with it. The tone check still says the board and the duty board beside it are a hair too dark (.044 and .049 of .05): the places branch puts a small warm lamp there. After that merge, add to `looks()` in `checks/try_score.py`: some light reaches the board at under .8 of its radius at stages 2 and 3 |
| PC tools and PC-FINISH.md | `claude/unfinished-pc-tools` | **Merged** |
| Frame-rate cuts | `claude/unfinished-frame` | **Merged** (`reviews/frame-2.md`) |
| Overlaps, dark spots, daylight in the rooms | merged | - |
| **Looks** (the final looks of all eight, faces from presets on his PC, fixed bodies) | `claude/unfinished-looks`, `claude/unfinished-faces` | See points 5 and 6 above. Section "The final looks of all eight residents" below has his words |
| Paintings | `reviews/paint/` here | **All twelve may hang** (`reviews/fable-paintings.md`, `reviews/fable-paintings-2.md`, two fresh Fable reviewers). Not side by side: frozensea and stormsea, castle and stag. Next: hanging, by `reviews/briefs/hanging.md`, when the walls and lights are merged |

**Merging the PC tools:** the branch began at 6da85f7, so take only its own files: installer, `tools/{dye,look,ownwine,pc,shapes,voice,voice_engine,wardrobe}.py`, PC-FINISH.md, REPORT.md, `checks/{gaming_pc,try_voice,pack,pretend}.py` (`try_voice.py` was changed on both sides: keep both), `data/voices.json`, `installer/readme-in-mod.txt`; delete `PCF-clothes.md`; `checks/glow.py`: its `FILL` line; `data/house.json`: its two notes ("skin", "blue").
**At every merge of a help:** keep the integration's `data/formids.json` and let the build give the new numbers (`plug.sh`). `checks/files.py` fails when a number is used twice.

**The size of the package.** With everything in (without the paintings) it came to 102 MB, and GitHub takes 100 at most. Done: sounds keep ten bits of each moment (`_lean` in `tools/audio.py`, 50 dB and more below the sound, -4.7 MB) and meshes are packed as what they are (`Lean` in `tools/package.py`, nothing lost, -2.3 MB). The frame-rate branch takes off about 3.7 MB. Tangents and bitangents are rounded in `_shape` (`tools/meshlib.py`) to steps of 4 of 255, bitangent X to 1/32 (done). The paintings may add about 7.

**The order of work:** (A) review fixes, worst first; (B) the three helps; (C) the paintings; (D) the plan's open items; (E) full checks, version 3.1, `release/`, push. Nothing is merged before its reviewer has passed it.
At most three agents at a time (Opus), at most two heavy builds, checks or renders at once.

**Where the pieces are.** `reviews/` holds the reviewers' full reports (spoilers). `REVIEW.md` points to them. Nothing in there is needed to build.

**The ledger of findings** (`reviews/ledger.md`, every finding of 29 reports looked up in the code). Of its 30 open ones, done on `claude/unfinished-review-fixes` after 17:40: the long night (two functions had one name and the game took the first; `checks/files.py` refuses that now), whoever spoke to him in the morning stays a minute, nobody leaves through a door within 920 of him, hung things are there before they are fetched, three lines and one word, the neck of one of the household, stricter tests (rooms, sitting and turning, three days watched, slow scripts at dusk). On `claude/unfinished-pc-tools`: the PC tools take turns (a lock the system holds). Left on purpose: the second or two before a wish takes him home (everybody is put in place in that time, so that nobody appears before his eyes); the test of dusk counted a new day's own dark as a second dusk, and no longer does.
Still open there: the boards' light, passages without a lamp, the fireside by day, reds and blues (all after the merge of places); the order of the switches frozen in a file with a check, right before the release; nine numbers in REPORT.md, and a check that no `[TODO` is left.

## A. Review fixes
Read and decided: every report in `reviews/`. In the code: the fixes for the armory, the home, the bolt, the dusk, the voices, the kitchen, the household, the haunting, the hall boards, the two newest residents.
- [x] A1 those fixes tried in the simulator (single questions, whole lives, every `try_*`) - [x] one Fable review of the whole batch, merged
- [x] A2 (branch) armory, second look (`reviews/fable-arms.md`, `test-kitchen.md`): `Took` returns when akRef is given and isn't ours; `FromTray` counts before and after; `Lay` asks `PO3.GetRefCount` for weapons and armor too, a key or soul gem counts as one, the place is asked again just before writing; `LetGo` never activates; `Seek` skips what is switched off; the menu's timer. **Changed since:** what he has hung up is switched off when the bell rings and back when the house opens, so that nobody who gets in can take it. Nothing is moved or written down for that. The house is bolted meanwhile, so he never sees it
- [x] A3 (branch) tests: `reviews/drafts/tests/pasted_try_kitchen.py` and `_bath.py` over the old ones (the "waiting" line there: the meal now comes after 45 s); `nobody_comes_or_goes` stricter (any distance, under 75 degrees, heads and small things too); a speaker switched off while speaking; a statue after the first bell; one blow, one point
- [x] A4 (branch) words (`reviews/words.md`, `REVIEW-b.md`; the list is under "Words to change" below), then their keys in `data/voice-notes.json` and the export again
- [x] A5 places: overlaps, dark spots, daylight in the rooms (reviewed, fixed, merged)
- [x] A6 PC tools and PC-FINISH.md: merged
- [x] A7 frame rate (`reviews/frame.md`, `frame-2.md`, `merge-frame.md`, `merge-frame-2.md`): reviewed twice, fixed, merged
- [x] A8 nights measured again with the two newest residents: 250 nights of each of the three later crews, the same nights with and without both of them asked. Won 67/67, 60/66 and 52/49 percent, 78/78, 66/66 and 74/76 seconds long. So raids are as long and as hard with their help as without (all inside the targets; the checks pass)
- [x] A9 `REVIEW.md` with the full list
## B. Three helps (branches in the table)
- [x] B1 slate - [x] B2 indoors - [x] B3 score: each reviewed by a fresh agent, merged, checked, pushed - [x] B4 a headset test for each (they come in with the PC tools branch), marked as built in SUGGESTIONS.md
- [x] B5 the next three, ideas 4 (top me up), 9 (market) and 6 (choose): each built by one agent, read by a fresh Opus reviewer, repaired, merged, checked and pushed (30 December, 06:55 UTC). Reports: `reviews/help-topup.md`, `-market.md`, `-choose.md` and `reviews/merge-…`. In PC-FINISH.md, REPORT.md (headset tests 30 to 32), REPORT-SPOILERS.md, expansion-build.md, README.md, SUGGESTIONS.md. Decided: a night he asks for pays 75, the least there is (or the easiest crew would pay best), and the box says that the house only counts those who come unasked; the market's day ends at five in the morning
## C. Paintings
- [x] C1 twelve painters finish - [x] C2 a reviewer looks at each, weak ones back once - [x] C3 sheets, frames, plates, hung - [x] C4 stage and haunting - [x] C5 preview, tone, emptiness, views
## D. The plan's open items
- [x] D1 `previews/new-rooms.jpg` - [x] D2 the lists T, H, V, K, M, B to I further down ticked against the tests - [x] D3 documents - [x] D4 PC-FINISH.md read once more from top to bottom (30 December, the last three helps included)
## E. The end
- [x] E1 every check - [x] E2 VERSION 3.1 - [x] E3 `release/`, under 99 MB - [x] E4 push, main checkout forward, worktrees gone, `reviews/` trimmed to the reports that REVIEW.md points to

### Words to change (spoilers)
(All in, 29 December 18:10; three were worded otherwise because the first idea repeated a line that was there.)
Quintilla, last forecast: "The bats came in all at once tonight, darling, and nobody was joking…"; her line 0: "Nine days. And he's still complaining about it. I do admire stamina in a man." Azhkarra's box: "The clause on bloodshed says nothing about putting things back where they belong."
Eira: "Not yet. I only like to know that it's there." Azhkarra: "Then it is understood." "Nobody did this before you" goes from three or four lines (EiraXXX024: "That's your coat done. I put in pockets. Two you'll find, and one you won't.").
"We don't speak of it" goes from LinnXXX004, Quintil009, GudrunX012. EiraXXX040 "No. It tickles. The others think I'm brave." GudrunX005 "It's the best news I've had since the gate." LinnXXX031 "It was snowing and I forgot ..." Steinvo009 "Held this hall until the roof came in. Then the garden."
GudrunX014 "I've told him he can just ask." Steinvor, waking him: "Morning, Relief. Nothing got in. You turned over four times. Didn't write it down." Eira, greeting as partner: "There you are. Stand still a moment. No, I'm not measuring. I'm only looking." The soap: "It is cool and smells of soap."
The guard's `after` line has to fit the stone on the chest by the bed; her `notices`: "One statue stands on the other side of the way in."; the lady's line about snow and whispers only promises what the script does. The household has opinions of both newcomers, three lines each at least.

## Where this was built
2026-12-27, in a cloud container, not on the gaming PC. No game files, no MO2, no saves and no headset here.
Remote Control was asked for reachable computers at the start and again at the end: none. Consequences:
- Backup, inventory, comparison with the real load order and install can only happen on the PC. `installer/tallowmound_setup.py`
  does all four, backup first. It was tested here on a pretend MO2 folder (`checks/pack.py`), never on the real one.
- Approach A for the cell (deep-copy a vanilla interior) is impossible without Skyrim.esm. Approach B is used, with
  **own generated meshes** instead of vanilla kit pieces: kit geometry can't be seen from here, so it couldn't be
  collision-checked, navmeshed or rendered honestly.

(Version 2 has its own part further down, and version 3, the castle, the last part. **Version 3 is on branch `claude/version-3`; `claude/version-2` is the finished fallback.**)

## Rebuild (both versions)
    tools/bootstrap.sh      # once: compiler, libraries, reference data (about a minute here)
    ./build.sh              # everything, about six minutes; ./build.sh check also runs the checks
    /opt/tmvenv/bin/python checks/run.py [full]     # all the checks; result in build/check-results.txt
    OMP_NUM_THREADS=1 /opt/tmvenv/bin/python tools/preview.py build/look     # eye-level pictures and a floor plan
Two builds in different folders come out byte for byte the same. `release/` holds the finished package (copied from `dist/`).
After a script or tuning edit: `./build.sh`. Record ids are pinned in `data/formids.json`; never renumber them once someone has played.

## Map of the project
| Where | What |
|---|---|
| `tools/layout.py` | where everything in the barrow is. One source for models, navmesh, records, simulator and checks |
| `tools/shell.py`, `props.py`, `textures.py`, `audio.py` | make the building, furnishings, textures and sounds |
| `tools/navmesh.py` | makes the navmesh and walks it |
| `tools/texts.py` | every word |
| `tools/spec.py` + `src/plugin/` | turn all that into `Tallowmound.esp` |
| `src/papyrus/` | 27 scripts then, 39 now. `TM_Night` directs raids, `TM_Main` keeps the story |
| `data/tuning.json` | every number worth arguing about |
| `checks/` | `papyrus.py` runs the real scripts, `world.py` is a pretend Skyrim, `bot.py` a pretend player |
| `installer/` | setup script and the readme that ships in the mod |

## Stages
| Stage | State | Would this make someone grin in VR? The honest answer |
|---|---|---|
| 0 Ground | done, except the parts that need the PC (backup, inventory: in the setup script) | No, and it isn't supposed to. |
| 1 Proof | done. Mesh writer returns every real SE test mesh byte for byte; plugin structure compared with Campfire and OStim | No. Relief, not a grin. |
| 2 The barrow | done, pictures looked at | The Nook, yes: slippers by the bed, a kettle, a chair with a shape. The rest is properly solemn, which is the point. I'd live in the Nook. |
| 3 The core toy | done, all 127 mixes with a candle burning checked, and the one without | Yes, if the timing lands: two archers stand up, look at each other, look at you, and wait. I can check the order and the seconds. I can't check the comedy. |
| 4 Night One | done, winnable three ways | Yes. Hearing people talk themselves into walking further in is the best thing in the first half hour. |
| 5 The workshop | done, 25 of 25 parts in sockets | A small one, for the weight and the thump. The skull on its plinth is the real one. |
| 6 Middle nights | done, bloodless third night proven | The old woman isn't a grin, she's better. Doing nothing and letting the priest be right is my favourite solution in the mod. |
| 7 The full house | done, he never wakes within 8 m, the walk can always be finished | The minute after the last candle dies should be the thing people retell. It leans on sound and scale, which only a headset can judge. |
| 8 Front door | done, courier, fallback, console, old and new characters | Yes: "There is a staff. They came with the building." |
| 9 Polish | done, every line read through again at the end | The complaints. The hat. |
| 10 Go wild | done, all nine extras plus my own | The assessor from the Pale, and the dice that stop when you look. |
| 11 Ship | done as far as possible from here: packaged, setup script tested on a pretend MO2, reports written. Install waits for the PC | No. But it leaves his saves alone. |

## Automatic checks, last full run
```
ok   1 plugin - 1203 records, header 1.70, no flags, masters Skyrim, Dawnguard, Dragonborn, round trip exact
ok   2 references - 4399 links lead to the right kind of thing, 1075 script objects match their declarations
ok   3 assets - 281 files used and present, nifly agrees on 150 meshes; 3 made but unused: tm_dust.nif, tm_flame_small.nif, tm_glow.dds
ok   4 scripts - 27 scripts compile strictly, 52 timers none under 0.25 s, 103 loops all counted, no waits, no forced saves, no camera tricks
ok   5 limits - 43 own sounds mono; loudest lord_step2 -9 dB over 164 ms; SndPour, SndGutter, WalkSound are the only ones on the player and he starts them; at most 6 raiders; no flicker, no shadow lights; races DraugrRace, GoatDomesticsRace, NordRace, SkeletonRace; 2 callers and nobody else
ok   6 navigation - 113 markers on the mesh, 116 walks walked; tightest: raider 22.0 (tm_c_00), Hakkeld 20.2 (pillar@208,2848)
ok   7 placement - 218 things looked under, wicks 126 to 141 cm; 446 named things where the plan says
ok   8 rules - 2600 nights, none stuck; an average player wins first time: night 1 84%, night 2 66%, night 3 51%, night 4 41%
ok   9 odd corners - 28 single questions, among them the bloodless ways through
ok   9 interruptions - 160 whole stories, 237 hours, with loads, leavings, deaths and double bell pulls in them, all three endings, with and without followers
ok   10 conflicts - own names, own folders, no base-game record changed; the comparison with the real load order is in the setup script and has to run on the gaming PC
ok   11 texts - 654 texts, 9842 words, 80 books and letters; fullest page TM_Ledger0 at 75% of what fits
ok   12 clean removal - 311 files, 29 MB, all under our own names; pretend Mod Organizer: installs into a new profile only, twice without harm, waits for open programs, spots clashes, and removing it leaves every other file byte for byte as it was
13 of 13 passed in 101 s. These are automatic checks. Nobody has played it yet.
```
What they can't tell: whether the game itself agrees. The rules simulator runs the real script source against a model of Skyrim
that I wrote, so it finds dead ends and races, not engine surprises. Win rates come from a scripted player, not a person.

## Decisions
1. Build tools: .NET SDK 10 (Ubuntu archive), Mutagen 0.54.4, Caprica v0.3.0 compiled natively with `tools/caprica-linux.patch`
   and `tools/caprica-shim`, Blender 5.3.1 as a Python module. Reason: all official, all run without a login.
2. Vanilla things are referenced only by FormKey, never by guessed file path, so check 3 stays honest.
3. Own building instead of the Nordic kit (see above). Side benefit: exact collision, own ambient occlusion baked into the
   vertices, few draw calls, one consistent look.
4. Masters are Skyrim, Dawnguard, Dragonborn. Update and HearthFires turned out not to be needed.
5. A back passage behind the wall, from the Nook to the Lord's Chamber with a door into the gallery. Raiders can't use it.
   Reason: it makes the Warden faster and quieter than guests, and gives candle nine somewhere to be.
6. Traps are fired by the director when a raider is in the right place, never by a trigger box. Reason: nothing can go off by accident.
7. All five traps stand hidden at all five sockets. Setting a part shows one.
8. Nerve tuned by simulation. Vero 12 instead of 14, her second-half mercenaries 9 instead of 10, Sigga's level 1.4 instead of 2.0,
   gutter at 17 percent health instead of 15. Reason: with the brief's numbers night four was clearly too harsh.
9. The visitor is Hildrun, not Hilde. Skyrim already has a Hilde.
10. NPCs are own records that borrow a vanilla face through a template (traits only). Reason: no FaceGen of our own to go wrong.
11. Everyone's gear is checked against a list when they appear, and anything else is taken off. Reason: SPID-style mods in MGO can
    hand things to anybody, and SPID has no opt-out a plugin can declare.
12. Professional Courtesy puts a short calm on ordinary draugr near the player and renews it. No factions. Nothing to clean up.
13. Spoken lines are subtitles over silent files of the right length. No synthetic voices: bad ones would hurt more than silence. (Changed later by the player: optional ones, made on his PC. See "Voices".)
14. Haptics use the game's own controller shake. If SkyrimVR ignores it, nothing breaks.
15. Hands are read from the skeleton's hand nodes, HIGGS adds dropping things into place, PLANCK is told to ignore bumps to the staff.
    VRIK needs no calls: it moves the same nodes.
16. OStim: noticed at runtime by plugin name. Nothing of ours starts while a scene runs. Staff, visitor, priest and Hrodgir are kept out.
    Vero or Vesna can come back after the story if she left alive, and only if she likes how the talk went is there one more button.
17. The setup script never touches ModOrganizer.ini. It makes the profile; the player picks it.
18. It refuses to remove a profile that is selected, and keeps a second copy of the package next to the backups.
19. Compiled scripts get a plain header (no paths, no clock). Reason: same source, same bytes, and nothing private in the package.

## Dead ends
- builds.dotnet.microsoft.com is blocked here; the SDK came from Ubuntu's archive.
- Caprica release binaries aren't downloadable from here; built from source.
- GCC can't build Caprica (Microsoft extensions). Clang can.
- Free placement of traps: dropped before it was built, as the brief says.

## Open problems, for the next session
- Nothing has been seen in the engine. First suspects, in order: navmesh pathing, furniture and idle timing for getting up and lying
  down, the hand-to-flame distance (`PinchReach` in TM_Hands), how dark the lighting mods make it, face tint on borrowed faces.
- `REPORT-SPOILERS.md` has the headset list with what each item is really testing and which number to change.
- A raider who gets nowhere is told again after 20 s, moved after 40 s if out of sight, and sent home after 90 s. If that shows up in play, look at the navmesh first.
- Not needed but made: `tm_dust.nif`, `tm_flame_small.nif`, `tm_glow.dds`. They stay out of the package.

## Reference material (all from official public repositories, pinned in `tools/bootstrap.sh`)
- Vanilla record names/ids/types: Mutagen.Bethesda.FormKeys (`tools/dump_formkeys.py` -> build/fk.json)
- Script declarations for compiling: ianpatt/skse64 `scripts/vanilla` + `scripts/modified`
- Mesh format: niftools/nifxml. Second opinion on meshes: ousnius/nifly
- Looked at, not used in the build: chesko256/Campfire and VersuchDrei/OStimNG (plugin structure), BadDogSkyrim/PyNifly (real meshes
  to test the writer on), adamhynek/higgs and adamhynek/activeragdoll (PLANCK) for their script interfaces

# VERSION 2 (SPOILERS too)

For whoever continues: read `expansion-build.md` (it beats `sealed-build.md`), then this part, then the rest of this file.

**CLOUD MODE** (2026-12-28). `list_computer_folders` is empty: no gaming PC, no game files, no saves. Everything vanilla is by FormKey
only. How any vanilla thing looks or fits is a guess, and goes on the headset list. Nobody has played version 1 or this.

**Branch:** `claude/version-2`, from version 1's commit 20a7f55 (tagged `v1.0` here). The build order asks for a new branch.

## Changes to the rules, and to the checks that guard them
| Date | What | Why |
|---|---|---|
| 12-28 | The home stands in the far north, on the coast of the Pale. All texts moved: Dawnstar, the Pale, Windhelm. New subsection "Far north" in `expansion-build.md` section 5 | the player asked, mid-build |
| 12-28 | Check 11 fails if the old town's name is anywhere in the plugin, scripts or readmes | the same |
| 12-28 | How the six look: each her own outline, colour, hair, type of face, stance, signature and height. New table "How the six look" in section 7 of `expansion-build.md`. No witch faces, no vampire races (both come out old or gaunt). Maud's black robe became russet, Linn's and Maud's types of face moved so no two share one | the player asked, mid-build |
| 12-28 | **Faces are unchecked.** MGO can't be read from here. Three per resident, switchable in game | cloud mode |
| 12-28 | Bone axes are known: head, neck, chest and pelvis are square to the body (x right, y forward, z up), read from PyNifly's `skeleton_vanilla.nif` | so pieces can hang there |
| 12-28 | Before he installs: outfits from his own mods, one signature piece each, Linn blue. All of it in "How the six look". Changed checks: 3 allows a resident without a second layer, 7 light knows the blue wash and that it never moves, 7 placement measures how pieces lie on her, 11 skips plugin and item names, 14 asks about clothes with every outfit mod present and missing | the player asked |
| 12-28 | Fit is measured, never drawn: a picture shows clothing by itself, or a face above a collar. Check 16 proves no skin gets into one | the player asked |
| 12-28 | The plugin builder refuses to run if any of version 1's 1202 ids (`data/frozen.json`) changed or vanished | law 2 of the old save |

## Old saves
`checks/v1/` holds version 1's own scripts, spec, props and tuning, frozen. Check 13 runs them, freezes the state and wakes it under version 2.

## Map of version 2
| Where | What |
|---|---|
| `data/house.json` | the new nights, their crews and numbers, faces, levels |
| `tools/house_layout.py` | where everything in the wing stands, and which switch it hangs on (last word of each line) |
| `tools/house_texts.py` | every new word |
| `tools/house_people.py` | hair, horns, collars, plaits: the pieces they wear |
| `tools/house_props.py`, `house_rooms.py`, `house_textures.py` | furnishings, papers, cloth (the sounds are in `audio.py`) |
| `tools/house_spec.py` | the new records, quests and scripts' properties |
| `src/papyrus/TM_Home` `TM_Folk` `TM_Resident` | the house, its people together, each of them alone |
| `TM_Touch` `TM_Sort` `TM_Display` `TM_Places` `TM_Switch` `TM_HouseNights` `TM_HomePress` `TM_HomeRead` | fingers, basket, wall, bowls, what is on and off, the nights, pressing, reading |
| `data/wardrobe.json`, `TM_Wardrobe`, `TM_Skin` | whose clothes they may borrow; looking them up in the running game; paint on skin (off) |
| `tools/fine.py` | smooth, thin, curved shapes for what they wear |
| `tools/pc.py`, `wardrobe.py`, `look.py`, `stitches.py` | for the gaming PC only: read the installed game, match outfits by name, measure fit and skin, sew stitches onto the installed body. `PC-FINISH.md` says how |
| `checks/gaming_pc.py`, `pretend.py` | those tools on a made-up PC |
| `tools/bootstrap-nosudo.sh` | the build tools without root, for Arch and others |
| `checks/house.py` `nights.py` `oldsave.py` `voices.py` `glow.py` `solid.py` | lives lived there, new nights, old saves, who said that, light, things in things |
| `installer/optional/tallowmound.json` | the optional sheets for Mantella |

## Stages of version 2
| Stage | State | Would this make someone grin in VR? The honest answer |
|---|---|---|
| 0 Ground | done. Version 1 rebuilt from source in 46 s: all three release files byte for byte the same | No. But I sleep better. |
| 1 Proof | done. An old save wakes, finds the kettle knocking, meets one person in one piece | The knock in the kettle, yes. A noise in an object he has pressed for hours. |
| 2 The wing | done, renders looked at and redone where they were bare | Pulling the curtain back on a warm hall after hours of barrow is the best single second in version 2. I would sit in the window. |
| 3 The practical house | done: home by wish, back again, six bowls, ten chests, basket, benches, bed, wall, shelf | Not a grin, better: a player with nobody home would already keep his things here. The basket is quietly the most useful object in the mod. |
| 4 Eira, whole | done, read aloud from end to end | "Pity." Yes. And the shelf of little people, when he notices which one is new. |
| 5 The other five | done, in the order given | Azhkarra mopping like a campaign, yes. Linn is less a grin than a slow look over the shoulder, which is right for her. |
| 6 Hands | done, every press has a hand and every hand a press | Pinching a small candle and having somebody across the room complain about it: yes, if `PinchReach` is right. I can't know that here. |
| 7 The nights | done, six helps, three crews, three guests | The first trap winding itself again. The Bailiffs reading their writ to an empty corridor. |
| 8 The house answers back | done, 14 chips, 26 exchanges, old friends' new lines | The chips. Checking the heap becomes a habit. |
| 9 The Vigil and the supper | done, bloodless Vigil proven, twelve rules on the last paper | The twelfth rule isn't a grin. It is the reason to have built this. |
| 10 Extras | done: candles under his fingers, clause nine, the hat, mending that mends; mine: a stoat on a shelf, a notched plank after the supper; optional sheets for another tool | The hat again. The plank, for "Horns included. This is regulation." |
| 11 Ship | done. Packaged in `release/`, version 1 kept in `release/v1/`. A fresh clone rebuilt all three files byte for byte in 89 s, tools included. The setup script updates version 1, tested on a pretend Mod Organizer. Not installed: no PC could be reached, asked three times | No. But it leaves his saves alone, again. |

## The empty-room test, looked at in renders with nobody in them
Asked of each picture: who lives here, where does she sleep, what did she eat, what was she doing five minutes ago?

| Room | A stranger would say | Bed or watch | Chair | Six things | Food | What changes |
|---|---|---|---|---|---|---|
| Eira's | somebody who sews for people lying down. The best of the six: tapestry as a curtain, alcove, quilt, all of it reads at once | bed in the alcove | by the long table | the little people, buttons, thimbles, tools laid like cutlery, mirror face down, sampler | one hot cup, later two | what is on the table |
| Azhkarra's | a soldier who has been given a cupboard | the cot, never slept in; the watch at its foot | at the slit window in his room, later the good one | armour folded, rack by length, knives in a row, map, tongs, brass bell | coals in a dish | the map |
| Maud's | a candle maker who can't see: cords for accounts, nothing written | box bed behind the drying racks | stool at the skeps | mother's wreath, cords, skeps, wonky ones, dish of thumbs, still | bread, honey, comb | what is drying, the newest wonky one |
| Gudrun's | a smith, and most of her tools are only outlines now | pallet with a fleece | stool by the forge | five trap models, a sixth begun, outlines, pot hooks, quench trough, leather apron | a full mug, a loaf for the smell | the sum on the wall |
| Quintilla's | money, a long time ago. It was bare at first, so it got a velvet hanging and a portrait turned to the wall | the long box, with a pillow | chaise, dressing table | no mirror and a clean square, gowns, letters, good glasses, portrait, cauldron | the stock, ladle and goblet | cauldron, open bottle, top letter |
| Linn's | nobody. Then you see the towels | the well, lid half across | stone bench | boot, cog, hilt, coins, ring, bottle with a message | clams, fish, shells by size | newest found thing, puddles |

Weakest by picture alone: Azhkarra's, because a cupboard gives a camera nowhere to stand. In a headset it should be the funniest.
Two rooms could swap nothing without somebody noticing, except candles, and those are Maud's on purpose.

## The new nights, by simulation
A made-up average player with the same dice as version 1's. Win on the first try, 1200 nights:

| Night | Order wants | Measured |
|---|---|---|
| Collectors | about 70 % | 69 % |
| Bailiffs | about 65 % | 65 % |
| Vigil | about 50 % | 57 % |

- They were far too hard at first (45, 36 and 39). Fixed with nerve, gaps between arrivals, torches, and a level for bailiffs and vigilants of 0.65 and 0.83 of his.
- All three can be won without blood, 60 of 60. A careless player with every help wins 42 %.
- **Honest about the helps:** they fire when asked, once, and never unasked. For the made-up player all six together are worth only 3 to 9 points, because it runs
  into fights at the front within a minute. A person who waits behind a rewound trap should get more. Quintilla's rarely fires: it needs somebody alone and lagging.
- The four story nights are untouched: 300 of 300 played throw for throw as in version 1.

## Things decided while building version 2
1. The wing is one interior with the barrow, behind the plaster, switched as a whole by `TM_Switch`. Walls stay up during a night, everything else goes.
2. Tops his things lie on stay as well (chests' shelves, the display boards), or what he put there would drop when the bell goes. They count as walls.
3. Residents walk by packages and are moved only when he can't see it. If somebody is on her way for more than 25 s and out of sight, she is there.
4. Sight between him and them uses the floor plan, not the engine's line of sight alone. Reason: a hanging counts as open air.
5. A moment begins by asking her, goes on where she leads him, and is opened by pressing her there. No box ever opens by itself.
6. The bottle on the sill is always gone by morning. If nobody needed it, a line says so. Otherwise one bottle would pay for years.
7. A guest who was due and not received comes another time. Found by a test: a Dawn without a night used to use him up.
8. After a touch, a few seconds of quiet pass wherever he is. Found by a test: they used to pass only next to somebody.
9. Mending sets the most worn piece of cloth or light armour one step better, never past the third step. It never touches heavy armour. That is Gudrun's.
10. Azhkarra's true face is the game's own Dremora face. No made-up one, so nothing to go wrong in FaceGen.
11. Eira's seams on her skin, and Linn's blue one, are built and **switched off** (`data/house.json`, "skin"). They need RaceMenu's installed scripts compared first, which `tools/wardrobe.py racemenu` does on
    the PC. Never on a face: layers there are known to crash on a beheading.
12. **Mannequins cut** (second in section 14). The order allows them only as a copy of a real one's linkage, which needs game files. The wall and shelf do the job.
13. The Mantella sheets are in `Optional - Mantella/` inside the mod folder, where nothing reads them. Format taken from the tool's public source
    (`src/games/gameable.py`): a list of name, race, gender, species, bio, matched by name. No voice is named, so the tool picks as it always does.
14. Changed old checks: 2 and 15 know the switch; 5 knows six more adults; 6 has a second island; 7 has light and things-in-things; 8 compares nights throw for throw
    with version 1; 11 has a guesser that must fail to be fooled; 12 updates version 1 in a pretend Mod Organizer.
15. Everything he needs in the wing has some part between 75 and 150 cm (check 7), so it can be pointed at from a chair. The kindling was the one that didn't.
    Doors, seats and chests are pressed where they stand, as everywhere in the game.
17. **Clothes could be lost in 2.0.** `OwnThings` took off all clothing it had no list entry for, and two of the six wore outfits of the game's own, whose pieces nobody could list. Now each has an
    outfit record of ours naming every piece, the search never takes what a person's own record dresses them in, their own goes on before anything comes off, and every two seconds each is asked whether she
    has a dress on. Test: `nobody_loses_her_clothes` (all six, three faces, mods there and missing, the list whole and empty, 504 steps). It fails if either old mistake is put back.
18. Outfits are looked up by script while the game runs, not by SkyPatcher. Reasons in "How the six look".
19. An item is refused unless its name matches, because the numbers came from a web page.
16. The stand-in engine was wrong twice and was put right: "default only" activation sends no event, and each hand bone has its own place.

## Checks, last full run (2026-12-28, version 2.1 as packaged): 19 groups, 19 pass, 330 s
| Check | Result | What it found |
|---|---|---|
| 1 plugin | passes | 3406 records, header 1.70, no flags, masters Skyrim, Dawnguard, Dragonborn, round trip exact |
| 2 references | passes | 9119 links lead to the right kind of thing, 2371 script objects match their declarations |
| 3 assets | passes | 1089 files used and present, nifly agrees on 456 meshes; 9 made but unused: tm_dust.nif, tm_flame_small.nif, tm_paper_lease.nif, tm_fin.dds, tm_fin_n.dds, tm_hairbrown.dds, tm_hairbrown_n.dds, tm_hairred.dds |
| 4 scripts | passes | 41 scripts compile strictly, 69 timers none under 0.25 s, 181 loops all counted, no waits, no forced saves, no camera tricks |
| 5 limits | passes | 76 own sounds mono; loudest lord_step2 -9 dB over 164 ms; SndPour, SndGutter, WalkSound are the only ones on the player and he starts them; at most 6 raiders; no flicker, no shadow lights; races DraugrRace, DremoraRace, GoatDomesticsRace, NordRace, SkeletonRace; 2 callers and nobody else |
| 6 navigation | passes | 167 markers on the mesh, 116 walks walked in the barrow and 64 in the house, where all 45 chairs, beds, benches and chests can be reached and nobody from outside can (366 apart); tightest: raider 22.0 (tm_bc1_00), Hakkeld 20.2 (pillar@208,2848), the six 12.0 (TM_Crate) |
| 7 placement | passes | 637 things looked under, wicks 126 to 141 cm; 860 named things where the plan says; the six each keep one piece for good, nothing they wear is inside them or off them (nearest 0.7), at most 39 thousand triangles on one of them |
| 7 light | passes | the blue one is blue with every face (Dark Elf hue 213, Breton hue 220, Nord hue 221) and never moves; at most 3 lights on a piece of wall in the new rooms, none in the old part; faces at work lit warm from 59, 58, 72, 59, 70, 74 degrees round, none from above |
| 8 new nights | passes | 1200 new nights, none stuck; first-try wins collectors 69%, bailiffs 65%, vigil 57%; bloodless way 60 of 60; a careless player with every help 42%; helps given [282, 264, 220, 16, 166], none unasked, and the ribbon 6 times when somebody was made to fall |
| 8 rules | passes | the story nights play out exactly as in version 1, throw for throw, 300 of 300; 2600 nights, none stuck; an average player wins first time: night 1 84%, night 2 66%, night 3 51%, night 4 41% |
| 9 odd corners | passes | 28 single questions, among them the bloodless ways through |
| 9 interruptions | passes | 160 whole stories, 239 hours, with loads, leavings, deaths and double bell pulls in them, all three endings, with and without followers |
| 10 conflicts | passes | own names, own folders, no base-game record changed; the comparison with the real load order is in the setup script and has to run on the gaming PC |
| 11 texts | passes | 348 lines by six people, no two alike; a guesser who never saw the line names the speaker 51% of the time, where chance is 17%; 2415 texts, 30202 words, 133 books and letters; fullest page TM_Contract5 at 85% of what fits |
| 12 clean removal | passes | 1140 files, 59 MB, all under our own names; pretend Mod Organizer: installs into a new profile only, twice without harm, updates version 1 by replacing its folder and nothing else, waits for open programs, spots clashes, and removing it leaves every other file byte for byte as it was |
| 13 the old save | passes | 608 records and 591 placed things of version 1 all there under their old numbers; 72 saves made with version 1 at 12 moments, all three endings, with and without a hired hand, each played on under version 2 to the last evening |
| 14 the house | passes | 120 whole lives there, from the first door to the last evening, and 37 single questions: all 720 orders of the doors, six bowls, the basket, the wall, home and back |
| 15 the switch | passes | with the bell rung nothing of the new part is on but its walls and the tops his things lie on |
| 16 the PC tools | passes | 89 of our own records read back; right, moved, doubled, unknown and missing outfits all told apart by name; whole, open, tight, short, see-through and no dress told apart (bare share a whole gown 1%, a skirt alone 52%, too tight 16%); no picture has skin below the collar; skin that matches, does not match, has no face and is not blue told apart; RaceMenu read from their source and compiled; 714 functions of our own scripts read back; stitches found their seams |

The table further up is version 1's own. Same warning as there: this is the real script source on a pretend Skyrim that I wrote.

## What nobody can know from here
Faces (54, all unchecked), how vanilla clothes look on them in MGO, whether the pieces sit right when they move, whether vanilla benches face the way I think,
how bright the hall is under his lighting mods, and whether PLANCK and HIGGS versions installed there answer to the same names. All of it is on the headset list.

# VERSION 3, THE CASTLE (SPOILERS too)
Asked for by the player on 2026-12-28: the home and the dungeon become one vast ruined castle in the far north that heals as he
gets on. Branch `claude/version-3`, begun from version 2.1. Nobody has ever played any version, so **the old-save rules are gone**
(check 13, `data/frozen.json`, `checks/v1/`): the floor plan is new. Story, residents, quests and raids stay.

## The plan
Units: 70 to a metre; x east, y north, z up. The way of the raid (lanes, traps, candles, lid) keeps its line and its lengths, because
the nights are tuned to it; the building grows around it. Everything west of the old Nook has moved.

| Place | x | y | z | Size, m | What it is |
|---|---|---|---|---|---|
| Great hall `H` | -3848..-2168 | 717..2967 | 0..1540 | 24 x 32 x 22 | groined vault, 5 bays of 450, columns carrying a gallery at 672 all round, grand stair at the south end, throne at the north, giant hearth on the east wall, tall windows and the 4 x 7 m doors west to the balcony |
| Six rooms | | | 0..490 | 10-11 x 10-11 x 7 | smithy `FG` and bedchamber `LQ` east, linen `SW` and cellar `CR` north, well `WL` and stillroom `ST` south |
| Low way in `HW` | -2168..-916 | 1344..1440 | 0..208 | low, narrow | 18 m from the servants' passage to the hall. It comes out facing the main doors and the sea |
| Winter garden `G` | -3498..-2518 | -520..600 | 0..980 | 14 x 16 | under and behind the stair, frozen fall at the south end |
| Treasury `T` | -2104..-1544 | 190..890 | 672..1092 | 8 x 10 | off the gallery |
| Tower `TW`, observatory `O` | -2716..-2016 | 3031..3731 | 672..1476, 1500..2150 | 10 x 10 | stair round a square well, then a glass dome |
| Balcony `BA` | -4248..-3896 | 1092..1692 | 0 | 5 x 9 | through the main doors |
| Secret 1 `Q1*` | | | | | behind the frozen fall, to the well |
| Secret 2 `Q2*` | | | | | beside the throne, to the last chamber |
| Secret 3 `S3*` | | | 0..672 | | a stair inside the wall, from the low way up to the treasury |
| Porch `A` | -480..480 | 0..608 | 0..720 | doors 4 x 7 | |
| Passage `B` | -420..420 | 884..1740, 1960..2208 | 0..980 | 12 wide, 14 high | the two traps in it stand in low gatehouses `B0`, `B1`: the low links |
| Gallery `D` | -448..448 | 2272..3168 | 0..980 | | low over its two traps, high in the middle |
| Last chamber `F` | -1050..1050 | 3264..5364 | 0..1540 | 30 x 30 x 22 | the sarcophagus stands free in a stone house in the middle, so the way to it is as long as it was |

Residents, guests and raiders stay on the ground floor. Stairs have a navmesh and are walked by the checks, so that followers can
use them, but nothing any resident does depends on one: nobody here can watch the game take a stair.

Everything of versions 1 and 2 that stood in a room is moved in rigid groups (`MOVES` in `tools/castle.py`): old place in, new place out.

**Stages.** `src/papyrus/TM_Castle.psc` (its own quest) keeps them. A switch is named after the stages it is on in: `s0` only in the ruin,
`s123` in the other three, `l23` burns in 2 and 3, `m3` moves by magic in 3 and `n3` is the same thing standing still. `s…` stays on
in a raid, the others go out with the bell. The script gets the list and the bits from `tools/house_spec.py`, so a new name works by itself.

| Stage of the hall | When | Digit |
|---|---|---|
| Ruin | from the first day | 0 |
| Sheltered | 2 rooms open | 1 |
| Restored | 4 rooms open | 2 |
| Enchanted | all 6 open and everybody home | 3 |

One step for each absence or sleep (`Mend`), never while he can see the hall, never in a raid. When he next stands in the hall: a low
sound, one line, and the lamps come on one set after another (`Tick`). Rooms: `dark/lit/home{i}` as in version 2, and `fine{i}` once her third
moment is behind them. The way below: `b0..b3`, at 2, 5 and 9 raids won. `Tidy` puts back tableware that lies on the floor; what he took
stays taken. `camp1..3`: a bed, the alchemy and enchanting tables, anvil, wheel and bench stand in the hall from the first fire until the
room they belong in is open. "Moving magic, on or off" is in the bug-report power.

**Furniture.** `tools/dress.py`: one line per thing, melted per bay and stage into one mesh (few draw calls). Props in `tools/castle_props.py`.
Pictures: `tools/castle_view.py out.png 0,2:long,throne`. Checks: `checks/full.py` (never empty, nothing inside anything; add a room to
`DONE` when it is furnished), `checks/house.py ask the_castle_heals`.

**Residents in the hall.** `CORNER` and `STANDS` in `tools/house_layout.py`: a seat (from stage 1 or 2 on) and two places to stand for each;
`TM_Resident.PickCorner` changes them every two hours and from day to day. About two of the six are in the hall at any daytime hour.

## Castle halls: the player's change of 28 December, word for word
"The bare castle looks grand, but I'm afraid it will feel empty. Make it castle halls: keep the height, cut the floor, fill everything.
Do this before going further with step 3."

1. New sizes in metres:
   - Great hall: keep 24 wide and 22 high, but 5 bays long instead of 7 (about 32)
   - Six rooms: 10 x 11, 7 high
   - Winter garden 14 x 16, treasury 8 x 10, observatory about 10 across
   - Last chamber: 30 x 30 x 22, with the way to it unchanged
2. The hall is never one open floor. Each bay between the columns, on both sides, becomes its own place: fireside, long table, throne, library, music, map table, trophies, window seats, a corner for each resident. Keep a clear walk down the middle.
3. Fill the height too: chandeliers, long banners, hanging lanterns, statues on ledges, plants and lights along the gallery.
4. Add an emptiness check. From anywhere I can walk in the home, something to use or look at is within 3 m, and no bare wall is wider than 4 m. In the ruin stage, snow, ice and fallen stone count.
5. Tableware: every seat has a plate, bowl, cup and cutlery, with jugs, a platter and a table runner. Each resident's place suits her. Use Skyrim's own silver and glazed pieces. Things stay put until I touch them and can't be farmed for free silver.
6. Furniture: fine wood grain, worn edges, carved legs, visible joints. One style for the hall, and each bedroom in its owner's.
7. Interior: rich rugs, tapestries, painted plaster and panelling. Warm light by fires, cool light by windows. Each room has its own colours, one strong view from its doorway and one secret wonder that suits its owner. Write the wonders only in the spoiler files.
8. The hall must feel lived in, with residents using different corners through the day.
9. Finish the great hall completely before any other room, and push previews/hall-finished.jpg: the restored hall from three spots, no people or story text. Then do the other rooms.

"Everything else in the castle plan stays. Copy these steps into PROGRESS.md. No questions, spoiler-free replies."
Where these numbers and the older ones differ, these win. These also are the tableware, furniture and interior prompts the first plan spoke of.

**The six rooms.** Four states each (`castle.room_sets`): `dark{i}_` open but not lit (snow, a broken window, sheets), `lit{i}` lit (swept,
furnished, the window whole; `early{i}_` until she moves in), `home{i}` hers (panelling, painted plaster in her colours, her things), `fine{i}`
whole again (painted vault, crest over the door, the wonder). A name that ends in `_` stays when the house goes dark. Order everywhere:
0 linen `SW`, 1 bedchamber `LQ`, 2 stillroom `ST`, 3 smithy `FG`, 4 cellar `CR`, 5 well `WL`. Her wood, plaster, silk, carpet, metal:
`tools/room_textures.py` and `tools/room_props.py`. What stands where: `tools/dress_rooms.py` (furniture, melted into a few meshes) and the
large pieces of each trade in `tools/trade_props.py`, room's part of `tools/house_layout.py` (what is pressed, sat on, or carries his things; after `new[0] = True` the numbers are the new plan's).
`ROOMSPOTS`: where she is first seen, works, stands, and tells her moments.

**The wonders (SPOILER, do not write these anywhere he reads).** `tools/wonders.py`, `wonder(i, ...)` in `house_layout.py`, `Wonder` in
`TM_Castle.psc`, kind 32 to press. There from `fine{i}` on: `hid{i}` the cover, `won{i}` what was under it, `mov{i}`/`sti{i}` the part that
moves and its twin for when he wants nothing to move.
0 linen: a white cabinet with the great hall in it, small, always in the state the real one is in, and a sewn doll of everybody who has moved in.
1 bedchamber: a tassel on the bed post; stars under the roof of the bed, one for each raid won, up to twelve.
2 stillroom: a cloth over a glass bell with a summer noon in it, and bees.
3 smithy: iron-bound doors, and behind them a trellis of thirteen iron roses with embers for hearts.
4 cellar: a box with a crank, and a painted sunrise.
5 well: a round window under the sea. Once a minute a whale goes by.

## Three more rooms and a household: the player's changes of 29 December, word for word
"The great hall looks wonderful. Add three rooms before steps 8 and 9, then stop adding rooms. Same quality, four stages and emptiness check as the rest."

1. Bathhouse, about 10 x 12 m, off the winter garden: a hot spring in dark rock, steam, warm lamps, a cool plunge pool, benches, towels, and a window onto snow. In the ruin stage it's frozen over. At the end it glows softly from below. I can walk into the water, and resting there gives a small, short bonus. Residents visit clothed and sit at the edge.
2. Armoury and training floor, about 10 x 14 m: stands, racks and cases where I can put my own weapons, armour and rare finds and take them back safely. Add practice dummies and archery targets that react when hit, without endless skill gain. If Skyrim's own mannequins and racks can't be made reliable, make simple stands of our own. Nothing I put there may ever be lost, including during raids, repairs and reloads.
3. Kitchen, about 8 x 10 m, near the long table: a great hearth, a working cooking pot and oven, hanging herbs and pans, a pantry, a work table, and a warm nook with two beds for followers. Residents cook there at mealtimes, and the food reaches the table.

Rules:
- The named switches are full at 256, so use the hall's four stages for these rooms, as the garden does.
- Keep the kitchen and bathhouse on the ground floor so residents can use them. The armoury can go upstairs off the gallery.
- Add walking paths, quick travel, room bounds, portals and tests. Keep every view under 1 million triangles and 500 draw calls. Raids stay as they are.
- Fix one thing in the hall: the high window to the right of the throne looks straight into the tower wall. Put glowing stained glass in it.
- Push after each room, and save previews/new-rooms.jpg: all three finished, no people or story text.

"Then finish steps 7, 8 and 9, rebuild release/ and push. No questions, spoiler-free replies."

"Add a household: female servants and minions who clearly belong to the residents. This replaces any earlier household prompt. Do it after the three new rooms, on the same branch."

1. Each resident who would have them gets one or two minions that suit what she is. The vampire has thralls: prefer raiders she caught over innocent people, if that fits her written rules, and let a won raid add one. The maid is a servant herself, so she gets none. She runs the household and the others defer to her. Invent the rest from who each resident is. Creatures and spirits from the base game and its three DLCs are welcome.
2. They are clearly staff: plain livery in their mistress's colours, they stand back, and they never sit at the long table. They are never followers and have no romance story of their own. Every human one is clearly adult.
3. Adult content: Servants can get the same optional OStim choice as the residents. It appears only after their mistress's romance is complete. Noting thaOCreatures was installed, although the MC is a male.
4. They make the castle feel alive: carrying, sweeping, tending fires, cooking, serving at table, running errands for their mistress. Give each a small daily round and a place to sleep. Add a servants' hall of about 8 x 10 m by the kitchen.
5. They arrive as rewards. A resident's minions appear once she has settled in, and each arrival gets a short moment I can see.
6. Mostly silent: at most five short subtitle lines each. If I talk to one, they refer me to their mistress.
7. Safe: they can't be hurt, robbed or angered. They're switched off during raids, and raids keep their length and difficulty. Human ones borrow generic adult faces by the residents' rules.
8. Frame rate: the hall is already at 494 of 500 draw calls. Stay within the limits and the cap of 13 active people at home, so about five servants are up at once. Make room elsewhere if needed. Enable them directly, since the named switches are full.
9. Write who they are only in the spoiler files. Don't open pictures of whole figures. Test each rule in step 3, that nobody blocks a doorway or a seat, that everyone has a bed, and that bringing a follower breaks nothing.

"Then update the documents and PC-FINISH.md, run all checks, rebuild release/ and push. No questions, spoiler-free replies."

## Haunted and beautiful: the player's tone correction of 29 December, word for word
"Tone correction for the whole castle, including the three new rooms and the household. The mod is meant to be spooky, and the castle has drifted to bright fairy-tale. Aim for haunted and beautiful: grand, eerie, a little sad, and still a home. My rule still holds: no jump scares, nothing sudden near me.

1. Light: much darker overall. Warm pools at fires, candles and tables, with real darkness between them. Cold moonlight through the windows. Low mist on the floor in the big rooms. My bed, the fireside and the long table stay warm and safe.
2. Colour: replace the bright reds, blues and cream with deep, aged tones: oxblood, midnight blue, black oak, tarnished gold, bone. Faded and worn, not freshly painted. Dark stone and soot higher up.
3. The castle notices me: candles that light themselves ahead of me and go out behind, small things that have moved when I come back, a door now ajar, far-off footsteps, whispers or a bell from rooms I'm not in, statues that have turned their heads. Slow, distant and rare.
4. Day and night: by day it is calmer and warmer. After dark it is at its eeriest, lit only by candles and moonlight.
5. Magic is ghostly, not fairy-tale: pale blue and green flames, drifting lights, a darker and stranger night-sky ceiling. The ruin stage is properly eerie, and the last stage is beautiful in a haunted way.
6. Residents, servants and minions look and act the part: unnerving at first sight, lovable once I know them.
7. Add a setting for how spooky the home is: gentle, normal or strong, next to the moving-magic switch. Keep the frame-rate limits.
8. Redo the great hall first and push previews/hall-day.jpg and previews/hall-night.jpg, rendered at the game's real light level with fog, not brightened. No people or story text. Then apply it everywhere, and write this rule into expansion-build.md so later work keeps it.

No questions, spoiler-free replies."

The rule itself is in `expansion-build.md`, section 5, "Haunted and beautiful". It comes before the rest of the list below wherever they touch.

- [x] T1 The great hall redone: light, colours, soot, mist, ghostly magic, day and night; `previews/hall-day.jpg`, `previews/hall-night.jpg`; push
- [x] T2 The castle notices him (`TM_Haunt`, `tools/annex_haunt.py`, `checks/try_haunt.py`), and the setting gentle, normal, strong
- [x] T3 The six rooms, garden, treasury, tower, passages
- [x] T4 The three new rooms, the servants' hall and the household (merged with the places branch; `walk_` runs the tone check in all of them)
- [x] T5 The way below, which was always solemn: colours only (in the tone check with everything else)
- [x] T6 People and words: unnerving at first, lovable later (read as a whole by a fresh reader, `reviews/words.md`; what it found is changed)
- [x] T7 A check that keeps it so (`7 tone`, `checks/tone.py`)

### The night hall is right; day, stairs and murk: the player's note of 29 December, word for word

> The night hall is right: keep it. Three fixes before the tone goes everywhere.
>
> 1. Day is almost as dark as night (average brightness 10% against 9%, and the fireside view is identical). By day, let in soft grey-gold daylight so the hall is about twice as bright as at night. The vault and gallery can be seen, and it feels calm and a little sad, not threatening. Night stays as it is.
> 2. At night the grand stair and the vault vanish into black. Keep the darkness but mark the way: a few candles or lanterns up the stair and on the landing, and a faint edge of moonlight on the vault ribs so the height still reads.
> 3. In a headset, near-black turns to grey murk. About 29% of the night picture is below 4% brightness. Keep true black to small areas: no floor I walk on, stair, door or thing I can use is below about 5%. Add this to the tone check. The gentle setting raises the light one step, and strong lowers it.
>
> Push new previews/hall-day.jpg and previews/hall-night.jpg, then carry the tone through the rest. Add to PC-FINISH.md: check darkness in the headset at all three settings. No questions, spoiler-free replies.

### The household's clothes (the player's words, newest)

Each household gets its own outfit and outline, not one dress in different colours. Use these for whichever mistresses end up with human servants. Creatures and spirits need none.

Optional outfits, through data/wardrobe.json as for the residents. Look each up by name on the PC:
- Vampire's thralls: Vampire Clothing Expansion (Nexus 97185, plus one of its 3BA conversions). Women's pieces only.
- Witch's helpers: The Alchemist's Vestments (the original mod plus its CBBE BodySlide version, Nexus 39198). Second choice: Novice Witch (Nexus 175341), with hats, since their mistress wears none.
- Water lady's attendants: Kreiste's Fisher outfit (Nexus 59836), dyed in her blues and greens.
- Eira's helpers: KCO - Merchantress (Nexus 152508), in the colour nearest hers, with its collar. No HDT skirt.
- Smith's helpers: the belted tunics from Common Clothing Expansion, which MGO already has.
- The maid keeps her own outfit.

Rules:
1. Default with nothing installed: a different set of Skyrim's own clothes for each household, chosen to suit it, so they differ even without mods.
2. Rank shows. The mistress always has the finest version. Servants are plainer, and a senior servant wears one more piece than a junior.
3. One small handmade mark per household, like the residents' signature pieces. For thralls, a high neck ribbon.
4. Age every colour to the haunted tone, and keep each household inside its mistress's colours.
5. PC-FINISH.md: list these mods with their numbers, check each plugin loads in Skyrim VR (Kreiste's use the 1.71 format), build them in BodySlide if needed, check the fit, and report who ended up in her own clothes.

No questions, spoiler-free replies.

The player, later: "For the hdt skirt, do what you think is best regarding that". Decided: the plain skirt. Cloth physics costs frame time for every person who wears it, needs a VR build of HDT-SMP that this pack may not have, and a skirt that misbehaves is the one thing nobody can check from here. PC-FINISH.md says how to change it.

- [x] H1 wardrobe entries and fallbacks per household  - [x] H2 a mark per household  - [x] H3 rank  - [x] H4 PC-FINISH.md  - [x] H5 tests with the mods present and missing (`checks/try_household.py`, "what they have on")

### No two households alike (the player's words, word for word)

> One more rule for the household: no two households alike. Each mistress's servants differ in what they are, the work they do, how they move and one odd habit, not only in clothes. I should be able to tell whose they are from across the hall, even in the dark. Human servants are fine for some mistresses, but not for all of them.

Decided (spoiler): one kind to a mistress. Eira: two sewn women (stop dead when he looks at them, then go on; linen; button eyes that hold the light). Maud: two living women, free, her apprentices (brisk; cook and serve; bow to candlesticks; one lit candle in the hair). Gudrun: one flame atronach (darts; fires; leaves an ember where she stood). Quintilla: two thralls (slow; sweep, and stand at the windows; heads always turned to wherever she is; a red drop at the throat). Linn: one drowned spirit (slowest; water and floors; wet footprints that dry; pale blue all over). The Gardener is out: Maud's are people now, and the sewn need two.

### Voices (the player's words, word for word)

> Voices. The rule was "there are no voices and there will be none". I'm changing it: add optional AI voices, made on my PC. With no voice files, everything works exactly as now, with subtitles over silence.
>
> 1. Export every spoken line to data/voice-lines.json: id, speaker, text, and a short delivery note (mood, pace, volume) in that speaker's written voice. Include the residents, the older characters and the servants.
> 2. Give each speaker a voice description: age, pitch, pace, accent, warmth. No two alike. Use only the speech model's own built-in voices. Never copy a Skyrim actor or any real person.
> 3. tools/voice.py, to run on the PC: reads the lines, makes one file per line with a local speech model (Kokoro by default, a more expressive one if the PC has it), converts it to the format the game needs, and names it so TM_Voice plays it. It can redo one speaker or one line, and skips lines whose text hasn't changed.
> 4. TM_Voice plays the real file when it exists and the silent one when it doesn't. Subtitles always stay. Timing follows each file's real length. Add a voices on/off setting.
> 5. Lip movement: a hidden speaker says the lines today, so mouths don't move. Find the simplest reliable way to make the speaker's own mouth move (the modlist's Mantella tools may already make lip files). If it can't be made reliable, keep mouths still and say so in the report.
> 6. The whispers and far-off voices from the tone rule can use the same tool: very quiet, and never near me.
> 7. PC-FINISH.md: check which speech tools MGO already has, make three candidate voices per speaker using only her ordinary greeting so nothing is spoiled, let me pick by listening, then generate everything and report how many lines have voices.
> 8. Tests: with and without voice files, a missing or broken file, a changed line, and that no line is cut off.
>
> No questions, spoiler-free replies.

- [x] V1 lines exported, with notes and a voice description for each speaker
- [x] V2 tools/voice.py
- [x] V3 TM_Voice: real file or silence, timing, the setting
- [x] V4 mouths: the simplest reliable way, or still and said so
- [x] V5 whispers and far-off voices
- [x] V6 PC-FINISH.md: tools there, three candidates by the ordinary greeting, choosing, making, counting
- [x] V7 tests; the old rule "there are no voices" changed everywhere

**What was decided, and why** (how it works: "Voices" in `expansion-build.md`, section 5)
- **A folder of its own for real voices** (`TM_VoxReal`, all speakers in one). Two files for one line in one place would leave it to the load order which of them is heard, and which of .fuz, .wav and .xwm wins is written down nowhere. Like this,
  silence and voice never meet, "off" is one `If`, and taking the mod folder away is a complete undo.
- **The game is told what there is** (`TM_VoiceFiles`, a script of 16 short texts). Papyrus can't ask whether a loose file exists or how long it is. `voice.py` changes the constants in a copy of the compiled script, so the PC needs no compiler for it.
- **Mouths:** the speaker says the line herself, with our voice type on her for the moment it takes to begin, which is what Mantella's own spell does. Setting faces by script (`SetExpressionPhoneme`) was rejected: many calls a second, and it looks like chewing.
  Lip files come only from a program that is on the PC. Not tried in the game: if mouths stay still there, voices are heard all the same.
- **Nothing stands still for a line.** What comes after her last word is called by `TM_Voice` when she has ended (`After`, `Voiced`). A first version waited inside the script; the check "no waits" was right about it.
- **Kokoro** (Apache-2.0) and, if it is there, XTTS with its own studio voices. Not Piper, xVASynth or an XTTS server, as they come with this game: those voices are copies of its actors.
- **A new speaker** is an entry in `voiced`, one in `data/voices.json` and, if possible, notes in `data/voice-notes.json`. Isveig and Steinvor have theirs in the first already. Their greetings there are neutral on purpose: the listening page must give nothing away.
- **A mood can't be told to either model.** Pace, volume, rests and place can. The moods stay for a later model.

### A seventh resident (the player's words of 29 December, word for word; after the household)

"Add a seventh resident, after the household. She is the one resident who belongs to the castle itself. The six came with the old house.

1. Who: a winter spirit, bound to the castle long before I came. Not a ghost, since we have one. In the ruin she is frozen and barely there: a shape in the ice of the garden's waterfall, and a voice. She thaws as the castle heals, stage by stage, and is fully herself only when it is enchanted. Her look changes with each of the four stages.
2. She is a full resident with everything the six have: her own outline, colour and voice, about 65 lines, a romance in refactored under the same rules, one way to help on raid nights, three borrowed adult faces, her own clothes and one handmade signature piece. Unnerving at first sight, lovable once I know her. Clearly adult.
3. Her places are the winter garden, the throne end of the hall and the balcony. No new room. The hall's stages stay tied to the six rooms.
4. She is there from my first night in the ruin, and she reacts to every repair. The other six and the household know her and have opinions about her.
5. Fit her to the story. She must not change the answer to the mod's title or any of the four story nights. If this brief clashes with what's written, keep the idea and change the details.
6. Limits: still at most 13 people up at once, so one fewer servant while she's about. Stay inside the frame-rate limits.
7. Add her to the voice plan, the wardrobe file, the tone check and the test that no two residents could swap a line. Write who she is only in the spoiler files.

No questions, spoiler-free replies."

- [x] K1 who she is, written in expansion-build.md (spoilers) and here
- [x] K2 four looks, one per stage; signature piece; clothes; faces
- [x] K3 her talk, letters, refactored, repairs, opinions of the others and the household
- [x] K4 her places (garden, throne end, balcony), her help on raid nights, one fewer servant while she is up (`checks/try_lady.py`, `try_household.py`)
- [x] K5 voice plan, wardrobe file, tone check, the swap test, nights measured again (A8)
- [x] K6 reports (spoiler files only), PC-FINISH.md

### An eighth resident (the player's words of 29 December, word for word; after the seventh)

"Add an eighth resident, after the seventh: the castle's last sentinel. She belongs to the armoury and the training floor, and she has guarded the lady of the castle since before I came.

1. Who: a guard made of the castle's own stone, or as near to that as the story allows. Not a ghost and not one of the dead. Off duty she stands as still as the statues in the hall, and at first I may not notice that one of them is her. Stern, few words, dry, loyal to a post nobody has relieved her of. Unnerving at first sight, lovable once I know her. Clearly adult.
2. A full resident with everything the others have: outline, colour, voice, about 65 lines, a romance in refactored under the same rules, three borrowed adult faces, her own armour-like clothes and a handmade signature piece.
3. Sparring is her gift. On the training floor only, and only when I ask, I can spar with her. Nobody is hurt, nobody else joins, there is no crime or bounty and no endless skill gain, and it ends when I say so or step off the floor. She counts clean hits and blocks and tells me how I did. She also remarks on how I fought in the last raid.
   Sparring can't be tested from the cloud. If it can't be made completely safe, she coaches instead: she calls drills while I hit the dummies and targets, counts, and comments. Put a headset test for it in PC-FINISH.md either way.
4. Raid nights: her help is to hold one doorway I choose. Keep raid length and difficulty in their targets.
5. She and the lady of the castle share a long history, and each talks about the other. The six and the household have opinions about both.
6. Limits: at most 13 people up at once. While she stands watch, use a stand-in that doesn't count, as you do for sleepers. Stay inside the frame-rate limits.
7. Fit her to the story without changing the title's answer or the four story nights. Add her to the voice plan, the wardrobe file, the tone check and the swap-a-line test. Write who she is only in the spoiler files.

No questions, spoiler-free replies."

- [x] M1 who she is, and what she and the lady are to each other
- [x] M2 looks: stone while on watch (a stand-in statue), herself when off it; clothes; signature piece; faces
- [x] M3 her talk, letters, refactored, the last raid, opinions both ways
- [x] M4 drills on the training floor (sparring only if it can be made completely safe), counting, no endless skill gain (`checks/try_guard.py`; why drills: PC-FINISH.md and REPORT.md)
- [x] M5 raid nights: one doorway he chooses; nights measured again (A8)
- [x] M6 voice plan, wardrobe file, tone check, swap test, limits
- [x] M7 PC-FINISH.md headset test, reports (spoiler files only)

### The rooms and the household: how they are planned
| Place | x | y | z | Size, m | What it is |
|---|---|---|---|---|---|
| Kitchen `KI` | -2104..-1544 | 1580..2280 | 0..430 | 8 x 10 | east of the long table, open doorway at y 2104; nook with two beds `KN` and pantry `KP` in its south wall |
| Servants' hall `SV` | -1520..-960 | 1464..2164 | 0..400 | 8 x 10 | next to it (`KV`), with a door to the low way (`VW`) |
| Armoury `AR` | -2104..-1404 | 1480..2460 | 672..1142 | 10 x 14 | above the kitchen, off the gallery at y 1842 (`HR`) |
| Bathhouse `BH` | -2846..-2146 | -1400..-560 | 0..540 | 10 x 12 | off the garden (`GB`); the hot pool is a hole in the floor, `POOL` in `tools/castle.py`, with a basin of its own |

The bedchamber moved 4 m north and east to make room. **No more rooms after these.**

**Rooms that mind themselves (`tools/annex.py`).** Each of `bath`, `arms`, `kitchen`, `servants`, `household` has its own files: `annex_<name>_props.py`
(what is in it), `annex_<name>.py` (`furnish`, `place`, `things`, `voices`, `quests`), scripts `TM_<Name>*.psc` with one quest whose script extends
`TM_Annex` (Setup, Enter, Leave, Bell, Dawn, Tick, Dress, Check, called by `TM_Home.Tell`), and `checks/try_<name>.py`. Nothing in them needs a new named
switch: they use the hall's stages (`s0 s1 s23 …`) and what is switched by hand is enabled directly by their own script.

**Bell pulls** are nine now, in two steps so that no menu is long: hall, bed, barrow; down here: kitchen, garden, bath; higher up: gold, armoury, stars.

**The window by the throne** has the tower behind it, so it is lit from inside the glass (`glass_(…, 'jewel')`): boarded in part in the ruin, half done when sheltered.

- [x] A Walls, doors, paths, room bounds, bell pulls, the window
- [x] B Bathhouse (`checks/try_bath.py`; its light is on the places branch)
- [x] C Armoury (`checks/try_arms.py`)
- [x] D Kitchen (`checks/try_kitchen.py`)
- [x] E `previews/new-rooms.jpg`
- [x] F Servants' hall (`checks/try_servants.py`)
- [x] G The household (`checks/try_household.py`)
- [x] H What is drawn, in every view again; words, reports, PC-FINISH.md, headset list
- [x] I All checks, package, `release/`

## Left to do (keep this list true)
- [x] 1 Tools: upper floors, stairs, vaults, columns, windows; a walk test on several levels
- [x] 2b Castle halls (above): new sizes, the great hall finished first, `previews/hall-finished.jpg`, then the other rooms; the emptiness check
- [x] 2 The bare building, walked end to end at every stage; `previews/castle-size.jpg`; push
- [x] 3 Old things in their new places: raids, traps, candles, residents, lights, simulator; the nights still in their targets
- [x] 4 Four stages, repairs while he is away or asleep, the short moment to see each; rooms and dungeon heal
- [x] 5 Treasury that grows, secrets, quick travel, the switch for moving magic
- [x] 6 Decorate room by room, a push after each: hall, low way, bedchamber, smithy, linen, stillroom, cellar, well, garden, treasury, tower and observatory, balcony and sea, dungeon
- [x] 7 Rooms and portals, simpler shapes far away, a check that counts triangles and draw calls in every view
- [x] 8 Words that no longer fit; reports, PC-FINISH.md, headset list
- [x] 9 All checks, package, `release/`, `previews/castle-stages.jpg` (`tools/castle_view.py out.png 0,1,2,3:stages won w=1920 h=1300`, made half as large)
How it is built now: `tools/castle.py` is the plan (rooms with heights and levels, vaults, windows, decks, flights, rails, columns,
half-walls, and `MOVES`: where each group of old furniture went, so the numbers in `house_layout.py` are still the first plan's);
`tools/shell.py` builds any of it; `tools/navmesh.py` sews several floors into one walking mesh; `checks/walk.py` puts a foot down
everywhere on the finished collision and spreads (it notices when a stair is taken away); `tools/castle_preview.py [view…]` draws,
`castle_preview.py size` makes the size picture. The old-save law, `data/frozen.json` and `checks/v1` are gone on this branch.
The nights are measured against `data/nights-reference.json`, taken from version 2 with the same seeds.
`checks/solid.py` keeps every mesh file it has read in `build/read`, by hash: the placement and light checks take seconds, not minutes.
Finished: the great hall (all four stages, tableware, corners, lights, script); all six rooms (four states, wonder); winter garden, treasury, tower, observatory, balcony, low way and the three secret ways (four stages).
The new places: `tools/place_props.py` (rock and fall, tree, beds, treasure, telescope, planets, cliff), `tools/dress_places.py` (where they go), views `g_ t_ tw_ o_ ba_ hw_ q1_` in `tools/castle_view.py`.
The treasury counts gold carried + gold in `TM_ChestTreasury`: heaps from 100, 1000, 5000, 15000, 40000, 100000 (`TM_Castle.CountGold`), only while he is more than 9 m away; test `the_gold_follows_him`.
Bell pulls (`TM_Castle.Pull`): six, from any to any: hall, bed, garden, treasury, observatory, the barrow's side of the low way. Not on a night.
The nights were measured again in the finished house with 200 and 240 seeds each: inside their targets (bailiffs' level .65 -> .61, vigil .83 -> .81).
The secret ways: behind the fall in the garden (a small warm place with a bed, then on to the well room), behind the hanging by the throne (to the last chamber), behind the hanging in the low way (up to the treasury). Nothing marks them.
The way below, in four states: `tools/barrow_props.py` (shelves of urns, coffins, carved pictures, statues, fire bowls, ice, roots, the ship, the wall
of writing), `tools/dress_below.py` (where they go), views `a_ b_ b2_ c_ d_ f_` in `tools/castle_view.py`. Switches: `b…` stands (stays in a
raid), `c23` and `c3` burns (goes out with the bell). `Mend` brings one step for each absence, in the dark; the fires come on when he next walks past
the first gate (`UnseenBelow`, `InTheDeep`, `NewsBelow`); test `the_way_below_heals`. `checks/full.py` holds for the way below as well (`DEEP`).
Its lights were laid out anew: the old ones reached up to ten to a piece of wall in the bigger rooms. Now at most five there, and three in the
home (`checks/glow.py`). There are 256 named switches now, and Papyrus arrays hold 128 each, two of them: **no more can be added**.

## What is drawn, and how much
Limits: under 1,000,000 triangles and 500 draw calls in any view. `checks/view.py` (check 17) stands at 1,272 places, turns once round in 12 steps, in each of the four stages, everybody at home, and
adds up what the game would draw: 15,264 views. It follows the openings the way the game is documented to. **People (30,000 triangles and 10 calls each) and the game's own cups and plates (600 and 1) are guesses.**
Numbers of the last run are in the table below. Without rooms it would be 2.3 million and 1,399.

- `tools/rooms.py`: 31 rooms and 37 openings, written as room and portal markers by `tools/spec.py`. Untested in the game. So `build.sh` makes the plugin twice: `build/open/Tallowmound.esp` has the same
  records under the same numbers without the 68 markers, goes into the package as "Optional - Draw everything", and `tallowmound_setup.py --draw-everything` puts it in place. Check 12 compares the two record by record.
- `tools/sheets.py`: 108 textures on one sheet of 8192 (colour, relief, shine), so that a mesh made of twenty materials is one draw call; what gives light of its own is on a second sheet of 2048. Check 17 also
  compares the sheet with the textures it was made from. Each channel is resized by itself: the picture library multiplies colour by the shine otherwise, and walls came out blotchy.
- `tools/dress.py`: `parts` melts what comes and goes at the same moment into one mesh per block; `fineness` says how far off the nearest place to stand is, and things are built that much simpler. That is what
  "simpler shapes far away" became. The game's own distance shapes (`BSMeshLODTriShape`) were looked at and left: their distances come from settings in the pack, and nobody can check them here.
- `meshlib._in_order` puts triangles and corners in the order graphics cards like. It also made the package a fifth smaller.
- The archive is a zip packed with LZMA (Python and 7-Zip read it), because GitHub takes no file over 100 MB. `tools/package.py` stops if it gets there.
- One cell was enough.

## Checks changed on this branch
| Check | Change | Why |
|---|---|---|
| 13 the old save | gone | nobody had ever played; the player dropped the old-save rules |
| 5 limits | the sound of repairs in the barrow plays at a place, not on the player | only what he starts himself may play on him |
| 7 placement | what a room has at first (`early`) may stand where its owner's things come later (`home`, `fine`, `hid`) | never there together |
| 8 rules | nights measured against version 2 with the same seeds | the building is new, the nights should not be |
| 12 clean removal | the spare plugin | above |
| 14 never empty | new | the player's emptiness check, all four stages |
| 16 the PC tools | the made-up body is made of a material that stays off the shared sheet | its colours were read from the wrong spots once most materials had moved there |
| 17 what is drawn | new | the frame-rate limits |

## Checks, last full run (2026-12-30, version 3.1 as packaged): 26 rows, all pass
Each group was run by itself with `full`, two at a time. After the repairs below everything was run again but `view`, which reads no scripts.

| Check | Result | What it saw |
|---|---|---|
| 1 plugin | passes | 6997 records, header 1.70, no flags, masters Skyrim, Dawnguard, Dragonborn, round trip exact |
| 2 references | passes | 15690 links lead to the right kind of thing, 3871 script objects match their declarations |
| 3 assets | passes | 2391 files used and present, nifly agrees on 1534 meshes; 280 made but unused: tm_alcove.nif, tm_bedside.nif, tm_boltshelf.nif, tm_boxbedframe.nif, tm_braidrug.nif, tm_bshelf_130.nif, tm_bshelf_96.nif, tm_candlecluster.nif |
| 4 scripts | passes | 63 scripts compile strictly, 97 timers none under 0.25 s, 326 loops all counted, no waits, no forced saves, no camera tricks |
| 5 limits | passes | 95 own sounds mono; loudest lord_step2 -9 dB over 164 ms; SndPour, SndGutter, WalkSound are the only ones on the player and he starts them; at most 6 raiders; no flicker, no shadow lights; races AtronachFlameRace, DraugrRace, DremoraRace, GoatDomesticsRace, NordRace, SkeletonRace; 2 callers and nobody else |
| 6 navigation | passes | 277 markers on the mesh, 116 walks walked in the barrow and 64 in the house, where all 80 chairs, beds, benches and chests can be reached and nobody from outside can (312 apart); tightest: raider 23.3 (TM_SkullBench), Hakkeld 17.0 (urn_a@126,2160), the six 13.0 (d_hm0_hall_@-2410,1780) |
| 7 placement | passes | 1365 things looked under, wicks 126 to 141 cm; 1507 named things where the plan says; the six each keep one piece for good, nothing they wear is inside them or off them (nearest 0.6), at most 23 thousand triangles on one of them; 1333 models as new as their source |
| 7 light | passes | the blue one is blue with every face (Dark Elf hue 207, Breton hue 206, Nord hue 207) and never moves; at most 3 lights on a piece of wall in the home, five below; faces at work lit warm from 59, 58, 72, 61, 73, 74, 42, 51 degrees round, none from above |
| 7 tone | passes | 150 surfaces, the loudest is pic_longtable_1a (6%); the hall after dark, how much of it is dark and how much bright, stage by stage: 72%/9%, 47%/19%, 47%/27%, 47%/27%; the other rooms after dark: FG 16%/42%, KI 16%/43%, SV 24%/42%, ST 19%/43%, WL 25%/37%, SW 23%/44%, CR 15%/34%, G 31%/28%, T 16%/44%, TW 20%/32%, O 25%/43%, AR 16%/28%, BH 15%/31%, BA 32%/8%; the hall is 1.94 times as bright by day (24% against 12%), 5 |
| 7 looks | passes | eight sheets; the nearest two in color 22 apart, in face 3.6, in shape 0.8; the most alike shadows of two heads overlap by 56%; the heaviest pieces 11968 triangles, 6 draw calls |
| 8 new nights | passes | 1200 new nights, none stuck; first-try wins collectors 62%, bailiffs 60%, vigil 50%; bloodless way 60 of 60; a careless player with every help 27%; helps given [231, 192, 156, 24, 157, 125, 339], none unasked, and the ribbon 6 times when somebody was made to fall |
| 8 rules | passes | the story nights are as long and as hard as in the small barrow (length within 6%); 2600 nights, none stuck; an average player wins first time: night 1 81%, night 2 66%, night 3 50%, night 4 37% |
| 9 interruptions | passes | 160 whole stories, 246 hours, with loads, leavings, deaths and double bell pulls in them, all three endings, with and without followers |
| 9 odd corners | passes | 29 single questions, among them the bloodless ways through |
| 10 conflicts | passes | own names, own folders, no base-game record changed; the comparison with the real load order is in the setup script and has to run on the gaming PC |
| 11 texts | passes | 628 lines by 8 people, no two alike; a guesser who never saw the line names the speaker 54% of the time, where chance is 12%; 3941 texts, 45298 words, 139 books and letters; fullest page TM_Contract5 at 85% of what fits |
| 12 clean removal | passes | 2463 files, 98 MB, all under our own names; pretend Mod Organizer: installs into a new profile only, twice without harm, updates version 1 by replacing its folder and nothing else, waits for open programs, spots clashes, and removing it leaves every other file byte for byte as it was |
| 13 the castle | passes | every room of it can be walked to from the door and from the low way, on every floor, 58770 places to put a foot; every walking path has a floor under it |
| 14 the house | passes | 120 whole lives there, from the first door to the last evening, and 61 single questions: all 720 orders of the doors, six bowls, the basket, the wall, home and back |
| 14 never empty | passes | from 46822 to 73616 places to stand in 24 furnished rooms and 10 places below, at four stages: something within 2.8 m of every one, no bare wall wider than 4 m, nothing standing in anything else |
| 15 the switch | passes | with the bell rung nothing of the new part is on but its walls and the tops his things lie on |
| 16 the PC tools | passes | 136 of our own records read back; right, moved, doubled, unknown and missing outfits all told apart by name; whole, open, tight, short, see-through and no dress told apart (bare share a whole gown 0%, a skirt alone 50%, too tight 16%); five dresses standing, walking and sitting (stiff: walking: skin comes through the cloth on 1.4% of it; walking, the other foot first: skin comes through the cloth on 1.4% of it; short |
| 17 what is drawn | passes | 260284 views, everybody at home and a follower in every one (408924 lines of sight, and nothing seen that isn't counted): at most 0.91 million triangles and 446 draw calls; without the rooms and openings it would be 2.6 million and 1952 |
| 20 the rooms and people of their own, and the six helps | passes | 131 groups of questions, every one with its own answers |
| 20 voices | passes | 6 groups of questions, every one with its own answers |
| 20 faces and bodies made on his PC | passes | 2 groups of questions, every one with its own answers |

The first full run found two things, both repaired before packaging:
- **A load at the very moment a thing is put away** could make `TM_Things.Remove` let go of the same thing twice: one error line in the log, nothing lost. The name is let go of first now, there and in `TM_Night` (torches). Test: `twice_at_once` in `checks/odds.py`; it fails with the old script.
- **The story check counted only nights nobody asked for**, and its stand-in player had begun to choose his raids. He leaves every other bell to the house now. Nothing in the mod was wrong there. The tone check also asked whether the market's sack can be seen: it is an empty model that only the scripts open.

What is drawn, in the worst view of each state, everybody at home and a follower (people and the game's own things are estimates in it):

| State of the hall | Triangles | Draw calls | A usual view | Worst, without rooms and openings |
|---|---|---|---|---|
| ruin | 634,040 | 376 | 330,424 / 133 | 1,962,734 / 1,572 |
| sheltered | 734,753 | 392 | 353,835 / 151 | 2,165,897 / 1,732 |
| restored | 907,245 | 441 | 444,104 / 164 | 2,528,043 / 1,886 |
| enchanted | 913,312 | 446 | 454,106 / 166 | 2,587,632 / 1,952 |

A clean build in a fresh folder gave the same plugin byte for byte as the folder everything was merged in (2026-12-30).

## What is left
Nothing that can be done from here. On the gaming PC: `PC-FINISH.md` from top to bottom. In the headset: the list in `REPORT.md`. Known guesses: which pieces the game leaves undrawn, stairs under followers, heights of the game's own cups and plates, everything about faces and other people's clothes, how dark it really is.
`release/` holds a file of 98.4 MB (93.9 as GitHub counts) and the limit is 100 there: before adding anything, make something smaller.
**Before the next release:** run `tools/freeze.py` once after the last build. It keeps the order of the switches in `data/switches.json`; new ones go to the end. Never renumber `data/formids.json`.

## Words that moved
"Upstairs", "downstairs" and "this hill" are gone from what people say: everybody lives on one floor of a castle. The slip in the Ledger warns of the roof and says why nobody sees the mending. The lease
gives the use of the hall fire. The optional sheets for Mantella know about the castle. "Cellar" stays: it is what she calls it.

## Where the facts came from
Room markers (`00001F`), portal markers (`000020`), their boxes and links: a room marker carries `BoundHalfExtents` and a box twice as
big, a portal a `PortalBox` 2 thick and one origin and destination. Read off an interior saved by the real editor in the public
repository zenematics/zenderal-patches, and the validation rules in STB-Team/STB-Editor. Facts only, no files.

## The final looks of all eight residents (the player's words of 29 December, 18:40 UTC, word for word; NEWEST, spoilers)

> The final looks of all eight residents. This replaces everything I sent before about their looks and outfits. Change looks only, not story.
>
> GOAL
> Eight beautiful, clearly adult women nobody could mix up. Be creative: the core below is fixed, but eyes, brows, lips, makeup, freckles, scars, hair, jewelry, posture and light are yours. Give each one detail nobody asked for that says who she is. Not eight versions of one pretty face: vary nose, jaw, mouth, brow and age (late twenties to forties). Good looking means healthy, expressive and full of character.
> If there is room, use one subagent per resident, then one reviewer who judges all eight side by side.
>
> THE EIGHT
> Outfits are links to other mods (Nexus numbers). Copy nothing, add no masters. Her own clothes stay the fallback.
> 1. Eira: 1660 Gown 30277 + CBBE build 20878. Black and gold, low smooth knot, crossed gold needles, sewing tools at the hip.
> 2. Maid: the armored maid dress from Apachii's Maid Armor, 69613 + its original. Steel breastplate over a frilled dress, black toned to dark ash-grey. Second outfit: the plain dress with white lace bib and dark tights. Horns, red eyes, ash-grey skin, her own hair. The red wax seal and glowing script sit on the dress's own collar; the script glows only while the contract makes her act and is dark in her refactored.
> 3. Witch: Wild Witch 81085 without the hat. Honey and russet, long loose hair, her crown of flames. Young and lovely, never a hag.
> 4. Smith: Deze Clothing Set 50446 (apron, gloves, crafter boots). Broad, strong, handsome, two thick plaits, visor, ember orange. The most mature.
> 5. Vampire: maroon leather dress "Queen of the Seven II" from 200350, standard 3BA build. On request: black armor 143980 + its original. Pale, black hair piled high on the comb, crimson eyes, dark lips. Bare long neck with one fine silver chain and a red stone. Elegant, never gaunt.
> 6. Water lady: Nocturnal II Robe 164917, barefoot, with the hood on and her fins rising through it like horns; if that clips, no hood. Its author forbids changing the files, so the aqua comes from her own wash, skin and light. Wet strands, pearls. Needs Faster HDT-SMP, VR build 57339. Fallback: the blue robe from Mage Clothing Expansion.
> 7. Lady of the castle: Silverleaf Dress 187554 + non-physics 3BA patch 191129. Tall, pale, frost on hands and hem, clear ice at her head. Her own dress stays wherever the story needs it, and so do her stages.
> 8. Sentinel: Imperial Centurion Battle Dress - Evolution 44981 + 3BA fit 52527, without winged headpiece, shield or sword. Keep its bracers; carved Nordic boots unless its own are heavy and flat. Second outfit: its damaged version. Fallback: carved Nordic armor.
>    - She is carved stone: one matte wash over skin, hair and armor, no shine, nothing swings, no body movement, hair up and close to the head, hardly moves when idle.
>    - Clearly the tallest. Her crown is her only headpiece.
>    - On watch she is herself held perfectly still, not a carving, because we can't ship a copy of that armor. If that breaks the limits, keep the present carving and tell me why.
>
> FACES (RaceMenu presets)
> - My PC has RaceMenu VR, High Poly Head, KS Hairdos, Expressive Facegen Morphs and "Miggyluv's Presets - All-in-One", which holds .jslot presets and finished head files (.nif and .dds) for women of every race we use.
> - Prepare a tool and PC-FINISH steps that give each resident up to three preset faces made locally on my PC, in a small separate plugin that is never uploaded. Baked head files are safer than loading presets by script in VR. "SSE NPC Manager" (185193) may help; check first that it runs on Linux.
> - The borrowed faces stay as fallback. Never use a preset face whose files are missing: no black or grey faces, no neck seams.
; refactored checks removed
> - Adjust hair, eyes, brows and makeup to the resident, using only mods I have.
> - I choose in the headset with "Another face, please".
>
> BODIES
> OBody NG hands out random bodies on my PC. Give each resident her own fixed adult body shape through its settings, so the outlines differ: smith broad, water lady slight, vampire long. Build the outfits to match.
>
> CHECKS
> - Update the look table, wardrobe file, light for each face, "Another outfit, please" and all checks. No two share outline, main color, face or signature piece.
> - Servants stay plainer than their mistress. Two numbers were wrong: The Alchemist's Vestments is 37589, not 61882, and the 3BA conversion of Vampire Clothing Expansion is 98772.
> - PC-FINISH: confirm originals, plugins and item names; fit each outfit standing, walking and sitting; check horns, fins, comb and crowns against hair and hoods; put cloth physics in the Tallowmound profile only and measure frame rate.
> - Tell me honestly what can't be judged from the cloud.
> - When it passes, merge what is finished and rebuild release/.
>
> Spoiler-free replies. Render pieces alone, never a figure.

**Where it stands:** see "Looks" in the table at the top. The work is on `claude/unfinished-looks`.

## Simpler checks for the PC session (30 December, a summary)

1. Residents' outfits: how much skin they show is no reason to reject one.
2. Bad fit (gaps, skin coming through, pieces inside cloth) is a warning, listed by resident number, and she wears the outfit all the same. An outfit stays out only if it can't load, would crash the game or leaves a part of her body missing.
3. "Another outfit, please" always offers her own clothes too.
4. After a change of outfit, dye or face, run only the checks it touches. The full run is for changed scripts or a new release.
5. One full save backup per session. Later runs in that session check that it is still there and whole, and copy only what has changed since.

Unchanged: the save backup, the separate profile, never touching the player's own profile, saves or mods; open programs, plugin limit, name clashes; no changed copies where an author doesn't allow them.
Update PC-FINISH.md and the tests to match. The package changes only if point 3 needs it; then rebuild release/ and tell the player.

- [x] 1 and 2: `tools/look.py fit` says OUT only when a part of her is missing (measured against her own body) or there is nothing for her body; everything else is `"warn"` in `data/wardrobe.json`, and `tools/wardrobe.py who` lists it by number. The same for faces made on the PC and the maid's third face
- [x] 3: it was so already; `her_own_in_every_round` in `checks/house.py` asks all eight on every face, `other_clothes` in `checks/try_household.py` the helpers. No change to the package
- [x] 4: `./build.sh check touched` (`checks/touched.py`, `data/checked.json`): only what a change touches; after a script or build tool everything, by itself
- [x] 5: `tallowmound_setup.py --again FOLDER`, with `once_a_session` in `checks/pack.py`: read by a fresh reviewer, what it found is fixed and tested. Only this one file is new in `release/`; the zip is as it was
- [x] PC-FINISH.md, REPORT.md, README.md, expansion-build.md
- [x] the checks: all of them, 163 of 163 (30 December)

## One file for every safety rule: checks/safety.py (30 December, the player's words in short; NEWEST)

Put all existing safety rules and checks into `checks/safety.py`: a table in plain words on top (rule, where it is enforced, which test proves it), the limits and word lists below it exactly as they are, the build and PC tools read them from there, the game's scripts are compared with it. No change in behavior, no limit loosened, tightened or reworded. The package has to come out unchanged. Rules without a test, contradictions and what no test can prove are listed for the player and NOT fixed.

- [x] the table (76 rules, each read against the code by a fresh reviewer), the limits, what decides, the tests; `scripts_match()` for the game's scripts and the setup script; `table_is_true()`: every place and test the table names is there and runs. Result line "20 the safety rules"
- [x] the same as before: every value and every function compared with its old place, as code; every rule in the scripts and most limits broken once in a scratch copy, and noticed
- [x] full checks; the package is byte for byte the released one
- [ ] OPEN, and only for when the player says so: `REVIEW.md`, "The backup, read once more", 13 points in the setup script. The first three can leave a save out
- Where a rule has no test, the table says "no test". Don't write one without being asked: the player wanted the list first
- A new rule or limit goes into this file, with its line in the table. `checks/touched.py` runs everything after a change to it

## Fresh reviewers (2026-12-29, for one hour from 12:05 UTC)

The player, word for word:

> For the next hour, run up to ten agents. After that, drop back to three. Use the extra ones as fresh reviewers who did not write what they check. They read and report, and you decide what to fix.
>
> Make three of them Fable agents (model: fable), since my Fable allowance is mostly unused. If Fable isn't available to you, use your own model and say so. Tell every agent which files to read first, since they start with no memory of this work.
>
> Fable agents:
> 1. Fable reviewer: the scripts where a bug would cost me a save or my stored things. That means armoury storage, castle stages and repairs, and raid nights with the new people.
> 2. Fable reviewer: the eight residents' words read as a whole. Do they sound like eight different people? Is each unnerving first and lovable later? Is anything flat or repeated?
> 3. Fable designer: ideas that are interesting and useful in play, not polish. Read expansion-build.md and my words in PROGRESS.md, and look at the room previews and room lists. Then write ten ideas. Each one must:
>    - give me something to do with my hands in VR, a reason to come home, or a real convenience I'd use on every visit
>    - still be good the tenth time, not only the first
>    - use what's already built: the rooms, the eight residents, the household, the four stages, the haunting and the raids
>    - need no new room and no new resident
>    For each idea, write one spoiler-free line on what I'd do and why it's worth it. Then say how big it is to build (small, medium or large), what could go wrong, and how it would be tested. Leave out decoration, lore and anything that only looks nice. Rank them and mark the three you'd build first.
>
> Other reviewers:
> 4. Script bug hunt, one agent per area: residents and home, household, bathhouse and kitchen, voices, the haunting. Each looks for what the simulator can't see: saving and loading mid-event, leaving the cell, waiting or sleeping through something, fast travel, a follower present, an optional mod missing, a form that is None.
> 5. Armoury: try to prove that something I store can be lost. Fix whatever makes it possible.
> 6. Household rules: check each rule I gave against what was built, and that every servant keeps her clothes.
> 7. PC-FINISH.md: one agent reads it as the PC session would and lists every step that is unclear, missing or out of order.
> 8. Frame rate: count every view again with everyone at home.
>
> Where it goes:
> - Findings in REVIEW.md, worst first.
> - Ideas in SUGGESTIONS.md, spoiler-free lines at the top and details below. Build none of them until I say so.
>
> Run no more than two heavy builds, checks or renders at once. Keep the shared files to yourself, and push after every merged fix. Spoiler-free replies.

The player, 12:45 UTC (4:00 pm for them is 13:00 UTC, 7:10 pm is 16:10 UTC):

> For the next 15 minutes, until 4:00 pm my time (13:00 UTC), use as many agents as the work can take. Nothing is holding you back on usage in that window. Keep the two-line replies, with full reports in files, so your own memory doesn't fill. After 4:00 pm, go back to three or four.

> Once you've saved your place and pushed REVIEW.md and SUGGESTIONS.md, build the three ideas the Fable designer marked to build first. I haven't read them, so I'm trusting its ranking. The other seven wait.
>
> - One agent per idea, each in its own worktree, so the three are built in parallel. That's three agents until 7:10 pm my time. You keep fixing the review findings while they work.
> - Each idea is its own module, with its own script, tests and on/off setting, like the annex rooms. Switched off, it leaves no trace.
> - No new rooms, residents or named switches. Stay inside the frame-rate limits and the cap of 13 people. Raids keep their length and difficulty.
> - Each agent writes its report to a file and sends you two lines.
> - Merge one at a time, run the checks after each, and push after each.
> - Add a headset test for each to PC-FINISH.md. At the top of SUGGESTIONS.md, mark those three as built.
>
> Then package. Spoiler-free replies.

> Also use Fable agents (model: fable) as reviewers. Each new feature and each larger fix gets one Fable reviewer who didn't write it, before you merge it. The reviewer looks for anything that could break a save, lose an item, strand a person or hurt the frame rate, and says whether it does what I asked. Full report to a file, two lines back to you. Run at most two Fable agents at a time after 4:00 pm. If Fable isn't available, use your own model and say so.

> Until 4:00 pm my time (13:00 UTC), drop the limit of two Fable reviewers. Use as many as the work needs: one for each feature or larger fix, running at the same time. After 4:00 pm, go back to at most two. Keep full reports in files, with two lines back to you.

The three helps: `slate` (a slate by the door that says what is waiting), `indoors` (the candle raised inside), `score` (drills that count). Each is `tools/annex_<name>.py`, `src/papyrus/TM_<Name>.psc`, `checks/try_<name>.py`; the hooks for them are in TM_Annex (`Helps`, `Flip`, `Wished`, `Scored`) and the switch is in the house's settings.

- [x] P1 slate built, reviewed, merged, pushed - [x] P2 indoors - [x] P3 score
- [x] P4 a headset test for each in PC-FINISH.md, SUGGESTIONS.md marked - [x] P5 package
- [x] P6 Fable reviews: the armory fix, the home batch, the places, the PC tools, the frame-rate cuts (the last ones by Opus, by his newer word)

## Twelve paintings (newest order, word for word)

> Paintings for the castle: one agent per painting, twelve paintings, all original.
>
> Start all twelve painting agents now, in parallel, while my weekly allowance still has room before 4:00 pm my time (13:00 UTC). Let the ones already running finish after that, but start no new extra agents after 4:00 pm and go back to three or four.
>
> 1. Each agent writes one painting as code in its own file (tools/paintings/<name>.py), in the style of an old northern oil painting: dark varnish, cracked paint, a carved or gilded frame. It renders its picture, looks at it, and improves it at least twice.
> 2. Subjects, one each and no two alike: the castle as it stands now, the frozen sea, a ship caught in ice, the aurora, a winter forest, a still life of the long table, a stag, the constellations, a map of the far north, an empty throne, a storm at sea, and one of the agent's own choosing that suits a haunted house.
> 3. No faces and no full figures. A person may appear only small and far off, from behind, hooded or in shadow. No copies of real paintings, and no spoilers in any of them.
> 4. Haunted touches: the castle painting always shows the castle's current stage, and two of the others change slightly when I'm not looking, through the haunting, slowly and rarely.
> 5. Hang them where walls are bare: the gallery, the stair, the rooms and the new rooms. Each has a small brass title plate I can read up close.
> 6. Frame rate: all twelve share one or two texture sheets, and each is merged with what hangs near it, so they add almost no draw calls. Stay inside the limits. Age the colours to the tone rule, and keep each one readable at night by a nearby candle.
> 7. A Fable reviewer looks at each finished painting and sends the weak ones back once. Reports in files, two lines back to you.
> 8. Save previews/paintings.jpg with all twelve. Add them to the tone check and the emptiness check.
>
> Spoiler-free replies.

- [x] R1 twelve painting files in tools/paintings/ (agents write to the scratchpad `paint/`, I copy them in)
- [x] R2 Fable review of every painting, weak ones back once
- [x] R3 one or two sheets, frames, brass plates, hung on bare walls, merged with their neighbors
- [x] R4 the castle picture follows the stage; two others change through TM_Haunt, unseen, slowly, rarely
- [x] R5 previews/paintings.jpg, tone check, emptiness check, view counts

- [x] N1 saves (Fable) - [x] N2 words (Fable) - [x] N3 ideas (Fable) -> SUGGESTIONS.md
- [x] N4 bug hunts: residents and home - [x] household - [x] bathhouse and kitchen - [x] voices - [x] haunting
- [x] N5 armoury - [x] N6 household rules and clothes - [x] N7 PC-FINISH.md - [x] N8 every view with everyone at home (all read; what is fixed: START HERE, A)
- [x] N9 REVIEW.md, worst first; what is worth fixing fixed, checked and pushed

