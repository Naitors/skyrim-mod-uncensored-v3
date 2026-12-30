VERDICT: merge after fixing 5 things

Branch `frame`, `d14a182..f0dadfe`. Read-only: nothing changed, built or rendered. Numbers come from my own short Python on `build/` (rays against the built meshes, and a copy of the checker's count that reproduces its own worst place exactly: 997,545 / 498).
"Before" pictures of the meshes are the build in the review-fixes worktree, which has the old rooms, meshes and walls; where that branch changed something itself I left it out. For the rooms I put the old `tools/rooms.py` over the same new meshes. Some of my scripts ran longer than the 20 seconds allowed (up to about a minute).
Documented (search summary of the Creation Kit wiki; the page itself was not reachable from here): a thing belongs to the room its pivot is in. My memory: the engine culls by a ball round each shape; what it does with a pivot exactly on a border isn't written down anywhere I know.

## To fix before the merge

**1. Three things on the hall's east wall vanish, one of them just when he uses it.** `tools/rooms.py:10` and `:15-16`.
The hall now ends exactly at its wall face, x = -2168, and the passages through the wall begin there. Whatever hangs on that wall has its pivot at exactly -2168, and `where()` (`rooms.py:21-23`, half-open) gives it to the passage:
- `TM_Board0`, the pegboard (-2168, 2876) -> HL
- `TM_Heights`, the notched plank (-2168, 2386) -> HL
- `TM_Pull0`, the hall's bell pull (-2168, 1475) -> HK

They are drawn only while that passage's opening is in view. Step by step: he walks up to the pegboard to hang something up, looks straight at it from less than about 80 units, the doorway at y 2650..2754 leaves his view, and the board is gone. What hangs on it should stay, in the air, since it hangs a little in front of the wall (not checked). The bell pull is some 580 units from its opening, so close to it it is practically never there.
Measured, stage 3: the board is missing in 593 of 8,520 views from inside the hall, the pull in 165; ruined hall 813 and 180. With the old rooms: 0.
Close to the edge as well, still on the right side by less than 1 unit: `TM_AmendedRef` (-2168.6), the framed lease (-2168.4), two of the wake candles (-2169).
Sure: certain by the mod's own rule for rooms; in the engine a pivot on the plane can fall either way, so likely. Bad: serious (things vanish in sight, and one is for keeping his gear on).
Smallest fix: put the borders 8 units inside the wall: H to x -2160, y 709 and y 2975, and HF, HK, HL, HT, HR, HS, HP, GW, HN, HC, HO to match. Then let `sound()` in `checks/view.py:103` fail for every drawn thing whose pivot lies within 2 units of a border; nothing catches this today. It also helps a headset: a head leaning into that wall is in a passage, or in no room, today.
The same test will show older ones of the same kind: `TM_Pull2`, `TM_Pull4`, `TM_Pull6`, `TM_Pull8`, the fourth arms rack, the duty slate, two tallies. `TM_Pull2` (-2908, 600) counts to the passage GW and stands in the garden.
In the same edit: the lining of the library passage, `tm_hl_000`, is one piece from x -2168 to -1824 with its pivot at -1996, so it belongs to LQ. Seen from the hall at a slant its first 64 units are missing (68 of 8,520 views, 0 before; for example from (-2280, 2407, 109) looking north). Let HL reach to x -1832 and LQ begin there.

**2. `dress.unseen` removes large faces that are plainly visible through a gap.** `tools/dress.py:152-159`.
Each triangle is tried at seven fixed points only (`W`), whatever its size. A large front behind drawers and doors has all seven points covered, so the whole face goes, and the gaps between the drawers look into the piece.
- **Kitchen dresser** (-1824, 2280): the front between its drawers and doors is gone. Slits 3 units high across the full width and 8 units wide between the doors, seen from 122 of 130 random places where a body fits in the kitchen, from 56 units on. Part of what shows there is the back of another face, so one looks right through. Example: eye (-1800, 2100, 118) toward (-1840, 2246, 78).
- **Map table** (-3420, 2300): about 350 square units of holes in the things on it, seen from above.
- **Servants' beds**, for example (-1516, 1896): about 900 square units, seen from 64 of 130 places, from 59 units on.
- **Balcony:** `dress.py:58` takes the floor from the room box, and BA begins at z -3000 since the cliff belongs to it. The eyes are at z -2732..-2550, some 2,700 units under the balcony. So its furniture is judged from below: 523 of a million rays there miss a face that was there before, against 119 in the other rooms.
- The previews can't show any of this: `tools/render.py` draws both sides of every face, the game one.

Sure: certain (rays on the built meshes). Bad: middling; the dresser is something he stands in front of.
Smallest fix: draw the point on the triangle at random each round instead of from seven; never drop a triangle over about 200 square units unless it was tried at one point per 10 square units; give BA its real box (x -4248..-3896, y 1092..1692, z 8..190). **And add `unseen`, `lots` and `part` to the list in `stamp()` (`dress.py:234`)**: they are not in it, so a corrected `unseen` would rebuild nothing and the old holes would stay.

**3. A third of the hall's floor, the gallery's floor and most of its walls now hang on a stage switch.** `tools/shell.py:365-366`, `data/walls-joined.json`, `src/papyrus/TM_Castle.psc:203-214`.
`fewer()` puts the always-there piece into both the ruined copy and the mended copy, collision included. Before, only bits of rubble and two pillars were switched. Now these solids are:
- the ground floor x -3848..-3288, y 717..2967 (`tm_h_010_s0`, `tm_h_020_s123`)
- the gallery floor along both long sides (`tm_h_001_*`, `tm_h_011_*`, `tm_h_031_*`, `tm_h_201_s123`, `tm_h_211_s123`, `tm_h_231_s0`)
- most of the walls above it, and part of the ones below

`Put()` works through the switches in the order s0, s1, s2, s3, s01, s12, s23, s123. So going from the first stage to the second it first takes the old floor away and lays the new one seven calls later. In between there is no floor and no wall there. How long isn't documented; from memory at least several frames, more with many scripts.
Two ways into it:
- *He walks into the barrow* (`TM_Home.psc:210`): it waits only for him to be out of the hall. The people and the loose tableware there are loaded and have nothing under them for that moment. Somebody can end up under the floor.
- *He sleeps in the hall* (`TM_PlayerAlias.psc:53-57`, no `InHall()` there): `TM_CampBed` stands in it while the bedchamber is shut (`TM_Home.psc:651`), and any two rooms are enough for the second stage. He wakes up while walls and gallery blink round him. His own bed stands on `tm_h_220`, which is always on, so he doesn't fall.

It happens once in a game. A raid leaves these switches alone (`stay`, `house_layout.py:150`), so no wall ever goes with the bell: clean.
Sure: certain that floor and walls are switched in that order; likely that it is long enough to matter. Bad: middling to serious (a person under the floor, something sudden in sight).
Smallest fix: in `fewer()` leave `base.col` in a piece of its own that is always on (no shapes, no draw call), and move only the drawing into the two copies. And let `Put()` go round twice: first everything that goes on, then everything that goes off. The two copies are the same where they overlap, so a moment with both does no harm.

**4. The view limits are not met yet, by the branch's own rule.** `checks/view.py:83-88`, `tools/dress.py:318`.
- The checker stands on a grid plus a few corner places. A body fits closer to the corners. In the hall's north-west corner, ground floor, looking south-east and up 28 degrees: at (-3712, 2918) **1,039,186 triangles / 522 draw calls**, at (-3821, 2920) 1,045,584 / 521, by its own count.
- A planter was added at (-3794, 2913). That is a fair way to keep him out of a corner, but it stands on the spot that was the worst before, and the checker can no longer stand there; a head leaning over it can.
- Counted with balls round each shape, which `reviews/frame.md:130` asked for and calls the change to make in the checker: **1,074,054 / 542** at worst, and 97 of 2,880 views in that corner over. The south-west corner: none over. This was not built, and `PROGRESS.md` doesn't say so.
- Left out although it is usually there in the hall: supper and the things for it, the notched plank, the framed lease, `TM_AmendedRef`, and eight invisible voice markers with one draw each. With them the checker's own worst place is 1,001,480 / **513**. Also never counted: the twelve wake flames, the mist in the hall, the crate, the candles on the order. (An older gap, but 498 leaves no room for it.)
- Not a problem although also not built: 120 weapons in the armoury. My estimate for that room is about 631,000 / 364.

Sure: certain for the count, likely for the balls. Bad: middling (a few views 4 to 7 percent over; no crash in it).
Smallest fix: sample all corners of both floors every 20 units wherever a body fits; use balls; add the things above; then take out some 75,000 triangles and 45 draw calls more in what is seen from the north-west corner. If that costs too much that is visible, tell the player the real number instead.

**5. From the balcony one looks through the hall's west wall, and what shows through now comes and goes.** `tools/rooms.py:32-34`.
The wall has no outside face (older fault, the same in the earlier build): 5 percent of all rays from the balcony meet the back of the hall's inner wall and go on into the hall. Until now one large portal always drew the whole hall behind it. Now there is one portal per window, so vault, walls and furniture appear and vanish in the wall as he turns his head. In one view, from (-3988, 1550, 64) looking east, a fifth of the whole picture should show one lot of the hall's furniture (`d_hw2_s23`) and doesn't.
Sure: certain for the missing face, likely for what it looks like. Bad: serious on the balcony, nowhere else.
Smallest fix: one flat outer wall with the openings cut out, in room BA. One draw call.

## Smaller, may wait

**6. Checks that got looser** (none hides a fault that I found):
- `checks/solid.py:180`: a lantern may hang 6 units from the wall instead of 3.2. Move the lantern instead.
- `checks/solid.py:187`, `okpair`: anything at all may now stand inside `floorbath`, `hoard5`, `svlectern_rota` and `svbed_nap*`. Name the pairs that are meant.
- `checks/solid.py:189`: two melted pieces of the same room are no longer compared, because `checks/full.py` does it thing by thing. That is right, but `full.py` hasn't been run on this branch since.
- `checks/glow.py:28` leaves `tm_h_001_s3` out by name. Today it holds nothing but the night sky, which shines by itself (checked). Ask for the texture instead of the name.
- `checks/glow.py:34`: a switched piece is skipped in "the raid", because that state has no stage in it. Since point 3 this is most of the hall. Counted by hand: at most 1 light there in a raid, so nothing is wrong today. Give the raid each of the four stages.
- `never()` in `solid.py` (no stage has both things) is a proper correction. The other changes in `view.py` and `where.py` make the count stricter.

**7. Still to run on this branch:** walk, tone, castle, full, as `PROGRESS.md:38` says. Every commit on it is marked unfinished.

**8. The end corner of the way behind the cellar** (`tm_q2_000`) vanishes when one looks into it from Q2b, for example from (-2461, 3943, 111) looking north-west. The same with the old rooms. Fix: Q2 to y 4030, Q2b from x -2500.

**9. A person's cost is still a guess** (30,000 / 10), as `PROGRESS.md` says openly. With 498 of 500 used, one draw call more per person puts the worst view over as soon as three are in it. `tools/look.py cost` has to be read on the real PC before anybody promises the number.

## What the player asked for

**10. Knives and forks can no longer be picked up.** He asked for Skyrim's own silver, and for things that stay put until he touches them and can't be farmed. Plates, bowls, cups, jugs, platters and candlesticks are still loose and still Skyrim's own. The cutlery is now plain steel and part of the table. It can't be farmed, but it isn't what he asked for: tell him, or leave the cutlery loose at the places nearest to his own seat.
**11. Plainer to look at, worth one line to him:** two fires instead of three in the great hearth; simpler chandeliers and candelabra in the hall; fewer leaves on the garden's trellises and railings (already listed under "To be seen").

## Clean

- Rooms: no gap between them (apart from an older strip of 4 units at x -444, y 864..884), nothing drawn that is in no room, no light that changed its room. Gallery, stair, raised rooms and looking through two doorways: nothing new besides 1 and 5. People in a doorway stand in a passage that is a room of its own.
- `WIDE` 4 instead of 16: every portal is still 4 units larger than its opening on all sides. Enough by geometry; it should cover both eyes of a headset (not provable here). If something flickers at a door frame in the game, 8 is the first thing to try.
- Lights: no wall piece is reached by more than three at any stage, by day or by night, the joined ones included.
- `meshlib.lean`: surface and texture position stay together, rims of the walls are locked, collision comes from the mesh before it is simplified. No swimming textures, no wrong collision.
- The four stages are all still there; s12 to s3 only changes how things look.
- No adult content, nobody's clothes touched, raids unchanged.
