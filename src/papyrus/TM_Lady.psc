Scriptname TM_Lady extends TM_Annex
{The one who came with the castle. In the ruin she is a shape in the ice of the fall, and a voice. With every stage there is more of her.
From the second stage on she is one of TM_Folk's people like the rest, number 6. Here is only what she alone has.}

TM_Main Property Main Auto
Actor Property PlayerRef Auto
ObjectReference Property Chip Auto
{What his lordship has scratched about her.}
TM_Resident Property Her Auto
ObjectReference Property Shape Auto
{What can be seen of her in the ice.}
ObjectReference Property Blank Auto
{The same ice with nobody in it.}
int Property ShapeSeen Auto
Message Property IceMenu Auto
{0 listen, 1 a hand on the ice, 2 leave it.}
Topic[] Property Lines Auto
string[] Property Texts Auto
int[] Property At Auto
{Where each kind begins: 0 out of the ice, 1 the three stages, 2 the six rooms, 3 the rooms that belong to nobody, 4 the way below, 5 a room mended while she
is still in the ice, 6 when he asks her to stay, 7 the end.}
string[] Property Notices Auto
{What he sees of her the first time, at each of the four stages.}
ObjectReference[] Property Prints Auto
{The print of a hand: 0 in the ice, 1 in the glass of the garden's window, for when there is no more ice.}
ObjectReference[] Property Leaves Auto
{The balcony door: 0 open, 1 shut.}
int Property DoorSeen Auto
ObjectReference Property Chair Auto
ObjectReference Property ChairSeat Auto
ObjectReference Property ChairTurned Auto
{Where the chair stands once it faces his.}
ObjectReference Property Card Auto
ObjectReference Property CardSpot Auto
{The arm of his. An invitation nobody ever got.}
int Property ChairSeen Auto
ObjectReference Property Cup Auto
ObjectReference[] Property Latch Auto
{The balcony door's: 0 shut, 1 up.}
Ingredient[] Property Finds Auto
{0 frost salts, 1 snowberries, 2 a flower.}
MiscObject Property Fork Auto
Sound Property SndLatch Auto
Sound Property SndIce Auto

int Property Told = 0 Auto Hidden
{How much of what she says in the ice she has said.}
int SeenStage = -1
int SaidStage = 0
int SaidRooms = 0
int SaidMore = 0
int SaidBelow = 0
int MoreDawn = 0
bool Greeted = False
bool Thumped = False
bool Turned = False
bool Shut_ = False
float Hush = 0.0
float Slow = 0.0

int Function Stage()
	Return H.Castle.Stage
EndFunction

bool Function InIce()
	Return !Her.Here
EndFunction

; ---------------------------------------------------------------- where she should be

; The garden, the balcony, the throne end. In the small hours she is not to be seen, which is not the same as not being there.
int Function Meant(int aiHour)
	If aiHour < 5 || aiHour >= 23
		Return 3
	ElseIf Stage() < 2
		; not far from the water yet
		Return 1
	ElseIf aiHour >= 19 && aiHour < 21
		Return 4
	ElseIf aiHour >= 21
		If Shut_
			Return 4
		EndIf
		Return 2
	EndIf
	int k = (H.Dawns + aiHour / 3) % 3
	If k == 0 || (k == 2 && Shut_)
		; nobody is sent out through a door that he has shut
		Return 4
	EndIf
	Return k
EndFunction

; There is enough of her to stand up.
bool Function Due()
	Return Stage() > 0 && !Her.Here
EndFunction

; As TM_Folk.Arrivals: never in front of him, never close.
Function Come()
	ObjectReference spot = Her.Spots[0]
	If PlayerRef.GetDistance(spot) > 420.0 && (!H.Folk.Open(Her.SeenFrom[0]) || H.Folk.Behind(spot))
		If Her.Moment != 0
			Her.Moment = 0
		EndIf
		Her.Arrive()
		Ice(True)
		Dress()
		H.Folk.Begin()
	EndIf
EndFunction

; For the bug-report power.
Function Now()
	If !Her.Here
		Her.Arrive()
		Ice(True)
		Dress()
	EndIf
EndFunction

; Is she the shape in the ice just now? In the small hours she still is, for as long as there is ice.
bool Function ShapeOn()
	If !Her.Here
		Return True
	EndIf
	Return Her.Hidden_ && (Stage() < 3 || Her.Moment == 2)
EndFunction

bool Function IceSeen()
	Return H.Folk.Open(ShapeSeen) && PlayerRef.GetDistance(Shape) < 1500.0
EndFunction

; The ice, with her or without. It changes only where he can't see it.
Function Ice(bool abNow)
	bool on = ShapeOn()
	If abNow || !IceSeen()
		Show(Shape, on)
		Show(Blank, !on && Stage() < 3)
	EndIf
EndFunction

; Before she gets up somewhere, she has to be out of the ice. False if he would see that.
bool Function Gone(bool abDark = False)
	If Shape.IsEnabled()
		If !abDark && IceSeen()
			Return False
		EndIf
		Show(Shape, False)
		Show(Blank, Stage() < 3)
	EndIf
	Return True
EndFunction

; She is out already, and goes back behind what is left of it, because he asked. A box is about to open; nobody sees her go.
Function Behind()
	Her.Hidden_ = True
	Her.GetActorReference().DisableNoWait(True)
	Ice(True)
EndFunction

; The door to the balcony. Not on his toes.
Function Close(bool abShut)
	If abShut && Math.abs(PlayerRef.GetPositionX() - Leaves[1].GetPositionX()) < 60.0 && Math.abs(PlayerRef.GetPositionY() - Leaves[1].GetPositionY()) < 90.0
		Return
	EndIf
	Shut_ = abShut
	Show(Leaves[0], !Shut_ && Stage() > 0)
	Show(Leaves[1], Shut_)
	SndLatch.Play(Leaves[1])
EndFunction

Function Enter()
	If Due()
		Come()
	EndIf
	Greeted = False
	Hush = 4.0
EndFunction

Function Dress()
	Show(Chip, Her.Here && Her.Days > 0)
	Ice(False)
	Show(Prints[0], Her.Done >= 1 && Stage() < 3)
	Show(Prints[1], Her.Done >= 1 && Stage() >= 3)
	If Shut_ && !H.Folk.Open(DoorSeen)
		; the others like to go out there too
		Shut_ = False
	EndIf
	Show(Leaves[0], !Shut_ && Stage() > 0)
	Show(Leaves[1], Shut_)
	Show(Cup, Her.Done >= 3)
	Show(Latch[0], !H.Nights.LatchUp)
	Show(Latch[1], H.Nights.LatchUp)
	If Her.Done >= 2 && !Turned && !H.Folk.Open(ChairSeen) && !(Her.Place == 4 && Her.Corner == 0) && !H.Folk.AtTable()
		Turned = True
		; the chair stands a little behind whoever sits in it
		float a = ChairTurned.GetAngleZ()
		Chair.MoveTo(ChairTurned, -17.0 * Math.Sin(a), -17.0 * Math.Cos(a))
		ChairSeat.MoveTo(ChairTurned)
		Card.MoveTo(CardSpot)
	EndIf
	If Her.Here
		Her.Dress()
	EndIf
EndFunction

Function Show(ObjectReference akWhat, bool abOn)
	If abOn && akWhat.IsDisabled()
		akWhat.EnableNoWait()
	ElseIf !abOn && akWhat.IsEnabled()
		akWhat.DisableNoWait()
	EndIf
EndFunction

Function Bell()
	; she is out of the ice for the night, if she is out at all
	Show(Shape, !Her.Here)
	Show(Blank, Her.Here && Stage() < 3)
	Hush = 0.0
EndFunction

int BadWas = 0
int Function Check()
	If Her.Here && !Her.Hidden_ && Shape.IsEnabled()
		Ice(True)
		BadWas += 1
		If BadWas > 1
			Return 1
		EndIf
		Return 0
	EndIf
	BadWas = 0
	Return 0
EndFunction

; ---------------------------------------------------------------- every second or two

Function Tick(float afDt)
	If Due()
		Come()
	EndIf
	Hush -= afDt
	Slow += afDt
	If Slow > 8.0
		Slow = 0.0
		Her.Keep(Meant(H.Clock() as int))
		Ice(False)
		If (Her.Done >= 2 && !Turned) || Shut_
			Dress()
		EndIf
	EndIf
	If InIce() && Her.Moment == 2 && PlayerRef.GetDistance(Shape) > 900.0
		; he has wandered off. It keeps
		Her.Moment = 0
	EndIf
	If Hush > 0.0 || Main.Occupied() || H.Folk.AnyMoment()
		Return
	EndIf
	If InIce()
		; once each time he comes in, and never when he is right in front of it
		float d = PlayerRef.GetDistance(Shape)
		If Told > 1 && !Thumped && H.RoomsOpen() > 0 && d < 1000.0 && d > 280.0
			Thumped = True
			Greeted = True
			Hush = 40.0
			Say(5, 0)
		ElseIf !Greeted && d < 1000.0 && d > 280.0 && PlayerRef.HasLOS(Shape)
			Greeted = True
			Hush = 40.0
			See(0)
			Speak()
		EndIf
	ElseIf Her.Hailed && !Her.Hidden_ && Her.Moment == 0
		float d2 = PlayerRef.GetDistance(Her.GetReference())
		If d2 < 800.0 && d2 > 150.0 && PlayerRef.HasLOS(Her.GetReference())
			See(Stage())
			If Remark()
				Hush = 120.0
			EndIf
		EndIf
	EndIf
EndFunction

; What he sees when there is more of her than the last time.
Function See(int aiStage)
	If aiStage > SeenStage
		SeenStage = aiStage
		Debug.Notification(Notices[aiStage])
	EndIf
EndFunction

; ---------------------------------------------------------------- out of the ice

; The next thing. When she has said everything, the last few again.
Function Speak()
	If Main.Voice.Speaking(Her.Mouth) > 0.0
		; one thing at a time
		Return
	EndIf
	int n = At[1] - At[0]
	int k = Told
	If k >= n
		k = n - 3 + (Told - n) % 3
	EndIf
	Told += 1
	Say(0, k)
EndFunction

Function Say(int aiKind, int aiWhich)
	int k = At[aiKind] + aiWhich
	If k < At[aiKind + 1]
		Her.SayLine(Lines[k], Texts[k])
	EndIf
EndFunction

Function Press(int aiKind, int aiExtra, TM_HomePress akIt)
	If aiKind == 0
		OnIce()
	ElseIf aiKind == 1
		OnLatch()
	ElseIf aiKind == 2
		Close(False)
	EndIf
EndFunction

Function OnIce()
	If !InIce()
		If Shape.IsEnabled()
			Debug.Notification("The hand on the inside is there before yours is.")
		Else
			Debug.Notification("Ice, and nobody in it. It is still as tall as she is.")
		EndIf
		Return
	ElseIf Her.Moment == 2
		Her.TurnMoment()
		Return
	EndIf
	See(0)
	Greeted = True
	Hush = 40.0
	If Told == 0
		Speak()
		Return
	EndIf
	Her.SitG.SetValueInt((Told > 3 && Her.Done == 0 && !H.Folk.AnyMoment() && !H.Folk.AtTable()) as int)
	int b = IceMenu.Show()
	If b == 0
		Speak()
	ElseIf b == 1
		Her.Lead.MoveTo(Shape)
		Her.Moment = 2
		Her.Opens[0].Show()
		Debug.Notification(Her.Hints[0])
	EndIf
EndFunction

; ---------------------------------------------------------------- she notices every repair

; One thing at a time, the largest first. True if she has said something.
bool Function Remark()
	If Stage() > SaidStage
		SaidStage += 1
		MoreDawn = H.Dawns
		Say(1, SaidStage - 1)
		Return True
	EndIf
	int i = 0
	int bit = 1
	While i < 6
		If H.Room[i] == 2 && Math.LogicalAnd(SaidRooms, bit) == 0
			SaidRooms = Math.LogicalOr(SaidRooms, bit)
			Say(2, i)
			Return True
		EndIf
		bit = bit * 2
		i += 1
	EndWhile
	If H.Castle.Depth > SaidBelow
		SaidBelow += 1
		Say(4, SaidBelow - 1)
		Return True
	EndIf
	; the rooms that are nobody's heal with the hall: one of them a day, and the last not before everything is whole
	If SaidMore < At[4] - At[3] && SaidMore <= Stage() && H.Dawns > MoreDawn
		MoreDawn = H.Dawns
		SaidMore += 1
		Say(3, SaidMore - 1)
		Return True
	EndIf
	Return False
EndFunction

; Has she one? Only looks. The same questions as above, and nothing is written down.
bool Function HasRemark()
	If Stage() > SaidStage || H.Castle.Depth > SaidBelow || (SaidMore < At[4] - At[3] && SaidMore <= Stage() && H.Dawns > MoreDawn)
		Return True
	EndIf
	int i = 0
	int bit = 1
	While i < 6
		If H.Room[i] == 2 && Math.LogicalAnd(SaidRooms, bit) == 0
			Return True
		EndIf
		bit = bit * 2
		i += 1
	EndWhile
	Return False
EndFunction

; ---------------------------------------------------------------- small true things

int Function Gift(int aiNth)
	int k = aiNth % 4
	If aiNth > 3 && k > 1
		; those two only once. One of them had no business to be out, and he needs his forks
		k -= 2
	EndIf
	If k == 3
		PlayerRef.AddItem(Fork, 1, False)
	ElseIf k == 1
		PlayerRef.AddItem(Finds[1], 3, False)
	Else
		PlayerRef.AddItem(Finds[k], 1, False)
	EndIf
	Return k
EndFunction

; The balcony door, left as she asked for it.
Function OnLatch()
	If !Her.Here || Main.Stage < 100
		Debug.Notification("The latch is stiff, and very cold. It stays down.")
		Return
	EndIf
	H.Nights.LatchUp = !H.Nights.LatchUp
	SndLatch.Play(Latch[0])
	Dress()
	If H.Nights.LatchUp
		Debug.Notification("The door is on the latch. Something on the other side of it stops, and waits.")
	Else
		Debug.Notification("The latch is down again.")
	EndIf
EndFunction
