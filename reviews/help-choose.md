# Small help: who comes tonight (branch `wt-choose`)

## Spoiler-free
Once the story is over, pulling the chain asks a question first: whoever comes, somebody you have beaten before, or not tonight after all. The night you ask for is the same night it would have been, with the same pay, but it doesn't count toward anything the house gives you over time. Switch it off under "Small helps..." and the chain rings the moment you pull it, as before.

## How it goes
| Box | Buttons |
|---|---|
| "The chain is cold, and in no hurry. Is it anybody in particular tonight?" | Whoever comes / The tomb robbers / The grave brokers / The hired blades / Somebody else... / Not tonight |
| "There are others who know the way by now." (only after "Somebody else...") | The robbers, and hired blades after them / The Antiquarian / The Bailiff of the Pale / Not tonight |

- **A button is only there for a crew he has beaten.** "Somebody else..." is only there if the second box has somebody in it.
- **Who can be asked for:** waves 5, 6, 7, 8, 14 and 15. 14 and 15 appear together, once both have been, because neither returns by itself before that.
- **No box, and the chain rings as it does today:** story not over, somebody due, fewer than two crews to choose from, in a fight, on the house side of the curtain, outside the barrow, the bolt still on from the last night, or any property missing.
- **"Whoever comes"** is `Main.Ring(-1)`. **"Not tonight"** changes nothing.
- **"Beaten" means the night was won.** A night his lordship ended doesn't make a crew known, just as it doesn't for 14 and 15 today.

## Choices to check
1. **Visits (9 to 13) are left out**, although `PickNight` can send them again. Your order says visits stay out of reach. Wave 13 would also have paid full wages for about 11 seconds.
2. **Wages are the one thing choosing can speed up per minute.** Per bell they are the same (200, less 40 for each lost try, at least 75). But he can keep asking for the easiest crew: in the simulator an average player wins it every time in about 39 s, against roughly 65 s for an average ring. That is close to twice the gold per minute of raid, not counting the time to set up again. I left it, because the order says a chosen night has the same rewards. If you don't want it, the place is `Pay()` in `TM_Main.NightWon`.
3. **The box can appear before the hearth is lit**, as your conditions allow. The off switch is inside the house, so until then he can only answer "Whoever comes" (the first button).
4. **An older save starts with nobody known.** Crews beaten before this version aren't recorded anywhere, except 14 and 15. The box comes after two more wins.

## What a night moves
| Counter | Read by | Rung as today | Asked for |
|---|---|---|---|
| `Extras.NightsKept` | which night is next, the knock, gossip | +1 at the pull | no |
| `Extras.OddSeen` | which visit is next | +1 on every third night | no |
| `Extras.Regulars` | which plain crew is next, the letters | +1 for each one who runs | no |
| `Main.VeraOut`, `VesnaOut` | the guests who knock | set when that one runs | no |
| Letters from the crews, the bailiff's paper and his chip | what he finds afterwards | yes | no |
| `Caller.Consider()` | a guest knocks | when the count fits | no |
| `Castle.RaidsWon` | the dungeon's healing, stars, one servant | +1 | no |
| `Home.Keys` | the house's doors | +1 from step 3, up to 6 | no |
| `HouseNights.Kept` | who is due next | +1 | no |
| `HouseNights.CameBits` | 14 and 15 returning | set | already set |
| `Home.Dawns` | residents' days, gifts, arrivals, servants, who is due | +1 always | only if 8 hours have passed since the last new day, as when he comes home |
| Wages | gold | yes | **yes**, same amount |
| What the fallen carried | goes to the wages box | yes | **yes** |
| `Main.Tries` | the wage | back to 0 on a win, +1 on a loss | **yes** |
| `Main.Feared`, `Tidy`, `Kind` | only what people say of him | yes | **yes** |
| Parts on the board, the staff, the candles | the next night | restored | **yes** |
| Help he asked the house for | tonight only | used up on a win | **yes** |
| `Nights.Helped`, `LastPinches`, `LastFleds`, the guard's remark | what residents say | yes | **yes** |
| `Extras.Games` | things on the dice table | +1 | **yes**, but all five are out before the box can first appear |
| `Home.RedWas` (the sill) | the next new day | used by the new day straight after | kept until the next new day |
| `Choose.Beaten` (new) | this box | set, also while switched off | already set |

## How it is built
- `TM_Choose.psc` (about 150 lines), two Messages, seven globals for the buttons. No timer and no `Utility.Wait`.
- **The bell goes in the same breath as the answer.** Nothing waits between box and bell, so there is nothing to lose in a save. The wave and "asked for" are saved with the night.
- **Two pulls:** a flag is set before the first call to another script, so a second pull can't get past it. For one second after an answer, further pulls are ignored. If the flag is ever left standing, it stops counting after ten minutes or after the game is restarted.
- **After the answer everything is checked again:** still quiet, still there (within 250 units of where he stood), nobody announced meanwhile, help still on. Otherwise "Not just now.", or nothing if the bell has already gone.
- **Right after a night he asked for**, until the bolt is off, the chain says "Not just now." The scripts are still counting then, and a new ring would change what they count.

## Shared files
Seven commits starting with "SHARED:", 27 lines added and 6 removed. All of them hang on one saved flag that is only true after choosing somebody.

| File | Change |
|---|---|
| `TM_Night.psc` | new property `Chosen` |
| `TM_Main.psc` | `Ring` sets it; `OnGone` counts nobody; `Morning` calls `Dawn(!Night.Chosen)` |
| `TM_Extras.psc` | `OrdinaryDone`: no letter, no knock |
| `TM_Home.psc` | `NightOver`: no key, no `RaidsWon`; the sill is remembered until the next new day; tells the module which night was won |
| `TM_HouseNights.psc` | `Over`: `Kept` stands still, no second bailiff's paper |
| `TM_Annex.psc` | new empty function `Kept(int aiWave)` |

**Compared with the version before (commit 562e56e):** 24 lives of 18 played nights each, with loads and script delays, run in the old version, in this one switched off, and in this one always answering "Whoever comes" (160 boxes). All 187,604 snapshots and every script variable afterwards were identical in all three.

## Only the headset can show
1. Whether the trigger press that pulls the chain can also press the first button of the box. If so, he gets "Whoever comes", which is what the chain does today.
2. What happens if another menu or another mod's box opens in the same instant. I found no reliable source on how the game stacks them. The box does nothing until it is answered.
3. Whether two boxes in a row feel like too many for the second three crews.
4. With a mod that keeps the world running behind menus: whether walking off with the box open ends in "Not just now." The simulator says so.

## Headset test
| What to do | What you should see | What to report if not |
|---|---|---|
| After the story, win nights until the chain asks you something. Pull it twice quickly and choose "Not tonight". Pull again and choose a crew. Win, then look in the kettle. Then switch "Choosing who comes" off under "Small helps..." and pull once more | One box, not two, and nothing happens after "Not tonight". Then the crew you named, as strong as before, and wages, but no knock from the kettle. Switched off: the bell at once, no box | How many boxes came, which button you pressed, who came, whether the kettle knocked, and whether the box closed by itself |

## Tests
After a fresh build, one group after another, no failures: `play_`, `nights_`, `story_` (56 whole stories, with double pulls in them), `house_`, `annex_` (102 results, 21 of them mine), `files_`.

`checks/try_choose.py`, 21 questions, about 40 s:
- **Who is in the box:** every number from 0 to 19, alone and after others. Also with nobody setting anything: 34 nights one after another in two houses, where the box first comes when it should.
- **The same night:** 36 nights played twice, asked for and not, kept and lost. Raiders, traps, staff, candles, his health, pay and length are identical at every look.
- **"Not tonight":** about 9,800 values and the state of chance unchanged.
- **Counts for nothing:** 30 nights asked for in one day (kept, lost, ended by his lordship). No counter moved, no key, letter or knock, and the next ordinary night counts as one.
- **Never sooner:** 45 bells in two houses, one always asking when it can. It is never ahead in anything, and ends with fewer doors, days and people.
- **Loads:** 30, with the box open, between box and bell, at six points of the night, at its end and just after it.
- **Two and three pulls:** 64 times, also with scripts that lose their turn. One box each time.
- **While the box is open:** he walks off, leaves, is attacked, the bell goes, somebody is announced, the help is switched off.
- **In the middle of the night:** he leaves, his lordship is left standing and found again, the help goes off, or off and on.
- **Every property missing.** Whole lives of 60 days: 8 in the check, and 64 more once by hand (835 nights asked for).

**Do the tests notice?** I broke 31 lines one at a time, in my script and in the shared ones. 30 were caught, after I improved the tests for two that weren't at first. The last changes nothing: it notes down a visit in a bit nobody reads.

## Looked up
- `Message.Show()` waits for the button and returns -1 at once if there was no box: https://ck.uesp.net/wiki/Show_-_Message. The script treats -1 as "Not tonight".
- Any call to another script can let a second event into this one, so the flag has to be set first: the wiki's threading notes, read only as search extracts (https://falloutck.uesp.net/wiki/Special:MobileDiff/7086).

## Frame rate
Draw calls 0, triangles 0, in every view. The script runs only at a pull of the chain and once after a won night.
