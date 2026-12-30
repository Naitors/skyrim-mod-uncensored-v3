**Verdict: merge, after two small fixes (1 and 2). I found no way for a raid, a story step, a reward or a save to break. 3 and 4 are worth doing in the same go; 5 to 7 are optional.**

Reviewed: `wt-choose` (7079958) against 562e56e. `checks/try_choose.py` run once in the worktree: 21 of 21 pass, 34 s. Nothing changed in any worktree.
Scratch copy, scripts and tried fixes: `/tmp/claude-0/s/307969720112/scratchpad/rev-choose/` (`fixes.diff` has fixes 2, 3 and 4).

## Findings, worst first

### 1. Whoever always asks brings his house to a standstill, and nothing tells him (shown). Fix before merging
- **Where:** `tools/annex_choose.py:15` (the box's text). The cause is the ordered rule itself: `TM_HouseNights.psc:523`, `TM_Home.psc:596-599`.
- **What happens:** "nobody is due" is worked out from `Kept`, and `Kept` stands still on a night he asks for. So with `Kept % 3 == 1` and a door still shut, `Next` stays -1 as long as he keeps asking. Nobody new comes, no further key, nothing mends further down.
- **Shown** (`always.py`), 60 evenings with a night's sleep after each, from the first box on:

| | Asked for | Keys | Won nights counted | Further down | `Kept` |
|---|---|---|---|---|---|
| always asks | 59 of 60 | 4 to 5 | 3 to 4 | 1 of 3 | 3 to 4 |
| never asks | 0 of 60 | 4 to 6 | 3 to 63 | 3 of 3 | 3 to 63 |

- The first box comes after three nights here, before any door is open. Whoever likes it never gets the sixth key, so the sixth resident never comes, and neither do most of the later crews and guests. The knock from the kettle just stops, without a reason. One "Whoever comes" now and then gets it all moving again, but he can't know that.
- **Smallest fix:** say it in the box. This is 76 characters, so it passes the builder's own limit of 80: `Anybody in particular tonight? The house only counts those who come unasked.` It needs a plugin build, so I haven't tried it in place.

### 2. The switch says nothing (shown). Fix before merging
- **Where:** `TM_Choose.psc` has no `Flip()`; it falls back to `TM_Annex.psc:41`.
- **What happens:** he presses "Choosing who comes, on or off" and gets no answer. The slate, the candle and the drills all answer. `build-brief.md` orders one line. The only way to find out is to pull the chain, and that may start a raid.
- **Fix:** 8 lines, in `fixes.diff`. The test `meanwhile` switches the help off through `Flip()`, so it needs one word changed (also in the diff).

### 3. Asking pays about twice as much, and more than the report says (shown). A decision for you
The report says pay per bell is the same. That is true of the wages, but not of what the fallen carried, which goes into the same box. An average stand-in player, 60 nights per crew, base values of the gear:

| Night | Won | Seconds | Wages | Carried | Wages per minute | Both per minute |
|---|---|---|---|---|---|---|
| A ring as today, on average | | 76 | 164 | 558 | 129 | 571 |
| Tomb robbers | 100% | 42 | 200 | 233 | **283** | 612 |
| Grave brokers | 77% | 81 | 153 | 412 | 113 | 417 |
| Hired blades | 78% | 64 | 157 | 1256 | 148 | **1330** |
| Robbers and blades | 67% | 92 | 133 | 1202 | 87 | 876 |
| The Antiquarian | 43% | 90 | 87 | 359 | 58 | 297 |
| The Bailiff | 68% | 88 | 137 | 1162 | 93 | 886 |

(Raid time only. Steel armor, boots and gauntlets are from UESP; fur and the iron helmet are from memory. The average ring is my own estimate of the mix once everybody has been here.)

- **Is it new gold without end?** No. He can already ring again a few seconds after a night is over, with no limit per day. The feature makes it about twice as fast.
- **Should something be done?** Yes for the wages, no for the gear. The gear is won by fighting, a steel cuirass weighs 35, and merchants' purses and the market's 750 a day limit what it brings.
- **Smallest fair rule:** a night he asked for pays 75, the least a night pays already. One condition in `Pay()` (`TM_Main.psc:1144`): `If amount < 75 || Night.Chosen`. The robbers then bring 107 a minute in wages against 129 for ringing as today, so asking never pays better in coin. No new counter, nothing to save. The sentence in finding 1 covers it.
- **Against it:** the order for idea 6 says "the same rewards". But its reason is "so nothing can be farmed that can't be farmed already", and equal wages miss that.

### 4. The flag is read again after the bolt is off (shown with a forced delay; unlikely in play)
- **Where:** `TM_Main.psc:1243`, `h.Dawn(!Night.Chosen)`, the last of about 30 calls after a night ends. The bolt comes off by a timer after 2 to 4 seconds (`TM_Home.psc:329-332`), not when the counting is done. `Kept()` also puts a whole `Dress()` in between.
- **What happens** if scripts are slow enough and he answers the next box in that time (`late.py`, 8 seconds of delay):
  - He asked for a crew, then "Whoever comes": the asked-for night brings a full new day after all.
  - An ordinary night, then he asks for a crew: the ordinary night **loses** its new day. Its key still counts.
- Nothing breaks for good: one day too many or too few.
- **Fix:** `NightWon` and `LordLiesDown` note the flag in their first line and hand it to `Morning()`. 6 lines, in `fixes.diff`; both cases then come out right.

### 5. One text is no longer true (read)
- **Where:** `tools/house_texts.py:641`, "One star for each time they came, and went away again." The stars follow `RaidsWon`, which stands still on such a night.
- **Fix:** one word: "for each time they came **unasked**, and went away again."

### 6. A lost question makes the chain silent for up to ten minutes (read; I know no way to get there in the plain game)
- **Where:** `TM_Choose.psc:76` and `:143`. If the script waiting for the box is lost in a load without restarting the game, every pull does nothing and says nothing until 600 seconds are over.
- The game doesn't let him save with a box open, so this needs another mod.
- **Fix, if wanted:** `Function Setup()` with `Asking = False`. It is called on every load.

### 7. Right after an ordinary night there is no box, and the bell goes at once (read; as ordered)
- **Where:** `TM_Choose.psc:91`, while the bolt is on (2 to 4 seconds). After an asked-for night the same pull says "Not just now." Somebody used to the box may get a raid he only wanted to look at.
- "Not just now." in both cases would be kinder, but then it is no longer exactly today's ring. Your choice.

## For the merge
- `data/formids.json`: `wt-topup`, `wt-market` and `wt-choose` have all given out 13186 and up. Take one, then let the build number the rest.
- Fix 3 changes what `the_same_night` compares; the diff has the changed line.
- With `fixes.diff`, 20 of 21 tests passed in my copy. The one that failed was `meanwhile`, because of the new line from the switch. With its one word changed it passes, and I ran `off` and `leaving` again with it.

## What I tried to break, and couldn't
- **Nights that begin without `Ring`:** the second half of the last night and the visit begin on their own, but only before the story ends. Every story ring sets the flag to false. The bug-report power goes through the chain.
- **Lost, left, loaded:** the flag stays with the night through a loss, walking out, his lordship left standing and found again, and a load at any point. Nothing reads it while it is quiet, except "Not just now.", and that ends when the bolt does.
- **The help switched off in the middle:** the night still counts for nothing, the next one counts.
- **Two or three pulls:** one box, also with scripts that lose their turn. `Asking` is set before the first call to another script.
- **`Message.Show`:** -1 only comes from a message that isn't a box, and an empty property gives 0. The script checks its properties first, so neither can stop the chain.
- **The trigger that also answers the box:** the first button is today's ring. The second box opens straight after the first, so one long press might answer it too. Only the headset shows that.
- **A mod that lets the world run on:** walking off, leaving, a fight, the bell, somebody announced: he is asked nothing further and nobody comes.
- **Counters:** `Dawns` moves only if eight hours have passed, as when he comes home. `RedWas` is kept until the next new day and used once. `CameBits`, `Regulars`, `OddSeen` and `NightsKept` don't move. Nothing gets ahead of a player who never asks.
- **What people say:** the guard, the residents who helped and the slate only speak of what really happened. The servants say nothing about such a night. The bat's word about "tomorrow" stays true for the next ordinary ring.
- **Crews:** all six can come again and again. The writ, its chip and the letters aren't left a second time.
- **Frame rate:** nothing new is drawn and no timer runs. The work is one pull, and one `Dress()` after a won night, which a new day does anyway.

## Is it what the player asked for?
Yes. Story over, crews already beaten, nobody due, own module, own switch. Switched off, the chain is today's: 16 nights three ways without a difference. 36 nights, asked for and not, were the same in length, raiders and traps. The one gap is finding 1: "when nobody new is due" can become "nobody new is ever due again".

Sources: [UESP, steel](https://en.m.uesp.net/wiki/Skyrim:Steel), [CK wiki, Show](https://ck.uesp.net/wiki/Show_-_Message) (both read as search extracts).
