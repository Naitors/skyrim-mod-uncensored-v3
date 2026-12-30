# Armory fix 56a1d61, second reading (Fable reviewer, did not write it)

Read: the whole of `src/papyrus/TM_Arms.psc`, `TM_Display.psc`, `TM_ArmsPocket.psc`, the changed lines of `TM_Sort.psc` and `TM_Main.psc`, the model in `checks/try_arms.py`, in `/home/user/skyrim-mod/.claude/worktrees/review2`. Nothing was run; every claim below is from the code. Engine behaviour is from my own memory unless I say otherwise; nothing was looked up.
Line numbers without a file name are `src/papyrus/TM_Arms.psc`.

**Verdict: keep after these fixes** (2 and 3 are one small change each; 1 is a choice for the player, not a defect of this commit). The commit closes the earlier findings and I found no order of hanging, taking back, save, load or leaving in which the mod itself destroys or doubles a thing while the game behaves as the simulator assumes. What is left is two holes around a thing being taken by someone other than the player (1, 2), one possible free-items path that depends on the engine (3), and hardening.

How sure: "certain" = the code does it. "Likely" = the code does it if the engine does what I remember. "Game" = only the game can show.

---

## Serious

### 1. What a follower or a raider picks up comes back plain, or as one piece of a heap
`Bell` 112-116, `Mind` 743-755, `Again` 783-798, `Back` 704-717. The code path is **certain**; whether anyone ever takes anything is **game**.

What already narrows it: at the bell the residents are switched off (`TM_Resident.psc:580-585`) and the house is bolted (`TM_Home.psc:381-390`), so the 13 people of the house cannot take anything during a raid. That leaves a follower the player brings in (the base game lets a person in a fight who has no weapon pick one up, and follower mods add their own picking up), a raider who gets as far as the armory, and other mods.

1. The bell goes. `Bell` only empties the tray. Every hung thing stays in the world as an ordinary item. `Tick` does not run during a raid.
2. A follower or raider picks up a hung blade, or arrows.
3. After the raid `Enter` marks the place as missed, the next `Tick` runs `Again`: a **plain** copy goes into the armory chest, the place is cleared, and the message names the thing. The real one, with tempering, enchantment, charge and name, is in that person's pack: with a follower the player can ask for it back (and then has two); with a raider's body it goes when the body does.
4. An uncounted heap laid by hand (number 0, no Papyrus Extender) is replaced by **one** piece (790-795, 709).

So it is told, not silent, and with a follower it can be put right by hand. It is still the one way left in which "never lost, including during raids" can fail.
**Smallest fix, if the player's rule is to hold without exception:** in `Bell`, switch every hung thing off: loop the 120 places, `If Base[i] && Things[i]` then `Things[i].Disable()`. A thing that is switched off cannot be picked up by anyone. `Enter` already switches each one on again and puts it back (`Mind` 758-761, 767-769), and `Gone` does not count a switched-off thing as missing, so nothing else changes. Cost: 120 calls, once per raid. Price: the racks look empty during a raid and the player cannot take a hung weapon to fight with. That price is the player's to weigh; I would not make this change without asking. The lighter, unproven choice is `BlockActivation(True)` at the bell and `(False)` in `Mind`; whether that stops a person in a fight is **game**.
Outside raids the same holds for a follower at any time; there `Tick` notices within 40 seconds and says so.
The hall boards have the same hole and say nothing at all: `TM_Display.psc:182-183` simply forgets a thing that is gone.

### 2. Picking up any other thing of the same kind erases the record of a missing one, silently
`Took` 814-832, `TM_ArmsPocket.psc:6-10`. **Certain** in the code; needs finding 1, a follower, or another mod to make a thing missing first.

`Took` runs for everything that comes into the player's pack without a container as the source: things picked up from the floor, and also everything a script adds (rewards, crafting, other mods), because the game reports those the same way (the simulator agrees: `checks/try_arms.py` line 29). If the thing is not one of the hung ones, lines 816-825 still look for any place with the same kind of thing whose own thing is missing, and line 832 clears it.

1. A tempered steel sword hangs on the rack. In the raid somebody takes it (finding 1).
2. Before the next two looks, the player picks up a steel sword a dead raider dropped on the floor, anywhere in the castle.
3. The place is cleared. No copy, no message, no line in the log. The same happens through `Told` (744-745) if the pickup came up to 40 seconds before the thing went missing.

**Smallest fix:** in `Took`, when `akRef` is given and is not in `Things`, return at once: a named thing that is not ours says nothing about ours. Keep the look-alike search only for `akRef == None`. That closes the case above whenever the game names the thing, which it normally does for a thing a script still holds (memory; **game**).

### 3. "Take everything back" makes up any shortfall of a heap with new pieces: free items if a heap in the world is smaller than its number
`Return_` 497-508 (the top-up is 506-507), `FromTray` 634-637, `Lay` 937. The code is **certain**; what makes a heap smaller than its number is **game**.

`Return_` puts the heap into the pack and, if fewer arrived than `Many` says, adds the rest as new plain pieces. That is right when the number is right. The number is never measured: in `FromTray` it is what was *asked* of `DropObject`, not what left the tray. If the game drops only part of a heap in one go (a heap made of stolen and honest pieces, or with different owners, is held as separate lots), the place holds 3 and says 10, the other 7 are still in the tray and are hung at the next place by the loop in `Unload`, and taking the first place back gives 3 real and 7 new: 7 free.
**Smallest fix:** in `FromTray` after `DropObject`, set `n = before - Tray.GetItemCount(akWhat)` and use that for `Put` (and hand back if it is 0). One line, and the number is then always what really left.
The same top-up fires if the game is slow to count a thing put into the pack (line 499 read too early): then the real one arrives *and* a plain one is added, or, if the thing still reads as in the room, it is moved to the player's feet although it is already on its way (503-505). **Game.** Headset test: take one single hung thing back by button and count: exactly one, and it is the tempered one.

---

## Minor

- **4. A single rare find laid by hand counts as "a heap"** (932-941, 704-708, 686; **certain**). Without the Papyrus Extender, a single gem, claw, key or potion laid by hand gets number 0. "Take everything back" then leaves it and talks about heaps. Nothing is lost, but with HIGGS only weapons can be gripped once held still (earlier finding 5, unchanged), so the only way to get it is to point at the thing itself and press. If a case's own prompt covers the thing, it is stuck there until the game is told otherwise. **Game.** Test on the headset: lay one gem in the middle of a case by hand, take it out by pointing. Fix if it fails: a fourth button "Take one", or treat Key and SoulGem like Book in line 933 (those never lie in heaps worth the name).
- **5. `Seek` takes the nearest thing of that kind, whoever it belongs to** (568-580; **certain**). It only checks this script's own list. If a hung thing is missing and the player stands by one like it on a hall board, the board's thing is moved to the armory place and both lists hold it; on the next load `Pin` and `All` pull it back and forth once. It also takes a switched-off thing of that kind and `Mind` then switches it on. Nothing lost. Fix: in `Seek` skip `it.IsDisabled()`; optionally skip what `H.Wall` holds.
- **6. `Lay` can write over a place another hand has just filled** (918-921, then outside calls 928-937, then 942; **certain**, very rare). The earlier fix guards `Put` (513) but not `Lay`. The overwritten thing stays in the room and falls to the floor after a load. Fix: just before 942, `If Base[i] && Things[i] != akRef` take `NearestFree` again, else `LetGo`.
- **7. Things in the tray wait there if the player leaves before the next look** (592-593, 988; no `Leave`; **certain**, rare). If the window is still open when `OnUpdate` comes, nothing asks again except `Tick`, `Bell` and `Enter`. Close the window and step out within two seconds, or have the bell go while the window is open, and what was chosen sits in the unseen tray until the player is next in the house and it is quiet. Safe, but the player will believe it is gone. Fix: `Function Leave()` that calls `Clean()` (all of it back to the pack); in `OnUpdate`, if in menu mode, `RegisterForSingleUpdate(0.5)` again.
- **8. The pack listener has no filter** (`TM_ArmsPocket.psc:6`; **certain**). It is called for every thing the player ever gains, anywhere in the game, for the life of the save: "take all" from a full chest is hundreds of calls at once. Each is cheap and returns at once, so this is noise in the log at worst, not harm to the save. A filter cannot be used here without also missing unknown things, so leave it; just know it is there.
- **9. The hall boards still guess which of two alike goes up** (`TM_Display.psc:220-221`; **game**), and say nothing if `DropObject` hands back nothing (222-223): the thing lies on the floor in front of the board. Not lost. The armory asks ("Choose which"); the boards do not.
- **10. A thing held in one hand and let go with the other** (868-883, 942-953; **game**, HIGGS only): the drop of the first hand writes it down and holds it still while the second hand still has it; if the player walks away, every look pulls it back to the rack. Not lost.
- **11. The Papyrus Extender is asked for by a name that may not be the one its VR build gives** (935). If it does not match, or the function is missing in that build, the answer is nought and the heap is treated as uncounted, which is the safe way. No harm; only that the better path may never run. **Game.**

---

## Tried, and what stops it

- **Hang, then save/load/quit at any outside call:** before `DropObject` it is in the pack; after it, it is in the room and the script carries on from the save with the thing in hand. `Put` writes the three lists with no outside call in between.
- **Take back by hand:** `Took` finds the thing itself and clears the place, also when the news comes after the player has left (811-813). No copy is made.
- **Take back by button while the news of it arrives:** `Back` 722 clears only if the place still holds that thing; `Took` clearing first does no harm. The 3 seconds of deafness after "Take everything back" (246, 827) stop late news being remembered.
- **Two of the same thing:** by button the armory refuses to guess (223, 317) and opens the pack window; each place holds its own thing on the way down.
- **Quest item:** the game will not drop it; count unchanged, `Even`, "stays in your pack" (468-471). One a quest only points at: goes back as itself (473-475).
- **Scripted or quest-laid thing that drops as nothing usable:** written down without a thing, found half a second later by `Seek`; if not found, one plain copy in the chest, once, with its name. The real one lies in the room. A double, never a loss.
- **A full pack:** adding by script ignores weight. If the pack still refuses, the real thing is moved to the player's feet with a message (501-505); nothing is deleted anywhere in the file any more.
- **Tempering, enchantment, charge, name, poison, stolen mark:** carried by the thing itself, which is what hangs and what comes back. Lost only through 1 and 2.
- **Arrows in heaps through the menu:** one thing in the world with the number on it, capped at 30,000 a place (625-628), the rest to the next place or back. Subject to 3.
- **A book by hand:** one thing, never opened (933, 968-975).
- **Leaving mid-look:** one wrong look only marks; a copy needs two wrong looks in a row and `Tick` stops outside (134).
- **Without HIGGS:** the two hand functions are never called; menu routes only. With HIGGS but without its script: one log line per load, no harm.
- **The stub `PO3_SKSEFunctions.psc`:** only on the compiler's import path (`tools/compile.sh:9`); no compiled copy of it or of `HiggsVR` is in `build/`, so the real ones are not overwritten.
- **Script time with all 120 places full:** `Tick` looks at 12 places, about 9 short calls each, every second or two; `Enter` and `Check` do all 120 once. None of it waits on a frame per call. `PlaceFor` on a full holder is array reads only. No frame-rate cost found.
- **Save health:** fixed arrays made once, one single-shot timer, no loop that can run on, no growing list. `TM_Display.Fresh` changed from one thing to a list; that would matter for an old save, and there are none.
- **`TM_Sort.psc:106`:** a chest that is missing now sends the thing to the player instead of nowhere. Correct.

## Not looked at
- Whether raiders can physically reach the armory during a raid (decides how often 1 happens). Residents cannot: they are switched off at the bell.
- Placed things in the castle that `Seek` could mistake for the player's (5).
- `checks/try_arms.py` beyond its model of pick-up, add and drop; no run of it.
- The `FindHat` change in `TM_Main.psc` beyond reading the diff (it now names the hat and skips worn and favourite ones first).
