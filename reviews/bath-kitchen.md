# Bathhouse and kitchen: script bug hunt (reviewer bath-kitchen)

Nothing critical: I found no way to lose a save, an item or an ingredient here, and no way to be trapped, apart from the small risk in 2. One rule of the player's is clearly broken (1), and one half broken (2). The rest is small.
Paths are relative to the review copy. "Reproduced" means: run in a throwaway copy of the simulator, with the real scripts and floor plan.

## Serious

### 1. Residents appear out of nothing a few metres in front of him, in the bath, the kitchen and the hall
`src/papyrus/TM_Folk.psc:575` (Shift), with `TM_Resident.psc:409-436` (Be) and `:532` (Where). Certain, reproduced.

- When the hour turns, Shift sends each resident to her new place. She is moved there **at once** if she is out of his sight and the place is more than 700 units from him: `Be(want, !seen && PlayerRef.GetDistance(People[i].Where(want)) > 700.0)`.
- For a visit (place 4), `Where(4)` is her marker `Spots[4]`, and Be only moves that marker *afterwards*, to the corner PickCorner has chosen. So the distance is measured to where she stood **last time**, not to where she is about to appear.
- In the game: he lies in the hot spring alone and the clock strikes 10 or 15. Two residents are suddenly there on the kerb, 3.7 m and 4.2 m from him, in full view. In the kitchen at 7, 12 or 18 the cook appears at the pot, 3 m away. By the fire at 17, somebody who has just been in the bath appears 1.4 m beside him.
- Counted over 8 days with everybody home, standing still at the turn of the hour: bath 9 of 16, kitchen 18 of 24, by the fire 14 of 56. He only has to be in the room when one of these hours turns.
- It breaks "no jump scares, nothing sudden near me". No check looks for it: `first_seen_from_afar` only covers a first arrival, and `who_cooks` calls `m_be(4, False)` itself, past Shift.

Smallest fix, one line: `People[i].Be(want, !seen && !People[i].Seen(want))`. `Seen` already knows every corner, the two cooking places and the pool (`SeenFrom[4]`), so she then walks in. With that line changed in my copy, all three counts went to 0.
Then look at `TM_Folk.psc:401` (Settle) for the same reason. It also runs on every load and moves anybody he isn't looking at, without asking whether he can see the place she is moved to. (Read, not reproduced.)
Worth a test: every `Be(…, True)` while he is in the house, with the distance and view of the place she lands on.

### 2. Loading a save in the bathhouse mends the castle around him
`src/papyrus/TM_Home.psc:195-197` (Entered, called by Wake on every load). Certain that the stage changes, reproduced. What it feels like, only the game can show.

- Entered calls `Castle.Mend()` whenever he isn't "in the hall": within 1500 units of `HallSpot`, on the parts it can be seen from. The bathhouse is about 2700 away, and most of the bedchamber is more than 1500 away. Both reproduced.
- In the game: he has opened the second room, has neither left nor slept, walks onto the ice in the bathhouse and saves. On loading, stage 0 becomes 1 a second or two after the picture is back. The ice vanishes under his feet and he drops about 1.4 m into the pool. He can walk out by the steps.
- From stage 1 to 2 it is furniture: the folding screen, the linen press and the water cistern become solid where there was open floor or something smaller (`tools/annex_bath.py`, 's23' lines). If he saved standing there, he may be inside one of them.
- Rule broken: "Nothing changes while he can see it" (the script's own first line). It needs a step that is due and not yet taken, so it is not an everyday event, but "open a room, save at home, load the next day" is enough.

Smallest fix: `If !Castle.InHall() && !InWing()`. Coming in by the door is outside InWing, and leaving and sleeping have calls of their own, so no step is lost.

## Minor

### 3. The same two cook three meals running
`src/papyrus/TM_Folk.psc:551`: `int first = (H.Dawns + hr) % 5`. Certain, reproduced.
7 and 12 are the same number modulo 5, and so are 18 and the next morning's 7 with one more dawn. So the pair that cooks in the evening also cooks the next breakfast and midday (Maud and Linn, then Maud and Linn, then Maud and Linn). The comment above it says "not the same two as last time".
Fix: `(H.Dawns * 3 + hr / 5) % 5` (each meal then moves on by one, over midnight too, and no pair cooks twice running; tried in my copy).

### 4. The pantry chest beside the pot does not hold, or hand over, what cooking needs
`src/papyrus/TM_Sort.psc:151` (Kind). Certain from the records.
Salt, wheat, eggs and garlic are Ingredients to the game, so the basket sorts them into the stillroom's chest, or into Everything Else until that room is lit. "Hand me everything for this" at the pantry then gives no salt, which most of the pot's meat recipes want. All five of the oven's bakes need wheat or salt, so he is told "You are short of something" two steps from the pantry.
Fix: before the Ingredient line, send a short list (the kitchen's own `Dry` plus garlic) to 3, Food. It is a convenience he would use on every visit.

### 5. After waiting at the table, the wrong meal stays until he looks away
`src/papyrus/TM_Kitchen.psc:118` (Watched) and `:162`. Certain, reproduced.
He sits by the table at 19:30 and waits twelve hours. It is 7:30, and the evening's roast is still there. It stays until he goes out of view or looks elsewhere, however long that takes, because he "could see it change". It also counts as a new day, so he may take another roast at breakfast.
Fix: remember the game time of the last Look. If more than about half an hour of game time has passed since then, he has waited or slept: change the table without asking Watched.

### 6. A meal may appear or vanish while he looks at the table from its south end
`src/papyrus/TM_Kitchen.psc:122` and `tools/annex_kitchen.py`, `Looks=`. Only the game can show.
Being near is only measured to the head seat, at the north end. At the south end he can stand 441 to 465 units from it (the limit is 420), about 3 m from the nearest dish. From there everything hangs on `HasLOS` to the seats. All seven are InvisibleChairMarkers, which show nothing. The CK wiki documents that the player's HasLOS is limited to what his camera sees, and says nothing about things that draw nothing. `TM_Folk.Open` has a comment that the game may not know about bare markers. The simulator takes any ref as visible, so it can't tell.
Fix: treat him as watching if he is within 600 of *any* of the Looks, before the line of sight is asked.

### 7. A dish can be laid into something he put on the table
`tools/annex_kitchen_props.py:556-561` (AT, mealhull) and `TM_Kitchen.psc:176`. Only the game can show.
The four places where meals appear are the only free places between the plates, so they are where he would put a cup or a helmet down. The solid shape of a dish (28 across, 15 high) is switched on inside his thing. At best it can't be pointed at until the meal is over, at worst it is thrown off the table. It is not deleted, and the armoury's promise doesn't cover it.
Fix: if that worries you, give the meals a hull only 2 or 3 units high. A small thing then stays reachable above it.

### 8. Very rare: a loaf on the sill that can't be taken
`src/papyrus/TM_Kitchen.psc:280` (TakeBake). Likely as a race, very seldom: a frame or so in every two seconds, and only if he takes it while the oven is out of his view.
`Sill(False)` gives up the script's lock before `Baking = -1`. If Look runs in between, it sees "done, not on the sill" and puts it back. TakeBake then clears `Baking`, and `OnSill` stays true with nothing baking. The ghost loaf ignores him. The next bake is called done at once and is not shown, until a reload lets Check put it right. Nothing is lost or doubled.
Fix: set `Done = False` before `Sill(False)`.

## Only the game can show: add to the headset list
`REPORT.md` section 6 has no line for either room, and `PC-FINISH.md` never names them. Suggested, riskiest first:
1. Walk down the steps into both pools and out again, at each stage he gets to, with a follower behind him. The gap in the kerb is about 2 m wide and the only way out. The walking paths leave the pools out, so a follower should wait at the top of the steps, exactly where he comes out.
2. Press the towel, sit in the water, stand up again. The seat is 70 units below the floor and is used through a script from the far side of the kerb.
3. At 10 or 15 o'clock: do the two bathers really sit on the kerb (a ledge marker 34 above the floor their path ends on), or stand behind it?
4. Can a follower sleep in either nook bed? Both take their owner from the cell, the player's faction (`tools/spec.py:357`). He can use them. Whether a follower's own mod lets her look for a bed there, I found no reliable source. If not, the beds need an owner of their own.
5. Wade through the steam in the middle and east of the hot pool. It is flat pictures at eye height, and nothing fades them near the eyes.

## Checked and clean
- **Water:** it is a picture over a solid basin, not the game's water, so there is no swimming, drowning, torch going out or spell effect. The ice covers both pools in the ruin. The slopes are 25 and 35 degrees.
- **Bonus:** 25 and 20 percent faster recovery for ten minutes, or 15 stamina and 10 percent frost for five. One takes the other away first, they end by themselves, and nothing is saved in the script that could keep them on. After a load in the water he gets it afresh, not twice.
- **Raids:** one can't begin while he is in either room (`TM_Night.psc:323`), so no seat, bed or pot is switched off under him.
- **Oven:** exact amounts go in, after a second check that nothing has changed while the menu was open. A save, load, raid, stage change, leaving or waiting keeps the bake. No profit at the prices the mod's own test assumes. One free plate per meal and day.
- **Pot and beds:** the game's own pot, so its recipes and cooking mods apply. Pot, pantry and both beds are there from the first day. No resident or servant has a package for either bed. The oven refuses in the ruin and says why.
- **Records:** every food and ingredient named exists in Skyrim.esm, and the red apple really is the red one. No optional mod is touched by either script, and none of the properties I read in the built records is empty.
- **Test gap:** `checks/world.py` has no DispelSpell, so whenever a long simulated life rests in the pool, `TM_Bath.Give` stops on its first line. Only `try_bath.py` adds one for itself.
