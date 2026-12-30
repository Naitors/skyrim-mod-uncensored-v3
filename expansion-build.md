# STOP: SPOILERS BELOW

This file contains the whole surprise of the next part: places, people, secrets and the ending.

**If you are the person this mod is for, close this file now.**

Do not scroll. Put it in the root of the `skyrim-mod` repository, next to `sealed-build.md`, and hand it to Claude Code.

Nothing on this first screen gives anything away.

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;


**Last chance to turn back. Everything after this line is spoilers.**

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;


---

# Build order for Claude Code: "The Rest of the House"

Version 2.0 of "Who Lights the Candles". You are building it alone, from first step to final report, on top of the finished version 1 in this repository.

Read in this order before you touch anything: this whole file, `sealed-build.md`, `PROGRESS.md`, `REPORT-SPOILERS.md`, `data/tuning.json`, `tools/layout.py`, `tools/texts.py`, `tools/spec.py`, then every script in `src/papyrus/`. Then add a "Version 2" part to `PROGRESS.md` and begin Stage 0.

**The one-line idea.** The Warden's Nook was never the house. Behind a plastered-over door are a cold hearth and six shut rooms, each with somebody's name on it from before. Open one, and by morning she has moved back in.

**The one-line feeling.** You come home, the house is glad, and six people tell you so without once saying it.

**What the player asked for, in his words.** A home he would choose over any other house in Skyrim: warm, cozy, lived-in, practical, everything close together. Spooky, funny, lovable residents, mostly women, all adults, none of them ordinary. Real romance that is easy to start and easy to follow. The home, the residents and the raids all making each other better. Fun first.

---

## 1. Which rules win

1. The limits below, honesty, and the safety of his PC and his saves.
2. The old save keeps working (section 3).
3. This file.
4. `sealed-build.md`.
5. Fun and extras.

The player wrote a new brief and said: where it disagrees with `sealed-build.md`, the new brief wins. This file is that brief, designed. So **this file beats `sealed-build.md`**. Wherever the two disagree, change the old rule, and change the old automatic check so it enforces the new rule. Don't leave a check guarding a rule that no longer holds, and don't quietly drop one either: write each change in `PROGRESS.md`.

### What changes in the old rules

| `sealed-build.md` said | Now |
|---|---|
| §1 limit 3: adult content only for the living, "never the dead" | See limit 3 below. The new residents include a ghost, a vampire and an embalmer who is long past living. They think, speak and choose, and he asked for romance with them. The mute staff stay out of it for ever |
| §5: one small cell, six areas | Still one cell. A wing of seven rooms is added to the west. The six old areas don't change shape, contents or mood |
| §6: "None of the staff speak" | Still true of the seven staff and of Hakkeld. The six new residents talk a great deal |
| §14: at most 13 active actors in the cell | During a raid: exactly as before, because the wing is shut and switched off (section 11). Between raids: the seven staff asleep, Ketil, at most one caller, and in the castle at most thirteen people up at once, two of those places kept free for whoever he brings |
| §15: one optional adult extra, Vero or Vesna | Those two as built, plus any resident who is an established partner (section 8) |
| §16 check 5: only the two callers may take part in adult content | The two callers and the residents (six, and later the lady and her guard), each only once she is a partner; and Aslaug and Tove of the household, each only on a day she has said yes. Everyone else is still shut out by name |
| §18: install into a new profile | Version 1 is already installed, in the profile `Tallowmound`, and a save has it. Version 2 replaces the mod folder in that profile and must load on that save |
| §7: 80 to 110 minutes | Unchanged for the story. The new part is three to four hours spread over several visits, and then somewhere to live |
| §4: "There are seven candles. That is the whole interface" | Unchanged and protected. Nothing in the wing is ever counted, wakes anybody, or changes what the seven mean |

Everything in `sealed-build.md` that this table and this file don't contradict still stands: full autonomy, the voice, the realism rules, the technical rules, the safety rules, the honesty rule.

### The limits

1. **No jump scares.** Every new person is first seen from at least four metres, in good light, not moving toward the player. Nothing opens, drops or speaks suddenly next to him unless his own hand did it a moment before.
2. **VR comfort.** No forced camera movement, nothing essential on the floor, everything doable seated, every hand action has a point-and-press twin.
3. **Adult content is optional, and it is somebody else's.** This mod ships none and writes none. If OStim is installed, one extra choice can appear with a resident who is an established partner: all four of her moments done, adult and willing. The Kynreeve's contract is no bar, signed or not: it binds her to the dusting, never to him, and she says so herself before anything begins (section 7). It calls OStim's own start with what MGO already has. Never the seven staff, never Hakkeld, Hildrun, Brother Aldous, Hrodgir, Ketil, any raider or any guest. Never coercion. The only others are two of the household, Aslaug and Tove (section 7): each asks first, herself, and may say no on any night. With OStim absent nothing looks missing.
; refactored checks removed
5. **The old save survives.** Version 2 must load on a save made with version 1, at any point of the story, without losing anything.
6. **Nothing outward spoils it.** The player is the audience. Chat messages, commit subjects, `README.md`, `REPORT.md` and the installer's own output stay spoiler-free. Spoilers live only in this file, `PROGRESS.md`, `REPORT-SPOILERS.md`, the source and the data.

---

## 2. How you work

`sealed-build.md` §2 applies in full: work alone, ask nothing, decide and write the reason down, try three real fixes before a fallback, keep `PROGRESS.md` current enough for a fresh session to continue, commit after every passing check. Work on a new branch from the version 1 commit. Push it when a stage passes, if you can. Never rewrite history, never push to the default branch.

Four additions.

**Find out where you are.** Version 1 was built in a cloud container with no game files. That decided a great deal. In Stage 0, establish which of these is true and write it at the top of the Version 2 part of `PROGRESS.md`:
- **PC mode:** you can read the game's own files and the Mod Organizer folder (directly, or through a remote-device tool). You may then read real record data and real meshes to check your work. You still never copy any of them into the package or the repository.
- **Cloud mode:** no game files. Everything vanilla is referenced by FormKey only, exactly as in version 1, and every claim about how a vanilla thing looks or fits is a guess to be listed for the headset.

Most of this file is written so that cloud mode produces a complete mod. Where PC mode allows something better, it says so.

**Design the risk out.** Nobody has played version 1 in the headset yet, and nobody will have played version 2 when you finish. So every look, every vanilla object and every hand trick in this file has a version that is certain to work and reads as intended, and the fancy version sits on top as something that can be switched off without anyone noticing a hole. Build the certain version first, every time.

**The honesty rule, again.** Say "passes automatic checks" and "not yet played". Never more.

**The voice.** Short sentences, dry, specific, kind underneath. Nobody in these texts is trying to be funny. The residents talk far more than the Ledger ever did, and that makes the rule harder to keep and more important. Read every line aloud. If a line explains its own joke, cut the explanation. If two residents could swap a line, rewrite both.

---

## 3. What is already there, and the laws of the old save

### What version 1 can really do

You'll read the source yourself. This is the short list of what the design below leans on, so you can check that I leaned on real things.

- **The building is generated.** `tools/layout.py` holds axis-aligned rectangles (`REGIONS`: x0, x1, y0, y1, ceiling, style, navmesh flag). `tools/shell.py` builds walls, floors, trims and collision from them. Where two regions share an edge there is an opening as high as the lower ceiling; a door is a small low region between two rooms. Floors are flat at z = 0 everywhere. There are no stairs and the generator has no idea what one is.
- **Navmesh comes from the same rectangles**, one island per flag. Flag 1 is where raiders walk, 2 is the Nook, 0 has none (the Warden's passage).
- **Models and textures are synthesised** (`props.py`, `meshlib.py`, `textures.py`): static meshes with collision, simple swaying controllers, flame cards. No skinned meshes, no animation, no faces.
- **Things worn by people are not armour.** Haldrek's hats are small static meshes hung on the head bone as the hit-effect art of a constant ability (`worn_*` in `props.py`, `TM_Hat_*` in `spec.py`). That trick is how every new resident gets her signature piece.
- **People borrow faces.** Every NPC is an own record that takes its traits from a vanilla NPC through a template, so no FaceGen of ours exists to go wrong. The price: race, sex, skin, hair and voice type come with the face and can't be changed.
- **People are steered by script, not by schedules.** Packages carry a condition on `Variable01`; a script sets the number and re-evaluates. Idles are played by name.
- **Talking is two things.** Choices are message boxes with buttons. Spoken lines are subtitles over silent sound files of the right length, said by a hidden talking activator moved to the speaker (`TM_Voice`). The mod ships without voices and is complete without them. **Changed later by the player:** voices may be made on his own PC, and then the speaker says the line with her own mouth. See "Voices" at the end of this section.
- **Hands are read from the skeleton** four times a second near a candle (`TM_Hands`). HIGGS adds a drop event. PLANCK is told to leave our people alone.
- **Raids are directed, not simulated.** `TM_Night` knows where every raider is on a 14-step walk, fires traps itself, and has clean entry points: `OnTrapFired`, `ShakeAll`, `OnCandle`, `OnRaiderDown`, `OnRaiderFled`. `TM_Candle.SetLit(lit, who)` is the single truth about who is awake.
- **The offering grammar exists.** Soup on Sigga's ledge, a sweetroll for Hakkeld, a hat for Haldrek, the good cup on the pedestal. You set something out before the bell and somebody is better for it. The whole new part speaks this grammar.
- **The checks run the real scripts** in a pretend Skyrim (`checks/papyrus.py`, `world.py`, `story.py`, `odds.py`). They find dead ends and broken rules. They can't see.
- **It is already a house, technically.** The location has `LocTypePlayerHouse`, the cell belongs to the player and its zone never resets, there is a bed, a fire and a kettle.

### The laws of the old save

A save made with version 1 will be loaded with version 2's plugin and scripts. Skyrim keeps a great deal of a mod inside the save. Read "Save File Notes (Papyrus)" on the Creation Kit wiki before Stage 1 and follow it where it is stricter than this list. As far as I know, these hold:

1. **Same plugin, same names.** `Tallowmound.esp`, mod folder `Custom - Tallowmound`, same script names.
2. **`data/formids.json` is append-only.** No version 1 id changes or disappears. The build fails if one does.
3. **Nothing from version 1 is deleted.** Not a record, not a placed reference, not a script, not a property. What is no longer wanted stays and does nothing.
4. **Property values are baked.** Any value version 1 gave a script property is in the save, and the save wins: numbers, references, and whole arrays (the raid tables in `TM_Night`, the nine candles in `TM_Main`, Ketil's six remarks). Editing those in the plugin changes nothing for an old save. So no new behaviour may depend on a changed value of an old property.
5. **Code is not baked.** Function bodies are replaced on load. Old scripts can be given new code freely, provided no function was halfway through when the save was made.
6. **New properties on old scripts may or may not arrive filled.** Don't find out in the headset. Every old script that needs a new thing gets it through a helper that tries the property and, if it is empty, fetches the form with `Game.GetFormFromFile` by its pinned id. Generate the ids into a small script of constants at build time.
7. **A running quest doesn't grow aliases.** Never add an alias to a version 1 quest. New people live on new quests.
8. **New quests may not start by themselves** in an old save, whatever their flags say. `TM_PlayerAlias.OnPlayerLoadGame` already runs on every load and its code will be new: have it call one `Upgrade()` that starts whatever isn't running, and call the same thing from `TM_Main.Enter()` as a second chance. Regenerate the `.seq` file.
9. **Don't move or re-purpose a version 1 reference.** New things are new references. A shell mesh may change (it's a file), the record that places it may not.
10. **Message buttons are data, their numbers are code.** Add buttons only at the end.
11. **Going back is not supported.** Once a save has seen version 2 it stays there. Say so in the readme in one plain line.

Check 13 (section 12) enforces all of this by running version 1's own scripts to several points, swapping in version 2, and playing on.

---

## 4. The design on one page

### The loop

```
keep the barrow for a night  ->  a key comes loose in the kettle
        ^                                   |
        |                                   v
her help makes the next          open one of six chalked doors, 
night go differently             light its fire
        ^                                   |
        |                                   v
she likes to be asked   <-   by morning, somebody has moved back in
```

Raids pay for rooms. Rooms bring residents. Residents change raids. And at every turn of it the house is a better place to be standing in.

### The grammar

Every resident is the same six things, which is what makes six of them buildable and readable:

| | What it is | Example |
|---|---|---|
| **A room** | Useful to the player whether or not she is in it | The smithy has the forge |
| **A paper** | The document that explains why she is here, with one line the player can sign | A contract, a lease, an unpaid bill |
| **An asking** | One small thing set out before the bell | A bottle on her sill |
| **A help** | What she then does during the raid, once, by herself | The last robber in line isn't there any more |
| **A gift** | One small thing left for him some mornings | His cuff, mended |
| **refactored** | The romance, in order, one per morning at most | Section 8 |

The papers are the running joke and the spine: version 1 began with a lawyer's letter and a will, and the dead in this hill turn out to be held together by paperwork. A contract paid by the word. A lease older than the roads. A bill unpaid for four thousand years. A standing order nobody has ever settled. A register with one line left blank. And one resident with no paper at all, because ink runs, which turns out to be the loneliest thing in the house.

### What I cut, and why

Think big, then cut. These were on the table and are not to be built:

- **A building-materials economy.** Gathering planks to raise walls is filler in a mod whose player is bored by filler. One key per kept night is clearer and is earned.
- **Residents fighting raiders in the halls.** Combat AI, pathing and PLANCK in the one part of version 1 that is tuned and checked. Every help is a director effect instead, like the traps. It is also funnier when nobody sees her do it.
- **A new trap type in the sockets.** The sockets' tables are baked in old saves. The smith improves a trap that exists.
- **Residents as followers.** None of them ever goes adventuring with him. That is the point of a house.
- **Marriage, approval meters, jealousy.** He asked for none of it. Nobody keeps score and nothing can be ruined.
- **Stairs, a lower floor, an exterior.** The generator is flat. The cellar is a long cold passage away, which does the same job.
- **Generated voices.** Silence with good subtitles, as in version 1. *(Since changed by the player: see "Voices" in section 5. Nothing generated is ever in the package.)*
- **FaceGen, skinned clothes, new animations made by code.** Nobody here can look at the result.

---

## 5. The house

### Plan

The wing lies west of the Warden's passage, a few steps from the Nook's back door. It is a hub: one hall with the fire in it, and every other room one doorway away (the Well, one short gallery away). From the middle of the hall to any workbench, bed or chest is under ten metres.

Add these to `REGIONS`. Units and axes as in `layout.py`. They are starting values: adjust them if a check or a render says so, but keep the hub.

| Name | x0, x1 | y0, y1 | Ceiling | Style | What |
|---|---|---|---|---|---|
| `HW` | -832, -736 | 1344, 1440 | 176 | rough | The plastered door, off the west wall of the passage `W1` |
| `H` | -1472, -832 | 1280, 1920 | 288 | house | **The Hearth Hall** |
| `HE` | -1516, -1472 | 1728, 1888 | 208 | rough | the storm window's embrasure ("Far north", below) |
| `HF` | -1296, -1200 | 1216, 1280 | 192 | rough | door |
| `FG` | -1440, -960 | 736, 1216 | 272 | rough | **The Smithy**, behind the kitchen flue |
| `HL` | -1040, -944 | 1920, 1984 | 192 | house | door |
| `LQ` | -1152, -832 | 1984, 2368 | 256 | house | **The Bedchamber** |
| `MC` | -992, -864 | 2368, 2528 | 176 | rough | the cupboard off it: a real room, absurdly small |
| `HS` | -1472, -1376 | 1920, 1984 | 192 | house | door, in the hall's north-west corner |
| `ST` | -1760, -1376 | 1984, 2368 | 240 | house | **The Stillroom** |
| `HP` | -1312, -1216 | 1920, 2432 | 208 | house | **the Gallery**, a passage north between the stillroom and the bedchamber |
| `WL` | -1504, -1056 | 2432, 2880 | 304 | rough | **The Well** |
| `HN` | -1536, -1472 | 1616, 1712 | 192 | house | door |
| `SW` | -1920, -1536 | 1472, 1856 | 240 | house | **The Linen Room** |
| `HC` | -1728, -1472 | 1312, 1408 | 176 | rough | the cellar passage, long and dim (never black) |
| `CR` | -2176, -1728 | 960, 1408 | 208 | rough | **The Cellar** |

I ran these against the version 1 rectangles in `layout.py`: no overlaps, all fifteen intended openings and no others. The tightest gap between two rooms that don't connect is 64 units; the hall's nearest corner is about 70 from the Nook's, and the smithy is 160 from the Nook's west wall. Check again after any change, because two regions that share an edge get an opening whether you meant one or not.

- All of it is navmesh flag **3**, a new island. `W1` stays at 0. So the home island touches nothing a raider can walk on, and no resident can wander into the barrow.
- A new wall style **house**: limewashed stone in a warm off-white, a floor of wide boards, dark timber ribs across the ceiling. Synthesise it in `textures.py` like the rest. If it won't come out looking better than `rough` in the renders, use `rough` with rugs and hangings and say so.
- `checks/world.py` has a floor grid that starts at x = -880. Widen it to at least -2240.
- The hall is not in `BIG`: no plinth, no frieze, no cornice. Those are for the dead.

### Version 3: the castle

**The plan above is history.** On 28 December 2026 the player asked for a vast ruined castle that heals as he gets on, and a day later for smaller floors at the same height, with everything filled. Both
requests are in `PROGRESS.md` under "Version 3", with the floor plan, the four states and how it is built. Where they differ from this file, they win. Still in force here: the people, the words, the nights,
"Warm inside, solemn outside" (the way below stays solemn in every state), "Far north", "Lived in" and "How the eight look". The laws of the old save (section 3) no longer hold: nobody had ever played.

### The three later rooms, and the servants' hall

*Asked for by the player on 29 December 2026 (his words, the sizes and the places are in `PROGRESS.md`). No more rooms after these. Each minds itself: `tools/annex_<name>.py` and a script that extends `TM_Annex`.*

- **The bathhouse** (`TM_Bath`), off the garden. In the ruin it is frozen over and does nothing. From Sheltered on he can walk into the hot pool and the cold one. After eight seconds further in than the first step he gets a small bonus that ends by itself: hot, health and stamina come back faster for ten minutes; cold, a little more stamina and less harm from frost for five. One or the other, once each time he goes in. The towel on the kerb sits him down in the water. At ten and eleven in the morning, and at three and four in the afternoon, up to two of the six who have settled in sit on the edge, dressed, with their feet in.
- **The kitchen** (`TM_Kitchen`), east of the long table. Mealtimes are seven to nine, twelve to two and six to nine. In the first hour two of the residents who have settled in are at work there, never the same pair twice running and never Quintilla. After that the meal is on the long table, and he can take one plate of each meal a day. Nothing is laid while he could see it happen, and nothing at all in the ruin or with none of the six at home. The oven bakes five things, an hour each, from what he brings. Two real beds in the nook are for followers.
- **The armory and training floor** (`TM_Arms`), upstairs off the gallery. A hundred and twenty places for his own things: six stands, five racks, three cases, a cabinet, a rack for arrows. He hangs things up by hand or from a menu. What fits nowhere goes into the chest in the room. The stands and what is on them stay where they are through repairs and reloads. When the bell of a raid rings, what hangs there is switched off, so that nobody who gets in can take it, and it hangs there again when the house opens; nothing is moved or written down for that. Three dummies lean when hit, three targets shiver and count on a board, and none of them teaches a skill.
- **The servants' hall**, next to the kitchen: eight places to sleep, no two alike, a table of their own, the bells, the rota, the laundry.

### Twelve paintings

*Asked for by the player on 29 December 2026 (his words are in `PROGRESS.md`). All original: each is a file of code of its own in `tools/paintings/`, in the manner of an old northern oil painting. Where each hangs and what it says: `tools/annex_paintings.py`, `TM_Paintings`. What is always true of them: `checks/try_paintings.py`.*

- **No faces, no full figures, nothing given away.** A person is small and far off, from behind, hooded or in shadow. No real painting is copied.
- **They share.** Two sheets for all twelve, and each is one mesh with its frame and its plate. A new one has to fit into the sheets that are there. None hangs in the great hall: it has no draw calls left and no bare wall without a column before it. The armory and the kitchen have no free wall.
- **Read up close.** A brass plate with the title on every frame, readable from an arm's length. Pointing at it says the title, too, and pressing it says one short line.
- **The house in the picture is the house.** That one goes with the four stages of the hall. In the ruin most hang crooked and two are still in sacking.
- **Two change** through the haunting, a small thing each: only while he is out, or a long way off with his back to it, at most once in three days, never on the gentle setting, never within ten meters of his bed.
- **By candle.** Most have a candle or a hearth near enough to be read by at night. Three have none (`northmap`, `stag`, `frozensea`), and two more only from the second stage on; they are painted paler for it. Only the headset can say whether that is enough.

### The small helps

*Chosen by the player from `SUGGESTIONS.md`, where each is described. Every one is a module like the rooms above, has a switch of its own under "A word with the house itself", "Small helps...", and leaves no trace when it is off. None works in a raid, and raids are as long and as hard as without them.*

- **The slate** (`TM_Slate`), in the low passage just before the great hall: up to four short lines with what is waiting for him, the most useful first. It only looks. Nothing is used up or begun by reading it, nobody he hasn't met is named, and every line is true at that moment.
- **The candle indoors** (`TM_Indoors`): raised anywhere in the home it does what a bell pull does, and offers the way back and the settings. It is refused in a raid, in a fight, on a chair, in a drill, near somebody who is in the middle of something with him, and before the hearth has burned.
- **Drills that count** (`TM_Score`): the best round stays on a small board by the bench. Eight or more of ten give five percent more weapon damage for twenty minutes, once a day; the bell takes it away.
- **Top me up** (`TM_TopUp`), at the basket by the door: a box asks first. "This is what I carry" remembers arrows, bolts, potions, poisons, food, lockpicks, soul gems and scrolls, at most 64 kinds; "Top me up" brings exactly what is missing from his own chests in open rooms and says in one line what the house can't find; "Put things in" is the old basket. It never takes anything from him, never brings more than he said, and leaves weapons, armor, books, keys, gold and the mod's own things alone. The armory, the treasury, the tray and the residents' own things are never asked. If he walks out before it is done, it stops and says so. Off: no box at all.
- **Who comes tonight** (`TM_Choose`), at the chain, after the story, when nobody new is due and at least two crews have been beaten: "Whoever comes" is the ring as it always was, to the last detail; otherwise one of the six crews that come again by themselves, once he has beaten them. The night is the same night. But the house only counts those who come unasked: no key, nothing mended further down, no letter, no knock, a new day only if one is due anyway, and it pays the least a night can pay (75), or the easiest crew would pay best. The box says so.
- **To market** (`TM_Market`), at the chest for everything else, once somebody lives there who can be sent (the two servants who are living, grown and paid): what he puts into a separate sack by his own hand, in the game's own window, and says yes to, is gone after five the next morning, and a third of its worth lies in the chest, at most 750 gold a day. Until then the same press gives all of it back. The chest itself is never searched. Never sent: keys, gold, the mod's own things, favorites, what he has on, one-of-a-kind things, the last copy of a book, what has no price. Whatever nobody has said yes to goes into the chest, never to market. Off: the chest is only a chest, and what was under way is his again.

**Bell pulls** (`TM_Castle.Pull`): nine of them, and each brings him to any other: the hall, his bed (once that room is open), the way to the barrow, the kitchen, the garden, the bath, the gold, the armory, the stars. Not on a night, and not in a fight. The same menu has "A word with the house itself", which opens the settings: moving magic, haunting, voices.

### Haunted and beautiful

*Added by the player on 29 December 2026. It outranks everything older in this file, above all "Warm inside, solemn outside" below, and every room, person, prop, light and text made later has to keep it.*

"Tone correction for the whole castle, including the three new rooms and the household. The mod is meant to be spooky, and the castle has drifted to bright fairy-tale. Aim for haunted and beautiful: grand, eerie, a little sad, and still a home. My rule still holds: no jump scares, nothing sudden near me.

1. Light: much darker overall. Warm pools at fires, candles and tables, with real darkness between them. Cold moonlight through the windows. Low mist on the floor in the big rooms. My bed, the fireside and the long table stay warm and safe.
2. Colour: replace the bright reds, blues and cream with deep, aged tones: oxblood, midnight blue, black oak, tarnished gold, bone. Faded and worn, not freshly painted. Dark stone and soot higher up.
3. The castle notices me: candles that light themselves ahead of me and go out behind, small things that have moved when I come back, a door now ajar, far-off footsteps, whispers or a bell from rooms I'm not in, statues that have turned their heads. Slow, distant and rare.
4. Day and night: by day it is calmer and warmer. After dark it is at its eeriest, lit only by candles and moonlight.
5. Magic is ghostly, not fairy-tale: pale blue and green flames, drifting lights, a darker and stranger night-sky ceiling. The ruin stage is properly eerie, and the last stage is beautiful in a haunted way.
6. Residents, servants and minions look and act the part: unnerving at first sight, lovable once I know them.
7. Add a setting for how spooky the home is: gentle, normal or strong, next to the moving-magic switch. Keep the frame-rate limits.
8. Redo the great hall first and push previews/hall-day.jpg and previews/hall-night.jpg, rendered at the game's real light level with fog, not brightened. No people or story text. Then apply it everywhere, and write this rule into expansion-build.md so later work keeps it.

No questions, spoiler-free replies."

**What that means for whoever works on this next.**

- **Light is a pool, not a wash.** A room is dark first; then each fire, candle and table gets a warm pool of its own, and between two pools a wall may go almost black. No light may fill a whole big room. By day the windows let in soft grey-gold daylight, after dark moonlight; the fire always wins near it. The check `7 tone` measures it: how dark it is between the pools, how warm it is at the bed, the fireside and the long table, and that nothing flickers.
- **Colours are deep and old:** oxblood, midnight blue, black oak, tarnished gold, bone, verdigris, soot. Nothing bright red, bright blue, cream or white. Every texture is aged when it is saved (`tools/aged.py`), so a new one gets it by itself, and the same check looks at all of them.
- **Higher up is darker:** soot on the vaults and on the upper walls.
- **Magic is a ghost's:** pale blue and pale green, slow, faint. No gold sparkle.
- **The castle notices him** (`TM_Haunt`): never within four meters, never twice in quick succession, never in a raid, and nothing moves where he is looking. Only the candles may light and go out before his eyes, some way off. No sound while he is in his bed or near it. Nothing while somebody is talking, during a box, a moment or the supper, or for eight seconds after a line that can only be read. One setting (gentle, normal, strong) decides how often and how much. It is beside the switch for moving magic, in the bug-report power, and on any bell pull under "A word with the house itself".
- **How often.** After dark the house tries something small about every sixteen minutes on gentle, seven on normal, three on strong; by day half as often. When he could see it, nothing comes of it. While he is out one more thing is moved (two on strong), and now and then a head is turned. On gentle nothing is ever moved, there is no mist, and only three sounds are left. Strong has a second layer of mist, and candles that light themselves by day as well.
- **How the light is made.** What the dark looks like is `AMBIENT` in `tools/layout.py`; the fog is `FOG` there. The hall has nine candle places (`HALL_POOLS` in `tools/house_layout.py`), the fire, the table, the throne, the hanging lamps and four on the gallery. Every flame carries a glow of its own and a stand of candles a patch of light on the floor (`HALO`, `POOL` in `tools/dress.py`): both are in the mesh of the flames and cost no draw call. Moonlight and sunlight fall through the high windows as shafts and lie on the floor as windows. Mist covers, it gives no light. `tools/castle_view.py` shows all of it at the light the game has; add `bright` only to see how something is made, never to judge how it looks.
- **What notices him so far:** twelve candles that light themselves, six stone watchers with three heads each, five small things with three places each and seven more, in the later rooms, with two each, a door that is on no plan, the mist, six far-off sounds. A sound comes from a room he isn't in, at least twenty meters away; by day only steps, a door or a bell. A head turns or a thing moves only behind his back and more than 600 units away, or more than 2600 units away, or while he is out. What the game calls "out of sight" is not asked: it takes a stone head behind its own shoulders for hidden. The odd door never opens while he is there: it stands ajar one homecoming in six on normal, one in three on strong, never on gentle.
- **Day, night and murk** (the player's note of 29 December, word for word in `PROGRESS.md`). The night in the hall is right and stays. By day the same three views are about twice as bright: a grey-gold sun, the same colour hanging in the air (`FOG_DAY`), and the vault and the gallery can be seen; calm and a little sad, never threatening. The lamps that hang high are out by day (`TM_HighLamp0..9`), so no wall gets more than three lights.
- **How day turns to night** (`TM_Home.Sky`). Day is from seven in the morning to seven in the evening. The windows change where he can't see them. But nearly every room has a window in view, so if he stays at home the change waits about two minutes, and then for a moment when nothing is going on: no raid, moment, supper, drill, box or voice. Then the picture goes slowly dark, once, with one line, and comes back in the other light. After waiting or sleeping an hour or more, or a fade that carried him somewhere, it simply is the hour it is, at once.
- **True black only in small areas.** Near-black is grey murk in a headset. No floor he walks on, no stair, no door and nothing he can use is below 5% brightness, at any stage, by day or night, at the normal setting. What the dark looks like has three values for it: `AMBIENT_UP` on what looks up (floors, steps, table tops: the lightest), `AMBIENT` on what stands, `AMBIENT_DOWN` on what looks down. The stair is marked by small lanterns, the ribs of the vault by a faint edge of moonlight (`ribmoon`). `7 tone` measures all of it (`murk`, `pictures`).
- **The setting is also a step of light:** gentle one step lighter, strong one step darker (`STEP`), in the home and on quiet days only. The nights below look the same whatever he has chosen.
- **Three places are always kind:** his bed, the fireside, the long table. Nothing there stirs while he is near, by the bed not even a far-off sound is heard, and they are never dark while somebody is up.
- **The people** are unnerving at first sight and lovable afterwards. Their first line may chill; their tenth has to warm.

### Warm inside, solemn outside

Don't touch the mood of the six old areas. No rugs in the Long Hall, no flowers on a niche. The whole joke of the place is that the barrow is properly solemn and one curtain away somebody is ironing.

The cell has one ambient colour and it is a cold blue-grey, so warmth in the wing comes only from lights: one hearth light per room that has a fire, one or two warm fills, no shadows. Keep the count of lights reaching any one wall piece at three or fewer.

**Every upgrade must be visible in the hall.** When a room opens, something of its owner's turns up in the shared room and stays: a quilt over the settle, pot-hooks by the fire, good glasses, a candle that doesn't drip, a row of boots by the door in order of size. When a romance moves on, something turns up in the bedchamber. A player who has been away should be able to see, from the doorway, that the house has more in it than last time.

### Far north

*Added by the player while Stage 0 was under way, agreed with the designer. It outranks anything older it disagrees with.*

**The home stands in the far north:** the north coast of the Pale, on cliffs above the Sea of Ghosts, a day's walk from Dawnstar.

- **No outside.** It stays one interior, reached the same way as now. No exterior cell, no door on the map, no edits to any vanilla cell.
- **Words.** The town and its people are Dawnstar, the hold is the Pale, and where a line needs a city with a Hall of the Dead it is Windhelm. This goes for version 1's texts, book names and NPC names too: they are record texts, so an old save is safe. Any group in section 9 that arrives by road comes along the coast road. The old town's name appears nowhere in the mod, and check 11 sees to it.
- **The entrance**, the one old place where the outside shows, is unmistakably northern, with new pieces only and nothing from version 1 moved: deeper snowdrifts, icicles on the lintel, rime on the first stones inside the door. By day the sky slit is a hard white. By night it is an aurora: a second glow, green going to violet, drifting slowly, never flickering, swapped by the hour when he isn't looking at it, or in the one slow fade to dark ("Haunted and beautiful", above). One very low new sound under the wind: pack ice shifting far below. Nothing else changes in the six old areas.
- **The storm window**, in the Hearth Hall: a deep stone embrasure with a window seat and a fur, thick greenish glass, frost in the corners, snow blowing past, grey light by day and aurora by night, the wind brought down to a mutter. Built from a pane, a lit card behind it and version 1's falling-snow effect. Visible from the table and from the fireside chairs, and the seat in it is the best seat in the house. *(It goes in the west wall north of the linen room's door: region `HE`, x -1516 to -1472, y 1728 to 1888, ceiling 208. It stays clear of the linen room and of the stillroom's door.)*
- **A smaller slit window** of the same kind in the bedchamber, so he wakes to snow: on the east wall, across from the bed, between the two chairs. Everything already planned for that room's walls stays. No window in the cellar or in the travel room.
- **Dressed for the cold:** fur rugs, a log pile by every fire, a heavy hanging over each doorway, snowy boots by the entrance, a kettle kept near the boil.
- **Light:** a window's cool light counts as one of the three lights allowed on a wall piece. Weak. The fire always wins. No flicker.
- **Each of the six has one line about the cold** in her talk pool, in her own voice, and the chips in section 10 gain one about the draft.
- **Never cut:** the hall window and the place names. The aurora, then the bedchamber window, may go (section 14).

### Room by room

**The Hearth Hall (`H`).** Kitchen, table and front room in one.
- South wall: the big cooking hearth, cold and swept until it is lit (section 6). A cooking pot over it (`CraftingCookingPotSm`). A settle and two chairs near it, clear of the door line.
- Middle: a long table with six chairs (`CommonChair01` or `UpperChair01`, real furniture, so he and they can sit). Bread, cheese, a jug: real food he can pick up and eat.
- East wall, right beside the entrance: the storage wall and the sorting basket (below).
- North wall, between the mouth of the Gallery and the bedchamber door: a display board and the long shelf (below).
- Sound: a low fire, own loop, mono. A kettle that only ticks.

**The Smithy (`FG`).** `CraftingBlackSmithForge`, `CraftingBlacksmithAnvil`, `CraftingBlacksmithSharpeningWheel`, `CraftingBlacksmithArmorWorkbench`, and a smelter: your own bloomery mesh with the invisible `CraftingSmelterMarker1` in front of it. A chest named "Ore, Ingots and Hides". Gudrun's trap bench (an own activator). Cool blue when the forge is out, the warmest room in the house when it is lit. `FXFireEmbers01ForgeLPSD` for the bed of the fire.

**The Bedchamber (`LQ`).** A great bed (`NobleBedDouble01`; fall back to `UpperBedDouble01`), a wardrobe ("Clothes and Jewellery"), a bedside chest ("Bedside"), a small brazier or hearth, a reading chair with a candle he can pinch, a rug. The contract in a frame on the wall. A brass bell on a hook by the door. On the far wall, a shutter somebody painted a view on. It is a view of a wall. The cupboard `MC` holds a cot nobody has ever slept on and a row of perfectly sharp kitchen knives.

**The Stillroom (`ST`).** `CraftingAlchemyWorkbench`, `CraftingEnchantingWorkbench`, chests for "Ingredients", "Potions" and "Soul Gems and Scrolls". Racks of dipped candles hanging by their wicks. Bee skeps along one wall with a faint hum (own loop, very low). The standing order pinned to a beam. A dish of small wax thumbs.

**The Linen Room (`SW`).** A long stone table that was an embalming slab and is now covered in cloth. Shelves of linen bolts, spools of gold thread, a tapestry frame, three dressmaker's forms (static), a tanning frame of your own with `CraftingTanningRackMarker` in front of it. A mending basket. The register on a stand. An open stone coffin in the corner where she keeps her cloth. Vanilla clutter that belongs here and can be picked up: `RuinsLinenPile01`, `RuinsScissor`, `RuinsEmbalmingPick`. More candles than any other room, because gold thread wants candlelight: use flame cards freely and real lights sparingly.

**The Cellar (`CR`).** Reached by the one dim passage in the wing. Cold light, bare stone, a sill inside the door with two hundred and forty-odd dusty bottles on racks behind it (static, in bulk: a few meshes repeated). A chest named "Bottles" and a rack named "Larder" for cold food. At the far end, lengthways, the long box: a stone coffin with DO NOT cut into the lid. A chair that doesn't match anything, facing it. A slow drip, own sound, far off.

**The Gallery (`HP`) and the Well (`WL`).** *Added at the player's request: a travel room, water-themed.* The Gallery is a plain passage seven metres long whose two walls are display boards (below). It ends in the tallest room in the wing, in bare stone, lit only by its own water.
- In the middle, the well: a round stone kerb about three metres across and knee-high, with still water a hand below the rim. The water is a glossy surface of your own with a slow sheen and a faint blue-green light under it. It is not a water record and nobody can fall in. A wooden lid with an iron ring leans against the kerb or lies across it.
- Round it, on plinths at a seated player's hand height, **six stone bowls**. They are the travel room (below).
- Moss, ferns, a stone bench, a cup on the kerb. On the wall, pinned, one sheet of paper that is blank and always damp.
- One steady cool light from the water, no flicker. Sound: a deep slow drip with a long echo, and on wet nights something very like singing, far down and in tune.

Every vanilla furniture name above was checked against the FormKeys table that `tools/bootstrap.sh` pins. In cloud mode you can't see how big any of them is. Stand each one free, at least 60 units from every wall, with 120 clear in front, in a space meant for it, so that being wrong by a hand's width shows as nothing. Give `navmesh.py` a generous box for each, as version 1 did for the bed. In PC mode read the real bounds from the game's records and tighten up.

### Lived in

*The player asked for this in so many words: every room unique and inspired, each person with a place she sleeps, her own things, a part of the room that is her bedroom, and the vampire with a cauldron of blood she eats from. Treat it as core, not as dressing.*

**The rule of two ends.** Each resident's room has a working end by the door, which is his: the benches and the chests. And a private end at the back, which is hers, marked off by something she would choose: a hanging, a rack, a screen, a rug. He can walk into it. It should feel a little like walking into somebody's bedroom.

**In every private end:** a place she really lies down or keeps her night; one chair that is plainly hers; a shelf or sill of at least six things nobody else in the house would own; what she eats or drinks, and what she eats it with; and one thing that is different each time he comes back (three states, changed at Dawn).

**The empty-room test.** Render each room with nobody in it. A stranger should be able to say who lives there, where she sleeps, what she had for supper and what she was doing five minutes ago. If two rooms could swap a prop and nobody would notice, one of them has the wrong prop.

**Eira.** Behind her own unfinished tapestry, hung as a curtain. She sleeps in a real bed (`CommonBed01`) set into a stone alcove like a burial niche, under her best quilt, with a small sampler over it: FINISHED, NOT UNCOMFORTABLE. Felt slippers side by side, the same pattern as the Warden's. A jar of odd buttons. Thimbles in order of size. Her embalming tools laid out like cutlery. A hand mirror, face down. And **the shelf of little people:** a small stuffed cloth figure of everyone in the hill. Seven staff, two of them identical and one in two pieces, and a large one with a sour face. A new one appears for each resident who moves in, and one for him after her first moment, with a slip pinned to it: *shoulders?* She doesn't eat. She keeps one cup of something hot to hold, for the warmth in the hands. After her first moment there are two cups. Changes: what is on the long table (a sleeve; a glove; a very small hat).

**Azhkarra.** The cupboard, which is a real room and absurdly small. Everything at right angles. A cot made so tightly a coin would bounce, which has never been slept in, because Dremora don't. At night she stands her watch at the foot of it; once she is a partner she keeps it in the chair in the corner of his room instead. *"I am keeping watch. It is what I do instead."* Her armour, folded, which ought not to be possible. A rack: mop, broom, greatsword, in order of length. Kitchen knives in a row. Pinned over the cot, a campaign map of the wing with the dust's positions marked in red, and arrows. She eats live coals from the hall hearth, from a dish, with tongs (`BlacksmithTongs01`), standing. Changes: the map. The dust advances, is thrown back, regroups.

**Maud.** Behind the racks of hanging candles, which she parts like a bead curtain. A box bed (`CommonBed01`) with a blanket spotted by forty years of wax. On a hook, a second wreath of candle-ends, older and larger: *Mother's. I'm growing into it.* Her accounts, which are knotted cords hung in rows, because she can't read ink: one knot a candle, a red thread for Tallowmound, and one very long cord with no knots in it at all. The shelf of wonky ones: candles that came out wrong, that she can't sell and can't bear to melt, because they have faces. Now and then a new one looks a little like somebody in the house. Three bee skeps and a stool pulled up to them, because you have to tell them things. She eats bread and honey (`FoodBread01A`, `FoodHoney`, `BeeHoneyComb`) and toasts the bread over a single candle, which takes most of an hour. *"That's what it's for."* Changes: how many candles are drying; the newest wonky one.

**Gudrun.** The corner by the forge. Her tools hang on pegs with their outlines painted on the wall behind; half the tools are four thousand years gone and the outlines are still there. A plank pallet with a fleece (`BedrollGround`, or your own). She lies down on it out of habit and sinks in a little; if a ghost won't take the game's sleep convincingly, at rest she is only warm air and the fleece is dented. A shelf of trap models the length of a hand: a little blade, a little gate, five in all, and a sixth that is a lump of wax with a sour expression begun on it. He can pick them up. A full mug she can't lift (`BasicTankard01`); somebody tops it up and nobody admits to it. A loaf kept by the fire for the smell. *"Toast it. I can still smell."* Changes: the sum chalked on the wall, *nine septims, with interest*, which grows every Dawn until the bill is settled and is then wiped out and replaced by one word.

**Quintilla.** The far end of the cellar is a boudoir that was packed in 3E 389 and unpacked last week. A rug that was expensive once. A dressing table with no mirror, and a clean square on the wall where one would hang. A chaise. A travelling trunk of gowns two and a half centuries out of fashion, half unpacked. A stack of unopened letters tied in ribbon. The long box, with a pillow. **And her cauldron, which he asked for by name:** a small black iron cauldron on a trivet over a few coals, a dark red surface that barely moves, a ladle (`WoodenLadle01`) and one silver goblet (`DLC1SilverGobletBlood01`). She calls it the stock. She will tell anyone it is a consommé. Nobody has asked of what. It stands empty and polished until a night when he left something red on her sill. The morning after, it is warm and full, she ladles from it into the goblet, and she is in an excellent mood. That is as far as it goes: a pot, a ladle, a glass, and never a body. Changes: the cauldron; which bottle is open; which letter is on top.

**Linn.** She sleeps in the well, with the lid pulled half across. Her end is the far side of the kerb. A row of things brought up from every water in Skyrim, arranged by how they sound when tapped: a boot, a Dwarven cog (`DwarvenCog`), a sword hilt, coins of four reigns, a ring she is keeping for somebody who hasn't asked for it back yet, and a bottle with a message in it that she can't read because it ran. A rail Eira put up, with twelve towels on it, all wet. A stone bench with a cushion that has given up. She eats clams and river fish raw (`FoodClamMeat`, `FoodSalmon`) and stacks the shells by size. Changes: the newest found thing at the end of the row; where the puddles are.

**And his.** The bedchamber is the player's own and should look as if somebody means to live in it: a tray by the door for whatever is in his pockets, pegs, two bedside tables, a rug, and room. Leave room. He will fill it.

**The hall keeps count of all of them.** Six chairs, and each has become somebody's. A different cup at each place: an iron mug; a tiny cup with a needle stuck in the saucer; a wax-spotted cup and the honey pot; a full mug nobody touches; a crystal glass; a cup that is always full to the brim. Six pegs by the door: an apron, a shawl, a leather apron, an opera cloak, a black robe, and one bare peg with a puddle under it. Six pairs of footwear in order of size, ending in a pair of wet footprints. Each appears when its owner moves in.

**A sleeping house.** If he comes home in the small hours the lights are low, two people are asleep in real beds, one is on her pallet, one is standing watch, one lid is shut and one is half across. Waking somebody gets one drowsy line each and no complaint.

**Budget.** Static wherever possible. At most eight loose, pick-up-able things per room, because loose things cost frames and wander. Still one real light per room. Small props are cheap for your mesh tools: plan on about a dozen new ones per resident, and none shared between two private ends.

### The practical house

He said practical first. These five things are why he'd choose this house, and they are never cut.

**1. Coming home from anywhere.** The Warden's Candle already brings him to the porch. Once the hall hearth is lit, the wish menu gains a choice: "Wish to be home". It sets him down in the hall, facing the fire. And wishing *inside* the wing, which today does nothing, offers "Back to where you were". Same fade, same rules about combat and jails, same remembered place as version 1.

**And leaving to anywhere: the six bowls.** Each bowl in the Well holds water from one place of his choosing.
- *Remembering a place:* anywhere under open sky, the candle's wish menu has one more choice, "Remember this place". A box lists the six bowls and what each holds; he picks one. One of six hidden markers of ours moves to where he stands, exactly as version 1's return marker does, and the bowl keeps the place's name.
- *Going:* at the Well, touch the water in a bowl (or point and press). *"The water in this bowl is from Whiterun. Go?"* The usual fade, and he is there. The candle brings him home as always.
- *The one rule:* only places the rain can reach. No interiors, and everything the wish already refuses (combat, jails, the short list of places nobody may leave). It has a reason he'll hear in the house, and it keeps him from landing inside somebody's quest.
- It uses no vanilla reference at all, so it works in every land MGO adds, and nothing another mod moves can break it.
- All six bowls work from the moment the room is lit, with nobody home. This is core, and it is never cut.

**2. Storage that is safe and thinks for itself.**
- Every chest is an own container record that doesn't respawn, in a cell whose zone never resets. Say in the readme: nothing kept in the house is ever lost. Make check 2 prove the flags.
- Each chest is named for what goes in it and stands where that thing is used.
- **The sorting basket**, by the hall door. He drops in everything he came home with and closes it. A script hands each thing to the chest it belongs in, twenty at a time so nothing stalls, and a line says where the unusual things went. First match wins: weapons and arrows, armour, clothes and jewellery, food and drink, potions and poisons, ingredients, soul gems and scrolls, books, ore and ingots and hides and gems, everything else. Keys and anything of this mod's own go straight back to him. In the checks: what went in equals what came out, to the last arrow.
- **At each workbench, the chest beside it has two extra choices** before it opens: "Hand me everything for this" (the chest's whole contents to him) and "Put the rest back" (everything of that chest's kind from him, never anything equipped or favourited). So crafting from storage is two presses and no walking.
- When Azhkarra is in, the basket is hers and she has things to say about what he owns. When Gudrun is in, the ore chest is hers. And so on. The function never depends on anyone being home.

**3. A bed worth coming back to.** Sleeping anywhere in the barrow is a **Dawn** (below). The great bed counts as owned, so the game's own rested bonus applies; don't add a stronger one. What this house adds is breakfast on the hall table and whatever the residents left.

**4. A kitchen and every bench**, as listed room by room. All vanilla stations, so every crafting overhaul in MGO treats them as its own.

**5. Somewhere to show things off.** Vanilla weapon racks and mannequins are fragile, need exact linkage, and wander. The house does it the VR way instead.
- **The wall.** A board of pegs and brackets on the hall's north wall, a second in the bedchamber, and the big one: both long walls of the Gallery. He walks past everything he has ever won on his way out into the world, and again on his way back. With HIGGS: hold anything against the board and let go. It stays exactly as he released it. To take it down, take it. (On the drop event, if the thing is inside the board's box: wait a third of a second, set it keyframed, pin it to where it was, remember it and its place. Re-pin everything remembered on every load and every entry, because motion type isn't saved. Forty things at most.)
- **The long shelf**, under the board, with a lip. Anything set down on it is frozen where it settles.
- **Without HIGGS:** press the board with a weapon in hand and it goes to the next free peg; press the shelf and choose from a short menu.
- If freezing won't pass its checks, keep the shelf as a shelf with a deep lip, add a glass-fronted "Display" chest, and move on.
- **Two mannequins in the bedchamber are an extra**, not core (Stage 10). Build them only by copying the linkage of a real vanilla mannequin. In the house, nobody is sure they aren't staff. Azhkarra has inspected them. They held perfectly still. She has put them forward for promotion.

**Dawn.** One function, three triggers: a night ends (`TM_Main.Morning`), he sleeps an hour or more inside the barrow, or he comes back after eight game hours away. At each Dawn: anyone due to arrive arrives, each resident may leave her gift, each resident's next moment becomes available, the gossip for tomorrow is chosen, breakfast is laid. A night's end is always a Dawn. The other two only count if eight game hours have passed since the last one.

---

### Voices

*Added by the player. It replaces the old rule that there are no voices and never will be.*

- **Optional, and made on his PC.** The package holds no voice and no speech model. `tools/voice.py` makes the voices there, into a mod folder of their own, "Tallowmound voices". Without that folder everything is exactly as it was: subtitles over silence. Subtitles stay in any case.
- **Only the model's own voices,** or mixtures of them. No recording of anybody goes in, no actor of the game and no real person is copied, and models that are made from such recordings are not used. No service on the net.
- **Everybody who speaks has a description** in `data/voices.json`: age, pitch, pace, accent, warmth, how to say it, and three voices to choose from. All adults, all sounding like it, no two alike. Somebody new who speaks needs one more entry there and nothing else; the build stops without it. `data/voice-lines.json` is written by the build: every spoken line with who says it, how, and what file the game will ask for. `data/voice-notes.json` has a note for every single line, written by hand and found by its exact words: mood, pace, volume, and from where if it isn't from right here ("behind ice", "down a hall", "through a wall"). If the words change, the note goes with them, and her usual manner for that kind of line takes its place. Three dots in a line are a real rest. One word in capitals is leaned on, not shouted. **The mood** is for whoever listens, and for a model that can be told such things: neither of the two that the tool can use today takes it. Pace, volume, rests and place all come through.
- **How it is played.** The real files of all speakers are in one folder of their own voice type, `TM_VoxReal`, next to the silent ones and never in their place. `TM_Voice.Utter` is the one way anybody says anything: if voices are on and this line has one, the speaker gets that voice type for as long as it takes to begin, says the line herself, and has her own back. Otherwise the hidden mouth says the silent one, as always. Which lines have a voice, and how long each is, stands in `TM_VoiceFiles`, a script with nothing in it that `voice.py` writes anew into its own folder.
- **Nobody is cut off.** Whatever comes after a line waits for its real length: the next one to speak, a box that would open over it, his own press on somebody in mid-sentence. Raids don't wait for anything except the two short ceremonies in them.
- **Mouths** move if the PC has a program that makes lip files (Mantella brings one, the Creation Kit another). It is run on copies and never packaged. Without one there is a voice and a still mouth.
- **The setting** is next to the ones for moving magic and haunting: voices on or off. It is in the bug-report power, and on any bell pull under "A word with the house itself".
- **From far off.** The whispers of the haunted house can have words in them, made the same way: three voices at once, very quiet, never nearer than twenty meters, only after dark, never on the gentle setting, nothing about him in them, and no threat. Without made voices, or with voices off, the whispers have no words.

## 6. Opening the house

The new part begins when the story has ended (stage 100, any ending). For a save that is already past the ending, it begins the next time he walks into the barrow. For everyone else, the morning after the last night. Before that, nothing in this file is visible: the plaster is a wall.

### The first two minutes

On entering, one line: *"Something in the kettle knocks against the side."* And in the Ledger on the lectern, a slip that wasn't there before.

**The slip, in the old hand.** Hrodgir wrote it ahead, like the others. It reads the same whether he is in the niche, in the Long Hall or gone.

> I wrote this one ahead as well. If you're reading it, the job is done and you're still here. Nobody stays for the job. So you want the house.
>
> The Nook isn't the house. The Nook is the cupboard the house keeps its Warden in.
>
> Go out the back way. A little along, on your left, the wall is newer than the other walls. I plastered that in my second year, and made it good again every First Seed after I'd been down with the rent. A man by himself doesn't need seven rooms, and every room is dusting.
>
> It's only plaster. Lean on it.

> The keys are in the kettle. They always were. It's most of why the soup tastes the way it does.
>
> There are six and they're all the same key. I had the one cut six times, so I'd never have to remember which.
>
> One door a night. I mean that. The dead don't care for change. Give them a night's work between doors to get used to the last one.

> I chalked each door so I'd remember why I shut it. Read the chalk. Some of those rooms had a name on them before they had mine, and one or two of those names have long memories, and one has a lease.
>
> You'll have company by morning, whichever you open. I never did work out how they know.
>
> Light the big hearth first. A house is a fire with rooms round it.

**The plaster.** In the passage, just north of the Nook's back door, a panel of paler wall with a hairline crack. He presses a hand flat to it (or points and presses). It comes away in one slow sheet, with dust and a soft heavy sound that he started himself. Behind it, a heavy quilted curtain, and beyond that a big dark room full of shapes under sheets.

**The hearth.** Touch the Warden's Candle to the kindling (or point and press). The fire takes over a few seconds, the light comes up warm, the sheets are gone and there is a table, a settle and six chairs. *"The hearth takes. The room remembers what it was for."* **This is the new part's first grin. Spend on it:** the light should arrive like a held breath let go, and the sound of the fire should be the first comfortable sound in the whole mod.

Around the hall, six doors bricked across, each with chalk on it.

**The kettle.** Its menu gains a last button, only while a key is waiting: "Feel around the bottom". *"Your fingers find something that isn't a turnip."* The first key is free.

### Keys

- Six keys, identical. Any key opens any door. He chooses the order, and so chooses who comes first and which help he gets first.
- One key is waiting as soon as the hearth is lit. After that, one more for every ordinary night he keeps. Five kept nights open the whole house.
- Opening a door takes the key, drops the bricks in a slow slump he started himself, and shows the room dark and sheeted. He lights its fire or its lamp with the candle and the room is itself. That is "building" a room. It is a key and a flame.
- The room works at once: its benches and chests don't wait for anybody.

### The chalk

Each bricked door can be read before it is opened. Hrodgir's hand, short. This is how the player chooses, and it is all the foreshadowing there is.

| Door | Chalk |
|---|---|
| Bedchamber | BEDCHAMBER. Not needed. I have a bed. / *smaller:* If opened, she comes with it. Read the small print. I didn't. |
| Linen Room | LINEN. She asked me to shut it. She had a backlog. |
| Smithy | SMITHY. Cold since before the roads. She'll want paying. |
| Stillroom | STILLROOM. Smells of bees. Leave the crate at the door, same as ever. |
| Cellar | CELLAR. Let to a tenant. Paid up. Don't knock. Don't open the long box. She said so herself and I've no cause to think she's stopped meaning it. |
| The Well | WELL. Sweet water, never drawn. Something in it sings on wet nights. I leave the lid a finger open. Don't lean over. |

### Company by morning

A resident arrives at the first Dawn after her room is lit. Each arrival is a small scene he walks into, never one that walks into him.

- **Linen Room.** When he opens it there are four shapes under sheets along the wall, and three dressmaker's forms on the plan. Nothing moves. By morning there are three shapes and one sheet, folded. Out in the barrow, overnight, every one of the staff has been seen to: Haldrek's bow is smoother than it has ever been, and there is one new gold stitch on the Little Thane's crown. And a woman is sitting at the long table with her back to the door, sewing, humming what the Brunns hum. *"Mind the pins."* Much later, in her talk: *"I asked him to shut the door so I could get on. Then I sat down for a moment. I was the one on the left. You looked straight at me. You've very polite eyes."*
- **Bedchamber.** A sealed letter on the pillow (section 7). At the far side of the room, a woman in an apron standing at attention with a mop grounded like a halberd, looking at his boots.
- **Stillroom.** A crate of candles outside its door with SALLOW & DAUGHTER burned into the lid. Inside, every shelf has been rearranged, and a woman with a ring of lit candle-ends on her head is trimming wicks without looking at them. *"I let myself in. Your doorman bowed. I took it as a yes."*
- **Smithy.** The forge is lit and nobody lit it. A hammer on the anvil rocks, settles, rocks. A big voice from nowhere in particular: *"WHO'S LET THE FLUE GET LIKE THIS."* Then, by the fire where the air shakes, the rest of her.
- **Cellar.** The lid of the long box is a hand's width open. He opened the room; he did not open the box. One bottle on the sill is empty, with the cork set neatly beside it. At the first Dawn after that, a woman is sitting in the chair that doesn't match anything, reading the lease. *"It says DO NOT. In fairness, it doesn't say what."* She stays in the cellar until he signs one line (section 7).
- **The Well.** When he lights it, the lid is across the well and the six bowls are dry. By morning the lid is leaning neatly against the kerb, there is a line of wet, bare footprints from the well down the Gallery to the hall hearth and back, and across the room, lit from below by the water, a blue woman is sitting on the far side of the kerb with her feet in it, looking at him with great interest. *"You're the one who opened the lid. Hello. You're very dry. Is that on purpose?"*

---

## 7. The residents

### What they share

Build one script, `TM_Resident`, on one alias each of a new quest (six at first, eight now: the lady and her guard came later and use the same script), driven by one data file. Per resident it holds: is the room open, is she home, where is she now, which face, which moments are done, is her paper signed, was she asked tonight, is she a partner.

**Where they are.** Three places each: at work in her own room, in the hall, at rest. A light hand moves them: evening in the hall, small hours at rest, otherwise at work, with a nudge every few minutes so the house is never frozen. They sit on real chairs and play real idles at markers (`IdleWarmHandsStanding`, `IdleStudy`, `IdleNoteRead`, `IdleWriteLedgerEnter`, `IdleHandsBehindBack`, `IdleDrink`, `IdleCleanSword`, `IdleLeanTableEnter` all exist). They never use a workbench he might want. They never leave the home island. At rest each is where "Lived in" (section 5) puts her: two asleep in real beds, using the game's own `Sleep` package and bed furniture; one on her pallet, or only warm air; one standing watch; one behind a shut lid; one down the well.

**Talking to one.** Activating her opens one box: her greeting, and up to five buttons.

| Button | Does |
|---|---|
| Talk | She says one line from her pool, aloud as a subtitle, no box |
| The others | One line about somebody else in the house, in rotation |
| Her function | "Have you anything for me?", "Tonight" (the asking), the basket, a commission |
| Sit with her a while | Her next moment, if one is ready. Not shown otherwise |
| Goodbye | |

Keep every box under about 450 characters and three lines of buttons. Greetings change with what has happened: first meeting, usual, paper signed, partner.

**Hands.** A new small script, `TM_Touch`, working the way `TM_Hands` does and only inside the wing. Four times a second, only when he is within arm's reach of something touchable, it compares his hand nodes with: the house candles in the room (pinch, light: a toy with no rules attached), and the hand and shoulder of the nearest resident. A hand held near hers for two seconds is taken, and she says something. Each resident answers a touch in her own way, a few lines each, with a long cooldown. The ghost's answer is that his hand goes through. Tell PLANCK that touching them is never aggression, as version 1 does for the staff. Everything `TM_Touch` does has a press twin, and if hands can't be read nothing is lost but charm.

**Faces.** Every resident is built **three times**: three own NPC records borrowing three different vanilla faces, three placed references, one alias that points at whichever is in use. Borrowed faces are the one thing only the player can judge, in his load order, with his skin mods. So the bug-report power gains one choice, "Another face for whoever is nearest", and the readme tells him it is there. That is the fallback for every look in the house, and it costs twelve extra small records.

Rules for borrowed faces: adult women only; generic encounter NPCs, never a named person he might meet; none that version 1 already used; set the record's race to the template's real race. Candidates below all exist in the FormKeys table.

**Worn pieces.** Each has one or two signature pieces hung on a bone as ability art, as Haldrek's hats are. In cloud mode nobody knows which way a bone's axes point. `PROGRESS.md` says version 1 proved its mesh writer on real test meshes from PyNifly's public repository: see whether a human skeleton and a female body are among them and read the bone transforms from there. Use them to look, never to ship. Until you have real axes, keep to the head bone and to shapes that survive being turned (a ring of candles, a pair of pins), and put "worn pieces sit right" on the headset list.

### How the eight look

*The player's last word on it (29 December 2026, in `PROGRESS.md`, "The final looks of all eight residents"). It replaces "How the six look", which is kept below for its reasons, and wins over every "Look" paragraph further down. It is about looks only: ages in the story, stories, voices and words stay as written. The tables are written by `reviews/session/eight.py` out of `data/looks/` and `data/wardrobe.json`, which are the source.*

**The rule.** Eight beautiful, clearly adult women nobody could mix up. No two share an outline, a main color, a type of face, a signature piece, a height or a way of standing. Good looking means healthy, expressive and full of character: they differ in nose, jaw, mouth, brow and age, and are not eight versions of one pretty face. `checks/looks.py` measures it.

| | Outline | Main color | Hair | Signature | The detail nobody asked for | Looks | Height |
|---|---|---|---|---|---|---|---|
| **Eira** | a narrow dark column; two long needles crossed in a gold X behind a low knot | black, with gold | black, smooth, one low knot, not a strand loose | two long gold needles, crossed through the knot | a gold thread through her right earlobe where others wear a ring, and the needle is still on it | 34 | 1.00 |
| **Azhkarra** | square and upright; two horns swept back in a V over a breastplate | dark ash-grey, with white lace and steel | black, her own, scraped back flat | two horns, rising through the starched band | polished brass caps on the tips of her horns, so that they leave no marks on the lintels | 37 | 1.02 |
| **Maud** | small and bell-shaped under seven flames, long loose hair | honey and russet | honey brown, very long, loose and curling | the wreath of seven lit candle-ends, and the linen across her eyes | a brown moth asleep in her wreath, wings flat, out of reach of the flames; it is real and she knows its name | 28 | 0.96 |
| **Gudrun** | broad and strong, two thick plaits to the chest, a visor pushed up like a second brow, two cloth ends behind | ember orange, seen through | wheat blonde, two plaits as thick as a wrist | a visor of smoked ember glass in riveted iron, pushed up on her brow, on a folded ember cloth knotted behind | a stump of chalk behind her right ear, worn to a slant, for writing the bill | 44 | 1.04 |
| **Quintilla** | the longest bare neck in the house under a tall jet comb | maroon | black, piled high, two curls left at the neck | the tall comb of jet lace, set with garnets | the last pin in her hair is a small silver corkscrew | 32 | 1.03 |
| **Linn** | long and slight, two tall fins rising through her hood like horns, wet strands to the waist | aqua, skin and all | sea black, very long, wet, in a few heavy locks that run together at the nape and to points at the ends; swept back off the brow, nothing piled | two fins, and a net of river pearls | two shells in the net and one tenant: he is at her right temple today, and tomorrow he has moved to her left, where he isn't receiving | 30 | 0.98 |
| **Isveig** | tall, everything about her head swept to her left by a wind that stopped | winter dusk: silver and grey violet | white blonde, very long, loose, straight | the stopped wind: a sweep of clear ice behind her left ear | a single snow crystal at her collar, large and perfect, and never the same one two days running | 39 | 1.06 |
| **Steinvor** | the tallest and the squarest, under a crown cut like a wall | the castle's own stone, matte, one colour from crown to boots | up, close to the head, a braid laid round it, stone like the rest | a crown like battlements, one merlon missing | a wren's nest behind the battlements, last year's; she stood still long enough. She has not reported it | 41 | 1.12 |

| | Face | Skin | Eyes | Brows | Lips | Make-up |
|---|---|---|---|---|---|---|
| **Eira** | a long fine oval; a narrow straight nose; a small exact mouth; thin high brows; she looks down at what is in front of her | very pale, even, without a mark on it | pale grey-green under heavy lids | black, thin, high | bone rose, matte | one fine dark line along the upper lid, drawn by a steady hand |
| **Azhkarra** | sharp and level; a strong bridged nose; high hard cheekbones; straight severe brows; a firm mouth that has given orders | ash-grey | red, steady | black, straight, thick | charcoal | a hard black line all round the eye, the same on both sides to a hair |
| **Maud** | a round soft heart of a face; a short nose; a full mouth always about to laugh; dimples | warm brown, clear, young | pale amber, behind the linen | brown, soft, rounded | full, glossed with beeswax | none; a smudge of soot at one temple |
| **Gudrun** | broad and handsome; a square jaw; a nose that was broken once and set by herself; a wide generous mouth; laughter at the corners of her eyes | fair, weathered, warm | hazel | fair, thick, singed short at the left end | her own | none; soot |
| **Quintilla** | long and elegant; a thin Roman nose; a narrow jaw; one brow a little higher than the other, always; never gaunt | alabaster, smooth | crimson, amused | black, plucked thin, high arches | dark, nearly black red | smoke at the lids, dark lips, and nothing by accident |
| **Linn** | not quite human: eyes too large and too far apart, a flat short nose, a wide thin mouth that turns up at the corners, almost no brows; serene, plainly a grown woman | blue-grey under a wet sheen | pale sea-glass green with a dark ring round it, hardly any white; she forgets to blink | next to none: a pale line, where the bone is | blue-grey, thin, wet, darker where they meet; the corners turn up by themselves | none; a wet light along the cheekbones and on the lids, as if she had come up a moment ago |
| **Isveig** | long and noble; high wide cheekbones; a long straight nose; a calm level mouth; a face used to receiving people | snow at dusk | silver, a little violet | white, thin | cold rose | white lashes; frost dusted along the cheekbones |
| **Steinvor** | broad and level, all planes; a heavy straight brow; a flat straight nose; a mouth like a line ruled once | stone | stone grey, no shine | cut, not grown | stone | none |

| | Puts on by herself, if it is there | On request | Always: her own |
|---|---|---|---|
| **Eira** | black gown, gold lace (30277 + 20878) | fine clothes | `ClothesMournersClothes`, `DBClothesHandWraps`, `ClothesFineBoots02` |
| **Azhkarra** | breastplate over a frilled dress (69613 + 67952) | plain dress, white lace bib, dark tights (69613 + 67952) | `ClothesBarKeeper`, `ClothesBarKeeperShoes` |
| **Maud** | wild witch (81085) | plain robes | `ClothesMonkRobesColorBrown`, `ClothesFarmBoots01` |
| **Gudrun** | smith's apron (50446) | another apron | `ClothesBlackSmith`, `ClothesBlackSmithShoes` |
| **Quintilla** | maroon leather (200350) | black armor (143980 + 95284) | `DLC1ArmorVampireArmorRoyalRed`, `DLC1ArmorVampireBoots` |
| **Linn** | dark robe, hood up (164917 + 57339); else blue robe |  | `ClothesRobesBlue` |
| **Isveig** | silver leaves (187554 + 191129), once the castle is whole | robes, folded away since | `ClothesWeddingDress`, `ClothesWeddingSandals` |
| **Steinvor** | centurion's battle dress (44981 + 52527) | the same, damaged (44981 + 52527) | `DLC2ArmorNordicHeavyCuirass`, `DLC2ArmorNordicHeavyBoots`, `DLC2ArmorNordicHeavyGauntlets` |

**Layers, as before.** Each is safe without the one above it.
1. *Certain:* a borrowed face of the game's own, her own clothes out of the game, and her signature piece with her small detail in it. This alone gives each her outline, and it needs no other mod.
2. *On top:* her other handmade pieces, and the clothes from other people's mods, linked by name and number, never copied.
3. *Made on his PC, never uploaded:* up to three faces of her own out of the presets he has, painted with the marks on her sheet, and a body of her own through OBody NG.
4. *Risky:* washes over the whole of her, skin drawn through RaceMenu.

"Plainer, please" takes off what is above the first layer and is ours. "Another face, please" goes round the faces that are there: the made ones first, then the borrowed three. "Another outfit, please" goes round at most three choices, her own always among them. All of it is remembered in the save.

**When an outfit is left out** *(the player, 30 December 2026; it replaces every stricter rule in here)*. He chose the outfits, and they may show skin: how much is never judged. An outfit stays out only if it can't be loaded, would crash the game or would leave a part of her body missing. A gap, skin that comes through and a piece of ours inside the cloth are warnings: she wears it, and he gets a list by her number and judges in the headset. The same rule holds for the helpers.

**Faces made on his PC.** `TM_Resident.Faces` holds six of each: three with a borrowed face and three that wait. Until his PC has made them, the three that wait look like the first three and are never used (`TM_Made<Name>` is an empty list, and the script counts it). The small local plugin fills that list. If it goes away again, whoever had such a face gets a borrowed one back the moment the game is loaded. One name, one resident: a preset called the same under two races is taken to be the same woman and goes to one of them only. A face is never used when one of its files is missing.

**Clothes that wait.** An outfit may say from which stage of the castle on it exists (`from` in the wardrobe). Isveig's silver leaves come with the last stage; until then the wedding dress nobody came back for belongs to her story. The two lines about that dress are never said in another (`of_dress` in `data/house.json`).

**Things that are not always there.** `glows`: lit only while she is at work, dark in every moment between the two of them. `daily`: a list, refactored, changed at Dawn. Both go with "Plainer, please".

**What it may cost.** All that one of them can have on of ours at once: 12,000 triangles and six draw calls at the most.

**Pictures.** Pieces by themselves (`tools/look_piece.py`), never a figure, not even a wooden one. The wooden figures that were used to compare the first six are gone. Whether something fits is measured.

### How the six look

*Added by the player while the wing was being built. Where it disagrees with a "Look" paragraph below, this wins. It is about looks only: ages, stories and voices stay as written.*

**The rule.** Each has her own outline, main colour, hair, type of face, way of standing and signature piece, and no two share any of them. All six can be told apart from their shadows. Beautiful and full of character, spooky but warm, never like somebody met on a road.

| | Outline | Main colour | Hair, as seen | Type of face | Stands | Habit | Signature | Scale |
|---|---|---|---|---|---|---|---|---|
| **Eira** | a narrow dark column, a gold X behind the head | black and gold | a low smooth knot, not a strand loose | Breton: fine-boned | hands gathered, head bent to what she is looking at (`IdleStudy`) | turns something over in her fingers (`IdleExamine`) | two long gold needles crossed through the knot | 1.00 |
| **Azhkarra** | square and upright, two horns swept back in a V | starched white on ash-grey | scraped flat under a starched band | Dark Elf: sharp, red-eyed | hands behind her back (`IdleHandsBehindBack`) | snaps to attention (`IdleSnapToAttention`) | the horns, rising through the starch | 1.03 |
| **Maud** | small and bell-shaped, a crown of seven flames | honey and russet | loose and long under the band | Redguard: strong cheekbones, a full mouth | palms out to a flame (`IdleWarmHandsStanding`) | turns her head to listen (`IdleLookAround`) | the wreath, and the linen across her eyes | 0.96 |
| **Gudrun** | broad and tall, two thick plaits to the chest | ember orange, seen through | two plaits bound in ember cloth | Nord: broad and handsome; the most mature of the six | arms folded (`IdleOffsetArmsCrossedStart`) | wipes her brow (`IdleWipeBrow`) | a smith's smoked-glass visor pushed up on her brow | 1.05 |
| **Quintilla** | the longest neck in the house under a tall comb | wine red | piled high on a jet comb | Imperial: straight-nosed, composed | leaning, glass in hand (`IdleDrink`) | the slow applause (`IdleApplaudSarcastic`) | the jet comb | 1.02 |
| **Linn** | long and slight, two fins swept back, strands to the waist | blue, skin and all | long wet strands strung with pearls | Dark Elf, blue-grey, serene, not quite human (the one shared type: for her, being blue matters more) | loose-armed, perfectly still, looking too long (`IdleLookFar`) | sits with her feet in the water (`IdleSitLedgeEnter`) | the fins, and the net of river pearls | 0.98 |

**Eira is the showpiece.** Handmade and elegant: the crossed needles, and a chatelaine at the hip with scissors, a hook and three bobbins. Every gold thing on her is bright enough to catch a candle. She copies nobody.

**One signature piece each, and it is fine work.** *(Changed by the player before he installed.)* The needles, the horns, the candle crown, the visor, the comb, the pearl net with fins. Besides those only Eira's sewing tools, Gudrun's plaits and Linn's wet strands. Smooth curves, thin edges, believable stuff. Gone for good: Eira's linen collar, Azhkarra's frills, Maud's shawl, Gudrun's shoulder plates, Quintilla's big collar. The rest is done by real clothes.

**The wardrobe.** `data/wardrobe.json` lists what each may wear out of other people's mods, by plugin, item name and number. Nothing of theirs is copied and none of them is a master.

| | Puts on by herself, if it is there | On request | Always: her own |
|---|---|---|---|
| Eira | black gown with gold lace collar (Kozakowy's 1660 gown) | fine clothes | mourner's black, wrapped hands |
| Azhkarra | black maid's outfit | cook's whites | barkeeper's dress |
| Maud | the Wild Witch robes, cape, bracers and boots, no hat | plain robes | russet robes |
| Gudrun | apron, gloves and boots from Ralfeta's | another apron | smith's dress |
| Quintilla | nothing: a replacer mod upgrades her own where it stands | red leathers | royal red |
| Linn | a blue robe from Mage Clothing Expansion, chosen on the PC | | blue robes |

How it works (`TM_Wardrobe`, `TM_Resident.Clothe`): when she appears, the script asks the running game for each piece. An outfit counts only if every piece is there, carries the right name and has a shape for her race. Otherwise she wears her own. The new goes on before the old comes off, her own pieces stay wherever the borrowed ones leave room, and every two seconds somebody checks that she has a dress on at all. Her own things can't be taken from her by anything in this mod. "Another outfit, please" in the bug-report power goes round what there is, and the choice stays in the save.

*Why not SkyPatcher,* which MGO also has: read from its public source (Zzyxz/SkyPatcher at 48d17799), it changes records once while the game starts. So it can't change clothes on request, can't remember a choice in a save, and a rule that clears an outfit and then finds the new mod missing leaves an empty one. *Why looking pieces up by script is safe in VR:* Skyrim VR ESL Support (Nightfallstorm/SkyrimVRESL at 308c8fe3) makes the two script functions used here work for light plugins as well.

**Age.** All six are plainly grown women and none looks old: late twenties to thirties, Gudrun the most mature. Maud and Quintilla above all: smooth skin, no wrinkles, no grey, no hag, nothing sunken. So no borrowed face comes from the game's witches (often made as crones) or from its vampire races (gaunt by design). Quintilla is an ordinary Imperial face in very good clothes, and the story explains the rest.

; refactored checks removed

| | One | Two | Three |
|---|---|---|---|
| Eira | `EncBandit03MagicBretonF` | `WEAdventurerSpellswordBretonF` | `EncWarlockIce04BretonF` |
| Azhkarra | `EncVigilantOfStendarr02DarkElfF` | `EncWarlockNecro03DarkElfF` | the true one |
| Maud | `WEAdventurerSpellswordRedguardF` | `EncVigilantOfStendarr02RedguardF` | `EncDawnguard03Melee1HRedguardF` |
| Gudrun | `WEAdventurerWarriorNordF` | `EncBandit05Melee2HNordF` | `EncBandit04Melee1HNordF` |
| Quintilla | `WEAdventurerDualPoisonerImperialF` | `EncBandit06Melee1HImperialF` | `EncWarlockNecro04ImperialF` |
| Linn | `EncWarlockStorm02DarkElfF`, blue-grey | `EncWarlockIce02BretonF`, pale | `EncWarlockIce03NordF`, pale |

Linn's three were High Elves first. High Elves are golden, and gold under blue light is grey. Azhkarra shares the Dark Elves with her, but not the horns, the red, the height, the dress or the colour, and her own true face is a Dremora's.

**Bones.** The axes are known now, measured from the public test skeleton in PyNifly's repository: head, neck, chest and pelvis all have x to her right, y forward and z up, and none is turned. So a piece can hang on any of those four and sit right.

**Three layers, each safe without the one above it.**
1. *Certain:* a borrowed face, clothes, and her signature piece. This alone gives each her outline.
2. *On top:* the sewing tools, the plaits, the strands.
3. *Risky:* Linn's blue, Azhkarra's true face, anything drawn on skin.

**Linn's blue** is an effect shader record of our own, `TM_BlueShader`: a steady wash of soft blue over all of her, brighter at the edges, mixed with what is under it instead of shining over it. No pulse, no particles, no moving texture. She stays solid; Gudrun is the only one you can see through. "Plainer, please" takes it off, and her first face is blue-grey without it. The numbers are in `data/house.json`, "blue".

**Drawn on skin,** prepared and switched off: Eira's gold stitches and a blue skin for Linn, through RaceMenu's script functions (`TM_Skin`, read against expired6978/SKSE64Plugins at 479ecabf). `tools/wardrobe.py racemenu` says whether the installed RaceMenu declares the same functions. Body, hands and feet only, never the face.

The bug-report power gains "Plainer, please", which takes off layers 2 and 3 for whoever is nearest, and puts them back. Taking a layer off never leaves a hole.

**Light.** In each room the main light is placed for her face where she usually stands or sits: warm, from the side, at about the height of a flame, never from straight above. A check measures the angle.

**Compared.** Done in the cloud, all six side by side on plain clothed figures, in colour and as shadows, each standing her own way. The figures are ours, so this judges outline, colour and pieces, never faces. Overlap of two shadows, where 1 is the same shape:

| | Closest pair | The others |
|---|---|---|
| Head to waist, from the front | 0.79 (Eira and Maud) | 0.47 to 0.76 |
| Head to waist, from the side | 0.78 (Eira and Linn) | 0.49 to 0.73 |
| Heads alone, from the front | 0.60 | 0.26 to 0.58 |
| Heads alone, from the side | 0.66 | 0.22 to 0.65 |

The heads do the telling now that collars, shawl and shoulder plates are gone: every head differs more than any two bodies do. The two weakest were redone twice before that. The light on each face where she works comes from 58 to 74 degrees round, warm, and never from above; check 7 measures it.

**Compare them again** whenever a piece changes: all six side by side, as shadows and in colour, on plain figures. Redo the two weakest until they stand out. On the PC, whether clothes fit is measured (`tools/look.py fit`): is all of her there, does skin come through the cloth, is there a gap at neck, wrists or ankles. Only a missing part of her keeps an outfit out. The rest is a warning. Skin colour is measured too. Nobody is drawn undressed: a picture shows a piece of clothing by itself, or a face above her collar. What only the headset can say: whether the faces are lovely in his load order, how the clothes really look, whether the pieces sit right when she moves.

**Safety and kit.** Essential, can't be hurt, can't be angered, can't be robbed, never a follower. At every Dawn and every time she appears, `TM_Resident.Clothe` takes away what another mod slipped into her pockets, and never her own clothes or what she borrowed. (Version 1's `OwnThings` did this at first. It took off everything it had no record of, which was all that two of them had on.)

**Each is a whole person without the player.** Every one of them wants something that has nothing to do with him, has an opinion of every other, and was here first.

---

### Eira Goldseam, the Linen Room

*His own idea, and the heart of the house. Never cut her.*

**Who.** Embalmer to this barrow since it had one body in it. Everyone in the hill is her work, herself included: she had first pick of the materials and four thousand years to get it right, which is why she kept and the others withered. She is not a walking corpse. She is a careful piece of work that happens to be her own.

**Voice.** Soft, exact, unhurried. A nurse's kindness. She never says "dead"; she says "finished". She says "there" when a stitch is done. She looks at everyone as work, and from her that is the warmest look there is.

**Wants.** To clear her backlog. Underneath: to make something for somebody who will wear it out. *"Nothing I make is ever needed twice. The finished don't wear things out. You do. You've no idea how restful that is."* When he comes home torn she is delighted and says "Pity".

**Look.**
- *Why not a draugr body:* draugr have no faces to borrow or restyle (one skin mesh, no head parts: check the table, there are none), can't wear ordinary clothes, can't smile, and stitching one would mean painting on a texture layout nobody here can see. And a withered corpse is not what he described.
- *Collar, throat stitches and shawls below are history: "How the six look" and the wardrobe there win.*
- *Certain:* a pale living woman's face and body, borrowed. Dark plain dress with long sleeves (`ClothesMournersClothes`, or `ClothesFineClothes01Variant` if it reads better in a PC-mode render), hands wrapped (`DBClothesHandWraps`). Two long gold needles through her hair, crossed, as a head piece. She reads as an embalmer who keeps herself covered, and she says why: *"I don't show my seams to just anybody."*
- *Better, if bone axes are known:* a ring of fine gold cross-stitches at the throat and one at each wrist, standing a hair proud of the skin, and a chatelaine at the hip with scissors, a hook and three bobbins.
- *Best, only if RaceMenu's overlay scripts are installed (read their real source first):* her seams on the skin itself, as a body and hands overlay drawn by code: gold cross-stitch lines round wrists, shoulders, collarbone and one long seam down the spine, plus a slight pallor. Draw them by cutting a public test body mesh with planes and mapping the cuts into its texture space. No face overlays: they are known to crash on a beheading, and nobody needs to find out whether an essential NPC is immune.
- *Not her:* blue skin, yarn hair, a patchwork dress, a bridal veil. She must not remind anyone of a film. Her colours are bone linen, black, and gold thread.
- Faces: see "How the eight look".

**Paper: the Register.** On its stand, open.

> THE REGISTER OF TALLOWMOUND. Kept by E. Goldseam, embalmer.
>
> HAKKELD, Jarl. Nine days. Condition on arrival: surprised. Work: the full rite. He complained throughout.
>
> SIGGA. Twice. Work: the long seam, redone. Do not rush her.
>
> HALDREK, doorman. Work: the neck. (Nine times.)
>
> BRUNN. Work: considerable.
>
> BRUNN. See above. Do not ask me which.

> THE LITTLE THANE. Declined. Says it is how he thinks.
>
> HONOR GUARD, two. Work: none. Never used. Kept dusted.
>
> E. GOLDSEAM. Own work. Took longest. The hands are original.
>
> *(one of three lines, by ending)* HRODGIR, Warden. Finished. Work: none. He had seen to it himself. / HRODGIR, Warden. Won't be measured. He knows what for. / HRODGIR, Warden. Left by the front door. No entry.
>
> *(a ruled line, blank, with the pen lying across it)*

The blank line is for the fourth moment.

**Asking and help: the ribbon.** Each morning there is one gold-thread ribbon on her pincushion. He ties it on one of the staff (activate them carrying it; extend `PressStaff`). If that one falls tonight, twenty seconds later they are back on their feet, once. *"Tie it on whoever you can least spare. One a night. I've tried making two. The second one never holds."* Never the Thane: he has his own way and it is the player's favourite verb.

**Gift.** A line and a small true thing: *"Your cuff was going. It isn't now."* If the installed script extender really has it, one worn piece of light armour or clothing is quietly improved a step. And once, a hat for Haldrek, on his rack, hers by the stitching.

**She makes things.** Two commissions, asked for by button, ready at the next Dawn, materials taken from the house's chests if they are there and named if they aren't: **the Warden's Coat** (plain clothes on a vanilla model, a little more to carry: *"I put in pockets. Nobody ever puts in pockets."*) and **Goldseam Leathers** (a light set on the vanilla leather models, a step above what he could buy at his level, no more).

**Talk.**
> *First:* Mind the pins. No, stay. You're the first warm thing through that door in sixty-one years and I'd like to see how you're put together.
>
> *Usual:* There you are. Turn round. No, nothing's torn. Pity.
>
> Everyone in this hill is my work. I don't say so in front of them. It makes the Brunns stand oddly.
>
> Haldrek's neck. Nine times. He bows to robbers. I've stopped asking why and started buying thread.
>
> Sigga is my best seam. That's why she's slow to rise. I told her not to rush it, and she never has.
>
> People ask me which Brunn is which. I know. I did them both. I shan't say. It would get back to them.
>
> I'm mostly original. I was careful with the hands.
>
> His lordship was nine days a Jarl and then mine. He complained about the linen. He's still in it.

---

### Kynreeve Azhkarra, the Bedchamber

**Who.** A Dremora officer of the Gate of Ash who once held a breach against four hundred. Sixty-one years ago a young Hrodgir needed a stone lid shifted, summoned an afternoon's help, and let a lawyer write the terms. The lawyer was paid by the word. She is bound to keep the Warden's chambers until they are clean. They are in a barrow.

For sixty-one years there were no chambers, only a nook, and a nook is not chambers. She was on retainer, in Oblivion, with plans. Then he opened the bedchamber.

**Voice.** Formal, exact, martial, contemptuous. She never says she can't do the work. She says it is beneath her, and does it perfectly. Housekeeping is a campaign: *"The dust has been driven from the north wall. It will regroup."* "Warden" starts as an insult and becomes a rank.

**Wants.** To be discharged properly. A Kynreeve can't walk out on a pact, even a stupid one. Underneath: this house is assaulted every night and has not fallen in four thousand years, and she did not expect to respect it.

**Look.**
- *Certain:* the contract obliges "a seemly mortal aspect", so she wears one: a Dark Elf woman's face, borrowed, grey-skinned and red-eyed, in barkeeper's clothes with an apron (`BarkeepClothes01` or `ClothesBarKeeperVariant`). A Daedra who looks almost like a housekeeper and holds a mop like a spear.
- *Better:* two short swept-back horns as a head piece. *"The clause says 'seemly'. I have decided that horns are seemly."*
- *Best, and the player's own choice:* her real face. The game has female Dremora head parts (`FemaleHeadDremora`, `FemaleEyesDremora`, `HairFemaleDremora01`, `HairLineFemaleDremora01`) and no female Dremora to borrow, so her third "face" is a real `DremoraRace` record with no template and no FaceGen of ours. The engine builds such heads itself, and may get the colour wrong. So it is behind a switch he controls, in the story: once she has moved in, clause nine on the framed contract can be struck out. *"She says you may not like what's underneath. She says it hopefully."* Strike it and she drops the seeming. Write it back in and she puts it on again. Tell him in the report that this is the one face nobody could check, and that the pen is right there.
- Faces: see "How the eight look", and the true one.

**Paper: the contract**, framed, and the letter that comes with her.

> To the Warden of Tallowmound,
>
> I am Ingmund Thrice-Sealed, executor of estates, Dawnstar. It is my solemn duty to inform you that you have a member of staff you were not told about.
>
> Sixty-one years ago, as a much younger man, I drew up a summons for the late Hrodgir Tallow-Hand, who wished a stone lid moved. He asked for an afternoon's help. I wrote "to keep the Warden's chambers in good order until they are clean." I was paid by the word.
>
> The pact binds the summoned party wherever a Warden of Tallowmound keeps chambers. For sixty-one years there were no chambers, only a nook, and a nook is not chambers. I checked. So did she.

> There are chambers now. She will be with you by the time this is.
>
> She is aware of this letter. She watched me write it. She corrected my spelling.
>
> There is no fee. Please do not write back. She has asked me to add that she will know if you do.
>
> *Ingmund*

> SUMMONS AND TERMS OF SERVICE, between HRODGIR called Tallow-Hand, Warden, and his successors, and AZHKARRA, Kynreeve, of the Gate of Ash.
>
> One. The Servant shall keep the Warden's chambers in good order until they are clean.
>
> Two. "Clean" shall mean free of dust.
>
> Three. The chambers are in a barrow.
>
> Four. The Servant shall shed no blood within the house.
>
> Five. The Servant shall not be touched, thanked or tipped. *(Her addition.)*

> Nine. The Servant shall maintain a seemly mortal aspect during the hours of service. The hours of service are all of them.
>
> Eleven. The Household shall provide adequate quarters. *(In another hand, sharp and upright: IT IS A CUPBOARD. I HAVE MEASURED IT.)*
>
> This pact ends when its terms are met, or upon the line below.
>
> Dismissed with thanks: ____________
>
> *(In the sharp hand: Sixty-one years. Nobody has ever read down this far.)*

**Signing it** is one press, and it is his to do whenever he likes, or never. She reads it twice. *"You understand I can leave." "Good. I wanted that understood."* She doesn't leave. Next morning the bed is made anyway. *"Habit."* Her usual greeting mentions the small print until it is done, and a few of her lines differ once it is.

**The contract is not a condition of anything.** The player decided this: if she says yes, the paper doesn't matter. So her romance starts with the same one button as everyone else's, signed or not. What the writing owes in return is that her yes is unmistakably her own. The pact binds her to the dusting and has never bound her to him. Clause five is her own addition, so it is hers to strike, and striking it herself, unasked, is how her first moment begins (section 8). Before that, a hand held near hers gets a look and nothing else. Nothing she does with him is ever framed as service, an order or a clause.

**Asking and help: the bell.** Ring the brass bell before the chain. She appears in the doorway. *"Tonight? Very well."* The first trap that fires tonight is wound again twenty-five seconds later, once, if nobody living is standing in it. *"I have read the clause on bloodshed eleven times. It forbids me to shed blood in the house. It says nothing about putting things back where they belong."*

**Gift.** The bed turned down; breakfast on the hall table. *"You will eat it. It is in the contract. It is the only clause I wrote."* The basket is hers: *"Put it in the basket. I'll put it where it goes. I will form opinions about what you own."*

**Talk.**
> *First:* Warden. I am Azhkarra, Kynreeve, of the Gate of Ash. I have held a breach against four hundred. I am to keep your chambers. Take off your boots.
>
> *Usual, unsigned:* Warden. You have tracked the Long Hall in again. There is small print on that wall. I mention it for no reason.
>
> *Free:* Warden. I'm not obliged to notice your boots any more. I notice them freely.
>
> Your doorman bows to the enemy. I have explained flanking to him. He bowed.
>
> Nine days a Jarl. In the Deadlands we would call that a lunch.
>
> The twice-buried one takes eight seconds to stand. Three, for soup. I have recommended the soup be made a standing order.
>
> The Kyn keep their word. It is the only true thing mortals have ever said of us. I'd like you to remember it was a lawyer who found a use for it.
>
> The cupboard and I have said what we had to say to each other.

---

### Maud Sallow, the Stillroom

**Who.** Sallow & Daughter, chandlers. Every candle in Tallowmound since before the roads, a crate at the door each month, never once come in. She is the Daughter. So was her mother. Nobody has met Sallow. She is in her thirties, blind, and sees whatever a flame of hers can see, which in this barrow is nearly everything. The candles keep the dead asleep because of what her family puts in the tallow, and she will not be drawn on what that is.

**Voice.** Blunt, cheerful about dreadful things, a tradeswoman. Calls him "love" and means nothing by it, then something. Spooky because she is accurate: she tells him where he stood last night and what he nearly did.

**Wants.** To see one thing properly. She has only ever seen the world by small flames: close, orange, low down, flickering. She knows that is how it is. She would like, once, to look at a face for as long as she pleases.

**Look.**
- *Certain:* a borrowed face, plain russet robes with the hood down (`ClothesMonkRobesColorBrown`: black belongs to Eira now), a honey-coloured shawl gone stiff with wax, and on her head a wreath of seven lit candle-ends on a band of linen that covers her eyes. Flame cards, no real light. It is a hat, and hats are the one worn thing version 1 already does. In VR it is the silhouette of the house: spooky across a room, cosy at arm's length.
- *Extra:* he can pinch her candles out, and light them again. She notices. It is also her third moment.
- Faces: see "How the eight look". No witch faces.

**Paper: the standing order**, pinned to a beam.

> SALLOW & DAUGHTER, CHANDLERS. Standing order. For: the Warden, Tallowmound.
>
> Seven tallow, slow, monthly. Leave the crate at the door. Do not go in. (The doorman will bow. You may bow back. It does no harm.)
>
> Two for the Warden's own use.
>
> One, plain, for the cellar step. (Never lit. Send it anyway.)

> Opened: before the roads.
>
> Account: never once paid late. Never once paid. See below.
>
> Terms: in kind. The kind has never been stated. Mother said don't ask.
>
> *(Fresh ink:)* And one for the house, now it has one. M.S. Agreed: ______

Signing it: from the next Dawn there are more candles about the hall and the bedchamber, all of which he can pinch and light, and she can see into every room he lets her.

**Asking and help: the wax thumb.** Ask her "Tonight" and choose one of the seven. A small wax thumb appears on that candle's stand (with HIGGS he can carry it there himself). Leave that candle lit. When the first robber comes within about six metres of it, it goes out by itself, and that room gets up. *"Leave it lit and leave it to me. I'll put it out when they're close enough to appreciate it."* So he can spring a room from the far end of the barrow. It is the core toy, pointed somewhere new.

**Gift.** Something from the still: a restoring potion fit for his level, or a poison, on the shelf by her door. And what she saw: the morning after a night, one line built from the night's own counters. *"You put out Four and then stood there. I couldn't see you by then. I knew you were smiling. They always go quiet when they smile."*

**Talk.**
> *First:* Don't hover in the door, love, you're in my light. Well. Not my light. Come in where there's a flame and let's have a look at you.
>
> *Usual:* It's you. I knew before you did. The hall candle leaned.
>
> I can't see. I can see whatever a flame of mine can see. It comes to much the same, only warmer and lower down.
>
> Sallow and Daughter. I'm the Daughter. So was my mother. Nobody's ever met Sallow.
>
> Every candle in this hill is ours, bar one. The ninth isn't mine. I tried looking through it once. I shan't again.
>
> One of the Brunns hums flat. I'm not saying which.
>
> I've never seen his lordship. Nobody's ever lit him properly. I expect that's most of what's wrong with him.
>
> That's not tallow. Well. It's *a* tallow.

Never explain the ninth candle. She deepens it and stops.

---

### Gudrun Unpaid, the Smithy

**Who.** The ghost of the smith who built the five traps, in a hurry, for a Jarl who died on the ninth day. Terms were on completion. Nobody completed. She has been owed nine septims and a goat for four thousand years, and they gave the goat a statue.

**Voice.** Big, warm, loud, a foreman. Entirely serious about flues and invoices. She shouts at tools so they will hear. She is the only one in the house who raises her voice, and after the quiet of the barrow it is like a window opening.

**Wants.** To be paid, which means to be acknowledged. Underneath: to make something again. Her hand goes through the haft on the fifth blow. She needs his.

**Look.** *Certain, and it needs nothing else:* a broad Nord woman's face, borrowed, in a smith's apron (`BlacksmithOutfit01`), with the game's own ghost ability (`GhostAbility`) on the record. Near the lit forge she should seem a little more solid: if a second, fainter ghost effect swaps in cleanly by script, do that; if not, the line does the work. A smoked-glass visor on her brow and two plaits bound in ember cloth. Faces: see "How the eight look".

**Paper: the invoice**, nailed over the anvil.

> TO: HAKKELD, JARL, in the first week of his reign. FROM: GUDRUN, smith to this barrow.
>
> One swinging blade. Delivered.
>
> One bed of spears. Delivered.
>
> One wall of darts. Delivered.
>
> One oil-fall, with lamp. Delivered.
>
> One dropping gate. Delivered, though by then he had died and I was told to hurry.

> One knocker for the great door, in the likeness of the Jarl. Ordered. Not begun. The client's face was no longer available for reference.
>
> TERMS: on completion.
>
> OWED: nine septims and a goat.
>
> PAID: *(Nothing is written here. It has been not written here for four thousand years. The space has been kept very clean.)*
>
> *(Scratched underneath:)* They gave the goat a statue.

**Settling it** uses a verb he already knows. Take the invoice down, lay it on Hakkeld's offering ledge with nine septims (the ledge that takes sweetrolls). At the next Dawn it is back on its nail with one enormous cut across it: PAID. H. And a new chip of stone by the sarcophagus (section 10). She reads it for a long time. *"...He kept the goat."* From then on she is Gudrun Paid-in-Full wherever a name can be changed by script.

**Asking and help: her mark.** Carry one trap part to her bench before the bell. *"Who trued this, a baker? Leave it with me."* Tonight that trap is louder and truer: everyone it hits or frightens loses one more point of Nerve than usual.

**Gift.** *"I've had a look at your edge."* A small honing of his weapon that lasts a day. Keep it small.

**Talk.**
> *First:* WHO'S LET THE FLUE GET LIKE THIS. Oh. You're alive. Good. You'll have hands, then. Hold this. No, I can't hold it, that's the point. Hold it.
>
> *Usual:* There you are. Come and hit something for me.
>
> Five traps I built for this hill and not one of them paid for. Nine septims and a goat. They gave the goat a statue.
>
> Who's been winding the blade backwards. No. Don't tell me. Sixty-one years. I know who.
>
> He oiled everything. Everything. You don't oil a dart.
>
> Four blows. That's what I get before my hand goes through the haft. I've counted. I've had time.
>
> I had the gate half hung when they told me he'd died. I finished it anyway. I'm not an animal.
>
> Near the fire I'm nearly here. Don't make that face. It's the best news I've had in four thousand years.

---

### Lady Quintilla, the Cellar

**Who.** A vampire of the Cyrodiilic Order, the polite kind, who leased the cellar in 3E 389 because the Emperor had gone peculiar and the court was unbearable, and lay down to sleep until it passed. (It was Jagar Tharn. She has no idea. Nobody tells her in so many words.) Ninety-nine years, twice renewable, rent one bottle a year on the sill. Every Warden since has paid. She never woke to drink one. That is why the cellar is a wine cellar.

**Voice.** Languid, immaculate, amused, two and a half centuries out of date. Says devastating things kindly. Calls the dead upstairs "the staff, bless them". Never says "blood". Says "the red".

**Wants.** Not to be bored. Underneath: everyone she knew is dust, she is frightened of how long she slept, and this is the first house she has ever been in where nobody minds what she is.

**Standards.** *"I don't dine on the household and I don't dine on guests. Trespassers are another matter. One must draw the line somewhere, and I draw it at the front door."* She never harms anyone in the house, and what she does to a robber leaves him alive in the snow.

**Look.** *Certain:* a borrowed face in vampire's dress (`DLC1ArmorVampireArmorValerica` or `DLC1ArmorVampireArmorRoyalRed` with `DLC1ArmorVampireBoots`), always with a glass. A standing collar and a jet comb. No vampire race: those faces come out gaunt. She is an ordinary woman who simply takes care of her skin. Faces: see "How the eight look". When she rests, the lid is shut and she isn't anywhere.

**Paper: the lease**, in the chair with her.

> A LEASE, made in Sun's Dawn, 3E 389, between the WARDEN OF TALLOWMOUND, the Landlord, and the LADY QUINTILLA, of the Order, the Tenant.
>
> The Tenant shall have quiet enjoyment of the cellar and of the long box therein for ninety-nine years, twice renewable.
>
> Rent: one bottle yearly, left upon the sill.
>
> The Landlord shall not knock.
>
> The Landlord shall not open the long box, nor ask.

> The Tenant shall not dine upon the Household, nor upon its guests. Trespassers are not guests.
>
> Renewed. *(A signature nobody can read.)*
>
> Renewed. Hrodgir, Warden. *(Slid under the door. It came back signed. I didn't see who by.)*
>
> *(In pencil, new, very elegant:)* And the use of the upstairs fire, evenings. Q. Agreed: ______

Until he signs that line she keeps to the cellar. After it, she comes up to the hall in the evenings and takes the best chair. It is an invitation over a threshold, done as a tenancy.

**Asking and help: something red on the sill.** Leave a bottle of wine on her sill before the bell (any of `FoodWineAlto`, `FoodWineBottle02`, `FoodSolitudeSpicedWine`, `FirebrandWine`). Tonight, when the last robber in line has fallen a little behind and nobody is looking at him, least of all the player, he is gone. A torch rolls on the floor. The others count heads. *"The one at the back. They never count the one at the back. He'll wake in the snow with a headache and a new respect for cellars."* He counts as frightened off, never as killed, so a bloodless night stays bloodless. The morning after, her cauldron is warm and full (section 5). Never the leader. Never Ketil: she has tried three times.

**Gift: gossip.** *"A little bat told me. Six tomorrow, and the one in front has a drawing of your house. He's holding it the right way up."* She tells him what kind of crew the next bell will bring. For a player who likes to plan, this is the best gift in the house.

**Talk.**
> *First:* It says DO NOT. In fairness, it doesn't say what. Sit down, you're making the cellar look untidy. What year is it? No. Don't. Pour first.
>
> *Usual:* Warden. How are the staff, bless them?
>
> *Upstairs:* I've taken the chair by the fire. I assume that's what it was for.
>
> Nine days! I've had colds that lasted longer.
>
> Your doorman bowed to me for a full minute. I think he recognised the type.
>
> The man with the broom. I've tried, you know. Three times. I tripped, a door opened, and once he simply bent down for a coin. Remarkable.
>
> Two hundred and forty-odd bottles on that sill, one a year, and not one of your predecessors thought to bring a glass.
>
> I lay down because the Emperor had gone peculiar and the court was unbearable. I thought I'd sleep until it passed. Did it pass?

---

### Linn, the Well

*Added at the player's request: "a slightly glowing blue lady", a little fish-like, in a water-themed room. First of the residents to cut if the build runs short; her room is not.*

**Who.** A nereid: a water spirit of the kind sailors used to be warned about. She came up the stream under the barrow long ago, because the water here is still and sweet and nobody draws it. To her all water is one water. Every river, well and harbour under open sky is a door, which is why the bowls work. She used to keep people. She doesn't any more.

**Voice.** Serene, literal, unhurried. She asks questions and waits for the whole answer. She has no sense of personal space or of property, because water goes where it likes. She says dreadful things placidly. She is not a mermaid from a story, not giggly and not childlike: ageless, plainly adult, and a little frightening when she stops smiling.

> I don't keep people. I used to keep people. It was a different time, and they were very heavy.

**Wants.** She can go anywhere and has never once been expected back. Everyone else in the house is held there by a paper. Nothing has ever been written about her, because ink runs. She would like to be somewhere on purpose. Underneath: everything she ever loved she kept under the water, and it never went well. She would like to love something and leave it breathing.

**Why she earns a sixth place.** The other five wait for him. She is the only one who knows what leaving is.

**Look.**
- *Certain:* a borrowed face in plain blue robes (`ClothesRobesBlue`), barefoot. Over her hair, a net of river pearls: a ring, so it survives being turned.
- *The glow:* a constant ability with an effect shader of your own: a faint cold blue-green light at her edges, her body solid. An effect shader is only a record, so code can write one, but nobody here can see it. She must not look like Gudrun, who is see-through. If your own won't pass its checks, try the vanilla `EnchBlueFXShader`; if that is doubtful too, no glow at all, and the skin, the pearls and the light of her room carry it. Don't use a ghost effect for her.
- *Better, when bone axes are known:* two small translucent fins swept back behind the ears.
- *Best, only with RaceMenu's overlay scripts:* her skin tinted properly blue and a faint pattern of scales over shoulders and forearms, drawn by code the way Eira's seams are. Body and hands, never the face.
- Wherever she has been there is a small puddle. Pre-place a few in the hall and the Gallery, show one or two, change them each Dawn. Wet footprints likewise.
- Faces: see "How the eight look".

**Paper: none.** She is the one break in the grammar, on purpose. The sheet pinned in her room is blank and damp. *"It was a lease, I think. It ran."* Her line to sign is the whole of her fourth moment.

**Asking and help: the lid.** Lift the lid off the well before the bell (by its ring, or point and press). *"Leave the lid off and I'll walk the walls tonight. They bring fire into a hill full of water. I only remind them."* When the first robber reaches the middle of the Long Hall, every torch in the party gutters and dies at once, with a hiss he will learn. Each robber who was carrying one loses Nerve exactly as version 1 already has it for a torch that dies. Nothing new is invented: it is an old rule, fired on purpose.

**Gift.** A pearl in his pocket (`Pearl`, `PearlSmall`), or something for the stillroom that Maud asked for (`NordicBarnacles`, `SlaughterfishScales`). And once she is home, the first time each day he leaves by a bowl: *"The stones here are wet. Somebody saw you off."*

**Talk.**
> *First:* You're the one who opened the lid. Hello. You're very dry. Is that on purpose?
>
> *Usual:* You're back. Where did you go? No, all of it. Start from the door.
>
> All water is one water. The well, the White River, the harbour at Solitude, the cup in your hand. I'm in all of it a little. Don't think about the cup.
>
> The ones upstairs are so still. I asked the doorman how he stands it. He bowed. I think that was the answer.
>
> I can only go where the rain can. I tried a cave once. It was like being a letter nobody sends.
>
> Ink runs. Chalk runs. Nobody has ever written me down. I used to think that was freedom.
>
> Tell the candle which place you want kept. It tells the candle woman and she tells me. We have an arrangement. She doesn't like it either.
>
> I was in a man's lungs once. Briefly. He was very good about it.

---

### The household

*Added by the player on 29 December 2026 (his words are in `PROGRESS.md`). Lines: `tools/servant_texts.py`. Hours and places: `tools/annex_household.py`. Clothes: `data/house.json`.*

**The rule.** Every one of them is somebody's, and he can tell whose from across the hall in the dark: by how she moves and by the light she carries. They stand back, never sit at the long table, and send him to their mistress, whatever he asks. Five are up at most, one fewer for each of the lady and the guard while she is about, and one place is kept for a newcomer until she is there; the others sleep in the servants' hall. On a night with raiders none of them is there at all, and the beds are empty. They come at dawn, one at a time, once their mistress has settled in and the castle is at least Sheltered; the second of a pair comes three days after the first at the earliest, and Halla only after one more raid he has won. Each is first seen standing still, in good light, at the throne end of the hall. Azhkarra has none. She is staff herself, says so, and runs the rest. They curtsy when she goes by, all but Cinder, who thinks better of it. She finds one fault with each of them a day, never the same one twice running, so that nobody loses heart. (That last is story. So is what stands below under *The others* and *Lovable*, apart from what their lines mention. *They move*, *Habit* and *Light* are built.)

All eight are grown women, or were made in the shape of one. **The sewn, the fire, the thralls and the river can never be asked for anything intimate, by this mod or by any other.** A yes counts only from somebody living, grown and free to leave. That is two of them: Aslaug and Tove may each offer, of her own accord, once Maud has long made up her mind about him (all four of her moments), and only if OStim is installed. Without it nothing is said. If he says no, nobody mentions it again. They may say no on any night, and sometimes do.

**Eira's: Hem and Tuck, who are sewn.** Neither was ever alive.
- *Hem* is cut from the finest bolt in the linen room, put by for his lordship in case he turned out to be right about the first one. Some seams want two people, and Eira keeps those for the Warden. Sheets want two as well. Hem is up at five, carries baskets, and reads people's seams as others read letters.
- *Tuck* is what was left of the bolt: the same pattern, a hand shorter where it ran out. Eira left the mouth till last, couldn't settle on an expression, and put in some stitches to keep the place. Tuck sleeps in the bottom drawer, comes on at eleven, and tries twice as hard.
- *They move* evenly, a little slower than a person would; their boots can be heard. *Habit:* when he catches sight of one of them on her way somewhere, she stops dead for five seconds, as if put down, with her face to him, and then goes on. Not again for the next three quarters of a minute, and never in a doorway. It isn't fear. Linen doesn't walk about in front of people. *Light:* two white points, where her buttons are.
- *The others* tell them everything, since they can't pass it on. *Lovable:* Hem mends his things before he knows they are torn. Tuck counts his buttons after a bad night, to be sure all of him came back.

**Maud's: Aslaug and Tove, who are alive.** Free women, paid by the month. There is a lantern by the door, should either want the road.
- *Aslaug*, thirty-five, cooked for the mine at Dawnstar: forty men who ate with their hats on. In town they said that up here the lights go out one at a time. She thought that anybody who takes such trouble might also wash up, and came with her own ladle. She has the kitchen till two.
- *Tove*, thirty-three, spent nine years with a ship's chandler, selling rope, before she found out that there is another kind. She came when Aslaug wrote home: "Warm kitchen. Bow to the doorman." She has the afternoons, is learning candles, and has singed every cuff she owns.
- *They move* briskly; they have things on the stove. *Habit:* they bow to the tall candlesticks in the great hall, once those stand again (from Restored on). One of them is generally Maud. *Light:* a taper in the hair, burning green. Maud can see by it, and asked them first. When either wants to be by herself she pinches it out, and Maud has never asked. (Story: in the game it always burns.)
- *The others:* Aslaug lays a place for everybody, including those who don't eat. Tove talks to Hem and waits for the nod. *Lovable:* on a bad night Aslaug puts a plate by for him, whichever way it goes. The candle in the window was Tove's idea.

**Gudrun's: Cinder, who is a fire.** A flame atronach who got tired of being summoned. Two hundred wizards had called her up for a minute each, in the middle of something, and not one had asked of what. Then there was a forge in the north where a fire was making a thing instead of ending one. She came by herself, minds the hearths, and every evening looks a little surprised to be here still.
- *She moves* in darts, quicker than anybody, and then hangs still. *Habit:* she leaves an ember where she has stood, which goes out by itself. *Light:* all of her, orange.
- *The others:* Gudrun is nearly solid beside a fire, and now there is a fire that follows her about. Neither has remarked on it. Cinder and Drift have never been nearer than the length of a room. They leave each other warm towels and basins of steam. *Lovable:* she keeps his side of the fire warm, and burns low if he takes the other chair.

**Quintilla's: Berrit and Halla, who signed.** They came over the wall, were caught, and were offered the usual, which is waking in the snow with a headache, or a situation: a year and a day, wages, a robe, and out by the front door. The bite is clause four, and both initialed it. Nobody is bitten who hasn't signed.
- *Berrit* did nine years of houses and was never once heard. Quintilla was standing behind the curtain. Berrit has the evenings.
- *Halla* was the one at the back, with the lamp. Nobody ever counts that one. Quintilla had. Azhkarra made Halla read the contract aloud before she would let her sign it. She is up till three.
- *They move* slowly, as if carrying something full; they sweep, and stand at the windows, looking out for the kind of person they were. *Habit:* the head stays turned to where Quintilla is, through walls if need be, as long as she is up. *Light:* a red drop at the throat, on a high black ribbon.
- *The others:* Aslaug has stopped counting the knives. *Lovable:* Berrit could once tell you to the hour how long she had left. Lately she says "about a year". She said so last month, too. Halla waits on the stairs for whoever is last.

**Linn's: Drift, who is a piece of a river.** She isn't a dead woman, and nobody drowned. Somebody washed linen at one stone in the White River, every morning for fifty years, singing. She grew old and died in Windhelm, in bed. Nobody told the river. It kept her place for her, out of habit, until the habit could fold a towel. Linn found it and left the lid off. Drift goes out with the water when she likes, and is back at nine at night, for the floors.
- *She moves* as if wading, the slowest of them all. *Habit:* wet footprints, which dry. *Light:* pale blue, all of her, and one can see the room through her.
- *The others* wake to find their towels folded in the order they will want them. *Lovable:* she hums half of a washing song. The other half was always sung on the way home, so the river never heard it. Some nights there is half of another tune from the throne end, and the two very nearly fit.

**The lady and the guard.** This is told and not shown: it is in their lines, and no script moves anybody aside. They like to be out of the lady's way before she has come round the corner, and none could say how she knew. The guard they treat as they would a pillar, all but two: Cinder, who warms her through on clear mornings and starts with the left hand, and Tuck, who once dusted her as far as the knee.

### Isveig, the lady of the castle

*Added by the player on 29 December 2026 (his words are in `PROGRESS.md`, "A seventh resident"). The six came with the old house. She came with the castle.*

**Who.** One particular winter. The castle was begun in a winter that would not end, and the masons built through it instead of waiting. When the last stone went in and the great door was shut, there was still some winter indoors. The rest went north in spring. She is what was left inside. She was never alive the way people mean it, so she never died: she is not a ghost and says so ("A ghost is somebody who used to be here. I am somebody who was never supposed to stay."). Household after household lived here with a draft on the stairs that was thought to be fond of them. They set a chair for her at the throne end. The last night the hall was full was a wedding, and it snowed, and the roof came in. Nobody was hurt; everybody got out to Dawnstar, and nobody came back. She has the dress. The bride left it on the stairs.

**Why the castle makes her.** Outdoors she is nobody: there is a great deal of her out there. Only indoors, with a roof on, is she somebody. When the roof fell she ran to the one place where the water still moved, the garden's waterfall, and stood still in it. So every repair gives her back a piece of herself. That is the whole of her magic, and she explains it as housekeeping.

**What she is not.** She doesn't light candles and never has ("I have put out a good many. By sighing."). She doesn't know who lit them before Hrodgir and hasn't asked. She isn't the draft the Jarl complains about: he was complaining before she was built. He says otherwise. She was in the ice through all of the story and saw none of it. The Vigil has never heard of her: she isn't on their list, and is a little hurt.

**Voice.** Low, very clear, unhurried; the courtesy of a great lady receiving a guest in a house with no roof. Long, well-made sentences once she is out of the ice. She counts in winters and speaks of them as relatives. She speaks of the last household in the present tense, as if they had only stepped out. Rules a check can hold her to:
- she never says "cold", "freeze" or "frozen": to her that is how things ought to be. She says "clear" ("It was a lovely clear night. The well split.") and "still";
- she says "indoors" as other people say "holy";
- she asks after a guest's comfort and has no idea what comfort is.
In the ice she has only short pieces of sentences, with rests between them. After each repair she has a little more to say.

**Wants.** She is a season. She is meant to pass, and has passed, every year, for longer than there have been doors. When the castle is whole the great door will open properly and she could go home to the rest of herself. She has never once been asked to stay.

**Unnerving, then lovable.** First a shape in the ice, a hand flat against the inside of it, and a voice from no direction. Then somebody tall who stands with her back to the fire, too still, and leaves the breath out. Then you notice she has put a cushion on your chair, and that she did it badly, because she has never sat on one.

**Look, by stage.**

| Stage | She is |
|---|---|
| Ruin | a shape in the ice of the waterfall: no person at all, a carving of light and shadow with one hand on the inside. She only speaks |
| Sheltered | out of the ice and in the garden. Frost over all of her, thick and white; a heavy crust of ice swept back from her head; hardly moves |
| Restored | walks to the throne end of the hall and to the balcony. The frost has drawn back to hands and hem; the ice at her head has gone thin and clear |
| Enchanted | herself: skin like snow at dusk, violet and silver, the ice as thin as glass with a slow light in it, and one snowdrop growing in it |

- *Outline:* the only one of them all who isn't the same on both sides. Everything about her head is swept to her left, as the wind left it when the door was shut.
- *Main color:* winter dusk: grey violet and silver. *Hair:* loose, very long, pale. *Face:* pale Breton or Nord, with frost over it (the High Elf faces the first note asked for are golden, and she must never be). *Stands* with her hands folded (`IdlePray`). *Habit:* one slow movement of the hand, as a hostess shows a guest in (`IdleDialogueWelcomeHandGesture`). The hair is that of the borrowed face.
- *Signature:* the stopped wind: a sweep of thin ice blades behind her left ear, a hand and a half long at most.
- *Clothes:* the wedding dress nobody came back for (`ClothesWeddingDress`, `ClothesWeddingSandals`).

**Places.** While the castle is only Sheltered, the garden, by the waterfall. From Restored on she goes round, three hours in each: the garden, the balcony over the sea, the throne end of the hall (sitting in her chair, or standing near it); seven to nine in the evening always the hall, nine to eleven always the balcony. From eleven at night to five in the morning she is not to be seen; as long as there is ice left, the shape is back in it. Never by the fire. That flames stand up straight where she is, is something Maud says; nothing shows it.

**Paper:** an invitation, in a very good hand, that was never sent. It is for a supper. The date is the night of the wedding. It lies on her chair, and after the second moment on the arm of his.

**Asking and help: the latch.** Leave the balcony door on the latch before the bell. "Leave the balcony door on the latch and I'll see that it snows. Only a little. Only on them." When the party is halfway through its walk, it begins to snow indoors where they are. All of them stop for six seconds, and each loses a little Nerve. What she says about their whispering is only her way of putting it: no script silences them. It snows for twenty-four seconds, once a night, and after a night he has kept the latch is down again.

**Gift.** Something out of the snow: frost salts, snowberries, once a flower that has no business to be out, and once one of the steward's forks.

**The refactored.** One button, refactored, like the others. The first can be had through the ice, once she has said four things from in there; for the second she has to be out of it. There is no other condition.
1. *The hand in the ice.* Garden, waterfall. She has a hand against the inside. He puts his flat against the outside and leaves it there while she counts something that isn't seconds. Stays: the print of his hand in the ice, and later, when there is no more ice, in the window next to the balcony door. Nothing ever freezes over it.
2. *The rest of the dance.* The throne end. The music stopped in the middle, that night. She would like to know how it ended. He gives her his hand and stands still; she goes round him, once, as slowly as snow. Stays: her chair is turned to face his, as soon as he can't see it happen.
3. *A cup.* The balcony. She has never been given anything warm that she didn't put out. He puts a hot cup into both her hands and his round them, and they see how long it will steam. Stays: the cup on the balustrade, with a cup of ice standing in it that never melts.
4. *The door.* The balcony door stands open, and the rest of her is out there, calling, all of the north. The first thing she ever said to him, out of the ice, was "Shut the door". He may do it now, with her on this side. Stays: she does. (The door is open again the next time he looks: the others like to go out there too.)

### Steinvor, the last sentinel

*Added by the player on 29 December 2026 (his words are in `PROGRESS.md`, "An eighth resident").*

**Who.** A guard made of the castle's own stone. The masons had a block left over, and a winter left over, and wasted neither: they carved a sentinel for the head of the hall and set her facing the door. She was a statue for a long time. Then some of the lady's winter got into a crack in her, and froze, and something had to give. She took a step. The castellan of that day was a practical man. He gave her a post and an order, in writing: *Hold the lady's door until relieved.* He meant his wife. His wife left with the carts on the night the roof came in. Steinvor looked about her, found one lady left, and carried on. ("Orders said the lady. One lady left. Didn't ask further.") She stood in the garden with her back to the ice, facing outwards, for all the years the castle was empty. Not dead, never alive before, and nobody's ghost: stone that was given something to do.

**Voice.** Few words. Dry as a wall. Reports, not conversation. She leaves out "I" where she can. Rules a check can hold her to:
- she never asks a question: she states it and waits ("You're late." "You'll want the left one.");
- no sentence of hers is longer than ten words, and most are under six;
- she never says "please", "sorry" or "feel"; the nearest she comes is a number;
- she calls the lady "my lady" or "the lady", and him "Relief", because the first time she saw him she took him for hers. He wasn't. She kept the name.

**Wants.** To be relieved: properly, in the right words, by somebody who has the right. She has no idea what she would do the minute after, and it is the only thing she is afraid of.

**Unnerving, then lovable.** One of the statues is her. In the ruin it stands in the garden with its back to the ice; once the lady is out, on its plinth in the hall. The others have been known to turn their heads. She never does: she thinks it's undignified. Two days after the lady has come out, that one statue is standing somewhere else, on the far side of the way in, and the plinth is empty. Two days later at the earliest she steps down, a good way off, in good light, and reports. All of it happens only where he can't see it. Later he finds that his boots are always warm: she has been standing them on her feet.

**Look.** *Outline:* the broadest, and with the crown the tallest, square, with a crown like a wall. *Main color:* the castle's own gray stone, veined. *Hair:* on the statues a carved braid laid round the head under the crown, and a little moss at one shoulder; when she walks, the hair of the borrowed face under the same wash of stone. *Face:* Nord, broad and level, all stone (the second shared type: she is stone first). *Stands* at ease, facing outwards, always outwards. *Habit:* salutes (`IdleSalute`). *Signature:* a mural crown, small, of the castle's stone, cut like battlements, with one merlon missing: it broke off when the roof came in. *Clothes:* carved Nordic armor (`DLC2ArmorNordicHeavyCuirass`, `Boots`, `Gauntlets`), under a wash of stone. On watch she is a statue, and herself: held perfectly still by the game, the way the game does it with its own mannequins (his order of 29 December 2026: "On watch she is herself held perfectly still, not a carving"). She counts as one of the thirteen then, so there is one servant fewer all day long. The carving is kept and takes over in four cases: "Plainer, please", which takes the stone off her; thirteen people up already; `"watch": "carving"` in `data/house.json`, should she blink or sway in the headset; and in the doorway below on a raid night, where nobody of the house may stand in the way of the raiders and the length of a raid was measured with a stone.

**Places.** From seven to twelve and from two to five she is on her feet in the armory. From twelve to two and from five to seven she is the statue on her plinth in the hall. From seven to ten in the evening she is up, in the hall. From ten at night to seven in the morning she is a statue again, by the lady's door, the one to the garden. Nobody ever sees her on the stairs.

**Paper:** her standing orders, on a slate: one line and a signature, and under it the tally, which runs off the slate and on down the wall.

**Drills, not sparring.** Decided for safety: nobody here can test whether the game would keep a real bout harmless (followers and other mods join fights by themselves). So she doesn't fight him; she drills him. On the training floor, when he asks, she calls a target, he hits it, she counts, and she tells him how he did. Ten calls make a round, with eight seconds for each: the three dummies, or the three targets if he holds a bow, a crossbow, a staff or a spell, and now and then his shield. If he steps off the floor or presses her again, it is over. No fight ever starts, so nobody can join, nothing is a crime, nobody is hurt, and the dummies and targets teach no skill. She stands well clear of what he swings at. ("Don't hit me. Not a rule. You'd hurt your hand.")

**She has watched the last raid** and has one remark about it, from what really happened: whether he won, whether the Jarl walked, whether nearly all of them ran, whether nobody was hurt, how many candles were out, how long it took.

**Asking and help: the duty board.** On the armory wall hangs a board with the doorways of the way below painted on it and one peg. He puts the peg into a doorway. That night, when the first of them gets there, a statue is standing in it that wasn't there before. They stop. They hold a short, unhappy meeting. Then they go round her one at a time, and the party isn't a party any more but a line. Nobody fights her and she touches nobody. She is put there only while he is well away and can't see the doorway. In the morning she is back, and after a night he has kept so is the peg: it is for one night. "Was told to hold it. Held it. Nobody said how long."

**Gift.** Things found while standing still: arrows pulled out of a wall and straightened, a whetted edge, a flat septim, once a pebble. ("It's from the same block. Don't make a thing of it.")

**The refactored.** refactored, like the others. She leads nobody up or down a stair, so the first two can be had only while she is upstairs and the last two only while she is in the hall; otherwise she glances that way once, and it keeps.
1. *Hold this.* The armory. She puts her halberd into his hands: arm out, for a count of three. It is the first time in all these years that hers have been empty, and she looks at them. Stays: her halberd stands in the rack next to his things.
2. *The left hand.* The training floor. In clear weather the winter in her joints comes back and her left hand won't close. He takes it until it does. Stone holds warmth till morning; she says so as a fact about stone. Stays: a warm stone on the chest at the foot of his bed. (She says it is in the bed at night. Nothing moves it.)
3. *About face.* The hall. She has guarded it all this time with her back to it, because that is how it's done. If he will stand her post for one minute, facing outwards, she will turn round and see what it was. She looks for the whole minute (told in the box; what he has to do is stand close to her for five seconds). "It's got a ceiling." Stays: on her plinth she faces the room.
4. *Relieved.* The head of the hall. The words have to be right and it has to be somebody with the right to say them. He says them. She stands relieved, and it is the first time anyone has seen her not know where to put her feet. He sets the broken merlon back in her crown. "No post," she says. "I'll stay here, then. Not on duty." Stays: the tally on the wall ends, with a line under it.

### The lady and her guard

They have spoken perhaps thirty words to each other in all this time, and each could write a book about the other. Isveig knows that Steinvor stood with her back to the ice for three hundred winters, and thinks it the most courteous thing anybody has ever done. Steinvor knows that the lady hums. "Didn't report it." Isveig would like her to sit down. Steinvor would like the lady to stop leaving doors open. There is some of the lady's winter in Steinvor's joints: it is why she can move, and it aches when the lady is sad, which is how Steinvor knows, and neither has ever mentioned it. Nobody in the house has the heart to tell the lady that the castellan meant his wife. Steinvor knows. She has decided the castellan was mistaken.

**What the others think.** The six are careful with the lady and at ease with the guard. Nobody is jealous. The servants say how they keep out of the lady's way without being told, and how they mind the guard, except for Cinder, who warms her on purpose, and Tuck, who once dusted her as far as the knee. All of that is in their lines; nobody really steps aside. What the six, Ketil, Hrodgir and the Jarl say about the two is in `tools/opinions.py`; what the two say about everybody, in `tools/lady_texts.py` and `tools/guard_texts.py`.

---

### What they think of each other

One line each, in rotation, under "The others". Extend in the same voices until each has a line about every other resident and about Haldrek, Hakkeld and Ketil.

| | Says |
|---|---|
| Eira, of Azhkarra | She irons. I've never seen ironing done in anger before. The results are very good. |
| Eira, of Quintilla | She asked if I do alterations. I said, for the living and the finished. She said she'd have to think which. |
| Eira, of Gudrun | She shouts so the hammer will hear her. I think it's sweet. |
| Azhkarra, of Eira | The seamstress is the only one in this hill who finishes things. |
| Azhkarra, of Maud | The witch drips. On purpose, I think. |
| Azhkarra, of Quintilla | The tenant leaves glasses. One. Every. Where. |
| Azhkarra, of Gudrun | The smith shouts. It is the first sensible noise I have heard in this hill. |
| Maud, of Eira | She's the only one here who looks the same in the dark, I expect. |
| Maud, of Azhkarra | She trims my wicks when she thinks I'm not looking. I'm always looking. |
| Maud, of Quintilla | Not one candle in that cellar. I don't like a room I can't see into. I leave one on her step. She puts it out. We understand each other. |
| Gudrun, of Eira | She mends people and I mend things. We each think the other has the easy job. |
| Gudrun, of Maud | The candle woman can only see me by the fire. So I wave. |
| Gudrun, of Quintilla | Her downstairs walked through me to see if she could. She could. We don't speak. |
| Quintilla, of Eira | The seamstress and I have an understanding. She doesn't ask what I was, and I don't ask what she's made of. |
| Quintilla, of Azhkarra | The help is from Oblivion. One could tell from the corners. |
| Quintilla, of Gudrun | I walked through your smith once. It was like a warm draught with opinions. |
| Eira, of Linn | Everything of hers drips. I've put down towels. I've never had anyone to make towels for. |
| Azhkarra, of Linn | There are footprints. Wet. Barefoot. They begin in the middle of the room. |
| Maud, of Linn | She put out my work candle with her sleeve and didn't notice. I've never been so offended. I quite like her. |
| Gudrun, of Linn | Best quench I've had since I died. She puts a hand in the trough and it stays cold all day. |
| Quintilla, of Linn | She tells me the news. All of it. Without stopping. It is like owning a river. |
| Linn, of Eira | She sews so that nothing comes apart. I have never made a thing that stayed together. I watch her for hours. |
| Linn, of Azhkarra | She dries the floor behind me. I've started walking in patterns. She hasn't said anything. She has started mopping in patterns. |
| Linn, of Maud | She can't see me unless I hold a candle, and I can't hold a candle. We shout. |
| Linn, of Gudrun | I can put my hand through her and she can put hers through me. We did it for most of an afternoon. |
| Linn, of Quintilla | She asked whether running water troubles her kind. I said I had never found that it did. She went quite quiet. |

---

## 8. Romance

He asked for simple, and for chemistry over drama. So:

- **Starting is one button.** "Sit with her a while." If he never presses it, she is a friend and a housemate and nothing is missing.
- **refactored each, in order, at most one per resident per Dawn.** There is no other condition, for any of the six.
- **Nothing can be ruined.** Choices colour a scene and never close one. There are no wrong answers, no scores, no timers, and nothing that happens in a raid or with another resident takes anything away.
- **All six at once is fine.** Nobody is jealous. Everybody has noticed. Each has one line about it, below.
- **In VR, chemistry is closeness and hands, not reading.** Every moment is built on standing near, holding still, being handed something, or holding a hand. Keep each to three short boxes at most, two choices at a time, so he is looking at her and not at text. Each hand verb has a press twin.
- **Every moment leaves something in the house.**
- **After the fourth she is a partner.** Her greeting changes, she comes to sit near him in the hall, and her box gains "Stay the night". By default that is version 1's fade, and she is there in the morning with a line: *the candle burns down an inch.* If OStim is installed and limit 3 is met, the same button hands over to OStim's own start at the great bed instead. This mod does nothing else, ships nothing, and starts nothing by itself.

Each moment below: where, what his hands do, what is said, what stays. Use the words as written or better them in the same voice.

### Eira

**1. Measured.** Linen Room. *He holds still, arms out, for three seconds.*
> I need your measure for the register. Arms out. Shoulders. Wrist. Now the neck. Don't mind that. Force of habit. I measure everyone there first.
>
> She writes. *Living. Warm. Fidgets.*

- "What's it for?" → *Nothing, yet. I like to have it.*
- "Do I pass?" → *You're very well put together. Whoever did you took their time.*

Stays: his own line in the register. *THE WARDEN. Living. On the premises. Condition: fair.*

**2. The seam.** *She holds out her wrist. He takes her hand.*
> She unwinds one wrap. Round her wrist runs a line of gold stitches, small and exact. One has worked loose. She unpicks it and sets it again while she talks. "This is the first one I ever did on myself. It shows. I keep it to stay humble."

- "Does it hurt?" → *No. It tickles. Don't tell the others. They think I'm brave.*
- "It's good work." → *It's my best. I had a very patient subject.*

Stays: she leaves her wrists unwrapped when he is in the room. If only the certain look was built, the words carry it.

**3. Something worn out.** *He holds one end of the thread.*
> "Give me your sleeve. No, keep it on, I'll come to you." She mends the cuff where he stands and hums what the Brunns hum. "Hold this end. Tighter. Nothing I make is ever needed twice. The finished don't wear things out. Then you come in, torn every week. Don't stop."

- "I'll try to be careless." → *That's the kindest thing anyone has promised me in four thousand years.*
- "What's the tune?" → *The Brunns'. Or mine. One of us taught the other. We've agreed not to settle it.*

Stays: her quilt on his bed, and a button sewn somewhere he won't see: a very small constant bonus to what he can carry.

**4. The blank line.** At the register. *He takes the pen.*
> She turns the register to his line. She has crossed out "fair". She hasn't written anything in its place. "I've had the pen over it three evenings. I don't know the word. You say it."

- "Staying." / "Spoken for." / "Yours." → she writes it. *There.* She puts her hand in his. It is cool and very clean. *That's not coming undone.*

Stays: the word, in the register, for good. Partner.

### Azhkarra

These happen whether or not the contract is signed. Where a line depends on it, both are given.

**1. Inspection.** Bedchamber. *He stands to attention.*
> She takes the frame down, strikes out clause five with one stroke and hangs it straight again. "That one was mine. I may strike my own." Then: "Stand there. Straight. I inspected four hundred a day and you are the worst-buckled thing I have seen in either world." She sets one strap right, then another. She is very close and not in any hurry. "There. Now you look like someone I'd take orders from. Briefly."

- "Is that an order?" → *An observation. The pact covers your chambers. It does not cover what I think of you. That I do on my own time.*
- "Thank you." → *Clause five. ...No. I struck it. Say it again.*

Stays: his boots, polished, by the bed every Dawn.

**2. The corner.** She is sitting. He has never seen her sit. *He takes the other chair.*
> "This corner is done. Nothing in it will ever need doing again. I'm told one is supposed to enjoy that." A while passes.
>
> *(unsigned)* "I have not seen your sky. The pact keeps me to the chambers. I find I don't mind, if I'm told."
>
> *(signed)* "I have not seen your sky. The pact kept me to the chambers. I could go and look now. I find I would rather be told."

- "It's black, and there are two moons." → *Two. Excessive. I like it.*
- "It's mostly weather." → *Then it's like ours, with less screaming.*

Stays: a second chair beside hers.

**3. The name.** *She hands him his cup. He takes it.*
> "You call me Kynreeve. It's correct. Stop." She looks at the wall. "Azhkarra. If that is too long for a mortal mouth there is a short form. It has been used by two people. One of them is dead."

- "Azka." → *...Yes. That one.*
- "I'll use the long one. I have the time." → *Then say it properly. Again. Good.*

Stays: her name, wherever script can set it.

**4. At ease.** *She holds something out. He takes it.*
> She unties the apron, folds it into a perfect square, puts it in the cupboard and shuts the cupboard. "In my country we don't say it. We give a weapon." It is a small knife with a worn grip. "It has killed four men and a great many turnips. If you lose it I'll know."

- "I'll keep it sharp." → *I'll keep it sharp. You keep it.*
- "What do I give you?" → *(signed)* *You signed the line. Nobody else ever read that far.* / *(unsigned)* *Nothing. The pact says what I owe the house. Nobody wrote this part down. That is why it's mine.*

Stays: **Azka's Paring Knife**, an ordinary dagger with an extraordinary history. Partner.

### Maud

**1. Hold still.** Stillroom, at the work candle. *He brings his face to the flame.*
> "Come to the flame. Closer. I won't singe you. Oh. That's a face that's been outdoors. Somebody broke that nose and somebody else set it. You blink a great deal. The dead don't. It's nice."

- "Do I look how you thought?" → *I didn't think. I'd only ever had you from a candlestand's height. You've a whole top half.*
- "What colour are my eyes?" → *Orange, love. Everybody's are.*

Stays: she turns her head toward him when he comes in, from now on, before he speaks.

**2. What she saw.** One of three, chosen from version 1's own counters.
> *(he has patted the goat often)* "You pat the goat. Every time you pass. Sixty-one years he walked by that goat and never once. I watched you do it from Candle Two and I thought, well. Him, then."
>
> *(he has carried the Thane's skull back)* "When the little king falls down you carry his head back in both hands. Both. I've seen robbers kick it."
>
> *(otherwise)* "You light them gently. He used to jab. I can tell the difference, you know, from the wick's side."

- "You've been watching me." → *I watch everybody. I only talk about you.*
- "What else have you seen?" → *Enough to make the candles for it.*

Stays: one candle on the hall table that is always lit when he arrives.

**3. The dark.** *He pinches out the seven on her head, one at a time.*
> "Put them out. Mine. All seven. I want to know what you're like when I can't see you." When the last is out: "Now I'm only a woman in a room. Say something." Her hands find his face. "There you are. You're shorter in the dark."

- "I'm still here." → *I know. I can hear you not leaving.*
- *(say nothing)* → *Good. That's what I wanted to hear.*

Then he lights them again. *One at a time. I like to watch you arrive.*

**4. One for the house.** *He takes the candle from her hands and lights it.*
> She has made one candle, thick, plain, a little crooked. "It's yours. It'll burn as long as you do. Don't look like that, it's romantic. Put it by the bed. I'll only look in if you leave it lit. That's the arrangement. That's always been the arrangement, with candles."

- "And if I leave it lit?" → *Then I'll see you home.*
- "What's the kind, Maud? On the order." → *...You. It was going to be somebody. Mother said don't ask.*

Stays: the bedside candle. He can pinch it. Partner.

### Gudrun

**1. Four blows.** *He picks up the hammer and strikes where she points, three times.*
> "Watch. One. Two. Three. Four." The hammer falls through her hand and rings on the stone. "Every time. Pick it up. Go on. Hit where I point. HARDER. That's it. That's the first honest noise in this forge since the Jarl died."

- "Like that?" → *Like that. Again. I could listen to it all night.*
- "You're a hard master." → *I'm a dead one. You're the one who has to be hard.*

Stays: the forge is lit whenever he comes home.

**2. The sixth item.** *He holds the bronze in the coals and turns it when she says.*
> "Item six. A knocker for the great door, in the likeness of the Jarl. I said it would frighten nobody. He said that wasn't the point. Hold it in the coals. Now turn it. I'll tell you what he looked like. Sour. Make it sour."

- "Is this him?" → *That's him. That's exactly him. Oh, he'll hate it.*
- "It isn't very frightening." → *No. That was never the point.*

Stays: **a small sour bronze face on the great door of the porch.** Callers who knock now have something to knock with. A new chip appears by the sarcophagus.

**3. Nearly here.** The forge at white heat. *He holds her hand over the coals while she counts.*
> "Bring it up to white. There. Now give me your hand. Count with me. Slowly. I've waited four thousand years, don't you rush it." At ten he is holding warm air. She is looking at her own hand. "Ten. It was four, last week."

- "We'll get to twenty." → *We'll get to twenty.*
- "What did it feel like?" → *Like being paid.*

Stays: by the forge she is a little more solid than she was.

**4. Paid in full.**
> *(bill settled)* "That's what it's for, isn't it. You get paid and you go. I felt a door open when he signed. It's still open. It's just there, by the bellows."
>
> *(bill not settled)* "They say you only stay for what you're owed. I've stopped looking at the bill, lately. I look at the door you come in by."

- "Stay." → *I've only just got the flue drawing.*
- "Go, if you need to." → *I don't. That's the first time I've been able to say so.*

> "Take the hammer. I can't lift it and it shouldn't hang on a wall. Somebody should swing it."

Stays: **Gudrun's Hammer**, a plain good mace. Partner.

### Quintilla

**1. Catching up.** Cellar. *He pours.*
> "Tell me everything. Start with the Emperor."

- "There have been a few." / "You may want to sit down."

> "...All of them? The whole line? And the Dragonfires?" She is quiet, for the first time since he met her. "Pour me another. No. Pour yourself one. I shouldn't be the only one drinking at a wake."

Stays: a second glass on her sill.

**2. The neck.** *He holds still while she looks.*
> "Stand still. I'm only looking." She looks at his neck from a hand's breadth, for some time. Then she straightens his collar. "I don't bite people I like. It ruins them for conversation."

- "And people you don't like?" → *Come in by the front door at night with a torch, and find out.*
- "I wasn't worried." → *You were a little worried. It suits you.*

Stays: she stands closer than anyone else in the house does, from now on.

**3. The long box.** *He lifts the lid, because she asks him to.*
> "Open it. You're the only one who may." Inside the lid, scratched small, are tally marks, year after year. And one line cut the night she lay down: *Wake me if it gets better.*

- "Did it?" → *It got older. Then somebody lit a fire upstairs.*
- "Nobody woke you." → *Nobody knocked. It was in the lease. I've always been too good at paperwork.*

She takes his arm to go up to the hall. *Like people.*

**4. Renewal.** Hall, by the fire. *He signs.*
> She strikes out the pencilled clause and writes a new one in ink. *The Tenant shall have the use of the upstairs, and of the Warden, evenings. The Landlord may knock.* "Sign there. Read it first. You're the first of them who would."

- "Signed." → *Then knock, some time.*
- "Evenings only?" → *Don't haggle, darling. You'll get the mornings by default.*

Stays: the lease, framed, in the hall. Partner.

### Linn

**1. The cup.** The Well. *She holds out a cup. He drinks.*
> She fills a cup from the well and holds it out. "Drink. It's only water. Everyone I ever met was afraid to, once they knew what I am. I should like to see somebody do it."

- *(drink)* → *Oh. You did.* A pause. *How was I?*
- "What are you?" → *Water that learned to look back. Drink anyway.*

Stays: the cup on the kerb, always full.

**2. Indoors.** *He sits on the bench. She stays in the water.*
> "Tell me about indoors. I can only go where the rain goes. I have looked up a well at a ceiling for four hundred years and I have never understood what they're for."

- "They keep the weather off." → *Off what? ...Off you? All of it? That's the most extravagant thing I have ever heard.*
- "They're for coming back to." → *...Yes. I thought it might be something like that.*

Stays: every morning after, one pair of wet footprints that stop at the edge of his bedchamber rug and go no further.

**3. Kept.** *He puts his hand in the water, because she asks, and she tells him first what she is going to do.*
> "Put your hand in. I'm going to hold it under for a count of three and then let go. I want you to know I could, and didn't." Her fingers close round his wrist, cool and very strong. One. Two. Three. They open. "That's the whole of it. That is what I learned. It took me nine drowned men and a very patient heron."

- "You let go." → *I let go. I'm quite proud. Don't tell the witch. She'll make it a candle.*
- "Don't do that again." → *I won't. I only needed to do it once, with somebody watching.*

This is the one moment in the house with teeth. Keep it exactly this gentle: she says it before she does it, he chooses, nothing is sudden, and nothing holds his real hand or his view.

Stays: from now on, the wet stones at the far end of every journey.

**4. Written down.** *He pins it up.*
> "Everyone in this house has a paper. A lease, a bill, a contract, a line in a book. Something that says they are meant to be here. Nothing was ever written about me. It runs." She has the blank sheet in her hands and it is wet through. "So I asked the seamstress. Thread doesn't run."
>
> It is a small square of linen. In gold thread: LINN. LIVES HERE.

- "Where shall I hang it?" → *Over the well. So that it's the first thing I see when I come up.*
- "It ought to say more." → *It says the one thing none of the others' say.*

Stays: the linen square, over the well. Partner.

### Everybody has noticed

Said once each, when he has sat with two or more of them.

> **Eira:** You've been sitting with the others. Good. You come back with more to mend.
>
> **Azhkarra:** Your attention is divided among six. I have drawn up a rota. I'm not going to show it to you.
>
> **Maud:** I see who you sit with, love. I see all of it. I'd say if I minded. I'd say it loudly.
>
> **Gudrun:** You've a full dance card. I don't mind. I was never one for dancing. I'll take the hammer hours.
>
> **Quintilla:** So many of us. In my day that was a quiet household.
>
> **Linn:** You sit with all of us. Good. I was told people only had the one. It seemed a small way to hold water.

---

## 9. The nights

The seven candles, the staff, the sockets, the walk and every number of the four story nights stay exactly as they are. The story is over before any of this can happen. Everything new enters the director at six small points.

### The six helps

| Asked with | She does | Where it hooks | Limits |
|---|---|---|---|
| **Eira's ribbon**, tied on one of the staff | That one gets up again 20 s after falling | where a sleeper is marked down for the night | Not the Thane |
| **Azhkarra's bell**, rung before the chain | The first trap to fire is wound again 25 s later | `OnTrapFired`, then `TM_Socket.Rearm` | Only if nobody living stands in it |
| **Maud's wax thumb**, on one of the seven | That candle goes out by itself when the first robber is within about 420 units | the raid tick, then `SetLit(False, who)` with a new who-code | Must be lit when the bell goes |
| **Gudrun's mark**, on one trap part | Everyone that trap hits or scares loses 1 more Nerve | where a trap's scare is handed out | That part, that night |
| **Something red** on Quintilla's sill | The rearmost robber vanishes; the rest lose 3 Nerve, as for a fallen companion | the raid tick | At least two still in play; he is 350 units or more behind the next; between steps 4 and 11; out of the player's sight; never a leader, never Ketil. He counts as frightened off |
| **The lid** off Linn's well | Every torch the party carries dies at once; each carrier loses Nerve as version 1 already has it for a dead torch | the raid tick, when the first robber reaches step 6, through version 1's own torch handling | Only those carrying one |

Rules for all six:
- Once a night each, only if asked that evening, only if she is home, used up by morning. Never while his lordship is walking.
- **Nobody new is ever in the barrow.** No resident walks, fights or appears out there. Each help is a director effect with its own small sound that he will learn: a snip, a ratchet, a pinch from nowhere, a deeper ring, a cork.
- Each is announced before he ever relies on it: her "Tonight" line says exactly what will happen.
- The morning after, whoever helped has one line about it.
- A new who-code for the thumb means reading every place `aiWho` is tested. Do that before writing a line.

### New crews

The raid tables are baked into old saves (law 4). Put new crews in a **new table on a new script** and make `TM_Night` read every crew through one accessor that looks in the old table for waves 0 to 13 and the new one above that. Same six columns as `data/tuning.json`.

| Crew | Comes once | Who |
|---|---|---|
| **Collectors** | two rooms are open | The Antiquarian (behaves like Vesna: mends the first trap, can't pass gold; Nerve 9, Greed 4), four Grave Brokers, one Hired Blade |
| **Bailiffs** | three rooms are open | The Bailiff of the Pale (Nerve 12, Greed 0) and five Hired Blades, along the coast road from Dawnstar. They have come to seize goods to the value of nine septims and a goat. They have the wrong debtor. They leave a writ addressed to Hakkeld |
| **The Vigil** | all six are home | Below |

After the hearth is lit, ordinary nights go: a house crew, one of version 1's plain nights, an odd night, and round again. Choose tomorrow's night at Dawn, not at the bell, so that Quintilla can gossip about it.

### New odd nights

Three more harmless guests, in version 1's pattern: one person, a walk, a paper left on the bench, a line from somebody the next morning.

> **A card.** Olfrid of Dawnstar, Preserver of Game. Madam: I have seen your doorman. I have never seen stitching like it. I should be honoured to compare needles. I enclose a stoat.

Eira, next morning: *He enclosed a stoat. It's very bad. I've fixed it. I'm keeping it.*

> **A sample.** BRIGHTWICK'S PATENT DRIPLESS. Lasts twice as long as tallow! Burns clean! No smell!

Maud: *No smell. What's the point of that.*

> **A pamphlet.** ARE THERE DAEDRA IN YOUR HOME? Six signs. One. An unexplained smell of ash. Two. Animals will not enter. Three. Contracts. Four. The corners are unusually clean. Five. You have been told to take off your boots. Six. You took them off.

Azhkarra reads it twice. *Four is accurate.* The pamphlet only comes before the Vigil. It is the first fair warning.

### The Vigil

The capstone night, once, at the first bell after all six are home.

**Fair warning, three ways.** The pamphlet, some nights before. Maud, the Dawn before: *There's lamps coming along the coast road. Not mine. Bright, righteous little things. Six of them.* And Quintilla's gossip.

**Who.** Sister Ravenna, Vigilant of Stendarr, and five Vigilants: six in all. They hunt exactly what he has been collecting, and she has a list.

> Stendarr's mercy on this place. We're told it harbours a Daedra, a witch, a ghost, a vampire, a thing in the well, and one, I am reading this, "other".

Eira, afterwards: *I've been called worse. I've been called "remains".*

**How it plays.** Mechanically this is Night Three again, on purpose, because that machinery is built and checked: Ravenna relights every dark candle she passes (Brother Aldous's kind), her five are disciplined and want nothing (the temple guards' kind, Nerve 9, Greed 0), and she is braver than he was (Nerve 15). What is new is the player: for the first time he has all six helps, and the night is tuned to want about three of them.

> *(order, on the walk)* Light as you go. Nothing unclean likes to be looked at.

**Three honest ways through,** as on Night Three: break their nerve; split them with darkness behind her; or give them what they came for. If she reaches the gallery with all seven burning and every one of the dead at rest:

> Every lamp burning. Every one of them at peace. Somebody keeps this place better than we keep our own hall.
>
> Out. All of you. There's nothing here but a doorman. Wipe your feet.

Check that only the leader can trigger the blessing, and that version 1's adult-content guard still protects whoever is of Brother Aldous's kind.

**After.** The pamphlet is on the bench with a note on the back in a firm hand: *No Daedra found. One doorman. Commended.* And the supper is laid (section 10).

### Numbers

Add every new number to a new data file read by both the plugin and the simulator, as version 1 does. Targets on the wool hook, for the scripted average player using the helps he has: Collectors about 70% first-try wins, Bailiffs about 65%, the Vigil about 50%. A clever player with no helps at all can still win each. A careless one using all six still can't sleepwalk through the Vigil. The bloodless Vigil is reachable. No night can stick. Version 1's four story nights must still land where they landed, to the percent: if they move, you changed something you weren't meant to.

---

## 10. The house answers back

Reactive writing is cheap and it is most of what makes a place feel inhabited. Everything here is pre-written and chosen, never assembled.

### The complaints continue

Version 1 ends with a stone tablet of complaints leaning on the sarcophagus. Now there is a growing heap of small stone chips beside it, one per event, each its own little book. He will learn to go and look.

| When | Chip |
|---|---|
| The hearth is lit | That there is a fire. That it is not in here. |
| Eira is home | That the seamstress has looked at my cuffs. |
| Azhkarra is home | That I have been dusted. |
| Maud is home | That the candle woman has never lit me properly. That nobody has. |
| Gudrun is home | That the smith has presented her bill. Again. |
| The bill is settled | That I have settled with the smith. Nine septims. The goat is not negotiable. |
| Quintilla is home | That there is a woman in the cellar older than I am, and she will not stop mentioning it. |
| The knocker is hung | That the knocker does not look like me. / *(on the back)* That it looks exactly like me. |
| A bailiff's writ arrives | That I have been served. That I was asleep. That this does not count. |
| The Brunns are heard | That the seamstress has taught them the second verse. |
| Linn is home | That it is damp. |
| A wet night, Linn home | That there is singing in the walls. That it is in tune. That this is worse. |
| Isveig is home | The draft. That it has called on me. That it curtsied. That I am not to be won round. |
| Steinvor is home | That the stone guard does not bow. That I waited. That she is better at waiting. |
| He first sits by the storm window | The draft. That it has been given a window. That it has been seen using it. |
| After the supper | The last. That there was a supper, and I was not asked. That I would not have come. That someone left a plate at my door anyway. It may stay. |

### Ketil, if he was hired

His six remarks are baked. Give him a second set through new code.

> There's a lady in the cellar looks at me like I'm a pie. I've started whistling, so she knows where I am. I don't know why I think that helps.
>
> The seamstress offered to take me in a bit. I said the trousers were fine. She said, "Not the trousers, dear." I've not slept.
>
> The one with the mop says I sweep toward myself. I said, where else. She had no answer. Well. She had an answer.
>
> The smith walked through me Tuesday. Didn't say excuse me. I felt like a doorway.
>
> The candle lady says she's seen what I do when I think nobody's about. I said I don't do anything. She said, "I know. Hours of it."
>
> There's a blue lady comes up out of the well. She asked me what it's like to be lucky. I said I didn't know, I'd never been anything else. She said that was the saddest thing she'd heard all week. I've been thinking about it since.
>
> It's a proper house now. I've never worked in a proper house. I keep wiping my feet on the way OUT.

### Hrodgir, by ending

- **He was given his candle back and is still here.** He has lines of his own, in person.

> You found the plaster. I wondered how long. No, don't tell me how long. I'd only work out what I'd have done with the time.
>
> She'll have measured your neck. She does everyone's neck first. Don't read into it. Read into it a bit.
>
> The one with the mop is my fault. I'd say sorry to her, but she has told me what she'd do with a sorry.
>
> Every First Seed I knocked a hole in that plaster, took a bottle down to her sill, and made good. Sixty-one times. They're all still there. I dusted them.
>
> The one in the well sang on wet nights. I left the lid a finger open for sixty-one years. I never told her I could hear.
>
> Seven rooms and a fire. I kept one room and a kettle. I think you've the right of it.

- **He lies in the niche.** The slip was his last word, and that is enough. Eira's register has him. At the supper there is an eighth place, laid and empty, and nobody says why.
- **He was shown out.** Nobody mentions him. The register says so.

### The callers

If Captain Vero or Vesna calls again, as they could in version 1, each has one new line.

> **Vero:** You've a Dremora doing your corners. I had a Legate who'd have wept.
>
> **Vesna:** You've put in a cellar door I can't open. I've decided to find that charming.

### What they say to each other

In the hall, when two of them are there and he is within earshot, at most one exchange every few minutes, never during a moment or a box. Subtitles, as spoken lines are in version 1. Write at least twice as many as this in the same voices.

> **Azhkarra:** You have left thread on the table.
> **Eira:** I've left a table under the thread, dear. It depends where you start.

> **Maud:** I left you a candle.
> **Quintilla:** I noticed. I returned it.
> **Maud:** You put it out.
> **Quintilla:** That is how one returns a candle.

> **Gudrun:** You stand like a soldier.
> **Azhkarra:** I am a soldier.
> **Gudrun:** You're holding a duster.
> **Azhkarra:** It is a short weapon. I have used shorter.

> **Gudrun:** Can you see me now?
> **Maud:** You're standing in the fire, love.
> **Gudrun:** And now?
> **Maud:** Now you're just a noise.

> **Eira:** You shout at the hammer.
> **Gudrun:** It doesn't listen otherwise.
> **Eira:** Mine never answer back either. I find a soft voice does it.

> **Azhkarra:** You have left a glass in the stillroom. And the smithy. And on the Jarl.
> **Quintilla:** I was circulating.

> **Maud:** You trimmed my wicks.
> **Azhkarra:** They were uneven.
> **Maud:** I had them how I like to look out of them.

> **Quintilla:** I do apologise for walking through you.
> **Gudrun:** No you don't.
> **Quintilla:** No. But I do it nicely.

> **Eira:** Is he in?
> **Maud:** Hall candle's leaning. He's in.
> **Eira:** Is he torn?
> **Maud:** I can't tell from here. Hopeful, are we?

> **Azhkarra:** You are dripping on the flagstones.
> **Linn:** Yes.
> **Azhkarra:** That was not a question.
> **Linn:** No. I answered it anyway. I thought you'd like to know that I knew.

> **Maud:** Stand by the fire, love. I can't see you.
> **Linn:** If I stand by the fire I shall be steam.
> **Maud:** Then I'll see steam. It's something.

> **Azhkarra:** The Jarl has added a complaint.
> **Quintilla:** About whom?
> **Azhkarra:** It doesn't say. It says "her".
> **Gudrun:** ...Could be any of us.

### His reputation

Version 1 keeps three quiet reputations. Each has one resident who values it, and she says so once, the first time they talk, only if it is his strongest.

> **Tidy, to Azhkarra:** Your traps are wound and your door is shut. I checked. I was hoping to be annoyed.
>
> **Feared, to Quintilla:** They talk about you in Dawnstar. Lights that go out one at a time. I do admire a man with a method.
>
> **Kind, to Eira:** Nobody's been hurt in this hill for some time. I notice, you know. I'm the one who'd have had the mending.

### The supper

The morning after the Vigil is won, the long table is laid for seven. If the Vigil was cut, it is laid the first Dawn that all six are home.

He sits at the head. That starts it. Everyone is there, including the three who usually aren't anywhere at this hour. A plate has gone out to the porch; it came back empty and polished. The lady and the guard are there too, on their feet, if they are in the house by then, and each closes the toast with a line of her own. If anybody is still on her way when he sits down, the picture dips slowly to dark once, and when it is light again they are all in their places. Each of them says one line. Then somebody asks him for a toast.

- "To the house." → **Maud:** *It can hear you. It's pleased.*
- "To the staff." → **Quintilla:** *Bless them.* **Azhkarra:** *They held. They always hold.*
- "To whoever's turn it is to wash up." → **Azhkarra** stands. **Eira:** *Sit down, dear. You're free.* **Azhkarra:** *...I know where everything goes.*

After the supper, pinned by the hall door, is a new paper. This is the ending.

> RULES OF THE HOUSE, AS AMENDED
>
> One to Five. As before. See the Ledger.
>
> Six. Wipe your feet. A.
>
> Seven. Bring thread. E.
>
> Eight. Mind what you do by candlelight. M.
>
> Nine. Pay the smith. G.
>
> Ten. Knock. Q.
>
> Eleven. Leave the lid off. L.
>
> *(At the bottom, small, in gold thread sewn through the paper:)* Twelve. Come home.

And then it simply goes on. The chain still works. Somebody is always in. There is usually something on the pillow.

---

## 11. Technical design

Adjust freely. Keep the laws of section 3.

### New scripts, on new quests

- `TM_Home` (quest): the wing's state and the one place old scripts call into. `Upgrade()`, `Dawn()`, room and key state, the six helps' flags, the self-check for the wing.
- `TM_Resident` (eight aliases), with `TM_Folk` above it: everything in section 7.
- `TM_HomePress` (on references): one press-script for everything in the wing, the papers and the bricked doors included, in the style of `TM_Press`. `TM_HomeRead` for what is read.
- `TM_Sort`, `TM_Display`: the basket and the wall.
- `TM_Touch`: hands on house candles and people.
- `TM_Voice`: the one way anybody says anything, the residents too. `TM_VoiceFiles`: which lines have a real voice on this PC.
- Later: `TM_Castle` (the stages, the bell pulls), `TM_Annex` and what extends it: `TM_Bath`, `TM_Arms`, `TM_Kitchen`, `TM_Haunt`, `TM_Household` (with `TM_Servant`), `TM_Lady`, `TM_Guard`.
- `TM_HouseNights`: the new crew table and the accessor.
- `TM_Ids`: generated constants, so old scripts can find new forms (law 6).

### Where version 1's scripts are touched

Code only. Each call goes through a helper that survives the new quest being absent.

| Script | Change |
|---|---|
| `TM_PlayerAlias` | `OnPlayerLoadGame` calls `Upgrade()`. Listens for sleep and calls `Dawn()` |
| `TM_Main` | `Enter` (second chance for `Upgrade`, the slip). `Wish` (home, back, and remembering a place for the Well). `PressKettle` (keys). `PressStaff` (ribbon). `Morning` and `PullChain` (tell `TM_Home`). `End` (start the new part) |
| `TM_Night` | Reads crews through the accessor. The six hooks of section 9. Refuses to begin while he is inside the wing |
| `TM_Extras` | `PickNight` chooses a day ahead and knows the new nights |
| `TM_Sweeper` | Ketil's second set of remarks |
| `TM_Caller` | One new line each |
| `TM_OStim` | The protected list grows (everyone in limit 3). A second start function that takes a bed |
| `TM_Health` | Calls the wing's self-check |
| `TM_Hands` | Passes HIGGS drops on to the display, the keys and the thumb |
| `TM_Debug` | New choices at the end of its menu: another face, give a key, bring a Dawn, everyone home, next moment |

### The wing is a switch

Give every new static, light, sound marker and resident one enable parent. When the bell goes, the house bolts its door: the curtain is replaced by a shut wooden door with collision, and the whole wing is switched off. At morning it comes back. So a raid costs exactly what it cost in version 1, in frame time and in risk, and the checks that passed for it still mean something. If enable parents give trouble in the plugin writer, do it with lists in small batches.

### Other mods, at arm's length

- Every call into another mod's script lives in **its own small script, one per mod**, behind a flag that is asked again on each load. Nothing the house needs may sit in the same script. A missing mod must cost exactly one feature.
- Read the **installed** source of each before calling it. In cloud mode, copy signatures from the mod's own public repository, as version 1 did, and say so.
- **HIGGS, PLANCK:** as in version 1.
- **OStim:** MGO ships a VR build of it. Version 1's stub came from OStim NG's source. Check the installed one still answers to the same names.
- **RaceMenu's overlay scripts:** only for Eira's best look. Body and hands, never the face.
- **The script extender:** `tools/bootstrap.sh` fetches the current SKSE64 script headers. Skyrim VR's extender is older. In PC mode compile against the installed one. In cloud mode use nothing that SKSE64 added after 2018, and check the repository's history when unsure.

### Inside MGO

`sealed-build.md` §15 stands in full: don't assume vanilla behaviour, read the real load order where you can, fix nothing in the pack. For the new part:

- **Faces and bodies.** Borrowed faces will show whatever MGO's face, skin and body mods have made of those NPCs. That is wanted, and it is the other reason each resident has three. Every outfit is a vanilla record, so it arrives already fitted to MGO's bodies.
- **Things handed out by other mods.** Give the new people the same protection version 1 gives its own, and extend the setup script's scan of distribution rules to them.
- **Benches.** All vanilla, so the pack's crafting overhauls apply without a patch.
- **Survival.** The hall hearth is a real fire, there is real food on the table and a real bed, as the Nook has.
- **Lighting.** Tune the wing against a weak-black-level headset as version 1 did. Warm, never bright; dim, never black.
- **Followers.** If he brings one in, they can sit down. Nothing depends on it and nothing breaks.

### Budget

- In the wing: at most thirteen people up at once (the residents who are about, the servants, and two kept free for whoever he brings), never more than three lights on one wall piece, no shadows, no script faster than four times a second, and nothing running at all when he isn't in the barrow.
- The sorter and the display work in small batches on single updates. No waits.
- Every state has a time limit and a way home. Walking out of the front door and back in still mends most things.

### Data and words

- One new data file for the wing, its people and its numbers, read by the plugin builder, the simulator and the checks. Faces are in it, three per resident, so swapping one is a one-word change.
- Every new word in one new Python file beside `tools/texts.py`, imported by it, so the text checks see all of it.
- Silent sound files for every spoken line, long enough to read: about a second plus one for every fifteen characters. They stay, whatever voices are made on his PC.

### Vanilla names used in this file

All of these were checked against the FormKeys table at the commit `tools/bootstrap.sh` pins. Your build will check them again; if one fails, I mistyped it.

- **Furniture:** `CraftingBlackSmithForge`, `CraftingBlacksmithAnvil`, `CraftingBlacksmithSharpeningWheel`, `CraftingBlacksmithArmorWorkbench`, `CraftingSmelterMarker1`, `CraftingTanningRackMarker`, `CraftingAlchemyWorkbench`, `CraftingEnchantingWorkbench`, `CraftingCookingPotSm`, `NobleBedDouble01`, `UpperBedDouble01`, `CommonChair01`, `UpperChair01`, `CommonBench01`.
- **Faces:** `EncBandit03MagicBretonF`, `EncWitchIce01NordF`, `WEAdventurerSpellswordBretonF`, `EncVigilantOfStendarr02DarkElfF`, `EncWarlockNecro03DarkElfF`, `EncWitchFire02BretonF`, `EncWitchStorm01ImperialF`, `EncBandit04MagicBretonF`, `EncBandit05Melee2HNordF`, `WEAdventurerWarriorNordF`, `EncBandit04Melee1HNordF`, `EncVampire05BretonF`, `DLC1EncVampire04NordF`, `EncBandit06Melee1HImperialF`.
- **Dremora:** race `DremoraRace`; head parts `FemaleHeadDremora`, `FemaleEyesDremora`, `HairFemaleDremora01`, `HairLineFemaleDremora01`.
- **Dress:** `ClothesMournersClothes`, `ClothesFineClothes01Variant`, `DBClothesHandWraps`, `ClothesBarKeeperVariant`, `ClothesRobesBlack`, `DLC1ArmorVampireArmorValerica`, `DLC1ArmorVampireArmorRoyalRed`, `DLC1ArmorVampireBoots`; outfits `BarkeepClothes01`, `BlacksmithOutfit01`.
- **Things:** `RuinsLinenPile01`, `RuinsScissor`, `RuinsEmbalmingPick`, `ClothesIron`, `Broom01`, `BlacksmithHammer01`, `BlacksmithTongs01`, `Quill01`, `Inkwell01`; `FoodWineAlto`, `FoodWineBottle02`, `FoodSolitudeSpicedWine`, `FirebrandWine`, `FoodBread01A`, `FoodCheeseWheel01A`.
- **Other:** spell `GhostAbility`; sound `FXFireEmbers01ForgeLPSD`; the idles named in section 7; the `VendorItem...` keywords, `ArmorJewelry` and `ArmorClothing` for the sorter; `PlayerHouseMannequin` and `MannequinActivateTrig` for the extra.
- **Lived in:** `CommonBed01`, `BedrollGround`; package templates `Sleep`, `Sit`, `Eat`; `BasicTankard01`, `WoodenLadle01`, `DLC1SilverGobletBlood01`, `DwarvenCog`, `FoodHoney`, `BeeHoneyComb`, `FoodClamMeat`, `FoodSalmon`.
- **For the Well:** faces `EncWarlockStorm02DarkElfF`, `EncWitchIce02BretonF`, `EncBandit02MissileNordF`; `ClothesRobesBlue`; effect shader `EnchBlueFXShader`; `Pearl`, `PearlSmall`, `NordicBarnacles`, `SlaughterfishScales`.

---

## 12. Automatic checks

*(This is the list for the first wing. There are more checks now, and number 13 is gone with the old saves; the list that counts is the table in `PROGRESS.md`.)*

Keep all twelve. Change them where section 1 says the rule changed. Add three. A stage isn't finished until all fifteen pass, and passing them is still not a playtest.

**Changes to the old twelve**
- **1 plugin:** every version 1 id is present and unchanged; nothing removed.
- **2 references:** every new container doesn't respawn; every wing reference has the enable parent.
- **4 scripts:** every call into another mod sits in a script of its own.
; refactored checks removed
- **6 navigation:** the home island reaches every chair, bench, bed, chest and marker in the wing and touches nothing a raider walks on.
- **7 placement:** as before, for the wing. Every sill, shelf, bell and wick a seated player needs is between 75 and 150 cm. Render the hall and every room, top-down and at eye level, and **look at them**. Ask: would I want to live here? Then the empty-room test from section 5, room by room, written down honestly: who lives here, where does she sleep, what did she eat. Every private end has its bed or its watch, its chair, its six things, its food and its one thing that changes.
- **8 rules:** the four story nights land exactly where version 1's did. The new nights hit the targets in section 9.
- **9 interruptions:** save and load at every state of the wing, of every resident, in the middle of every moment and every box.
- **11 texts:** all the new words. No modern words. Names spelled one way. The word "Falkreath" appears nowhere in the mod. No box over the length limit. And the voice test: no two residents' lines interchangeable.

**New**
- **13 the old save.** Run version 1's own scripts, from the tagged commit, to each of: before the letter, mid-story, in the middle of a raid, and after each of the three endings, with and without Ketil hired. Freeze the state the way a save would: properties and variables kept, code dropped. Bring it up under version 2's scripts and records by the laws of section 3, with new properties on old scripts arriving empty in half the runs. Play on to the supper. Nothing may be lost, nothing may refer to something missing, and the story must still be finishable from every one of those points.
- **14 the house.** Every door can be opened in every order. Every resident arrives, can be found, can be talked to, can reach all three of her places. Every paper can be signed. Every moment of every resident can be reached, with her paper signed or unsigned, and none can be locked out by any order of anything. Every help fires once when asked and never otherwise. Every bowl remembers a place under open sky, refuses everywhere the wish refuses and every interior, takes him there, and the candle brings him home. The basket returns exactly what it was given. The wall remembers what was hung. The wish goes home and comes back. Nothing in the wing can change the count of the seven.
- **15 the switch.** With the bell rung, nothing of the wing is enabled, no resident exists in the barrow, and the actor count is what it was in version 1.

---

## 13. Build plan

At the end of each stage: all checks, the grin question answered honestly in `PROGRESS.md`, commit, continue at once.

| Stage | Build | Gate |
|---|---|---|
| **0. Ground** | Read everything. PC or cloud. Rebuild version 1 from source and confirm it matches `release/`. Tag it. Make the frozen old saves for check 13 | The rebuild is byte for byte the release, or you know exactly why not |
| **1. Proof** | The thinnest slice of every risk: one new region with a door, in the shell, the navmesh, the simulator and a render. One new quest that starts on an old save. One vanilla bench. One resident with one face, one box, one spoken line. One worn piece | Check 13 passes on the slice. If any part of this won't work, change the plan now |
| **2. The wing** | All regions, the house style, lights, sounds, the plaster, the hearth, the bricked doors, chalk, keys in the kettle, the switch | You've looked at the renders and would sit down in that hall |
| **3. The practical house** | Wish home and back. The six bowls of the Well. Chests, basket, bench chests. Bed and Dawn. Every station. Wall and shelf. Chairs | A player with no residents at all would already prefer this house |
| **4. Eira, whole** | The resident system, driven by data, with one resident complete: her private end, arrival, three places, sleep, talk, paper, ribbon, gift, commissions, all refactored, partner | She is worth the trip by herself. Read all of her aloud |
| **5. The other five** | Azhkarra, Maud, Gudrun, Quintilla, Linn, to the same standard, in that order | Each is unmistakable with the name covered, and so is each empty room |
| **6. Hands** | `TM_Touch`: house candles, hands held, each moment's verb, every press twin | Everything works with hands unreadable |
| **7. The nights** | Six helps, the accessor, Collectors, Bailiffs, three guests, gossip | Story nights unmoved to the percent. New nights on target |
| **8. The house answers back** | Chips, Ketil, Hrodgir by ending, callers, the banter, reputations, "everybody has noticed" | The house reacts to at least one thing he did in every visit |
| **9. The Vigil and the supper** | The capstone night, the supper, the amended rules | The bloodless Vigil is proven. The last paper makes you want to go home |
| **10. Extras** | Best first, one commit each: Maud's candles under his fingers; clause nine; Eira's seams on the skin; the hat for Haldrek; mending that really mends; two mannequins; then your own | The core still passes everything after each |
| **11. Ship** | Section 15 | |

**An optional last extra, off by default: a sheet for Mantella.** MGO ships Mantella, which lets him talk aloud with any NPC. It reads extra character sheets from a folder of overrides: a name, a biography, a voice. Write one for each resident from sections 7 and 8 (who she is, how she talks, what she wants, what she knows, what she must never explain) and put them in the package under a clearly named optional folder, with two lines in the readme on where they go. Read the installed version's own documentation for the format. Install nothing outside the mod folder. This is his tool, not ours: the mod itself still generates no text, and ships no voice.

---

## 14. What to cut first

If time, tools or the checks run short, cut from the top and stop as soon as you can. Remove cleanly, note it, and never leave half of something.

1. The Mantella sheets.
2. Mannequins.
3. Mending that really mends, and the hat for Haldrek.
4. The aurora, then the bedchamber window.
5. Eira's seams on the skin (the certain look and the words remain).
6. Clause nine (she keeps the seeming, and the clause stays on the wall as a joke).
7. Maud's candles under his fingers (the wreath stays lit; her third moment uses its press twin).
8. The three new guests, last one first.
9. Hands on people (every moment keeps its press twin).
10. Freezing things on the wall (the shelf with a lip and a display chest remain).
11. Bailiffs, then Collectors (version 1's ordinary nights carry on).
12. The Vigil (the supper is laid when all six are home).
13. Helps, in this order: the lid, the mark, the bell, the thumb, the red, the ribbon.
14. The fourth and third moments of whoever is weakest, never of Eira.
15. A whole resident, in this order: Linn, Gudrun, Maud, Quintilla, Azhkarra. Her room stays, working, with its chalk rewritten.

**Never cut:** for every resident who is built, her bed or her watch, her chair, her six things and what she eats. The hall and its fire, coming home by wish, the hall window, the place names, the six bowls, the chests and the basket, the bed, the benches, check 13, and Eira.

Protect in this order: the old save → the practical house → Eira → the other five as people to talk to → their moments → the helps → the new nights → the capstone → extras. A warm hall with one wonderful resident beats six rooms of acquaintances.

---

## 15. Ship

### Package

- The same mod folder name and plugin name. Version 2.0 in the plugin's description, the installer's data and a new global.
- Keep version 1's package in `release/v1/`. Put version 2 where version 1 was.
- `README.md` and the readme inside the mod: spoiler-free. Add, in plain words: update only from a save made in the back room or outside, never in the middle of a night; nothing kept in the house is ever lost; a save that has seen this version can't go back; the bug-report power can now change a face that looks wrong.

### Install over version 1

Teach `tallowmound_setup.py` to update, and test it on the pretend Mod Organizer with version 1 already in it.

- Everything `sealed-build.md` §15 says about safety still holds. Back up first, verify every copy, touch nothing while the game or Mod Organizer is open, never use `sudo`, never start the game.
- Back up the `Tallowmound` profile's own saves again, to a new dated folder, before replacing anything.
- Replace only the mod folder this script made (it left a mark). Leave the profile, its saves, the load order position and every other profile exactly as they are.
- If version 1 was never installed, install version 2 the way version 1 would have been.
- If you can reach the PC and it is safe, run it. If not, leave the package and the one command, and say so.

### Final report

Show it at the end and save it as `REPORT.md`, spoiler-free, short and honest, in the same six parts as version 1's. The full version goes in `REPORT-SPOILERS.md` behind a warning screen.

1. What was built, in words that give nothing away ("a new part that begins after the story ends"), and what you changed from this design.
2. Everything installed or changed on his PC.
3. What failed, what was replaced by something simpler, what was cut from section 14, and what is untested. State plainly that nothing has been played in the headset, version 1 included.
4. How to update and how it starts.
5. How to remove it, and the line about not going back.
6. **Headset test list, ten items at most,** riskiest first, each with what to do, what should happen and what to write back, worded so that reading the list spoils nothing. In `REPORT-SPOILERS.md`, say what each one is really testing and which number or name to change. Cover at least: the old save loads and nothing is missing; the first new thing he is told to do; frame rate with the most people about; faces that look wrong (and the power that fixes them); worn pieces sitting right; benches placed sensibly; the basket losing nothing; something hung, saved and loaded; one night with every kind of help; hands.

Your last message to him is the report and nothing else. No names, no rooms, no jokes from this file.

Begin now with Stage 0. Don't reply with a plan. Build.
