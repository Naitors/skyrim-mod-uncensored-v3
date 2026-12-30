# Drills that count (branch wt-score)

## Spoiler-free
When a round of ten on the training floor is over, your best score is kept as chalk strokes on a small black board in the corner between the bench and the shelf with the oils. A better round adds strokes and says so in one short line. Eight or more of ten leaves you "Warmed Up": five percent more weapon damage for twenty minutes, once a day. It ends when a raid's bell rings, so raids are exactly as hard as before. Press the board to read your best and when a good round counts again. Settings, "Small helps...", "A score for the drills" switches it off: no board, no effect, no words, and the drill is the one you know. Your best is remembered for when you switch it on again.

---
SPOILERS BELOW

## How it works
- `TM_Guard.Finish()` calls `Scored(aiGood)`; nothing in `TM_Guard` or `TM_Arms` was changed, and the pegs are left alone.
- **Best**: kept in `Best` (saved). New best: one notification. Tie or worse: only "N of ten.", as before, even when it earns the edge (your rule; the board tells him, and so does the list of active effects). If you'd rather have a word there, it is one `ElseIf warm` in `Scored`.
- **Edge**: its own spell `TM_ScoreWarm`: one effect, AttackDamageMult +0.05, 1200 s, no skill, no gold. Not her gift `TM_HoneGift`, because taking that away at the bell would have taken away what he was given. If he has both, he has both (ten percent on the road, only hers after the bell).
- **Once a day** (`Fresh()`): another of the house's days (`H.Dawns`), another day of the calendar, and eight hours since the last one, all three. Written down before the spell is cast. Eight hours of the game are 24 minutes at the normal clock, longer than the effect, so there are never two; with a faster clock the game renews the same spell and doesn't add to it.
- **Bell**: the spell is dispelled and the board goes; `Scored` does nothing on a night; if the bell goes while the spell is being cast, it is taken off again. No raid number can change, so I ran no raid statistics.
- **Switched off** (`Flip`): the board goes and a running edge is taken away. Best and day stay, so off and on again is no second round.
- **Hits that don't register in the real game**: a round of 0 says nothing, chalks nothing and gives nothing. The board then stays empty ("Nothing on it yet...").
- **The board** hangs as soon as she is in the house, never while he is on the training floor (at the latest with his first round, so that there is something to read). It is on the south wall under the lamp, next to the duty board: the west wall by the score pegs has a bell pull and no room for a board that can be read.

## Changes wanted in shared files
1. `checks/world.py`, one line, in a commit of its own ("SHARED: ..."): `Obj.m_dispelspell` returns False. Without it every check that rings the bell falls over. It is on `Obj` and not on `Actor` on purpose: `try_bath.py` puts its own on `Actor` and deletes it afterwards.
2. `data/formids.json`: new ids, not committed (you redo it).
3. Nothing else. Build the new meshes once: `python tools/props.py build score` (`build.sh` does it anyway).

## Cost
Board 218 triangles, strokes 20 to 110: at most 328 triangles and 2 draw calls at once. @@VIEW@@

## Tests
@@TESTS@@

## What only the headset can show
- Whether the dummies and targets count his hits at all (already on the list; without that this stays silent).
- Whether the strokes can be read from the bench and from the circle, in that corner's light.
- Whether "Warmed Up" is in the list of active effects after a good round, and gone after the bell.

## Headset test (one row)
| What to do | What you should see | What to report if not |
|---|---|---|
| Upstairs on the training floor, ask for a round of ten and hit what is called. Then press the small black board in the corner by the bench. Do it once with eight or more. | "N of ten.", then "The best so far. It goes on the board."; as many chalk strokes as you had; the board says your best. After eight or more, "Warmed Up" is under Magic, Active Effects, and gone after about twenty minutes or when the bell rings. | The number you were told and the number of strokes; whether the board was there at all; whether you could read it from the bench; whether "Warmed Up" was in the list. |
