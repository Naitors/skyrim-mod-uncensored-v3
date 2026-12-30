# Ten ideas for play

**1, 2, 3, 4, 6 and 9 are built** (29 and 30 December), each with a switch of its own under "Small helps..." and a headset test in `PC-FINISH.md` and `REPORT.md`. The other four wait until the player says so.
All ten keep the limits: no new room, no new resident, no new named switch, nobody extra up at once, nothing new drawn in the hall's worst view, raids as long and as hard as they are, nothing sudden, everything doable seated and by point-and-press, no endless gold or skill.

## The list, spoiler-free, best first

1. **(BUILT) A slate by the door that tells you what is waiting.** One press on arriving and you know whether there is something to collect, somebody who wants a word, bread ready, a meal out, or a repair to go and see. Worth it because it saves a round of the whole castle on every visit.
2. **(BUILT) The candle works indoors too.** Raise it anywhere in the home and it offers every bell-pull place, the way back to where you came from, and the house's settings. Worth it because the castle is large, and the settings are otherwise behind a console command.
3. **(BUILT) Drills that count for something.** Finish a round of ten on the training floor and your best score stays on the board; a good round gives a short edge for the road, once a day. Worth it because it is real swinging and shooting with your own hands, and a reason to warm up before you leave.
4. **(BUILT) "Top me up" at the door.** Tell the house once what you like to carry (arrows, potions, food, picks). After that, one press fills you back up to it from your own chests. Worth it because it replaces five minutes of chest menus on every visit.
5. **Ring for supper.** Sit at the head of the long table and ring: the meal comes out now, whoever is home comes to the table, you get your plate and hear what is expected tomorrow night. Worth it because it turns "the food reaches the table" into something you start, once a day.
6. **(BUILT) Choose who you face tonight.** Once the story is over, the chain lets you pick among the crews you have already beaten, when nobody new is due. Worth it because raids are the mod's game, and this makes them something you come home for.
7. **Leave your kit on the stands overnight.** What hangs in the armoury when you go to bed is a little better kept in the morning, up to a modest limit. Worth it because it rewards the habit of hanging things up, with your hands.
8. **One table for tonight's preparations.** At the map table you see everything that is set for tonight and can set the rest from there. Worth it on the tenth raid night, when walking to every room for it has become a chore.
9. **(BUILT) Send things to market.** Put what you don't want in one chest and say so; next morning it is gone and a fair but poor price is there instead, with a daily limit. Worth it because selling junk in a headset is the dullest part of the game.
10. **Your candles decide where the evening is.** The corner of the hall you light by hand is where the household spends the evening. Worth it because the candles you can pinch then do something, every evening.

---

# STOP: SPOILERS BELOW (names, who people are, how things work)

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

Paths are relative to the review copy. "Simulator" means `checks/world.py` with a new `checks/try_*.py` case. Line counts are Papyrus, estimated.

## 1. The slate by the door (build first)

- **What the player does.** Presses a slate (or the existing knocker / the notched plank) in the hall. It answers with up to four short lines: "Maud has something for you. Steinvor would like a word. Bread on the sill. Supper is out. The well room has been mended." Nothing waiting: "Nothing wants you. Sit down."
- **Tenth time.** The content changes every Dawn: gifts (`GiftReady`), a commission that is finished, a moment that is ready, a remark about last night's raid, the oven, a meal, a repair he has not seen yet, a newcomer among the servants. Today all of these are found only by walking to eight people and four rooms and pressing each.
- **Already there.** All read-only: `TM_Resident.GiftReady`, `TM_Resident.MomentReady()`, `QueuedN`; `TM_Folk.Making/MadeOn`; `TM_Guard.Remark`; `TM_Kitchen.Baking/Done/OnSill/Out`; `TM_Castle.Unseen/UnseenBelow`; `TM_Household.Fresh`; `TM_HouseNights.Gossip()`. Hang it on `TM_Home.PressOther`, kind 31 (the knocker, which today only shows one fixed text) or a new kind.
- **Size: small.** About 45 lines in `TM_Home` (or a tiny `TM_Slate`), no new record if it rides on the knocker; one activator and one placed reference if it gets its own slate (the hall's draw calls are at 494 of 500, so prefer the knocker or put the slate in the door passage `HW`, which is not in the worst view).
- **What could go wrong.** A long `Debug.Notification` is cut off in VR: send at most four, each under about 80 characters, or use one message box. `MomentReady()` has a side effect for Steinvor (it sets `Glanced` and may queue a line, `TM_Resident.psc:857`); read `Here && Done < 4 && MomentDawn < H.Dawns` directly instead. It names people, so it is a small spoiler only for somebody who has not met them; list only residents with `Met`.
- **Test.** Simulator: set each flag in turn, press, compare lines; press with nothing set; press on a raid night (must stay silent, as `Press` already returns when `Night.Phase != 0`).

## 2. The candle works indoors (build first)

- **What the player does.** Uses the Warden's Candle inside the home. Today that does nothing unless he arrived by wishing (`TM_Home.WishInside` returns when `!CanGoBack`). New: a box with "Go somewhere in the house" (the nine bell-pull places, through the two-step menu that exists), "Back to where you were" (only if `CanGoBack`), "The house..." (moving magic, how spooky, voices).
- **Tenth time.** It is travel and settings, used on every visit. The bell pulls stay as the in-world way; this is the same thing from where he sits. The spooky setting, the moving-magic switch and the voice switch are reachable today only through `TM_Home.Bug()` (`TM_Home.psc:1247`), which needs `startquest TM_Debug` typed into the console: awkward in a headset, and he asked for that setting by name.
- **Already there.** `TM_Main.Wish` → `TM_Home.WishInside`; `TM_Castle.AskWhere()` and `Pull()` (make the walk part callable without a pull's reference: `SndPull.Play(PlayerRef)`); `MagicMenu`, `Castle.Calm()`, `Haunt.SetMuch()`, `Main.Voice.Switch()`.
- **Size: small.** About 30 lines; one new Message (three buttons, the middle one conditioned on a global that exists or one new global).
- **What could go wrong.** `Pull` refuses on a night, in combat, while walking, and for the bedchamber while bricked up: keep every one of those checks by calling the same function. `aiFrom` is unknown when not at a pull: pass -1. Three menus deep is the limit of comfort in VR; keep "Go somewhere" as the first button. `Main.Wish` already returns when `Occupied()`, so no moment or supper can be interrupted.
- **Test.** Simulator: wish indoors with and without `CanGoBack`; each of nine places; on a night; with room 1 shut; check the three settings change what `Bug()` changes.

## 3. Drills that count (build first)

- **What the player does.** Asks Steinvor for a drill as now. At the end, the score is kept: the best of all time is shown by one of the existing score pegs, and she says when it is beaten. Eight or more of ten gives her existing "edge" spell (`Edge`, the one she already gives as a gift) once per Dawn.
- **Tenth time.** The round is different every time (`TM_Guard.Call` picks by what is in his hand: dummies, targets, shield), it takes about a minute, it is the mod's only activity done wholly with his arms, and "beat nine" is a reason to do it before each trip. Today the score is spoken once and forgotten (`Good` is reset in `Drill()`, nothing stores it).
- **Already there.** `TM_Guard.Finish()` (score bands exist), `TM_Guard.Edge` (spell record exists), `TM_Arms.Pegs`/`SetPeg`, her lines of kind 14.
- **Size: small.** About 25 lines: `Best`, `EdgeDawn` (two hidden properties), a branch in `Finish()`. No record; one or two new text lines if she is to remark on a record (they must pass her voice rules: no question, ten words at most, and the voice plan needs them added).
- **What could go wrong.** Not endless: one cast per `H.Dawns`, a timed spell that exists, no skill. `OnHit` on the dummies is on the headset list already; if it is unreliable there, this idea is worth nothing until that works. A power attack that hits two dummies counts one right and one wrong: unchanged. A peg borrowed for "best" must not break `Hits % 11`; safer to show best as a notification ("9 of ten. Best: 9.") and leave the pegs alone.
- **Test.** Simulator: run a drill with scripted hits to 7, 8 and 10; check one cast per Dawn; save and load mid-drill (existing case) with the new properties.

## 4. "Top me up" at the door

- **What the player does.** Once: stands dressed for the road, presses the basket, chooses "This is what I carry". The house remembers the counts of what he has of arrows, potions, poisons, food, lockpicks, soul gems, scrolls (never weapons, armour or anything worn). On later visits: "Top me up" moves from his own chests to him exactly what is missing, and one line says what the house is out of.
- **Tenth time.** It is the whole reason to pass the door on the way out, every time.
- **Already there.** `TM_Sort.Kind()` (which chest a thing belongs in), the chest list the sorter and `TM_Folk.Fetch()` walk, `TM_Sort.PutBack()` as the pattern for moving by `RemoveItem(f, n, True, destination)`. The basket press is kind 7 (`Sorter.Watch()`); give it a three-button box first, as the bench chests have.
- **Size: medium.** About 80 lines, one Message, two saved arrays (`Form[]` and `int[]`, 64 entries is plenty).
- **What could go wrong.** This touches stored things. Rules: only ever `chest.RemoveItem(form, n, True, PlayerRef)`, which the engine does as one move; never more than the chest's count; never from the armoury (its holders are not chests); a form from a removed mod is `None` in the array and is skipped. Lockpicks and gold-like items are of the "everything else" kind: an explicit allow-list by form type is safer than by chest. Sixty-four `GetItemCount` calls across ten chests may take a second or two: do it in batches like the sorter.
- **Test.** Simulator: conservation to the last arrow (the sorter's own check, reused); a chest short of something; a `None` entry; a bell rung during the batch; save and load between batches.

## 5. Ring for supper

- **What the player does.** Sits in the head chair at the long table. If no meal is out and he has not had one today, a hand bell on the table (or the chair's own press, kind 30) asks: "Ring for supper?" The kitchen sets the table, those who are home come to their seats, he helps himself to his plate, and whoever sits nearest says the line about tomorrow night that today only one resident's gift gives (`TM_HouseNights.Gossip()`).
- **Tenth time.** The plate is the existing food item, the company changes with who is home and what happened, the line about tomorrow is useful before every raid. Once a game day.
- **Already there.** `TM_Home.PressOther` kind 30; `TM_Folk.ToTable()`, `NextAtTable()`, the 26 exchanges; `TM_Kitchen.SetTable()`, `HelpHimself()`, `Had[]`; the one-off supper (`Supper` 1 to 3) shows the seating works.
- **Size: medium.** About 50 lines, one Message. No new people, the servants never sit (rule kept).
- **What could go wrong.** It must not collide with the one-off story supper: only when `Supper != 1 && Supper != 2`. `ToTable` places people only when the seats can't be seen (`Folk.Open(SeenSeats)`), so if he is already seated and looking they must walk: slow, possibly stuck, and it is headset test 3 again. Safer variant: the meal and the line only, and whoever is already in the hall answers. Not on a night, not during a moment (`Folk.AnyMoment()`).
- **Test.** Simulator: ring at each hour; twice in a day; with one, four and eight home; during the story supper; with a follower in a chair.

## 6. Choose who you face tonight

- **What the player does.** After the story (`Main.Stage >= 90`), when `TM_HouseNights.Next == -1` (nobody new is due), the chain asks before it rings: "Whoever comes", or one of the crews he has beaten at least once. The night itself is untouched.
- **Tenth time.** He can practise the crew he finds hardest, try a different set of helps against the same people, or pick a short one when he has twenty minutes. It is the only idea that adds to the part of the mod that is a game.
- **Already there.** `TM_Main.PullChain()` → `WaveFor()` → `Extras.PickNight()`; `TM_HouseNights.Take()`/`CameBits`; `Night.Begin(wave)`.
- **Size: small to medium.** About 35 lines, one Message with conditions on a few globals (or two Messages in steps, as the bell pulls do).
- **What could go wrong.** The four story nights and their order must stay out of reach: offer only after stage 90 and only waves the old list could have picked anyway. Keys from the kettle count "ordinary nights kept" (`TM_Home.NightOver`, `aiWave >= 5`): choosing the easiest crew six times opens the rooms faster. Either accept that, or give no key on a chosen night. Rewards per raid must be the same as now, so nothing can be farmed that can't be farmed already by pulling the chain. A menu before the bell on Night-with-a-visitor stages must not appear (stage 60 path).
- **Test.** Simulator: every offered wave starts and ends; `checks` night statistics unchanged for each wave (same seeds); the menu absent before stage 90 and when `Next >= 0`.

## 7. Kit on the stands overnight

- **What the player does.** Hangs or lays what he used on the armoury's stands and racks (hands or press, as now). At the next Dawn, if Gudrun is home, one piece that hangs there is tempered one small step, never past the first grade ("Fine"); if Eira is home, the same for one piece of cloth or light armour. A line in the morning says which.
- **Tenth time.** A small steady return for doing the thing the armoury is for. It stops by itself once everything is Fine, so it is not endless, and it never competes with real smithing.
- **Already there.** `TM_Folk.MendCuff()` does exactly this for what he wears (and caps it); `TM_Arms.Things[]` holds the references on the holders; `TM_Annex.Dawn()` is called for the armoury.
- **Size: small.** About 35 lines in `TM_Arms.Dawn` plus a helper; no record.
- **What could go wrong.** It must only *read* the holder list and set health on a reference that is there; it moves nothing, so it cannot lose anything, but it is in the script where loss would hurt most, and the fresh review of that script should be finished first. `ObjectReference.SetItemHealthPercent` is SKSE: confirm SKSEVR has it for placed references (my memory says yes; unchecked). Whether the tempering survives taking the piece down with HIGGS can only be seen in the game. If the two smiths' gifts (`HoneSpell`, `MendCuff`) feel doubled, drop the gift form.
- **Test.** Simulator for the logic (cap, one per Dawn, nobody home); headset for whether the health sticks.

## 8. One table for tonight

- **What the player does.** Presses the map table in the hall. It shows what is set for tonight ("ribbon: Brunn. Thumb: candle 4. Lid: on. Latch: down. Post: none.") and offers to set each remaining help of whoever is home, through the menus that exist.
- **Tenth time.** Eight helps live on eight objects in eight rooms on two floors. That is charming the first three nights and a walk afterwards; a player who stops bothering loses the best part of the raids.
- **Already there.** State: `TM_HouseNights.RibbonOn, BellAsked, Thumb, Mark, LatchUp, Post`, `TM_Home.RedLeft, LidOffWell`. Actions: `TM_Home.PressHelp`, `ChooseThumb()`, `Mark()`, `LeaveRed()`, `LiftLid()`, `TM_Lady.OnLatch()`, `TM_Guard.Board()`.
- **Size: medium.** About 60 lines, two Messages, one invisible press on the map table (no draw call).
- **What could go wrong.** `LeaveRed` and `LiftLid` take the pressed object for sound and for what is shown: they need the real sill and lid passed in, not `None`. The red thing costs him a bottle: the same check must run. Each resident's "Tonight" line announces what her help does; from the table that line is skipped, so only offer a help she has explained once (`Tells > 0` or a new bit). It takes away a reason to visit the rooms: keep the objects working as they are.
- **Test.** Simulator: set each from the table and from its object, compare state; nobody home; mid-night (refused); `Over()` clears all.

## 9. Send things to market

- **What the player does.** At the "everything else" chest (or a marked one in the servants' hall) chooses "Send this to market". A box says how many things and what they will fetch, and asks once. Next Dawn the chest holds gold instead. Aslaug or Tove went; if neither is here yet, the choice is not offered.
- **Tenth time.** Every dungeon ends with junk. This removes a town trip.
- **Already there.** The bench-chest menu (`TM_Sort.Bench`), `TM_Household.Here[]` and the servants' errands, `TM_Home.Dawn` → `Tell(4)`.
- **Size: medium.** About 60 lines, one or two Messages. Price: a third of base value, at most 750 gold a Dawn; what is over the limit stays in the chest.
- **What could go wrong.** It is the one idea that destroys items on purpose, in a mod whose promise is that nothing kept is lost. So: only from one chest that is named for it, an explicit yes with the count, never keys, never this mod's own things, never anything with a quest flag the script can see; and the readme's promise needs a clause. Not endless gold: it is his own loot at a worse rate than any merchant, and it trains no Speech. Enchanted and tempered pieces sell at base value: say so in the box. The treasury heaps grow from it, which is a pleasant side effect and no risk.
- **Test.** Simulator: value in equals gold out by the rule; the cap; refusal; nobody to send; save and load between sending and Dawn.

## 10. Your candles decide the evening

- **What the player does.** Lights the house candles of one corner of the hall by hand (pinch or press, as now). In the evening, residents who would come to the hall choose a spot in a lit corner over a dark one; with the fireside lit they gather there, with the music corner lit, there.
- **Tenth time.** A different evening each time, chosen with his fingers, and the pinch-to-light candles, which are "a toy with no rules attached" today (`TM_Home.TouchCandle`), get a use.
- **Already there.** `TM_Home.HouseLit` (which are burning), `TM_Folk.Wander()`/`Shift()` and `TM_Resident.Be(place)`, the residents' hall corners.
- **Size: medium to large.** Each resident has one hall spot today (`Place == 2`); this needs two or three alternative markers each and their "seen from" bits, so 15 to 20 placed markers and about 50 lines. No draw calls.
- **What could go wrong.** More spots means more paths nobody has watched in the game; `checks/walk.py` and the doorway and seat tests must cover each. It must not fight the haunting's own candles (`TM_Haunt.Burning`), which light themselves: only count `HouseLit`. Last on the list because it is the most work for the least certain gain.
- **Test.** Simulator: light each corner, run an evening, check where each resident is told to go; nobody blocks a seat or doorway; emptiness check unchanged.
