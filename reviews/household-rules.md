# Household rules against what was built, and does every servant keep her clothes

Spoilers. Read from `/home/user/skyrim-mod/.claude/worktrees/review`. Paths are relative to it. Records: `build/spec.json` of worktree `agent-aefb2fbe7a5118064`.
Ran: three short simulator snippets in a scratch copy (coming home at each hour; the same with two followers; outfit mods there, gone, or with a changed number). No build, no suite, no pictures.
Nothing critical. **No path was found, in script, that leaves a servant without a dress for longer than about two seconds.** What was found is that she can end up in the wrong one (3) or without boots and gloves (6).

## Findings, worst first

### Serious

**1. Outside the household, but found on the way: a resident is dressed again in the middle of the optional scene.** `src/papyrus/TM_Folk.psc:484-490`, `src/papyrus/TM_Resident.psc:325`
`TM_Folk.StayTheNight` (831) starts the other mod's scene with a resident. `TM_Folk.OnUpdate` goes on every two seconds and calls `People[i].Decent()` for everybody, with no look at `Main.Scenes.Running()`. As soon as body slot 32 is empty, `Clothe()` puts everything back on. The household has the right test (`TM_Household.psc:321`: `i != Agreed || !Main.Scenes.Running()`), the residents don't.
Certain in the script; how the other mod reacts, only the game can show.
Smallest fix: remember who agreed in `StayTheNight`, and skip `Decent()`, `Straighten()` and `OnLoad` for her while `Main.Scenes.Running()`. One test with a thread running and slot 32 empty.

**2. Coming home between 17:00 and 23:00 puts one servant too many on her feet, and with two followers 14 people instead of 13.** `src/papyrus/TM_Household.psc:348`
The player: "still at most 13 people up at once, so one fewer servant while she's about". `Enter()` asks `n < Most` (always 5). Everything else asks `MostNow()`. Simulated with everybody there and two followers:
17, 18, 19, 20, 21 and 22 o'clock: 14 people, 4 servants where 3 are allowed. `Spare()` sends one to bed, and it is right again after about 10 to 20 seconds, if she can get out of sight. Without followers it is 12 and then 11 (also at 11:00, 11 and then 10).
Certain. No check sees it: `a_day` and `somebody_with_him` (`checks/try_household.py:202, 329`) only change the hour with the player already inside. Nothing in `checks/` mentions `MostNow`.
Smallest fix: `If !s.Up && n < MostNow()`. Test: `s.away(); s.home()` at 17 to 22 o'clock with two followers, count at once.

**3. Once an outfit is confirmed, nobody looks at its name again, so an update of that mod can dress her in something else.** `tools/house_spec.py:121`, `src/papyrus/TM_Wardrobe.psc:71`
`Labels.append('' if w['confirmed'] else p['item'])`. After `wardrobe.py fix --write` every label is empty, and `Piece()` skips the name test when the label is empty. If the player later updates or swaps the outfit mod and the numbers move, whatever armor now has that number goes on: a men's piece, or something far too small. It covers slot 32, so `Decent()` is content. Simulated: Hem put on an armor called "Something Else Entirely" and kept it. `fix` would notice, but only if somebody runs it again.
Certain in the script; it needs a changed mod. The residents have the same hole.
Smallest fix: leave the label empty only for `p['plugin'] in MASTERS`. `fix` writes the real in-game name into `item` already (`tools/wardrobe.py:246`), so nothing else has to change.

**4. "The mistress always has the finest version" is not guaranteed.** `src/papyrus/TM_Servant.psc:89`, `data/wardrobe.json`
A servant chooses by herself. If her mod is there and her mistress's isn't (Eira's gown is `Kozakowy1660Gown.esp`, Maud's has no plugin name yet, Linn's no piece yet), the servant wears the fine modded outfit and the mistress plain clothes from the base game. The same after "Another outfit, please" to the mistress. No check compares them: `try_household.py:42-45, 71` only holds senior against junior, and that she isn't in her mistress's dress. PC-FINISH.md doesn't ask either.
Certain in the script.
Smallest fix: in `TM_Servant.Clothe`, take a borrowed outfit only if the mistress wears one herself (`HH.H.Folk.People[HH.Mistress[Who]].Wearing > 0`). Quintilla needs an exception: her own is the finest there is. Or, cheaper, one more column in `wardrobe.py who` and a sentence in PC-FINISH.md.

### Minor

**5. "Build them in BodySlide if needed" was turned into "Don't build it".** `PCF-clothes.md:61`, `PC-FINISH.md:137`
The player asked for it (`PROGRESS.md:443`). The file says "Don't build it in his folders. Put this in the report, for him to do". A reason (not writing in the player's folders) is given, but nobody told the player that this part of the request is not done.
Smallest fix: allow building into a new mod folder of its own (as `tools/dye.py` does), or say it plainly in the final report.

**6. Boots, gloves, collar or hat that something takes off stay off.** `src/papyrus/TM_Servant.psc:74, 174`
`Decent()` looks at slot 32, `Straighten()` only at `Outer`, the dress. Simulated: boots and gloves taken off Aslaug, still off after 60 seconds. They come back at her next `Ready()` (next shift, or the player coming home). So the senior can lose the piece that makes her senior.
Certain. Smallest fix: in `Straighten()`, out of the player's sight, compare every piece of `Own` and of the borrowed outfit with `IsEquipped`, not only `Outer`.

**7. An outfit that fits none of her faces is not taken out.** `tools/wardrobe.py:240`
Every other refusal in `fix` calls `shut(w)`. This one (`none of her faces can wear it`) only prints. If the outfit has numbers, the next build still contains it, and the label matches. She then wears a dress that has no shape for her race, and slot 32 counts as covered. PC-FINISH.md:121 says such a face "wears her own clothes instead". That is only true if at least one face fits.
Servants: hard to reach, since each has one face and `look.py colours` offers only pieces that fit it. Residents: the outfits with numbers in the file today (Eira, Azhkarra, Gudrun) go this way. `look.py fit` would then probably say `NOT CLOTHED ENOUGH`.
Certain in the tool, unlikely with these mods. Smallest fix: `changed += shut(w)` on that line.

**8. Two of the odd habits can stop a servant in a doorway, in front of the player.** `src/papyrus/TM_Servant.psc:269-287`
"nobody blocks a doorway or a seat". The sewn stop for 5 seconds when looked at, the living for 3.5 at a candlestick, wherever they are on their way, also in a doorway or in the low, narrow way. `a_day` (`checks/try_household.py:218`) tests doorways only for somebody who has arrived.
Certain in the script; whether the player can squeeze past, only the game can show. Smallest fix: no `Hold` while `HH.H.Folk.RoomOf(Body) < 0` (that is what it returns between two rooms). Test the way there too.

**9. The optional choice exists for 2 of 8 servants, and the player's note about OCreatures has no answer.** `tools/annex_household.py:10-11` (`ask=True`: Aslaug, Tove)
The player: "Servants can get the same optional OStim choice as the residents ... Noting thaOCreatures was installed". The other six are excluded on purpose (not alive, not free), which `expansion-build.md` section "The household" explains well. OCreatures appears only in the quote. A decision, not a bug. The player should hear it, in one spoiler-free sentence.

**10. "Age every colour to the haunted tone" is done for one of the seven outfits.** `data/wardrobe.json:99`
Only Drift's has `"dye": true`, and only `tools/dye.py` ages anything. For the others `look.py colours` picks the nearest colour as it comes. Clothes from the base game are not aged either.
Smallest fix: say so in PC-FINISH.md and let step 5 suggest `"dye": true` where the nearest is over 10 away, or for all.

**11. Tuck has bare hands and an open neck, and she is sewn linen.** `data/house.json` (staff, Tuck)
Hem's hood and hand wraps cover what the linen face doesn't. Tuck has `ClothesRobesBlack` and boots only: ordinary skin on hands and at the back of the neck. The senior's extra piece is exactly what the junior would need.
Likely; judged from the records only. Smallest fix: hand wraps for both, and another extra piece for Hem.

### Kept, but no check holds it
- One fewer servant while the lady or the guard is about (`TM_Household.psc:87`). See 2.
- The mistress has the finest version. See 4.
- "The household know her and have opinions about her", "about both": the lines are there (about the lady: Hem, Aslaug, Tove, Halla, Drift; about the guard: Tuck, Cinder, Berrit; `tools/servant_texts.py:7-41`). A rewrite could lose them, and nothing would say so. Test: at least three of them name each.
- No two servants share a face. The check compares with the residents only (`try_household.py:22`). Today all are different.
- A confirmed outfit whose number has moved. See 3. `other_clothes` (291) tests "gone" and "wrong name", never "confirmed and something else".

### Documents that say more than was built (`expansion-build.md`)
- 1142: the sewn move "without a footstep". They wear farm boots, and nothing silences them.
- 1135: on a night with raiders all of them sleep in the servants' hall. `Sleep_(True)` (`TM_Servant.psc:360`) also takes the sleeping shapes away, so the beds are empty. The player's rule ("switched off during raids") is kept.
- 1165: Tuck dusted the guard "as far as the elbow". Her line says "as far as the knee" (`servant_texts.py:22`).
- 1165: "All of them step out of the lady's way" and "walk round the guard". There is no script for either.

## Every way she could end up with less on

| What happens | Result | How sure |
|---|---|---|
| No outfit mod at all | her own set from the base game | certain, tested |
| Half of it there, one piece missing, wrong plugin | `Pieces()` returns nothing at all, her own | certain, tested for every combination |
| Removed between two saves | her own, at the load or when she next gets up; never on her feet without a dress | certain, simulated |
| Wrong number, not confirmed | the name doesn't match, her own | certain, tested |
| Wrong number, confirmed | **something else goes on** (3) | certain, simulated |
| The game gives her the default outfit back | that is her own set (each has one in her record); the borrowed dress returns when the player isn't looking | certain in the script |
| Loading in the middle | `OnLoad`, then `Enter` and `Ready`: dressed again | certain in the script |
| Another mod takes the dress | back within two seconds | certain, simulated |
| Another mod takes boots, gloves, collar | **stays off till her next shift** (6) | certain, simulated |
| Another mod puts something on her | taken off and removed, once `Clothe()` runs. If it covers slot 32, when the player looks away | certain in the script |
| Player steals or trades | she can't be opened, robbed or talked to | certain |
| No shape for her race | tools leave it out, **except at `wardrobe.py:240`** (7) | certain in the tool |
| Shapes not built, pictures missing | left out by `fix`, her own | certain in the tool |
| Shapes there, but too open or skin coming through | only `look.py fit` on the PC finds it, and somebody has to act on it by hand | certain |
| The optional scene (Aslaug, Tove) | left alone while it runs, dressed again within seconds afterwards | certain in the script |
| Cinder | wears nothing by design; she is a flame atronach | certain |

## The complete list of rules

K kept, P in part, N not. "T": a check holds it. Household files are `tools/annex_household.py` (AH), `TM_Household.psc` (HH), `TM_Servant.psc` (SV), `checks/try_household.py` (TH).

**The household, nine points (33)**
| Rule | |
|---|---|
| 1 one or two for each resident who would have them | K T (TH 14) |
| 1 the vampire has thralls, raiders she caught | K T |
| 1 a won raid adds one | K T (HH 144, TH 182) |
| 1 the maid gets none | K T |
| 1 she runs the household, the others defer | K (HH `Defers`; Cinder has no bow to give) |
| 1 the rest invented from who each resident is; creatures from the game and its DLCs | K |
| 2 plain livery in the mistress's colours | K |
| 2 they stand back | K T |
| 2 never at the long table | K T (TH 105) |
| 2 never followers | K T |
| 2 no romance story of their own | K T |
| 2 every human one clearly adult | K T |
| 3 the same optional choice as the residents | P (9) |
| 3 only after the mistress's romance is complete | K T (HH `May`) |
| 3 OCreatures | N, no answer given (9) |
| 4 carrying, sweeping, fires, cooking, serving, errands | K T |
| 4 a small daily round each | K T |
| 4 a place to sleep each | K T |
| 4 servants' hall of about 8 x 10 m by the kitchen | K T |
| 5 only once the mistress has settled in | K T |
| 5 each arrival a short moment the player can see | K T |
| 6 at most five short lines | K T |
| 6 they refer the player to their mistress | K T |
| 7 can't be hurt, robbed or angered | K T |
| 7 switched off during raids | K T |
| 7 raids keep length and difficulty | K T |
| 7 generic adult faces by the residents' rules | K T |
| 8 cap of 13 | P (2) |
| 8 about five up at once | K T (4 at most by the clock) |
| 8 enabled directly | K |
| 9 who they are only in the spoiler files | K |
| 9 no pictures of whole figures | K |
| 9 tests: every rule, doorway and seat, beds, a follower | P (2, 8) |

**The outfits (20)**
| Rule | |
|---|---|
| each household its own outfit and outline | K T |
| creatures and spirits need none | K |
| optional, through data/wardrobe.json, looked up by name | K T |
| thralls 97185 and a conversion, women's pieces only | K T |
| witch's helpers 39198 with the original, second 175341 with hats | K T |
| water lady 59836, dyed in her colours | K T |
| Eira's 152508, nearest colour, collar, no HDT skirt | K T |
| smith's belted tunics | does not apply, hers is a creature; PCF-clothes.md says so |
| the maid keeps her own | K |
| 1 a different set from the base game each | K T |
| 2 the mistress always has the finest | P (4) |
| 2 the senior one piece more than the junior | K T (can be lost, 6) |
| 3 one handmade mark per household | K T |
| 3 a high neck ribbon for thralls | K T |
| 4 aged to the haunted tone | P (10) |
| 4 inside the mistress's colours | K |
| 5 mods listed with numbers, each plugin checked for VR | K (PCF-clothes.md, still to be merged) |
| 5 built in BodySlide if needed | N (5) |
| 5 the fit checked | K |
| 5 a report of who ended up in her own clothes | K |

**No two households alike (7):** what they are, their work, how they move, one odd habit, whose they are from across the hall, also in the dark, human for some but not all. All kept, all tested (TH 115-162).

**Tone, the household's part (3):** unnerving first: K. Lovable later: K. Nothing sudden near the player: K T (nobody appears within 420 units or in sight).

**Seventh resident, the household's part (3):** the household knows her and has opinions: K, no check. One fewer servant while she is about: P (2). At most 13 up: P (2).

**Eighth resident, the household's part (3):** the household has opinions about both: K, no check. At most 13 up: P (2). On watch she is a stand-in that doesn't count: K T.

## Counts

| Request | Rules | Fully kept |
|---|---|---|
| The household | 33 | 29 |
| Its outfits (one more doesn't apply) | 19 | 16 |
| No two households alike | 7 | 7 |
| Tone, household part | 3 | 3 |
| Seventh, household part | 3 | 1 |
| Eighth, household part | 3 | 2 |

## Not done
The three rooms, the voices and the rest of the tone, seventh and eighth requests were not counted sentence by sentence. One small thing seen on the way: while a supper is laid and not eaten (`H.Supper == 1`), nobody cooks, bathes or eats in the kitchen, however long the player leaves it.
