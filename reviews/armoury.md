# Armoury: can something he stores be lost?

Yes. Read at commit db4fa74 (`TM_Arms.psc` in the build worktree is identical). Line numbers without a file name are `src/papyrus/TM_Arms.psc`.

The bookkeeping holds up: no order of save, load, lag, leaving or a second press loses anything. What breaks it is **three things the pretend game assumes about the real one**, all in `checks/try_arms.py`:
- line 18 `picked`: a script that activates a heap gets the whole heap;
- line 26 `drop`: `DropObject` always gives back a usable thing;
- line 21 `additem`: a thing can be put into a pack with a count above one.

I ran the real script against the other behaviour, twice, a few seconds each (`reviews/arm_probe/p.py`, `q.py`). Results are quoted below. The proposed fix is one patch, `reviews/arm_probe/TM_Arms.patch`, repeated at the end. It applies cleanly and compiles with Caprica. **Not applied.**

How sure: "certain" = the code does it. "Likely" = the code does it if the engine does what others report. "Game" = only the game can show.

Sources for the engine's behaviour. The wiki and mod pages were **read only as search summaries** (the sites themselves are blocked from here), the rest is source code on this machine:
- ck.uesp.net/wiki/ObjectReference_Broken_Pointer_Bug, ck.uesp.net/wiki/DropObject_-_ObjectReference, ck.uesp.net/wiki/AddItem_-_ObjectReference (findings 2, 3, 4)
- nexusmods.com/skyrimspecialedition/mods/132790 (Pious Hands), en.uesp.net/wiki/Skyrim:Followers (finding 1)
- scratchpad/ref/higgs, scratchpad/ref/skse64 (findings 1, 4, 5, 7, 9)

---

## Critical

### 1. A heap laid by hand loses all but one piece
Lines 861-879, and 831-835, 851-855. **Likely.**

1. He drops 40 arrows (or gems, ingots, potions) as one bundle, picks it up with his hand and lays it on the arrow rack or in a case.
2. `Lay` can't count the bundle, so it "passes it through his pack": `akRef.Activate(PlayerRef, True)` (867), then `n = GetItemCount - had` (868).
3. A script's `Activate` has no count and takes **one**. The bundle is gone from the world, one arrow is in the pack, `n` is 1, one arrow goes on the rack. 39 are gone, and nothing says so.
4. On a **full** holder (853), or for something refused (832), the same call runs: one arrow in the pack, 39 gone, and the message says "You still have it."

Evidence: the "Pious Hands / BlockSteal fixed" mod exists because of exactly this ("picking up stacked items results in only one item appearing in your inventory instead of the entire stack"). HIGGS itself reads the stack count first and passes it along when it picks something up (its `hand.cpp`, 3092-3093, 3111-3126). UESP reports the same for followers: a stack of 6 or more gives one, "the rest are lost".
Simulator with that one rule changed: 40 arrows laid by hand -> 1 on the rack, 1 taken back. Full rack -> 1 in the pack, 0 in the room.

How likely in months: the menu route is safe and is the usual one, so perhaps a few times. Each time it is permanent and silent.

**Fix** (patch, `Lay`, `LetGo`, `Back`, `Empty`): never activate a heap. Leave it exactly where he laid it, held still and written down with number 0 ("nobody counted it"). Only his own hand or pointer takes it down, which gives the whole heap. "Take everything back" leaves it and says so. Better still, if wanted: powerofthree's Papyrus Extender has `GetRefCount` (there is a VR build), so the heap could be counted when that is installed.

### 2. Artifacts and scripted things: the real one ends up on the floor, a plain copy takes its place
Lines 458-469 (`Hang`), 582-592 (`FromTray`), 658-660 (`Gone`), 708-719 (`Again`), 636-653 (`Back`). **Likely** for some things, **game** for which.

`DropObject` is documented to drop a permanently persistent thing (what quests hand out or lay somewhere) but **not** to give back a usable reference. The Creation Kit wiki's "ObjectReference Broken Pointer Bug" page says the same of things with a script of their own once something holds a persistent reference to them. According to modders' forum posts, the Unofficial Patch carries a workaround for weapon racks for this reason. Famous blades and scripted mod gear are what an armoury is for. Two shapes:

**a) A dead reference comes back** (not None, but every native call on it answers nothing):
1. He presses the sword rack with a tempered, enchanted artifact in his hand. It falls at his feet. `Place` (521) has no effect on it.
2. `Gone(it)` is true, because its cell reads as None. 20 to 40 seconds later `Again` makes a **new, bare** one and hangs it up. Only the log says so.
3. He sees his sword on the rack. It has no tempering, no enchantment of his, no name, no charge. The real one lies on the floor. From the pack menu it falls by the armoury chest (the tray is at -1464, 1586), metres from where he stands.
4. If he presses "Take everything back" before that, 644 gives him a bare copy and says "All of it is back in your pack."

Simulator: 20 s after hanging, two exist, one shown.

**b) None comes back although the thing was dropped:**
- `Hang`, 459-462: `Even` adds a bare copy to his pack and says "It stays in your pack". The real one is on the floor.
- `FromTray`, 589-592: the tray is empty by then, `Hand` moves nothing, and he reads "The rest is back in your pack." It is **not in his pack, not on the stand and not in the tray**. It lies by the chest.

How likely: in months, almost certain to touch several of his best things if the VR engine behaves as documented.

**Fix** (patch, `Seek`): half a second after a drop, if the reference is unusable, find the thing with `Game.FindClosestReferenceOfTypeFromRef` near him or the tray and write that down. If None comes back but the count went down, treat it as dropped. Known gap: if an identical, already hung piece is nearer than the dropped one, `Seek` gives up and finding 3's fix catches it.
`TM_Display.Put` (`TM_Display.psc:204-230`) trusts `DropObject` in the same way: the thing just falls off the board. No copy there.

### 3. `Again` has no limit: one more copy every 40 seconds
Lines 670-678, 708-719. The loop is **certain**; what sets it off is **game**.

If a place reads as `Gone` every time, `Again` makes another real object every second round (120 places, 12 a tick, about 2 s a tick), for as long as he is anywhere in the castle. Causes: finding 2 when the copy's reference is dead too; a conjured or scripted thing from another mod that deletes itself when dropped; a follower or looting mod that keeps taking it.
Simulator with a dead copy: 1, 2, 3, 4, 5 lying about after 40, 80, 120, 160, 200 s. That is 90 an hour in a cell that never resets, all in the save.

**Fix** (patch, `Again`): look for the real one first. Otherwise put one like it in the armoury chest, **once**, clear the place, and name it: "X is not where you put it. One like it, but plain, is in the armory chest."

### 4. `Return_` destroys the original if the pack will not take it
Lines 491-499. The code is **certain**; how often `AddItem` fails is **game**.

If `AddItem(akIt, ...)` puts nothing in, he gets a bare copy, and the original with its enchantment and tempering is disabled and **deleted** (497-498). This is the only place where the mod itself destroys something of his.
It is also called with `want` above one for every heap (491). The game's own script comment says "you cannot add more then one copy of a reference to a container (a warning will be printed if you try)", and the wiki says the count must be one. The number then comes out right only because the rest is made up from bare copies: filled soul gems would come back empty.

**Fix** (patch, `Return_`): count 1 always. Never delete. If it won't go in, move the real one to his feet and say so.

---

## Serious

### 5. HIGGS can't take most of it off again
Lines 522, 697, 783-800. **Certain** in the HIGGS source we hold; which version MGO ships is **game**.

Things are held still as keyframed (motion type 4). HIGGS (`src/utils.cpp:126-138`, `IsObjectSelectable`) lets a hand select a keyframed thing **only if it is a weapon**. Armour, shields, helmets, arrows, books, gems and potions can't be gripped, pulled or straightened once they are up: the whole shield rack, most of every stand, the cases, the cabinet, the arrow rack. `OnObjectGrabbed` never fires for them. The hall boards have the same problem.
Nothing is lost: pointing and pressing the thing itself should still take it, unless the case's own "Lay" prompt covers it, and "Take everything back" works.
**Fix:** nothing in Papyrus holds a thing still and keeps it grippable. Say so on the headset list: "Weapons lift off by hand; everything else, point and press." Test one single thing out of the middle of a full case first. If the case always answers instead, "Take everything back" is the only way out, and a fourth button "Take one thing" is needed.

### 6. The wrong one of two goes up
Lines 457-458. **Game** (the choice is the engine's).

He carries his enchanted, renamed sword and a plain one of the same kind picked up to sell. He presses the rack with the good one drawn. `UnequipItem` makes them equal, and `DropObject(form, 1)` takes whichever the engine likes. The plain one may go up, and he then sells or hands on the good one believing it is on the rack. Same for armour on a stand. Common in months, since loot repeats.
Taking down is safe: each place holds its own thing.
**Fix** (not in the patch): if `PlayerRef.GetItemCount(akWhat) > 1`, don't guess. In `HangHere` open `FromPack(aiHolder)` with "You carry two of those. Pick the one." In `Stand` skip that piece and say so. The game's own window moves exactly the row he picks.

### 7. Heaps the game can't tell apart or count
`FromTray`, 572-582.
- **Soul gems** (**game**): three of one size, two full and one empty, are one form to a script. They go up as one heap and may come back all alike. Patch: one gem to a place.
- **More than 32,767 of one thing** (**likely**; realistically gold in a case): SKSE's own header marks the world stack count "should be 16" bits. "Take everything back" makes it up from `Many`. Picking the heap up himself does not, and everything above the limit is gone. Patch: at most 30,000 to a place; the rest takes the next place or goes back to him.
- **Stolen and honest in one heap** (**game**): may come back as all one or the other. No fix worth it.

### 8. A press on a stand often does nothing, without a word
Lines 140-142, 184-186. **Certain** in the code, how often is **game**.

`Tick` holds the lock (`BusyTill`) for its whole round, and `Press` returns silently while it is held. A full look at one thing is 11 native calls, twelve places a tick, each call at least a frame by the wiki's threading notes. That is roughly 1.5 to 3 s of lock out of every 4 to 5 s in a full room, about a fifth of the time with 30 things up. He presses, nothing happens, he thinks the stand is broken.
For the same reason `Took` (761) ignores a pickup it hears about during a tick, one way to a double.
**Fix** (patch, `Tick`, `Mind`): only `Again` takes the lock.

### 9. A book laid in a case by hand opens in his face, and later there are two
Lines 863-873, 739-742. **Certain** given that activating a book opens it (HIGGS works around exactly that: `hand.cpp:3115-3123`, "otherwise we get the book prompt").

`Lay` activates the book, it opens, the count is unchanged, so it is noted as 1, and `Passing` stays set. The next time that book comes into his pack, `Took` swallows the news (739). The place still counts as taken, and `Again` puts a second copy there.
Simulator: one in the pack, one in the case again. **Fix** (patch): a book is one thing, like a blade; no activation.

---

## Minor

- **10. This house's own things can be put away** (`Refused`, 442-444; **certain**). It refuses the candle but not the rest of `TM_Ours`. A key laid in a case makes another one wait in the kettle (`TM_Home.psc:396`), so he can open every room early. Trap parts double when `Stock` runs. Fix: add `|| H.Sorter.Ours.HasForm(akWhat)`.
- **11. Two hands, one place** (`Put` 505, `Lay` 881; **certain**, very rare). `Lay` takes no lock. If he lays something by hand in the second in which the menu hangs something in the same free place, the later one overwrites the earlier. The earlier stays in the room, but nobody holds it up after a load. Fix: at the top of `Put`, if `Base[i]` is set, take `NextFree`, and if there is none, `Return_`.
- **12. Taken, then gone from the castle within a second** (736; **likely**, rare). The news arrives when he is already outside and is thrown away, so a copy appears at his next visit. A double, not a loss. Fix: drop `!Main.InBarrow()` from `Took` only if `akRef` was found in `Things`.
- **13. Take-back can clear a second missing twin** (`Took` 752-766; needs two identical things both missing at once; very rare). The patch makes that state shorter.
- **14. Nothing under the tray's first entry is seen if that entry reads None** (555-557, an item whose plugin went away). The rest stays in the tray, unseen. Fix: step to the next index instead of stopping.
- **15. Safe but looks gone, with no hint:** things in the tray from the bell until the raid is over (549); an empty peg for 20 to 40 s before anything is said (674); "Something in the armory would not stay up" doesn't say what (729). The patch names things. For the tray: one line at the bell, "What you were putting up is in safe hands until morning."
- **16. Outside this room, but it costs him a helmet** (`TM_Main.psc:852-870`, `FindHat` 879-899; **certain**). "Give him the hat" takes the one on his head or the **first helmet in his pack**, without naming it, into a chest at height -200 that nobody can reach. That can be his best enchanted helmet. Fix: say its name before the menu, and skip anything worn or favourited, as `TM_Sort.PutBack` does.

---

## Tried, and what stops it

**Stopped right after each outside call (save, load, quit, lag there):**
- `Hang` after `UnequipItem`: still in the pack. After `DropObject`: at his feet, and the script goes on from the save with the reference in hand. `Put` writes `Things/Base/Many` with no outside call in between, so there is no half-written place.
- `FromTray` after `DropObject`: in the room, same as above. Before it: in the tray, which doesn't respawn and is emptied by `Tick`, `Enter`, `Bell` and `Check`.
- `Return_` after `AddItem`: it is his; `Clear` follows, or `Took` clears it first. No double.
- `Again` after `Tray.AddItem`: in the tray, so next emptied onto a holder or to him.
- `Clean` / `Hand`: one engine call from tray to pack, then a recount.
- Leaving the cell mid-tick: `Gone` compares two persistent references; one wrong look only sets `Missed`, and the next good look clears it.
- `GetCurrentRealTime` starting at 0 again after a load: line 204 lets the lock go if it is more than 12 s ahead.

**Things:**
- Tempered, enchanted, poisoned, charged, renamed: kept while the reference is good, because the thing itself hangs there. Lost only through 2, 3 and 4.
- Two alike with different enchantments, coming down: right one each time. Going up: 6.
- Worn, held, favourited: unequipped and dropped; the favourite mark goes, the thing doesn't.
- Quest things: refused by the alias count (464, 583, 830), if the reference is good.
- Bound blades of the game: refused. From other mods: not in the list, so one can be hung up. No loss, but see 3.
- Unplayable, leveled: refused; leveled lists are never in a pack.
- One-piece armour that fills several slots: goes once, the later slots are empty by then.
- Stolen: stays stolen. Carrying too much: `AddItem` ignores weight.
- A dragon claw, a gem, a key: single things from the menu, safe.
- An item whose plugin is removed: gone with the plugin. The place frees itself (664-667). Nothing can stop that.

**The room and the house:**
- Records (built `spec.json`): chest and tray have no respawn flag, zone `NeverResets`, cell owned by the player's faction, both persistent, hung on `TM_X_house_`, which stays on in a raid.
- Four stages and repairs: `TM_Castle.Put` only throws named switches. `Tidy` touches only its own list of plates, and only below height 24; this floor is at 672. No script searches the room for loose things. There is no function called `Fuss` in the scripts.
- A raid with the tray open: `Bell` waits for the window to close, then empties it; otherwise it waits in the tray.
- Raiders and servants: nothing in their scripts takes from containers or shelves. Raiders' own pockets go to the wages box.
- Hall boards and armoury both hear every hand: their heights don't overlap (62-176 against 672 and up).
- Second press in the window or menu: the lock. Another holder pressed before the tray is emptied: everything goes back to him first, silently.
- Both hands on one thing: HIGGS keeps the drop event back until the second hand lets go.
- A follower or resident takes something off a peg (weapons in a fight, food, books): possible, rare, nothing here is marked as owned. A copy appears, the original is in her pack. If it is a **resident or servant**, `Sweep` later deletes a weapon or armour for good (`TM_Resident.psc:311`, `TM_Servant.psc:167`). They don't fight up here, so I rate it very unlikely.
- Looting and sorting mods: the location carries a player-home keyword, which such mods usually respect. Game.
- Removing the mod: the page in the mod says to take his things out first. An update: record numbers are pinned in `data/formids.json`.

---

## What to teach the tests
1. `picked` through a script's `Activate`: one piece, the rest gone.
2. `drop`: for things marked "scripted" or "from a quest", return a dead reference, and separately None, while the thing lies there.
3. `additem` with a reference: warn on a count above one.
4. A book opens when activated.
5. HIGGS grabs a held-still thing only if it is a weapon.

With the patch, `refused` and `lost` in `try_arms.py` need new expectations in three spots: heaps laid by hand stay for his own hand; what vanished is in the chest, not back on the peg; the "stubborn boot" is at his feet instead of being swapped for a copy. Everything else in both still passes (tried on a scratch copy).

## First things to try in the game
1. Hang an artifact from a quest, and a weapon from another mod that has a script. Look at the floor by your feet and by the armoury chest. Take it back and check temper and name.
2. Drop 20 arrows as one bundle, lay it on the arrow rack by hand, pick it up again, count.
3. Take one single thing out of a full case.

## The patch (findings 1, 2, 3, 4, 7, 8, 9)
```diff
--- a/src/papyrus/TM_Arms.psc
+++ b/src/papyrus/TM_Arms.psc
@@ -137,9 +137,6 @@
 	If Tray.GetNumItems() > 0
 		Unload()
 	EndIf
-	If !Take()
-		Return
-	EndIf
 	int n = 0
 	While n < 12
 		If Look >= 120
@@ -154,7 +151,6 @@
 		Look += 1
 		n += 1
 	EndWhile
-	BusyTill = 0.0
 EndFunction
 
 int Function Check()
@@ -456,12 +452,12 @@
 	EndIf
 	PlayerRef.UnequipItem(akWhat, False, True)
 	ObjectReference it = PlayerRef.DropObject(akWhat, aiMany)
-	If !it
+	If !it && PlayerRef.GetItemCount(akWhat) >= had
 		Even(akWhat, had)
 		SayNo()
 		Return False
 	EndIf
-	If it.GetNumReferenceAliases() > 0
+	If it && it.GetNumReferenceAliases() > 0
 		Return_(it, akWhat, had)
 		SayNo()
 		Return False
@@ -484,19 +480,16 @@
 
 ; Into his pack, the thing itself. If that comes up short the rest is made up.
 Function Return_(ObjectReference akIt, Form akWhat, int aiWant)
-	int want = aiWant - PlayerRef.GetItemCount(akWhat)
-	If want < 1
-		want = 1
-	EndIf
-	PlayerRef.AddItem(akIt, want, True)
+	; the thing itself always goes as one, whatever lies in the heap: the game takes nothing else
+	PlayerRef.AddItem(akIt, 1, True)
 	int short = aiWant - PlayerRef.GetItemCount(akWhat)
-	If short > 0
+	If short > 0 && !Gone(akIt)
+		; it would not go in. Never thrown away: he gets the real one, not a copy
+		akIt.SetMotionType(1)
+		akIt.MoveTo(PlayerRef, 0.0, 0.0, 30.0)
+		Debug.Notification(akWhat.GetName() + " would not go into your pack. It is at your feet.")
+	ElseIf short > 0
 		PlayerRef.AddItem(akWhat, short, True)
-		If short >= want && !Gone(akIt)
-			; not one of them went in, so the thing itself is still out here
-			akIt.DisableNoWait()
-			akIt.Delete()
-		EndIf
 	EndIf
 EndFunction
 
@@ -519,6 +512,9 @@
 EndFunction
 
 Function Place(int i)
+	If !Things[i]
+		Return
+	EndIf
 	Things[i].SetMotionType(4)
 	Things[i].SetPosition(PX[i], PY[i], PZ[i])
 	Things[i].SetAngle(AX[i], AY[i], AZ[i])
@@ -535,6 +531,22 @@
 	RegisterForSingleUpdate(0.5)
 EndFunction
 
+; A thing with a script of its own, or one a quest once laid somewhere, comes out of DropObject as nothing anybody can use.
+; It lies there all the same, at his feet or under the tray: look for it.
+Function Seek(int i)
+	Things[i] = None
+	ObjectReference it = Game.FindClosestReferenceOfTypeFromRef(Base[i], PlayerRef, 300.0)
+	If !it || Things.Find(it) >= 0
+		it = Game.FindClosestReferenceOfTypeFromRef(Base[i], Tray, 200.0)
+	EndIf
+	If it && Things.Find(it) < 0 && !Gone(it)
+		Things[i] = it
+		Missed[i] = False
+		Place(i)
+		Soon(i)
+	EndIf
+EndFunction
+
 Function Clear(int i)
 	Things[i] = None
 	Base[i] = None
@@ -573,14 +585,21 @@
 	If akWhat as Weapon || akWhat as Armor
 		; blades and helmets one to a peg, everything else by the heap
 		n = 1
+	ElseIf akWhat as SoulGem
+		; full ones and empty ones have the same name to a script
+		n = 1
+	ElseIf n > 30000
+		; the game counts a heap in the world with sixteen bits
+		n = 30000
 	EndIf
 	int p = -1
 	If TrayFor >= 0 && !Refused(akWhat)
 		p = PlaceFor(TrayFor, akWhat)
 	EndIf
 	If p >= 0
+		int before = Tray.GetItemCount(akWhat)
 		ObjectReference it = Tray.DropObject(akWhat, n)
-		If it && it.GetNumReferenceAliases() == 0
+		If (it && it.GetNumReferenceAliases() == 0) || (!it && Tray.GetItemCount(akWhat) < before)
 			Put(it, akWhat, n, p)
 			Return 0
 		ElseIf it
@@ -614,17 +633,24 @@
 ; Everything from one holder, to the last arrow.
 Function Empty(int aiHolder)
 	int n = 0
+	int left = 0
 	int end = First[aiHolder + 1]
 	int i = First[aiHolder]
 	While i < end
 		If Base[i]
 			Back(i)
-			n += 1
+			If Base[i]
+				left += 1
+			Else
+				n += 1
+			EndIf
 			Hold()
 		EndIf
 		i += 1
 	EndWhile
-	If n == 0
+	If left > 0
+		Debug.Notification("What you laid here in heaps stays. Pick those up yourself, so that none of it is left behind.")
+	ElseIf n == 0
 		Debug.Notification("There is nothing of yours here.")
 	Else
 		SndPeg.Play(Holders[aiHolder])
@@ -637,11 +663,23 @@
 	ObjectReference it = Things[i]
 	Form f = Base[i]
 	int n = Many[i]
+	If Gone(it)
+		Seek(i)
+		it = Things[i]
+	EndIf
+	If n < 1
+		If !Gone(it)
+			; a heap he laid here himself: see Lay
+			Return
+		EndIf
+		n = 1
+	EndIf
 	int had = PlayerRef.GetItemCount(f)
 	If Gone(it)
 		If !Told(f)
 			; it is not where it was, and he hasn't got it: he gets one like it
 			PlayerRef.AddItem(f, n, True)
+			Debug.Notification(f.GetName() + " was not where you put it. This one is like it, but plain.")
 			Debug.Trace("[TALLOW] armory: place " + i + " was empty, gave back " + f)
 		EndIf
 	Else
@@ -672,7 +710,10 @@
 		If Told(Base[i])
 			Clear(i)
 		ElseIf abAgain && Missed[i]
-			Again(i)
+			If Take()
+				Again(i)
+				BusyTill = 0.0
+			EndIf
 		Else
 			Missed[i] = True
 		EndIf
@@ -708,25 +749,18 @@
 Function Again(int i)
 	Form f = Base[i]
 	int n = Many[i]
-	Debug.Trace("[TALLOW] armory: place " + i + " lost its " + f + ", " + n + " made again")
-	Tray.AddItem(f, n, True)
-	ObjectReference it = Tray.DropObject(f, n)
-	If it
-		Things[i] = it
-		Missed[i] = False
-		Place(i)
-		Soon(i)
+	Seek(i)
+	If !Gone(Things[i])
 		Return
 	EndIf
-	int left = Tray.GetItemCount(f)
-	If left > 0
-		Tray.RemoveItem(f, left, True, Safe)
-	EndIf
-	If left < n
-		Safe.AddItem(f, n - left, True)
+	If n < 1
+		n = 1
 	EndIf
+	Debug.Trace("[TALLOW] armory: place " + i + " lost its " + f + ", " + n + " put in the chest")
+	; once, and in the chest. Never into the room again: if something keeps taking it, or can't be recognised, there would be one more every minute
+	Safe.AddItem(f, n, True)
 	Clear(i)
-	Debug.Notification("Something in the armory would not stay up. It is in the chest there.")
+	Debug.Notification(f.GetName() + " is not where you put it. One like it, but plain, is in the armory chest.")
 EndFunction
 
 ; ================================================================ what he picks up
@@ -828,9 +862,9 @@
 	EndIf
 	Form f = akRef.GetBaseObject()
 	If Refused(f) || akRef.GetNumReferenceAliases() > 0
-		akRef.SetMotionType(1)
-		akRef.Activate(PlayerRef, True)
-		SayNo()
+		If LetGo(akRef, f)
+			SayNo()
+		EndIf
 		Return
 	EndIf
 	int i = Things.Find(akRef)
@@ -849,9 +883,9 @@
 		EndIf
 	EndIf
 	If i < 0
-		akRef.SetMotionType(1)
-		akRef.Activate(PlayerRef, True)
-		SayFull(on)
+		If LetGo(akRef, f)
+			SayFull(on)
+		EndIf
 		Return
 	EndIf
 	float ax_ = akRef.GetAngleX()
@@ -859,24 +893,11 @@
 	float az_ = akRef.GetAngleZ()
 	ObjectReference it = akRef
 	If n == 0
-		n = 1
-		If !(f as Weapon) && !(f as Armor)
-			; a heap doesn't say how many are in it, except on its way into a pack. So it goes in there and straight out again
-			int had = PlayerRef.GetItemCount(f)
-			Passing = f
-			akRef.Activate(PlayerRef, True)
-			n = PlayerRef.GetItemCount(f) - had
-			If n > 0
-				it = PlayerRef.DropObject(f, n)
-			Else
-				n = 1
-			EndIf
-			If !it
-				Even(f, had + n)
-				SayNo()
-				Return
-			EndIf
+		If f as Weapon || f as Armor || f as Book
+			n = 1
 		EndIf
+		; a heap can't say how many are in it, and a script that picks one up gets a single piece and the rest is gone.
+		; So it stays where he laid it, its number stays nought, and only his own hand ever takes it
 	EndIf
 	Things[i] = it
 	Base[i] = f
@@ -895,6 +916,17 @@
 	Soon(i)
 EndFunction
 
+; It can't stay here. One blade or helmet goes into his pack; a heap or a book just drops, or most of the heap would be gone.
+bool Function LetGo(ObjectReference akRef, Form akWhat)
+	akRef.SetMotionType(1)
+	If akWhat as Weapon || akWhat as Armor
+		akRef.Activate(PlayerRef, True)
+		Return True
+	EndIf
+	Debug.Notification("That can't stay here. It lies where you let go of it.")
+	Return False
+EndFunction
+
 Event OnUpdate()
 	int i = 0
 	While i < 8
@@ -912,8 +944,13 @@
 	From = 120
 	Upto = -1
 	While k <= end
-		If Base[k] && !Gone(Things[k])
-			Place(k)
+		If Base[k]
+			If Gone(Things[k])
+				Seek(k)
+			EndIf
+			If !Gone(Things[k])
+				Place(k)
+			EndIf
 		EndIf
 		k += 1
 	EndWhile
```
