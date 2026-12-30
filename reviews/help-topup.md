# Top me up at the door (branch wt-topup)

## Spoiler-free
The basket by the door can now fill your pack as well as empty it. Press it and choose "This is what I carry" once: it remembers how many arrows, bolts, potions, poisons, food, lockpicks, soul gems and scrolls you have on you. From then on the same box also has "Top me up", which brings whatever you are short of out of your own chests and says what the house couldn't find. It never takes anything from you, never brings more than you said, and never touches weapons, armor, books, keys or gold. "Put things in" is the basket you know. Settings, "Small helps..." switches it off: then there is no box, and the basket opens at once, as before.

---
SPOILERS BELOW

## Changes in shared files
1. `checks/world.py`, commit d3cbdb8 ("SHARED: ..."), two lines: `Utility.IsInMenuMode()` gets an answer (no, unless a test sets `w.inmenu`), and `GetFormID()` works for the game's own things (it raised an error before). Needed because `every_last_thing` in checks/house.py presses every button of the new boxes. What it answers for our own things is unchanged.
2. `data/formids.json`: two new ids (13186, 13187), written by the build.
3. Nothing else. No meshes, switches, masters, rooms or people. Draw calls and triangles added: none.

## How it works
- **Two boxes instead of one with a hidden button** (`TM_TopUpMenu`, `TM_TopUpAgain`): "Top me up" is only there once something is remembered, and no new global was needed. Button 0 is always "Put things in"; it returns False from `Opened`, so `TM_Home` does exactly what it did.
- **No box at all** when switched off, in a raid, with the house shut, in a scene, in combat or with a menu open. The same is asked again after he has chosen, because a box can stand open for a long time.
- **Remembering**: an explicit list of types, minus the mod's own (`Sort.Ours`), bound arrows, and anything with VendorNoSale. At most 64 kinds, those he has most of, and one line says so. The new list replaces the old one only when it is complete. The pack is read from the last row to the first, and again until a whole round finds nothing new (at most five rounds).
- **Filling**: `min(missing, what the chest has)`, one `RemoveItem(form, n, True, PlayerRef)` per chest, first the chest where the thing belongs, then the others. Only `Sort.Chests`, only in open rooms. The armory chest, treasury chest, tray and residents are never asked. If the basket still holds something, the sorter empties it first.
- **Twice at once after a load**: each kind's number is taken before anything is done with it, so two running copies can't both bring the same kind.
- **Bell, leaving, switching off**: ends where it stands and says nothing.
- **Things that no longer exist**: a removed mod's item isn't None but has form number 0; a potion he brewed (0xFF......) may be gone, or its number may belong to another brew, which its name shows. Such a thing is named once as missing and then forgotten.

## Where I decided something
- The line says "Still short of X, Y and 3 more", not "the house is out of X": some could lie in the armory or treasury, which it doesn't look into.
- Arrows in his quiver count. "Nothing worn" is about armor and jewelry.
- Torches are not on the list, and neither is food the game files as an ingredient (garlic, salt).

## Known limits
- **One or two kinds can be missed** if a room is lit within about two seconds of the press: the sorter is then carrying things between two chests, and they are in neither. Measured with slow scripts, 320 tries: at most two kinds, nothing lost, and a second press brought all of them. The line says "Still short of ..." although the house has it. A cure would need `TM_Sort.Busy` to be readable, which is a shared file, so I left it.
- **Two brews of his with the same name and different strength** can't be told apart if the game reuses the number.
- **Soul gems he filled himself** have the same form as empty ones. A script sees one kind and may bring either.

## What the real game does, and how sure I am
The Creation Kit wiki and the Nexus forums can't be opened from here. "Search" means I read only the search engine's summaries.

| Question | Answer | From |
|---|---|---|
| `RemoveItem` with more than there is | moves what is there | search; we never ask for more anyway |
| A saved form of a removed mod | a placeholder with number 0, not None | search |
| Timers while a menu is open | they wait | search; the script also checks by itself |
| **Stolen things** | **Not found out.** No source settles whether `RemoveItem` with a destination keeps the owner. It is the same call the sorter and "put the rest back" use, so topping up adds no new kind of risk. Which part of a mixed heap comes can't be chosen. | search |
| Too heavy | the things arrive all the same; he then can't run or fast travel, and the game says so itself. We neither check nor warn. | memory, not looked up |
| A brewed potion forgotten with its last bottle, number reused | probably; handled either way | memory, not documented |

## Tests
Run on 5a850f9 unless noted. The simulator is not the game.

| What | Result |
|---|---|
| `checks/try_topup.py` | 11 questions, 0 failed |
| `checks/run.py annex_` | 92 questions, 0 failed |
| `checks/run.py house_` | 2 questions, 0 failed (48 whole lives, 61 single questions), run on 6ce1e9f |
| `checks/run.py files_` | 6 questions, 0 failed, run on 6ce1e9f |
| Plugin build | passes, run on 6ce1e9f |

After 6ce1e9f only `checks/try_topup.py` changed. The other groups of `checks/run.py` were not run, although `checks/world.py` serves them too.

What the 11 cover: 200 random houses counted to the last arrow over all chests and his pack (2115 moves, every one looked at as it is made); the basket with the help on, taught, off and absent, compared; what is and isn't remembered; up to 500 kinds, and 60 packs that change while being counted; removed mods and reused numbers; 903 loads in the middle; bell, raid, leaving, shut house and switching off in the middle of both jobs; 16 boxes answered after something had begun; double presses, menus opened in the middle, things still in the basket; every line's length (longest 78 letters); each of its own properties missing; 48 days of use.

**Do the tests notice mistakes?** I broke the script on purpose in 26 ways; 25 are caught. The other one looks into the first chest a second time, which moves nothing.

**One slack in my tests:** `twice` allows up to three kinds missed in the lit-room case above, and then demands all of them on the next press.

Real mistakes the tests found in my first version, now fixed: after a load the final line could be said while the other copy was still packing; and kinds could slip past when rows moved during the count.

## What only the headset can show
- Whether the box comes up cleanly when the basket is pressed by hand, and doesn't come twice.
- How long counting and filling take with a real, full pack.
- Whether stolen things come back still marked as stolen.
- Whether a brew of his own is still known after the last bottle left his pack, and after a load.

## Headset test (one row)
| What to do | What you should see | What to report if not |
|---|---|---|
| With arrows, a few potions (one brewed yourself) and lockpicks on you, press the basket by the door and choose "This is what I carry". Put some of each in with "Put things in", wait for "Put away", then press again and choose "Top me up". If you have a stolen potion, let it be one of them. | "Counted. N kinds of things, ..."; after "Top me up", within some seconds, "Packed. You have all you like to carry.", and the same numbers in your pack as at the start. If the house is out of something: "Still short of ..." with its name. | Any number that differs from before, and of what; how long it took; whether the box came twice or not at all; whether your own brew came back; whether the stolen one is still marked stolen. |
