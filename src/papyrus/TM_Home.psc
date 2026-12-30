Scriptname TM_Home extends Quest
{The rooms behind the plaster: what is open, what is lit, what has been earned, and the one place the older scripts ask.}

TM_Main Property Main Auto
TM_Night Property Night Auto
TM_Switch Property Sw Auto
TM_Folk Property Folk Auto
TM_HouseNights Property Nights Auto
TM_Sort Property Sorter Auto
TM_Display Property Wall Auto
TM_Touch Property Fingers Auto
TM_Places Property Places Auto
TM_Castle Property Castle Auto
TM_Annex[] Property Annex Auto
TM_Annex[] Property Handy Auto
{The small helps: 0 the slate, 1 the candle, 2 the score, 3 filling his pack, 4 the market, 5 choosing who comes.}
Message Property HandyMenu Auto
{The rooms that came later. Each minds itself.}
Actor Property PlayerRef Auto

Key Property DoorKey Auto
Message[] Property Chalk Auto
{One per door: 0 use the key (only with one in hand), 1 leave it}
Message[] Property PenMenu Auto
{0 contract unsigned, 1 contract signed, 2 the order, 3 the lease. Last button always leaves it alone.}
Message Property WishBackMenu Auto
Message Property ThumbMenu Auto
{0 to 6 the seven, 7 none of them}
Message Property PatternMenu Auto
Message[] Property Looks Auto
{0 crate, 1 empty cauldron, 2 full cauldron, 3 the damp sheet, 4 the long box, 5 the blank line over the well}
Message Property KnockerText Auto
Message Property RibbonMenu Auto
Message Property MagicMenu Auto
{0 moving magic, 1 to 3 how much the house haunts: gentle, normal, strong, 4 as it is.}
TM_Haunt Property Haunt Auto
ImageSpaceModifier Property NightFall Auto
{Dark, and light again, in nine seconds.}
Message Property BugMenu Auto
{0 another face for whoever is nearest, 1 plainer, 2 another outfit, 3 a key, 4 a Dawn, 5 everyone home, 6 her next moment, 7 magic, haunting and voices, 8 nothing}
GlobalVariable Property KeyG Auto
{1 while a key is waiting in the kettle.}
GlobalVariable Property HomeG Auto
{1 once there is a hearth to wish for.}
GlobalVariable Property SkyG Auto
{1 when he stands under open sky and has bowls to fill.}
GlobalVariable Property NineG Auto
{1 while clause nine is struck out.}
GlobalVariable Property VersionG Auto

ObjectReference Property HomeSpot Auto
ObjectReference Property PorchSpot Auto
ObjectReference Property BedSpot Auto
ObjectReference Property GreatBed Auto
ObjectReference Property HearthSpot Auto
ObjectReference Property PlasterSpot Auto
ObjectReference Property KettleSpot Auto
ObjectReference[] Property BrickSpots Auto
ObjectReference[] Property LampSpots Auto
ObjectReference Property WindowSpot Auto
; the parts of the place each of these can be seen from
int Property SeenPorch Auto
int Property SeenWindow Auto
int Property SeenSeats Auto
ObjectReference Property ThumbRef Auto
{The little wax thumb. It is moved to whichever stand he chose.}
ObjectReference Property SongSpot Auto

MiscObject Property Ribbon Auto
Book Property Invoice Auto
Potion[] Property Wines Auto
Book[] Property Left Auto
{0 a card, 1 a sample, 2 a pamphlet, 3 a writ, 4 the pamphlet again, with a note}

Sound Property SndSlump Auto
Sound Property SndBricks Auto
Sound Property SndTake Auto
Sound Property SndLamp Auto
Sound Property SndPen Auto
Sound Property SndBell Auto
Sound Property SndKnock Auto
Sound Property SndDrip Auto
Sound Property SndSong Auto
Sound Property SndPage Auto
Sound Property SndClang Auto

; 0 nothing to see yet, 1 the slip is in the Ledger, 2 the plaster is down, 3 the hearth is lit
int Property Step = 0 Auto Hidden
; each room: 0 bricked up, 1 open and dark, 2 lit
int[] Property Room Auto Hidden
int Property Keys = 0 Auto Hidden
int Property Opened = 0 Auto Hidden
int Property Dawns = 0 Auto Hidden
int Property Chips = 0 Auto Hidden
{Which small stones have been put out, one bit each.}
int Property ChipsDue = 0 Auto Hidden
bool Property NineStruck = False Auto Hidden
bool Property FiveStruck = False Auto Hidden
int Property Bill = 0 Auto Hidden
{0 on its nail, 1 taken down, 2 laid on his lordship's ledge, 3 paid}
int Property HouseLit = 0 Auto Hidden
{The house candles that are burning, one bit each.}
int Property Word = 0 Auto Hidden
{What the register says of him: 0 nothing yet, 1 measured, 2 to 4 the word he chose}
bool Property KnockerUp = False Auto Hidden
bool Property LidOffWell = False Auto Hidden
bool Property RedLeft = False Auto Hidden
bool Property StockFull = False Auto Hidden
int Property Supper = 0 Auto Hidden
{0 not yet, 1 laid, 2 everyone is sitting, 3 over}
bool Property SatByWindow = False Auto Hidden
bool Property CanGoBack = False Auto Hidden
int Property Kettle = 0 Auto Hidden

float LastDawn
bool Running = False
int Grow = 0
int SkyHall = -1
int SkyPorch = -1
float SongIn = 40.0
float PinIn = 25.0
bool DawnBusy = False
bool RedWas = False
int[] LitOn
bool Working = False
bool Stale = False
bool Coming = False
bool Calling = False
int Called = 0
; 1 the sky is changing in front of him, 2 they are being called to the table
int Falling = 0
float SkyAt = 0.0
int SkyLate = 0
bool LetterRead = False
int ClosedFor = 0

TM_Home Function Get() Global
	Return Game.GetFormFromFile(TM_Ids.Home(), "Tallowmound.esp") as TM_Home
EndFunction

; ---------------------------------------------------------------- beginning, on a new save or an old one

; A save from before has never started any of this.
Function Up(Quest akQuest)
	If !akQuest.IsRunning()
		akQuest.Start()
	EndIf
EndFunction

Function Setup()
	If !Room
		Up(Self)
		Up(Folk)
		Up(Nights)
		Up(Sorter)
		Up(Wall)
		Up(Fingers)
		Up(Places)
		int k = 0
		While k < Annex.Length
			Up(Annex[k])
			k += 1
		EndWhile
		Room = new int[6]
		LitOn = new int[6]
	EndIf
	Sw.Setup()
	Folk.Setup()
	Wall.Setup()
	Places.Setup()
	Nights.Setup()
	Tell(0, 0.0)
	VersionG.SetValueInt(2)
EndFunction

; Every load comes through here, whatever the save was made with.
Function Wake()
	Setup()
	Working = False
	DawnBusy = False
	Running = False
	Coming = False
	Falling = 0
	Calling = False
	Folk.Closet.Afresh()
	If Folk.People[0].Skin
		Folk.People[0].Skin.Afresh()
	EndIf
	Folk.Wake()
	Sorter.Wake()
	If Main.InBarrow()
		Entered(True)
	Else
		Haunt.Step(True)
	EndIf
EndFunction

; He has walked in, or been in all along: then there may be people in front of him, and nobody jumps.
Function Entered(bool abAlready = False)
	Setup()
	Castle.Rested = False
	If Main.Stage >= 100 && Step == 0 && Night.Phase == 0
		Step = 1
		Dress()
		SndKnock.Play(KettleSpot)
		Debug.Notification("Something in the kettle knocks against the side.")
	EndIf
	If Step >= 3 && Night.Phase == 0
		Dawn(False)
	EndIf
	If Night.Phase == 0
		Unbolt()
		; he sees the windows for the first time today: whatever hour it is outside, it has been that hour for a while
		Afresh()
		If !Castle.InHall() && !InWing()
			Castle.Mend()
		EndIf
		Folk.Settle(!abAlready)
		Wall.Pin()
		Tell(1, 0.0)
	Else
		Bell()
	EndIf
	Begin()
EndFunction

Function Begin()
	If !Running
		Running = True
		Fingers.Begin()
		RegisterForSingleUpdate(1.0)
	EndIf
EndFunction

Function Left_()
	Running = False
	Falling = 0
	Calling = False
	Fingers.End()
	; whoever has been waiting for him not to be looking has her chance now
	If Folk.Arrivals()
		Dress()
	EndIf
	Folk.Rest_()
	Castle.Mend()
	Tell(2, 0.0)
EndFunction

; The night is over, and the house takes the bolt off again.
Function Unbolt()
	Sw.Set("Bolt", False)
	Sw.Reopen()
EndFunction

; Lets the later rooms know: 0 first thing, 1 he is in and it is quiet, 2 he has left, 3 the bell, 4 a new day, 5 a moment has passed, 6 look right
Function Tell(int aiWhat, float afDt)
	int i = 0
	While i < Annex.Length
		TM_Annex it = Annex[i]
		If aiWhat == 0
			it.Setup()
		ElseIf aiWhat == 1
			it.Enter()
		ElseIf aiWhat == 2
			it.Leave()
		ElseIf aiWhat == 3
			it.Bell()
		ElseIf aiWhat == 4
			it.Dawn()
		ElseIf aiWhat == 5
			it.Tick(afDt)
		Else
			it.Dress()
		EndIf
		i += 1
	EndWhile
EndFunction

; For the self-check that runs on every load and before every bell.
Function Check()
	Setup()
	int n = Sw.Wrong()
	If n > 0
		Sw.All()
		Debug.Trace("[TALLOW] house: " + n + " things put back where they should be")
		n = Sw.Wrong()
		If n > 0
			Main.Health.Trouble("" + n + " things in the house will not go where they should be")
		EndIf
	EndIf
	int k = 0
	While k < Annex.Length
		n = Annex[k].Check()
		If n > 0
			Main.Health.Trouble("" + n + " things will not go where they should be in room " + k)
		EndIf
		k += 1
	EndWhile
	Folk.Check()
EndFunction

; Is he on the house side of the curtain?
bool Function InWing()
	If !Main.InBarrow()
		Return False
	EndIf
	float x = PlayerRef.GetPositionX()
	float y = PlayerRef.GetPositionY()
	; the nook, the ninth candle and the last chamber reach as far west as this, and are not in it
	Return x < -932.0 && !(x > -985.0 && y < 1220.0) && !(x > -1012.0 && y > 2950.0) && !(x > -1052.0 && y > 3260.0)
EndFunction

Event OnUpdate()
	If !Running
		Return
	EndIf
	If !Main.InBarrow()
		Left_()
		Return
	EndIf
	float next = 2.0
	If Falling > 0
		InTheDark()
	EndIf
	If Grow > 0
		Catch()
		next = 1.1
	ElseIf Night.Phase == 0 || Night.Phase == 9
		If Sw.Shut && Night.Phase == 0
			ClosedFor += 1
			If ClosedFor >= 2
				Unbolt()
				Folk.Settle()
				Wall.Pin()
				Tell(1, 0.0)
			EndIf
		EndIf
		If Step == 0 && Night.Phase == 0 && Main.Stage >= 100
			; the save was made in the middle of a night, and the night is over
			Entered(True)
		EndIf
		If Step >= 1
			Sky()
		EndIf
		If Step >= 3 && NewDay(1.0) && MayFall()
			; he has been here since yesterday
			If InWing()
				; and would see everything change at once. So it does that in the dark
				Fall(1)
				Debug.Notification("The candles dip, and think better of it. That was a day.")
			Else
				Dawn(False)
			EndIf
		EndIf
		If Castle.Tick()
			next = 0.9
		EndIf
		If Supper == 1 && !Sw.Shut
			If Calling && PlayerRef.GetSitState() != 0
				BeginSupper()
			Else
				; the press comes a moment before the chair has him
				If Main.Voice.Speaking() == 0.0
					; as long as somebody is speaking nothing begins, and he may have to wait for that
					Called += 1
				EndIf
				If Called > 2
					Calling = False
				EndIf
				TrySupper()
			EndIf
		EndIf
		If Step >= 2 && !Sw.Shut
			Tell(5, next)
		EndIf
		PinIn -= next
		If PinIn <= 0.0 && InWing()
			; what hangs on the boards is held up by a word, and the game forgets it now and then
			PinIn = 25.0
			Wall.Pin()
		EndIf
		SongIn -= next
		If SongIn <= 0.0
			SongIn = 70.0
			Sing()
		EndIf
	Else
		ClosedFor = 0
		; a night isn't a wait: the porch keeps its sky until he looks elsewhere
		SkyAt = Utility.GetCurrentGameTime()
	EndIf
	If Falling == 0
		; otherwise the dark has its own time, counted from when it began: Fall
		RegisterForSingleUpdate(next)
		If Falling != 0
			; it began in that very moment
			RegisterForSingleUpdate(4.3)
		EndIf
	EndIf
EndEvent

; On wet nights, a long way down. Heard from any room, never close.
Function Sing()
	If Folk.Home(5) && Hour() == 1 && WetNight() && Supper != 2 && !Sw.Shut
		SndSong.Play(SongSpot)
	EndIf
EndFunction

; The bell has gone. The house bolts its door.
Function Bell()
	ClosedFor = 0
	If Step < 2
		Return
	EndIf
	Folk.Bell()
	Wall.Bell()
	Tell(3, 0.0)
	Sw.Set("Bolt", True)
	Sw.Close()
EndFunction

; ---------------------------------------------------------------- opening it

Function BreakPlaster()
	If Step != 1
		Return
	EndIf
	Step = 2
	SndSlump.Play(PlasterSpot)
	Main.Hands.Thump()
	Dress()
	Sky()
	Debug.Notification("It comes away in one piece, and then in a great many.")
EndFunction

; The light arrives like a held breath let go.
Function LightHearth()
	If Step != 2 || Grow > 0
		Return
	EndIf
	Grow = 1
	SndTake.Play(HearthSpot)
	Main.Hands.Tick()
	Sw.Set("catch", True)
	RegisterForSingleUpdate(1.4)
EndFunction

Function Catch()
	Grow += 1
	If Grow == 3
		Step = 3
		Keys = 1
		Due(0)
		LastDawn = Utility.GetCurrentGameTime()
		Dress()
		Main.Hands.Thump()
	ElseIf Grow >= 5
		Grow = 0
		Sw.Set("catch", False)
		Debug.Notification("The hearth takes. The room remembers what it was for.")
	EndIf
EndFunction

; One waits as soon as the hearth is lit, and one more for every ordinary night he keeps.
bool Function KeyWaiting()
	Return Step >= 3 && PlayerRef.GetItemCount(DoorKey) < Keys - Opened
EndFunction

; Before the kettle's box opens.
Function AskKettle()
	KeyG.SetValueInt(KeyWaiting() as int)
EndFunction

Function TakeKey()
	If KeyWaiting()
		PlayerRef.AddItem(DoorKey, 1, False)
		SndKnock.Play(KettleSpot)
		Debug.Notification("Your fingers find something that isn't a turnip.")
	EndIf
EndFunction

Function PressBricks(int i)
	If Room[i] != 0
		Return
	EndIf
	If Chalk[i].Show() != 0 || PlayerRef.GetItemCount(DoorKey) == 0 || Room[i] != 0
		Return
	EndIf
	PlayerRef.RemoveItem(DoorKey, 1, True)
	Room[i] = 1
	Opened += 1
	SndBricks.Play(BrickSpots[i])
	Main.Hands.Thump()
	Dress()
EndFunction

Function LightRoom(int i)
	If Room[i] != 1
		Return
	EndIf
	Room[i] = 2
	LitOn[i] = Dawns
	SndLamp.Play(LampSpots[i])
	Main.Hands.Tick()
	If i == 1
	EndIf
	Dress()
	Sky()
	Folk.RoomLit(i)
	Sorter.Again(i)
	If i == 0
		Debug.Notification("Somebody has kept this very neat, for sixty-one years, in the dark.")
	ElseIf i == 1
		Debug.Notification("A bed. A real one. It looks surprised to be asked.")
	ElseIf i == 2
		Debug.Notification("It smells of bees, and of work half done.")
	ElseIf i == 3
		Debug.Notification("The flue coughs, once, like somebody about to say something.")
	ElseIf i == 4
		Debug.Notification("Somebody has drunk one of these. It wasn't you.")
	Else
		Debug.Notification("The water was already looking at the ceiling. Now it looks at you.")
	EndIf
EndFunction

int Function RoomsOpen()
	Return Opened
EndFunction

bool Function AllHome()
	Return Folk.HowMany() == 6
EndFunction

; ---------------------------------------------------------------- Dawn

; A night has ended, he has slept, or he has been away long enough for it to be another day.
Function Dawn(bool abAlways)
	If Step < 3 || DawnBusy
		Return
	EndIf
	float now = Utility.GetCurrentGameTime()
	If !abAlways && now - LastDawn < 0.333
		Return
	EndIf
	DawnBusy = True
	LastDawn = now
	Dawns += 1
	If Bill == 2
		Bill = 3
		Due(7)
		Folk.Sign(3)
		Folk.Who(3).Queue(1)
	EndIf
	If Folk.Signed(1) && Folk.Who(1).SignedOn == Dawns - 1
		Folk.Who(1).Queue(5)
	EndIf
	; what was left on the sill, whether or not anybody came
	If RedWas
		StockFull = True
		RedWas = False
	Else
		StockFull = False
	EndIf
	Folk.Dawn()
	Tell(4, 0.0)
	If Folk.Home(0) && Folk.Who(0).Days == 1
		Folk.Who(0).Queue(3)
	EndIf
	If Folk.Home(5) && Folk.Who(5).Days > 0 && Folk.Who(5).Days < 7 && (Dawns - 1) % 3 == 1
		Folk.Who(5).Queue(3)
	EndIf
	If Supper == 0 && AllHome() && (Nights.VigilWon || Dawns - Folk.LastArrival > 12)
		Supper = 1
	EndIf
	If Folk.Home(0) && Dawns % 5 == 0 && Folk.Who(0).Days > 2
		Due(10)
	EndIf
	If Folk.Home(5) && WetNight()
		Due(11)
	EndIf
	PutOutChips()
	Nights.Choose()
	Dress()
	If !Night.Busy()
		Folk.Settle()
	EndIf
	DawnBusy = False
EndFunction

bool Function WetNight()
	Return Dawns % 3 == 1
EndFunction

; A night has been kept. Which one, for those who have opinions.
Function NightOver(int aiWave)
	If !Night.Chosen
		Castle.RaidsWon += 1
	EndIf
	If Step >= 3 && aiWave >= 5 && Keys < 6 && !Night.Chosen
		Keys += 1
		If KeyWaiting()
			Debug.Notification("In the Nook, the kettle knocks once.")
		EndIf
	EndIf
	If Step >= 3
		RedWas = RedWas || Nights.TookOne
		If RedLeft
			; empty by morning, whether or not somebody lagged behind
			RedLeft = False
			Sw.Set("Bottle", False)
			If !Nights.TookOne && Folk.Home(4)
				Debug.Notification("The bottle on the sill is empty. Nobody walked alone last night.")
			EndIf
		EndIf
		LidOffWell = False
		Nights.Over(aiWave)
	EndIf
	Handy[5].Kept(aiWave)
EndFunction

Function Due(int aiChip)
	int bit = Math.LeftShift(1, aiChip)
	If Math.LogicalAnd(Chips, bit) == 0 && Math.LogicalAnd(ChipsDue, bit) == 0
		ChipsDue += bit
	EndIf
EndFunction

Function PutOutChips()
	Chips = Math.LogicalOr(Chips, ChipsDue)
	ChipsDue = 0
EndFunction

; ---------------------------------------------------------------- how everything should look, from what has happened. Safe at any time

Function Dress()
	If Working
		; somebody is at it already. They'll go round once more
		Stale = True
		Return
	EndIf
	Working = True
	int rounds = 0
	Stale = True
	While Stale && rounds < 4
		Stale = False
		DressAll()
		rounds += 1
	EndWhile
	Working = False
EndFunction

Function DressAll()
	bool down = Step >= 2
	bool fire = Step >= 3
	Sw.Set("Slip", Step >= 1)
	Sw.Set("Plaster0", Step == 0)
	Sw.Set("Plaster1", Step == 1)
	Sw.Set("Crumbs", down && Dawns < 1)
	Sw.Set("floors", down)
	Both("house", down)
	Sw.Set("dark", down && !fire)
	Both("hall", fire)
	If !Sw.Shut
		Sw.Set("Bolt", False)
	EndIf
	int i = 0
	While i < 6
		Sw.Set("Brick" + i, down && Room[i] == 0)
		Sw.Set("Stack" + i, Room[i] == 1 || (Room[i] == 2 && LitOn[i] == Dawns))
		Sw.Set("dark" + i + "_", Room[i] == 1)
		Both("lit" + i, Room[i] == 2)
		Both("home" + i, Folk.Home(i))
		Sw.Set("early" + i + "_", Room[i] == 2 && !Folk.Home(i))
		i += 1
	EndWhile
	; what stands in the hall until its own room is open
	i = 1
	While i < 4
		Sw.Set("camp" + i, fire && Room[i] != 2)
		i += 1
	EndWhile
	Both("house4", Room[4] > 0)
	Both("house5", Room[5] > 0)
	Sw.Set("first4", Room[4] > 0 && !Folk.Home(4))
	DressLinen()
	DressPapers()
	DressRest()
	int bit = 1
	i = 0
	While i < 14
		Sw.Set("ChipRef" + i, Math.LogicalAnd(Chips, bit) != 0)
		bit = bit * 2
		i += 1
	EndWhile
	i = 0
	bit = 1
	While i < 9
		Sw.Set("HF" + i, CandleThere(i) && Math.LogicalAnd(HouseLit, bit) != 0)
		bit = bit * 2
		i += 1
	EndWhile
	Tell(6, 0.0)
EndFunction

; The things in a room, and the tops of them that he may have put something down on. Those stay up through a raid.
Function Both(string asName, bool abOn)
	Sw.Set(asName, abOn)
	Sw.Set(asName + "_", abOn)
EndFunction

Function DressLinen()
	bool lit = Room[0] == 2
	bool here = Folk.Home(0)
	bool settled = here && Folk.Who(0).Days > 0
	Sw.Set("Shape0", Room[0] > 0 && !here)
	Sw.Set("Shape1", Room[0] > 0 && !settled)
	Sw.Set("Shape2", Room[0] > 0 && !settled)
	Sw.Set("Shape3", Room[0] > 0 && !settled)
	Sw.Set("Folded", here && !settled)
	Sw.Set("forms", settled)
	Sw.Set("ribbon", here && Nights.RibbonOn < 0 && PlayerRef.GetItemCount(Ribbon) == 0)
	int e = Main.Ending
	If e < 1 || e > 3
		e = 2
	EndIf
	int a = 1
	While a <= 3
		int w = 0
		While w < 5
			Sw.Set("Reg" + a + w, lit && a == e && w == Word)
			w += 1
		EndWhile
		a += 1
	EndWhile
	Sw.Set("stay0_1", Folk.Done(0) >= 1)
	Sw.Set("stay0_3", Folk.Done(0) >= 3 && Room[1] == 2)
EndFunction

Function DressPapers()
	bool azh = Folk.Home(1)
	bool signed = Folk.Signed(1)
	int i = 0
	While i < 8
		bool mine = (i % 2 == 1) == signed && (Math.LogicalAnd(i, 2) != 0) == FiveStruck && (Math.LogicalAnd(i, 4) != 0) == NineStruck
		Sw.Set("Pact" + i, azh && mine)
		i += 1
	EndWhile
	Sw.Set("Pen1", azh)
	Sw.Set("Letter", azh && !LetterRead)
	bool maud = Folk.Home(2)
	Sw.Set("Paper_order", maud && !Folk.Signed(2))
	Sw.Set("Paper_order_signed", maud && Folk.Signed(2))
	Sw.Set("Pen2", maud && !Folk.Signed(2))
	Sw.Set("order", maud && Folk.Signed(2) && Folk.Who(2).SignedOn < Dawns)
	bool gud = Folk.Home(3)
	Sw.Set("Paper_invoice", gud && Bill == 0)
	Sw.Set("Paper_invoice_paid", gud && Bill == 3)
	Sw.Set("Pen3", gud && Bill < 2)
	bool quin = Folk.Home(4)
	bool renewed = Folk.Done(4) >= 4
	Sw.Set("Paper_lease", quin && !Folk.Signed(4) && !renewed)
	Sw.Set("Paper_lease_signed", quin && Folk.Signed(4) && !renewed)
	Sw.Set("Paper_lease_framed", quin && renewed)
	Sw.Set("Pen4", quin && !Folk.Signed(4))
	Sw.Set("Paper_damp", Room[5] == 2 && Folk.Done(5) < 4)
	Sw.Set("AmendedRef", Supper == 3)
	Sw.Set("Heights", Supper == 3)
EndFunction

Function DressRest()
	bool fire = Step >= 3
	int day = Dawns % 3
	int i = 0
	While i < 3
		bool now = i == day
		Sw.Set("Change0_" + i, now && Folk.Home(0))
		Sw.Set("Change1_" + i, now && Folk.Home(1))
		Sw.Set("Change2_" + i, now && Folk.Home(2))
		Sw.Set("Change4_" + i, now && Folk.Home(4))
		Sw.Set("Change5_" + i, now && Folk.Home(5))
		Sw.Set("Drying" + i, now && Folk.Home(2))
		Sw.Set("Open4_" + i, now && Folk.Home(4))
		Sw.Set("Puddle" + i, now && Folk.Home(5))
		i += 1
	EndWhile
	; what is chalked on her wall grows until somebody pays it
	bool gud = Folk.Home(3)
	int owed = Folk.Who(3).Days / 2
	If owed > 2
		owed = 2
	EndIf
	If Bill == 3
		owed = 3
	EndIf
	i = 0
	While i < 4
		Sw.Set("Sum" + i, gud && i == owed)
		i += 1
	EndWhile
	Sw.Set("Breakfast", fire && Folk.Home(1) && Supper != 1 && Castle.Stage < 1)
	Sw.Set("Supper", Supper == 1 || Supper == 2)
	Sw.Set("StepsA", Folk.Home(5) && (Folk.Who(5).Days == 0 || day == 2))
	Sw.Set("StepsB", Folk.Home(5) && Folk.Who(5).Days == 0)
	Sw.Set("Crate", Folk.Home(2) && Folk.Who(2).Days == 0)
	bool quin = Folk.Home(4)
	bool abed = Folk.Asleep(4)
	Sw.Set("LidShut", Room[4] > 0 && quin && abed)
	Sw.Set("LidAjar", Room[4] > 0 && !quin)
	Sw.Set("LidOff", quin && !abed)
	Sw.Set("CauldronE", quin && !StockFull)
	Sw.Set("CauldronF", quin && StockFull)
	bool well = Room[5] > 0
	bool linn = Folk.Home(5)
	bool under = Folk.Asleep(5)
	Sw.Set("LidOn", well && !linn && !LidOffWell)
	Sw.Set("LidHalf", well && linn && under && !LidOffWell)
	Sw.Set("LidLean", well && (LidOffWell || (linn && !under)))
	Sw.Set("LidRing", Room[5] == 2 && !LidOffWell && (!linn || under))
	Sw.Set("LidEdge", linn && !under && !LidOffWell)
	; what stays, after
	Sw.Set("stay1_1", Folk.Done(1) >= 1)
	Sw.Set("stay1_2", Folk.Done(1) >= 2)
	Sw.Set("stay2_2", Folk.Done(2) >= 2)
	Sw.Set("stay2_4", Folk.Done(2) >= 4 && Room[1] == 2)
	Sw.Set("stay4_1", Folk.Done(4) >= 1)
	Sw.Set("stay5_1", Folk.Done(5) >= 1)
	Sw.Set("stay5_2", Folk.Done(5) >= 2 && Room[1] == 2)
	Sw.Set("stay5_4", Folk.Done(5) >= 4)
	Sw.Set("hammer", gud && Folk.Done(3) < 4)
	Sw.Set("Knocker", KnockerUp)
	Sw.Set("Stoat", Nights.Came(17) && Folk.Home(0))
	Sw.Set("Bottle", RedLeft)
	; a plate at the far end of the hall, for somebody who was not asked and would not have come
	Sw.Set("PorchPlate", Supper == 3)
	HomeG.SetValueInt(fire as int)
	NineG.SetValueInt(NineStruck as int)
EndFunction

; ---------------------------------------------------------------- the sky, changed only while he isn't looking at it

; 0 day, 1 night
int Function Hour()
	float t = Utility.GetCurrentGameTime()
	float h = (t - Math.Floor(t)) * 24.0
	If h >= 7.0 && h < 19.0
		Return 0
	EndIf
	Return 1
EndFunction

float Function Clock()
	float t = Utility.GetCurrentGameTime()
	Return (t - Math.Floor(t)) * 24.0
EndFunction

; What the hall's windows show just now, which is a little behind the clock while he is looking at them.
bool Function HallDay()
	Return SkyHall == 0
EndFunction

; He has waited, slept or been carried somewhere in the dark: nobody saw it change, so it simply is the hour it is.
Function Afresh()
	If !Main.InBarrow() || Step < 1 || Night.Phase != 0
		Return
	EndIf
	SkyPorch = -1
	SkyHall = -1
	Sky()
	Haunt.Air(True)
EndFunction

; The box for waiting has closed, and it has got later: the windows, the table too, and whatever else goes by the clock.
Function Waited()
	Afresh()
	Tell(6, 0.0)
EndFunction

bool Function NewDay(float afDays)
	Return !Sw.Shut && Night.Phase == 0 && Utility.GetCurrentGameTime() - LastDawn >= afDays
EndFunction

; Lets it get dark, slowly. 1 for another light, 2 to call them to the table. What has to be done in it is done when it is quite dark, whatever else
; is going on: the time is set first, and nothing sets another while Falling is.
Function Fall(int aiWhat)
	; said first: its own clock may be about to be set for something else, and looks at this
	Falling = aiWhat
	RegisterForSingleUpdate(4.3)
	NightFall.Apply()
EndFunction

; The one time it changes before his eyes: everything goes dark, slowly, and when it is light again it is another light.
Function InTheDark()
	int what = Falling
	Falling = 0
	If Night.Phase != 0
		Return
	EndIf
	If what == 2 && Supper == 1
		; people first: they are what he would notice
		Folk.ToTable(True)
		Supper = 2
		Folk.Supper()
	EndIf
	Afresh()
	If what == 1 && Step >= 3 && NewDay(0.9)
		Dawn(False)
	EndIf
EndFunction

; abTable: also with some of them sitting there already.
bool Function MayFall(bool abTable = False)
	If Falling > 0 || Sw.Shut || Night.Phase != 0 || Supper == 2 || Main.Walk.Moving || Main.Occupied()
		Return False
	EndIf
	Return !Folk.AnyMoment() && (abTable || !Folk.AtTable()) && Folk.Guard.Drilling <= 0 && Main.Voice.Speaking() == 0.0
EndFunction

Function Sky()
	float t = Utility.GetCurrentGameTime()
	If t - SkyAt > 0.04 || t < SkyAt
		SkyPorch = -1
		SkyHall = -1
	EndIf
	SkyAt = t
	int now = Hour()
	If SkyPorch != now && (SkyPorch < 0 || !Folk.Open(SeenPorch))
		SkyPorch = now
		Sw.Set("skyday", now == 0)
		Sw.Set("skynight", now == 1)
	EndIf
	If Step >= 2 && SkyHall != now && (SkyHall < 0 || !Folk.Open(SeenWindow))
		SkyHall = now
		Sw.Set("winday", now == 0)
		Sw.Set("winnight", now == 1)
		Haunt.Dress()
	EndIf
	If SkyPorch == now && (Step < 2 || SkyHall == now)
		SkyLate = 0
		Return
	EndIf
	; there is a window in sight from nearly everywhere. Two minutes it waits for him to look elsewhere
	SkyLate += 1
	If SkyLate > 60 && MayFall()
		SkyLate = 0
		Fall(1)
		If now == 1
			Debug.Notification("The light goes. It does that early, up here.")
		Else
			Debug.Notification("Gray at the windows. That's as much day as there is.")
		EndIf
	EndIf
EndFunction

; ---------------------------------------------------------------- pressing things
; 1 plaster, 2 kindling, 3 bricked door, 4 a room's cold lamp, 5 a seat or a frame, 6 a chest that may ask first, 7 the basket,
; 10 a pen, 11 brass bell, 12 pincushion, 13 dish of thumbs, 14 smith's bench, 15 the sill, 16 the lid's ring, 17 a bowl,
; 18 a house candle, 19 the pattern book, 22 the damp sheet, 23 the cup, 24 the window seat, 25 the hammer, 26 something to
; look at, 27 the bolted door, 28 the display boards, 29 the long shelf, 30 the head of the table, 31 the knocker, 32 a room's surprise,
; 33 the telescope, 34 a bell pull, 100 and more: something of a later room, which knows what to do

Function Press(int aiKind, int aiExtra, TM_HomePress akIt)
	If aiKind == 27
		Debug.Notification("Bolted, from the other side, by somebody with sense.")
		Return
	ElseIf Main.Occupied() || Night.Phase != 0 || Sw.Shut
		If aiKind == 6 || aiKind == 7
			; nothing asks him anything now, but what is his he can always get at
			akIt.Activate(PlayerRef, True)
		EndIf
		Return
	EndIf
	If Folk.Verb(akIt)
		; whoever he is with asked for exactly this
		Return
	EndIf
	If aiKind == 1
		BreakPlaster()
	ElseIf aiKind == 2
		LightHearth()
	ElseIf aiKind == 3
		PressBricks(aiExtra)
	ElseIf aiKind == 4
		LightRoom(aiExtra)
	ElseIf aiKind == 5
		akIt.Target.Activate(PlayerRef)
	ElseIf aiKind == 6
		If !Handy[4].Opened(aiExtra)
			Sorter.Bench(aiExtra, akIt)
		EndIf
	ElseIf aiKind == 7
		If !Handy[3].Opened(-1)
			akIt.Activate(PlayerRef, True)
			Sorter.Watch()
		EndIf
	ElseIf aiKind == 10
		Pen(aiExtra)
	ElseIf aiKind >= 11 && aiKind <= 16
		PressHelp(aiKind, akIt)
	ElseIf aiKind == 17
		Places.Touch(aiExtra)
	ElseIf aiKind == 18
		TouchCandle(aiExtra)
	ElseIf aiKind == 19
		Folk.Commission(PatternMenu.Show())
	ElseIf aiKind == 24
		akIt.Target.Activate(PlayerRef)
		If !SatByWindow
			SatByWindow = True
			Due(12)
		EndIf
	ElseIf aiKind == 28
		Wall.Hang(aiExtra)
	ElseIf aiKind == 29
		Wall.Shelve()
	Else
		PressOther(aiKind, aiExtra, akIt)
	EndIf
EndFunction

Function PressOther(int aiKind, int aiExtra, TM_HomePress akIt)
	If aiKind >= 100
		Annex[aiKind / 100 - 1].Press(aiKind % 100, aiExtra, akIt)
	ElseIf aiKind == 22
		Looks[3].Show()
	ElseIf aiKind == 23
		SndDrip.Play(akIt)
		Debug.Notification("It tastes of weather, and a very long way down.")
	ElseIf aiKind == 32
		Castle.Wonder(aiExtra, akIt)
	ElseIf aiKind == 33
		Castle.LookUp()
	ElseIf aiKind == 34
		Castle.Pull(aiExtra, akIt)
	ElseIf aiKind == 25
		Debug.Notification("It was made for a bigger hand, or a more certain one.")
	ElseIf aiKind == 26
		If aiExtra == 4
			SndKnock.Play(akIt)
			If Folk.Asleep(4)
				Folk.Who(4).Drowsy()
			Else
				Looks[4].Show()
			EndIf
		Else
			Looks[aiExtra].Show()
		EndIf
	ElseIf aiKind == 30
		; the chair seats him by itself. This is only what follows from it
		If Supper == 1
			BeginSupper()
		EndIf
	ElseIf aiKind == 31
		SndKnock.Play(akIt)
		KnockerText.Show()
	EndIf
EndFunction

; ---------------------------------------------------------------- asking for help, by its own object

Function PressHelp(int aiKind, TM_HomePress akIt)
	If aiKind == 11
		SndBell.Play(akIt)
		If Folk.Home(1)
			Folk.Who(1).AskTonight()
		EndIf
	ElseIf aiKind == 12
		If Nights.RibbonOn >= 0
			Debug.Notification("One a night. The pins look at you.")
		ElseIf PlayerRef.GetItemCount(Ribbon) == 0
			PlayerRef.AddItem(Ribbon, 1, True)
			Sw.Set("ribbon", False)
			Debug.Notification("A gold ribbon. Tie it on whoever you can least spare.")
		EndIf
	ElseIf aiKind == 13
		ChooseThumb()
	ElseIf aiKind == 14
		If !Folk.Home(3)
			Debug.Notification("A bench for truing things. Whoever used it is out.")
		Else
			Mark()
		EndIf
	ElseIf aiKind == 15
		LeaveRed(akIt)
	ElseIf aiKind == 16
		LiftLid(akIt)
	EndIf
EndFunction

Function ChooseThumb()
	int b = ThumbMenu.Show()
	If b >= 0 && b < 7
		Nights.Thumb = b + 1
		ThumbRef.MoveTo(Main.Candles[b], 9.0, -9.0, 0.0)
		ThumbRef.EnableNoWait()
		Main.SndPour.Play(PlayerRef)
		Debug.Notification("There is a small wax thumb on Candle " + (b + 1) + " now. Leave it lit.")
	ElseIf b == 7
		Nights.Thumb = 0
		ThumbRef.DisableNoWait()
	EndIf
EndFunction

Function Mark()
	int p = Main.Things.ChoosePart()
	If p == -1
		Debug.Notification("She points at the bench, and then at your empty hands.")
	ElseIf p >= 0
		Nights.Mark = p
		Folk.Who(3).Clang()
		Debug.Notification("\"Who trued this, a baker? Leave it with me.\" One. Two. Three. Four.")
	EndIf
EndFunction

Function LeaveRed(TM_HomePress akIt)
	If RedLeft
		Debug.Notification("It is where you left it, turned so the label can be read from below.")
		Return
	EndIf
	int i = 0
	While i < Wines.Length
		If PlayerRef.GetItemCount(Wines[i]) > 0
			PlayerRef.RemoveItem(Wines[i], 1, True)
			RedLeft = True
			Main.SndCup.Play(akIt)
			Sw.Set("Bottle", True)
			Debug.Notification("One bottle, on the sill, as agreed.")
			Return
		EndIf
		i += 1
	EndWhile
	Debug.Notification("A sill, a hand deep, with a ring worn in it by sixty-one bottles. It would like something red.")
EndFunction

Function LiftLid(TM_HomePress akIt)
	If Folk.Asleep(5)
		Folk.Who(5).Drowsy()
	EndIf
	If !LidOffWell
		LidOffWell = True
		Night.LidScrape.Play(akIt)
		Main.Hands.Thump()
		DressRest()
		If Folk.Home(5)
			Debug.Notification("The lid is off. Something below is pleased about it.")
		EndIf
	EndIf
EndFunction

; ---------------------------------------------------------------- house candles. Toys: no rules attached

bool Function CandleThere(int i)
	If i == 1
		Return Room[1] == 2
	ElseIf i == 2
		Return Folk.Done(2) >= 4 && Room[1] == 2
	ElseIf i == 3
		Return Room[0] == 2
	ElseIf i == 4
		Return Room[2] == 2
	ElseIf i == 0 || i == 5
		Return Folk.Home(2)
	EndIf
	Return Sw.IsOn("order")
EndFunction

Function TouchCandle(int i)
	int bit = Math.LeftShift(1, i)
	bool burning = Math.LogicalAnd(HouseLit, bit) != 0
	If burning
		HouseLit -= bit
		Main.Candles[0].PinchSound.Play(PlayerRef)
	Else
		HouseLit += bit
		Main.Candles[0].LightSound.Play(PlayerRef)
	EndIf
	Sw.Set("HF" + i, !burning)
	Main.Hands.Tick()
EndFunction

; ---------------------------------------------------------------- papers

Function Read(int aiWhich)
	If aiWhich == 1
		LetterRead = True
	EndIf
EndFunction

; Never a condition of anything.
Function Pen(int i)
	If i == 1
		If !Folk.Signed(1)
			int b = PenMenu[0].Show()
			If b == 0
				SndPen.Play(PlayerRef)
				Folk.Sign(1)
				Folk.Who(1).Say(8, 3)
				Folk.Who(1).Queue(4)
			ElseIf b == 1 || b == 2
				Clause()
			EndIf
		Else
			int c = PenMenu[1].Show()
			If c == 0 || c == 1
				Clause()
			EndIf
		EndIf
	ElseIf i == 2
		If PenMenu[2].Show() == 0
			SndPen.Play(PlayerRef)
			Folk.Sign(2)
			Debug.Notification("Your name goes down. Somewhere, a flame leans in to look at it.")
		EndIf
	ElseIf i == 4
		If PenMenu[3].Show() == 0
			SndPen.Play(PlayerRef)
			Folk.Sign(4)
			Debug.Notification("One line, signed. An invitation, done as a tenancy.")
		EndIf
	ElseIf i == 3
		TakeInvoice()
	EndIf
	Dress()
EndFunction

; Struck out, she shows what is underneath. Written back in, she puts it on again.
Function Clause()
	NineStruck = !NineStruck
	SndPen.Play(PlayerRef)
	Folk.Seeming(NineStruck)
EndFunction

Function TakeInvoice()
	If Bill >= 2
		Return
	EndIf
	If PlayerRef.GetItemCount(Invoice) == 0
		PlayerRef.AddItem(Invoice, 1, True)
		SndPage.Play(PlayerRef)
		Debug.Notification("You take it down. It has been up so long the wall is a different color behind it.")
	EndIf
	Bill = 1
EndFunction

; His lordship's ledge. Terms were on completion.
bool Function Offer()
	If Bill < 2 && PlayerRef.GetItemCount(Invoice) > 0
		If PlayerRef.GetItemCount(Main.Gold) < 9
			Debug.Notification("Nine septims, it says. You count what you have, and then count it again.")
			Return True
		EndIf
		PlayerRef.RemoveItem(Main.Gold, 9, True)
		PlayerRef.RemoveItem(Invoice, PlayerRef.GetItemCount(Invoice), True)
		Bill = 2
		Main.SndCup.Play(Main.OfferSpot)
		Debug.Notification("One invoice, nine septims. The stone behind the ledge goes very quiet.")
		Return True
	EndIf
	Return False
EndFunction

; ---------------------------------------------------------------- what is left behind by the refactored

Function OnMoment(int aiWho, int aiWhich, int aiChoice)
	If aiWho == 0
		If aiWhich == 0
			Word = 1
		ElseIf aiWhich == 3
			Word = 2 + aiChoice
		EndIf
	ElseIf aiWho == 1 && aiWhich == 0
		FiveStruck = True
	ElseIf aiWho == 2 && aiWhich == 3
		HouseLit = Math.LogicalOr(HouseLit, 4)
	ElseIf aiWho == 3 && aiWhich == 1
		KnockerUp = True
		Due(8)
	ElseIf aiWho == 4 && aiWhich == 3
		Folk.Sign(4)
	EndIf
	Dress()
EndFunction

; ---------------------------------------------------------------- wishing

; Before the candle's own box opens: which of the new buttons should be there.
Function AskWish()
	HomeG.SetValueInt((Step >= 3) as int)
	SkyG.SetValueInt((Setup_() && Room[5] == 2 && !PlayerRef.IsInInterior()) as int)
EndFunction

bool Function Setup_()
	If !Room
		Setup()
	EndIf
	Return True
EndFunction

; Everything the old wish refuses has already been refused by the time this is asked.
Function WishHome()
	CanGoBack = True
	If Night.Phase != 0 || Main.LordPending
		Main.Walk.Go(Main.Arrive, 1)
		Return
	EndIf
	If Coming
		; once is enough
		Return
	EndIf
	Coming = True
	If Step >= 3 && !DawnBusy && Utility.GetCurrentGameTime() - LastDawn >= 0.333
		; a new day has to be laid out first, and that takes a breath or two
		Debug.Notification("The candle dips. It has heard you.")
	EndIf
	Dawn(False)
	Unbolt()
	Folk.Settle()
	Tell(1, 0.0)
	Main.Walk.Go(HomeSpot, 1)
	Coming = False
EndFunction

; Wishing on the house side of the curtain.
Function WishInside()
	If !InWing() || Night.Phase != 0 || Main.Walk.Moving || Handy[1].Wished() || !CanGoBack
		Return
	EndIf
	If WishBackMenu.Show() == 0
		CanGoBack = False
		Main.Walk.Go(Main.ReturnSpot, 2)
	EndIf
EndFunction

; A ribbon in his pack and one of the staff in front of him.
bool Function TieOn(TM_Sleeper akWho)
	If PlayerRef.GetItemCount(Ribbon) == 0
		Return False
	EndIf
	If akWho.Who == 1
		Debug.Notification("Not him. He has his own way.")
		Return False
	EndIf
	If RibbonMenu.Show() != 0
		Return False
	EndIf
	PlayerRef.RemoveItem(Ribbon, 1, True)
	Nights.RibbonOn = akWho.Who
	Nights.SndSnip.Play(akWho.GetReference())
	Main.Hands.Tick()
	Debug.Notification("It is tied so that you'd have to know it was there.")
	Return True
EndFunction

; Which number a room of its own has in its things: a thing of the third room's says 300 and something.
int Function PlaceOf(TM_Annex akRoom)
	Return Annex.Find(akRoom) + 1
EndFunction

; Those who work for the residents, if there are any.
TM_Household Function Servants()
	int k = Annex.Length
	While k > 0
		k -= 1
		TM_Household it = Annex[k] as TM_Household
		If it
			Return it
		EndIf
	EndWhile
	Return None
EndFunction

; ---------------------------------------------------------------- the bug-report power

Function Bug()
	int b = BugMenu.Show()
	bool looks_ = b >= 0 && b < 3
	TM_Resident who = Folk.Nearest(looks_)
	; somebody three rooms away isn't the one he means
	float toWho = 99999.0
	float toNear = 99999.0
	If looks_ && who
		toWho = PlayerRef.GetDistance(who.Figure(True))
	EndIf
	TM_Servant near = None
	If b == 2 && Servants()
		near = Servants().Nearest()
		If near
			toNear = PlayerRef.GetDistance(near.Body)
		EndIf
	EndIf
	If looks_ && toWho > 1000.0 && toNear > 1000.0
		Debug.Notification("Nobody is near enough.")
	ElseIf looks_ && b != 1 && toWho <= toNear && who.Hidden_ && !who.Watching()
		Debug.Notification("She is only carved stone just now. Ask again when she is up.")
	ElseIf b == 0
		who.NextFace()
		Debug.Notification(who.FaceCount())
	ElseIf b == 1
		who.Plain = !who.Plain
		who.Dress()
		If who.Hidden_
			; on watch she is either herself or the carving, and plainer means the carving. It stays where it is
			Folk.Guard.Stand(True, True, Folk.Guard.At_())
		EndIf
	ElseIf b == 2
		bool other = False
		bool mine = False
		If toNear < toWho
			other = near.NextOutfit()
		Else
			mine = True
			other = who.NextOutfit()
		EndIf
		If !other && !mine
			Debug.Notification("There is nothing else in her wardrobe. The log says what was looked for.")
			Folk.Closet.Report()
		ElseIf !other && Folk.Closet.OtherFace(who.Who, who.Face)
			Debug.Notification("What else there is doesn't fit this face. Another face may wear it.")
		ElseIf !other
			Debug.Notification("There is nothing else in her wardrobe. The log says what was looked for.")
			Folk.Closet.Report()
		EndIf
	ElseIf b == 3
		PlayerRef.AddItem(DoorKey, 1, False)
	ElseIf b == 4
		If Step == 1
			Step = 2
		EndIf
		If Step < 3 && Main.Stage >= 100
			Step = 3
			Keys = 1
		EndIf
		Dawn(True)
	ElseIf b == 5
		Folk.Everyone()
	ElseIf b == 6 && who
		who.MomentDawn = -1
		If who.Moment == 0
			who.BeginMoment()
		Else
			who.TurnMoment()
		EndIf
	ElseIf b == 7
		Settings()
	EndIf
EndFunction

; How he wants the house: what moves by itself, how much it haunts, and whether they have voices. Any bell pull asks this, too.
Function Settings()
	int b = MagicMenu.Show()
	If b == 0
		Castle.Calm()
	ElseIf b > 0 && b < 4
		Haunt.SetMuch(b - 1)
	ElseIf b == 4
		Main.Voice.Switch()
	ElseIf b == 5
		b = HandyMenu.Show()
		If b >= 0 && b < Handy.Length
			Handy[b].Flip()
		EndIf
	EndIf
EndFunction

; ---------------------------------------------------------------- the supper

Function TrySupper()
	If Folk.AtTable() || Folk.AnyMoment() || !InWing() || PlayerRef.GetDistance(HomeSpot) > 1400.0
		Return
	EndIf
	If !Folk.Open(SeenSeats) && !Folk.AnyNear()
		Folk.ToTable()
	EndIf
EndFunction

Function BeginSupper()
	If Folk.AllSit()
		Supper = 2
		Folk.Supper()
	ElseIf MayFall(True)
		; some of them are still on their feet. The candles dip, and when they are up again everybody sits
		Calling = False
		Fall(2)
	Else
		; somebody is in the middle of something. As long as he sits there, it only has to wait for that
		Calling = True
		Called = 0
	EndIf
EndFunction

Function SupperOver()
	Supper = 3
	Due(13)
	SndPage.Play(PlayerRef)
	Dress()
	Folk.Settle()
	Debug.Notification("There is a new paper by the door.")
EndFunction
