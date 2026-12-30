Scriptname TM_Lord extends ReferenceAlias
{Jarl Hakkeld the Brief. He never fights anyone. He walks to the nearest light and puts it out.}

TM_Main Property Main Auto
TM_Night Property Night Auto
Actor Property PlayerRef Auto
ObjectReference Property Slab Auto
ObjectReference Property HomeSpot Auto
ObjectReference Property InSpot Auto
ObjectReference[] Property Spots Auto
float Property SlabShutX Auto
float Property SlabOpenX Auto
float Property SlabY Auto
float Property SlabZ Auto
float Property SlabAngle Auto
float Property Stride = 78.0 Auto
float Property BaseSpeed = 92.0 Auto
float Property SlowPerLight = 9.0 Auto
Sound Property StepSound Auto
Sound Property SighSound Auto
Sound Property SlabSound Auto
Sound Property WindupSound Auto
Sound Property SwingSound Auto
Idle Property SwingIdle Auto

; 0 lying down, 1 just up, 2 walking to a light, 3 pinching it, 4 going home, 5 standing at home, 6 looking, 7 getting in, 8 looking about him in the dark
int Property Mode = 0 Auto Hidden
bool Property Done = False Auto Hidden
int Property Target = 0 Auto Hidden
Actor Me
float T
float Walked
float Dt
float Last
float X
float Y
float Stuck
float LastGap
float SwingT
float SwingCool
float UpFor
int Wander
int LitWas
float Property TICK = 0.5 AutoReadOnly

Function OpenSlab()
	Slab.TranslateTo(SlabOpenX, SlabY, SlabZ, 0.0, 0.0, SlabAngle, 26.0)
EndFunction

Function Rise()
	Me = GetActorReference()
	Me.MoveTo(InSpot)
	Me.SetGhost(True)
	Me.EnableNoWait(True)
	Me.SetActorValue("Variable01", 8)
	Me.EvaluatePackage()
	Mode = 1
	Done = False
EndFunction

; A night of its own: his patience starts anew. Not in Reset, which also comes round when he has caught somebody and goes on.
Function Fresh()
	UpFor = 0.0
EndFunction

; abAgain: he has been up tonight already, and remembers for how long.
Function Begin(bool abAgain = False)
	Me = GetActorReference()
	If Mode == 0
		Slab.SetPosition(SlabOpenX, SlabY, SlabZ)
		Rise()
	EndIf
	Done = False
	T = 0.0
	If !abAgain
		UpFor = 0.0
	EndIf
	Walked = 0.0
	SwingT = 0.0
	SwingCool = 3.0
	Wander = 7
	LitWas = -1
	Target = 0
	X = Me.GetPositionX()
	Y = Me.GetPositionY()
	Mode = 8
	Wake()
EndFunction

; For whoever keeps the clock tonight: it has been long enough, however it went.
Function Enough()
	UnregisterForUpdate()
	Me = GetActorReference()
	Me.ClearLookAt()
	Me.DisableNoWait(True)
	Slab.SetPosition(SlabShutX, SlabY, SlabZ)
	Mode = 0
	Done = True
EndFunction

; The same: is he still thinking? If one of his thoughts ever gets lost, the next one is asked for.
Function Heart()
	float now = Utility.GetCurrentRealTime()
	If Mode != 0 && (now - Last > 6.0 || now < Last)
		Wake()
	EndIf
EndFunction

Function Wake()
	Last = Utility.GetCurrentRealTime()
	RegisterForSingleUpdate(TICK)
EndFunction

Function Reset()
	UnregisterForUpdate()
	Me = GetActorReference()
	Me.ClearLookAt()
	Me.DisableNoWait()
	Me.MoveTo(InSpot)
	Slab.StopTranslation()
	Slab.SetPosition(SlabShutX, SlabY, SlabZ)
	Mode = 0
	Done = False
	Target = 0
EndFunction

Function Go(int aiPackage)
	Me.SetActorValue("Variable01", aiPackage)
	Me.EvaluatePackage()
	Stuck = 0.0
	LastGap = 99999.0
EndFunction

; Every light in the house weighs a little more on him.
Function Pace()
	If Main.Count != LitWas
		LitWas = Main.Count
		float s = BaseSpeed - SlowPerLight * LitWas
		If UpFor > 540.0
			s = s * 0.6
		EndIf
		Me.SetActorValue("SpeedMult", s)
		Me.ModActorValue("CarryWeight", 0.1)
		Me.ModActorValue("CarryWeight", -0.1)
	EndIf
EndFunction

Event OnUpdate()
	If Mode == 0 || Night.Phase != 6
		Return
	EndIf
	float now = Utility.GetCurrentRealTime()
	Dt = now - Last
	If Dt < 0.0 || Dt > 2.5
		Dt = TICK
	EndIf
	Last = now
	T += Dt
	UpFor += Dt
	Feet()
	If Mode < 5 || Mode == 8
		Reach()
	EndIf
	If SwingT <= 0.0
		Pace()
		If Mode == 8
			LookAround()
		ElseIf Mode == 2
			ToLight()
		ElseIf Mode == 3
			AtLight()
		ElseIf Mode == 4
			Homeward()
		ElseIf Mode == 5
			Waiting()
		ElseIf Mode == 6
			Considering()
		ElseIf Mode == 7
			ToBed()
		EndIf
	EndIf
	If Mode != 0
		RegisterForSingleUpdate(TICK)
	EndIf
EndEvent

; One footfall for every stride he has actually taken.
Function Feet()
	float nx = Me.GetPositionX()
	float ny = Me.GetPositionY()
	float moved = Math.abs(nx - X) + Math.abs(ny - Y)
	X = nx
	Y = ny
	If moved < 400.0
		Walked += moved
	EndIf
	If Walked >= Stride
		Walked -= Stride
		If Walked > Stride
			Walked = 0.0
		EndIf
		StepSound.Play(Me)
	EndIf
EndFunction

; The nearest lit candle of the seven, or 0.
int Function Nearest()
	int best = 0
	float bestGap = 999999.0
	int i = 0
	While i < 7
		If Main.Candles[i].Lit
			float dx = Main.CandleX[i] - X
			float dy = Main.CandleY[i] - Y
			float gap = dx * dx + dy * dy
			gap = Math.sqrt(gap)
			If gap < bestGap
				bestGap = gap
				best = i + 1
			EndIf
		EndIf
		i += 1
	EndWhile
	Return best
EndFunction

bool Function SixBurn()
	int i = 0
	While i < 6
		If !Main.Candles[i].Lit
			Return False
		EndIf
		i += 1
	EndWhile
	Return True
EndFunction

bool Function GivesUp()
	If SixBurn() || UpFor > 840.0
		Mode = 4
		T = 0.0
		SighSound.Play(Me)
		Go(8)
		Return True
	EndIf
	Return False
EndFunction

Function LookAround()
	If GivesUp()
		Return
	EndIf
	int n = Nearest()
	If n > 0
		Target = n
		Mode = 2
		T = 0.0
		Go(n)
		Return
	EndIf
	; not a light anywhere. He takes a turn about the place, as he used to.
	If T > 3.0
		If Target == 0 || Me.GetDistance(Spots[Target - 1]) < 130.0 || T > 45.0
			Wander -= 1
			If Wander < 1
				Wander = 6
			EndIf
			Target = Wander
			T = 0.0
			Go(Target)
		EndIf
	EndIf
EndFunction

Function ToLight()
	If GivesUp()
		Return
	EndIf
	int n = Nearest()
	If n == 0
		Mode = 8
		T = 0.0
		Return
	EndIf
	If n != Target
		Target = n
		T = 0.0
		Go(n)
	EndIf
	float gap = Me.GetDistance(Spots[n - 1])
	If gap < 90.0
		Mode = 3
		T = 0.0
		Me.SetLookAt(Main.Candles[n - 1])
		Return
	EndIf
	Unstick(gap, Spots[n - 1])
EndFunction

Function Unstick(float afGap, ObjectReference akGoal)
	If afGap < LastGap - 20.0
		LastGap = afGap
		Stuck = 0.0
		Return
	EndIf
	Stuck += Dt
	If Stuck > 30.0
		If !PlayerRef.HasLOS(Me) && PlayerRef.GetDistance(akGoal) > 600.0
			Me.MoveTo(akGoal)
			Me.EvaluatePackage()
			LastGap = 99999.0
			Stuck = 0.0
		ElseIf Stuck > 50.0
			; he doesn't need to be close. He only prefers it.
			Mode = 3
			T = 0.0
			Stuck = 0.0
		EndIf
	ElseIf Stuck > 12.0 && Stuck - Dt <= 12.0
		Me.EvaluatePackage()
	EndIf
EndFunction

Function AtLight()
	If !Main.Candles[Target - 1].Lit
		Me.ClearLookAt()
		Mode = 8
		T = 0.0
		Return
	EndIf
	If GivesUp()
		Me.ClearLookAt()
		Return
	EndIf
	If T >= 2.6
		Main.Candles[Target - 1].SetLit(False, 3)
		SighSound.Play(Me)
		Me.ClearLookAt()
		Mode = 8
		T = 1.0
		Target = 0
	EndIf
EndFunction

Function Homeward()
	float gap = Me.GetDistance(HomeSpot)
	If gap < 60.0 || T > 300.0 || (T > 150.0 && !PlayerRef.HasLOS(Me))
		If gap > 60.0
			Me.MoveTo(HomeSpot)
		EndIf
		If Main.Candles[6].Lit
			Main.Candles[6].SetLit(False, 3)
		EndIf
		Me.SetLookAt(PlayerRef)
		Mode = 5
		T = 0.0
		Main.SetGoal(80)
		Return
	EndIf
	Stuck += Dt
	If gap < LastGap - 20.0
		LastGap = gap
		Stuck = 0.0
	ElseIf Stuck > 12.0
		Stuck = 0.0
		Me.EvaluatePackage()
		If T > 60.0 && !PlayerRef.HasLOS(Me)
			Me.MoveTo(HomeSpot)
		EndIf
	EndIf
EndFunction

; Still, lit, silent. The Warden comes to him, or doesn't.
Function Waiting()
	If Main.Candles[6].Lit
		Mode = 6
		T = 0.0
		Me.SetLookAt(Main.Candles[6])
	ElseIf T > 600.0
		; he has lit it himself. He would like that noted.
		Main.Candles[6].SetLit(True, 3)
	EndIf
EndFunction

Function Considering()
	If !Main.Candles[6].Lit
		Mode = 5
		T = 0.0
		Me.SetLookAt(PlayerRef)
	ElseIf T >= 9.5
		Me.ClearLookAt()
		Mode = 7
		T = 0.0
		SighSound.Play(Me)
		Go(9)
	ElseIf T >= 5.0 && T - Dt < 5.0
		Me.SetLookAt(PlayerRef)
	EndIf
EndFunction

Function ToBed()
	If T > 5.0 && T - Dt <= 5.0
		SlabSound.Play(Slab)
		Slab.TranslateTo(SlabShutX, SlabY, SlabZ, 0.0, 0.0, SlabAngle, 40.0)
	ElseIf T > 8.0
		Me.DisableNoWait(True)
		Mode = 0
		Done = True
	EndIf
EndFunction

; If somebody insists on standing in his way: he stops, he looks, he lifts it, and then it comes down. Two full breaths.
Function Reach()
	If SwingT > 0.0
		float was = SwingT
		SwingT -= Dt
		If was > 1.0 && SwingT <= 1.0
			Me.PlayIdle(SwingIdle)
			SwingSound.Play(Me)
		EndIf
		If SwingT <= 0.0
			SwingCool = 8.0
			Me.ClearLookAt()
			If Me.GetDistance(PlayerRef) < 165.0
				float hp = PlayerRef.GetBaseActorValue("Health") * 0.45
				float left = PlayerRef.GetActorValue("Health") - 5.0
				If hp > left
					hp = left
				EndIf
				If hp > 0.0
					PlayerRef.DamageActorValue("Health", hp)
				EndIf
			EndIf
			Go(Me.GetActorValue("Variable02") as int)
		EndIf
		Return
	EndIf
	If SwingCool > 0.0
		SwingCool -= Dt
	ElseIf Me.GetDistance(PlayerRef) < 130.0
		SwingT = 2.2
		WindupSound.Play(Me)
		Me.SetLookAt(PlayerRef)
		Me.SetActorValue("Variable02", Me.GetActorValue("Variable01"))
		Me.SetActorValue("Variable01", 10)
		Me.EvaluatePackage()
	EndIf
EndFunction
