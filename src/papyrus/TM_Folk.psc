Scriptname TM_Folk extends Quest
{Six people sharing a hall, and two who were there before the hall was theirs. Moves them about with a light hand, lets them talk to each other, and knows who is owed what.}

TM_Home Property H Auto
TM_Main Property Main Auto
TM_Night Property Night Auto
Actor Property PlayerRef Auto
TM_Resident[] Property People Auto
{The six in the order of their rooms, then 6 the lady and 7 her guard. Those two have no room to give back and come in their own time (TM_Lady, TM_Guard).}
TM_Lady Property Lady Auto
TM_Guard Property Guard Auto
ObjectReference[] Property Seats Auto
ObjectReference Property HallSpot Auto
float[] Property Rooms Auto
{West, east, south, north, for every part of the place}
int[] Property Bits Auto

; what they say to each other: exchanges laid end to end
Topic[] Property Chat Auto
string[] Property ChatText Auto
int[] Property ChatWho Auto
int[] Property ChatStart Auto

int Property HumChat Auto
{The one about a tune that stops in the middle. Not once she has had the rest of it.}

; the supper
Message Property ToastMenu Auto
Topic[] Property Table Auto
{What is said after each toast. 0 to 0 the house, 1 to 2 the staff, 3 to 5 the washing up}
string[] Property TableText Auto
int[] Property TableWho Auto

; more for people who were here before
Message[] Property KetilMore Auto
Message[] Property HrodgirMore Auto
Message[] Property CallerMore Auto

; small true things
Potion[] Property Bottles Auto
{Something restoring, three strengths, then something that isn't.}
Ingredient[] Property Finds Auto
Armor[] Property Made Auto
{0 a coat, 1 a cuirass, 2 boots, 3 gauntlets}
Weapon[] Property Keep Auto
{0 a paring knife, 1 a hammer}
Spell Property ButtonSpell Auto
Spell Property HoneSpell Auto
ObjectReference Property HatShown Auto
MiscObject[] Property Stuff Auto
{0 linen wrap, 1 leather, 2 leather strips}
ObjectReference[] Property Stores Auto
GlobalVariable Property GameHour Auto
TM_Wardrobe Property Closet Auto

int Property LastArrival = 0 Auto Hidden
bool Property Paired = False Auto Hidden
int[] Due
bool Running = False
float ChatIn = 60.0
int ChatNow = -1
int ChatLine = 0
int ChatNext = 0
float ChatWait = 0.0
float Nudge = 0.0
float Fidget = 0.0
int FidgetWho = 0
int HourWas = -1
int Seated = 0
int Order_ = -1
; she stays by him for a minute after the night, whatever the clock says
int Rests_ = -1
float RestsFor = 0.0
bool Property Dim = False Auto Hidden
{Quite dark just now, and everybody is being moved.}
float Pace = 2.0
int Property HallRoom = 0 Auto
{Which of the rooms is the great hall.}
int Making = -1
int MadeOn = 0
int Toast = -1
int ToastLine = 0
bool Sitting = False
float Alone = 0.0
int KetilSaid = 0
int HrodgirSaid = 0
int CallerSaid = 0

Function Setup()
	If !Due
		Due = new int[6]
	EndIf
EndFunction

Function Wake()
	Setup()
	Running = False
	Sitting = False
	ChatNow = -1
	int i = 0
	While i < People.Length
		People[i].Wake()
		i += 1
	EndWhile
	If H.Supper == 2
		H.Supper = 1
	EndIf
EndFunction

Function Check()
	int i = 0
	While i < People.Length
		People[i].Check()
		i += 1
	EndWhile
EndFunction

TM_Resident Function Who(int i)
	Return People[i]
EndFunction

bool Function Home(int i)
	Return People[i].Here
EndFunction

bool Function Signed(int i)
	Return People[i].Settled
EndFunction

int Function Done(int i)
	Return People[i].Done
EndFunction

bool Function Asleep(int i)
	Return People[i].Here && People[i].Place == 3
EndFunction

; Thirteen people about the house and no more, for the sake of his frame rate: these, those who work here, and two for anybody he brings.
bool Function MayRise()
	int n = 2
	int i = 0
	While i < People.Length
		If (People[i].Here && !People[i].Hidden_) || People[i].Watching()
			n += 1
		EndIf
		i += 1
	EndWhile
	If H.Servants()
		n += H.Servants().HowManyUp()
	EndIf
	Return n < 13
EndFunction

; Of the six. The hall's healing hangs on them and on nobody else.
int Function HowMany()
	int n = 0
	int i = 0
	While i < 6
		If People[i].Here
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

bool Function Known(int aiWho)
	If aiWho < 6
		Return People[aiWho].Here
	ElseIf aiWho == 8
		Return Main.KetilHired
	ElseIf aiWho == 9 || aiWho == 10
		Return People[aiWho - 3].Here
	ElseIf aiWho == 11
		Return H.Servants() && H.Servants().Anyone()
	ElseIf aiWho >= 20
		; one of those who work here
		Return H.Servants() && H.Servants().Here[aiWho - 20]
	EndIf
	Return True
EndFunction

bool Function Anybody()
	Return HowMany() > 0 || People[6].Here || People[7].Here
EndFunction

bool Function AnyMoment()
	int i = 0
	While i < People.Length
		If People[i].Moment != 0
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Function Sign(int i)
	If !People[i].Settled
		People[i].Settled = True
		People[i].SignedOn = H.Dawns
		People[i].Light()
	EndIf
EndFunction

; Which face she had when the clause was struck. -1: none that he had seen.
int FaceBefore = -1
Function Seeming(bool abStruck)
	If abStruck
		FaceBefore = -1
		If People[1].Here && People[1].Face != 2
			FaceBefore = People[1].Face
		EndIf
		People[1].Turn(2)
	ElseIf People[1].Face == 2
		int k = FaceBefore
		If k < 0 || k >= 3 + People[1].MadeN()
			k = People[1].First()
		EndIf
		People[1].Turn(k)
	EndIf
EndFunction

; Whether pressing this very thing was what somebody asked him to do.
bool Function Verb(TM_HomePress akIt)
	int i = 0
	While i < People.Length
		If People[i].Moment == 2 && People[i].Verbs[People[i].Done] == 2 && akIt.GetDistance(People[i].Lead) < 260.0 && Fits(i, akIt.Kind)
			If i == 6 && People[i].Done == 3
				Lady.Close(True)
			EndIf
			People[i].TurnMoment()
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

bool Function Fits(int aiWho, int aiKind)
	If aiWho > 5
		; the ice, or the door. Nothing the other one asks for is a thing
		Return aiWho == 6 && aiKind / 100 == H.PlaceOf(Lady)
	EndIf
	Return (aiWho == 3 && (aiKind == 25 || aiKind == 14)) || (aiWho == 4 && aiKind == 26) || (aiWho == 5 && (aiKind == 16 || aiKind == 23))
EndFunction

; Which way a moment begins, for the ones that remember what he has done.
int Function Variant(int aiWho, int aiMoment)
	If aiWho == 2 && aiMoment == 1
		If Main.GoatPats >= 5
			Return 1
		ElseIf Main.ThaneRebuilds >= 2
			Return 2
		EndIf
	ElseIf aiWho == 3 && aiMoment == 3 && H.Bill == 3
		Return 1
	ElseIf aiWho == 6 && aiMoment == 0 && People[6].Here
		; not through the ice any more
		Return 1
	EndIf
	Return 0
EndFunction

; ---------------------------------------------------------------- arriving

Function RoomLit(int i)
	Setup()
	Due[i] = H.Dawns + 1
EndFunction

Function Dawn()
	Setup()
	int i = 0
	While i < People.Length
		People[i].Dawn()
		i += 1
	EndWhile
	If Making >= 0
		MadeOn = H.Dawns
		People[0].GiftReady = True
	EndIf
	Arrivals()
	If !Paired && HowMany() >= 2 && PartlyIn() >= 2
		Paired = True
		i = 0
		While i < People.Length
			If People[i].Here && People[i].Done > 0
				People[i].Queue(21)
			EndIf
			i += 1
		EndWhile
	EndIf
EndFunction

; How many of them he has sat with.
int Function PartlyIn()
	int n = 0
	int i = 0
	While i < People.Length
		If People[i].Done > 0
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

; Which part of the place he is standing in, or -1 for a doorway.
int Function RoomOf(ObjectReference akWho)
	float x = akWho.GetPositionX()
	float y = akWho.GetPositionY()
	int n = Bits.Length
	int i = 0
	While i < n
		If x >= Rooms[i * 4] && x <= Rooms[i * 4 + 1] && y >= Rooms[i * 4 + 2] && y <= Rooms[i * 4 + 3]
			Return i
		EndIf
		i += 1
	EndWhile
	Return -1
EndFunction

; Could a spot be seen from where he is? Worked out from the floor plan beforehand, because the game may not know about bare markers.
bool Function Open(int aiSeenFrom)
	If !Main.InBarrow()
		Return False
	EndIf
	int r = RoomOf(PlayerRef)
	If r < 0
		Return True
	EndIf
	Return Math.LogicalAnd(aiSeenFrom, Bits[r]) != 0
EndFunction

; Near enough, or in the same room, so that he would notice if it came or went: also behind his back. The game's own line of sight
; only knows what is in front of his eyes, so it can add to this and never take away.
bool Function Near(ObjectReference akRef)
	If !akRef || !Main.InBarrow()
		Return False
	EndIf
	float d = PlayerRef.GetDistance(akRef)
	If d < 920.0
		; also through a doorway behind his back: he turns round faster than somebody fades
		Return True
	EndIf
	int there = RoomOf(akRef)
	int here_ = RoomOf(PlayerRef)
	If Storeys(akRef, here_)
		; the floor is between them
		Return PlayerRef.HasLOS(akRef)
	ElseIf there == here_ && there >= 0
		Return True
	ElseIf (there < 0 || here_ < 0) && d < 1500.0
		; somebody is in a doorway
		Return True
	ElseIf PlayerRef.HasLOS(akRef)
		Return True
	EndIf
	; at the edge of what he sees the game says no, and an eye still says yes
	float a = Math.abs(PlayerRef.GetHeadingAngle(akRef))
	Return a > 45.0 && a < 76.0
EndFunction

; For a spot where nobody stands yet: in another room, some way off, and he is looking the other way. Worked out from where he is and
; how he stands, because the game may not know about bare markers.
bool Function Behind(ObjectReference akSpot)
	If !Main.InBarrow()
		Return True
	EndIf
	float d = PlayerRef.GetDistance(akSpot)
	If d < 800.0
		Return False
	EndIf
	int there = RoomOf(akSpot)
	int here_ = RoomOf(PlayerRef)
	If Storeys(akSpot, here_)
		Return True
	EndIf
	; as far as in Near(): nearer than that he turns round before it is over
	Return d >= 920.0 && there >= 0 && there != here_ && Math.abs(PlayerRef.GetHeadingAngle(akSpot)) > 75.0
EndFunction

; He is upstairs and that is downstairs, or the other way about, with a floor between. Not from the hall: its gallery is open.
bool Function Storeys(ObjectReference akRef, int aiHere)
	Return aiHere != HallRoom && RoomOf(akRef) != HallRoom && Math.abs(PlayerRef.GetPositionZ() - akRef.GetPositionZ()) > 400.0
EndFunction

bool Function AnyNear()
	int i = 0
	While i < People.Length
		If People[i].About() && Near(People[i].GetReference())
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

; Never in front of him, never close, never toward him. If he is in the way, she waits until he isn't.
bool Function Arrivals()
	bool any = False
	If Night.Phase != 0 || H.Sw.Shut
		Return False
	EndIf
	int i = 0
	While i < 6
		If !People[i].Here && H.Room[i] == 2 && Due[i] > 0 && H.Dawns >= Due[i]
			ObjectReference spot = People[i].Spots[0]
			If PlayerRef.GetDistance(spot) > 420.0 && (!Open(People[i].SeenFrom[0]) || Behind(spot))
				People[i].Arrive()
				LastArrival = H.Dawns
				H.Due(1 + i)
				any = True
			EndIf
		EndIf
		i += 1
	EndWhile
	Return any
EndFunction

; For the bug-report power.
Function Everyone()
	int i = 0
	While i < 6
		If !People[i].Here
			H.Room[i] = 2
			People[i].Arrive()
			LastArrival = H.Dawns
		EndIf
		i += 1
	EndWhile
	If H.Opened < 6
		H.Opened = 6
	EndIf
	H.Keys = 6
	H.Dress()
	Lady.Now()
	Guard.Now()
EndFunction

; One of the six who hasn't said yes. Anybody else is not her business to answer for.
bool Function NotYet(Actor akWho)
	Return False
EndFunction

; abLooks: for a question about her looks, which one can also ask of somebody who stands as still as a statue.
TM_Resident Function Nearest(bool abLooks = False)
	TM_Resident best = None
	float gap = 99999.0
	int i = 0
	While i < People.Length
		ObjectReference it = People[i].Figure(abLooks)
		If it
			float d = PlayerRef.GetDistance(it)
			If d < gap
				gap = d
				best = People[i]
			EndIf
		EndIf
		i += 1
	EndWhile
	Return best
EndFunction

; ---------------------------------------------------------------- where they are

; Everyone where the hour says: at once where he can't see her go or come, and on foot otherwise. abDark: he is only just coming in,
; and there is nothing to see yet.
Function Settle(bool abDark = False)
	Setup()
	If Night.Phase != 0 || H.Sw.Shut
		Return
	EndIf
	If Arrivals()
		H.Dress()
	EndIf
	If H.Supper == 2
		; it was broken off. They'll all sit down again another evening
		H.Supper = 1
		ChatNow = -1
	EndIf
	Sitting = False
	Rests_ = -1
	int i = 0
	While i < People.Length
		If People[i].Here && People[i].Moment == 0 && i != Order_
			int want = Meant(i)
			People[i].Be(want, (abDark && PlayerRef.GetDistance(People[i].Spot(want)) > 280.0) || People[i].Free(want))
		EndIf
		i += 1
	EndWhile
	HourWas = H.Clock() as int
	H.DressRest()
	Begin()
EndFunction

Function Begin()
	If !Running && Anybody()
		Running = True
		RegisterForSingleUpdate(2.0)
	EndIf
EndFunction

Function Rest_()
	Running = False
	Broken()
	int i = 0
	While i < People.Length
		People[i].LetGo()
		i += 1
	EndWhile
EndFunction

; He has left the table, or the bell has: the supper isn't over, it hasn't been yet.
Function Broken()
	ChatNow = -1
	Sitting = False
	Order_ = -1
	Rests_ = -1
	If H.Supper == 2
		H.Supper = 1
	EndIf
EndFunction

; He has changed his mind on the way.
Function NoStay()
	Order_ = -1
EndFunction

Function Bell()
	Running = False
	Broken()
	int i = 0
	While i < People.Length
		People[i].Bell()
		i += 1
	EndWhile
EndFunction

; Evening in the hall, the small hours at rest, otherwise at work.
int Function Meant(int i)
	If People[i].Waiting()
		Return 0
	EndIf
	int hr = H.Clock() as int
	If i == 6
		Return Lady.Meant(hr)
	ElseIf i == 7
		Return Guard.Meant(hr)
	ElseIf hr < 6 || hr >= 23
		Return 3
	ElseIf hr >= 19
		If i == 4 && !People[4].Settled
			; she hasn't been asked up
			Return 1
		EndIf
		Return 5
	ElseIf i == 4 && hr < 15
		Return 3
	EndIf
	If Chore(i) > 0
		Return 4
	EndIf
	If (H.Dawns + i * 2 + hr / 2) % 3 == 0 && (i != 4 || People[4].Settled)
		; a corner of the hall for a while
		Return 4
	EndIf
	If (H.Dawns + i + hr / 3) % 4 == 0
		Return 2
	EndIf
	Return 1
EndFunction

Event OnUpdate()
	If !Running
		Return
	EndIf
	If !Main.InBarrow() || Night.Phase != 0 || H.Sw.Shut
		Running = False
		Return
	EndIf
	If H.Supper == 2
		TickSupper(Pace)
	Else
		Tick(Pace)
	EndIf
	Pace = 2.0
	int i = 0
	While i < People.Length
		People[i].Decent()
		i += 1
	EndWhile
	If H.InWing()
		RegisterForSingleUpdate(2.0)
	Else
		Pace = 5.0
		RegisterForSingleUpdate(5.0)
	EndIf
EndEvent

Function Tick(float afDt)
	bool near = H.InWing()
	int i = 0
	While i < People.Length
		If People[i].Moment == 1 || People[i].Moment == 2
			People[i].TickMoment(afDt)
		EndIf
		i += 1
	EndWhile
	If Rests_ >= 0
		RestsFor -= afDt
		If RestsFor <= 0.0
			; now the clock has her again
			Rests_ = -1
			HourWas = -1
		EndIf
	EndIf
	int hr = H.Clock() as int
	If hr != HourWas && !Sitting && Main.Voice.Speaking() == 0.0
		HourWas = hr
		Shift()
	EndIf
	i = 0
	While i < People.Length
		If Sitting || i == Order_ || i == Rests_
			; not now
		ElseIf People[i].Out() || (i < 6 && People[i].Here && People[i].Moment == 0 && People[i].Hidden_ && Meant(i) != 3) || ((i == 4 || i == 5) && People[i].About() && People[i].Moment == 0 && !People[i].Waiting() && People[i].Place != 3 && Meant(i) == 3)
			; there was no way to come, or to go, without being seen to. Perhaps there is now
			People[i].Be(Meant(i), False)
		EndIf
		i += 1
	EndWhile
	If !near
		If Arrivals()
			H.Dress()
		EndIf
		Return
	EndIf
	i = 0
	While i < People.Length
		People[i].Hail()
		People[i].TickNew(afDt)
		i += 1
	EndWhile
	Nudge += afDt
	If Nudge > 200.0 && !Sitting && Main.Voice.Speaking() == 0.0
		Nudge = 0.0
		Wander()
	EndIf
	Fidget += afDt
	If Fidget > 9.0
		Fidget = 0.0
		FidgetWho = (FidgetWho + 1) % People.Length
		People[FidgetWho].Fidget(Utility.RandomInt(0, 2) == 0)
		People[FidgetWho].Glance()
		People[FidgetWho].Straighten()
		People[(FidgetWho + People.Length / 2) % People.Length].Straighten()
	EndIf
	TickChat(afDt)
EndFunction

; Who is wanted somewhere at this hour: 3 at the pot, 4 at the kitchen table, 5 an hour or two on the edge of the warm pool. 0: nowhere.
; Two of them cook every meal, not the same two as last time. Never the lady downstairs: she has views on food.
int Function Chore(int i)
	If i > 5 || !People[i].Settled || (H.Supper == 1 && Sitting) || H.Supper == 2
		Return 0
	EndIf
	int hr = H.Clock() as int
	If (hr == 7 || hr == 12 || hr == 18) && i != 4
		; of those who live here and have settled in, whoever's turn it is. Every meal moves on by one, over midnight too, so with a full house no pair
		; cooks twice running, and somebody is at the pot as soon as there is anybody to be
		int n = 0
		int k = 0
		int c = 0
		While c < 6
			If c != 4 && People[c].Here && People[c].Settled
				If c == i
					k = n
				EndIf
				n += 1
			EndIf
			c += 1
		EndWhile
		int first = (H.Dawns * 3 + hr / 5) % n
		If k == first
			Return 3
		ElseIf k == (first + 1 + (n > 4) as int) % n
			Return 4
		EndIf
	ElseIf (hr == 10 || hr == 11 || hr == 15 || hr == 16) && H.Castle.Stage > 0
		int turn = (H.Dawns + hr / 5) % 6
		If i == turn || i == (turn + 1) % 6
			Return 5
		EndIf
	EndIf
	Return 0
EndFunction

bool Function AnyCook()
	int c = 0
	While c < 6
		If c != 4 && People[c].Here && People[c].Settled
			Return True
		EndIf
		c += 1
	EndWhile
	Return False
EndFunction

; The hour has turned: each to where she should be, on foot if he is watching.
Function Shift()
	int i = 0
	While i < People.Length
		If People[i].Here && People[i].Moment == 0 && i != Order_ && i != Rests_
			int want = Meant(i)
			If People[i].Place != want || (want == 4 && People[i].PickCorner() != People[i].Corner)
				People[i].Be(want, People[i].Free(want))
			EndIf
		EndIf
		i += 1
	EndWhile
	H.DressRest()
EndFunction

; So the house is never frozen: somebody gets up and goes somewhere else for a while.
Function Wander()
	int i = Utility.RandomInt(0, People.Length - 1)
	If !People[i].Here || People[i].Moment != 0 || People[i].Place == 3 || People[i].Hidden_
		Return
	ElseIf i > 5
		; they keep their own hours
		People[i].Be(Meant(i), False)
		Return
	EndIf
	If People[i].Place == 1
		If i == 4 && !People[4].Settled
			People[i].Be(2, False)
		Else
			People[i].Be(2 + 2 * Utility.RandomInt(0, 1), False)
		EndIf
	ElseIf People[i].Place == 2 || People[i].Place == 4
		People[i].Be(Meant(i), False)
	EndIf
EndFunction

; ---------------------------------------------------------------- talking to each other

bool Function InHall(int i)
	If !People[i].About() || People[i].Moment != 0 || People[i].Place == 3
		Return False
	EndIf
	ObjectReference r = People[i].GetReference()
	; the hall is large: they talk from corner to corner, but only where he can hear both
	Return r && r.GetDistance(HallSpot) < 1400.0 && PlayerRef.GetDistance(r) < 1000.0
EndFunction

Function TickChat(float afDt)
	If ChatNow >= 0
		ChatWait -= afDt
		If ChatWait <= 0.0
			SayNext()
		EndIf
		Return
	EndIf
	ChatIn -= afDt
	If ChatIn > 0.0 || PlayerRef.GetDistance(HallSpot) > 1500.0 || AnyMoment() || Main.Occupied()
		Return
	EndIf
	int n = ChatStart.Length - 1
	int tries = 0
	While tries < n
		int c = ChatNext % n
		ChatNext += 1
		If CanChat(c)
			ChatNow = c
			ChatLine = ChatStart[c]
			ChatIn = 220.0
			SayNext()
			Return
		EndIf
		tries += 1
	EndWhile
	ChatIn = 40.0
EndFunction

bool Function CanChat(int c)
	If c == HumChat && People[6].Done >= 2
		Return False
	EndIf
	int k = ChatStart[c]
	While k < ChatStart[c + 1]
		If !InHall(ChatWho[k])
			Return False
		EndIf
		k += 1
	EndWhile
	Return True
EndFunction

Function SayNext()
	If ChatLine >= ChatStart[ChatNow + 1] || !InHall(ChatWho[ChatLine])
		ChatNow = -1
		Return
	ElseIf Main.Voice.Speaking() > 0.0
		; somebody is still talking, perhaps to him
		Return
	EndIf
	float long = People[ChatWho[ChatLine]].SayLine(Chat[ChatLine], ChatText[ChatLine])
	ChatWait = 2.5 + StringUtil.GetLength(ChatText[ChatLine]) / 16.0
	If long > 0.0
		ChatWait = long + 0.7
	EndIf
	ChatLine += 1
EndFunction

; ---------------------------------------------------------------- small true things

; Which of her gift lines goes with what she has just given him, or -1 for nothing today.
int Function Gift(TM_Resident akHer, int aiNth)
	int i = akHer.Who
	If i == 0
		If Making >= 0 && MadeOn > 0
			PlayerRef.AddItem(Made[Making], 1, False)
			If Making == 1
				PlayerRef.AddItem(Made[2], 1, False)
				PlayerRef.AddItem(Made[3], 1, False)
			EndIf
			int madeWhat = Making
			Making = -1
			MadeOn = 0
			Return 2 + madeWhat
		EndIf
		If aiNth == 1
			HatShown.EnableNoWait()
			Return 1
		EndIf
		MendCuff()
		Return 0
	ElseIf i == 1
		If akHer.Done > 0 && aiNth % 2 == 1
			Return 1
		EndIf
		Return 0
	ElseIf i == 2
		Int strong = PlayerRef.GetLevel() / 12
		If strong > 2
			strong = 2
		EndIf
		If aiNth % 3 == 1
			strong = 3
		EndIf
		PlayerRef.AddItem(Bottles[strong], 1, False)
		If H.Nights.LastPinches > 0 && aiNth % 2 == 1
			Return 1
		ElseIf H.Nights.LastFleds > 2
			Return 2
		ElseIf aiNth % 4 == 3
			Return 3
		EndIf
		Return 0
	ElseIf i == 3
		HoneSpell.Cast(PlayerRef, PlayerRef)
		Return 0
	ElseIf i == 4
		Return H.Nights.Gossip()
	ElseIf i == 6
		Return Lady.Gift(aiNth)
	ElseIf i == 7
		Return Guard.Gift(aiNth)
	EndIf
	int f = aiNth % Finds.Length
	PlayerRef.AddItem(Finds[f], 1, False)
	Return (f >= 2) as int
EndFunction

; The most worn of what he has on, if it is cloth or light: one step better, and never past the third.
Function MendCuff()
	int[] slots = new int[3]
	slots[0] = 4
	slots[1] = 8
	slots[2] = 128
	int best = 0
	float least = 1.25
	int i = 0
	While i < 3
		Armor on = PlayerRef.GetWornForm(slots[i]) as Armor
		If on && on.GetWeightClass() != 1
			float health = WornObject.GetItemHealthPercent(PlayerRef, 0, slots[i])
			If health >= 1.0 && health < least
				least = health
				best = slots[i]
			EndIf
		EndIf
		i += 1
	EndWhile
	If best > 0
		WornObject.SetItemHealthPercent(PlayerRef, 0, best, least + 0.1)
	EndIf
EndFunction

; Made to order. What she needs comes out of the house's own chests.
Function Commission(int aiWhich)
	If aiWhich != 0 && aiWhich != 1
		Return
	EndIf
	If !Home(0)
		Debug.Notification("Pages of very small drawings, and nobody here to ask.")
		Return
	EndIf
	If Making >= 0
		Debug.Notification("She is already making you something. She holds up one finger without looking.")
		Return
	EndIf
	int need = 3
	If aiWhich == 1
		need = 6
	EndIf
	MiscObject what = Stuff[aiWhich]
	If !Fetch(what, need)
		If aiWhich == 0
			Debug.Notification("Three rolls of linen wrap, she writes, and underlines it.")
		Else
			Debug.Notification("Six pieces of leather, she writes, and underlines it.")
		EndIf
		Return
	EndIf
	Making = aiWhich
	MadeOn = 0
	Debug.Notification("She measures the air where you are, twice. It will be ready in the morning.")
EndFunction

bool Function Fetch(MiscObject akWhat, int aiMany)
	int n = PlayerRef.GetItemCount(akWhat)
	int i = 0
	While i < Stores.Length
		n += Stores[i].GetItemCount(akWhat)
		i += 1
	EndWhile
	If n < aiMany
		Return False
	EndIf
	i = 0
	While i < Stores.Length && aiMany > 0
		int here_ = Stores[i].GetItemCount(akWhat)
		If here_ > aiMany
			here_ = aiMany
		EndIf
		If here_ > 0
			Stores[i].RemoveItem(akWhat, here_, True)
			aiMany -= here_
		EndIf
		i += 1
	EndWhile
	If aiMany > 0
		PlayerRef.RemoveItem(akWhat, aiMany, True)
	EndIf
	Return True
EndFunction

; What a moment leaves in his hands.
Function Keepsake(int aiWho, int aiMoment)
	If aiWho == 0 && aiMoment == 2
		PlayerRef.AddSpell(ButtonSpell, False)
	ElseIf aiWho == 1 && aiMoment == 3
		PlayerRef.AddItem(Keep[0], 1, False)
	ElseIf aiWho == 3 && aiMoment == 3
		PlayerRef.AddItem(Keep[1], 1, False)
	EndIf
EndFunction

; ---------------------------------------------------------------- the night, and the morning

Function StayTheNight(TM_Resident akHer)
	If akHer.Done < 4 || H.Room[1] != 2 || Main.Walk.Moving
		Return
	EndIf
	If Main.Scenes.AtHome(akHer, H.GreatBed)
		; somebody else's mod has the rest of this
		Return
	EndIf
	akHer.Lead.MoveTo(H.BedSpot, 70.0, 0.0, 0.0)
	Order_ = akHer.Who
	If akHer.Who == 6
		Lady.Say(6, 0)
		Main.Walk.GoSoon(H.BedSpot, 3)
	ElseIf akHer.Who == 7
		Guard.Say(16, 0)
		Main.Walk.GoSoon(H.BedSpot, 3)
	Else
		Main.Walk.Go(H.BedSpot, 3)
	EndIf
EndFunction

; The candle burns down an inch.
Function InTheMorning()
	If Order_ < 0
		Return
	EndIf
	TM_Resident her = People[Order_]
	float to = 7.5
	If GameHour.GetValue() > 6.0
		to = 31.5
	EndIf
	GameHour.SetValue(to)
	; while it is dark: her first, then the windows, then the rest. Everybody but her goes about the morning
	her.Be(6, True)
	H.Afresh()
	H.Dawn(True)
	Debug.Notification("The candle has burned down an inch.")
	her.Say(10, 0)
	Rests_ = Order_
	RestsFor = 60.0
	Order_ = -1
EndFunction

; It is the morning after with this one, and nobody sends her anywhere yet.
bool Function Staying(int i)
	Return i == Order_ || i == Rests_
EndFunction

; ---------------------------------------------------------------- the supper

bool Function AtTable()
	Return Sitting
EndFunction

; abDark: nobody can see anything at all, so also those come who were stone or ice a moment ago.
Function ToTable(bool abDark = False)
	If Sitting && !abDark
		Return
	EndIf
	Sitting = True
	Dim = abDark
	int i = 0
	While i < People.Length
		If People[i].Here && !Seated_(i)
			People[i].LetGo()
			People[i].Be(5, True)
		EndIf
		i += 1
	EndWhile
	If abDark && H.Servants()
		H.Servants().Trim()
	EndIf
	Dim = False
	Begin()
EndFunction

bool Function Seated_(int i)
	Return People[i].Place == 5 && People[i].About()
EndFunction

bool Function AllSit()
	int i = 0
	While i < People.Length
		If People[i].Here && !Seated_(i)
			Return False
		EndIf
		i += 1
	EndWhile
	Return Sitting
EndFunction

Function Supper()
	Seated = 0
	Toast = -1
	ToastLine = 0
	Alone = 0.0
	ChatWait = 5.0
	Begin()
EndFunction

; Each of them says one thing. Then somebody asks him for a toast.
Function TickSupper(float afDt)
	If PlayerRef.GetDistance(Seats[0]) > 1300.0
		; they wait for him, two minutes, with their hands in their laps
		Alone += afDt
		If Alone > 120.0
			Broken()
			HourWas = -1
		EndIf
		Return
	EndIf
	Alone = 0.0
	ChatWait -= afDt
	If ChatWait > 0.0
		Return
	EndIf
	NextAtTable()
EndFunction

Function NextAtTable()
	float long = 0.0
	If Main.Voice.Speaking() > 0.0
		Return
	ElseIf Seated < People.Length
		If People[Seated].About()
			long = People[Seated].Say(11, 0)
			ChatWait = 5.5
			If long > 0.0
				ChatWait = long + 0.9
			EndIf
		EndIf
		Seated += 1
	ElseIf Toast < 0
		Toast = ToastMenu.Show()
		If Toast < 0 || Toast > 2
			Toast = 0
		EndIf
		If Toast == 1
			ToastLine = 1
		ElseIf Toast == 2
			ToastLine = 3
		EndIf
		ChatWait = 0.5
	Else
		int last = 0
		If Toast == 1
			last = 2
		ElseIf Toast == 2
			last = 5
		EndIf
		If ToastLine > last && ToastLine < 6
			; and the two who have sat out a great many of these
			ToastLine = 6
		EndIf
		While ToastLine >= 6 && ToastLine < TableWho.Length && !People[TableWho[ToastLine]].Here
			ToastLine += 1
		EndWhile
		If ToastLine >= TableWho.Length
			H.SupperOver()
			Return
		EndIf
		If ToastLine == 3
			; what he sees, not what anybody says
			Debug.Notification(TableText[ToastLine])
		ElseIf People[TableWho[ToastLine]].Here
			long = People[TableWho[ToastLine]].SayLine(Table[ToastLine], TableText[ToastLine])
		EndIf
		ToastLine += 1
		ChatWait = 4.5
		If long > 0.0
			ChatWait = long + 0.9
		EndIf
	EndIf
EndFunction

; ---------------------------------------------------------------- people who were here before

; The man with the broom has had some conversations.
bool Function KetilSay()
	int tries = 0
	While tries < KetilMore.Length
		int k = KetilSaid % KetilMore.Length
		KetilSaid += 1
		If KetilKnows(k)
			KetilMore[k].Show()
			Return True
		EndIf
		tries += 1
	EndWhile
	Return False
EndFunction

bool Function KetilKnows(int k)
	If k == 0
		Return Home(4)
	ElseIf k == 1
		Return Home(0)
	ElseIf k == 2
		Return Home(1)
	ElseIf k == 3
		Return Home(3)
	ElseIf k == 4
		Return Home(2)
	ElseIf k == 5
		Return Home(5)
	ElseIf k == 6
		Return HowMany() >= 4
	EndIf
	; and lately about two more
	Return People[k - 1].Here
EndFunction

bool Function HrodgirSay()
	int tries = 0
	While tries < HrodgirMore.Length
		int k = HrodgirSaid % HrodgirMore.Length
		HrodgirSaid += 1
		If HrodgirKnows(k)
			HrodgirMore[k].Show()
			Return True
		EndIf
		tries += 1
	EndWhile
	Return False
EndFunction

bool Function HrodgirKnows(int k)
	If k == 0
		Return H.Step >= 2
	ElseIf k == 1
		Return Home(0)
	ElseIf k == 2
		Return Home(1)
	ElseIf k == 3
		Return H.Room[4] == 2
	ElseIf k == 4
		Return H.Room[5] == 2
	ElseIf k == 5
		Return H.Opened == 6
	EndIf
	Return People[k].Here
EndFunction

; A caller at the table has seen what he has done with the place.
Function CallerSay(int aiWhich)
	If aiWhich == 0 && Home(1) && CallerSaid % 2 == 0
		CallerSaid += 1
		CallerMore[0].Show()
	ElseIf aiWhich == 1 && H.Room[4] > 0 && CallerSaid < 2
		CallerSaid += 2
		CallerMore[1].Show()
	EndIf
EndFunction

; ---------------------------------------------------------------- after a night

Function MorningAfter(int aiHelped)
	int bit = 1
	int i = 0
	While i < People.Length
		If People[i].Here && Math.LogicalAnd(aiHelped, bit) != 0
			People[i].Queue(20)
		EndIf
		bit = bit * 2
		i += 1
	EndWhile
EndFunction
