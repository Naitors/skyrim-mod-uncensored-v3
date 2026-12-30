Scriptname TM_Main extends Quest
{The story, the counters, and everything the Warden presses that isn't a candle.}

Actor Property PlayerRef Auto
TM_Night Property Night Auto
TM_Things Property Things Auto
TM_Hands Property Hands Auto
TM_Walk Property Walk Auto
TM_Health Property Health Auto
TM_Voice Property Voice Auto
TM_OStim Property Scenes Auto
TM_Extras Property Extras Auto
TM_Candle[] Property Candles Auto
{All nine. The first seven are the ones that count.}
float[] Property CandleX Auto
float[] Property CandleY Auto
float[] Property CandleZ Auto
{Height of each wick.}

; ---- getting here and leaving
Cell Property Barrow Auto
Book Property Letter Auto
Light Property WardensCandle Auto
Quest Property WICourier Auto
Quest Property MQ101 Auto
Keyword[] Property SettledPlaces Auto
Location[] Property NoLeaving Auto
Keyword Property JailKeyword Auto
Message Property WishMenu Auto
{"Wish to be at work" / "Only the light"}
ObjectReference Property ReturnSpot Auto
ObjectReference Property Arrive Auto

; ---- the door
ObjectReference Property DoorL Auto
ObjectReference Property DoorR Auto
ObjectReference Property DoorBlock Auto
ObjectReference Property WindShut Auto
ObjectReference Property WindOpen Auto
ObjectReference Property DoorSpot Auto
Sound Property DoorOpenSound Auto
Sound Property DoorShutSound Auto
float Property DoorTravel = 101.0 Auto

; ---- things with a place
ObjectReference Property CupShown Auto
ObjectReference Property BowlShown Auto
ObjectReference Property Flowers Auto
ObjectReference Property VisitNote Auto
ObjectReference Property WagesBox Auto
ObjectReference Property HatStore Auto
ObjectReference Property JournalSpot Auto
ObjectReference Property SecondCandle Auto
ObjectReference[] Property Blades Auto
{One sword, forged three times. The one that suits his level is the one that is there.}
ObjectReference[] Property LanternLights Auto
ObjectReference[] Property Lanterns Auto
ObjectReference[] Property RackHats Auto
ObjectReference[] Property Breaths Auto
{Faint, clear, unmistakable.}
ObjectReference[] Property Tones Auto
ObjectReference[] Property Ledgers Auto
ObjectReference[] Property Tablets Auto
MiscObject Property Gold Auto
Potion Property Soup Auto
Potion Property Sweetroll Auto
ObjectReference Property OfferSpot Auto

; ---- books that are chosen, never written
Book[] Property JournalOne Auto
Book[] Property JournalTwo Auto
Book[] Property JournalThree Auto
Book Property JournalFour Auto
Book Property KetilLetter Auto

; ---- messages
Message Property SignText Auto
Message Property GoatText Auto
Message Property SlabText Auto
Message Property KettleMenu Auto
Message Property HatMenu Auto
Message Property GiveCandleMenu Auto

Faction Property AwakeFaction Auto
Spell[] Property HatSpells Auto
Spell Property Courtesy Auto
Keyword Property KwHelmet Auto
Keyword Property KwHat Auto
FormList Property Kit Auto
{Everything anybody here is meant to own.}
Keyword Property KwHeavy Auto
GlobalVariable Property StageG Auto
MusicType Property Stillness Auto
{A piece of music that is nothing at all.}

Sound Property SndTorchOut Auto
Sound Property SndYelp Auto
Sound Property SndCreak Auto
Sound Property SndGutter Auto
Sound Property SndCup Auto
Sound Property SndPour Auto
Sound Property SndHang Auto
Sound Property SndSigh Auto

; ---- the story so far
; 0 nothing yet, 10 letter sent, 20 been here, 30 read the Ledger, 40 knows the trick, 50 first night won,
; 60 second, 70 the visitor has been, 80 third, 85 first half of the fourth, 90 his lordship is back in bed, 100 done
int Property Stage = 0 Auto Hidden
int Property Ending = 0 Auto Hidden
{1 he lies in the empty niche, 2 he has his job back, 3 he was shown out}
int Property Count = 0 Auto Hidden
int Property Hook = 1 Auto Hidden
int Property HatNow = 0 Auto Hidden
int Property HatBits = 0 Auto Hidden
int Property Tries = 0 Auto Hidden
int Property WhyLost = 0 Auto Hidden
int Property ThaneRebuilds = 0 Auto Hidden
int Property ChoresDone = 0 Auto Hidden
int Property Feared = 0 Auto Hidden
int Property Tidy = 0 Auto Hidden
int Property Kind = 0 Auto Hidden
int Property GoatPats = 0 Auto Hidden
int Property KetilTally = 0 Auto Hidden
bool Property BaitSet = False Auto Hidden
bool Property SoupSet = False Auto Hidden
bool Property DoorOpen = False Auto Hidden
bool Property LordPending = False Auto Hidden
bool Property WavePending = False Auto Hidden
bool Property Offered = False Auto Hidden
bool Property AllLitAhead = False Auto Hidden
bool Property KetilHired = False Auto Hidden
int Property Goal = 0 Auto Hidden
bool Setting = False
bool DidLight = False
bool DidPinch = False
bool DidRelight = False
bool ChainWarned = False
bool ShowOutWarned = False
bool Started = False
bool Inside = False
bool Property VeraOut = False Auto Hidden
bool Property VesnaOut = False Auto Hidden

; ================================================================ beginning

Event OnInit()
	; the quest starts with the game. Everything else waits until the traveler is somewhere a courier would go.
	If !Started
		Started = True
		Night.Setup()
		Things.Setup()
		Recount()
		RegisterForSingleUpdateGameTime(48.0)
	EndIf
EndEvent

; Called when the traveler changes places. This is the only thing the mod does outside its own walls.
Function OnTravel(Location akNew)
	If InBarrow()
		If !Inside
			Enter()
		Else
			PickUp()
		EndIf
	EndIf
	If Inside && !InBarrow()
		Leave()
	EndIf
	If Stage == 0 && akNew && PastTheStart()
		int i = 0
		While i < SettledPlaces.Length
			If akNew.HasKeyword(SettledPlaces[i])
				SendLetter()
				Return
			EndIf
			i += 1
		EndWhile
	EndIf
EndFunction

bool Function PastTheStart()
	; the ordinary beginning, or any mod that replaces it
	Return MQ101.IsCompleted() || MQ101.GetStage() >= 900 || !MQ101.IsRunning() || PlayerRef.GetLevel() > 2
EndFunction

Function SendLetter()
	If Stage != 0
		Return
	EndIf
	SetTale(10)
	(WICourier as WICourierScript).addItemToContainer(Letter, 1)
	(WICourier as WICourierScript).addItemToContainer(WardensCandle, 1)
	; and if he never turns up, for whatever reason
	RegisterForSingleUpdateGameTime(48.0)
EndFunction

Event OnUpdateGameTime()
	If Stage > 10
		If Stage >= 100 && !KetilHired && KetilTally == 0
			KetilTally = 1
			(WICourier as WICourierScript).addItemToContainer(KetilLetter, 1)
		EndIf
		Return
	EndIf
	If PlayerRef.GetItemCount(WardensCandle) > 0
		Return
	EndIf
	If !PastTheStart() || PlayerRef.IsInCombat()
		RegisterForSingleUpdateGameTime(6.0)
		Return
	EndIf
	HandLetter()
EndEvent

Function HandLetter()
	If Stage == 0
		SetTale(10)
	EndIf
	If PlayerRef.GetItemCount(Letter) == 0
		PlayerRef.AddItem(Letter, 1, True)
	EndIf
	If PlayerRef.GetItemCount(WardensCandle) == 0
		PlayerRef.AddItem(WardensCandle, 1, True)
	EndIf
	SetGoal(10)
	Debug.Notification("There's a sealed letter in your pack. You don't remember packing it.")
EndFunction

Function SetTale(int aiStage)
	If aiStage > Stage
		Stage = aiStage
		StageG.SetValueInt(aiStage)
		If aiStage > GetStage()
			SetStage(aiStage)
		EndIf
	EndIf
EndFunction

Function SetGoal(int aiGoal)
	If Goal == aiGoal
		Return
	EndIf
	If Goal > 0
		SetObjectiveCompleted(Goal, True)
	EndIf
	Goal = aiGoal
	If aiGoal > 0
		SetObjectiveCompleted(aiGoal, False)
		SetObjectiveDisplayed(aiGoal, True, True)
	EndIf
EndFunction

; ================================================================ travel

bool Function InBarrow()
	Return PlayerRef.GetParentCell() == Barrow
EndFunction

; Nothing of ours may start while this is true.
bool Function Occupied()
	Return Scenes.Running() || PlayerRef.GetCurrentScene() != None
EndFunction

; The candle has just been taken in hand.
Function Wish()
	If Stage < 10
		HandLetter()
	ElseIf Goal == 0 && Stage < 20
		; only for as long as it is something new
		SetGoal(10)
	EndIf
	If Occupied() || Walk.Moving
		Return
	EndIf
	TM_Home h = TM_Home.Get()
	If InBarrow()
		If h
			h.WishInside()
		EndIf
		Return
	EndIf
	If h
		h.AskWish()
	EndIf
	int b = WishMenu.Show()
	If b != 0 && b != 2 && b != 3
		Return
	EndIf
	If PlayerRef.IsInCombat()
		Debug.Notification("It won't come steady. Not while someone is trying to kill you.")
	ElseIf !MayLeaveHere()
		Debug.Notification("The flame leans, and thinks better of it. Not from here.")
	ElseIf b == 3
		If h
			h.Places.Remember()
		EndIf
	Else
		ReturnSpot.MoveTo(PlayerRef)
		If b == 2 && h
			h.WishHome()
		Else
			Walk.Go(Arrive, 1)
		EndIf
	EndIf
EndFunction

bool Function MayLeaveHere()
	If !Game.IsMovementControlsEnabled() || !Game.IsActivateControlsEnabled() || !Game.IsMenuControlsEnabled()
		Return False
	EndIf
	If PlayerRef.IsOnMount() || PlayerRef.GetSitState() != 0
		Return False
	EndIf
	Location here = PlayerRef.GetCurrentLocation()
	If here
		If here.HasKeyword(JailKeyword)
			Return False
		EndIf
		int i = 0
		While i < NoLeaving.Length
			If here == NoLeaving[i] || NoLeaving[i].IsChild(here)
				Return False
			EndIf
			i += 1
		EndWhile
	EndIf
	Return True
EndFunction

; Called by TM_Walk once the fade has done its work.
Function Arrived(int aiHow)
	If aiHow == 1
		If !Inside
			Enter()
		EndIf
	ElseIf aiHow == 2 && Inside
		Leave()
	ElseIf aiHow == 3
		TM_Home.Get().Folk.InTheMorning()
	ElseIf aiHow == 4
		If Inside
			Leave()
		EndIf
		TM_Home.Get().Places.Arrived()
	EndIf
EndFunction

Function Enter()
	Inside = True
	Health.Check()
	Recount()
	Hands.Begin()
	If Stage < 20
		SetTale(20)
		; candles one to three are out. Somebody has been away.
		AllCandles(8 + 16 + 32 + 64)
		int i = 0
		While i < 7
			Night.Staff[i].Restore(CandleLit(Night.Staff[i].CandleNumber))
			i += 1
		EndWhile
		ShowLedger(0)
		SetGoal(20)
	EndIf
	Night.Staff[0].BowTowards(PlayerRef, Stage == 20)
	PickUp()
	If Stage == 60
		; the bell that rings itself, if it was missed the first time
		RegisterForSingleUpdate(70.0)
	EndIf
	Extras.Enter()
	TM_Home h = TM_Home.Get()
	If h
		h.Entered()
	EndIf
EndFunction

; Whatever was left halfway when the Warden walked out.
Function PickUp()
	If Night.Phase != 0
		Return
	EndIf
	If LordPending
		LordPending = False
		WavePending = False
		Resume(6)
	ElseIf WavePending
		WavePending = False
		If Stage == 85
			Resume(9)
		EndIf
	EndIf
EndFunction

Function Resume(int aiPhase)
	Night.Resume(aiPhase)
EndFunction

Function Leave()
	Inside = False
	Hands.End()
	Extras.Leave()
	; the light outside is nobody's business here
	TM_Home.Get().Haunt.Step(True)
EndFunction

; ================================================================ candles

bool Function CandleLit(int aiNumber)
	Return Candles[aiNumber - 1].Lit
EndFunction

int Function CandleBits()
	int bits = 0
	int bit = 1
	int i = 0
	While i < 9
		If Candles[i].Lit
			bits += bit
		EndIf
		bit = bit * 2
		i += 1
	EndWhile
	Return bits
EndFunction

; Light and put out candles to match, without anyone having done it.
Function AllCandles(int aiBits)
	Setting = True
	int bit = 1
	int i = 0
	While i < 7
		Candles[i].SetLit(Math.LogicalAnd(aiBits, bit) != 0, 0)
		bit = bit * 2
		i += 1
	EndWhile
	Setting = False
	Recount()
EndFunction

; For the bug-report power: light this many, put out the rest, and let everybody notice.
Function Everyone(int aiHowMany)
	int i = 6
	While i >= 0
		Candles[i].SetLit(i > 6 - aiHowMany, 4)
		i -= 1
	EndWhile
EndFunction

Function Recount()
	int n = 0
	int i = 0
	While i < 7
		If Candles[i].Lit
			n += 1
		EndIf
		i += 1
	EndWhile
	Count = n
	Breathe()
EndFunction

; Silent at seven to four, faint at three, clear at two, unmistakable at one.
Function Breathe()
	int level = -1
	If Night.Phase < 5 && Stage >= 20
		If Count == 3
			level = 0
		ElseIf Count == 2
			level = 1
		ElseIf Count <= 1
			level = 2
		EndIf
	EndIf
	int i = 0
	While i < 3
		If i == level
			Breaths[i].EnableNoWait()
		Else
			Breaths[i].DisableNoWait()
		EndIf
		i += 1
	EndWhile
EndFunction

Function OnCandle(TM_Candle akCandle, int aiWho)
	If Setting
		Return
	EndIf
	Recount()
	If akCandle.Number == 8
		If akCandle.Lit && Stage == 90
			Night.OldMan.LieDown()
		EndIf
		Return
	EndIf
	int i = 0
	While i < 7
		If Night.Staff[i].CandleNumber == akCandle.Number
			Night.Staff[i].Candle(akCandle.Lit)
		EndIf
		i += 1
	EndWhile
	Night.OnCandle(akCandle, aiWho)
	If aiWho == 1 && Stage == 30
		Lesson(akCandle)
	EndIf
	If Count == 0 && !akCandle.Lit && (Night.Quiet() || Night.Phase == 7)
		NeverNone()
	EndIf
EndFunction

; The first ten minutes. Any order will do.
Function Lesson(TM_Candle akCandle)
	If akCandle.Number == 4
		If !akCandle.Lit
			DidPinch = True
			SetGoal(36)
		ElseIf DidPinch
			DidRelight = True
		EndIf
	EndIf
	If Candles[0].Lit && Candles[1].Lit && Candles[2].Lit
		DidLight = True
	EndIf
	If DidLight && DidRelight
		SetTale(40)
		Things.Stock(1)
		If AnyPartSet()
			SetGoal(45)
		Else
			SetGoal(40)
		EndIf
	ElseIf DidLight && !DidPinch
		SetGoal(35)
	ElseIf DidRelight
		SetGoal(30)
	EndIf
EndFunction

bool Function AnyPartSet()
	int i = 0
	While i < 5
		If Night.Sockets[i].Part >= 0
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Function OnPartSet()
	If Goal == 40
		SetGoal(45)
	EndIf
EndFunction

; One is a number. Never none.
bool Function MayPinch(TM_Candle akCandle)
	If Walk.Moving || Night.Phase == 4 || Night.Phase == 5 || Night.Phase == 10
		Return False
	EndIf
	If akCandle.Number == 8
		If Ending == 1
			Debug.Notification("Leave it. It's his.")
			Return False
		EndIf
		Return True
	EndIf
	If Count <= 1 && (Night.Quiet() || Night.Phase == 7)
		Debug.Notification("One is a number. Your fingers stop on their own.")
		Return False
	EndIf
	Return True
EndFunction

bool Function MayLight(TM_Candle akCandle)
	If Walk.Moving || Night.Phase == 4 || Night.Phase == 5
		Return False
	EndIf
	If Night.Phase == 8 && Night.Settled()
		Debug.Notification("The wick is wet with snow. It won't take.")
		Return False
	EndIf
	If akCandle.Number == 8 && Stage < 90
		Debug.Notification("The wick has never been burned. It isn't yours to start.")
		Return False
	EndIf
	Return True
EndFunction

Function TouchNinth()
	Debug.Notification("It bends away from your fingers and stands up again.")
	SndSigh.Play(Candles[8])
	Hands.Tick()
EndFunction

; Walk by candlelight: from a lit candle to the next lit one along.
Function WalkFrom(TM_Candle akCandle)
	If Walk.Moving || Occupied() || Night.Phase == 4 || Night.Phase == 5
		Return
	EndIf
	If !akCandle.Lit
		Debug.Notification("It's cold. There's nothing here to walk by.")
		Return
	EndIf
	If !HoldingCandle()
		Debug.Notification("You'd need the other end of it: the candle in your hand.")
		Return
	EndIf
	int n = akCandle.Number
	int goes = 0
	While goes < 7
		n += 1
		If n > 8
			n = 1
		EndIf
		If n != akCandle.Number && Candles[n - 1].Lit
			Walk.Go(Candles[n - 1].StandSpot, 0)
			Return
		EndIf
		goes += 1
	EndWhile
	Debug.Notification("No other light to walk to.")
EndFunction

bool Function HoldingCandle()
	Return PlayerRef.IsEquipped(WardensCandle) || PlayerRef.GetEquippedItemType(0) == 11
EndFunction

; ================================================================ pressing things

Function Press(int aiKind, int aiExtra, ObjectReference akWhat)
	If Occupied() || Walk.Moving
		Return
	EndIf
	If aiKind == 1
		PressDoor()
	ElseIf aiKind == 2
		Hands.Tick()
		Night.Chain()
	ElseIf aiKind == 3
		If Things.PlaceOf(5) == 2 || Things.Carried(5)
			SkullBack()
		ElseIf Night.Staff[1].Mode == 5
			Debug.Notification("It wants his head. That will be on the bench across the hall.")
		Else
			Debug.Notification("Worn to the shape of one particular skull.")
		EndIf
	ElseIf aiKind == 4
		PressPedestal()
	ElseIf aiKind == 5
		If !SoupSet && Things.Carried(7)
			SetSoup()
		ElseIf SoupSet
			Debug.Notification("Still warm. She hasn't touched it. She never does.")
		Else
			Debug.Notification("A clean ring on the stone, the size of a bowl.")
		EndIf
	ElseIf aiKind == 6
		PressKettle()
	ElseIf aiKind == 7
		PressOffering()
	ElseIf aiKind == 8
		PressHooks()
	ElseIf aiKind == 9
		SignText.Show()
	ElseIf aiKind == 10
		PressRack()
	ElseIf aiKind == 11
		GoatPats += 1
		GoatText.Show()
	ElseIf aiKind == 12
		SlabText.Show()
	ElseIf aiKind == 13
		Extras.PressDice()
	EndIf
EndFunction

Function PressDoor()
	If DoorOpen
		If Night.Quiet()
			ShutDoor()
			ChoresDone += 1
			Hands.Thump()
		Else
			Debug.Notification("Leave it. Let them find it open on the way out.")
		EndIf
	ElseIf !Night.Quiet()
		Debug.Notification("Not while there are people in.")
	ElseIf ReturnSpot.GetParentCell() == Barrow || !ReturnSpot.GetParentCell() && !ReturnSpot.GetWorldSpace()
		Debug.Notification("Nothing out there but weather. You'd rather leave the way you came.")
	Else
		Walk.Go(ReturnSpot, 2)
	EndIf
EndFunction

Function OpenDoor()
	If !DoorOpen
		DoorOpen = True
		DoorOpenSound.Play(DoorSpot)
		DoorL.TranslateTo(-49.0 - DoorTravel, DoorL.GetPositionY(), 0.0, 0.0, 0.0, 0.0, 55.0)
		DoorR.TranslateTo(49.0 + DoorTravel, DoorR.GetPositionY(), 0.0, 0.0, 0.0, 180.0, 55.0)
		DoorBlock.DisableNoWait()
		WindOpen.EnableNoWait()
		WindShut.DisableNoWait()
	EndIf
EndFunction

Function ShutDoor()
	If DoorOpen
		DoorOpen = False
		DoorShutSound.Play(DoorSpot)
		DoorL.TranslateTo(-49.0, DoorL.GetPositionY(), 0.0, 0.0, 0.0, 0.0, 55.0)
		DoorR.TranslateTo(49.0, DoorR.GetPositionY(), 0.0, 0.0, 0.0, 180.0, 55.0)
		DoorBlock.EnableNoWait()
		WindShut.EnableNoWait()
		WindOpen.DisableNoWait()
	EndIf
EndFunction

Function PressPedestal()
	If BaitSet
		If Night.Quiet()
			BaitSet = False
			CupShown.DisableNoWait()
			Things.Give(6)
		EndIf
	ElseIf Things.Carried(6)
		SetBait()
	Else
		Debug.Notification("Bare stone. It looks like it's waiting for something bright.")
	EndIf
EndFunction

Function SetBait()
	Things.Spend(6)
	BaitSet = True
	CupShown.EnableNoWait()
	SndCup.Play(CupShown)
	ChoresDone += 1
EndFunction

Function SetSoup()
	Things.Spend(7)
	SoupSet = True
	BowlShown.EnableNoWait()
	SndCup.Play(BowlShown)
	ChoresDone += 1
	Kind += 1
EndFunction

Function RestoreOfferings(bool abBait, bool abSoup)
	If BaitSet != abBait
		BaitSet = abBait
		If abBait
			Things.Spend(6)
			CupShown.EnableNoWait()
		Else
			CupShown.DisableNoWait()
			Things.PutHome(6)
		EndIf
	EndIf
	If SoupSet != abSoup
		SoupSet = abSoup
		If abSoup
			Things.Spend(7)
			BowlShown.EnableNoWait()
		Else
			BowlShown.DisableNoWait()
			Things.Remove(7)
		EndIf
	EndIf
	Things.Stock(PartsFor())
EndFunction

Function PressKettle()
	TM_Home h = TM_Home.Get()
	If h
		h.AskKettle()
	EndIf
	int b = KettleMenu.Show()
	If b == 3 && h
		h.TakeKey()
	ElseIf b == 0
		If SoupSet || Things.Carried(7)
			Debug.Notification("One bowl is plenty. She doesn't eat it.")
		Else
			SndPour.Play(PlayerRef)
			Things.Give(7)
		EndIf
	ElseIf b == 1
		SndPour.Play(PlayerRef)
		PlayerRef.AddItem(Soup, 1, False)
	EndIf
EndFunction

Function PressOffering()
	TM_Home h = TM_Home.Get()
	If h && h.Offer()
		Return
	EndIf
	If !Offered && PlayerRef.GetItemCount(Sweetroll) > 0
		Offered = True
		PlayerRef.RemoveItem(Sweetroll, 1, True)
		OfferSpot.EnableNoWait()
		SndCup.Play(OfferSpot)
		If Stage >= 90
			ShowTablet()
		EndIf
	ElseIf Offered
		Debug.Notification("Nobody has taken it. It has been moved slightly to the left.")
	Else
		Debug.Notification("For offerings. There are crumbs, very old ones, of something sweet.")
	EndIf
EndFunction

Function PressHooks()
	If !Night.Quiet()
		Return
	EndIf
	Hook = (Hook + 1) % 3
	int i = 0
	While i < 3
		If i == Hook
			Lanterns[i].EnableNoWait()
			LanternLights[i].EnableNoWait()
		Else
			Lanterns[i].DisableNoWait()
			LanternLights[i].DisableNoWait()
		EndIf
		i += 1
	EndWhile
	SndHang.Play(Lanterns[Hook])
	If Hook == 0
		Debug.Notification("The tag on this hook says: felt.")
	ElseIf Hook == 1
		Debug.Notification("The tag on this hook says: wool.")
	Else
		Debug.Notification("The tag on this hook says: iron.")
	EndIf
	If Stage >= 40
		Things.Stock(PartsFor())
	EndIf
EndFunction

; ---- hats

Function PressStaff(TM_Sleeper akWho)
	If !Occupied() && Night.Quiet()
		TM_Home h = TM_Home.Get()
		If h && h.TieOn(akWho)
			Return
		EndIf
	EndIf
	If akWho.Who != 0 || Occupied() || !Night.Quiet()
		Return
	EndIf
	Form hat = FindHat()
	If !hat
		akWho.BowTowards(PlayerRef, False)
		Return
	EndIf
	Debug.Notification("It would be your " + hat.GetName() + ".")
	If HatMenu.Show() == 0
		int look = 2
		If hat.HasKeyword(KwHeavy)
			look = 0
		ElseIf hat.HasKeyword(KwHelmet)
			look = 1
		EndIf
		PlayerRef.RemoveItem(hat, 1, True, HatStore)
		int bit = Math.LeftShift(1, look)
		If Math.LogicalAnd(HatBits, bit) == 0
			HatBits += bit
		EndIf
		Kind += 2
		WearHat(look + 1)
	EndIf
	akWho.BowTowards(PlayerRef, True)
EndFunction

; The first hat in the pack that isn't on the Warden's head and isn't a favorite. Failing that, the one that is: he is told which before he is asked.
Form Function FindHat()
	int n = PlayerRef.GetNumItems()
	If n > 400
		n = 400
	EndIf
	int i = 0
	While i < n
		Form f = PlayerRef.GetNthForm(i)
		If f as Armor && IsHat(f) && !PlayerRef.IsEquipped(f) && !Game.IsObjectFavorited(f)
			Return f
		EndIf
		i += 1
	EndWhile
	Form worn = PlayerRef.GetWornForm(2)
	If !worn
		worn = PlayerRef.GetWornForm(4096)
	EndIf
	If IsHat(worn)
		Return worn
	EndIf
	Return None
EndFunction

bool Function IsHat(Form akWhat)
	Return akWhat && (akWhat.HasKeyword(KwHelmet) || akWhat.HasKeyword(KwHat))
EndFunction

Function WearHat(int aiHat)
	Actor him = Night.Staff[0].GetActorReference()
	int i = 0
	While i < 3
		him.RemoveSpell(HatSpells[i])
		If i + 1 != aiHat && Math.LogicalAnd(HatBits, Math.LeftShift(1, i)) != 0
			RackHats[i].EnableNoWait()
		Else
			RackHats[i].DisableNoWait()
		EndIf
		i += 1
	EndWhile
	HatNow = aiHat
	If aiHat > 0
		him.AddSpell(HatSpells[aiHat - 1], False)
	EndIf
EndFunction

; He keeps every hat he's given, and he is fair about it.
Function Hats()
	If HatBits == 0
		Return
	EndIf
	int h = HatNow
	int goes = 0
	While goes < 3
		h = h % 3 + 1
		If Math.LogicalAnd(HatBits, Math.LeftShift(1, h - 1)) != 0
			WearHat(h)
			Return
		EndIf
		goes += 1
	EndWhile
EndFunction

Function PressRack()
	If HatBits == 0
		Debug.Notification("Three pegs, polished. Nothing has ever hung on them.")
	ElseIf HatBits == 7
		Debug.Notification("Every peg spoken for. Somebody has been brushing them.")
	Else
		Debug.Notification("The one he isn't wearing is hung very straight.")
	EndIf
EndFunction

Function SkullBack()
	Things.SkullSet()
	Hands.Thump()
	ChoresDone += 1
	Night.Staff[1].SkullBack()
EndFunction

; ================================================================ books

Function OnBook(int aiWhich)
	If aiWhich == 1
		If Stage == 20
			SetTale(30)
			Things.Stock(1)
			SetGoal(30)
		EndIf
	ElseIf aiWhich == 2
		If Stage <= 10
			SetTale(10)
			SetGoal(10)
		EndIf
	EndIf
EndFunction

Function ShowLedger(int aiPage)
	int i = 0
	While i < Ledgers.Length
		If i == aiPage
			Ledgers[i].EnableNoWait()
		Else
			Ledgers[i].DisableNoWait()
		EndIf
		i += 1
	EndWhile
EndFunction

Function ShowTablet()
	int which = 0
	If Offered
		which = 1
	EndIf
	If HatBits == 7 && Offered
		which = 2
	EndIf
	int i = 0
	While i < Tablets.Length
		If i == which
			Tablets[i].EnableNoWait()
		Else
			Tablets[i].DisableNoWait()
		EndIf
		i += 1
	EndWhile
EndFunction

Function LeaveBook(Book akBook)
	If akBook
		JournalSpot.PlaceAtMe(akBook)
	EndIf
EndFunction

Function Say(int aiLine, ObjectReference akWhere)
	Voice.Speak(aiLine, akWhere)
EndFunction

; ================================================================ the chain, when nothing is going on

Function PullChain()
	If Stage < 30
		Hands.Tick()
		Debug.Notification("It goes up into the stone. Best find out what it's for.")
		Return
	EndIf
	If Stage == 90
		If !ShowOutWarned
			ShowOutWarned = True
			Night.BellSound.Play(Night.BellSpot)
			Debug.Notification("In the gallery, an old man looks up. Once more and he'll take it as an answer.")
		Else
			Night.BellSound.Play(Night.BellSpot)
			Night.OldMan.ShowOut()
		EndIf
		Return
	EndIf
	If Stage == 30 && !DidPinch && !ChainWarned
		ChainWarned = True
		Hands.Tick()
		Debug.Notification("The Ledger had a suggestion about Candle 4. It might be worth knowing first.")
		Return
	EndIf
	If Stage > 90
		TM_Home h = TM_Home.Get()
		If h && h.Handy[5].Pulled()
			; it has a question first, and rings by itself (Ring) when he has said who
			Return
		EndIf
	EndIf
	Ring(-1)
EndFunction

; The bell goes and the night begins. aiWave: these and no others; -1 is whoever's turn it is.
Function Ring(int aiWave)
	If DoorOpen
		ShutDoor()
	EndIf
	If Stage == 60
		SetGoal(47)
		Night.BeginVisit()
		Return
	EndIf
	If Stage < 50
		SetTale(40)
		Things.Stock(1)
	EndIf
	SetGoal(50)
	If Night.Phase == 0
		Night.Chosen = aiWave >= 0
	EndIf
	If aiWave < 0
		aiWave = WaveFor()
	EndIf
	Night.Begin(aiWave)
EndFunction

int Function WaveFor()
	If Stage < 50
		Return 0
	ElseIf Stage < 60
		Return 1
	ElseIf Stage < 80
		Return 2
	ElseIf Stage < 85
		Return 3
	ElseIf Stage < 90
		Return 4
	EndIf
	Return Extras.PickNight()
EndFunction

int Function PartsFor()
	int n = 5
	If Stage < 50
		n = 1
	ElseIf Stage < 60
		n = 3
	ElseIf Stage < 80
		n = 4
	EndIf
	If Hook == 2 && n > 1
		n -= 1
	EndIf
	Return n
EndFunction

; Everything that has to be true when the bell goes.
Function Occasion()
	Extras.Bell()
	TM_Home h = TM_Home.Get()
	If h
		h.Bell()
	EndIf
	If Night.Wave == 4
		SetGoal(50)
	EndIf
EndFunction

bool Function LordMayWalk(int aiWave)
	Return aiWave == 4 || Stage >= 100
EndFunction

; ================================================================ afterwards

Function OnGone(TM_Raider akWho)
	If Night.Chosen
		Return
	EndIf
	If akWho.Kind == 6 && akWho.Fled
		VeraOut = True
	ElseIf akWho.Kind == 3 && akWho.Fled && Night.Wave < 14
		VesnaOut = True
	EndIf
	If akWho.Fled && akWho.Kind != 0
		Extras.Regulars += 1
	EndIf
EndFunction

Function Pay()
	int amount = 200 - Tries * 40
	If amount < 75 || Night.Chosen
		; whoever he asks for himself is paid the least there is, or the easiest of them would pay best
		amount = 75
	EndIf
	WagesBox.AddItem(Gold, amount, True)
EndFunction

; Three quiet reputations. Nobody is ever shown a number.
Function Reckon()
	Feared += Night.Fleds
	If Night.Pinches > 5
		Feared += 2
	EndIf
	If Tries == 0
		Tidy += 2
	EndIf
	If ChoresDone > 2
		Tidy += 2
	EndIf
	If Night.KillsPlayer + Night.KillsStaff + Night.KillsTrap == 0
		Kind += 5
	EndIf
	ChoresDone = 0
EndFunction

; 0 feared, 1 tidy, 2 kind
int Function Reputation()
	If Kind >= Feared && Kind >= Tidy
		Return 2
	ElseIf Feared >= Tidy
		Return 0
	EndIf
	Return 1
EndFunction

; Between the waves of the last night.
Function WaveOneWon()
	NeverNone()
	SetTale(85)
	Tries = 0
	Pay()
	Reckon()
	SetGoal(48)
	Debug.Notification("Quiet. Not finished. Someone out there is reading a floor plan aloud.")
EndFunction

; One is a number. If the last flame went with the last of them, somebody sees to it.
Function NeverNone()
	If Count == 0
		Candles[0].SetLit(True, 4)
		Debug.Notification("Down the hall, the first candle is lit again. It wasn't you.")
	EndIf
EndFunction

Function NightWon(int aiWave)
	; asked now: the bolt may be off, and the next night rung for, before the last line of this
	bool asked = Night.Chosen
	NeverNone()
	int bloodless = Night.KillsPlayer + Night.KillsStaff + Night.KillsTrap
	Pay()
	Reckon()
	If aiWave == 0
		SetTale(50)
		LeaveBook(JournalOne[PickOne()])
		ShowLedger(1)
	ElseIf aiWave == 1
		SetTale(60)
		LeaveBook(JournalTwo[PickTwo()])
		ShowLedger(2)
		RegisterForSingleUpdate(110.0)
	ElseIf aiWave == 2
		SetTale(80)
		If Night.Blessed
			LeaveBook(JournalThree[0])
			ShowLedger(4)
			Kind += 5
		Else
			If bloodless == 0
				LeaveBook(JournalThree[1])
			Else
				LeaveBook(JournalThree[2])
			EndIf
			ShowLedger(5)
		EndIf
		LeaveBook(JournalFour)
	Else
		Extras.OrdinaryDone(aiWave)
		TM_Home h = TM_Home.Get()
		If h
			h.NightOver(aiWave)
		EndIf
	EndIf
	Tries = 0
	SoupSet = False
	BowlShown.DisableNoWait()
	Morning(asked)
	Debug.Notification("A good time to write it down.")
EndFunction

Function Morning(bool abAsked = False)
	TM_Home h = TM_Home.Get()
	If h
		h.Dawn(!abAsked)
	EndIf
	Things.Stock(PartsFor())
	Things.SkullTidy()
	int i = 0
	While i < 7
		Night.Staff[i].Restore(CandleLit(Night.Staff[i].CandleNumber))
		i += 1
	EndWhile
	Extras.Morning()
	If Stage < 90
		SetGoal(46)
	Else
		SetGoal(0)
	EndIf
EndFunction

; A one-shot timer: only ever used for the bell that rings itself.
Event OnUpdate()
	If Stage == 60 && Inside
		If Night.Phase == 0 && !Occupied() && !Walk.Moving
			PullChain()
		Else
			RegisterForSingleUpdate(20.0)
		EndIf
	EndIf
EndEvent

Function VisitorDone(bool abStayed)
	If !abStayed
		; he left before she did. She'll come again.
		RegisterForSingleUpdate(110.0)
		Return
	EndIf
	SetTale(70)
	If AllLitAhead
		Kind += 3
	EndIf
	ShowLedger(3)
	Things.Stock(PartsFor())
	SetGoal(46)
EndFunction

; ---- which of the pre-written pages fits best

; Six things worth remarking on. The two that fit best share a page: index = first * 6 + second.
int Function PickOne()
	bool[] saw = new bool[6]
	saw[0] = Night.Pinches > 3
	saw[1] = Math.LogicalAnd(Night.TrapBits, 1) != 0
	saw[2] = Night.TrapCount == 0
	saw[3] = Night.TimesSeen > 0
	saw[4] = Night.KillsPlayer + Night.KillsStaff + Night.KillsTrap == 0
	saw[5] = Night.Rebuilds > 0
	Return PickPair(saw, 6)
EndFunction

int Function PickTwo()
	bool[] saw = new bool[6]
	saw[0] = Night.BaitTaken
	saw[1] = HatNow > 0
	saw[2] = Night.Disarmed
	saw[3] = Night.TimesSeen > 0
	saw[4] = Night.KillsPlayer + Night.KillsStaff + Night.KillsTrap == 0
	saw[5] = Night.Pinches > 5
	Return PickPair(saw, 6)
EndFunction

; Rarest things are last in the list, so look from the end.
int Function PickPair(bool[] abSaw, int aiMany)
	int a = -1
	int b = -1
	int i = aiMany - 1
	While i >= 0
		If abSaw[i]
			If b < 0
				b = i
			ElseIf a < 0
				a = i
			EndIf
		EndIf
		i -= 1
	EndWhile
	If b < 0
		b = 2
	EndIf
	If a < 0
		a = b
	EndIf
	Return a * aiMany + b
EndFunction

; ---- losing

Function Tally(bool abLord)
	Tries += 1
	TM_Home.Get().Nights.Lost()
	If abLord
		Debug.Notification("Went poorly. He's still up. Seven dark wicks and one of you.")
		Return
	EndIf
	Things.Stock(PartsFor())
	If Night.Wave == 4
		SetGoal(48)
	Else
		SetGoal(45)
	EndIf
	If Tries == 1 || Hook == 2
		Debug.Notification("In the Ledger, a new line. \"Went poorly. Again, then.\"")
	ElseIf Tries == 2
		If WhyLost == 1
			Debug.Notification("In the Ledger: \"They got as far as the lid. He heard it.\"")
		ElseIf WhyLost == 2
			Debug.Notification("In the Ledger: \"Never none. I did say.\"")
		Else
			Debug.Notification("In the Ledger: \"Don't let them look at you. It cheers them up.\"")
		EndIf
	ElseIf Tries == 3
		Voice.Hint(Night.Wave)
	ElseIf Tries == 5
		Voice.Hint(9)
	Else
		Debug.Notification("In the Ledger, another small stroke.")
	EndIf
EndFunction

; For the bug-report power: as if the next thing had already happened.
Function Skip()
	If Night.Phase != 0
		Return
	EndIf
	If Stage < 20
		SetTale(20)
	ElseIf Stage < 40
		SetTale(40)
	ElseIf Stage < 50
		SetTale(50)
	ElseIf Stage < 60
		SetTale(60)
	ElseIf Stage < 70
		SetTale(70)
	ElseIf Stage < 80
		SetTale(80)
	ElseIf Stage < 85
		SetTale(85)
	EndIf
	Things.Stock(PartsFor())
	SetGoal(45)
	Debug.Notification("[TALLOW] stage " + Stage)
EndFunction

; ================================================================ his lordship

Function Silence(bool abOn)
	int i = 0
	While i < Tones.Length
		If abOn
			Tones[i].DisableNoWait()
		Else
			Tones[i].EnableNoWait()
		EndIf
		i += 1
	EndWhile
	If abOn
		Stillness.Add()
		WindOpen.DisableNoWait()
	Else
		Stillness.Remove()
		If DoorOpen
			WindOpen.EnableNoWait()
		EndIf
	EndIf
	Breathe()
EndFunction

Function LordWalks()
	Tries = 0
	SetGoal(70)
EndFunction

Function LordLiesDown()
	bool asked = Night.Chosen
	Recount()
	NeverNone()
	Silence(False)
	If Stage >= 100
		Extras.OrdinaryDone(-1)
		TM_Home h = TM_Home.Get()
		If h
			h.NightOver(99)
		EndIf
		Morning(asked)
		Return
	EndIf
	SetTale(90)
	Pay()
	Reckon()
	Morning()
	ShowLedger(6)
	int standing = 0
	int i = 0
	While i < 7
		If !Night.Staff[i].FellTonight
			standing += 1
		EndIf
		i += 1
	EndWhile
	If standing >= 4
		int which = 0
		If PlayerRef.GetLevel() >= 30
			which = 2
		ElseIf PlayerRef.GetLevel() >= 15
			which = 1
		EndIf
		Blades[which].EnableNoWait()
		Debug.Notification("Something has been set out on the bench in his room. It has been polished.")
	EndIf
	If !PlayerRef.HasSpell(Courtesy)
		PlayerRef.AddSpell(Courtesy, True)
	EndIf
	SetGoal(90)
EndFunction

; ================================================================ the empty niche

Function End(int aiHow)
	If Ending != 0
		Return
	EndIf
	Ending = aiHow
	SetTale(100)
	SetGoal(0)
	ShowTablet()
	If aiHow == 2
		PlayerRef.RemoveItem(WardensCandle, 1, True)
		SecondCandle.EnableNoWait()
	EndIf
	ShowLedger(7 + (aiHow - 1) * 3 + Reputation())
	CompleteAllObjectives()
	KetilTally = 0
	RegisterForSingleUpdateGameTime(96.0)
	Debug.Notification("A good time to write it down.")
	TM_Home h = TM_Home.Get()
	If h && InBarrow()
		h.Entered()
	EndIf
EndFunction

; ================================================================ keeping other mods out of our people's pockets

; A big load order hands things out by script. Anything somebody else slipped into these pockets goes again.
; Never what the person's own record dresses them in, and their own go on before anything worn comes off.
Function OwnThings(Actor akWho, bool abClothes)
	Outfit theirs = akWho.GetActorBase().GetOutfit()
	If abClothes && theirs
		Form top = akWho.GetWornForm(4)
		If top && !Kit.HasForm(top) && !InOutfit(theirs, top)
			PutOnOwn(akWho, theirs)
		EndIf
	EndIf
	int i = akWho.GetNumItems()
	If i > 40
		i = 40
	EndIf
	While i > 0
		i -= 1
		Form f = akWho.GetNthForm(i)
		If f && !Kit.HasForm(f)
			If f as Weapon || f as Ammo || (abClothes && f as Armor && !InOutfit(theirs, f))
				akWho.RemoveItem(f, akWho.GetItemCount(f), True)
			EndIf
		EndIf
	EndWhile
EndFunction

; In the record's own order, the dress before the shoes, or the shoes would push off somebody else's dress first.
Function PutOnOwn(Actor akWho, Outfit akOutfit)
	int i = 0
	int n = akOutfit.GetNumParts()
	While i < n
		Form own = akOutfit.GetNthPart(i)
		If own as Armor && akWho.GetItemCount(own) > 0
			akWho.EquipItem(own, False, True)
		EndIf
		i += 1
	EndWhile
EndFunction

bool Function InOutfit(Outfit akOutfit, Form akWhat)
	If !akOutfit
		Return False
	EndIf
	int i = akOutfit.GetNumParts()
	While i > 0
		i -= 1
		If akOutfit.GetNthPart(i) == akWhat
			Return True
		EndIf
	EndWhile
	Return False
EndFunction
