# Send things to market (branch wt-market)

## Spoiler-free
Press the chest for everything else and it asks first: open it, or put things out for the market. The game's own window opens then, and what you move there from your pack goes, and nothing else; the chest itself is never searched. You are told how many things it is and what they fetch, and asked once more; the first button is always "No. Put it all in the chest". They go before the next morning, and until then the same press gives you all of it back. In the morning the gold is in that chest: a third of what each thing is worth, at most 750 gold a day. What is too much for one day stays in the chest. Keys, favorites, what you have on, one of a kind pieces, the only copy of a book and everything that belongs to the house come straight back to your pack. It needs somebody in the house who can go; until then, and with "Things to market" switched off under "Small helps...", the chest simply opens.

**The clause for the promise** (`README.md`, "Nothing you keep in the house is ever lost."):
> Nothing you keep in the house is ever lost. The one thing that leaves is what you put out for the market yourself and say yes to, and until the next morning you can have that back too.

---
SPOILERS BELOW

## What was decided, and why
**What goes: only what he puts in a sack by hand, in the game's own window.** The brief's two ways were "all that is in the chest" and "what I put in here since I opened it". The chest is a bad place to sell from: the basket sorts things in there by itself, things wait in it for a room, he throws things in to keep them, and other mods add to it. "Since I opened it" needs a list of the whole chest before and after, and still can't tell his hand from the basket's. So there is a second container, the sack ("For the Market"), inside the chest and never seen. It opens as a window, it is empty when he begins, and only it is ever sold from. The window also shows him what a script can't: that a blade is sharpened, named or enchanted. And the game itself doesn't let quest items out of his pack there.

**The steps** (`Far`): 0 empty; 1 something is in the sack without a yes, which belongs in the chest; 2 he has said yes; 3 the dawn has come. Everything that isn't clearly 2 or 3 ends in the chest.

**Three presses of his own** before anything is on its way: the menu, the window, the question. No menu's first button sends; in the question it puts everything into the chest.

**Between the yes and the dawn** the press shows what is waiting, and offers: open the chest, look through it again, I've changed my mind, never mind. Looking again makes the yes void; he is asked anew.

**At the dawn** nothing is moved yet. The things are sold when he is at home and it is quiet, because moving things between containers that aren't loaded is said to lose them. Gold first, then the things, each number crossed out before it is used. No price, no sale.

**Never sent** (back in his pack, with one line that says why): keys; gold; this mod's own things (by form number, so new ones are covered too); favorites and what he has on (written down before the window opens, because the mark goes when the thing leaves the pack; by kind, so a second one of the same kind stays as well); no value, or less than one gold for the lot; not playable; what carries `VendorNoSale`, `DaedricArtifact`, `VendorItemDaedricArtifact`, `MagicDisallowEnchanting` or `ReusableSoulGem`; the last copy of a book (his pack and the ten chests are asked, not the basket or a shelf; one stays, the rest may go).

**Sharpened, enchanted, named, filled:** the value a script reads is that of the plain thing. If a weapon, armor or soul gem is in the sack, the question says in words that they fetch the price of a plain one. Of those all of a kind go or none, because nobody can say which one of two leaves.

**Over the limit:** arrows, ore and the like are split; blades, armor and soul gems are not. What stays is in the chest, and the question says how many.

**Who:** Aslaug or Tove, if she lives there, he has met her, and she hasn't said yes to something else that day. If both can, they take turns. Being sent doesn't count as her "yes" for the day (that would be a change in `TM_Household`).

**Switched off:** what is under way goes to the chest at once, or as soon as he is home, with one line. Then `Opened` returns False and the chest opens with one press.

## What a script can't see
- **Things a quest will want later.** Only what the quest has marked now is held back, and that is done by the game's window, not by us. An ingredient or a book somebody will ask for next week looks like any other. That is why the question comes, why it can be taken back, and why favorites never go: marking it is the way to be sure.
- **Things a quest holds on to without marking them as quest items.** They can be put in the sack like in any chest.
- **Which one of two alike is the special one,** and whether a thing is stolen. Stolen things are sold like others, and stay stolen if they come back (they are moved with their owner kept).
- The price of a potion he brewed himself: whatever the game says for it. Nothing I found says for certain.

## Changes in shared files
None. `data/formids.json` has 8 new lines (it changes by itself). No mesh, switch, master, room or person is new; the sack uses the empty mesh the armory's tray uses.

## Cost
0 triangles and 0 draw calls in every view. Script: with nothing under way, one question to the sack every tick. Turning out a full pack asks about each kind once; with more than 100 kinds he is told so ("You turn out your pack...").

## Not endless gold
His own loot, a third, rounded down per kind, one sale per dawn, 750 at most. A dawn is at most every eight hours of the game (`TM_Home.Dawn`), so somebody who sleeps three times a day gets at most 2250, and has to carry things home for it. The gold is put in the chest, not in his pack, and no skill hears of it.

## What only the headset can show
1. Whether the window of a container that can't be seen opens at the press (the armory's tray works the same way and hasn't been seen in the game either). If it doesn't: nothing happens, nothing is lost, the chest still opens.
2. Whether the question comes right after the window is closed.
3. Whether the numbers stand in the box. No other box of the mod has numbers in it (`%.0f`).
4. Whether a sharpened, enchanted or renamed piece is still that after "I've changed my mind". The same for one that is refused and comes back to the pack, and for one that is too much for the day (these two go by another call, see the engine facts). The pretend game only follows our rule for it, so the checks don't prove this.
5. How long the pack takes with 200 kinds in it.

## Headset test (one row)
| What to do | What you should see | What to report if not |
|---|---|---|
| When somebody lives there who can be sent: put a sharpened weapon you don't need, some junk and a key in your pack. Press the chest for everything else, "Put things out for the market...", move the three over, close the window. Say "Send it to market". Press the chest again: "I've changed my mind", and look in the chest. Then do it once more, say yes, and sleep there until morning. | The window, then the question with two numbers in it, and one line that keys don't go. After changing your mind the weapon is in the chest, still sharpened. In the morning one line with the amount, and that much gold in the chest. | Whether the window came; whether there were numbers in the question; whether the weapon was still sharpened; the gold you were told and the gold you found; anything that is missing. |

## Engine facts looked up
- `GetGoldValue` gives the base value, without his enchantments or sharpening: Creation Kit wiki, [GetGoldValue](https://ck.uesp.net/wiki/GetGoldValue_-_Form); [Nexus forum](https://forums.nexusmods.com/topic/5548352-le-endless-frustrations-with-container-inventories-andor-player-modified-items). It is why the box says "the price of a plain one".
- `RemoveAllItems`: both containers should be loaded, and it may finish a moment later: Creation Kit wiki. So nothing is moved unless he is there, and what is still in the sack is tried again.
- `GetNthForm` over a pack is slow and depends on its size: [Nexus forum](https://forums.nexusmods.com/topic/6580351-le-need-help-speeding-up-my-script), [wiki](https://ck.uesp.net/wiki/GetNthForm_-_ObjectReference). How long one call takes isn't said anywhere I could find.
- The wiki couldn't be opened from here; I had search summaries of it. Not found either way: whether sharpening survives `RemoveItem` into another container, and whether the menu events come for a container a script opened. For the events there is a timer beside them, so the module doesn't need them. The other one it does lean on, as the basket and the armory do: "I've changed my mind", "No" and switching off move everything with `RemoveAllItems`, but what is refused goes back to his pack, and what is too much for the day into the chest, with `RemoveItem`, all of a kind at once.

## Tests
All on this branch, one after another through `heavy.sh`:

| What | Result |
|---|---|
| `plughere.sh` | passes: 63 of 63 scripts compile, 3856 object properties checked |
| `checks/run.py house_` | 2 checks, no fault (48 whole lives, 61 single questions) |
| `checks/run.py annex_` | 96 checks, no fault, 15 of them these |
| `checks/run.py files_` | 6 checks, no fault |

`house_` and `files_` ran on commit 37e8b5b. After that only `checks/try_market.py` changed (names of the checks, and the question `one_chest`); `annex_` ran with that.

`checks/try_market.py`, 15 questions. The pretend game only counts things, so for this file its boxes know special pieces, stolen goods, windows that come late, and complain when something moves while he is away; all of it is put back afterwards.

| Question | What was tried |
|---|---|
| words | the six boxes: length, order of the numbers, the first button never sends; the sack: no respawn flag, hangs on the house's switch |
| sums | 300 random sacks: said = gone = paid, never over 750, gold there before anything is gone, nothing missing, nothing made anew |
| never | 165 forms of the house's own, keys, gold, no value, the five keywords, marked and worn things, last copies, a quest's thing |
| not his word | 12 full chests with the basket emptied into them: nothing out of them goes |
| one chest | the 4 other chests that ask, and the basket, are what they were |
| back | 40 times no, a changed mind, half of it out again |
| somebody | neither there, not met, spoken for, one, the other, taking turns, gone while he chooses |
| loads | 100 sacks with a load somewhere, 12 of them before the yes; also a load that doesn't start the clock again |
| slowly | 48 times with scripts that have to wait their turn |
| dawns | two at once, a week late, while he is away, while he is choosing, at the limit day after day |
| bell | 12 moments: nothing said, shown or moved until the night is over |
| middle | 26 moments: leaving, or switching it off and on again, also from afar |
| off | the same six days with the module and without it: same words, sounds, things and memory of every other script |
| odd boxes | late, unstopped and stuck windows, half heaps, a mod that fills every box, one that is gone, somebody who never put the lock back, every list and box empty |
| life | twice 34 days from the first door on, selling daily: 32 times to market, 7 times taken back, every thing accounted for |

**Do the checks notice mistakes?** I broke the script on purpose in 46 ways (`$S/w/mutant.py`). 40 were noticed. Not noticed:
- four second locks behind a first one: the list `Ours` (the form number covers it), the turn asked again after the question, `Bell` and `Leave` stopping it (each time "is it quiet" says no as well);
- "no price, no sale" by itself: the check before it catches the only way I know to get there;
- the sum of a very big heap done the other way round. The game's whole numbers end at two billion and the pretend game's don't, so this is only reasoned, not tested.

**Found on the way and put right.** By the checks: the call "he has come in" could arrive late and undo what he had just begun; what is refused could have been handed over half a second after he had left. By reading, each with a question of its own now: a dawn while he was turning out his pack could have ended in a sale without gold; something a mod put into the sack a moment before he pressed would have gone with the rest.

