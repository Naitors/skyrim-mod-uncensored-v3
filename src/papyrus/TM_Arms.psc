Scriptname TM_Arms extends TM_Annex
{The armory and training floor. A hundred and twenty places for his own things, and one rule: nothing is ever lost.
A thing counts as put away only once the thing itself, standing in the world, has been written down here. Until then it is in
his pack, and if anything goes wrong it goes back there. What can't stand anywhere goes into the chest in the room.}

TM_Main Property Main Auto
Actor Property PlayerRef Auto
ObjectReference[] Property Holders Auto
{Six stands, five racks, three cases, the cabinet, the arrow rack.}
int[] Property First Auto
{The first place of each holder, and after the last one the number of places.}
float[] Property FaceX Auto
{Which way each holder looks.}
float[] Property FaceY Auto
float[] Property HalfWide Auto
{In front of each holder: how far to each side, how far out, and how low and high a thing belongs to it.}
float[] Property Deep Auto
float[] Property Low Auto
float[] Property High Auto
float[] Property AtX Auto
{Where a thing goes that he has not put there by hand.}
float[] Property AtY Auto
float[] Property AtZ Auto
float[] Property TurnX Auto
float[] Property TurnY Auto
float[] Property TurnZ Auto
ObjectReference Property Tray Auto
{Never seen. What he picks out of his pack passes through it.}
ObjectReference Property Safe Auto
FormList Property Bound Auto
{Blades that are gone when he opens his hand.}
Light Property WardensCandle Auto
Message Property StandMenu Auto
Message Property RackMenu Auto
Message Property ArrowMenu Auto
ObjectReference[] Property Pegs Auto
float[] Property PegX Auto
float[] Property PegY Auto
float[] Property PegZ Auto
float Property PegStep = 6.6 Auto
{How far a peg goes for one hit, southward along the board.}
int Property PegHoles = 10 Auto
TM_ArmsDummy[] Property Dummies Auto
TM_ArmsTarget[] Property Targets Auto
TM_Guard Property Guard Auto
{She counts, if he has asked her to.}
Sound Property SndPeg Auto
Sound Property SndBell Auto

int[] Property Hits Auto Hidden

; one line for each place. A place is taken if Base says what is in it
ObjectReference[] Things
Form[] Base
int[] Many
float[] PX
float[] PY
float[] PZ
float[] AX
float[] AY
float[] AZ
bool[] Missed
; what his hands have just let go of, and what they last took down
ObjectReference[] Laid
ObjectReference LastRef
int LastPlace = -1
int LastMany = 0
; picked up by him, but the thing had not left the room yet when we heard
Form[] Heard
int HeardNext = 0
int HeardAge = 0
; what our own hands have just passed through his pack
int TrayFor = -1
int Look = 0
int From = 120
int Upto = -1
float BusyTill = 0.0
float DeafTill = 0.0

; ================================================================ what the house calls

Function Setup()
	If !Things
		Things = new ObjectReference[120]
		Base = new Form[120]
		Many = new int[120]
		PX = new float[120]
		PY = new float[120]
		PZ = new float[120]
		AX = new float[120]
		AY = new float[120]
		AZ = new float[120]
		Missed = new bool[120]
		Laid = new ObjectReference[8]
		Heard = new Form[8]
		Hits = new int[3]
	EndIf
	If SKSE.GetPluginVersion("HIGGS") > 0
		HiggsVR.RegisterForDropEvent(Self)
		HiggsVR.RegisterForGrabEvent(Self)
	EndIf
EndFunction

Function Enter()
	Setup()
	Still()
	Unload()
	All()
EndFunction

; The holders stay up when the bell goes. What is on them is put away until the night is over: what is switched off can't be picked up by anybody,
; not even by a friend who has lost his own sword. The house is bolted by then, so he never sees it. Enter puts all of it back (Mind).
Function Bell()
	Setup()
	Still()
	Unload()
	If Tray.GetNumItems() > 0 && !Utility.IsInMenuMode()
		Clean()
	EndIf
	int i = 0
	While i < 120
		If Base[i] && !Gone(Things[i])
			Things[i].DisableNoWait()
		EndIf
		i += 1
	EndWhile
EndFunction

; Whatever he had picked out and not seen hung goes with him.
Function Leave()
	If Things && Tray.GetNumItems() > 0
		Clean()
		Debug.Notification("What you had picked out for the armory is back in your pack.")
	EndIf
EndFunction

Function Still()
	int i = 0
	While i < Dummies.Length
		Dummies[i].Rest()
		i += 1
	EndWhile
	i = 0
	While i < Targets.Length
		Targets[i].Rest()
		SetPeg(i)
		i += 1
	EndWhile
EndFunction

; A few places at a time, so that nobody ever notices.
Function Tick(float afDt)
	If !Things || !Main.InBarrow()
		Return
	EndIf
	If Tray.GetNumItems() > 0
		Unload()
	EndIf
	int n = 0
	While n < 12
		If Look >= 120
			Look = 0
			; nothing we heard about what he picked up is worth remembering longer than this
			HeardAge += 1
			If HeardAge > 1
				Heard = new Form[8]
			EndIf
		EndIf
		Mind(Look, True)
		Look += 1
		n += 1
	EndWhile
EndFunction

int Function Check()
	Setup()
	If !Main.InBarrow()
		Return 0
	EndIf
	Unload()
	Return All()
EndFunction

; Every place: what was moved goes back, what was switched off comes on, and what isn't there is noted for the next look.
int Function All()
	int wrong = 0
	int i = 0
	While i < 120
		If !Mind(i, False)
			wrong += 1
		EndIf
		i += 1
	EndWhile
	Return wrong
EndFunction

Function Press(int aiKind, int aiExtra, TM_HomePress akIt)
	Setup()
	If !Take()
		Return
	EndIf
	If aiKind == 0
		Stand(aiExtra)
	ElseIf aiKind == 1
		Rack(6 + aiExtra)
	ElseIf aiKind == 2
		Rack(11 + aiExtra)
	Else
		Rack(15)
	EndIf
	BusyTill = 0.0
EndFunction

; ================================================================ one thing at a time

; Two hands can't be in the same place at once. If something ever breaks off in the middle, it is free again ten seconds later.
bool Function Take()
	float now = Utility.GetCurrentRealTime()
	If BusyTill > now && BusyTill - now < 12.0
		Return False
	EndIf
	BusyTill = now + 10.0
	Return True
EndFunction

Function Hold()
	BusyTill = Utility.GetCurrentRealTime() + 10.0
EndFunction

; ================================================================ pressing

Function Stand(int aiHolder)
	int b = StandMenu.Show()
	Hold()
	If b == 0
		int n = 0
		int k = 0
		While k < 8
			Form f = Worn(k)
			If f && !Refused(f)
				int p = PlaceFor(aiHolder, f)
				If p >= 0 && PlayerRef.GetItemCount(f) > 1
					Debug.Notification("You carry more than one " + f.GetName() + ". Choose that one from your pack.")
					n += 1
				ElseIf p >= 0 && Hang(f, 1, p)
					n += 1
				EndIf
				Hold()
			EndIf
			k += 1
		EndWhile
		If n == 0
			Debug.Notification("Nothing changes places. What you have on has no room here, or you have nothing on.")
		EndIf
	ElseIf b == 1
		FromPack(aiHolder)
	ElseIf b == 2
		Sweep(aiHolder)
	EndIf
EndFunction

; All of it, and for a moment afterward the news of what has just come into his pack is no news.
Function Sweep(int aiHolder)
	Empty(aiHolder)
	DeafTill = Utility.GetCurrentRealTime() + 3.0
EndFunction

; What he has on, one piece at a time: body, head, hands, feet, shield, weapon.
Form Function Worn(int aiWhich)
	If aiWhich == 0
		Return PlayerRef.GetWornForm(4)
	ElseIf aiWhich == 1
		Return PlayerRef.GetWornForm(2)
	ElseIf aiWhich == 2
		Return PlayerRef.GetWornForm(1)
	ElseIf aiWhich == 3
		Return PlayerRef.GetWornForm(4096)
	ElseIf aiWhich == 4
		Return PlayerRef.GetWornForm(8)
	ElseIf aiWhich == 5
		Return PlayerRef.GetWornForm(128)
	ElseIf aiWhich == 6
		Return PlayerRef.GetEquippedShield()
	EndIf
	Return PlayerRef.GetEquippedWeapon(False)
EndFunction

; Racks, cases, the cabinet and the arrow rack. With something drawn there is nothing to ask.
Function Rack(int aiHolder)
	Form what = InHand(aiHolder == 10)
	If what && aiHolder < 15 && PlayerRef.IsWeaponDrawn()
		HangHere(aiHolder, what)
		Return
	EndIf
	int b
	If aiHolder == 15
		b = ArrowMenu.Show() + 1
	Else
		b = RackMenu.Show()
	EndIf
	Hold()
	If b == 0
		If what
			HangHere(aiHolder, what)
		Else
			Debug.Notification("Your hands are empty.")
		EndIf
	ElseIf b == 1
		FromPack(aiHolder)
	ElseIf b == 2
		Sweep(aiHolder)
	EndIf
EndFunction

Form Function InHand(bool abShieldFirst)
	Form f = None
	If abShieldFirst
		f = PlayerRef.GetEquippedShield()
	EndIf
	If !f
		f = PlayerRef.GetEquippedWeapon(False)
	EndIf
	If !f
		f = PlayerRef.GetEquippedWeapon(True)
	EndIf
	If !f
		f = PlayerRef.GetEquippedShield()
	EndIf
	Return f
EndFunction

Function HangHere(int aiHolder, Form akWhat)
	int p = PlaceFor(aiHolder, akWhat)
	If p < 0
		SayFull(aiHolder)
	ElseIf PlayerRef.GetItemCount(akWhat) > 1
		; one of them may be the one he had made better: only he can say which
		Debug.Notification("You carry more than one " + akWhat.GetName() + ". Choose which.")
		FromPack(aiHolder)
	Else
		Hang(akWhat, 1, p)
	EndIf
EndFunction

Function SayFull(int aiHolder)
	If aiHolder < 6
		Debug.Notification("There is no room for that on this stand. You still have it.")
	ElseIf aiHolder < 11
		Debug.Notification("Every peg here is taken. You still have it.")
	Else
		Debug.Notification("There is no room left in here. You still have it.")
	EndIf
EndFunction

; The game's own window: whatever he moves out of his pack there is put up when he closes it.
Function FromPack(int aiHolder)
	Clean()
	TrayFor = aiHolder
	Tray.Activate(PlayerRef, True)
	RegisterForSingleUpdate(0.5)
EndFunction

; ================================================================ where a thing would go

; A free place for this on that holder, or -1.
int Function PlaceFor(int aiHolder, Form akWhat)
	Armor a = akWhat as Armor
	If aiHolder < 6
		int k = -1
		If a
			int m = a.GetSlotMask()
			If Math.LogicalAnd(m, 512) != 0
				k = 4
			ElseIf Math.LogicalAnd(m, 4) != 0
				k = 1
			ElseIf Math.LogicalAnd(m, 4099) != 0
				k = 0
			ElseIf Math.LogicalAnd(m, 8) != 0
				k = 2
			ElseIf Math.LogicalAnd(m, 128) != 0
				k = 3
			EndIf
		ElseIf akWhat as Weapon
			k = 5
		EndIf
		If k < 0 || Base[First[aiHolder] + k]
			Return -1
		EndIf
		Return First[aiHolder] + k
	ElseIf aiHolder < 11
		If !(akWhat as Weapon) && !(a && Math.LogicalAnd(a.GetSlotMask(), 512) != 0)
			Return -1
		EndIf
	ElseIf aiHolder == 15 && !(akWhat as Ammo)
		Return -1
	EndIf
	Return NextFree(aiHolder)
EndFunction

; The first free place with nothing of his in front of it, or else the first free one.
int Function NextFree(int aiHolder)
	int free = -1
	int end = First[aiHolder + 1]
	int i = First[aiHolder]
	While i < end
		If !Base[i]
			If free < 0
				free = i
			EndIf
			If !InTheWay(aiHolder, i)
				Return i
			EndIf
		EndIf
		i += 1
	EndWhile
	Return free
EndFunction

bool Function InTheWay(int aiHolder, int aiPlace)
	int end = First[aiHolder + 1]
	int i = First[aiHolder]
	While i < end
		If Base[i] && Math.abs(PX[i] - AtX[aiPlace]) + Math.abs(PY[i] - AtY[aiPlace]) + Math.abs(PZ[i] - AtZ[aiPlace]) < 9.0
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

; The free place nearest to where his hand is.
int Function NearestFree(int aiHolder, float afX, float afY, float afZ)
	int best = -1
	float least = 100000.0
	int end = First[aiHolder + 1]
	int i = First[aiHolder]
	While i < end
		If !Base[i]
			float d = Math.abs(afX - AtX[i]) + Math.abs(afY - AtY[i]) + Math.abs(afZ - AtZ[i])
			If d < least
				least = d
				best = i
			EndIf
		EndIf
		i += 1
	EndWhile
	Return best
EndFunction

; Which holder is this point in front of, or -1.
int Function Against(float afX, float afY, float afZ)
	int i = 0
	While i < Holders.Length
		If afZ > Low[i] && afZ < High[i]
			float dx = afX - Holders[i].GetPositionX()
			float dy = afY - Holders[i].GetPositionY()
			float out = dx * FaceX[i] + dy * FaceY[i]
			If out > -6.0 && out < Deep[i] && Math.abs(dx * FaceY[i] - dy * FaceX[i]) < HalfWide[i]
				Return i
			EndIf
		EndIf
		i += 1
	EndWhile
	Return -1
EndFunction

; ================================================================ up

; What he can't be parted from, or what would not be there tomorrow.
bool Function Refused(Form akWhat)
	Return akWhat == WardensCandle || Bound.HasForm(akWhat) || H.Sorter.Ours.HasForm(akWhat) || !akWhat.IsPlayable()
EndFunction

; Out of his pack and into its place. False: he still has it.
bool Function Hang(Form akWhat, int aiMany, int aiPlace)
	If Refused(akWhat)
		SayNo()
		Return False
	EndIf
	int had = PlayerRef.GetItemCount(akWhat)
	If had < aiMany
		SayNo()
		Return False
	EndIf
	PlayerRef.UnequipItem(akWhat, False, True)
	ObjectReference it = PlayerRef.DropObject(akWhat, aiMany)
	If !it && PlayerRef.GetItemCount(akWhat) >= had
		Even(akWhat, had)
		SayNo()
		Return False
	EndIf
	If it && it.GetNumReferenceAliases() > 0
		Return_(it, akWhat, had)
		SayNo()
		Return False
	EndIf
	Put(it, akWhat, aiMany, aiPlace)
	Return True
EndFunction

Function SayNo()
	Debug.Notification("That one won't be parted from you. It stays in your pack.")
EndFunction

; He had this many before. He has at least that many now.
Function Even(Form akWhat, int aiHad)
	int short = aiHad - PlayerRef.GetItemCount(akWhat)
	If short > 0
		PlayerRef.AddItem(akWhat, short, True)
	EndIf
EndFunction

; Into his pack, the thing itself. If that comes up short the rest is made up.
Function Return_(ObjectReference akIt, Form akWhat, int aiWant)
	; the thing itself always goes as one, whatever lies in the heap: the game takes nothing else
	int before = PlayerRef.GetItemCount(akWhat)
	PlayerRef.AddItem(akIt, 1, True)
	int now = PlayerRef.GetItemCount(akWhat)
	int short = aiWant - now
	If short > 0 && now <= before && !Gone(akIt)
		; it would not go in. Never thrown away: he gets the real one, not a copy
		akIt.SetMotionType(1)
		akIt.MoveTo(PlayerRef, 0.0, 0.0, 30.0)
		Debug.Notification(akWhat.GetName() + " would not go into your pack. It is at your feet.")
	ElseIf short > 0
		PlayerRef.AddItem(akWhat, short, True)
	EndIf
EndFunction

; Written down first, with the thing itself. Everything after that can be done again at any time.
Function Put(ObjectReference akIt, Form akWhat, int aiMany, int i)
	If Base[i]
		; his other hand was quicker: the next free one, or back to him
		int k = First.Length - 2
		While First[k] > i
			k -= 1
		EndWhile
		i = PlaceFor(k, akWhat)
		If i < 0
			If Gone(akIt)
				Safe.AddItem(akWhat, aiMany, True)
				Debug.Notification(akWhat.GetName() + " is in the armory chest.")
			Else
				Return_(akIt, akWhat, PlayerRef.GetItemCount(akWhat) + aiMany)
			EndIf
			Return
		EndIf
	EndIf
	Things[i] = akIt
	Base[i] = akWhat
	Many[i] = aiMany
	Missed[i] = False
	PX[i] = AtX[i]
	PY[i] = AtY[i]
	PZ[i] = AtZ[i]
	AX[i] = TurnX[i]
	AY[i] = TurnY[i]
	AZ[i] = TurnZ[i]
	Place(i)
	SndPeg.Play(PlayerRef)
	Main.Hands.Tick()
	Soon(i)
EndFunction

Function Place(int i)
	If !Things[i]
		Return
	EndIf
	Things[i].SetMotionType(4)
	Things[i].SetPosition(PX[i], PY[i], PZ[i])
	Things[i].SetAngle(AX[i], AY[i], AZ[i])
EndFunction

; A thing that has only just come into the world can't be held still yet. A moment later it can.
Function Soon(int i)
	If i < From
		From = i
	EndIf
	If i > Upto
		Upto = i
	EndIf
	RegisterForSingleUpdate(0.5)
EndFunction

; A thing with a script of its own, or one a quest once laid somewhere, comes out of DropObject as nothing anybody can use.
; It lies there all the same, at his feet or under the tray: look for it.
Function Seek(int i)
	Things[i] = None
	ObjectReference it = Game.FindClosestReferenceOfTypeFromRef(Base[i], PlayerRef, 300.0)
	If !it || Theirs(it)
		it = Game.FindClosestReferenceOfTypeFromRef(Base[i], Tray, 200.0)
	EndIf
	If it && !Theirs(it) && !Gone(it)
		Things[i] = it
		Missed[i] = False
		Place(i)
		Soon(i)
	EndIf
EndFunction

; Already has a place, here or on the boards in the hall, or isn't there for anybody to see.
bool Function Theirs(ObjectReference akIt)
	Return Things.Find(akIt) >= 0 || H.Wall.Holds(akIt) || akIt.IsDisabled()
EndFunction

Function Clear(int i)
	Things[i] = None
	Base[i] = None
	Many[i] = 0
	Missed[i] = False
EndFunction

; ================================================================ his pack, through the tray

; Everything out of the tray: onto the holder if there is a place, or else back to him.
Function Unload()
	If Tray.GetNumItems() == 0 || Utility.IsInMenuMode() || !Take()
		Return
	EndIf
	int back = 0
	int i = 0
	int row = 0
	While i < 100 && Tray.GetNumItems() > row
		Form f = Tray.GetNthForm(row)
		If f
			back += FromTray(f)
		Else
			; nobody knows what this was any more. What lies behind it is still his
			row += 1
		EndIf
		Hold()
		i += 1
	EndWhile
	If back > 0
		Debug.Notification("Not everything found a place. The rest is back in your pack.")
	EndIf
	BusyTill = 0.0
EndFunction

; One kind of thing from the tray. 1 if it went back to him.
int Function FromTray(Form akWhat)
	int n = Tray.GetItemCount(akWhat)
	If akWhat as Weapon || akWhat as Armor
		; blades and helmets one to a peg, everything else by the heap
		n = 1
	ElseIf akWhat as SoulGem
		; full ones and empty ones have the same name to a script
		n = 1
	ElseIf n > 30000
		; the game counts a heap in the world with sixteen bits
		n = 30000
	EndIf
	int p = -1
	If TrayFor >= 0 && !Refused(akWhat)
		p = PlaceFor(TrayFor, akWhat)
	EndIf
	If p >= 0
		int before = Tray.GetItemCount(akWhat)
		ObjectReference it = Tray.DropObject(akWhat, n)
		int went = before - Tray.GetItemCount(akWhat)
		If went > 0 && went < n
			; only part of the heap came out: some of it stolen, say. The number is what really stands there
			n = went
		EndIf
		If (it && it.GetNumReferenceAliases() == 0) || (!it && Tray.GetItemCount(akWhat) < before)
			Put(it, akWhat, n, p)
			Return 0
		ElseIf it
			Return_(it, akWhat, PlayerRef.GetItemCount(akWhat) + n)
			Return 1
		EndIf
	EndIf
	Hand(akWhat)
	Return 1
EndFunction

; All of one kind, from the tray to him.
Function Hand(Form akWhat)
	int n = Tray.GetItemCount(akWhat)
	int had = PlayerRef.GetItemCount(akWhat)
	Tray.RemoveItem(akWhat, n, True, PlayerRef)
	Even(akWhat, had + n - Tray.GetItemCount(akWhat))
EndFunction

; Before anything else goes in there: whatever is left in it goes to him.
Function Clean()
	int i = 0
	int row = 0
	While i < 100 && Tray.GetNumItems() > row
		Form f = Tray.GetNthForm(row)
		If f
			Hand(f)
		Else
			row += 1
		EndIf
		i += 1
	EndWhile
EndFunction

; ================================================================ down

; Everything from one holder, to the last arrow.
Function Empty(int aiHolder)
	int n = 0
	int left = 0
	int end = First[aiHolder + 1]
	int i = First[aiHolder]
	While i < end
		If Base[i]
			Back(i)
			If Base[i]
				left += 1
			Else
				n += 1
			EndIf
			Hold()
		EndIf
		i += 1
	EndWhile
	If left > 0
		Debug.Notification("What you laid here in heaps stays. Pick those up yourself, so that none of it is left behind.")
	ElseIf n == 0
		Debug.Notification("There is nothing of yours here.")
	Else
		SndPeg.Play(Holders[aiHolder])
		Main.Hands.Tick()
		Debug.Notification("All of it is back in your pack.")
	EndIf
EndFunction

Function Back(int i)
	ObjectReference it = Things[i]
	Form f = Base[i]
	int n = Many[i]
	If Gone(it)
		Seek(i)
		it = Things[i]
	EndIf
	If n < 1
		If !Gone(it)
			; a heap he laid here himself: see Lay
			Return
		EndIf
		n = 1
	EndIf
	int had = PlayerRef.GetItemCount(f)
	If Gone(it)
		If !Told(f)
			; it is not where it was, and he hasn't got it: he gets one like it
			PlayerRef.AddItem(f, n, True)
			Debug.Notification(f.GetName() + " was not where you put it. This one is like it, but plain.")
			Debug.Trace("[TALLOW] armory: place " + i + " was empty, gave back " + f)
		EndIf
	Else
		Return_(it, f, had + n)
	EndIf
	If Things[i] == it
		Clear(i)
	EndIf
EndFunction

; ================================================================ keeping

; In somebody's pack, or nowhere at all. Only ever asked while he is in the place.
bool Function Gone(ObjectReference akIt)
	Return !akIt || akIt.IsDeleted() || akIt.GetParentCell() != Holders[0].GetParentCell()
EndFunction

; One place, put right. A thing that isn't there gets a second look before it is made again: abAgain says this may be it.
bool Function Mind(int i, bool abAgain)
	If !Base[i]
		If Things[i]
			Things[i] = None
		EndIf
		Return True
	EndIf
	ObjectReference it = Things[i]
	If Gone(it)
		If Told(Base[i])
			Clear(i)
		ElseIf abAgain && Missed[i]
			If Take()
				Again(i)
				BusyTill = 0.0
			EndIf
		Else
			Missed[i] = True
		EndIf
		Return True
	EndIf
	Missed[i] = False
	bool off = False
	If it.IsDisabled()
		it.Enable()
		off = True
	EndIf
	If Math.abs(it.GetPositionX() - PX[i]) + Math.abs(it.GetPositionY() - PY[i]) + Math.abs(it.GetPositionZ() - PZ[i]) > 0.5
		off = True
	ElseIf Turned(it.GetAngleX(), AX[i]) || Turned(it.GetAngleY(), AY[i]) || Turned(it.GetAngleZ(), AZ[i])
		off = True
	EndIf
	If off
		Place(i)
		Soon(i)
	ElseIf !abAgain
		; whether a thing is held still isn't in a save, so on every load it is said again
		it.SetMotionType(4)
	EndIf
	Return !it.IsDisabled()
EndFunction

bool Function Turned(float afIs, float afWas)
	float d = Math.abs(afIs - afWas)
	Return d > 2.0 && d < 358.0
EndFunction

; It is gone, and nobody took it. Another like it goes in its place, or into the chest.
Function Again(int i)
	Form f = Base[i]
	int n = Many[i]
	Seek(i)
	If !Gone(Things[i])
		Return
	EndIf
	If n < 1
		n = 1
	EndIf
	Debug.Trace("[TALLOW] armory: place " + i + " lost its " + f + ", " + n + " put in the chest")
	; once, and in the chest. Never into the room again: if something keeps taking it, or can't be recognised, there would be one more every minute
	Safe.AddItem(f, n, True)
	Clear(i)
	Debug.Notification(f.GetName() + " is not where you put it. One like it, but plain, is in the armory chest.")
EndFunction

; ================================================================ what he picks up

; Something has come into his pack out of the world. If it was one of these, it is his again and nobody will miss it.
Function Took(Form akWhat, ObjectReference akRef)
	If !Things
		Return
	EndIf
	int i = -1
	If akRef
		i = Things.Find(akRef)
	EndIf
	If i >= 0
		; also when the news only comes after he has left
		Clear(i)
	ElseIf Main.InBarrow()
		bool mine = False
		int k = 0
		While k < 120 && i < 0
			; a thing with a name that isn't one of ours says nothing about ours, unless there is one here that never got a name
			If Base[k] == akWhat && (!akRef || !Things[k])
				mine = True
				If Gone(Things[k])
					i = k
				EndIf
			EndIf
			k += 1
		EndWhile
		float now = Utility.GetCurrentRealTime()
		If mine && i < 0 && !akRef && BusyTill < now && (DeafTill < now || DeafTill - now > 4.0)
			HeardAge = 0
			Heard[HeardNext] = akWhat
			HeardNext = (HeardNext + 1) % 8
		ElseIf i >= 0
			Clear(i)
		EndIf
	EndIf
EndFunction

; Has he picked up one of these lately? Each answer counts once.
bool Function Told(Form akWhat)
	int i = Heard.Find(akWhat)
	If i < 0
		Return False
	EndIf
	Heard[i] = None
	Return True
EndFunction

; ================================================================ real hands (only with HIGGS, which calls these two by name)

Function OnObjectGrabbed(ObjectReference akRef, bool abLeft)
	If !Things || !akRef
		Return
	EndIf
	int i = Laid.Find(akRef)
	If i >= 0
		Laid[i] = None
	EndIf
	i = Things.Find(akRef)
	If i >= 0
		; he may only want to straighten it: its place stays in mind
		LastRef = akRef
		LastPlace = i
		LastMany = Many[i]
		Clear(i)
		akRef.SetMotionType(1)
	EndIf
EndFunction

Function OnObjectDropped(ObjectReference akRef, bool abLeft)
	If !Things || !akRef || akRef as Actor || !Main.InBarrow()
		Return
	EndIf
	If Against(akRef.GetPositionX(), akRef.GetPositionY(), akRef.GetPositionZ()) < 0
		Return
	EndIf
	int i = Laid.Find(None)
	If i < 0
		Return
	EndIf
	; hold it where the hand left it
	akRef.SetMotionType(4)
	Laid[i] = akRef
	RegisterForSingleUpdate(0.33)
EndFunction

; A third of a second after he let go: it stays exactly there.
Function Lay(ObjectReference akRef)
	float x = akRef.GetPositionX()
	float y = akRef.GetPositionY()
	float z = akRef.GetPositionZ()
	int on = Against(x, y, z)
	If Gone(akRef) || on < 0
		akRef.SetMotionType(1)
		Return
	EndIf
	Form f = akRef.GetBaseObject()
	If !Carried(f)
		; a bucket, or whatever else hands can lift and packs can't: it was never his to put away
		akRef.SetMotionType(1)
		Return
	EndIf
	If Refused(f) || akRef.GetNumReferenceAliases() > 0
		LetGo(akRef, "That one has no place here.")
		Return
	EndIf
	int i = Things.Find(akRef)
	int n = 0
	If i >= 0
		n = Many[i]
	Else
		If akRef == LastRef
			n = LastMany
			If LastPlace >= First[on] && LastPlace < First[on + 1] && !Base[LastPlace]
				i = LastPlace
			EndIf
		EndIf
		If i < 0
			i = NearestFree(on, x, y, z)
		EndIf
	EndIf
	If i < 0
		LetGo(akRef, "There is no room left here.")
		Return
	EndIf
	float ax_ = akRef.GetAngleX()
	float ay_ = akRef.GetAngleY()
	float az_ = akRef.GetAngleZ()
	ObjectReference it = akRef
	If n == 0
		If SKSE.GetPluginVersion("powerofthree's Papyrus Extender") > 0
			; this one can count a heap
			n = PO3_SKSEFunctions.GetRefCount(akRef)
		EndIf
		If n < 1 && (f as Weapon || f as Armor || f as Book || f as Key || f as SoulGem)
			n = 1
		EndIf
		; otherwise a heap can't say how many are in it, and a script that picks one up gets a single piece and the rest is gone.
		; So it stays where he laid it, its number stays nought, and only his own hand ever takes it
	EndIf
	If Base[i] && Things[i] != akRef
		; his other hand has been quicker
		i = NearestFree(on, x, y, z)
		If i < 0
			LetGo(akRef, "There is no room left here.")
			Return
		EndIf
	EndIf
	Things[i] = it
	Base[i] = f
	Many[i] = n
	Missed[i] = False
	PX[i] = x
	PY[i] = y
	PZ[i] = z
	AX[i] = ax_
	AY[i] = ay_
	AZ[i] = az_
	LastRef = None
	Place(i)
	SndPeg.Play(it)
	Main.Hands.Tick()
	Soon(i)
EndFunction

; Something that can be in a pack at all.
bool Function Carried(Form akWhat)
	If akWhat as Weapon || akWhat as Armor || akWhat as Ammo || akWhat as MiscObject || akWhat as Book
		Return True
	EndIf
	Return akWhat as Potion || akWhat as Ingredient || akWhat as SoulGem || akWhat as Scroll || akWhat as Key || akWhat as Light
EndFunction

; It can't stay here. It just drops, and he is told so: picking it up for him might leave most of a heap behind.
Function LetGo(ObjectReference akRef, string asWhy)
	akRef.SetMotionType(1)
	Debug.Notification(asWhy + " It lies where you let go of it.")
EndFunction

Event OnUpdate()
	int i = 0
	While i < 8
		ObjectReference it = Laid[i]
		If it
			Laid[i] = None
			Lay(it)
		EndIf
		i += 1
	EndWhile
	Unload()
	If Tray.GetNumItems() > 0 && (Utility.IsInMenuMode() || BusyTill > Utility.GetCurrentRealTime())
		; he is still choosing
		RegisterForSingleUpdate(0.5)
	EndIf
	; what was put up a moment ago is there by now, and can be held
	int k = From
	int end = Upto
	From = 120
	Upto = -1
	While k <= end
		If Base[k]
			If Gone(Things[k])
				Seek(k)
			EndIf
			If !Gone(Things[k])
				Place(k)
			EndIf
		EndIf
		k += 1
	EndWhile
EndEvent

; ================================================================ the training floor

; A target has been hit. It gives nobody any practice, in the sense that is written down.
Function Hit(int aiTarget)
	If !Things
		Setup()
	EndIf
	Hits[aiTarget] = Hits[aiTarget] + 1
	SetPeg(aiTarget)
	If aiTarget == 2
		SndBell.Play(Targets[2])
	EndIf
EndFunction

Function SetPeg(int i)
	float y = PegY[i] - PegStep * (Hits[i] % (PegHoles + 1))
	If Math.abs(Pegs[i].GetPositionY() - y) > 0.2
		Pegs[i].TranslateTo(PegX[i], y, PegZ[i], 0.0, 0.0, Pegs[i].GetAngleZ(), 16.0, 0.0)
	EndIf
EndFunction

; For whoever minds the house while he is out: one more on the board than he left there.
Function Someone(int aiTarget)
	Setup()
	Hits[aiTarget] = Hits[aiTarget] + 1
	SetPeg(aiTarget)
EndFunction
