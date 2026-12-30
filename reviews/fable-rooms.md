# Bathhouse, kitchen, training floor: fresh review (reviewer fable-rooms)

Read in `/home/user/skyrim-mod/.claude/worktrees/review2` (commit 503ac9a) and its `build/`. Paths are relative to it. I ran nothing but short read-only snippets over `spec.json` and `navmesh.json`. No builds, no checks, no pictures.

**Verdict: keep after these fixes.** Nothing here can lose a save or an item, or trap the player. Two things fall short of what the player asked for in the kitchen (1 and 2). The rest is small or can only be settled in the headset.

## The player's points, one by one

| Asked for | Done? |
|---|---|
| Hot spring in dark rock, steam, warm lamps | Yes. Steam from stage 1, lamps from stage 2. |
| Cool plunge pool | Yes. |
| Benches, towels, window onto snow | Yes. |
| Frozen over in the ruin stage | Yes. Ice over both pools with a solid top (`tools/annex_bath_props.py:101`), no bonus, no seat, and no resident bathes (`TM_Folk.psc:638`). |
| Glows softly from below at the end | Yes in the records (stage 3 only). How it looks, only the game can show. |
| He can walk into the water | Yes. Ramps of 25 and 35 degrees under the steps, no pit, no ledge on the way out. |
| Small, short bonus from resting | Yes. See "clean" below. |
| Residents visit clothed and sit at the edge | Yes. Two at a time, on the kerb, in their own clothes. Nothing in the bath undresses anybody. |
| Great hearth, hanging herbs and pans, work table, pantry | Yes. The pantry chest now takes wheat, salt and eggs. |
| Working cooking pot | Yes. The game's own pot, from the first day. |
| Working oven | Yes from stage 1. In the ruin it refuses and says why. |
| Warm nook with two beds for followers | Yes. Both beds are on the walking paths and joined to the hall. |
| Residents cook at mealtimes | **Partly: see 2.** |
| The food reaches the table | **Partly: see 1.** |
| Dummies and targets that react when hit | Yes in the scripts. Whether a swing in the headset counts as a hit: see 6. |
| Without endless skill gain | Yes. They are things, not people, so the game gives no skill at all. No script here touches a skill. |
| Sizes | 10 x 12 m, 8 x 10 m, 10 x 14 m, as asked. |

## Serious

### 1. The food never comes while he waits for it at the table
`src/papyrus/TM_Kitchen.psc:119-131` (Watched) and `:166`. Certain from the code. `checks/try_kitchen.py:71` asserts this very behaviour, so it is by design.

- A meal is laid only when he could not see it happen. He counts as watching whenever he is within 600 units of any seat, whichever way he looks.
- In the game: he hears cooking at 18:00, sits down at the long table and waits. At 19:00 the cook leaves the pot. Nothing arrives. It stays that way until 21:00 unless he gets up, goes more than 6 m away and looks elsewhere, or uses the wait menu.
- The same at breakfast and midday. The most natural way to test "the food reaches the table" is the one way it fails.
- Smallest fix: keep the rule, but give it an end. If the meal has been due and he has been watching for, say, 40 seconds, bring it in with the game's slow fade (`EnableNoWait(True)`). The steam already uses that fade. A dish that fades in over a second at arm's length is not sudden, but the main session should decide that against "nothing changes while he can see it". Change the assertion in `try_kitchen.py:71` with it.

### 2. Most meals are cooked by nobody until the house is nearly full
`src/papyrus/TM_Folk.psc:621-636` (Chore) with `TM_Kitchen.psc:139-145`. Certain from the code.

- The two cooks are picked by a rota over all five who can cook, whether or not they are home and settled. The kitchen only asks whether anybody at all is home.
- With one resident home she is at the pot for 1 meal in 5 and at the kitchen table for 1 in 5. For the other 3 the pot steams with nobody near it, and an hour later a meal is on the table.
- With two home, the pot is unattended at 3 meals in 5. A resident who is home but not yet settled never cooks. If only the one who never cooks is home, every meal is like this.
- `checks/try_kitchen.py:156-168` tests the rota only with everybody home. Line 88 ("one at home is enough") tests the meal, not the cook.
- Residents arrive one at a time, so this is how the kitchen looks for much of the game. Servants may be in the room on rounds of their own. I did not review those.
- Smallest fix: in Chore, count the rota over those who are home and settled: the cook is the `first % n`-th of them, the helper the next one if there is one. Then in `TM_Kitchen.Look` set `Meal` only if somebody is a cook this hour.

## Minor

### 3. Straight after a raid the meal is laid in front of him
`src/papyrus/TM_Kitchen.psc:148`, with `TM_Home.psc:320-326` and `:350`. Likely.

- `later` is true whenever more than 29 game minutes lie between two looks. It is meant for waiting and sleeping, and it overrules Watched.
- The kitchen gets no tick while the house is shut for a raid. A raid of a minute and a half or more at the usual clock speed is longer than 29 game minutes.
- So when the house opens again at a mealtime, the dishes come back at once, even if he stands beside the table.
- Smallest fix: in `Bell()` set a flag. In `Look()` clear it and treat `later` as false for that one look.

### 4. A follower who lands in the water has no path out
`build/navmesh.json`, part `house`: no walking-path triangle lies inside either pool (I counted 0 in both). Only the game can show.

- That is right for walking: a follower stops at the kerb. The steps come out 14 units from the nearest path.
- But follower mods move a follower to the player when she falls behind. If that puts her in the hot spring, 1 m down behind a kerb, she stands on no path. Whether the game then walks her up the ramp or leaves her there until he goes far away, I cannot tell from here.
- Smallest fix: add path triangles on both pool floors and ramps, joined to the floor at the top of the steps. Or leave it and add a headset test: wade in with a follower, wait a minute, walk to the hall.

### 5. Stepping outside finishes a bake at once
`src/papyrus/TM_Kitchen.psc:57-59`. Certain. Put the bread in, go out of the door and back: done. Harmless, since nothing is gained but an hour. Mentioned in case it was not meant.

### 6. Whether a swing in the headset is a "hit" on a dummy
`src/papyrus/TM_ArmsDummy.psc:19`, `TM_ArmsTarget.psc:20`. Only the game can show.
Both react through the game's hit event on a thing with a solid shape. From memory, the base game uses this for arrow-struck triggers, so arrows and spells should work. The player's mod list replaces melee with physical hand tracking, and I know of no source that says such a swing reports a hit on a thing that is not a person. If it does not, the dummies stand still for every sword stroke. Add a headset test: strike each dummy with a blade and shoot each target.

### 7. Still open from the earlier report (`bath-kitchen.md`)
- Its point 6, in part: beyond 600 units the table is "seen" only through line of sight to seven markers that draw nothing (`TM_Kitchen.psc:125`). If the game never reports those as seen, a meal may appear while he looks at the table from across the hall. That would be distant, not near.
- Its point 7: the solid shape of each dish is still 15 units high (`tools/annex_kitchen_props.py:558`), on the only free places on the table.
- Fixed since then, checked in the code: its points 1, 2, 3, 4, 5 and 8.

## Hunted for and not found
- **Stuck in water:** both basins are closed boxes with one ramp each, joined to the pool floor. The bench is 34 units above the shelf in front of it, and the shelf slopes down to the pool floor, which leads to the ramp. The kerb gap at the steps is 146 units wide and nothing stands in it at any stage.
- **Stuck behind something at a stage change:** the stage only moves when he has left, sleeps, or loads outside the wing (`TM_Home.psc:207`, `TM_PlayerAlias.psc:53-57`). He cannot sleep in the bathhouse. A follower told to wait stands on the walking paths, which are the same at all four stages.
- **A follower who can't get out:** every path triangle in the house (3031) is reachable from the long table, including those beside both nook beds, the pot, the oven, the bath floor and the training floor.
- **Endless food, gold or skill:** one plate per meal per day, three small foods a day at most. The oven gives back no more than it takes. No skill calls anywhere. The target board only counts.
- **A bonus that never ends or stacks:** 10 and 5 minutes, each ends by itself. One is taken away before the other is given. He gets it once per time in the water, and again only after getting out. Nothing in a fight.
- **An item lost in the oven or on the sill:** the bake is a number in the script, not a thing in the world. Only taking it clears it. A raid hides the loaf and brings it back. A second press while the first is still working cannot take twice.
- **A table with two meals:** one variable says which is out, the self-check on every load enforces it, and the older supper and breakfast switch ours off in the same pass.
- **Save health:** the bath polls twice a second only while he is beside the water and stops when he leaves, on a bell and on load. A dummy runs at most six short timers per hit and ignores hits while it moves. No arrays grow.
- **Adult content:** none in these three rooms.

## Not looked at
- Triangle and draw-call counts for the bathhouse and training floor. `build/g_view.txt` (from 08:13) lists hall views over both limits. I could not tell whether it is stale.
- Light levels and tone, room bounds and portals, quick-travel landing spots.
- The armoury's storage, the guard's drill and the servants' rounds in the kitchen (other reviewers).
- Whether the cook standing 110 units west of the pot gets in his way when he uses it during a cooking hour: only the game can show.
