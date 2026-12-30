# The haunting: script bug hunt (reviewer `haunting`)

Read at commit db4fa74; `TM_Haunt.psc` is the same file in the working copy. Records and positions read from `build/spec.json` and `build/col.pkl`. Nothing was run in the simulator. No critical finding: nothing here can cost a save, an item, or lock the player in.

## Serious

### 1. Day never becomes night, or night day, while the player is at home. That includes sleeping and waiting there
`TM_Home.psc:795` (`Sky`), used by `TM_Haunt.psc:121` and `:375`. **Certain** (from the code and the built data).

- `SkyHall` only changes when `!Folk.Open(SeenWindow)`. The built `SeenWindow` (1072630528) covers E, W1, W4, HW, H, FG, LQ, ST, WL, SW, CR, G, BA, KI, SV and BH: every home zone except the small passage MC. The upper rooms (armoury, treasury, observatory) are tested by x and y only, so they count as the room below them, or as "seen" when there is none (`TM_Folk.psc:311`).
- `SkyHall = -1` (which forces the change) happens only in `Entered()`: arriving, or loading inside. `OnSleepStop` (`TM_PlayerAlias.psc:40`) and `Folk.InTheMorning` (`TM_Folk.psc:853`) do not do it.
- In play: he comes home at 17:00 and stays. At 22:00, or after waiting till midnight, the windows still show day, gray-gold air hangs in the hall, and the nine high lamps are off. Meanwhile `Dark()` uses the real clock, so candles light themselves in "daylight". The other way round: he comes home at night, sleeps till 8:00, and wakes to moonlit windows, night air and burning high lamps. The morning after a night with a resident sets the clock to 7:30 and has the same night windows.
- It corrects itself only when he goes through the curtain to the old part, crosses MC on a tick, leaves, or reloads. `SkyPorch` has the same fault for anyone sleeping or waiting below.
- This undoes the player's rule 4, "by day it is calmer and warmer, after dark it is at its eeriest", for anyone who lives there.
- Not seen by the test: `try_haunt.light()` does `away(); home()` before every check (`checks/try_haunt.py:87`).
- Smallest fix: in `Sky()` remember the game time of the last call. If more than about 0.03 day has passed, set `SkyHall = -1` and `SkyPorch = -1` before the two tests. Call `Sky()` and `Haunt.Air(True)` from `OnSleepStop` and `InTheMorning`, so it is done before he can see. For waiting, the "Sleep/Wait Menu" closing (SKSE menu event) is the right moment; otherwise it pops up to 2 s later. That still leaves dusk in real time. Every zone looks at some window, so the only unseen moments at home are the dark half of a walk fade, a bell pull and MC: call it there too, or split the one switch by room.

### 2. Statue heads can turn while he is looking straight at them
`TM_Haunt.psc:288`. **Likely**; the final word is the game's.

- `Unseen()` returns True for anything further than 330 units (4.7 m) as soon as `PlayerRef.HasLOS(ref)` is False, whichever way he faces.
- Documented (Creation Kit wiki text, read through a search result): on the player, HasLOS sends three picks, at the top, middle and bottom of the target, clipped to the camera, and is True if any one is unobstructed.
- The heads have no collision of their own. Each sits inside the collision box of its body: the box is 26 x 22 wide and 160 high, the head's bounds run from 138 to 171. So the body blocks the picks on its own head.
- Worked out for the four statues on brackets (base at 452) with the eye at 120 on the hall floor: all three picks are blocked at every distance up to about 1,000 units (14 m). At 1,200 and beyond only the topmost pick gets past, by a few units. For the two at the foot of the stairs only the top pick ever clears the box, also by a few units.
- In play: he stands in the hall 5 to 14 m from one of the four, looking at it; when the timer picks it, the head snaps round 58 degrees or more, with no fade. That is the player's one hard rule.
- The same test reports "not seen" for small things behind a collision box that is larger than what is drawn (chair legs, table edges), and where the VR view is wider than the camera HasLOS clips to. How HasLOS clips in VR I could not find documented.
- Not seen by the simulator: its `m_haslos` is a line on the floor plan with no heights and no furniture boxes below 130 (`checks/world.py:35`, `:232`).
- Smallest fix: drop HasLOS here. `Return d > 2600.0 || (d > 600.0 && Math.abs(PlayerRef.GetHeadingAngle(akRef)) > 120.0)`. If walls should count as well, use the room bits (`Folk.Open`), as the rest of the mod does. From memory, not documented: in VR the player's heading follows the headset. PC-FINISH should have him check that nothing changes while he only turns his head.

### 3. Four statues without heads after a short sleep at home
`TM_PlayerAlias.psc:44-45`, `TM_Castle.psc:113-118`, `TM_Haunt.psc:317`. **Certain** (by code path; not run).

- Sleeping calls `Castle.Mend()`, which raises the stage and switches `s23` on: that is where the four bracket bodies are (`tools/dress.py:288`). Their heads (k = 1 and 3) are separate and appear only through `Haunt.Dress()`.
- `Mend` never calls `Haunt.Dress()`. The next line, `Dawn(False)`, would, but returns early when less than 0.333 day (8 hours) has passed since the last Dawn (`TM_Home.psc:472`). Coming home and winning a raid both count as a Dawn.
- In play: he opens the fourth room, sleeps 1 to 7 hours, gets up and sees the castle's new stage announced in the hall, with four headless statues. The nine high lamps of the new stage are missing too, as are the three moving things that belong to stage 2.
- It lasts until something else calls `Dress`: lighting or unbricking a room, a Dawn, a load, or leaving and coming back.
- Not seen by the test: `places()` counts heads only after `away(); home()`.
- Smallest fix: `H.Haunt.Dress()` inside the `Stage += 1` block of `Mend()`.

### 4. The gentle and strong brightness step goes out of the door with him, and jumps
`TM_Haunt.psc:149-163`, `TM_Home.psc:276-278`, `TM_Home.psc:153-164`. Normal setting not affected.

- **Certain:** the step (x1.25 or x0.82 on the whole picture) is taken off only by `Leave()`, on the home's 2-second timer. So after every exit the outside world is a quarter lighter or a fifth darker for up to 2 s, then jumps. It also jumps, with no fade, about 4 s after each raid, at the bell, and when the setting is changed.
- **Only the game can show:** the comment "a load forgets it" (line 148), which the test also assumes, looks wrong. A public xEdit script for clearing them says active image space modifiers are kept in the save. If he loads a save made in those first 2 s outside (an autosave on leaving would fall there), `Wake()` sets `Running = False` (`TM_Home.psc:157`), and if that comes before the pending timer, the timer returns without calling `Left_()`. The step then stays on the whole outside world until his next visit home. Usually the self-check that runs first should take longer than 2 s, so the timer should win, but it is a race.
- Smallest fix: call `Haunt.Step(True)` from `TM_Main.Leave()`, which runs on the change of place, and in `TM_Home.Wake()` when he is not in the barrow. For the jump, consider `ApplyCrossFade` / `RemoveCrossFade` (vanilla functions). My memory is that they share one slot with other mods' cross-fades, so test that.

## Minor

5. **Sounds reach him in his own bed.** `TM_Haunt.psc:257`. Certain. The quiet circle is 420 units around `TM_BedSpot` (-1500, 2400). The bed itself is at (-1160, 2702), 455 away, and its far side about 570. Lying in bed or standing on the far side, he can hear whispers or a bell after dark; from there the nearest allowed source is 1,450 off. The test stands on `TM_BedSpot`, so it passes. Fix: measure from `H.GreatBed` with 700, or be silent anywhere in zone LQ.
6. **Statues turn once on leaving, then never again that way.** `TM_Haunt.psc:98-100`, `:303`. Likely. When `Leave()` runs he is in another cell, so `GetHeadingAngle(PlayerRef)` compares coordinates of two different spaces. From the same door the answer is the same every time, so after the first turn `to == Facing[i]` and nothing changes. "They like to know where he is" becomes a fixed direction. Fix: when `abAway`, pick one of the other two facings at random.
7. **"Never while somebody is talking to him" does nothing without the voice files.** `TM_Haunt.psc:179`. Certain. `Voice.Speaking()` is always 0 in the default, silent install (`TM_Voice.psc:108-112`), so a far door or a hum can come in the middle of her subtitles. Scenes and moments are covered. Fix: let `Utter` note the time, and have `Tick` skip `Notice()` for about 8 s after it.
8. **A third of the moves cannot be seen, for 7 of the 12 things.** `tools/annex_haunt.py:37`. Certain. Things with two places get `(P * 2)[:3]`, so places 0 and 2 are the same spot; a move between them uses up the event and changes nothing. Fix: for those, let `to` skip a place with the same position, or give them a third place.
9. **Not always "from rooms I'm not in".** `tools/annex_haunt.py:25`, `TM_Haunt.psc:256`. Certain. Four of the 17 sources stand in the great hall and its gallery. By geometry, a sound comes from there about 35% of the time when he sits at the fireside, 24% by the throne, 12% at the long table, 0% in the middle of the hall. "Steps overhead" can also come from the floor below him when he is upstairs. Fix: skip sources whose room is his own (`Folk.RoomOf`), and allow sound 3 only from sources above him.
10. **A door ajar is not rare.** `TM_Haunt.psc:103`. Certain. `RandomInt(0,3) <= Much` is 50% of all homecomings on normal and 75% on strong, always the same one door. Fix: about 1 in 6 and 1 in 3.
11. **Changing the setting changes things in front of him.** `TM_Haunt.psc:396-417`. Certain. Choosing gentle straightens heads, shuts the door and removes the mist at once, wherever he stands. He asked for it, so this is small. Fix: leave heads and door for the next `Leave()`.
12. **The nine high lamps stay on through every raid.** `TM_Haunt.psc:109-113`. Certain. `lit` has `!H.Sw.Shut` (line 375), but `Bell()` never calls `Dress()` and runs before `Sw.Close()`. He cannot see them; it only costs frame time on the nights that need it most. Fix: turn them off in `Bell()`.

## How often things really happen
From `Pause()` (mean 1.05 x t, doubled by day) and `Notice()`. Real time at home, not counting moments, scenes and the supper. These are upper limits: heads and things count as tried, and many tries fail because he can see them or the head already faces that way.

| Setting | After dark | By day |
|---|---|---|
| Gentle | one event every 15.8 min: 3.8 sounds an hour, nothing moves | every 31.5 min: 1.9 sounds an hour |
| Normal | every 7.3 min: 4.9 sounds, 1.6 heads, 1.6 things an hour | every 14.7 min: 2.4, 0.8, 0.8 |
| Strong | every 3.0 min: 12.1 sounds, 4.0 heads, 4.0 things an hour | every 6.0 min: 6.1, 2.0, 2.0 |

Added to this on every exit from the castle: one thing moves (two on strong), a statue in 33% (67%), the door as in 10. Normal seems to fit "slow, distant and rare". Strong after dark, a far sound every five minutes, is the player's own choice but not rare.

## Checked and clean
- **Candles:** state and flame are both saved; no flicker at a boundary (on below 860, off above 1050 or 560 once passed); all out on leaving and at the bell; the bell cannot leave one burning, because from anywhere a raid can be started the nearest one is over 1,200 units off. One he has passed stays dark until he is 1,050 away, by design.
- **Sounds:** all one-shot, no loops, nothing held across a load, never nearer than 1,450 units, output models fade by distance. The missing voices folder is handled.
- **Heads and things:** one place each, by the saved indexes; `Dress()` on every load and every entry puts them right.
- **Odd door:** shut or ajar has the same thin collision against the wall; it cannot trap or block anybody.
- **Air color:** at most about 3 of 255 every 2 s, so no visible step; set at once only on entering or loading.
- **Lights at night:** with the hall's own night switches on, no high lamp overlaps more than one other light (centers and radii only; walls and the six rooms' own lamps not counted).
- **None forms and followers:** no path found in `TM_Haunt` that uses an empty form; followers are not looked at and change nothing. Stools stand off the navmesh in both places.
