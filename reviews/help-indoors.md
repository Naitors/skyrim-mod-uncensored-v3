# Small help: the candle indoors (branch `wt-indoors`)

## Spoiler-free
Raise the candle anywhere in the home, upstairs or in the water, and it takes you to any place a bell pull reaches, back to where you wished yourself home from, or lets you say how the house should be. One box less when there is no way back. Switch it off under "Small helps..." and the candle does indoors exactly what it did before.

## How it goes
| He came home by the candle and can still go back | No way back |
|---|---|
| Own box: Somewhere in the house / Back to where you were / A word with the house itself / Never mind | Straight to the box of the bell pulls, which has everything in it: places, "A word with the house itself", "Stay here" |
| Back: 1 box. Hall, bed, way to the barrow: 2. The other six: 3 | Hall, bed, way to the barrow: 1 box. The other six: 2 |

**One choice to check:** without a way back I skip my own box on purpose. It would only have repeated the bell pulls' box, and it saves him a menu. So no button ever needs hiding, and no global is used. If you would rather have the same first box every time, change `ElseIf !H.CanGoBack || !Ask` to `ElseIf !Ask` in `TM_Indoors.psc` and give the second button a condition on a global; then the far rooms always take three.

## How it is built
- `src/papyrus/TM_Indoors.psc` (about 75 lines), one new Message `TM_IndoorsMenu`, nothing else. The walk is `TM_Castle.Pull(-1, PlayerRef)`, so bricked-up rooms, nights and fights are refused by the same lines as at a bell pull. Going back is the same two lines as in `TM_Home.WishInside`.
- **Refused with one line:** in a fight; sitting or lying ("You'd have to get up first"); during a moment, the supper, or while somebody within about 4 m of him is speaking (real voices only; talk across the hall doesn't count). A room still bricked up gets the bell pull's own line.
- **Refused without a word:** any raid phase, the few seconds until the bolt is off, while he is being moved, and outside the home. If the bell goes while the box is open, his answer is dropped.
- **Two things are stricter than a bell pull:** moments and sentences. A bell pull works during both, but you asked for the refusal. Neither can lock the candle for long: a moment lets go when he walks away.
- **Still seated when the bench is under the water:** he is told to get up. Standing or wading in either pool works.

## Follower and hands
- **Bell pull:** `TM_Walk` moves only the player. No script touches a follower; within the castle she has to walk after him. The candle does the same, call for call.
- **Going back:** also only the player is moved by script, as today. Whether the game brings her along on a scripted move to another place is not settled by anything I found: forum posts say sometimes yes, sometimes no (nexusmods.com topic 8635993, "script ways to teleport"). The official wiki could not be reached from here. This is equally true of every wish the mod has now, so I changed nothing.
- **Candle and hands:** today nothing unequips the candle after a wish. Same here: it stays in the hand he raised it with, the script never touches either hand, and never removes an item.

## Changes wanted in shared files
None are needed. No "SHARED:" commit.
- `data/formids.json` has one more id (`TM_IndoorsMenu`); you redo that at the merge.
- Optional, not a fault of this module: `TM_Castle.AskWhere` does not look at `Night.Phase` between its first and second box. He would still not be moved.

## Only the headset can show
1. Whether raising the candle from the favorites menu, or by hand in VR, always fires the "equipped" event. The present wish depends on the same event.
2. Whether a follower comes along, on foot in the house and on the way back.
3. Whether stepping out of the water this way leaves any swimming animation or splash behind.
4. Whether three boxes in a row feel like too many.

## Headset test
| What to do | What you should see | What to report if not |
|---|---|---|
| Wish yourself home, then raise the candle three times: once upstairs, once standing in the hot pool, once sitting in a chair. Upstairs choose "Somewhere in the house". In the pool choose "Back to where you were". Bring a follower | Upstairs: a short fade, and you stand at the place you chose. In the chair: one line telling you to get up. In the pool: you are back where you wished from, candle still in your hand, weapon hand free | Where you were, which button, where you ended up; whether the candle or a weapon was gone from your hand; whether the follower came, and how long she took |

## Tests
`checks/try_indoors.py`, nine questions, all pass in about 20 s:
- 57 places to raise it (every room, both floors, the tower, both pools, all bell pulls), 382 walks: he arrives, the candle stays in his hand, the way back is kept.
- The way back: one box, once, from four places, and the whole round from outside.
- Bell pull and candle side by side: same place, sounds, items, hands, and the follower untouched in both.
- Every refusal above, with and without a way back. Fifteen bells: before the box, at each box, on the way.
- Load before the box, on the way there, on the way back; walking out before the box; off and on across a load.
- Settings by both ways; off from its own box, on again from a bell pull.
- Switched off against "never there": 80 times raised, identical boxes, words, sounds and places.
- In the middle of a drill; its box missing; a speaker missing; a box that closes by itself.

HOUSE_RESULTS

## Frame rate
Draw calls 0, triangles 0, in every view. No timer and no tick: the script runs only when he raises the candle.
