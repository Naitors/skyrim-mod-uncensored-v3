Scriptname TM_Raider extends ReferenceAlias
{One living person walking into the dark. Nerve, greed, a route, and a watchdog so nobody ever gets stuck.}

TM_Main Property Main Auto
TM_Night Property Night Auto
int Property Slot Auto
Actor Property PlayerRef Auto

; modes: 0 empty, 1 walking in, 2 looking at the gold, 3 at the lid, 4 running, 5 down or gone, 6 seeing to a candle,
; 7 standing still because something is very wrong, 8 leaving politely, 9 body waiting to be tidied away
; kinds: 0 Ketil, 1 amateur, 2 professional, 3 Vesna, 4 temple guard, 5 mercenary, 6 the Captain, 7 not here to rob anyone,
; 8 Brother Aldous
int Property Mode = 0 Auto Hidden
int Property Nerve Auto Hidden
int Property Greed Auto Hidden
int Property Kind Auto Hidden
int Property Lane Auto Hidden
int Property Way Auto Hidden
float Property X Auto Hidden
float Property Y Auto Hidden
bool Property Fled Auto Hidden
bool Property Killed Auto Hidden
bool Property AtLid Auto Hidden
bool Property Leader Auto Hidden
bool Property Fighting Auto Hidden
int Property Target Auto Hidden
ObjectReference Property Goal Auto Hidden

Actor Me
float Patience
float LastGap
float FightFor
float SeenGap
float Doing
float Dt
float Last
bool Baited
bool TorchOut
bool TorchWeak
bool SkullSeen
int DeadSeen
int TurnsBack
bool TrapHurt
bool Nudged
int RestedAt
int Scares
bool Searched
float Held = 0.0
float Told = 0.0
bool Aside = False
float Property TICK = 0.6 AutoReadOnly

Function Setup(Actor akWho, int aiKind, int aiNerve, int aiGreed, int aiLane, bool abLeader, int aiTorch)
	Mode = 1
	Me = akWho
	ForceRefTo(akWho)
	Kind = aiKind
	Nerve = aiNerve
	Greed = aiGreed
	Lane = aiLane
	Leader = abLeader
	TorchWeak = aiTorch == 2
	Way = 1
	Fled = False
	Killed = False
	AtLid = False
	Baited = False
	TorchOut = False
	SkullSeen = False
	TrapHurt = False
	Nudged = False
	Fighting = False
	DeadSeen = 0
	TurnsBack = 0
	Target = 0
	RestedAt = 0
	Scares = 0
	Searched = False
	Held = 0.0
	Aside = False
	Patience = 0.0
	FightFor = 0.0
	SeenGap = 0.0
	LastGap = 99999.0
	Doing = 0.0
	Last = Utility.GetCurrentRealTime()
	X = Me.GetPositionX()
	Y = Me.GetPositionY()
	If aiTorch > 0
		Me.AddItem(Night.Torch, 1, True)
		Me.EquipItem(Night.Torch, False, True)
	EndIf
	If Kind == 7
		Me.SetGhost(True)
	EndIf
	If Mode == 1
		WalkTo(Way * 10 + Lane, Night.Ways[(Way - 1) * 3 + Lane])
		RegisterForSingleUpdate(TICK)
	EndIf
EndFunction

; After a load.
Function Wake()
	If Mode != 0 && Mode != 5
		RegisterForSingleUpdate(TICK)
	EndIf
EndFunction

bool Function SetsOffTraps()
	Return Kind != 7 && (Mode == 1 || Mode == 2 || Mode == 3 || Mode == 6)
EndFunction

; Empty the slot. The actor is removed for good.
Function Wipe()
	UnregisterForUpdate()
	Mode = 0
	AtLid = False
	If Me
		Me.DisableNoWait()
		Me.Delete()
		; let go of the name a little later: another script may still be halfway through a sentence about them
		RegisterForSingleUpdate(3.0)
	EndIf
	Clear()
EndFunction

bool Function InPlay()
	Return Mode == 1 || Mode == 2 || Mode == 3 || Mode == 6 || Mode == 7
EndFunction

bool Function StillHere()
	Return Mode != 0 && Mode != 5 && Mode != 9
EndFunction

Function WalkTo(int aiPackage, ObjectReference akGoal)
	Goal = akGoal
	Me.SetActorValue("Variable01", aiPackage)
	Me.EvaluatePackage()
	Patience = 0.0
	LastGap = 99999.0
	Nudged = False
EndFunction

Event OnUpdate()
	If Mode == 0
		Me = None
		Return
	ElseIf Mode == 5 || !Me
		Return
	EndIf
	float now = Utility.GetCurrentRealTime()
	Dt = now - Last
	If Dt < 0.0 || Dt > 2.5
		Dt = TICK
	EndIf
	Last = now
	If Mode == 9
		TidyAway()
		Return
	EndIf
	If Me.IsDead()
		Down(None)
		Return
	EndIf
	X = Me.GetPositionX()
	Y = Me.GetPositionY()
	If !Searched
		Searched = True
		Main.OwnThings(Me, False)
	EndIf
	If Mode == 4 || Mode == 8
		TickLeaving()
	ElseIf Mode == 7
		; listening
	Else
		Look()
		If Held > 0.0 && InPlay()
			TickHeld()
		ElseIf InPlay()
			TickRaid()
		EndIf
	EndIf
	If Mode != 0 && Mode != 5
		RegisterForSingleUpdate(TICK)
	EndIf
	Night.Heartbeat()
EndEvent

; ---------------------------------------------------------------- what they see

Function Look()
	If Kind == 7
		Return
	EndIf
	; the dead, standing up. Each of them counts once.
	int bit = 1
	int i = 0
	While i < 7
		If Math.LogicalAnd(DeadSeen, bit) == 0 && Night.Staff[i].Standing()
			If Me.GetDistance(Night.Staff[i].GetReference()) < 950.0 && Me.HasLOS(Night.Staff[i].GetReference())
				DeadSeen += bit
				Shake(-2)
			EndIf
		EndIf
		bit = bit * 2
		i += 1
	EndWhile
	; a person is a relief
	SeenGap -= Dt
	If SeenGap <= 0.0 && InPlay() && Me.GetDistance(PlayerRef) < 1500.0
		If PlayerRef.IsDetectedBy(Me) && Me.HasLOS(PlayerRef)
			SeenGap = 20.0
			Night.TimesSeen += 1
			Shake(2)
		EndIf
	EndIf
	; damp wicks
	If TorchWeak && !TorchOut && InPlay() && Night.DarkCandleNear(X, Y, 270.0)
		LoseTorch(2)
	EndIf
EndFunction

; Whatever he was carrying to see by has gone out.
Function LoseTorch(int aiBy)
	If TorchOut || !InPlay() || Me.GetItemCount(Night.Torch) == 0
		Return
	EndIf
	TorchOut = True
	Me.UnequipItem(Night.Torch, False, True)
	Me.RemoveItem(Night.Torch, 1, True)
	Main.SndTorchOut.Play(Me)
	Shake(-aiBy)
EndFunction

; The one at the back. He'll wake in the snow. Counted as frightened off, because he will be.
Function Vanish()
	If !InPlay()
		Return
	EndIf
	If Me.GetItemCount(Night.Torch) > 0
		Me.UnequipItem(Night.Torch, False, True)
		ObjectReference t = Me.DropObject(Night.Torch, 1)
		Night.KeepTorch(t)
	EndIf
	AtLid = False
	Mode = 5
	Fled = True
	Me.DisableNoWait()
	Night.OnRaiderFled(Self)
	Night.OnRaiderGone(Self)
EndFunction

Function Shake(int aiBy)
	If !InPlay() || Kind == 7
		Return
	EndIf
	Nerve += aiBy
	If Nerve > 20
		Nerve = 20
	EndIf
	If Nerve <= 0
		If Night.Stubborn(Self)
			Nerve = 1
		Else
			Flee()
		EndIf
	EndIf
EndFunction

Function Flee()
	If Mode == 4 || Mode == 5 || Mode == 0 || Mode == 9
		Return
	EndIf
	Mode = 4
	Fled = True
	AtLid = False
	Doing = 0.0
	Me.EnableAI(True)
	Me.RemoveFromFaction(Night.RaiderFaction)
	Me.SetActorValue("Aggression", 0)
	Me.SetActorValue("Confidence", 0)
	Me.StopCombat()
	If Me.GetItemCount(Night.Torch) > 0
		Me.UnequipItem(Night.Torch, False, True)
		ObjectReference t = Me.DropObject(Night.Torch, 1)
		Night.KeepTorch(t)
	EndIf
	Main.SndYelp.Play(Me)
	WalkTo(230, Night.ExitSpot)
	Night.OnRaiderFled(Self)
EndFunction

; Finished here, no hard feelings.
Function Leave()
	If Mode == 4 || Mode == 5 || Mode == 0 || Mode == 9
		Return
	EndIf
	Mode = 8
	AtLid = False
	Doing = 0.0
	Me.RemoveFromFaction(Night.RaiderFaction)
	Me.SetActorValue("Aggression", 0)
	Me.StopCombat()
	WalkTo(231, Night.ExitSpot)
EndFunction

; Something in the way that he would rather think about first.
Function Halt(float afFor)
	If !InPlay() || Mode == 7 || Kind == 7 || Fighting
		Return
	EndIf
	If Held <= 0.0
		Told = Me.GetActorValue("Variable01")
		Me.SetActorValue("Variable01", 250)
		Me.EvaluatePackage()
	EndIf
	Held = afFor
	AtLid = False
EndFunction

; Not down the middle, if somebody is standing there. For those who have stopped.
Function StepAside(int aiNth)
	If Held > 0.0 && Lane == 1
		Lane = (aiNth % 2) * 2
		Aside = True
	EndIf
EndFunction

Function TickHeld()
	Held -= Dt
	If Held <= 0.0 || Me.IsInCombat()
		Held = 0.0
		Patience = 0.0
		LastGap = 99999.0
		If Aside
			; on, but past her and not through her
			Aside = False
			BackToRoute()
			Return
		EndIf
		Me.SetActorValue("Variable01", Told)
		Me.EvaluatePackage()
	EndIf
EndFunction

; Every living thing stands still and listens.
Function Freeze()
	If InPlay()
		Mode = 7
		Held = 0.0
		AtLid = False
		Me.StopCombat()
		Me.SetActorValue("Variable01", 250)
		Me.EvaluatePackage()
	EndIf
EndFunction

Function TickLeaving()
	Doing += Dt
	float gap = Me.GetDistance(Night.ExitSpot)
	bool gone = gap < 190.0
	If !gone && Doing > 25.0 && gap > LastGap - 40.0
		; not getting anywhere
		Patience += Dt
		If Patience > 3.0
			Me.StopCombat()
			Me.EvaluatePackage()
			If Patience > 9.0 && !PlayerRef.HasLOS(Me)
				gone = True
			EndIf
		EndIf
	Else
		LastGap = gap
	EndIf
	If Doing > 90.0
		gone = True
	EndIf
	If gone
		Mode = 5
		Night.OnRaiderGone(Self)
		Me.DisableNoWait()
	EndIf
EndFunction

; ---------------------------------------------------------------- the walk in

Function TickRaid()
	Fighting = Me.IsInCombat()
	If Fighting
		FightFor += Dt
		AtLid = False
		If FightFor > 25.0
			; swinging at nothing, or at a wall
			FightFor = 0.0
			Me.StopCombat()
			Me.EvaluatePackage()
		EndIf
		Return
	EndIf
	If FightFor > 0.0
		FightFor = 0.0
		Me.EvaluatePackage()
	EndIf
	If Night.HeldByGate(Self)
		Patience = 0.0
		Return
	EndIf
	If Mode == 2
		TickBait()
		Return
	ElseIf Mode == 6
		TickCandle()
		Return
	ElseIf Mode == 3
		TickLid()
		Return
	EndIf
	If WantsCandle()
		Return
	EndIf
	float gap = Me.GetDistance(Goal)
	If gap < 105.0
		Arrive()
	Else
		Watchdog(gap, Goal)
	EndIf
EndFunction

Function Arrive()
	If Kind == 7 && Way >= 8
		; far enough to see what they came to see
		Doing += Dt
		Patience = 0.0
		If Doing > 12.0
			Leave()
		EndIf
		Return
	EndIf
	If !Night.MayAdvance(Self)
		Patience = 0.0
		Return
	EndIf
	; nobody walks straight through a tomb. They stop, hold up a light, and tell each other it's nothing.
	If RestedAt != Way
		Doing += Dt
		Patience = 0.0
		If Doing < Pause()
			Return
		EndIf
		Doing = 0.0
		RestedAt = Way
	EndIf
	; whoever leads the clever ones stops and fixes the first thing they find
	If Leader && Night.Disarms && !Night.Disarmed
		TM_Socket s = Night.SocketAhead(Way)
		If s && s.Armed
			Doing += Dt
			Patience = 0.0
			If Doing < 4.0
				Return
			EndIf
			Doing = 0.0
			Night.Disarmed = True
			s.Disarm()
		EndIf
	EndIf
	If Way == 5 && Greed > 1 && !Baited && Main.BaitSet
		Baited = True
		Mode = 2
		Doing = 0.0
		Night.BaitTaken = True
		WalkTo(200 + Lane, Night.BaitSpots[Lane])
		Return
	EndIf
	If Way >= 14
		Mode = 3
		WalkTo(210 + Lane, Night.LidSpots[Lane])
		Return
	EndIf
	If Kind == 8 && Way == 9 && Night.TryBlessing(Self)
		Return
	EndIf
	Way += 1
	WalkTo(Way * 10 + Lane, Night.Ways[(Way - 1) * 3 + Lane])
EndFunction

; How long this one stands about at this corner. Always the same for the same person and the same corner.
float Function Pause()
	float base = 2.2
	If Kind <= 1
		base = 3.0
	ElseIf Kind == 7
		base = 0.6
	EndIf
	Return base + ((Slot * 7 + Way * 3) % 5) * 0.55
EndFunction

Function TickBait()
	ObjectReference spot = Night.BaitSpots[Lane]
	float gap = Me.GetDistance(spot)
	If gap < 90.0
		Doing += Dt
		Patience = 0.0
		If Doing >= 6.0 * Greed || !Main.BaitSet
			Mode = 1
			Doing = 0.0
			Way = 6
			WalkTo(Way * 10 + Lane, Night.Ways[(Way - 1) * 3 + Lane])
		EndIf
	Else
		Watchdog(gap, spot)
	EndIf
EndFunction

Function TickLid()
	ObjectReference spot = Night.LidSpots[Lane]
	float gap = Me.GetDistance(spot)
	AtLid = gap < 100.0
	If !AtLid
		Watchdog(gap, spot)
	EndIf
EndFunction

; ---------------------------------------------------------------- people with opinions about candles

bool Function WantsCandle()
	If !Night.LightsKeeper(Kind) && !Night.LightsKiller(Kind)
		Return False
	EndIf
	bool wantLit = Night.LightsKeeper(Kind)
	int n = Night.CandleFor(X, Y, wantLit, Way)
	If n == 0
		Return False
	EndIf
	If Night.CandleBehind(n, Way)
		If TurnsBack >= 3
			Return False
		EndIf
		TurnsBack += 1
	EndIf
	Target = n
	Mode = 6
	Doing = 0.0
	WalkTo(220 + n, Night.CandleSpots[n - 1])
	If !wantLit
		Night.Order()
	EndIf
	Return True
EndFunction

Function TickCandle()
	TM_Candle c = Main.Candles[Target - 1]
	bool wantLit = Night.LightsKeeper(Kind)
	If c.Lit == wantLit
		BackToRoute()
		Return
	EndIf
	ObjectReference spot = Night.CandleSpots[Target - 1]
	float gap = Me.GetDistance(spot)
	If gap < 95.0
		Patience = 0.0
		Doing += Dt
		float need = 4.0
		If !wantLit
			need = 2.5
		EndIf
		If Doing >= need
			If wantLit
				Night.Relit += 1
			EndIf
			c.SetLit(wantLit, 2)
			BackToRoute()
		EndIf
	Else
		Watchdog(gap, spot)
	EndIf
EndFunction

Function BackToRoute()
	Mode = 1
	Doing = 0.0
	WalkTo(Way * 10 + Lane, Night.Ways[(Way - 1) * 3 + Lane])
EndFunction

; ---------------------------------------------------------------- never stuck

Function Watchdog(float afGap, ObjectReference akGoal)
	If afGap < LastGap - 25.0
		LastGap = afGap
		Patience = 0.0
		Nudged = False
		Return
	EndIf
	Patience += Dt
	If Patience > 90.0
		Flee()
	ElseIf Patience > 40.0
		If !PlayerRef.HasLOS(Me) && PlayerRef.GetDistance(akGoal) > 500.0
			Me.MoveTo(akGoal)
			Me.EvaluatePackage()
			LastGap = 99999.0
		EndIf
	ElseIf Patience > 20.0 && !Nudged
		Nudged = True
		Me.EvaluatePackage()
	EndIf
EndFunction

; ---------------------------------------------------------------- things that happen to them

; afShare is a share of their full health. The staff's traps are fair about it.
Function TrapHit(float afShare, float afStagger, ObjectReference akTrap)
	If !Me || Me.IsDead() || Mode == 5
		Return
	EndIf
	If afStagger > 0.0
		Me.ProcessTrapHit(akTrap, 1.0, 0.0, 0.0, 0.0, 0.0, Me.GetPositionX(), Me.GetPositionY(), Me.GetPositionZ() + 60.0, 0, afStagger)
	EndIf
	Night.LastTrapVictim = Slot
	Me.DamageActorValue("Health", Me.GetBaseActorValue("Health") * afShare)
	If !TrapHurt
		TrapHurt = True
		Startle()
	EndIf
EndFunction

Function NewTrap()
	TrapHurt = False
EndFunction

; Close enough to feel the wind of it.
Function TrapScare()
	TrapHurt = True
	Startle()
EndFunction

; Two of them are frightening. After that it's more of an annoyance.
Function Startle()
	Scares += 1
	If Scares > 2
		Shake(-1)
	Else
		Shake(-2)
	EndIf
EndFunction

Function SawRebuild(ObjectReference akThane)
	If InPlay() && !SkullSeen && Me.GetDistance(akThane) < 1100.0 && Me.HasLOS(akThane)
		SkullSeen = True
		Shake(-3)
	EndIf
EndFunction

Event OnDeath(Actor akKiller)
	Down(akKiller)
EndEvent

Event OnEnterBleedout()
	; Ketil. It is always Ketil.
	If InPlay()
		Me.RestoreActorValue("Health", 9999.0)
		Flee()
	EndIf
EndEvent

Function Down(Actor akKiller)
	If Mode == 5 || Mode == 0 || Mode == 9
		Return
	EndIf
	bool was = InPlay()
	Mode = 9
	Killed = True
	AtLid = False
	Doing = 0.0
	Night.OnRaiderDown(Self, akKiller, was)
	RegisterForSingleUpdate(6.0)
EndFunction

; Bodies are gone by the time anyone looks again. What they carried is the Warden's wages.
Function TidyAway()
	Doing += 1.0
	If Doing < 40.0 && (PlayerRef.HasLOS(Me) || Night.Busy())
		RegisterForSingleUpdate(2.0)
		Return
	EndIf
	Me.RemoveAllItems(Main.WagesBox, False, True)
	Me.DisableNoWait()
	Mode = 5
EndFunction
