Scriptname TM_Sleeper extends ReferenceAlias
{One of the staff. They sleep standing. It saves on linen.}

TM_Main Property Main Auto
TM_Night Property Night Auto
Actor Property PlayerRef Auto
int Property Who Auto
{0 the doorman, 1 the Little Thane, 2 and 3 the Brunns, 4 Sigga, 5 and 6 the Honor Guard}
int Property CandleNumber Auto
ActorBase Property Body Auto
{To make a new one if the old one will not get up.}
ObjectReference Property SleepSpot Auto
ObjectReference Property FrontSpot Auto
ObjectReference Property GuardSpot Auto
ObjectReference Property DiceSpot Auto
ObjectReference Property BowSpot Auto
{On the floor a little way ahead: looking at it is most of a bow.}
TM_Sleeper Property Partner Auto
float Property WakeDelay = 1.5 Auto
float Property Leash = 750.0 Auto
Sound Property WakeSound Auto
Sound Property RestSound Auto
Sound Property FallSound Auto
Sound Property RiseSound Auto
ObjectReference Property BonePile Auto

; 0 asleep, 1 told to get up, 2 out of the niche and looking about, 3 at the post, 4 on the way to bed,
; 5 in pieces, 6 down until morning, 7 at the dice, 8 at the door, 9 paying their respects
int Property Mode = 0 Auto Hidden
bool Property Hostile = False Auto Hidden
bool Property FellTonight = False Auto Hidden
Actor Me
float T
float Dt
float Last
float LeashOff
int BowStep
ObjectReference BowTo
int Bowed
float Property TICK = 0.75 AutoReadOnly

bool Function Standing()
	Return Mode == 1 || Mode == 2 || Mode == 3 || (Mode == 8 && Hostile)
EndFunction

bool Function OnFeet()
	; still counted among the living, as it were
	Return Mode != 6 && Mode != 5
EndFunction

; After a load.
Function Wake()
	RegisterForSingleUpdate(TICK)
EndFunction

; ---------------------------------------------------------------- the candle tells them

Function Candle(bool abLit)
	Me = GetActorReference()
	If Who == 0
		If abLit
			Calm()
		ElseIf Night.Raiding()
			Arm()
		EndIf
		Return
	EndIf
	If abLit
		Rest()
	ElseIf !Night.Hush()
		Rouse()
	EndIf
EndFunction

Function Rouse()
	If Mode == 0 || Mode == 4 || Mode == 7
		Mode = 1
		T = 0.0
		Last = Utility.GetCurrentRealTime()
		float wait = WakeDelay
		If Who == 4
			wait = 8.0
			If Main.SoupSet
				wait = 3.0
			EndIf
		EndIf
		RegisterForSingleUpdate(wait)
		Main.OwnThings(Me, True)
	EndIf
EndFunction

Function Rest()
	If Mode == 1 || Mode == 2 || Mode == 3 || Mode == 7
		bool up = Mode != 1 || Me.IsAIEnabled()
		Calm()
		Mode = 4
		T = 0.0
		Me.ClearLookAt()
		If up
			Go(1)
		EndIf
		RegisterForSingleUpdate(TICK)
	EndIf
EndFunction

Function Arm()
	If !Hostile
		Hostile = True
		Main.OwnThings(Me, True)
		Me.SetGhost(False)
		Me.AddToFaction(Main.AwakeFaction)
		Me.SetActorValue("Aggression", 1)
		Me.EvaluatePackage()
	EndIf
EndFunction

Function Calm()
	If Hostile
		Hostile = False
		Me.RemoveFromFaction(Main.AwakeFaction)
		Me.SetActorValue("Aggression", 0)
		Me.StopCombat()
		Me.SetGhost(True)
		Me.EvaluatePackage()
	EndIf
EndFunction

Function Go(int aiPackage)
	Me.SetActorValue("Variable01", aiPackage)
	Me.EvaluatePackage()
EndFunction

; ---------------------------------------------------------------- the night's rhythm

Event OnUpdate()
	Me = GetActorReference()
	If !Me
		Return
	EndIf
	float now = Utility.GetCurrentRealTime()
	Dt = now - Last
	If Dt < 0.0 || Dt > 9.0
		Dt = TICK
	EndIf
	Last = now
	T += Dt
	If Who == 0
		TickDoorman()
	ElseIf Mode == 1
		Rise()
	ElseIf Mode == 2
		LookAbout()
	ElseIf Mode == 3
		OnPost()
	ElseIf Mode == 4
		ToBed()
	ElseIf Mode == 5
		Mend()
	EndIf
EndEvent

Function Rise()
	If Main.CandleLit(CandleNumber)
		Mode = 0
		Return
	EndIf
	Me.EnableAI(True)
	WakeSound.Play(Me)
	Go(2)
	Mode = 2
	T = 0.0
	RegisterForSingleUpdate(TICK)
EndFunction

Function LookAbout()
	If Main.CandleLit(CandleNumber)
		Rest()
		Return
	EndIf
	bool there = Me.GetDistance(FrontSpot) < 70.0
	If Partner
		; each of them checks that the other one is the other one
		If T >= 0.75
			Me.SetLookAt(Partner.GetActorReference())
		EndIf
		If T < 4.0 && !(there && T >= 2.9)
			RegisterForSingleUpdate(TICK)
			Return
		EndIf
	ElseIf T < 3.0 && !there
		RegisterForSingleUpdate(TICK)
		Return
	EndIf
	Me.ClearLookAt()
	Mode = 3
	If Night.Raiding()
		Arm()
		Go(3)
	Else
		; nobody to fight. They wait, politely, and look at whoever got them up.
		Me.SetGhost(True)
		Me.SetLookAt(PlayerRef)
	EndIf
	RegisterForSingleUpdate(TICK)
EndFunction

Function OnPost()
	If Me.IsDead()
		Fell()
		Return
	EndIf
	If !Night.Raiding()
		Calm()
		; nothing to do until something changes; the candle or the bell will say
		Return
	EndIf
	If LeashOff > 0.0
		LeashOff -= Dt
		If LeashOff <= 0.0
			Arm()
		EndIf
	ElseIf !Hostile
		Arm()
		Me.ClearLookAt()
		Go(3)
	ElseIf Me.GetDistance(GuardSpot) > Leash
		; far enough. They go back to where they are needed.
		Calm()
		Go(3)
		LeashOff = 5.0
	EndIf
	RegisterForSingleUpdate(TICK)
EndFunction

Function ToBed()
	If !Main.CandleLit(CandleNumber) && !Night.Hush()
		Mode = 0
		Rouse()
		Return
	EndIf
	If Me.IsDead()
		Fell()
		Return
	EndIf
	float gap = Me.GetDistance(SleepSpot)
	If gap > 45.0
		If T > 10.0 && (T > 24.0 || !PlayerRef.HasLOS(Me))
			Settle()
		Else
			If T > 5.0
				Me.EvaluatePackage()
			EndIf
			RegisterForSingleUpdate(TICK)
		EndIf
		Return
	EndIf
	Settle()
EndFunction

; Exactly in the niche, facing out, and still.
Function Settle()
	Mode = 0
	T = 0.0
	Me.ClearLookAt()
	If Me.GetDistance(SleepSpot) > 12.0
		Me.MoveTo(SleepSpot)
	EndIf
	Me.SetGhost(True)
	Me.EnableAI(False)
	RestSound.Play(Me)
	If !Main.CandleLit(CandleNumber) && !Night.Hush()
		; pinched again while they were lying down
		Rouse()
	EndIf
EndFunction

; The bell has gone. Whoever is up takes their post.
Function Bell()
	Me = GetActorReference()
	If Who == 0
		Bowed = 0
		If !Main.CandleLit(1)
			Arm()
		EndIf
		Mode = 8
		Go(3)
		RegisterForSingleUpdate(TICK)
	ElseIf Mode == 3 || Mode == 2
		RegisterForSingleUpdate(0.25)
	ElseIf Mode == 7
		Mode = 0
		If Main.CandleLit(CandleNumber)
			Mode = 7
			Rest()
		Else
			Rouse()
		EndIf
	EndIf
EndFunction

; ---------------------------------------------------------------- the Little Thane, and being bumped into

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == PlayerRef
		Main.PressStaff(Self)
	EndIf
EndEvent

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked)
	If akAggressor == PlayerRef
		; an accident, surely
		Me = GetActorReference()
		Me.RestoreActorValue("Health", 9999.0)
		If !Hostile
			Me.StopCombat()
		EndIf
	ElseIf Who == 1 && Mode == 3 && !abHitBlocked
		FallApart()
	EndIf
EndEvent

Function FallApart()
	If Mode == 5
		Return
	EndIf
	Mode = 5
	Calm()
	BonePile.MoveTo(Me)
	BonePile.EnableNoWait()
	FallSound.Play(BonePile)
	Me.SetGhost(True)
	Me.DisableNoWait()
	Main.Things.SkullLoose()
EndFunction

; His head is back where his head goes. He sees to the rest.
Function SkullBack()
	If Who == 1 && Mode == 5
		T = 0.0
		RegisterForSingleUpdate(2.2)
	EndIf
EndFunction

Function Mend()
	If Main.Things.PlaceOf(5) != 3
		Return
	EndIf
	Me.MoveTo(BonePile)
	BonePile.DisableNoWait()
	Me.EnableNoWait()
	Me.RestoreActorValue("Health", 9999.0)
	RiseSound.Play(BonePile)
	Main.Things.SkullWorn()
	Main.ThaneRebuilds += 1
	Night.OnRebuild(BonePile)
	If Main.CandleLit(CandleNumber)
		Mode = 3
		Hostile = False
		Rest()
	Else
		Mode = 2
		T = 2.0
		Me.EnableAI(True)
		RegisterForSingleUpdate(TICK)
	EndIf
EndFunction

; ---------------------------------------------------------------- the doorman

; He bows to everyone. It is mostly the neck, these days.
Function BowTowards(ObjectReference akWho, bool abLow)
	Me = GetActorReference()
	If Mode == 6 || !akWho
		Return
	EndIf
	BowTo = akWho
	BowStep = 1
	If abLow
		BowStep = -1
	EndIf
	Me.SetLookAt(akWho)
	Mode = 8
	RegisterForSingleUpdate(0.5)
EndFunction

Function TickDoorman()
	If Mode == 6
		Return
	EndIf
	If Me.IsDead()
		Fell()
		Return
	EndIf
	If BowStep == 1 || BowStep < 0
		Me.SetLookAt(BowSpot)
		If BowStep == 1
			BowStep = 3
		EndIf
		If BowStep < 0
			BowStep -= 1
			If BowStep < -3
				BowStep = 3
			EndIf
		EndIf
		RegisterForSingleUpdate(0.9)
		Return
	ElseIf BowStep == 3
		Main.SndCreak.Play(Me)
		If BowTo
			Me.SetLookAt(BowTo)
		EndIf
		BowStep = 4
		RegisterForSingleUpdate(1.0)
		Return
	ElseIf BowStep == 4
		BowStep = 0
		BowTo = None
		Me.ClearLookAt()
		Go(3)
	EndIf
	If !Night.Raiding()
		Calm()
		Return
	EndIf
	; every single one of them, on the way in
	int bit = 1
	int i = 0
	While i < 6
		If Math.LogicalAnd(Bowed, bit) == 0 && Night.Raiders[i].Mode == 1
			ObjectReference guest = Night.Raiders[i].GetReference()
			If guest && Me.GetDistance(guest) < 330.0
				Bowed += bit
				BowTowards(guest, False)
				Return
			EndIf
		EndIf
		bit = bit * 2
		i += 1
	EndWhile
	If !Main.CandleLit(1) && !Hostile
		Arm()
	ElseIf Hostile && Me.GetDistance(GuardSpot) > 420.0
		Calm()
		Go(3)
	EndIf
	RegisterForSingleUpdate(TICK)
EndFunction

; The one time he doesn't bow.
Function Stare()
	Me = GetActorReference()
	BowStep = 0
	BowTo = None
	Me.SetLookAt(PlayerRef)
EndFunction

; ---------------------------------------------------------------- for somebody else's sake

; Out of the niche, facing the one that was empty.
Function Attend(ObjectReference akWho)
	Me = GetActorReference()
	If Mode == 5 || Mode == 6 || Who == 0
		Return
	EndIf
	UnregisterForUpdate()
	Calm()
	Me.EnableAI(True)
	Me.SetGhost(True)
	Go(2)
	Me.SetLookAt(akWho)
	Mode = 9
EndFunction

Function Dismiss()
	If Mode == 9
		Me = GetActorReference()
		Me.ClearLookAt()
		If Main.CandleLit(CandleNumber)
			Mode = 3
			Rest()
		Else
			Mode = 0
			Rouse()
		EndIf
	EndIf
EndFunction

; ---------------------------------------------------------------- mornings

Event OnDeath(Actor akKiller)
	Fell()
EndEvent

Function Fell()
	If Mode != 6
		Mode = 6
		FellTonight = True
		Hostile = False
		UnregisterForUpdate()
		TM_Home h = TM_Home.Get()
		If h
			h.Nights.OnFell(Who)
		EndIf
	EndIf
EndFunction

; Somebody tied a ribbon on this one. Back on his feet, once, where he fell.
bool Function Again()
	If Mode != 6
		Return False
	EndIf
	Me = GetActorReference()
	float ax = Me.GetPositionX()
	float ay = Me.GetPositionY()
	float az = Me.GetPositionZ()
	Me.DisableNoWait()
	Me.Resurrect()
	If Me.IsDead()
		ObjectReference fresh = SleepSpot.PlaceAtMe(Body, 1, True, True)
		ForceRefTo(fresh)
		Me.Delete()
		Me = fresh as Actor
	EndIf
	Me.SetPosition(ax, ay, az)
	Me.EnableNoWait()
	Me.RestoreActorValue("Health", 9999.0)
	If Main.CandleLit(CandleNumber)
		; somebody has lit it meanwhile. He lies down again, in one piece.
		Restore(True)
	Else
		Mode = 2
		T = 2.0
		Me.EnableAI(True)
		Go(2)
		RegisterForSingleUpdate(TICK)
	EndIf
	Return True
EndFunction

; Good as new, or as good as they get, and exactly where the candle says they should be.
Function Restore(bool abLit)
	FellTonight = False
	UnregisterForUpdate()
	Me = GetActorReference()
	LeashOff = 0.0
	BowStep = 0
	BowTo = None
	Hostile = False
	If Me.IsDead()
		Me.DisableNoWait()
		Me.Resurrect()
		If Me.IsDead()
			; he won't get up. There is always another one.
			ObjectReference fresh = SleepSpot.PlaceAtMe(Body, 1, True, True)
			ForceRefTo(fresh)
			Me.Delete()
			Me = fresh as Actor
		EndIf
	EndIf
	If Who == 1 && Mode == 5
		BonePile.DisableNoWait()
		Main.Things.SkullWorn()
	EndIf
	Me.RemoveFromFaction(Main.AwakeFaction)
	Me.StopCombat()
	Me.SetGhost(True)
	Me.EnableAI(True)
	Me.SetActorValue("Aggression", 0)
	Me.IgnoreFriendlyHits(True)
	Me.RestoreActorValue("Health", 9999.0)
	Me.ClearLookAt()
	If Who == 0
		Me.MoveTo(GuardSpot)
		Me.EnableNoWait()
		Me.SetActorValue("Variable01", 3)
		Me.EvaluatePackage()
		Mode = 8
		Main.Hats()
	ElseIf abLit
		Me.MoveTo(SleepSpot)
		Me.EnableNoWait()
		Me.SetActorValue("Variable01", 1)
		Me.EvaluatePackage()
		Mode = 4
		T = 0.0
		RegisterForSingleUpdate(1.0)
	Else
		Me.MoveTo(FrontSpot)
		Me.EnableNoWait()
		Me.SetActorValue("Variable01", 2)
		Me.EvaluatePackage()
		Mode = 3
	EndIf
EndFunction

; Between nights the Brunns play. Only started while nobody is watching.
Function Play()
	If DiceSpot && Mode == 0
		Me = GetActorReference()
		Me.MoveTo(DiceSpot)
		Me.EnableAI(True)
		Me.SetGhost(True)
		Go(4)
		Me.SetLookAt(Partner.GetActorReference())
		Mode = 7
	EndIf
EndFunction

Function KeepPlaying()
	If Mode == 7
		Me.SetLookAt(Partner.GetActorReference())
	EndIf
EndFunction

Function StopPlaying()
	If Mode == 7
		Me.SetLookAt(PlayerRef)
	EndIf
EndFunction
