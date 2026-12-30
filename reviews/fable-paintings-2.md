# The four that went back: a second fresh look

Reviewer: a fresh one, who painted none of them and did not write the first review. I changed no picture and no code and committed nothing. This file is the only thing I wrote in the repository.

## Verdict

**HANG (4):** aurora, frozensea, ownchoice, stag. Nothing goes back.

| Picture | First review | Painter's grade now | My grade | Verdict | Weakest point left |
|---|---|---|---|---|---|
| frozensea | 6.5 | 8.5 | 8.5 | HANG | long hair-like strokes on the two biggest sheets |
| aurora | 7 | 8.5 | 8 | HANG | a faint rest of squares in the reflection, left half of the water |
| ownchoice | 7 | 8.5 | 8 | HANG | still a little of the built model under the paint; flakes are tiny bars |
| stag | 7 | 9 | 8 | HANG | lower legs are smooth tubes, hooves cut off flat at the snow |

**frozensea and "The Sea of Ice":** not a copy. It shares the subject and one shape, no more. Details below.

## How I looked

- Rendered all four from their code at full size (1000 x 1360, frozensea 1360 x 1000), 24 to 29 seconds each, two at a time, into the scratchpad. Scaled down, each matches the picture in the repository (mean difference under 3 of 255), so the code and the pictures belong together.
- Each one whole at full size, then in four or five crops enlarged twice (18 crops).
- Each one dimmed to about a third and tinted warm, as by one candle.
- One contact sheet of all twelve, the four new ones beside the eight that passed, by day and by candle.
- I looked first and read the painter's notes afterwards.

Positions are in full-size pixels, x from the left, y from the top.

## The set of twelve

- The four hold their place beside the eight. None is brighter, cleaner or more coloured than its neighbours, and all four can be read by the candle. Ownchoice and stag are the easiest to read at night, aurora the hardest (the shore and the stone sink, the lights stay).
- No two alike. The nearest pairs are still frozensea and stormsea (a sea with one light strip at the horizon), kept apart by the rose sky and the still ice; and castle and stag (golden evening), one wide and far, one tall and near. Do not hang either pair side by side.
- The new cracks (some long, some short, cells of very different size) look better than the old net on the other eight. In frozensea they now cross the ice too, faintly.
- Rules: no face, no figure in any of the four. No lettering. Nothing that tells the story ahead. No shape that reads as a body.
- A note on the files, not on the pictures: `reviews/paint/stag_v8_maybe_newer.py` is older than `stag.py` (13:39 against 18:26) and is not the picture in `stag.jpg`. The same holds for `winterforest_w8_maybe_newer.py`. Whoever builds the texture sheets should take `stag.py` and `winterforest.py`.

---

## frozensea: 8.5, HANG

**What the first review asked, and what I see:**
1. *Ice like a low-polygon model:* gone. The blocks are rounded and chipped, the edges wander, the tone changes inside each face, snow lies on the upward faces, and a thin warm line runs along the edges that face the light (best at x 560 to 720, y 330 to 470).
2. *Nothing for the eye to rest on:* gone. The open lead runs from the lower right to the bright strip at the horizon, and the broken streak of light on it pulls the eye in. This is now the point of the picture.
3. *Even black water, floes like soft rectangles:* gone. The floes have a lit top, a dark waterline and a short reflection, the water has ripples.
4. *Cracks only in the sky:* gone.

**New faults? Small ones only:**
- The two biggest sheets (x 200 to 620, y 140 to 480) are painted with long, fine, parallel strokes that read a little like fur at twice enlargement. From arm's length it reads as brushed paint. If the file is ever open again: shorter, broader strokes there (the stroke length handed to `lay_strokes` for the large faces, near line 657 onward in `paint`).
- The glints on the water are level dashes with slightly square ends (x 800 to 950, y 380 to 520; `water_paint`, lines 517 to 526). Hardly seen at true size.
- Light: one source, low at the horizon on the right. Lit edges, the green shine through thin ice and the streak all agree with it. Nothing impossible.
- No repeated pattern found, no stair steps on the ice.

**Is it too close to Caspar David Friedrich's "The Sea of Ice"?** No.

*Alike:*
- The subject: sea ice broken and pushed up into leaning slabs, with nobody there.
- One shape: a big flat sheet at the top of the pile that leans and ends in a point toward the upper left (x 180 to 420, y 130 to 330). That one sheet is the nearest echo.
- A cold, quiet mood.

*Different:*
- Friedrich builds one pyramid in the middle of the picture, with a second ice hill behind it. Here a ridge runs along the left and falls away into depth, and the right half is open water and flat pack.
- Friedrich has a wrecked ship crushed in the ice; that wreck is the meaning of his picture. Here there is no ship and no sign of people.
- Friedrich has no open water and no path of light. Here the lead and the streak of light are the main idea.
- Friedrich's foreground is brown and ochre slabs laid like steps, his ice is pale blue-grey, his sky a clear cold blue. Here the ice is bottle green with white snow on top, and the sky is overcast rose and violet with one warm strip.
- Friedrich's light is a flat, cold day. Here it is the last low light from behind the ridge, catching edges.

A pressure ridge is what frozen sea looks like; nobody owns it. Somebody who knows the Friedrich may think of it for a moment at the top sheet and will then see a different picture. If the maker wants to be still safer, turning that one top sheet so its point leans right, or breaking the point off, would remove the echo (the big sheets are placed in `lay_ice`, line 291). I do not ask for it.

## aurora: 8, HANG

**What the first review asked, and what I see:**
1. *Reflection a plaid of bars:* mostly gone. The reflection is now soft upright light, drawn out downward and cut by level ripples. A faint rest is left: in the left half of the water (x 80 to 350, y 960 to 1120) the dark and light patches still have squarish, level-and-upright outlines, like a blurred mosaic, and just left of the stone (x 480 to 580, y 1000 to 1120) thin upright lines cross thin level ones. It no longer reads as a broken screen, and by the candle it is not seen at all. It is the weakest place of the picture.
2. *Rays upright, parallel and stepped:* gone. The rays lean toward one point, differ in length and strength, and I find no steps at twice enlargement. The folded curtains are the best thing in the picture.
3. *Left mountain a flat lump:* gone. It has snow ledges and bare rock like the right one.
4. *Plus sign on the stone:* gone. One slanting crack and a little snow on the edge.

**New faults? Small ones only:**
- The violet lies in round blots inside the curtains (x 200 to 420, y 400 to 640; x 520 to 760, y 620 to 740) instead of only along their lower edge. It reads as a second, farther fold, which is fair, but two of the blots are a little like stains.
- The snow in front is plain, as the painter says. The stone and the dry grass carry it.

**If the file is ever open again (not needed for hanging):** in the water section of `paint` (lines 404 to 465 of `aurora.py`), the sky is sampled row by row with a shift per row; let the shift change smoothly along x as well as y, or blur the sampled picture a little more across before the ripples are laid, so that no patch ends on a straight upright edge.

## ownchoice: 8, HANG

**What the first review asked, and what I see:**
1. *Wall a grid of game tiles:* gone. Courses and stones differ in size, the joints are thin and broken, and the top quarter sinks into soot so that the arch stands out of darkness. 
2. *Moon patch with a cross bar:* gone. It is now one shape with a round head, the light of an open door behind us, with a soft edge and no bars. The stones in it are only lighter and darker.
3. *Chair floats:* gone. Its shadow falls across the snow and climbs the wall behind it (x 890 to 960, y 880 to 1100), and the seat is half in shadow.
4. *Snow with a brown outline:* gone. A drift with a cool crest and a warm side toward the room, thinning into grains over the flags.

**New faults? Small ones:**
- A little of the built model still shows under the paint: the stones of the outer arch (x 180 to 760, y 150 to 600) are smooth and even, and the lit stones in the moon patch are all rounded the same way, like loaves. The brushwork and the cracks carry it, and the eight that passed have the same in places (the throne steps). It is the reason for 8 and not 8.5.
- The flakes in the air (left third, y 560 to 1100) are tiny slanting bars, about 6 by 3 pixels, with nearly square ends; at twice enlargement they look like scratches. At true size they pass as flakes. If open again: in `flurry` (line 724) make most of them round (L near w) and keep only a few as streaks.
- The near left post of the chair back runs exactly along the edge of the arch (x 725 to 740, y 850 to 1000), so the two lines merge. Moving the chair 20 pixels to the right would free it. Small.
- Light: three sources (candles in the room, the night window, moonlight from behind). They are kept apart by colour, and each shadow fits its source. Perspective of passage, floor flags and chair agrees.

The idea is the best of the four: a warm room one could walk into, a curtain just pushed aside, a chair somebody left, snow blown in, and nobody. One would stop here.

## stag: 8, HANG

**What the first review asked, and what I see:**
1. *Antlers like trees:* gone. Each antler is one beam with single tines that do not fork again, pale at the tips, and the whole rack is now in proportion to the head. They no longer look like the trees, and the small tree behind the head is gone.
2. *Front legs like posts:* mostly gone. Each has a knee at the middle, and one leg stands forward, so he stands and is not propped.
3. *Trunk like a sausage:* gone. Deep chest, belly drawn up to the flank, a clear shoulder and haunch, and the coat is painted along its lie over the whole body.
4. *Breath by the tree:* gone. It starts at the nostril and thins to the left.

**New faults? Small ones:**
- The lower legs are the weakest part (x 380 to 800, y 900 to 1100): smooth, even brown tubes, nearly as thick below the knee as above it, beside a richly painted coat. A stag's leg below knee and hock is thin and bony. The hooves end in a flat, hard line at the snow (y about 1090 to 1105), as if cut off; a little snow pushed up around each, or the dark hoof showing, would set him on the ground.
- The gold rim along the back (x 430 to 800, y 560 to 720) has one even width, like a drawn line. Lovely from a meter, a little graphic close up. Letting it break and fade toward the rump would help.
- A pale smudge on the haunch (x 760 to 800, y 720 to 760) has no cause I can see.
- A thin bright sliver under the lower jaw (x 250 to 290, y 565 to 572) reads for a moment as a tooth.
- The animal is the smoothest thing in the twelve; it is nearer to a careful modern drawing than to old oil paint. The sky, the wood and the snow around him are in the house style, and by the candle the difference goes.
- Anatomy otherwise holds: head, ear, neck with its winter mane, withers, croup, hocks. Light holds: the sun is down behind the wood, the rim is on top, his shadow and the trees' shadows come toward us.

**If the file is ever open again (not needed for hanging):** in `fore` and `hind` (lines 108 to 128 of `stag.py`) the 'shank' pieces have a radius of about 1.9 to 2.4 against 3.2 at the knee; take the shanks down to about 1.5 and keep the joints as they are. Add a few light strokes and a cool edge on the legs where the body colours are set (lines 764 to 802), and a low mound of snow over each hoof.

---

## Where things are

- This report: `/home/user/skyrim-mod/.claude/worktrees/v3/reviews/fable-paintings-2.md`
- Full-size renders: `/tmp/claude-0/s/307969720112/scratchpad/paintcheck/aurora.png`, `/tmp/claude-0/s/307969720112/scratchpad/paintcheck/frozensea.png`, `/tmp/claude-0/s/307969720112/scratchpad/paintcheck/ownchoice.png`, `/tmp/claude-0/s/307969720112/scratchpad/paintcheck/stag.png`
- All twelve together: `/tmp/claude-0/s/307969720112/scratchpad/paintcheck/contact.png`, by one candle `/tmp/claude-0/s/307969720112/scratchpad/paintcheck/contact_candle.png`
- Crops: `/tmp/claude-0/s/307969720112/scratchpad/paintcheck/c_<name>_<part>.png`; each of the four by candle: `/tmp/claude-0/s/307969720112/scratchpad/paintcheck/candle_<name>.png`
