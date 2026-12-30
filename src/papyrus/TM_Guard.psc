Scriptname TM_Guard extends TM_Annex
{The last sentinel. Off duty she is one of the statues in the hall: herself, held perfectly still, and counted as one of the thirteen. Should that not look right in
the headset (CarvedG), or should she be asked for plainer, a carving stands there in her place, with nobody in it.
Up and walking she is one of TM_Folk's people, number 7. She drills him; she never fights him, and nobody else can join in, because there is no fight.}

TM_Main Property Main Auto
Actor Property PlayerRef Auto
ObjectReference Property Chip Auto
{What his lordship has scratched about her.}
TM_Resident Property Her Auto
ObjectReference[] Property Statue Auto
{Her, standing still: 0 her plinth in the hall, 1 across the hall, 2 at the lady's door, for the night, 3 by the ice, for as long as there is somebody in it.}
GlobalVariable Property CarvedG Auto
{0: on watch she is herself. 1: she is the carving.}
int[] Property StatueSeen Auto
{The parts of the place each can be seen from.}
ObjectReference[] Property Mended Auto
{The same with nothing missing, for afterwards: on her plinth, at the lady's door, and at the doorway below.}
ObjectReference Property PlinthTurned Auto
{Where the first of them looks at the room instead of the door.}
string[] Property Watch Auto
{What he notices about her when he has a look at the statue, one after the other.}
string[] Property Notices Auto
{0 the morning she stands on the other side, 1 when she steps down.}
Topic[] Property Lines Auto
string[] Property Texts Auto
int[] Property At Auto
{Where each kind begins: 0 begin, 1 left, 2 middle, 3 right, 4 near, 5 far, 6 high, 7 block, 8 a hit, 9 a block, 10 the wrong one, 11 too slow,
12 the end of it, 13 he has stopped, 14 how he did, 15 about the last raid, 16 when he asks her to stay, 17 the end.}
ObjectReference Property FloorSpot Auto
{The middle of the training floor.}
float Property FloorHalfX Auto
float Property FloorHalfY Auto
GlobalVariable Property DrillG Auto
Message Property Offer Auto
{How it goes, and 0 yes, 1 not now. The first time, and then no more.}
Message Property BoardMenu Auto
{A doorway to each button, then nobody.}
ObjectReference Property Peg Auto
ObjectReference[] Property PegSpots Auto
{One to a doorway, and the last for nobody.}
ObjectReference Property Halberd Auto
{In the rack, next to his things.}
ObjectReference Property WarmStone Auto
ObjectReference[] Property Tally Auto
{On the wall: 0 as it was, 1 with a line under it.}
MiscObject Property Pebble Auto
Ammo[] Property Arrows Auto
Spell Property Edge Auto
Sound Property SndPeg Auto
Idle Property SaluteIdle Auto
{When she greets him and when she reports, and at no other time.}

int Property Moved = 0 Auto Hidden
{0 by the ice, and then on her plinth, 1 across the hall, 2 she has stepped down.}
int Property Drilling = 0 Auto Hidden
{How many calls are left. 0: nobody is being drilled.}
bool Explained = False
; the day she last saluted him for a greeting
int Greeted = -1
int Property Good = 0 Auto Hidden
int Property Wanted = -1 Auto Hidden
{What she has called: 0 to 2 the dummies, 3 to 5 the targets, 6 his shield. -1: nothing just now.}
int Property Remark = -1 Auto Hidden
int Property Held = -1 Auto Hidden
{Which of those places she is standing at herself. -1: none of them.}
int Still = 0
; 1 she has just been put there, 2 she is taking her pose, 3 she doesn't move any more
float StillFor = 0.0
bool Redrawn = False
int MovedDawn = 0
int Looked = 0
int Was = -1
int Last = -1
int Pebbles = 0
bool Turned = False
bool Whole = False
float Slow = 0.0
float Wait = 0.0
int Score = -1                                       ; what she still has to tell him about it
float Called = 0.0

; ---------------------------------------------------------------- where she should be

int Function Meant(int aiHour)
	If aiHour < 7 || aiHour >= 22
		Return 3
	ElseIf aiHour < 12
		Return 1
	ElseIf aiHour < 14
		Return 3
	ElseIf aiHour < 17
		Return 1
	ElseIf aiHour < 19
		Return 3
	EndIf
	Return 4
EndFunction

; Which of the stones is hers just now: the plinth by day, the lady's door by night. Before she has stepped down, wherever she has got to.
int Function Post()
	If Moved == 0 && !H.Folk.People[6].Here
		Return 3
	ElseIf Moved < 2
		Return Moved
	EndIf
	int hr = H.Clock() as int
	If hr < 7 || hr >= 22
		Return 2
	EndIf
	Return 0
EndFunction

; Is she the statue, or is a carving? Behind a closed door it is always the carving: nobody lives there yet.
bool Function Herself()
	Return CarvedG.GetValueInt() == 0 && !Her.Plain && H.Step >= 2
EndFunction

; On which of those places a stone of hers stands just now, whichever kind. -1: on none.
int Function At_()
	int i = Held
	If i < 0
		i = Statue.Length - 1
		While i >= 0 && !Statue[i].IsEnabled()
			i -= 1
		EndWhile
	EndIf
	Return i
EndFunction

; What he has before him when he stands in front of it and means her. None: she is up, or he doesn't know her yet.
ObjectReference Function Stone()
	int i = At_()
	If i < 0 || !Her.Here || !Her.Hidden_
		Return None
	EndIf
	Return Figure(i)
EndFunction

; Does a statue of her stand there, whichever kind?
bool Function Stands(int i)
	Return Held == i || Statue[i].IsEnabled()
EndFunction

; What he sees there.
ObjectReference Function Figure(int i)
	If Held == i
		Return Her.Body()
	EndIf
	Return Statue[i]
EndFunction

; There, and not moving. It takes a few seconds, and only happens where he can't see it (CanStand).
Function Hold(int i)
	Actor who = Her.Body()
	Held = i
	who.EnableAI(True)
	who.MoveTo(Statue[i])
	If Held != i
		; the bell has called everybody away in that very moment, and it has the last word
		Return
	EndIf
	who.EnableNoWait()
	Her.Ready()
	; none of her errands has this number: she stays where she is
	who.SetActorValue("Variable01", 99)
	who.EvaluatePackage()
	who.SetRestrained(True)
	If !Her.Here
		; he doesn't know her yet
		who.SetDisplayName("Statue", True)
	EndIf
	Still = 1
	StillFor = 0.0
	Redrawn = False
	If Held < 0
		; the bell again, a moment later
		Still = 0
		If Her.Hidden_ || !Her.Here
			who.Disable()
		EndIf
		Loosen(Her.Body())
	EndIf
EndFunction

; She can move again, and is nowhere until she has been sent somewhere.
Function Drop()
	If Held < 0
		Return
	EndIf
	Held = -1
	Still = 0
	Her.Body().Disable()
	Loosen(Her.Body())
EndFunction

Function Loosen(Actor akWho)
	If Held < 0
		akWho.EnableAI(True)
		akWho.SetRestrained(False)
		akWho.SetDisplayName(akWho.GetActorBase().GetName(), True)
	EndIf
EndFunction

; The game has just put her there anew, and what stands still from the start has no pose at all. So she takes it again.
Function Again()
	If Held >= 0
		Her.Body().EnableAI(True)
		Still = 1
		StillFor = 0.0
	EndIf
EndFunction

; Something has been put on her while she stood there. Whether the game shows that on somebody who is held this still, nobody could say.
; So she takes her pose anew, but only once: if it doesn't help, she had better stand still.
Function Redraw()
	If Still == 3 && !Redrawn
		Redrawn = True
		Again()
	EndIf
EndFunction

Function Settle(float afDt)
	If Held < 0 || Still > 2
		Return
	EndIf
	StillFor += afDt
	If Still == 1 && StillFor > 1.0 && Her.Body().Is3DLoaded()
		If Her.Body().GetDistance(Statue[Held]) > 12.0
			Her.Body().MoveTo(Statue[Held])
		EndIf
		; a statue's clothes are looked after here: the game may have put her there anew, or a mod may be gone since
		Her.Clothe()
		Her.Body().ClearLookAt()
		Her.Body().PlayIdle(Her.Stance)
		Still = 2
		StillFor = 0.0
	ElseIf Still == 2 && StillFor > 1.0
		Her.Body().EnableAI(False)
		Still = 3
	EndIf
EndFunction

; Nobody sees a statue come or go.
bool Function CanStand(int i)
	If !Stands(i) && Statue[i].GetDistance(PlayerRef) < 420.0
		Return False
	EndIf
	Return !H.Folk.Open(StatueSeen[i])
EndFunction

; The right stone and no other. False if he is where he could see it change. abDark: he can't. aiKeep: on that place and no other.
bool Function Stand(bool abStone, bool abDark = False, int aiKeep = -1)
	int want = -1
	If abStone
		If H.Night.Phase != 0 && H.Night.Phase != 9
			; the night has stones of its own
			Return False
		EndIf
		want = Post()
		If aiKeep >= 0
			want = aiKeep
		EndIf
	EndIf
	; with thirteen people up already she has to wait, and the carving stands in for her
	bool self_ = want >= 0 && Herself() && (Held >= 0 || Her.About() || H.Folk.MayRise())
	int i = 0
	While i < Statue.Length
		bool right_ = !Stands(i)
		If i == want
			right_ = (Held == i) == self_ && Statue[i].IsEnabled() != self_
		EndIf
		If !abDark && !right_ && !CanStand(i)
			Return False
		EndIf
		i += 1
	EndWhile
	i = 0
	While i < Statue.Length
		Show(Statue[i], i == want && !self_)
		i += 1
	EndWhile
	If Held >= 0 && (!self_ || Held != want)
		Drop()
	EndIf
	If self_ && Held < 0
		Hold(want)
	EndIf
	Return True
EndFunction

Function Enter()
	If !Her.Here && Moved < 2
		Stand(True)
	EndIf
	Again()
	Along()
EndFunction

; Her own time: some days after the lady is out of the ice there is a statue on the wrong side of the hall. The morning after that she steps down.
Function Along()
	If Moved == 0 && H.Folk.People[6].Here && Stands(3)
		; there is nobody in the ice any more. Back to the hall
		Stand(True)
	ElseIf Moved == 0 && H.Folk.People[6].Here && H.Folk.People[6].Days >= 2
		If CanStand(0) && CanStand(1)
			Moved = 1
			MovedDawn = H.Dawns
			Stand(True)
		EndIf
	ElseIf Moved == 1 && H.Dawns > MovedDawn + 1 && (Held >= 0 || H.Folk.MayRise())
		ObjectReference spot = Her.Spots[0]
		If CanStand(1) && PlayerRef.GetDistance(spot) > 420.0 && (!H.Folk.Open(Her.SeenFrom[0]) || H.Folk.Behind(spot))
			Moved = 2
			Stand(False)
			Her.Arrive()
			Dress()
			H.Folk.Begin()
		EndIf
	EndIf
EndFunction

; For the bug-report power.
Function Now()
	If !Her.Here
		Moved = 2
		int i = 0
		While i < Statue.Length
			Statue[i].DisableNoWait()
			i += 1
		EndWhile
		Drop()
		Her.Arrive()
		Dress()
	EndIf
EndFunction

Function Dress()
	Show(Chip, Her.Here && Her.Days > 0)
	Show(Halberd, Her.Done >= 1)
	Show(WarmStone, Her.Done >= 2)
	Show(Tally[0], Her.Done < 4)
	Show(Tally[1], Her.Done >= 4)
	If Her.Done >= 3 && !Turned && CanStand(0)
		Turned = True
		Statue[0].MoveTo(PlinthTurned)
		If Held == 0
			Drop()
			Hold(0)
		EndIf
	EndIf
	If Her.Done >= 4 && Turned && !Whole && Statue[0].GetDistance(PlayerRef) > 420.0 && Statue[2].GetDistance(PlayerRef) > 420.0 && !H.Folk.Open(StatueSeen[0]) && !H.Folk.Open(StatueSeen[2]) && H.Night.Phase == 0
		; she has it back, and so has the stone
		Whole = True
		Statue[0].DisableNoWait()
		Statue[2].DisableNoWait()
		Statue[0] = Mended[0]
		Statue[2] = Mended[1]
		H.Nights.PostStatue = Mended[2]
		If Held >= 0
			; it is in her crown the next time he looks
			int k = Held
			Drop()
			Hold(k)
		EndIf
	EndIf
	If Her.Here
		Her.Dress()
	EndIf
	SetPeg()
EndFunction

Function Show(ObjectReference akWhat, bool abOn)
	If abOn && akWhat.IsDisabled()
		akWhat.EnableNoWait()
	ElseIf !abOn && akWhat.IsEnabled()
		akWhat.DisableNoWait()
	EndIf
EndFunction

Function Leave()
	Stop_(-1)
	If Held >= 0
		; so that she isn't found without a pose when he comes back
		Again()
	EndIf
EndFunction

Function Bell()
	Stop_(-1)
	; the night has stones of its own, and she gets up from wherever she is
	int i = 0
	While i < Statue.Length
		Show(Statue[i], False)
		i += 1
	EndWhile
	Drop()
EndFunction

int BadWas = 0
int Function Check()
	If Held >= 0 && Her.Here && !Her.Hidden_
		; she is up, whatever it says here
		Held = -1
		Still = 0
		Loosen(Her.Body())
	EndIf
	int n = 0
	int i = 0
	If Held >= 0
		n = 1
	EndIf
	While i < Statue.Length
		If Statue[i].IsEnabled()
			n += 1
		EndIf
		i += 1
	EndWhile
	If n > 1 || (n == 1 && Her.Here && !Her.Hidden_)
		i = 0
		While i < Statue.Length
			Show(Statue[i], i == Post() && Held < 0 && (!Her.Here || Her.Hidden_))
			i += 1
		EndWhile
		; things take a moment to go. It is only wrong if it was wrong last time as well
		BadWas += 1
		If BadWas > 1
			Return 1
		EndIf
		Return 0
	EndIf
	BadWas = 0
	Return 0
EndFunction

Function Tick(float afDt)
	Settle(afDt)
	If Greeted != H.Dawns && Her.About() && Her.Hailed && Her.Place > 0 && Her.Moment == 0 && H.Supper != 2 && Drilling == 0 && Score < 0 && Main.Voice.Speaking() == 0.0
		If PlayerRef.GetDistance(Her.Body()) < 620.0 && PlayerRef.HasLOS(Her.Body())
			Greet()
		EndIf
	EndIf
	If Held >= 0
		; before anybody has moved in, nobody else looks whether she is dressed
		Her.Decent()
	EndIf
	Slow += afDt
	If Slow > 8.0
		Slow = 0.0
		If Still == 3
			; said again now and then: some things in the game wake people up
			Her.Body().EnableAI(False)
		EndIf
		If !Her.Here && Moved < 2
			; a night takes every statue away. This one is wanted again
			Stand(True)
		EndIf
		Along()
		If Her.Here
			Her.Keep(Meant(H.Clock() as int))
			If Her.Hidden_
				; from the plinth to the lady's door and back
				Stand(True)
			EndIf
		EndIf
		If (Her.Done >= 3 && !Turned) || (Her.Done >= 4 && !Whole)
			Dress()
		EndIf
	EndIf
	If Moved == 1 && Was != 1 && PlayerRef.GetDistance(Statue[1]) < 1100.0 && PlayerRef.HasLOS(Figure(1))
		Was = 1
		Debug.Notification(Notices[0])
	ElseIf Moved == 2 && Was != 2 && Her.Hailed
		Was = 2
		Debug.Notification(Notices[1])
	EndIf
EndFunction

Function Press(int aiKind, int aiExtra, TM_HomePress akIt)
	If aiKind == 0
		Board()
	ElseIf aiKind == 1
		; a statue
		Debug.Notification(Watch[Looked % Watch.Length])
		Looked += 1
	EndIf
EndFunction

; ---------------------------------------------------------------- the training floor

bool Function OnFloor()
	Return Math.abs(PlayerRef.GetPositionX() - FloorSpot.GetPositionX()) < FloorHalfX && Math.abs(PlayerRef.GetPositionY() - FloorSpot.GetPositionY()) < FloorHalfY && Math.abs(PlayerRef.GetPositionZ() - FloorSpot.GetPositionZ()) < 150.0
EndFunction

; Is she where she can count, and is he where he can hit something?
bool Function CanDrill()
	Return Her.Here && !Her.Hidden_ && Her.Place == 1 && Her.Moment == 0 && Drilling == 0 && Score < 0 && OnFloor() && H.Night.Phase == 0
EndFunction

Function Drill()
	If !CanDrill()
		Return
	EndIf
	If !Explained
		If Offer.Show() != 0
			Return
		EndIf
		Explained = True
	EndIf
	Good = 0
	Wanted = -1
	Last = -1
	Drilling = 10
	Say(0, 0)
	Wait = 3.0
	RegisterForSingleUpdate(0.5)
EndFunction

Event OnUpdate()
	If Score >= 0
		If Main.Voice.Speaking(Her.Mouth) > 0.0
			; she finishes counting first
			RegisterForSingleUpdate(0.5)
			Return
		EndIf
		Salute()
		Say(14, Score)
		Score = -1
		Return
	EndIf
	If Drilling == 0
		Return
	EndIf
	If !OnFloor() || H.Night.Phase != 0 || H.Sw.Shut || !Her.Here || Her.Hidden_
		Stop_(0)
		Return
	EndIf
	If Wanted < 0
		Wait -= 0.5
		If Wait <= 0.0 && Main.Voice.Speaking(Her.Mouth) == 0.0
			Call()
		EndIf
	Else
		Called += 0.5
		If Wanted == 6 && PlayerRef.GetAnimationVariableBool("IsBlocking")
			Wanted = -1
			Wait = 99.0
			Good += 1
			Say(9, Utility.RandomInt(0, At[10] - At[9] - 1))
			Counted(1.8)
		ElseIf Called > 8.0
			Wanted = -1
			Wait = 99.0
			Say(11, Utility.RandomInt(0, At[12] - At[11] - 1))
			Counted(2.4)
		EndIf
	EndIf
	If Drilling > 0
		RegisterForSingleUpdate(0.5)
	EndIf
EndEvent

; Something with a string or a spell in his hand: the targets. Anything else: the dummies. Now and then his shield, if he has one.
Function Call()
	int r = PlayerRef.GetEquippedItemType(1)
	int k = Utility.RandomInt(0, 2)
	If r == 7 || r == 8 || r == 9 || r == 12
		k += 3
	ElseIf PlayerRef.GetEquippedShield() && Utility.RandomInt(0, 4) == 0 && Last != 6
		k = 6
	EndIf
	If k == Last
		k = (k / 3) * 3 + (k + 1) % 3
	EndIf
	Last = k
	Wanted = k
	Called = 0.0
	Say(1 + k, Utility.RandomInt(0, At[2 + k] - At[1 + k] - 1))
EndFunction

; Something on the floor has been hit. The rest of the time nobody is counting.
Function Struck(int aiWhat, ObjectReference akBy)
	If Drilling == 0 || Wanted < 0 || akBy != PlayerRef
		Return
	EndIf
	int asked = Wanted
	; first of all: the game may tell of one blow twice, and one blow is one blow. And no new call before this one has been counted
	Wanted = -1
	Wait = 99.0
	If aiWhat == asked
		Good += 1
		If Drilling % 2 == 0
			Say(8, Utility.RandomInt(0, At[9] - At[8] - 1))
		EndIf
		Counted(1.6)
	ElseIf asked == 6
		; a blow that nobody asked for. The shield is still wanted
		Wanted = 6
	Else
		Say(10, Utility.RandomInt(0, At[11] - At[10] - 1))
		Counted(2.4)
	EndIf
EndFunction

Function Counted(float afRest)
	Wanted = -1
	Wait = afRest
	Drilling -= 1
	If Drilling <= 0
		Finish()
	EndIf
EndFunction

Function Finish()
	Drilling = 0
	Wanted = -1
	Debug.Notification(Good + " of ten.")
	H.Handy[2].Scored(Good)
	int k = 0
	If Good >= 10
		k = 4
	ElseIf Good >= 8
		k = 3
	ElseIf Good >= 6
		k = 2
	ElseIf Good >= 3
		k = 1
	EndIf
	Say(12, 0)
	Score = k
	RegisterForSingleUpdate(3.5)
EndFunction

; It is over when he says so, or when he steps off the floor. -1: without a word.
Function Stop_(int aiWord)
	If aiWord < 0
		Score = -1
	EndIf
	If Drilling == 0
		Return
	EndIf
	Drilling = 0
	Wanted = -1
	UnregisterForUpdate()
	If aiWord >= 0
		Say(13, aiWord)
	EndIf
EndFunction

Function Say(int aiKind, int aiWhich)
	int k = At[aiKind] + aiWhich
	If k < At[aiKind + 1]
		Her.SayLine(Lines[k], Texts[k])
	EndIf
EndFunction

; ---------------------------------------------------------------- what she saw last night

; Called when a night is over, one way or the other. The thing most worth saying about it.
Function Saw(bool abWon, bool abLord, float afLong)
	If !Her.Here
		Return
	EndIf
	TM_Night n = H.Night
	int came = n.CrewSize()
	If !abWon
		Remark = 2
	ElseIf abLord
		Remark = 6
	ElseIf came > 1 && n.Fleds >= came - 1
		Remark = 5
	ElseIf n.KillsPlayer + n.KillsStaff + n.KillsTrap == 0
		Remark = 0
	ElseIf n.Pinches <= 1
		Remark = 3
	ElseIf n.Pinches >= 5
		Remark = 4
	ElseIf afLong > 480.0
		Remark = 7
	ElseIf afLong < 210.0
		Remark = 8
	Else
		Remark = 1
	EndIf
EndFunction

; Never on watch, never sitting, and never just to pass the time.
bool Function Salute()
	Actor b = Her.Body()
	If Held < 0 && Her.Here && b.IsEnabled() && b.GetSitState() == 0 && b.GetSleepState() == 0
		b.PlayIdle(SaluteIdle)
		Return True
	EndIf
	Return False
EndFunction

; The first time he sees her on any day: as he comes in, because a menu would hide it. If he comes from behind, then when he speaks to her.
Function Greet()
	If Greeted != H.Dawns && Salute()
		Greeted = H.Dawns
	EndIf
EndFunction

; True if she had something to say about it.
bool Function Comment()
	If Remark < 0
		Return False
	EndIf
	Salute()
	Say(15, Remark)
	Remark = -1
	Return True
EndFunction

; ---------------------------------------------------------------- one doorway

Function Board()
	If !Her.Here || Main.Stage < 100
		Debug.Notification("The way below, painted by somebody with a ruler, and one peg. Nobody to send.")
		Return
	EndIf
	int b = BoardMenu.Show()
	int n = PegSpots.Length - 1
	If b < 0 || b > n
		Return
	EndIf
	If b == n
		b = -1
	EndIf
	H.Nights.Post = b
	SndPeg.Play(Peg)
	SetPeg()
EndFunction

Function SetPeg()
	int k = H.Nights.Post
	If k < 0
		k = PegSpots.Length - 1
	EndIf
	If Peg.GetDistance(PegSpots[k]) > 0.5
		Peg.MoveTo(PegSpots[k])
	EndIf
EndFunction

; ---------------------------------------------------------------- small true things

int Function Gift(int aiNth)
	int k = aiNth % 4
	If k == 0
		PlayerRef.AddItem(Arrows[(aiNth / 4) % Arrows.Length], 9, False)
	ElseIf k == 1
		Edge.Cast(PlayerRef, PlayerRef)
	ElseIf k == 2 && Pebbles == 0
		Pebbles = 1
		PlayerRef.AddItem(Pebble, 1, False)
	Else
		PlayerRef.AddItem(H.Main.Gold, 1, False)
		Return 3
	EndIf
	Return k
EndFunction
