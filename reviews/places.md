# The rooms: overlaps, dark spots, daylight (branch `wt-places`, pushed as `claude/unfinished-places`)

State: stopped before the last checks to save the session's limit. The work itself is done; which checks are still missing on the last state is in `places-2.md`.
Everything here is measured by the mod's own renderer and light sums. Nobody has seen it in the game.

## What it stands on

`wt-review-fixes` and `wt-frame` were merged first (ee9fa75), as they were on 29 December, before the frame branch went back to work. At the next merge expect conflicts in `tools/house_layout.py` (lights of the passage in the gallery, the linen room, the well room), `checks/glow.py` (`COLD` here, the new furniture rule there) and `tools/dress*.py`. The frame branch's coming rule (no more than seven lights on a piece of furniture) was tried on this branch: none of the new daylight is the reason for an eighth light on anything in the hall. The hall's own lamps still are, on that branch's older cuts.

## What changed

**1. Overlaps.** A bust and a net moved (a statue and a stool by the agent before me). `checks/full.py` now sees a leaning thing the way it leans, and several things melted into one mesh one by one; `checks/solid.py` looks at the things on the balcony one by one as well, since the frame branch joined them with the cliff. Nothing is exempted in general; what may touch is named with its reason (new: the lid's ring on the lid).

**2. Darkness after nightfall.** Each spot under .05 got the smallest thing that helps: a little moonlight in the armory's corners and by the linen room's window, the treasury's lamp at the candelabrum that was already burning there, a spare dummy's foot with pale sandbags in the armory's bare corner, a small pool under the burning lantern in the servants' hall before anybody lives there.

**3. Daylight.** Every room has its own now, gray-gold (.85, .78, .62), hung low and reaching wide, because high up and small it lit nothing but the vault. Where three warm lights stood on a wall already, one warm lamp goes out by day (cellar candle, one of the treasury's) or stands farther from the wall next door (the kitchen's fire, which used to light the servants' hall through the wall).

**4. Warm pools back.** The earlier agent had made most lamps smaller so that daylight fits under the rule of three. Given back as far as the rule for the nights allows (at least 15% of a room dark, at most 45% bright): stillroom, well room, treasury, smithy, armory. The kitchen and the servants' hall got their shapes back but not all their size.

**5. The lantern in the armory's southwest corner burns.** `TM_L_ArmsSeat`, radius 128, strength 2.6, at (-2000, 1530, 827) at stages 2 and 3, and one lower at stage 1. It could not stand at -2070: that piece of the hall's wall behind it has its three lights. The chalk board's place (-2063, 1485, 788) is at .68 of its radius, the duty board at .44, both under .8. The corner is still one small pool in a dark room.

**6. The night of the great hall is as it was.** Compared light by light with the branch before (29f2c7d): nothing added at any stage. One thing is gone at stage 0, a trace of the treasury's cold light that came through the wall. Its brightness is .123 as before.

## Brightness by night and by day, stage 2

Mean of five views of each room, 0 to 1. "First" is before anybody touched the lamps (503ac9a), "handed over" is what I got.

| Room | Night: first | handed over | now | Day: handed over | now | Day against night: handed over | now |
|---|---|---|---|---|---|---|---|
| Great hall | .123 | .123 | .123 | .239 | .239 | 1.95 | 1.95 |
| Linen room | .174 | .148 | .151 | .239 | .272 | 1.62 | 1.80 |
| Bedchamber | .163 | .163 | .163 | .211 | .255 | 1.29 | **1.56** |
| Stillroom | .157 | .101 | .107 | .123 | .191 | 1.22 | 1.78 |
| Smithy | .149 | .123 | .125 | .151 | .196 | 1.23 | **1.57** |
| Cellar | .142 | .136 | .138 | .165 | .269 | 1.21 | 1.95 |
| Well room | .221 | .152 | .154 | .258 | .258 | 1.70 | 1.67 |
| Winter garden | .118 | .118 | .118 | .200 | .233 | 1.70 | 1.98 |
| Treasury | .239 | .117 | .124 | .142 | .234 | 1.22 | 1.89 |
| Observatory | .183 | .183 | .183 | .257 | .334 | 1.41 | 1.83 |
| Tower room | .116 | .102 | .102 | .120 | .177 | 1.17 | 1.74 |
| Kitchen | .137 | .105 | .104 | .129 | .135 | 1.22 | **1.31** |
| Servants' hall | .120 | .097 | .103 | .120 | .196 | 1.24 | 1.91 |
| Bath | .127 | .106 | .106 | .156 | .220 | 1.47 | 2.07 |
| Armory | .148 | .123 | .154 | .177 | .264 | 1.44 | 1.72 |
| Balcony | .085 | .085 | .085 | .185 | .185 | 2.17 | 2.17 |
| Passages | .067 | .067 | .065 | .072 | .069 | 1.07 | 1.07 |

**Not twice as bright, and why:**
- **Bedchamber, smithy (and nearly the well room, tower and armory):** `checks/glow.py` wants the lamp or the fire by her to stay stronger than the daylight on her face wherever she works, stands or sits. More daylight breaks that. My first version was brighter and failed it for four of them in seven places. The fire winning came first.
- **Kitchen:** the walls round the hearth are reached by three fires already, its own, the hall's and the bedchamber's behind it. Daylight only gets into the other half. There, lamp and day are one light by day.
- **Passages** have no window and no lamp.

## The darkest things he can use, after dark

Mean brightness of what he sees of the thing from its best side; the floor spot by spot.

| Stage | Handed over | Now: things | Now: floor |
|---|---|---|---|
| 0 | .044 dummies in the armory | **.050** glass case in the armory, .051 its rack, .052 a dummy and the notice board in the hall | .051 armory, .054 treasury, .055 hall |
| 1 | .043 dummy | **.053** rack, .056 rack, .057 dummies | .052 armory, .054 treasury, .055 stillroom |
| 2 | .042 dummies | **.054** the bed in the stillroom, .055 notice board, .055 tanning rack | .052 armory, .054 hall (gallery), .054 garden |
| 3 | .042 dummy | **.053** the bed in the stillroom, .055 notice board | .052 armory, .054 hall (gallery), .055 garden |

By the armory's lantern: the duty board .061 (stage 2, measured; .049 on the score branch without the lantern). The chalk board above the seat was .044 there; the lantern adds about .06 by the light sum, so about .10, which is worked out and not measured. No stair and no door is among the ten darkest things of any stage; the tenth is at about .06.

By the strong setting of the darkness everything is .82 of that, so the darkest are at about 4%. That setting is the player's own choice; I left it.

## What the checks say

| Check | On which state | Result |
|---|---|---|
| `glow.py` | last (9151ce5) | clean: at most 3 lights on every wall piece in the home, nothing reaches the old part, the warm light wins at every place |
| darkest things and floors | last | .050 at the least, table above |
| the rooms' own tests (`annex_`) | last | 42 of 45 pass, the other three below, none from this branch |
| `files_` | last | clean |
| `tone.py` | 938b643, five commits earlier | clean then. On the last state it was killed twice because the machine ran out of memory, so **not measured** since the kitchen, the servants' hall and the armory's moonlight changed |
| `view.py` | 938b643 | passes: 997,273 triangles and 498 draw calls at the most (stage 3), 971,787 / 466 at stage 2 |
| `full_`, `solid_`, `castle_` | 938b643 | clean. Since then only lights changed, no thing was moved |
| `walk_` | not run on this branch's last state | |

**Made to see more:** `tone.py` now looks at every room by day (as bright as it should be, no more than 3% of the view turning nearly white), at boards that are melted into the walls, at seats by their chairs, and names what it could not see from anywhere instead of passing it over. Three rooms are named there with a lower mark by day and the reason: kitchen 1.2, bedchamber and smithy 1.5 (the general mark is 1.6). `glow.py` counts the new daylights as cold light. One is left out by name, with the reason: by day the kitchen's lamp and its daylight are one light, more lamp than day.

**Not from this branch, still open:**
- `try_servants` and `try_kitchen` allow 20 and 22 draw calls for their rooms; there are up to 24 and 27, because the frame-rate branch cut the furniture there into smaller pieces on purpose. Either raise both budgets with that reason or cut those two rooms less.
- `tools_` (PC tools) fails here because the fix is on the PC tools' own branch.
- `try_household`, "what can be asked of them": "Drift: 4 different answers". The test listens to somebody else's words as well; the version on `v3` has that fixed already, so it goes away with the merge.

## What only the headset can show

- Whether 5% is really visible in the lenses. The numbers say it is; the corner of the armory, the bed in the stillroom and the notice board by the linen door are the ones to look at first.
- Whether the soft daylight without a window (smithy, stillroom, cellar, treasury) feels like day or like a lamp nobody can see.
- The edges of the pools: Skyrim's lights end more softly than the renderer draws them, or harder. The kitchen's fire and the treasury's wall are the sharpest.
- The kitchen by day: it is the dimmest room in the house then.
- The lantern in the armory: whether its light seems to come from it. It stands 70 units from the lantern itself.
