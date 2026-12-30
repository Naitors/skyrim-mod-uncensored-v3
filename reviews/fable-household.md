# fable-household: the household of servants, reviewed by somebody who didn't write it

SPOILERS (names the servants). Read from `/home/user/skyrim-mod/.claude/worktrees/review2` (today's fixes), records from `build/spec.json`. Reviewer model: Fable. Nothing was built or run except five short read-only look-ups. No pictures opened.
Line numbers are those of `review2`.

**Verdict: keep after these fixes.** Nothing found that can break a save, lose an item or strand the player. No path found that leaves a servant without a dress. The twelve findings of `household-bugs.md` and the cap finding of `household-rules.md` are fixed in the present code, except where listed below.

## Findings, worst first

### Serious

**1. Nobody has a list of what to look at in the headset for the household, and five things the whole feature rests on can only be shown there.**
`PC-FINISH.md` (249 lines): no line mentions the household or a servant (searched for household, servant, staff, helper, footprint, ember, "by the lamp"). `PCF-clothes.md:35-39` covers only their outfit mods.
The simulator answers yes to all five (`checks/world.py:283` `m_playidle` always returns True; `onactivate` fires for anybody; marks are not simulated):
- a. Pressing a servant. They are ghosts with normal activation blocked (`TM_Servant.psc:63-64`, record flag `IsGhost`). Everything they say after the first moment hangs on `OnActivate` (`:459`). Cinder is a flame atronach (`data/house.json` staff, race `AtronachFlameRace`); creatures without the race's dialogue setting may give no prompt and no event at all. If so, four of her five lines can never be read.
- b. The marks and lights (linen face, buttons, candle in the hair, red drop, shell) are hit-effect art on an ability (`tools/annex_household.py:96-99`). Servants are switched off and on at every shift. If the art does not come back after that, the sewn ones are ordinary hooded women and "whose they are, in the dark" is gone.
- c. The work animations are played from script (`TM_Servant.psc:256-258, 279, 404`): sweeping, wiping, tray, basket, stirring (`annex_household.py:129`). Some of the game's animation records refuse to play outside their furniture. If one refuses, she stands there with empty hands. No error is logged.
- d. Walking into one. Their voices come from the borrowed face's template (bandit and warlock voices, `TemplateFlags: Traits`). Greetings and chatter are off in their packages (`InterruptFlags 64`), but I could not confirm that the game's "watch where you're going" lines are covered by that. In VR one bumps into people often. The residents are made the same way.
- e. `HasLOS` from the player to a servant at up to 900 units, which starts each arrival's moment (`TM_Household.psc:207`).
How sure: the missing list is certain. Each of a to e: only the game can show.
Smallest fix: ten lines in `PC-FINISH.md` (spoiler-free wording): press each one twice; press the one made of fire; look at each after she has been to bed and come back, in the dark, from the far end of the hall; watch one sweep, one carry, one stir; walk into one and listen; say what happens. For a, if the fire one doesn't answer: a copy of her race with the dialogue box ticked.

**2. In the dark, from the side, two households cannot be told apart.**
`tools/place_props.py:14-16`: a mark's light is one flat card facing one way. `tools/annex_household_props.py:110-113` (the sewn: two cards of 5 to 6 units on the face, one of 5 at the back of the head), `:58-70` (the thralls: one of 7.5 at the throat, one behind). Seen side-on both are edge-on, so nothing shows. Both households are slow walkers (speed 84 and 70, `annex_household.py:13,16`) in dark clothes (black robes; the vampire set). The other three are fine: the candle is two crossed cards, the fire one and the drowned one glow all over.
Even face-on, 6 units at 1,500 units' distance is about a quarter of a degree, four or five pixels in a headset.
How sure: geometry certain; how it reads in the headset, only the game can show.
Smallest fix: for `buttons` and `mark_quintilla`, a second card at right angles to each light (as `taper` has), and 9 to 10 units instead of 5 to 7.5. Four more quads in all, no more draw calls.

**3. A servant can be up during a raid, if the bell is rung in the same instant she gets up.**
`TM_Household.psc:283-284` and `:190-191`, `TM_Servant.psc:241-249`, `TM_Night.psc:328-333`.
Steps: her turn comes, `Quiet()` is true, `Rise` starts and waits a frame at `Nap.IsDisabled()`. In that frame the bell sets `Phase = 1` and `Bell()` puts everybody away. `Rise` goes on: `Up = True`, body switched on. `Tick` does not run during a raid, and `Check()` (`:511`) finds body and flag in step, so nothing puts her away until the raid is over. She can't be hurt, but whether raiders waste time on her is unknown, and the player's rule is "switched off during raids".
How sure: the path is certain; it needs the bell within a few frames of one of roughly sixteen risings a day, so it is rare.
Smallest fix: last line of `Rise`: `If HH.H.Sw.Shut || HH.H.Night.Phase != 0` then `Sleep_(True)`.

### Minor

**4. After a yes, she stays unguarded until the next dawn.** `TM_Household.psc:453, 469`; `Agreed` is cleared only by `Dawn`, `Bell` and `Leave` (`:155, 395, 399`). For the rest of that day `Guarded()` is false for her, so any other mod that starts scenes between people at home may take her. Certain in the script; needs such a mod. Fix: remember that the scene was seen running, and set `Agreed = -1` in `One()` (`:274`) the first time it no longer is.

**5. The arrival's moment can pass unnoticed.** `:207-209, 199`. The text and the curtsy start as soon as she is in view within 900 units (13 m), and she walks off nine seconds later. A glance across the hall is enough to use it up. Likely. Fix: start at 600 instead of 900, or keep her there until he has been within 500 units or 20 seconds have passed.

**6. With a borrowed dress, the safety net may always choose her own.** `TM_Servant.psc:103-106`. `Clothe()` runs straight after `EnableNoWait` (`:248-249`), before her body is loaded. If the game reports nothing worn in that state, she is put into her own clothes on top, and `Wearing` says 0 while the borrowed pieces are held on. She is dressed either way. Today no servant has a borrowed outfit in the build (wardrobe list `Whose` ends at 7), so nothing happens yet. Only the game can show. Fix: make the check at `:103` only `If Body.Is3DLoaded()`.

**7. More than two followers go over thirteen.** `:87-100` allows for two. Follower mods allow more (my memory of the pack, not checked). The count is certain; it is the player's own doing. One sentence in the report is enough.

**8. Small honesty points.** The "bucket" (task kind 6) plays the basket animation (`annex_household.py:129`). The tray is carried to a spot by the table and held; nothing is put down by her, the food on the table comes from the kitchen's own script. The footprints do not dry by themselves: the oldest goes when a new one is made or when she goes to bed (`TM_Servant.psc:358-368`).

## The player's points, from the player's chair

**The household (nine points)**
1. Who gets whom: done. Five mistresses have them: two sewn, two living, one fire, two thralls, one drowned; none for the maid; the others bow when the maid passes (`:309-316`, people only, at most every 45 s). The second thrall needs a won raid (`:146-148`). Done as asked.
2. Clearly staff: done in records (own plain sets, no factions, never at the long table: the only seat packages point at the servants' table). "Stand back" means only that nobody is sent to within 200 units of him (`:231`); if he walks up to her she stays.
3. The optional choice: two of eight, on purpose (living, grown, free). The note about the creature mod has no answer; the player should hear that in one sentence. See 4 above.
4. Alive: yes on paper: 46 tasks, sweeping, stirring, carrying, candles, a seat at their own table, eight beds. Whether the animations play: 1c. Fire-tending is the fire one standing at hearths and the living ones cupping candles.
5. Arrivals: one a day at most, each waits at a lit spot in the hall until seen. Works on paper; see 1e and 5.
6. Five lines each, counted: done. Pressing her gives "ask my mistress": done, subject to 1a.
7. Safe: done. Essential, ghost, invulnerable, unaggressive, no factions, activation blocked, pockets swept of weapons and strange armour (`TM_Servant.psc:160-178`), other mods' scenes stopped (`TM_OStim.psc:62`). Raids: all eight switched off, beds empty; see 3. Raid code untouched by these files.
8. Frame rate: at most four are on the rota at any hour, three while the two late residents are about. Counted against 13 with two followers. Enabled directly, no named switch.
9. Spoilers only in spoiler files: not checked beyond these files. Tests exist for each rule; they share the simulator's assumptions in 1.

**The household's clothes (five rules)**
1. Different base-game set per household: done (black robes; farm clothes; vampire set; grey monk robes).
2. Rank: done. Senior has one piece more (for the sewn it is the hood). A servant takes a borrowed dress only while her mistress wears one (`TM_Servant.psc:110-112`).
3. One mark per household: done, subject to 1b.
4. Aged colours: one outfit of seven has the dye setting (`data/wardrobe.json`, Drift). Not done for the rest.
5. PC list of mods: in `PCF-clothes.md`, not in `PC-FINISH.md` itself. "Build in BodySlide if needed" was turned into "don't"; not looked at again.

**No two households alike**: what they are, work, speed and habit all differ in data and script. "From across the hall, in the dark": three of five yes, two doubtful (finding 2).

## Hunted for, and clean
- Save: no timers of their own, fixed arrays of 8, nothing grows. Outfit pieces of other mods are looked up each time and never stored, except `Outer`, which the game empties by itself if the mod goes.
- Disappears for good or blocks the others: no. Every state has a way back (`Check()` on load, `Enter()` on coming in, 180 s walking limit `TM_Servant.psc:383`, jump when unseen `:396`). A new one waiting to be seen holds up the next arrival by design, and a place is kept for her (`:96-99`).
- Less on than she should: records give each of the seven who wear clothes a body piece in her own outfit; `Decent()` every tick, `Straighten()` on her turn now checks every piece. A mod that swaps outfits is undone when he isn't looking; until then she wears that mod's clothes.
- Present in a raid: only finding 3.
- More than thirteen: only finding 7. `Enter()` now uses `MostNow()` (`:361`).
- Recruited, hurt, robbed, angered: no route found. Cowardly ones may run from a fight indoors; they are fetched back by the jump at `:396`.
- Script time: about 60 engine calls a tick with four up, spread over frames by the game; `Enter()` about 50 a servant, once per coming in. No effect on frame rate. Timers count ticks, so 5 seconds are 6 to 8 in practice.
- Draw calls: `checks/view.py:46` counts servants as people at 10 calls each, a guess. Marks are one or two calls each, trails two; whether the view check adds them I did not look at.

## Not looked at
`checks/try_household.py` and `try_servants.py` line by line; the navmesh under the 46 task spots; the voice files; `servants.md`; the residents' side of the wardrobe.
