# Linn: her final look (29 December 2026)

SPOILERS.

**Made.**
- **The fins.** They were wings behind her ears, too low for a hood. Now all seven rays leave the head nearly together, just behind the crown's edge, rise through the hood like horns, and only open above it. The foremost ray is thick and ends 16.5 units (24 cm) above the skull. Every ray runs on past its skin like a whisker and bends a little under a drop that never falls. The left fin has a tear that healed: a hook, once.
- **The net.** Small knots and river pearls, none quite round, on thread as dark as wet hair. It gathers high at the back of the head and dips to the nape. Under a hood only the front matters: a close row of pearls on the hairline, five small pendants, two shells. The rest lies flat enough to disappear under the cloth.
- **The detail, kept and sharpened.** There are two shells in the net, always, and one tenant. Today he leans out at her right temple, eyes on stalks. Tomorrow he is in the other shell with his claws across the door. Both places are in front, so he can be seen with the hood up.
- **The strands.** They were a curtain. Now they are eleven heavy locks and a few thin ones down her back, four over her right shoulder, one on the left; dark at the root, sea-colored at the ends, some ending in a drop.

| Triangles, draws | Before | Now |
|---|---|---|
| `linn_net` | 19,834, 3 | 7,858, 3 |
| `linn_strands` | 18,514, 2 | 3,446, 2 |
| `linn_lodger_right`, `linn_lodger_left` (new, one at a time) | | 596 or 460, 1 |
| most at once | 38,348, 5 | 11,900, 6 |

**When.** `linn_net` always. `linn_strands`: `more`. New for `data/house.json`: `"daily": ["linn_lodger_right", "linn_lodger_left"]`. The shells stay when he is taken off.

**How big a hood.** Measured from the skull egg in `look_piece.py` (half width 6.3, crown at 11.5), in game units, with an egg-shaped hood. The real one is not an egg.

| Hood stands off the skull: beside, above, behind | Cut in the cloth, each side | Fin above the hood |
|---|---|---|
| 2, 2, 2 | 4.6 long | 14.5 |
| 4, 4, 4 | 6.4 | 12.5 |
| 4, 7, 5 | 7.1 | 9.5 |
| 6, 8, 6 | 8.4 | 8.5 |
| 8, 10, 8 | 10.4 | 6.5, and no longer wider than the hood |

- **Clears: up to 6 beside and 8 above.** Beyond that the fins still show, but stop looking like horns. In none of these does a ray come out and go in again.
- **At the other end,** the hood has to stand off at least 2 to 2.5 units, or single pearls of the net come through (3% of them at 2, none at 3).
- The cut runs from front to back, a little above and behind the ear.

**Fit.** Pearls: nothing in the skull. Fin roots 0.8 deep, on purpose. The middle pendant ends at z 5.2, the others above 5.8; the eyes are at about 3.5, inferred from where the witch's linen lies. Strands lie 0.6 or more off the body everywhere. Heads as shadows: most like the vampire's from the side (42% shared), at most 40% with anybody else. `checks/looks.py` with the `daily` pair entered: nothing wrong.

## For whoever merges

1. **Habit.** On her sheet: `IdleComeThisWay`, a slow beckoning, which nobody else uses and which is in the list of the game's idles (`build/fk.json`). `IdleLookAround`, today's, was shared until the witch got another; it can stay if beckoning is too much. I know the name, not how it looks on her. Stance stays `IdleLookFar`.
2. **The pearls look like lead. This costs her more than anything else.** `tm_pearl` goes through the aging and comes out at (72, 79, 89). The shape is fine, the picture isn't. With a lighter picture on a scratch copy they were pearls at once. `fpearl` is also on other people and on furniture, so she needs a material of her own, `riverpearl`. Her file takes it by itself as soon as it exists; draws and triangles stay the same.
   - `worn_textures.py`: `n = noise(S, 1.6, 760, 1, 9); r = noise(S, 1., 761, 2, 60, (5, 1)); v = y / S; c = mix(rgb('7f8b92'), rgb('c9cbc6'), np.clip(.5 + n * .20 + r * .07, 0, 1)); c = mix(c, rgb('c4a9a6'), np.exp(-((v - .36 + n * .05) / .10) ** 2) * .45); c = mix(c, rgb('93b5a8'), np.exp(-((v - .66 + n * .05) / .10) ** 2) * .45); save(out, 'tm_riverpearl', c, n * .02, 1 + 0 * n, nk=1)`
   - `meshlib.py`: `'riverpearl': ('tm_riverpearl', 1, 160, 1.6)` in `MATS`, `'riverpearl': .5` in `SHINE`. `aged.py`: `riverpearl` in `FRESH`.
   - It averages (165, 171, 171). If that is too bright for the house, take a fifth off, not more.
3. **Aqua, not blue.** The wash now gives hues of 213 to 221, which is plain blue. `"fill": [38, 138, 206, 0.42]` gives 206 or 207 with all three faces and passes `blue()` as it is. For the edge I would take `[120, 215, 245, 0.6]`; that one is not tried.
4. **The lamp.** At her work a lantern already stands 74 degrees round, on her left, 9 degrees below her eyes. That is right for her. If it can be paler without changing the room, `(1., .78, .52)`.
5. Marks: three closed lines behind each jaw are new (`line`, with `off` and `run`). If the face tool can't do both, leave them out rather than guess.
6. `look_piece.py` empties `m.extra`, so its pictures show pearl, jet and gold off the furniture's sheet, not the fine ones that are worn. Set `m.extra = {'attacht': 'x'}` for a true picture.

**Texts against the new look.**
- `tools/house_texts.py` 185, the witch: "She put out my work candle with her sleeve and didn't notice." Needs a robe with sleeves. Whether the dark one has any is not known.
- `expansion-build.md`, her "Look" paragraph: fins "swept back behind the ears", and the net as "a ring". Old; the new table wins.
- Not against it, but lucky: "I have some in my hair" (salt), `tools/house_texts.py` 491.

## For the PC

- **The hood first.** Measure how far it stands off the skull beside, above and behind, and compare with the table. Look at the cut from the front and from her left. If it is ugly: no hood.
- Take the hood **without** hair and without cloth physics, or the fins stand still while the hood swings through them.
- Does the hood hide the forehead down to z 8? Then the row of pearls and the tenant are gone, and `nudge` for `linn_net` and both `linn_lodger_…` has to be the same.
- Hair without the hood: long, wet or flat, near black, no fringe. Anything more than about one unit thick swallows the net.
- The strands go under the hood's hem at the back and come out on her chest. Do they cut through the hem, the collar or the necklace? If yes, leave out the necklace first.
- Is she fully covered in that robe, and has it sleeves? Unknown so far.
- Barefoot in both outfits.

**Only the headset:** whether the fins let candlelight through or look flat; whether the tenant is found or needs a moment longer; whether the tall fins are in his way when she comes as close as she likes to; whether they meet a lintel or the well's lid.
