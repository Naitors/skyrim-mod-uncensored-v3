Scriptname TM_Night extends Quest
{The raid director. It ticks twice a second while something is happening and not at all when nothing is.}

TM_Main Property Main Auto
Actor Property PlayerRef Auto
TM_Raider[] Property Raiders Auto
TM_Sleeper[] Property Staff Auto
TM_Socket[] Property Sockets Auto
TM_Lord Property Lord Auto
TM_Visitor Property Visitor Auto
TM_OldMan Property OldMan Auto
ObjectReference[] Property Ways Auto
{Fourteen steps, three lanes: (step - 1) * 3 + lane}
ObjectReference[] Property BaitSpots Auto
ObjectReference[] Property LidSpots Auto
ObjectReference[] Property CandleSpots Auto
ObjectReference[] Property Spawns Auto
ObjectReference Property ExitSpot Auto
ObjectReference Property NookWake Auto
ObjectReference Property GalleryDoor Auto
ObjectReference Property BellSpot Auto
ObjectReference Property SlabSpot Auto
ObjectReference Property VoiceSpot Auto
Faction Property RaiderFaction Auto
Light Property Torch Auto
Spell Property NightSkin Auto
{Quietly takes the edge off blows while a raid is on, so one hit is never the whole story.}
ImageSpaceModifier Property GutterFade Auto

; who comes, written as flat tables so they can be tuned in one data file
ActorBase[] Property Cast Auto
int[] Property CastKind Auto
int[] Property CastNerve Auto
int[] Property CastGreed Auto
int[] Property CastGap Auto
{Tenths of a second after the one before.}
int[] Property CastTorch Auto
{0 none, 1 a good torch, 2 a cheap one}
int[] Property WaveStart Auto
int[] Property WaveSize Auto
int[] Property CandleWay Auto
{Which step of the walk each candle belongs to.}
int[] Property SocketWay Auto
float Property GutterAt = 0.17 Auto
float Property LidNeeds = 12.0 Auto
float Property RaidLimit = 720.0 Auto
float Property DarkGrace = 9.0 Auto

Sound Property BellSound Auto
Sound Property LidScrape Auto
Sound Property LongScrape Auto
Sound Property FarStep Auto
Sound Property DraughtSound Auto

; 0 quiet, 1 the bell has gone, 2 the living are inside, 3 the last of them is leaving, 4 guttering,
; 5 the last candle has died, 6 his lordship is walking, 7 a guest who isn't a raider, 8 the draught, 9 between waves,
; 10 the blessing
int Property Phase = 0 Auto Hidden
int Property Wave = 0 Auto Hidden
float Property WaveT Auto Hidden

; what happened tonight
int Property Pinches Auto Hidden
int Property TrapBits Auto Hidden
int Property TrapCount Auto Hidden
int Property KillsPlayer Auto Hidden
int Property KillsStaff Auto Hidden
int Property KillsTrap Auto Hidden
int Property Fleds Auto Hidden
int Property TimesSeen Auto Hidden
int Property Relit Auto Hidden
int Property Rebuilds Auto Hidden
bool Property BaitTaken Auto Hidden
bool Property Blessed Auto Hidden
bool Property LordWas Auto Hidden
{His lordship has walked tonight.}
bool Property Chosen = False Auto Hidden
{He asked for these himself. The night is a night like any other, but nothing counts it: TM_Main.Ring sets this and nothing else does.}
bool Property Disarms Auto Hidden
bool Property Disarmed Auto Hidden
int Property LastTrapVictim = -1 Auto Hidden
int Property LidPeak Auto Hidden

float T
float Last
float LidT
float LidSoundT
float DarkT
float NextSpawn
int Spawned
int Beat
bool Tolled
bool SkinOn
bool FromLord
int SnapCandles
int[] SnapPart
bool[] SnapArmed
bool SnapBait
bool SnapSoup
ObjectReference[] Dropped
int DroppedN
float OrderGap
int Orders
bool InTick
float InTickAt
TM_Home H

Function Setup()
	If !SnapPart
		SnapPart = new int[5]
		SnapArmed = new bool[5]
		Dropped = new ObjectReference[8]
		int i = 0
		While i < 5
			SnapPart[i] = -1
			i += 1
		EndWhile
	EndIf
EndFunction

; ---------------------------------------------------------------- who comes: the old list for the old nights, the house's own for the rest

TM_Home Function House()
	If !H
		H = TM_Home.Get()
	EndIf
	Return H
EndFunction

int Function CrewSize()
	If Wave >= 14
		Return House().Nights.Size(Wave)
	ElseIf Wave < 0
		Return 0
	EndIf
	Return WaveSize[Wave]
EndFunction

; The new crews that do as they are told.
bool Function Drilled()
	Return Wave == 2 || Wave == 15 || Wave == 16
EndFunction

; ---------------------------------------------------------------- questions other scripts ask

bool Function Quiet()
	Return Phase == 0 || Phase == 9
EndFunction

bool Function Raiding()
	Return Phase == 1 || Phase == 2
EndFunction

; While this is true the dead lie still whatever their candles say.
bool Function Hush()
	Return Phase == 5 || Phase == 6 || Phase == 7 || Phase == 10
EndFunction

bool Function Busy()
	Return Phase == 1 || Phase == 2
EndFunction

bool Function LightsKeeper(int aiKind)
	Return aiKind == 8
EndFunction

; The Captain has read the plan slightly wrong.
bool Function LightsKiller(int aiKind)
	Return Wave == 4 && (aiKind == 5 || aiKind == 6)
EndFunction

; On the last night two people do not run until there is something worth running from.
bool Function Stubborn(TM_Raider akWho)
	Return Wave == 4 && Phase == 2 && Main.Count > 0 && (akWho.Kind == 0 || akWho.Kind == 6)
EndFunction

bool Function DarkCandleNear(float afX, float afY, float afReach)
	int i = 0
	While i < 7
		If !Main.Candles[i].Lit && Math.abs(Main.CandleX[i] - afX) < afReach && Math.abs(Main.CandleY[i] - afY) < afReach
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

; The nearest candle on the part of the walk already done that is not how this person would like it.
int Function CandleFor(float afX, float afY, bool abWantLit, int aiWay)
	int best = 0
	float bestGap = 1350.0
	int i = 0
	While i < 7
		If Main.Candles[i].Lit != abWantLit && CandleWay[i] <= aiWay && !Claimed(i + 1)
			float gap = Math.abs(Main.CandleX[i] - afX) + Math.abs(Main.CandleY[i] - afY)
			If gap < bestGap
				bestGap = gap
				best = i + 1
			EndIf
		EndIf
		i += 1
	EndWhile
	Return best
EndFunction

bool Function Claimed(int aiCandle)
	int i = 0
	While i < 6
		If Raiders[i].Mode == 6 && Raiders[i].Target == aiCandle
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

bool Function CandleBehind(int aiCandle, int aiWay)
	Return CandleWay[aiCandle - 1] < aiWay - 1
EndFunction

TM_Socket Function SocketAhead(int aiWay)
	int i = 0
	While i < 5
		If SocketWay[i] == aiWay
			Return Sockets[i]
		EndIf
		i += 1
	EndWhile
	Return None
EndFunction

; The disciplined ones stay behind whoever is leading them.
bool Function MayAdvance(TM_Raider akWho)
	If !Disarms && !Drilled()
		Return True
	EndIf
	TM_Raider first = Raiders[0]
	If akWho == first || !first.InPlay()
		Return True
	EndIf
	Return akWho.Way < first.Way
EndFunction

bool Function HeldByGate(TM_Raider akWho)
	int i = 0
	While i < 5
		If Sockets[i].GateDown
			ObjectReference goal = akWho.Goal
			If i == 2
				If (akWho.X > 444.0) != (goal.GetPositionX() > 444.0)
					Return True
				EndIf
			Else
				float gy = Sockets[i].GateLine
				If (akWho.Y > gy) != (goal.GetPositionY() > gy)
					Return True
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

bool Function AnyoneNear(float afX, float afY, float afReach)
	int i = 0
	While i < 6
		If Raiders[i].StillHere() && Math.abs(Raiders[i].X - afX) < afReach && Math.abs(Raiders[i].Y - afY) < afReach
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

int Function StillHere()
	int n = 0
	int i = 0
	While i < 6
		If Raiders[i].StillHere()
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

; ---------------------------------------------------------------- the chain

Function Chain()
	If Main.Occupied()
		Debug.Notification("Not just now.")
		Return
	EndIf
	If Phase == 2
		If Tolled
			Debug.Notification("It has said what it has to say.")
		Else
			Tolled = True
			BellSound.Play(BellSpot)
			Main.Hands.Thump()
			ShakeAll(-1)
		EndIf
	ElseIf Phase == 9
		Begin(4)
	ElseIf Phase == 0
		Main.PullChain()
	EndIf
EndFunction

Function ShakeAll(int aiBy)
	int i = 0
	While i < 6
		Raiders[i].Shake(aiBy)
		i += 1
	EndWhile
EndFunction

; ---------------------------------------------------------------- a night

Function Begin(int aiWave)
	If Phase != 0 && Phase != 9
		Return
	EndIf
	If House() && H.InWing()
		Debug.Notification("Not from in here. The house wants its door bolted first.")
		Return
	EndIf
	Setup()
	Phase = 1
	Wave = aiWave
	T = 0.0
	Beat = 0
	Main.Health.Check()
	Main.Occasion()
	Zero()
	Snapshot()
	BellSound.Play(BellSpot)
	Main.Hands.Thump()
	Tick(0.5)
EndFunction

Function Zero()
	Pinches = 0
	TrapBits = 0
	TrapCount = 0
	LordWas = False
	KillsPlayer = 0
	KillsStaff = 0
	KillsTrap = 0
	Fleds = 0
	TimesSeen = 0
	Relit = 0
	Rebuilds = 0
	BaitTaken = False
	Blessed = False
	Disarmed = False
	Disarms = Wave == 1 || Wave == 6 || Wave == 14
	LastTrapVictim = -1
	Tolled = False
	Orders = 0
	OrderGap = 0.0
	LidT = 0.0
	LidSoundT = 0.0
	LidPeak = 0
	DarkT = 0.0
	WaveT = 0.0
	Spawned = 0
	NextSpawn = 0.0
	FromLord = False
	If House()
		H.Nights.Begin()
	EndIf
EndFunction

Function Snapshot()
	SnapCandles = Main.CandleBits()
	SnapBait = Main.BaitSet
	SnapSoup = Main.SoupSet
	int i = 0
	While i < 5
		SnapPart[i] = Sockets[i].Part
		SnapArmed[i] = Sockets[i].Armed
		i += 1
	EndWhile
EndFunction

Function Tick(float afIn)
	Last = Utility.GetCurrentRealTime()
	RegisterForSingleUpdate(afIn)
EndFunction

; If the director's own heartbeat is ever lost, the raiders bring it back.
Function Heartbeat()
	If Phase != 0
		float quietFor = Utility.GetCurrentRealTime() - Last
		If quietFor > 6.0 || quietFor < 0.0
			Tick(0.5)
		EndIf
	EndIf
EndFunction

; After a load: carry on from wherever this was.
Function Wake()
	Setup()
	If Phase == 4
		; interrupted halfway through a fade. Finish it.
		Beat = 0
		Tick(0.5)
	ElseIf Phase != 0
		Tick(1.0)
		int i = 0
		While i < 6
			Raiders[i].Wake()
			i += 1
		EndWhile
		i = 0
		While i < 7
			Staff[i].Wake()
			i += 1
		EndWhile
		If Phase == 6
			Lord.Wake()
		ElseIf Phase == 7
			Visitor.Wake()
		EndIf
	EndIf
EndFunction

Event OnUpdate()
	If Phase == 0
		Skin(False)
		Return
	EndIf
	float now = Utility.GetCurrentRealTime()
	If InTick && now - InTickAt < 8.0 && now >= InTickAt
		; the last heartbeat isn't finished yet. One at a time.
		RegisterForSingleUpdate(0.4)
		Return
	EndIf
	InTick = True
	InTickAt = now
	Beating(now)
	InTick = False
	If Phase != 0
		Tick(0.5)
	EndIf
EndEvent

Function Beating(float now)
	float dt = now - Last
	If dt < 0.0 || dt > 2.0
		dt = 0.5
	EndIf
	T += dt
	If !Main.InBarrow()
		Abandon()
		Return
	EndIf
	If Phase == 1
		TickBell()
	ElseIf Phase == 2
		WaveT += dt
		TickRaid(dt)
	ElseIf Phase == 3
		TickResolve()
	ElseIf Phase == 4
		TickGutter()
	ElseIf Phase == 5
		TickLastDark()
	ElseIf Phase == 6
		TickLord()
	ElseIf Phase == 7
		TickGuest()
	ElseIf Phase == 8
		TickDraught(dt)
	ElseIf Phase == 9
		TickGap()
	ElseIf Phase == 10
		TickBlessing()
	EndIf
EndFunction

; Coming back to a night that was left halfway: 6 his lordship is up, 9 the second half hasn't come yet.
Function Resume(int aiPhase)
	If Phase == 0
		Setup()
		Phase = aiPhase
		T = 0.0
		Beat = 0
		If aiPhase == 6
			Skin(True)
			Main.Silence(True)
			OldMan.Arrive()
			Main.LordWalks()
			Lord.Begin(True)
		Else
			Wave = 3
		EndIf
		Tick(1.0)
	EndIf
EndFunction

; For the bug-report power.
Function SendAllHome()
	int i = 0
	While i < 6
		If Phase == 2
			Raiders[i].Flee()
		EndIf
		i += 1
	EndWhile
	Spawned = CrewSize()
EndFunction

; ---------------------------------------------------------------- phase 1

Function TickBell()
	If Beat == 0 && T >= 1.5
		Beat = 1
		Skin(True)
		int i = 0
		While i < 7
			Staff[i].Bell()
			i += 1
		EndWhile
	ElseIf Beat == 1 && T >= 4.0
		If PlayerRef.GetPositionY() < 0.0 && T < 40.0
			; the Warden is standing in the doorway. Nobody robs a house with somebody standing in the doorway.
			Return
		ElseIf PlayerRef.GetPositionY() < 0.0
			Debug.Notification("Nobody came. It may have been you, standing in the doorway.")
			Phase = 0
			Skin(False)
			CalmAll()
			Return
		EndIf
		Beat = 2
		Main.OpenDoor()
		int i = 0
		While i < 6
			Raiders[i].Wipe()
			i += 1
		EndWhile
	ElseIf Beat == 2 && T >= 6.0
		Phase = 2
		T = 0.0
	EndIf
EndFunction

Function CalmAll()
	int i = 0
	While i < 7
		Staff[i].Calm()
		i += 1
	EndWhile
EndFunction

Function Skin(bool abOn)
	If abOn && !SkinOn
		SkinOn = True
		PlayerRef.AddSpell(NightSkin, False)
	ElseIf !abOn && SkinOn
		SkinOn = False
		PlayerRef.RemoveSpell(NightSkin)
	EndIf
EndFunction

; ---------------------------------------------------------------- phase 2

Function TickRaid(float afDt)
	If Guttering()
		Return
	EndIf
	If Spawned < CrewSize() && WaveT >= NextSpawn
		SpawnOne()
	EndIf
	FireTraps()
	TickLid(afDt)
	If House() && Phase == 2
		H.Nights.Tick(WaveT)
	EndIf
	If Phase != 2
		Return
	EndIf
	If Main.Count == 0
		If Main.LordMayWalk(Wave)
			StartLastDark()
			Return
		EndIf
		If DarkT == 0.0
			; too early for all of it. He turns over, and everyone hears him do it.
			LidScrape.Play(SlabSpot)
			Main.Say(20, SlabSpot)
		EndIf
		DarkT += afDt
		If DarkT > DarkGrace
			Main.WhyLost = 2
			Gutter()
			Return
		EndIf
	Else
		DarkT = 0.0
	EndIf
	int left = StillHere()
	If Phase != 2
		Return
	EndIf
	If Spawned >= CrewSize() && left == 0
		If Wave == 4 && Main.Count > 0
			StartDraught()
		Else
			Phase = 3
			T = 0.0
		EndIf
	ElseIf WaveT > RaidLimit
		int i = 0
		While i < 6
			Raiders[i].Leave()
			i += 1
		EndWhile
	EndIf
EndFunction

Function SpawnOne()
	int slot = Spawned
	int k
	ActorBase body
	int nerve
	int kind
	int greed
	int flame
	int gap = 0
	bool more = slot + 1 < CrewSize()
	If Wave >= 14
		TM_HouseNights n = House().Nights
		k = n.First(Wave) + slot
		body = n.Cast[k]
		nerve = n.CastNerve[k]
		kind = n.CastKind[k]
		greed = n.CastGreed[k]
		flame = n.CastTorch[k]
		If more
			gap = n.CastGap[k + 1]
		EndIf
	Else
		k = WaveStart[Wave] + slot
		body = Cast[k]
		nerve = CastNerve[k]
		kind = CastKind[k]
		greed = CastGreed[k]
		flame = CastTorch[k]
		If more
			gap = CastGap[k + 1]
		EndIf
	EndIf
	Actor who = Spawns[slot].PlaceActorAtMe(body, 4)
	Spawned += 1
	If Main.Hook == 0
		nerve -= 2
	ElseIf Main.Hook == 2
		nerve += 3
	EndIf
	If nerve < 1
		nerve = 1
	EndIf
	If Phase != 2
		; the night ended while they were still outside
		who.DisableNoWait()
		who.Delete()
		Return
	EndIf
	Raiders[slot].Setup(who, kind, nerve, greed, slot % 3, slot == 0, flame)
	If more
		NextSpawn = WaveT + gap * 0.1
	EndIf
EndFunction

Function FireTraps()
	int s = 0
	While s < 5
		TM_Socket k = Sockets[s]
		If k.Armed && !k.Firing
			int i = 0
			While i < 6
				If Raiders[i].SetsOffTraps() && Math.abs(Raiders[i].X - k.CX) < k.HalfX && Math.abs(Raiders[i].Y - k.CY) < k.HalfY
					k.Fire()
					i = 6
				EndIf
				i += 1
			EndWhile
		EndIf
		s += 1
	EndWhile
EndFunction

Function OnTrapFired(TM_Socket akSocket)
	TrapCount += 1
	int bit = Math.LeftShift(1, akSocket.Part)
	If Math.LogicalAnd(TrapBits, bit) == 0
		TrapBits += bit
	EndIf
	int i = 0
	While i < 6
		If Math.abs(Raiders[i].X - akSocket.CX) < 350.0 && Math.abs(Raiders[i].Y - akSocket.CY) < 350.0
			Raiders[i].TrapScare()
		Else
			Raiders[i].NewTrap()
		EndIf
		i += 1
	EndWhile
	If House()
		H.Nights.OnTrap(akSocket)
	EndIf
EndFunction

Function HitBox(TM_Socket akSocket, float afShare, float afStagger)
	int i = 0
	While i < 6
		If Raiders[i].StillHere() && Math.abs(Raiders[i].X - akSocket.CX) < akSocket.HalfX + 24.0 && Math.abs(Raiders[i].Y - akSocket.CY) < akSocket.HalfY + 24.0
			Raiders[i].TrapHit(afShare, afStagger, akSocket)
		EndIf
		i += 1
	EndWhile
EndFunction

Function TickLid(float afDt)
	bool pushing = False
	int i = 0
	While i < 6
		If Raiders[i].AtLid && !Raiders[i].Fighting
			pushing = True
		EndIf
		i += 1
	EndWhile
	If !pushing
		LidT = 0.0
		LidSoundT = 0.0
		Return
	EndIf
	LidT += afDt
	LidSoundT -= afDt
	If LidSoundT <= 0.0
		; somebody is leaning on four thousand years of quiet. It carries.
		LidSoundT = 3.0
		LidScrape.Play(SlabSpot)
	EndIf
	If LidT as int > LidPeak
		LidPeak = LidT as int
	EndIf
	If LidT >= LidNeeds
		Main.WhyLost = 1
		Gutter()
	EndIf
EndFunction

Function OnCandle(TM_Candle akCandle, int aiWho)
	If aiWho == 1 && !akCandle.Lit
		Pinches += 1
	EndIf
	If Phase != 2 || akCandle.Number > 7
		Return
	EndIf
	float cx = Main.CandleX[akCandle.Number - 1]
	float cy = Main.CandleY[akCandle.Number - 1]
	int by = -2
	If akCandle.Lit
		by = 2
	ElseIf aiWho == 2
		by = 0
	EndIf
	int i = 0
	While i < 6
		If Math.abs(Raiders[i].X - cx) < 640.0 && Math.abs(Raiders[i].Y - cy) < 640.0
			Raiders[i].Shake(by)
		EndIf
		i += 1
	EndWhile
EndFunction

Function OnRaiderDown(TM_Raider akWho, Actor akKiller, bool abInPlay)
	If akKiller == PlayerRef
		KillsPlayer += 1
	ElseIf LastTrapVictim == akWho.Slot
		KillsTrap += 1
	Else
		KillsStaff += 1
	EndIf
	int i = 0
	While i < 6
		If Raiders[i] != akWho && Math.abs(Raiders[i].X - akWho.X) + Math.abs(Raiders[i].Y - akWho.Y) < 1200.0
			Raiders[i].Shake(-3)
		EndIf
		i += 1
	EndWhile
EndFunction

Function OnRaiderFled(TM_Raider akWho)
	Fleds += 1
	int i = 0
	While i < 5
		Sockets[i].LetOut()
		i += 1
	EndWhile
EndFunction

Function OnRaiderGone(TM_Raider akWho)
	Main.OnGone(akWho)
EndFunction

Function OnRebuild(ObjectReference akThane)
	Rebuilds += 1
	int i = 0
	While i < 6
		Raiders[i].SawRebuild(akThane)
		i += 1
	EndWhile
EndFunction

Function KeepTorch(ObjectReference akTorch)
	If akTorch
		int at = DroppedN
		DroppedN = (at + 1) % 8
		ObjectReference old = Dropped[at]
		Dropped[at] = akTorch
		If old
			old.Delete()
		EndIf
	EndIf
EndFunction

Function SweepTorches()
	int i = 0
	While i < 8
		ObjectReference old = Dropped[i]
		Dropped[i] = None
		If old
			old.DisableNoWait()
			old.Delete()
		EndIf
		i += 1
	EndWhile
	DroppedN = 0
EndFunction

; ---------------------------------------------------------------- the lamplighter gets what he came for

bool Function TryBlessing(TM_Raider akWho)
	If Main.Count < 7 || KillsPlayer + KillsStaff + KillsTrap > 0
		Return False
	EndIf
	int i = 1
	While i < 7
		If Staff[i].Mode != 0 && Staff[i].Mode != 4
			Return False
		EndIf
		i += 1
	EndWhile
	If Phase != 2
		Return False
	EndIf
	Phase = 10
	T = 0.0
	Beat = 0
	Blessed = True
	i = 0
	While i < 6
		Raiders[i].Freeze()
		i += 1
	EndWhile
	CalmAll()
	Return True
EndFunction

Function TickBlessing()
	TM_Raider who = Raiders[0]
	If Wave == 16
		TickSisters(who)
		Return
	ElseIf Main.Voice.Speaking() > 0.0
		Return
	EndIf
	If Beat == 0 && T >= 1.5
		Beat = 1
		Main.Say(10, who.GetReference())
	ElseIf Beat == 1 && T >= 7.5
		Beat = 2
		Main.Say(11, who.GetReference())
	ElseIf Beat == 2 && T >= 13.5
		Beat = 3
		Main.Say(12, who.GetReference())
	ElseIf Beat == 3 && T >= 17.0
		Beat = 4
		int i = 0
		While i < 6
			Raiders[i].Leave()
			i += 1
		EndWhile
	ElseIf Beat == 4 && (StillHere() == 0 || T > 130.0)
		Phase = 3
		T = 0.0
	EndIf
EndFunction

; The same grace, from somebody who came with a list.
Function TickSisters(TM_Raider akWho)
	If Main.Voice.Speaking() > 0.0
		Return
	ElseIf Beat == 0 && T >= 1.5
		Beat = 1
		House().Nights.SayFrom(2, akWho.GetReference())
	ElseIf Beat == 1 && T >= 9.0
		Beat = 2
		House().Nights.SayFrom(3, akWho.GetReference())
	ElseIf Beat == 2 && T >= 15.0
		Beat = 4
		int i = 0
		While i < 6
			Raiders[i].Leave()
			i += 1
		EndWhile
	ElseIf Beat == 4 && (StillHere() == 0 || T > 130.0)
		Phase = 3
		T = 0.0
	EndIf
EndFunction

; Three orders, in order, while she is still there to give them.
Function Order()
	If Orders < 3 && WaveT >= OrderGap && Raiders[0].Kind == 6 && Raiders[0].InPlay()
		OrderGap = WaveT + 14.0
		Main.Say(Orders, Raiders[0].GetReference())
		Orders += 1
	EndIf
EndFunction

; ---------------------------------------------------------------- phase 3

Function TickResolve()
	If T < 4.0
		Return
	EndIf
	Skin(False)
	SweepTorches()
	Finish()
EndFunction

Function Finish()
	If Wave == 3
		Phase = 9
		T = 0.0
		Main.WaveOneWon()
	Else
		Phase = 0
		CalmAll()
		Main.NightWon(Wave)
	EndIf
EndFunction

; Between the two waves of the last night: long enough to rearm something, short enough to mind.
Function TickGap()
	If T > 75.0 && !Main.Occupied()
		Begin(4)
	EndIf
EndFunction

; ---------------------------------------------------------------- when it goes badly

bool Function Guttering()
	If PlayerRef.GetActorValuePercentage("Health") < GutterAt
		Main.WhyLost = 3
		Gutter()
		Return True
	EndIf
	Return False
EndFunction

Function Gutter()
	If Phase == 4
		Return
	EndIf
	FromLord = Phase == 6
	Phase = 4
	T = 0.0
	Beat = 0
	PlayerRef.SetGhost(True)
	Main.SndGutter.Play(PlayerRef)
	GutterFade.Apply()
	Tick(0.5)
EndFunction

Function TickGutter()
	If Beat == 0 && T >= 1.5
		; dark by now
		Beat = 1
		PlayerRef.StopCombatAlarm()
		PlayerRef.MoveTo(NookWake)
		PlayerRef.RestoreActorValue("Health", 9999.0)
		PlayerRef.SetGhost(False)
		If FromLord
			Lord.Reset()
			Main.AllCandles(0)
		Else
			Rewind()
		EndIf
		T = 0.0
	ElseIf Beat == 1 && T >= 2.0
		If FromLord
			Phase = 6
			T = 0.0
			Beat = 0
			Main.Tally(True)
			Lord.Begin(True)
		Else
			Phase = 0
			Skin(False)
			Main.Tally(False)
			If Wave == 4
				Phase = 9
				T = 0.0
			EndIf
		EndIf
	EndIf
EndFunction

; Everything back to the moment before the bell.
Function Rewind()
	int i = 0
	While i < 6
		Raiders[i].Wipe()
		i += 1
	EndWhile
	If House()
		H.Nights.Clear()
	EndIf
	SweepTorches()
	Main.ShutDoor()
	Main.AllCandles(SnapCandles)
	i = 0
	While i < 5
		Sockets[i].Restore(SnapPart[i], SnapArmed[i])
		i += 1
	EndWhile
	Main.RestoreOfferings(SnapBait, SnapSoup)
	i = 0
	While i < 7
		Staff[i].Restore(Main.CandleLit(Staff[i].CandleNumber))
		i += 1
	EndWhile
	OldMan.Hide()
EndFunction

; The Warden walked out, was carried off, or loaded somewhere else. Nothing here waits for anyone; it just hasn't happened yet.
Function Abandon()
	Skin(False)
	If Phase == 7
		Visitor.Finish()
		Phase = 0
		Main.VisitorDone(False)
		WakeByCandle()
		Return
	EndIf
	bool lordly = Phase == 5 || Phase == 6 || (Phase == 4 && FromLord)
	If Phase == 4
		PlayerRef.SetGhost(False)
	EndIf
	int was = Phase
	Phase = 0
	If lordly
		Lord.Reset()
		int i = 0
		While i < 6
			Raiders[i].Wipe()
			i += 1
		EndWhile
		Main.AllCandles(0)
		Main.LordPending = True
		; the stillness belongs to the barrow. It doesn't follow anyone home.
		Main.Silence(False)
	ElseIf was == 3
		; they were already gone
		SweepTorches()
		Finish()
	ElseIf was != 9
		Rewind()
		If Wave == 4
			Main.WavePending = True
		EndIf
	Else
		Main.WavePending = True
	EndIf
	If Main.InBarrow()
		; gone for less than a breath
		Main.PickUp()
	EndIf
EndFunction

; ---------------------------------------------------------------- the draught

; Past the point where relighting does any good.
bool Function Settled()
	Return T > 30.0
EndFunction

Function StartDraught()
	Phase = 8
	T = 0.0
	NextSpawn = 3.0
	DraughtSound.Play(VoiceSpot)
	Main.Say(21, VoiceSpot)
EndFunction

; An open door, a cold night, and nobody left to stand in the way of it.
Function TickDraught(float afDt)
	If Main.Count == 0
		StartLastDark()
		Return
	EndIf
	If T >= NextSpawn
		float gap = 2.4
		If T > 30.0
			gap = 0.6
		EndIf
		NextSpawn = T + gap
		int i = 0
		While i < 7
			If Main.Candles[i].Lit
				Main.Candles[i].SetLit(False, 4)
				i = 7
			EndIf
			i += 1
		EndWhile
	EndIf
	If T > 90.0
		Main.AllCandles(0)
	EndIf
EndFunction

; ---------------------------------------------------------------- the last candle

Function StartLastDark()
	Phase = 5
	LordWas = True
	House().Nights.Clear()
	; he has all the patience in the world, until he has begun
	Lord.Reset()
	Lord.Fresh()
	T = 0.0
	Beat = 0
	Skin(True)
	Main.Silence(True)
	int i = 0
	While i < 6
		Raiders[i].Freeze()
		i += 1
	EndWhile
	i = 0
	While i < 7
		Staff[i].Rest()
		i += 1
	EndWhile
	Staff[0].Calm()
	Main.OpenDoor()
	OldMan.Arrive()
EndFunction

Function TickLastDark()
	If Beat == 0 && T >= 2.5
		Beat = 1
		LongScrape.Play(SlabSpot)
		Lord.OpenSlab()
	ElseIf Beat == 1 && T >= 7.0
		; he never gets up while the Warden is close enough to touch
		If PlayerRef.GetDistance(SlabSpot) < 720.0
			If T < 25.0
				Return
			ElseIf T < 40.0
				Main.Walk.Fade()
				T = 40.0
				Return
			EndIf
			PlayerRef.MoveTo(GalleryDoor)
			Debug.Notification("Your feet had the sense to leave.")
		EndIf
		Beat = 2
		T = 7.0
		FarStep.Play(SlabSpot)
	ElseIf Beat == 2 && T >= 9.5
		Beat = 3
		FarStep.Play(SlabSpot)
		Lord.Rise()
	ElseIf Beat == 3 && T >= 12.5
		Beat = 4
		; Ketil first. It is always Ketil.
		int i = 0
		While i < 6
			If Raiders[i].Kind == 0
				Raiders[i].Flee()
			EndIf
			i += 1
		EndWhile
	ElseIf Beat == 4 && T >= 14.0
		Beat = 5
		int i = 0
		While i < 6
			Raiders[i].Flee()
			i += 1
		EndWhile
	ElseIf Beat == 5 && (T >= 22.0 || StillHere() == 0)
		Beat = 0
		Phase = 6
		T = 0.0
		Main.LordWalks()
		Lord.Begin()
	EndIf
EndFunction

Function TickLord()
	If Guttering()
		Return
	EndIf
	If T > 2400.0
		; three quarters of an hour is as long as anybody's patience
		Lord.Enough()
	ElseIf !Lord.Done
		Lord.Heart()
	EndIf
	If Lord.Done
		Phase = 0
		Skin(False)
		Main.Silence(False)
		SweepTorches()
		Main.LordLiesDown()
	EndIf
EndFunction

; ---------------------------------------------------------------- guests

Function BeginVisit()
	If Phase == 0
		Setup()
		Wave = -1
		Phase = 7
		T = 0.0
		Beat = 0
		BellSound.Play(BellSpot)
		int i = 1
		While i < 7
			Staff[i].Rest()
			i += 1
		EndWhile
		Tick(0.5)
	EndIf
EndFunction

Function TickGuest()
	If Beat == 0 && T >= 4.0
		Beat = 1
		Main.OpenDoor()
		Visitor.Begin()
	ElseIf Beat == 1 && (Visitor.Done || T > 300.0)
		Visitor.Finish()
		Phase = 0
		Main.VisitorDone(True)
		WakeByCandle()
	EndIf
EndFunction

; After a hush: anyone whose candle is out gets back up.
Function WakeByCandle()
	int i = 1
	While i < 7
		If !Main.CandleLit(Staff[i].CandleNumber)
			Staff[i].Rouse()
		EndIf
		i += 1
	EndWhile
EndFunction
