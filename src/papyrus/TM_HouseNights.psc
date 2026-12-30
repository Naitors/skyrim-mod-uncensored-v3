Scriptname TM_HouseNights extends Quest
{What the house brings to a night: eight small favours, who comes now that there is something worth coming for, and which
night is next. The story's own nights never pass through here.}

TM_Home Property H Auto
TM_Main Property Main Auto
TM_Night Property Night Auto
Actor Property PlayerRef Auto

; the new crews, in the same six columns as the old ones. The first of them is number 14.
ActorBase[] Property Cast Auto
int[] Property CastKind Auto
int[] Property CastNerve Auto
int[] Property CastGreed Auto
int[] Property CastGap Auto
int[] Property CastTorch Auto
int[] Property WaveStart Auto
int[] Property WaveSize Auto

ObjectReference Property LeaderMouth Auto
Topic[] Property Lines Auto
{What the last visitors' leader says: 0 at the door, 1 on the walk, 2 and 3 if she gets what she came for}
string[] Property Texts Auto

Sound Property SndSnip Auto
Sound Property SndRatchet Auto
Sound Property SndPinch Auto
Sound Property SndRing Auto
Sound Property SndCork Auto
Sound Property SndHiss Auto
Sound Property SndSnow Auto
Sound Property SndStone Auto

ObjectReference Property PostStatue Auto
{Somebody of stone. She stands in a doorway below on the nights he asks her to, and nowhere at all on the others.}
ObjectReference[] Property PostSpots Auto
{The four doorways, in the order they are walked.}
ObjectReference[] Property Snow Auto
{Falling snow, out of sight until somebody has it brought in.}

float Property RibbonAfter = 20.0 Auto
float Property RewindAfter = 25.0 Auto
float Property ThumbReach = 420.0 Auto
float Property LoneGap = 350.0 Auto
int Property MarkBite = 1 Auto
int Property RedBite = 3 Auto
int Property LidWay = 6 Auto
int Property TorchBite = 2 Auto
int Property SnowWay = 7 Auto
{Half of their walk.}
float Property SnowFor = 6.0 Auto
int Property SnowBite = 1 Auto
float Property PostNear = 330.0 Auto
float Property PostTalk = 5.0 Auto
{How long they talk it over, and then how far apart they go round her.}
float Property PostGap = 3.5 Auto

; asked for today. Kept if the night goes badly, gone by morning if it goes well.
int Property RibbonOn = -1 Auto Hidden
{Which of the staff wears it.}
bool Property BellAsked = False Auto Hidden
int Property Thumb = 0 Auto Hidden
int Property Mark = -1 Auto Hidden
bool Property LatchUp = False Auto Hidden
int Property Post = -1 Auto Hidden
{Which doorway is held tonight.}
; the sill and the lid are remembered by the house itself

bool Property TookOne = False Auto Hidden
bool Property VigilWon = False Auto Hidden
int Property LastPinches = 0 Auto Hidden
int Property LastFleds = 0 Auto Hidden
int Property Next = -1 Auto Hidden
int Property Helped = 0 Auto Hidden
{Who lent a hand tonight, one bit each.}
int Property Kept = 0 Auto Hidden

bool RibbonDone
float RibbonAt
bool BellDone
float BellAt
TM_Socket BellSock
bool ThumbDone
bool RedDone
bool LidDone
bool SnowDone
float SnowOff
bool PostThere
bool PostDone
float Began
bool Spoke
bool Ordered
int CameBits = 0
bool PamphletSeen = False

Function Setup()
	If Next == 0
		Next = -1
	EndIf
EndFunction

; ---------------------------------------------------------------- who comes

int Function Size(int aiWave)
	Return WaveSize[aiWave - 14]
EndFunction

int Function First(int aiWave)
	Return WaveStart[aiWave - 14]
EndFunction

; A house crew, one of the plain old nights, an odd one, and round again. Chosen at Dawn, so that somebody can gossip.
Function Choose()
	If H.Step < 3
		Next = -1
		Return
	EndIf
	If H.AllHome() && !VigilWon && PamphletSeen
		Next = 16
		H.Folk.Who(2).Queue(2)
		Return
	EndIf
	If H.AllHome() && !PamphletSeen
		Next = 19
		Return
	EndIf
	int turn = Kept % 3
	If turn == 0
		If H.Opened >= 2 && !Came(14)
			Next = 14
			Return
		ElseIf H.Opened >= 3 && !Came(15)
			Next = 15
			Return
		ElseIf Came(14) && Came(15) && Kept % 6 == 0
			; they do come back. They have had time to think about it.
			Next = 14 + (Kept / 6) % 2
			Return
		EndIf
	ElseIf turn == 2 && !Came(17)
		Next = 17
		Return
	ElseIf turn == 2 && Kept >= 8 && !Came(18)
		Next = 18
		Return
	EndIf
	; one of the old ones
	Next = -1
EndFunction

bool Function Came(int aiWave)
	Return Math.LogicalAnd(CameBits, Math.LeftShift(1, aiWave - 14)) != 0
EndFunction

; Which wave the chain should bring, or -1 to leave it to the older list.
int Function Take()
	Return Next
EndFunction

; Six lines about tomorrow. The one that fits.
int Function Gossip()
	If Next == 14
		Return 3
	ElseIf Next == 15
		Return 4
	ElseIf Next == 16
		Return 5
	ElseIf Next >= 17 || Main.Extras.NightsKept % 3 == 2
		Return 2
	ElseIf Main.Extras.NightsKept % 6 == 3
		Return 1
	EndIf
	Return 0
EndFunction

; ---------------------------------------------------------------- the bell

; The night is wound back, or he has walked out of it.
Function Clear()
	OffPost()
	Snowing(False)
EndFunction

Function Begin()
	Clear()
	RibbonDone = False
	RibbonAt = 0.0
	BellDone = False
	BellAt = 0.0
	BellSock = None
	ThumbDone = False
	RedDone = False
	LidDone = False
	SnowDone = False
	SnowOff = 0.0
	PostThere = False
	PostDone = False
	Began = Utility.GetCurrentRealTime()
	Spoke = False
	Ordered = False
	TookOne = False
	Helped = 0
EndFunction

bool Function Theirs()
	Return Main.Stage >= 100
EndFunction

Function Mind(int aiWho, Sound akNoise, ObjectReference akWhere)
	Helped = Math.LogicalOr(Helped, Math.LeftShift(1, aiWho))
	akNoise.Play(akWhere)
EndFunction

; Twice a second while the living are inside.
Function Tick(float afT)
	If !Theirs()
		Return
	EndIf
	If RibbonAt > 0.0 && afT >= RibbonAt
		RibbonAt = 0.0
		RibbonDone = True
		If Night.Staff[RibbonOn].Again()
			Mind(0, SndSnip, Night.Staff[RibbonOn].GetReference())
		EndIf
	EndIf
	If BellSock && afT >= BellAt
		If !Night.AnyoneNear(BellSock.CX, BellSock.CY, BellSock.HalfX + BellSock.HalfY)
			BellSock.Rearm()
			Mind(1, SndRatchet, BellSock)
			BellSock = None
		EndIf
	EndIf
	If Thumb > 0 && !ThumbDone && H.Folk.Home(2)
		PressThumb()
	EndIf
	If H.RedLeft && !RedDone && H.Folk.Home(4)
		TakeOne()
	EndIf
	If H.LidOffWell && !LidDone && H.Folk.Home(5)
		WalkTheWalls()
	EndIf
	If LatchUp && !SnowDone && H.Folk.Home(6)
		LetItSnow()
	ElseIf SnowOff > 0.0 && afT >= SnowOff
		SnowOff = 0.0
		Snowing(False)
	EndIf
	If Post >= 0 && H.Folk.Home(7) && !PostDone
		HoldThePost()
	ElseIf Post >= 0 && PostThere && PostStatue.IsEnabled()
		RoundHer()
	EndIf
	If Night.Wave == 16
		Leader()
	EndIf
EndFunction

; One of the staff has gone down.
Function OnFell(int aiStaff)
	If Theirs() && aiStaff == RibbonOn && !RibbonDone && RibbonAt == 0.0 && Night.Phase == 2 && H.Folk.Home(0)
		RibbonAt = Night.WaveT + RibbonAfter
	EndIf
EndFunction

Function OnTrap(TM_Socket akSocket)
	If !Theirs()
		Return
	EndIf
	If BellAsked && !BellDone && H.Folk.Home(1)
		BellDone = True
		BellSock = akSocket
		BellAt = Night.WaveT + RewindAfter
	EndIf
	If Mark >= 0 && akSocket.Part == Mark && H.Folk.Home(3)
		Mind(3, SndRing, akSocket)
		int i = 0
		While i < 6
			TM_Raider r = Night.Raiders[i]
			If r.InPlay() && Math.abs(r.X - akSocket.CX) < 350.0 && Math.abs(r.Y - akSocket.CY) < 350.0
				r.Shake(-MarkBite)
			EndIf
			i += 1
		EndWhile
	EndIf
EndFunction

Function PressThumb()
	int c = Thumb - 1
	If !Main.Candles[c].Lit
		Return
	EndIf
	If Night.AnyoneNear(Main.CandleX[c], Main.CandleY[c], ThumbReach)
		ThumbDone = True
		Mind(2, SndPinch, Main.Candles[c])
		Main.Candles[c].SetLit(False, 5)
		H.ThumbRef.DisableNoWait()
	EndIf
EndFunction

; The one at the back. They never count the one at the back.
Function TakeOne()
	int last = -1
	int playing = 0
	int i = 0
	While i < 6
		TM_Raider r = Night.Raiders[i]
		If r.InPlay() && r.Kind != 7
			playing += 1
			If last < 0 || r.Way < Night.Raiders[last].Way || (r.Way == Night.Raiders[last].Way && r.Slot > Night.Raiders[last].Slot)
				last = i
			EndIf
		EndIf
		i += 1
	EndWhile
	If playing < 2 || last < 0
		Return
	EndIf
	TM_Raider him = Night.Raiders[last]
	If him.Leader || him.Kind == 0 || him.Kind == 6 || him.Kind == 8 || him.Way < 4 || him.Way > 11 || him.Fighting
		Return
	EndIf
	i = 0
	While i < 6
		If i != last && Night.Raiders[i].InPlay() && Math.abs(Night.Raiders[i].X - him.X) < LoneGap && Math.abs(Night.Raiders[i].Y - him.Y) < LoneGap
			Return
		EndIf
		i += 1
	EndWhile
	Actor a = him.GetActorReference()
	If !a || PlayerRef.HasLOS(a) || PlayerRef.GetDistance(a) < 500.0
		Return
	EndIf
	RedDone = True
	TookOne = True
	Mind(4, SndCork, a)
	him.Vanish()
	i = 0
	While i < 6
		If i != last
			Night.Raiders[i].Shake(-RedBite)
		EndIf
		i += 1
	EndWhile
EndFunction

; They bring fire into a hill full of water. She only reminds them.
Function WalkTheWalls()
	bool there = False
	int i = 0
	While i < 6
		If Night.Raiders[i].InPlay() && Night.Raiders[i].Way >= LidWay && Night.Raiders[i].Kind != 7
			there = True
		EndIf
		i += 1
	EndWhile
	If !there
		Return
	EndIf
	LidDone = True
	Mind(5, SndHiss, Night.BellSpot)
	i = 0
	While i < 6
		Night.Raiders[i].LoseTorch(TorchBite)
		i += 1
	EndWhile
EndFunction

; Indoors, halfway along, and only where they are. Everybody looks up.
Function LetItSnow()
	int first = -1
	int i = 0
	While i < 6
		If Night.Raiders[i].InPlay() && Night.Raiders[i].Kind != 7 && Night.Raiders[i].Way >= SnowWay && (first < 0 || Night.Raiders[i].Way > Night.Raiders[first].Way)
			first = i
		EndIf
		i += 1
	EndWhile
	If first < 0
		Return
	EndIf
	SnowDone = True
	SnowOff = Night.WaveT + 24.0
	ObjectReference at = Night.Ways[(Night.Raiders[first].Way - 1) * 3 + 1]
	i = 0
	While i < Snow.Length
		Snow[i].MoveTo(at, 0.0, -260.0 * i, 0.0)
		i += 1
	EndWhile
	Snowing(True)
	Mind(6, SndSnow, at)
	i = 0
	While i < 6
		Night.Raiders[i].Halt(SnowFor)
		Night.Raiders[i].Shake(-SnowBite)
		i += 1
	EndWhile
EndFunction

Function Snowing(bool abOn)
	int i = 0
	While i < Snow.Length
		If abOn
			Snow[i].EnableNoWait(True)
		Else
			Snow[i].DisableNoWait(True)
		EndIf
		i += 1
	EndWhile
EndFunction

; There is a statue in the doorway that wasn't there before. She is put there when nobody at all can see it. When the first of them
; gets to her they stop, and talk it over, and then they go round her one at a time.
Function HoldThePost()
	ObjectReference spot = PostSpots[Post]
	If !PostThere
		float d = PlayerRef.GetDistance(spot)
		; the game can't always tell whether he sees a bare marker. Far off, or behind his back
		If d > 1500.0 || (d > 500.0 && Math.abs(PlayerRef.GetHeadingAngle(spot)) > 100.0 && !PlayerRef.HasLOS(spot))
			PostThere = True
			PostStatue.MoveTo(spot)
			PostStatue.EnableNoWait()
		EndIf
		Return
	EndIf
	float y = spot.GetPositionY()
	bool there = False
	int i = 0
	While i < 6
		TM_Raider r = Night.Raiders[i]
		If r.InPlay() && r.Kind != 7 && r.Y > y - PostNear && r.Y < y
			there = True
		EndIf
		i += 1
	EndWhile
	If !there
		Return
	EndIf
	PostDone = True
	Mind(7, SndStone, PostStatue)
	; nearest first
	int gone = 0
	int n = 0
	While n < 6
		int best = -1
		i = 0
		While i < 6
			TM_Raider q = Night.Raiders[i]
			If Math.LogicalAnd(gone, Math.LeftShift(1, i)) == 0 && q.InPlay() && q.Kind != 7 && q.Y < y && (best < 0 || q.Y > Night.Raiders[best].Y)
				best = i
			EndIf
			i += 1
		EndWhile
		If best < 0
			Return
		EndIf
		gone = Math.LogicalOr(gone, Math.LeftShift(1, best))
		Night.Raiders[best].Halt(PostTalk + PostGap * n)
		Night.Raiders[best].StepAside(n)
		n += 1
	EndWhile
EndFunction

; Whoever comes along later doesn't walk into her either.
Function RoundHer()
	int i = 0
	While i < 6
		TM_Raider r = Night.Raiders[i]
		If r.InPlay() && r.Kind != 7 && r.Lane == 1 && r.Y < PostSpots[Post].GetPositionY()
			r.Lane = (i % 2) * 2
		EndIf
		i += 1
	EndWhile
EndFunction

; It has gone dark, or it is over: she isn't there any more.
Function OffPost()
	If PostStatue.IsEnabled()
		PostStatue.DisableNoWait()
	EndIf
	PostDone = True
EndFunction

; A night that went badly. She will have seen that as well.
Function Lost()
	OffPost()
	Snowing(False)
	If Theirs()
		H.Folk.Guard.Saw(False, False, 0.0)
	EndIf
EndFunction

; ---------------------------------------------------------------- six lamps on the coast road

Function Leader()
	TM_Raider her = Night.Raiders[0]
	If !her.InPlay()
		Return
	EndIf
	If !Spoke && her.Way >= 2
		Spoke = True
		SayFrom(0, her.GetReference())
	ElseIf Spoke && !Ordered && her.Way >= 5 && Main.Voice.Speaking(LeaderMouth) == 0.0
		Ordered = True
		SayFrom(1, her.GetReference())
	EndIf
EndFunction

Function SayFrom(int aiLine, ObjectReference akWho)
	If !akWho
		Return
	EndIf
	LeaderMouth.MoveTo(akWho, 0.0, 0.0, 100.0)
	Main.Voice.Utter(Lines[aiLine], Texts[aiLine], LeaderMouth, akWho as Actor)
EndFunction

; ---------------------------------------------------------------- the morning after

; Called when a night has been kept, whatever kind it was.
Function Over(int aiWave)
	If !Theirs()
		Return
	EndIf
	If !Night.Chosen
		Kept += 1
	EndIf
	OffPost()
	Snowing(False)
	H.Folk.Guard.Saw(True, Night.LordWas, Utility.GetCurrentRealTime() - Began)
	LastPinches = Night.Pinches
	LastFleds = Night.Fleds
	H.Folk.MorningAfter(Helped)
	If aiWave >= 14
		CameBits = Math.LogicalOr(CameBits, Math.LeftShift(1, aiWave - 14))
	EndIf
	If aiWave == 15 && !Night.Chosen
		Main.LeaveBook(H.Left[3])
		H.Due(9)
		H.Folk.Who(3).Queue(3)
	ElseIf aiWave == 16
		VigilWon = True
		Main.LeaveBook(H.Left[4])
		H.Folk.Who(0).Queue(2)
		H.Folk.Who(1).Queue(2)
		H.Folk.Who(2).Queue(3)
		H.Folk.Who(4).Queue(1)
		H.Folk.Who(5).Queue(1)
		H.Folk.Who(6).Queue(1)
		H.Folk.Who(7).Queue(1)
	ElseIf aiWave == 17
		Main.LeaveBook(H.Left[0])
		H.Folk.Who(0).Queue(1)
	ElseIf aiWave == 18
		Main.LeaveBook(H.Left[1])
		H.Folk.Who(2).Queue(1)
	ElseIf aiWave == 19
		PamphletSeen = True
		Main.LeaveBook(H.Left[2])
		H.Folk.Who(1).Queue(1)
	EndIf
	If TookOne
		H.Folk.Who(4).Queue(2)
	EndIf
	If Mark == 4 && Math.LogicalAnd(Helped, 8) != 0
		H.Folk.Who(3).Queue(2)
	EndIf
	; asked for once, given once
	RibbonOn = -1
	BellAsked = False
	Thumb = 0
	Mark = -1
	LatchUp = False
	Post = -1
	H.Folk.Guard.SetPeg()
	H.ThumbRef.DisableNoWait()
EndFunction
