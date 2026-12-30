# The haunted tone: review (reviewer `fable-tone`, model Fable)

Read at commit 503ac9a (`worktrees/review2`), built data from the live `build/spec.json`. Nothing run except one 5-second sum over the light list (`scratchpad/ft_regions.py`, numbers below) and the two allowed hall pictures. No critical finding: nothing in the tone work can cost a save, an item or strand the player.

**Verdict: keep after these fixes** (1 to 4; the rest can wait for the headset).

## Serious

### 1. "Much darker, pools with real darkness between" is enforced, and true, in the great hall only
`checks/tone.py:30` (the grid is `L.REGIONS['H']` and nothing else), `:98` (pictures: hall only). **Certain** for the check; the numbers are from the same light formula the check uses (`checks/glow.py:23`), floor grid, all rooms finished (stage 3, rooms at state 3), after dark:

| place | floor with no light at all | floor brighter than 1.5 (the check's own "bright") |
|---|---|---|
| great hall | 56% | 10% |
| player's quarters LQ | 19% | 53% |
| kitchen KI | 21% | 46% |
| servants' hall SV | 27% | 46% |
| rooms ST / WL / SW | 14% / 23% / 38% | 45% / 45% / 42% |
| treasury T | 12% | 40% |
| rooms FG / CR | 28% / 23% | 20% / 20% |
| bathhouse BH | 14% | 22% |
| armory AR, garden G, tower TW, observatory O | 20%, 48%, 56%, 69% | 6%, 8%, 12%, 8% |

The hall's own limit in the check is "at most 34% bright, at least 18% dark at night" (`tone.py:35-36`). Kitchen, servants' hall, treasury and three of the six rooms would fail it on brightness, ST and T on darkness too. In those rooms the fires (fade 4.6 to 5.0, radius 280 to 440 in a room 720 wide) light nearly half the floor. They are small rooms, so some of this is right, and his own quarters should be warm; but nothing checks it, so "applied everywhere" (his point 8) rests on the hall alone.
Smallest fix: run the `dark()` loop of `tone.py:31-36` over every room in `C.HOUSE` with looser limits (say at most 45% bright, at least 15% unlit, LQ excepted), and lower the fade of `TM_L_KitchenFire`, `TM_L_ServFire`, `TM_L_HouseStill`, `TM_L_HouseLinen`, `TM_L_HouseForge` by about a quarter, or their radius by 15%.

### 2. Day and night are the same light in most rooms outside the hall
`tools/house_layout.py` / `tools/dress.py` light lists; switches `winday` / `winnight` in `build/spec.json`. **Certain.**
Same sum, day against night at stage 3: identical to the last digit in FG, ST, CR, kitchen, servants' hall, treasury, tower and observatory (no light there hangs on `winday` or `winnight`). Only the hall (mean 0.45 night, 1.08 day), WL, SW, garden, bathhouse, armory, balcony and (barely) LQ change. Everywhere else his point 4 ("by day calmer and warmer; after dark lit only by candles and moonlight") is carried only by the colour of the air, which is one value for the whole cell (`TM_Haunt.psc:155`), and by the window panes where there are any. A room without a window gets gray-gold haze by day all the same, because the fog is cell-wide.
Smallest fix: one `winday` light (the `TM_L_RoomDay` family) and one small `winnight` moon light per room that has a window; for rooms without one, say so in the report to him. The light-count check (`glow.py`) already covers both states.

### 3. The check's 5% is not what a headset shows; three places it can be fooled
`checks/tone.py:46-93`. **Certain** that the check can't see these; what they do to the picture **only the game can show**.
- **The cell's image space.** `tools/spec.py:357` gives the cell `DefaultImageSpaceDungeon`: the game's own eye adaptation, contrast, tint and bloom. The renderer has none (`castle_view.py:34` sets ambient and fog only). With lights of fade 3 to 5.5 in view (49 of the 104 light records are above 2; vanilla lights are mostly 1 to 2), the bright pools will bloom and, if eye adaptation is on in this image space, pull the dark parts down below what was measured. Every absolute number in `tone.py` (5%, 4%, "twice as bright") is before that step.
- **Which way the ambient axes point.** `spec.py:356` writes the brighter floor value into `DirectionalZMinus` with the comment "Z-: light on its way down". My memory (not documented; one search found nothing that settles it) is that Z+ is the colour surfaces facing up receive. If so, every floor and stair gets the dimmer value (0.24 to 0.31 instead of 0.36 to 0.46), a third less than the murk check assumes, and ceilings get the bright one. All the floors that pass at 5.0 to 7% would be at 3.5 to 5%. A one-minute look on the PC decides it (stand in an unlit passage: is the floor or the ceiling lighter?). Add that to the darkness check in PC-FINISH.md and tell him which line to swap.
- **Normal setting, night, quiet house only.** `murk()` runs `CV.scene(stage, True, ...)` and nothing else. Not checked: strong (the picture times 0.82, so anything measured under 6.1% is under 5% there; the last recorded darkest value is not in PROGRESS.md, so the margin is unknown), day (the nine high lamps are off by day and `winday` replaces `winnight`; probably lighter, but unproved), and rooms at mixed states.
- Smaller: floor samples are averaged over a pace with 9 rays and any spot with fewer than 4 hits is scored as fully bright (`tone.py:68`, `v[ok.sum(1) < 4] = 1`), so stair edges and narrow ledges pass unseen. Things he can use are skipped silently if they have no box (`:78 else: continue`) or if fewer than 8 rays reach them (`:82`): a thing hidden from all four sides is never reported. `pictures()` allows 15% of the night picture below 4% (`:105`); he asked for "small areas". The fog is left out of the murk rays (`:48`), which is on the safe side.
Smallest fix: multiply by `L.STEP[1]` and require 5% for strong as well (or say plainly in PC-FINISH that strong goes to about 4%); count unmeasured things and fail if any; lower `:105` to .10; and put the two game-only questions at the top of the headset check.

### 4. Gentle and strong: the step jumps on in front of him, and may not be a clean step
`TM_Haunt.psc:159-173`, `tools/spec.py:125-128`.
- **Certain:** the step is put on with `Apply()` at full strength: on entering, about 4 s after every raid ends (`TM_Home.psc:325` -> `Tell(1)` -> `Enter()`), and when he changes the setting. The whole view gets a quarter lighter or a fifth darker in one frame. Entering may be hidden by the load; after a raid it is not. That is "something sudden", for two of three settings. Smallest fix: make the two records animatable with a 3 s ramp and use `ApplyCrossFade(3.0)` / `ImageSpaceModifier.RemoveCrossFade(3.0)`; keep `Remove()` in `Step(True)` for leaving.
- **Only the game can show:** the two records carry `CinematicBrightnessMult` and nothing else. Every other multiplier of the record (saturation, contrast, bloom, eye adaptation) has no keys. Records made in the Creation Kit always carry one key per value. If the game reads a missing multiplier as 0 rather than 1, gentle and strong give a gray or black picture; normal is untouched. The fades (`spec.py:124`) are built the same way, so the first walk fade in the game answers it. Cheapest insurance: write a single key of 1.0 for every `...Mult` and 0.0 for every `...Add` in `step()` and `fade()`.
- **Certain:** gentle takes away all the mist (`:401`, `Much > i % 2`), strong doubles it. Defensible, but his point 1 asks for mist as part of the look; and the garden's and bathhouse's mist (`TM_FX_mist_g`, `TM_FX_floormist_bath`) ignore the setting. On changing the setting the hall mist pops in or out with no fade (`Only()` uses `DisableNoWait()` without the fade flag, `:375-378`). Fix: `EnableNoWait(True)` / `DisableNoWait(True)` for `Mists`.
- Otherwise the three settings do what they say: gentle = sounds only (day set), nothing moves, heads front and door shut at the next leaving; normal; strong = shorter waits, candles also by day, two things per leaving.

## Minor

5. **The day in the hall is partly a veil, not light.** `tools/layout.py:217`. Likely. Day fog is (66,62,53) to (76,71,60) at up to 62%: at 14 m it adds about 4.5% brightness to everything, at 28 m about 8%, light or dark. That is a good part of "twice as bright" and `pictures()` cannot tell air from light. In a headset an even veil is the murk he complained of, in gold. The day picture supports it: the vault and gallery read, the far wall is flat. If it looks milky in the headset, halve the day fog and raise `TM_L_HallDayHigh` instead.
6. **Fireside by day.** In `hall-day.jpg` the fireside panel is only a little lighter than at night; the check allows 1.45 for the weakest view (`tone.py:103`) against his "about twice". Passes the check, thin against his words.
7. **Colour in the pictures.** The carpet reds and blues and the red pillar bands still read as fairly clean colour by day (`hall-day.jpg`), aged but not "faded and worn". `colors()` (`tone.py:16-19`) looks at each texture alone at fixed thresholds (saturation .62 and value .52 together), so a texture at s .60, v .50 over its whole face passes. Judgement call; the night picture is right.
8. **Passages have no light at all.** HW 86 to 100% unlit, and HF, HL, HS, HP, HN, HC, HG, HT, HO, HR, KP, GW, S3, Q1b, Q2b wholly: they pass the 5% line on ambient alone, which is exactly flat blue-gray. Only the game shows whether that is "darkness" or "murk". One small lantern each would cost nothing against the limits (most pieces there have 0 lights).
9. **Candles that wake give no light.** `tools/annex_haunt.py:33`: a flame mesh only, no light record. Right for the limits and for frame time; but in a dark gallery a flame that lights nothing may look pasted on. Leave it; note for the headset.
10. **Mist only in the hall, the garden, the bathhouse and one room below**; his words were "the big rooms". Two (strong: four) see-through sheets 24 by 32 m at ankle height; fill cost and sorting against flames and hair only the game can show.
11. **After a raid by day the air jumps** from night to gray-gold in one go (`Enter()` -> `Air(True)`, `TM_Haunt.psc:81`) with everything else that comes back. Use `Air(False)` there and let it take its 40 s.
12. **More than 3 lights on a wall piece with company.** `glow.py` counts placed lights only. His torch or spell light plus a carried light of the household can make 5 on the pieces that already have 3. My memory is that this engine takes 7 per piece, so no flicker; not documented.

## The player's points, one by one
1. Light: hall yes. Elsewhere not as asked (finding 1). Cold moonlight: hall, WL, SW, garden, bath, armory, balcony; not in FG, ST, CR, tower (finding 2). Mist: finding 10. Bed, fireside, long table warm: checked at every stage (`tone.py:38-41`), done.
2. Colour: done for every texture through `aged.old()`, including the new rooms; the way below loses light only, as decided. See 7.
3. The castle notices him: done, slow and rare at normal. In the hall and gallery, plus one or two loose things in servants' hall, kitchen, bathhouse, armory. Self-lighting candles: hall and gallery only (12). Statues: hall only (6). Doors: one. Not in the six rooms, garden or tower, and nothing below.
4. Day and night: hall done; elsewhere finding 2. The change itself is hidden or done under a slow 9 s fade to black; fine.
5. Ghostly magic, sky ceiling, ruin and last stage: not looked at beyond the light colours (`TM_L_HallSky`, `BathGlow`, `HouseWater` are teal).
6. People: not looked at (not in my brief).
7. Setting: present, next to the moving-magic switch (`TM_Home.psc:1358-1362`); see 4. Frame-rate: no shadow lights, no flicker flags on any light record, at most 3 placed lights per wall piece in every state, the nine high lamps off by day and on raids.
8. Hall first, previews, rule written down: done. "Then everywhere": findings 1 and 2.
Second note: 1 day twice as bright: by the check yes (see 5, 6). 2 stair and vault marked at night: yes, visible in `hall-night.jpg`. 3 murk line in the check: yes, with the holes in finding 3; gentle up, strong down: yes; PC-FINISH has the three-setting darkness check (`PC-FINISH.md:198-201`).

## Hunted for and clean
- **Jump scares:** none. Heads and things change only beyond 37 m, or beyond 8.5 m and more than 120 degrees behind him (`:305-311`), or while he is out. Sounds are one-shot, 20 to 50 m off, another room, never near the bed, never within 8 s of a spoken line, never at table or on a night. Whether his heading follows the headset in VR (so "behind" is true when he only turns his head) only the game can show; PC-FINISH should have him try.
- **Flicker:** no light has a flicker or pulse flag; candle on/off has hysteresis (on under 860, off over 1,050 or 560 once passed) and fades.
- **Script time:** one pass over 12 candles every 2 s, one fog call only while the air is changing, at most one pass over 17 markers every few minutes. Nothing loops or waits.
- **Saves:** all state is five small arrays made once; `Dress()` re-asserts everything on every entry and load; both steps are removed before either is applied and on leaving the cell. The fog colour is set again on every entry. Nothing here holds an item or a person.

## Not looked at
`tools/dress.py` and `tools/house_layout.py` line by line (read through the built light list instead); the fog record of the way below beyond its colour; `annex_haunt_props.py`; ghostly magic and people (points 5, 6); a full run of `tone.py`.
