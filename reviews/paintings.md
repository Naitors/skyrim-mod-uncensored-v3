# The twelve paintings

All twelve are finished. Seven had been finished by their painters; I looked at those as a stranger and reworked all seven. The other five I finished myself, so nobody else has judged them yet. Every state was rendered twice in fresh processes: same picture byte for byte, 6 to 43 seconds on one core (limit 60). The code, a picture and a short report for each are in `reviews/paint/`; the pictures at 680 x 500 or 500 x 680 are in `/tmp/claude-0/s/307969720112/scratchpad/paint/<name>/final.png` (further states `final_1.png` and on), and all twelve side by side in `/tmp/claude-0/s/307969720112/scratchpad/paint/sheet/s2.png` (by one candle: `s2_night.png`, thumbnails: `tiny.png`).

**The rules, checked:** averages .22 to .35 (allowed .20 to .40); brighter than .55 from 6.1 % up (at least 5 %); darker than .05 at most 0.02 % (under 15 %). Titles at most 27 characters. No faces, no figure close by, lettering only on the map. A person is in two pictures only, both far off, hooded and from behind: the walker on the ice in the castle, and the dark shape in the second state of the forest.

**As a set:** the two pairs that were too alike now differ. The pack ice has a rose and violet sky and no longer shares its bone and green with the storm; the shadowed figure in the doorway picture is gone, so only the throne lives from a shadow on the floor. Castle and stag still share a golden evening, one wide and far, one tall and near. Nine of the frames were 'black and gold'; there are now three of each kind, which changes only the `FRAME` line.

| Picture | Title | Frame | Format | States | Average | Over .55 | Grade |
|---|---|---|---|---|---|---|---|
| castle | The House, Late in the Day | gilded | landscape | 4 | .331 / .330 / .330 / .341 | 10.8 / 10.4 / 10.5 / 11.4 % | 8 |
| iceship | Fast in the Ice | black and gold | landscape | 1 | .327 | 8.9 % | 8 |
| longtable | After Supper | carved oak | landscape | 2 | .224 / .223 | 6.1 / 6.1 % | 8 |
| stag | Last Light, Early Snow | carved oak | portrait | 1 | .316 | 13.6 % | 7.5 |
| winterforest | The Track in the Forest | plain worn | portrait | 2 | .303 / .303 | 6.3 / 6.3 % | 9 |
| aurora | The Lights Over the Fjord | gilded | portrait | 1 | .285 | 8.0 % | 8.5 |
| constellations | The Night Sky, Cleaned Once | black and gold | portrait | 1 | .265 | 7.0 % | 8.5 |
| emptythrone | The Seat, Lately Vacated | black and gold | portrait | 1 | .270 | 7.1 % | 8 |
| frozensea | The Sea, Closed for Winter | carved oak | landscape | 1 | .318 | 8.5 % | 8 |
| northmap | The North, as far as known | plain worn | landscape | 1 | .351 | 21.6 % | 8.5 |
| ownchoice | Nobody at the Door | plain worn | portrait | 1 | .304 | 7.6 % | 8 |
| stormsea | Heavy Weather off the Point | gilded | landscape | 1 | .266 | 6.9 % | 9 |

## castle: "The House, Late in the Day"

The castle on its rock above the frozen water, at sundown, seen four times from the same place: a ruin; roofed, with scaffolding; restored and lit; enchanted, with a pale green-blue light about it. One hooded walker far off on the ice, from behind, about 14 pixels tall at half size.

- **Frame, format, states:** gilded; landscape, 1360 x 1000; 4.
- **Numbers:** means .331 / .330 / .330 / .341; brighter than .55: 10.8 / 10.4 / 10.5 / 11.4 %; darker than .05: 0 %; 8 to 17 s.
- **What I changed:** Finished from a stopped state. Towers of the ruin redrawn as broken heads; scaffold stouter, with lit planks and wind cloths; a hoist that looked like a gallows became a slanting crane; a standing stone that read as a hooded figure became low fallen stones; stiff strokes along the cliff shortened; enchanted glow on the ice dulled by a third; varnish and cracks a little stronger.
- **Grade: 8 of 10.** Weakest point: The snow along the top of the cliff is a row of short marks. The cracks are the plainest of the twelve.

## iceship: "Fast in the Ice"

A three-masted ship caught in the ice at night, heeled over, a lantern burning at the stern; a ladder down, boxes on the snow, one line of footprints leading out of the picture. Nobody in sight.

- **Frame, format, states:** black and gold; landscape, 1360 x 1000; 1.
- **Numbers:** mean .327; brighter than .55: 8.9 %; darker than .05: 0 %; 30 s.
- **What I changed:** Finished from a stopped state. An open crack leads from the lower left to the ship; larger plates of ice against the hull; calmer snow in front; sky strokes blended; sides of the ice blue-green and lit. A carving on the stern that could be taken for a small winged figure became a round rosette.
- **Grade: 8 of 10.** Weakest point: The far masts are a little thin for their height. The footprints are rather even.

## longtable: "After Supper"

The end of a long table after supper: a candle, bread, a pewter jug, cheese, apples, a cloth, a knife over the edge. Second state: the candle has burned down by a finger, and nothing else has changed.

- **Frame, format, states:** carved oak; landscape, 1360 x 1000; 2.
- **Numbers:** means .224 / .223; brighter than .55: 6.1 / 6.1 %; darker than .05: 0 %; 24 to 33 s.
- **What I changed:** Finished from a stopped state. The second state used to lose an apple; now only the candle, its flame and its light differ. Jug handle redrawn; the knife, which looked half melted, repainted with an edge, a collar, two pins and a cap; midnight blue in the far dark; cracks finer.
- **Grade: 8 of 10.** Weakest point: The dark front of the table is a plain band. The darkest of the twelve on average (.22, floor .20).

## stag: "Last Light, Early Snow"

A stag standing in the first snow at the edge of a wood, evening light behind head and antlers.

- **Frame, format, states:** carved oak; portrait, 1000 x 1360; 1.
- **Numbers:** mean .316; brighter than .55: 13.6 %; darker than .05: 0 %; 32 s.
- **What I changed:** Finished from a stopped state (the copy marked 'maybe newer' only had two more firs; `stag.py` was the better one, and has them now). Tree line lowered and misty; the tree behind the neck removed; thighs and hocks redrawn; shorter ear; coat darker and less red; breath as thin air; feet sunk in the snow; a few flakes.
- **Grade: 7.5 of 10.** Weakest point: The body is smooth beside the trees, and the front legs stand a little stiffly.

## winterforest: "The Track in the Forest"

A snowed-in track between firs and birches, one line of footprints going toward a pale light. Second state: far down the track there is something dark, about 28 pixels high at half size, that may be a hooded walker seen from behind, or a stump.

- **Frame, format, states:** plain worn; portrait, 1000 x 1360; 2.
- **Numbers:** means .303 / .303; brighter than .55: 6.3 / 6.3 %; darker than .05: 0 %; 30 to 36 s.
- **What I changed:** Finished from a stopped state (the `w8` copy was the better one, and is now `winterforest.py`). A herringbone in the snow removed; the far shape made softer and less certain; brush marks cropped, so it runs an eighth faster with the same picture. Between the two states only a patch of about 35 x 80 pixels (full size) differs.
- **Grade: 9 of 10.** Weakest point: The snow on the branches is laid in marks of much the same size.

## aurora: "The Lights Over the Fjord"

The northern lights in tired green and dusty violet over black water between two snowy shoulders of rock; one broken standing stone on the near shore, some dry grass.

- **Frame, format, states:** gilded; portrait, 1000 x 1360; 1.
- **Numbers:** mean .285; brighter than .55: 8.0 %; darker than .05: 0 %; 24 s.
- **What I changed:** Second look: the night sky was crossed by hard strokes in every direction, now one quiet sweep. The stone's lit side looked like glass against the water, now it is stone. The empty brown snow in front is colder and combed into low ridges by the wind, with grass standing out of it.
- **Grade: 8.5 of 10.** Weakest point: Close up, the finest rays still look a little combed.

## constellations: "The Night Sky, Cleaned Once"

An old chart of the night sky in a ring of cloud: tower, ship, wolf, key, serpent, cup and anvil in chalk and gold leaf, seven moons below, one side wiped too clean long ago. Every pattern is invented.

- **Frame, format, states:** black and gold; portrait, 1000 x 1360; 1.
- **Numbers:** mean .265; brighter than .55: 7.0 %; darker than .05: 0 %; 26 s.
- **What I changed:** Second look: the wolf, which could be taken for a fox, redrawn with a heavy neck, longer legs and a hanging tail. The dead dark cloud in the bottom fifth now takes light from the row of moons.
- **Grade: 8.5 of 10.** Weakest point: The chalk is firmer than such chalk would be, on purpose, so that it holds from across a hall.

## emptythrone: "The Seat, Lately Vacated"

An empty throne of black oak and tarnished gold on three worn steps, in the light of a window outside the picture; a faded red cloth over one arm.

- **Frame, format, states:** black and gold; portrait, 1000 x 1360; 1.
- **Numbers:** mean .270; brighter than .55: 7.1 %; darker than .05: 0 %; 16 s.
- **What I changed:** Second look: the end of the throne's shadow on the floor looked like a claw or a hand; its small parts now melt away as they would over that distance. The throne has more light and the floor less; the red is more faded; the blue hangings can be read; cracks quieter.
- **Grade: 8 of 10.** Weakest point: The pool of light on the floor is still a little stronger than the throne.

## frozensea: "The Sea, Closed for Winter"

A long ridge of broken pack ice beside a black lead of open water, one strip of light on the horizon. No land, no ship, nobody.

- **Frame, format, states:** carved oak; landscape, 1360 x 1000; 1.
- **Numbers:** mean .318; brighter than .55: 8.5 %; darker than .05: 0 %; 18 s.
- **What I changed:** Second look: the near ice was crisp and gray like cut stone; its edges are softer now, its breaks greener, with healed cracks inside and wind ridges in the snow. The plain bone sky became dusty rose and violet, so that the picture no longer shares its colors with the storm.
- **Grade: 8 of 10.** Weakest point: The black water at the lower middle is large and quiet.

## northmap: "The North, as far as known"

An old chart of the northern sea: a brown coast, a dark sea with ships and a long back that shows four times, and white where nobody knows more. The only picture with lettering.

- **Frame, format, states:** plain worn; landscape, 1360 x 1000; 1.
- **Numbers:** mean .351; brighter than .55: 21.6 %; darker than .05: 0 %; 12 s.
- **What I changed:** Second look: the ice looked like a mosaic; its seams now run from hair-thin to open water. The undersides of the clouds are lighter, the back in the water and the dotted course easier to find, and the land behind the name darker so that the name can be read.
- **Grade: 8.5 of 10.** Weakest point: By far the lightest of the twelve: hang it where nothing dark needs the eye beside it.

## ownchoice: "Nobody at the Door"

A dark front room, an arch, a red curtain held aside at the height of a hand by nobody, and a lamplit room behind it. The front door stands open at the viewer's back: moonlight and snow have come in over the flags, and no foot has marked the snow.

- **Frame, format, states:** plain worn; portrait, 1000 x 1360; 1.
- **Numbers:** mean .304; brighter than .55: 7.6 %; darker than .05: 0 %; 24 s.
- **What I changed:** Second look: this was the weakest and is largely new. The big shadow of a person on the floor is gone (it could be read as a figure up close, and also as a bottle). New: the blown-in snow, the moonlight from the door, dressed stone in the walls, the candle ring, a bench in the far room; the study is made at full size, so that edges are drawn and not blurred.
- **Grade: 8 of 10.** Weakest point: The strokes in the bright far room are more even than in the front.

## stormsea: "Heavy Weather off the Point"

One great wave against a break of sulfur light under a wall of cloud, a second sea crossing in front of it, a cliff with surf going up its foot, and on the farther headland a very small fire. No ship.

- **Frame, format, states:** gilded; landscape, 1360 x 1000; 1.
- **Numbers:** mean .266; brighter than .55: 6.9 %; darker than .05: 0 %; 15 s.
- **What I changed:** Second look: every hair of the brush ended square, so the crests looked like combs; now each runs dry and thin, and the falling water falls. The light through the shoulder of the wave is green instead of khaki; the tangle of foam at the bottom is quieter; the lights are stronger (it was at 5.2 to 5.5 %, barely inside the rule).
- **Grade: 9 of 10.** Weakest point: The cloud is broad and soft beside the water.

## Second round

After the review in `fable-paintings.md`, four pictures came back and were reworked: aurora, frozensea, ownchoice, stag. The other eight are untouched. The numbers, changes and grades above for these four are from the first round; the ones here count. The grades are mine, so a fresh eye still has to confirm them. Each was rendered at least twice in fresh processes with the same picture byte for byte, in 21 to 34 seconds on the busy machine (limit 45). All four use one new way of drawing cracks: a few run far, others leave them and stop where they meet one, so the cells differ widely in size.

| Picture | Average | Over .55 | Under .05 | Grade |
|---|---|---|---|---|
| aurora | .306 | 9.0 % | 0 % | 8.5 |
| frozensea | .342 | 10.2 % | 0 % | 8.5 |
| ownchoice | .305 | 9.0 % | 0 % | 8.5 |
| stag | .325 | 14.3 % | 0 % | 9 |

- **aurora:** The lights are new: folded curtains whose rays all lean toward one point, uneven in length and strength, with a soft violet lower edge and no steps. The reflection is broken by the slope of the water, so the plaid is gone. Snow on the ledges of the left mountain, one crack in the stone instead of crossed marks. *Still weak:* the snow in front is plain.
- **frozensea:** All the ice is new: rounded, chipped blocks with snow lying on them, a few big quiet sheets over many small pieces, one light from the horizon on the edges, in the thin ice and as a long broken streak on the water. *Still weak:* the far pack at the right is small and a little busy.
- **ownchoice:** New masonry with courses and stones of uneven size, thin broken joints, soot toward the top. The moonlight is one open door without bars. The chair is turned a little and throws its shadow over the snow and up the wall. The snow is a drift with a cool crest and a warm lee side, and thins out into grains without an outline. *Still weak:* the dark wall over the passage is plain, and the curtain is smoother than the stone.
- **stag:** The animal is drawn anew from the lengths of a stag's bones, turned a little toward us and painted along the lie of his coat. Knees and hocks are clear, the chest is deep, the belly drawn up, one foreleg stands forward. Each antler is one beam with single, tapering, pale-tipped tines, about half as wide as the body is long. The breath starts at the nostril. The line of tracks is gone. *Still weak:* the lower legs are plain beside the coat, and the snow in front is quiet.

Seen among the other eight, by daylight, by one candle and in gray, the four hold their place and none repeats another. Castle and stag still share a golden evening.
