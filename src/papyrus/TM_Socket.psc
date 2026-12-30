Scriptname TM_Socket extends ObjectReference
{A waist-high stone that takes one trap part. All five traps are already standing at every socket, hidden.
Setting a part shows the right one. Traps are fired by the director, never by a trigger, so nothing can set one
off by accident: not the Warden, not the staff, not an old woman with flowers.}

TM_Main Property Main Auto
TM_Night Property Night Auto
int Property Number Auto
ObjectReference[] Property SetPieces Auto
{The part shown sitting in the recess: blade, spear, dart, oil, gate.}
ObjectReference Property BladeMount Auto
ObjectReference Property Blade Auto
ObjectReference Property SpearPlate Auto
ObjectReference Property Spears Auto
ObjectReference Property Panel Auto
ObjectReference[] Property Darts Auto
ObjectReference[] Property DartTargets Auto
ObjectReference Property Pool Auto
ObjectReference Property Lamp Auto
ObjectReference[] Property Fires Auto
ObjectReference[] Property Gates Auto
TM_Candle Property NearCandle Auto
float Property CX Auto
float Property CY Auto
float Property HalfX Auto
float Property HalfY Auto
float Property LampHigh Auto
float Property GateHigh Auto
float Property GateLine Auto
{The y the gate comes down on, for anyone walking the hall.}
Sound Property SeatSound Auto
Sound Property RearmSound Auto
Sound Property BladeWind Auto
Sound Property BladeSwing Auto
Sound Property SpearSound Auto
Sound Property DartWind Auto
Sound Property DartSound Auto
Sound Property LampSound Auto
Sound Property FireSound Auto
Sound Property GateDrop Auto
Sound Property GateLift Auto
Sound Property DisarmSound Auto

int Property Part = -1 Auto Hidden
bool Property Armed = False Auto Hidden
bool Property Firing = False Auto Hidden
bool Property GateDown = False Auto Hidden
int Step = 0

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == Main.PlayerRef
		Touch()
	EndIf
EndEvent

Function Touch()
	If Firing || Main.Things.Taken()
		Return
	EndIf
	Handle()
	Main.Things.Free()
EndFunction

Function Handle()
	If Part < 0
		int p = Main.Things.ChoosePart()
		If p == -1
			Debug.Notification("A square recess, worn smooth. Something heavy used to sit here.")
		ElseIf p >= 0
			Main.Things.Spend(p)
			SetPart(p, True)
			Main.Hands.Thump()
		EndIf
	ElseIf !Armed
		Rearm()
	ElseIf Night.Quiet()
		int old = Part
		Hide()
		Part = -1
		Armed = False
		RearmSound.Play(Self)
		Main.Things.Give(old)
	Else
		Debug.Notification("It's set.")
	EndIf
EndFunction

Function SetPart(int aiPart, bool abLoud)
	Hide()
	Part = aiPart
	Armed = True
	Show()
	If abLoud
		SeatSound.Play(Self)
		Main.ChoresDone += 1
		Main.OnPartSet()
	EndIf
EndFunction

Function Rearm()
	Armed = True
	Firing = False
	Hide()
	Show()
	RearmSound.Play(Self)
	Main.ChoresDone += 1
	Main.Hands.Thump()
EndFunction

; Hrodgir's rule for clever thieves: the first thing they find is the first thing they fix.
Function Disarm()
	If Armed && !Firing
		Armed = False
		DisarmSound.Play(Self)
	EndIf
EndFunction

Function Clear()
	UnregisterForUpdate()
	Hide()
	Part = -1
	Armed = False
	Firing = False
	GateDown = False
EndFunction

; Used when a night starts over.
Function Restore(int aiPart, bool abArmed)
	Clear()
	If aiPart >= 0
		SetPart(aiPart, False)
		Armed = abArmed
	EndIf
EndFunction

Function Show()
	If Part >= 0
		SetPieces[Part].EnableNoWait()
	EndIf
	If Part == 0
		BladeMount.EnableNoWait()
		Blade.EnableNoWait()
	ElseIf Part == 1
		SpearPlate.EnableNoWait()
		Spears.EnableNoWait()
	ElseIf Part == 2
		Panel.EnableNoWait()
	ElseIf Part == 3
		Pool.EnableNoWait()
		Lamp.EnableNoWait()
	ElseIf Part == 4
		int i = 0
		While i < Gates.Length
			Gates[i].EnableNoWait()
			i += 1
		EndWhile
	EndIf
EndFunction

Function Hide()
	int i = 0
	While i < SetPieces.Length
		SetPieces[i].DisableNoWait()
		i += 1
	EndWhile
	BladeMount.DisableNoWait()
	Blade.StopTranslation()
	Blade.DisableNoWait()
	Blade.SetPosition(CX - 20.0, CY, 272.0)
	Blade.SetAngle(0.0, 34.0, 0.0)
	SpearPlate.DisableNoWait()
	Spears.StopTranslation()
	Spears.DisableNoWait()
	Spears.SetPosition(CX, CY, -118.0)
	Panel.DisableNoWait()
	i = 0
	While i < Darts.Length
		Darts[i].StopTranslation()
		Darts[i].DisableNoWait()
		i += 1
	EndWhile
	Pool.DisableNoWait()
	Lamp.StopTranslation()
	Lamp.DisableNoWait()
	Lamp.SetPosition(CX, CY, LampHigh)
	i = 0
	While i < Fires.Length
		Fires[i].DisableNoWait()
		i += 1
	EndWhile
	i = 0
	While i < Gates.Length
		Gates[i].StopTranslation()
		Gates[i].DisableNoWait()
		Gates[i].SetPosition(Gates[i].GetPositionX(), Gates[i].GetPositionY(), GateHigh)
		i += 1
	EndWhile
	GateDown = False
EndFunction

; ---------------------------------------------------------------- going off

Function Fire()
	If !Armed || Firing || Part < 0
		Return
	EndIf
	Armed = False
	Firing = True
	Step = 0
	If Part == 0
		BladeWind.Play(Blade)
	ElseIf Part == 2
		DartWind.Play(Panel)
	ElseIf Part == 3
		LampSound.Play(Lamp)
	EndIf
	Night.OnTrapFired(Self)
	RegisterForSingleUpdate(0.35)
EndFunction

Event OnUpdate()
	If !Firing
		Return
	EndIf
	Step += 1
	float next = 0.0
	If Part == 0
		next = StepBlade()
	ElseIf Part == 1
		next = StepSpears()
	ElseIf Part == 2
		next = StepDarts()
	ElseIf Part == 3
		next = StepOil()
	ElseIf Part == 4
		next = StepGate()
	EndIf
	If next > 0.0
		RegisterForSingleUpdate(next)
	Else
		Firing = False
	EndIf
EndEvent

float Function StepBlade()
	; six swings, each with its own whistle, then it hangs still until somebody winds it again
	If Step > 12
		Blade.TranslateTo(CX - 20.0, CY, 272.0, 0.0, 34.0, 0.0, 30.0, 50.0)
		Return 0.0
	EndIf
	If Step % 2 == 1
		BladeSwing.Play(Blade)
		If (Step / 2) % 2 == 0
			Blade.TranslateTo(CX + 20.0, CY, 272.0, 0.0, -34.0, 0.0, 50.0, 95.0)
		Else
			Blade.TranslateTo(CX - 20.0, CY, 272.0, 0.0, 34.0, 0.0, 50.0, 95.0)
		EndIf
	Else
		If Step <= 4
			Night.HitBox(Self, 0.55, 0.8)
		Else
			Night.HitBox(Self, 0.25, 0.5)
		EndIf
	EndIf
	Return 0.42
EndFunction

float Function StepSpears()
	If Step == 1
		SpearSound.Play(Spears)
		Spears.TranslateTo(CX, CY, 0.0, 0.0, 0.0, 0.0, 900.0)
		Night.HitBox(Self, 0.45, 0.6)
		Return 1.6
	ElseIf Step == 2
		Spears.TranslateTo(CX, CY, -118.0, 0.0, 0.0, 0.0, 90.0)
		Return 1.6
	EndIf
	Return 0.0
EndFunction

float Function StepDarts()
	If Step <= 3
		int i = Step - 1
		DartSound.Play(Panel)
		Darts[i].MoveTo(DartTargets[i * 2])
		Darts[i].EnableNoWait()
		Darts[i].TranslateToRef(DartTargets[i * 2 + 1], 1400.0)
		Night.HitBox(Self, 0.12, 0.3)
		Return 0.5
	EndIf
	int k = 0
	While k < Darts.Length
		Darts[k].DisableNoWait()
		k += 1
	EndWhile
	Return 0.0
EndFunction

float Function StepOil()
	If Step == 1
		Lamp.TranslateTo(CX, CY, 2.0, 0.0, 0.0, 0.0, 420.0)
		Return 0.5
	ElseIf Step == 2
		FireSound.Play(Pool)
		Lamp.DisableNoWait()
		Fires[0].EnableNoWait()
		Fires[1].EnableNoWait()
		; the rush of hot air takes the nearest light with it
		If NearCandle.Lit
			NearCandle.SetLit(False, 4)
		EndIf
		Night.HitBox(Self, 0.25, 0.4)
		Return 1.0
	ElseIf Step <= 10
		Night.HitBox(Self, 0.07, 0.0)
		Return 1.0
	EndIf
	Fires[0].DisableNoWait()
	Fires[1].DisableNoWait()
	Pool.DisableNoWait()
	Return 0.0
EndFunction

float Function StepGate()
	int i = 0
	If Step == 1
		If GateFoul()
			; someone is standing under it, so it waits. Twelve tries, then it stays up.
			Step = 0
			GateTries += 1
			If GateTries > 12
				GateTries = 0
				Return 0.0
			EndIf
			Return 0.5
		EndIf
		GateTries = 0
		GateDrop.Play(Gates[0])
		While i < Gates.Length
			Gates[i].TranslateTo(Gates[i].GetPositionX(), Gates[i].GetPositionY(), 0.0, 0.0, 0.0, Gates[i].GetAngleZ(), 520.0)
			i += 1
		EndWhile
		GateDown = True
		Return 25.0
	ElseIf Step == 2
		LiftGate()
		Return 4.0
	EndIf
	Return 0.0
EndFunction
int GateTries = 0

Function LiftGate()
	int i = 0
	GateLift.Play(Gates[0])
	While i < Gates.Length
		Gates[i].TranslateTo(Gates[i].GetPositionX(), Gates[i].GetPositionY(), GateHigh, 0.0, 0.0, Gates[i].GetAngleZ(), 70.0)
		i += 1
	EndWhile
	GateDown = False
EndFunction

; Somebody would very much like to leave. The gate lets them.
Function LetOut()
	If GateDown && Step == 1
		RegisterForSingleUpdate(2.0)
	EndIf
EndFunction

; The gate never comes down on anyone.
bool Function GateFoul()
	int i = 0
	While i < Gates.Length
		If Main.PlayerRef.GetDistance(Gates[i]) < 330.0 && Math.abs(Main.PlayerRef.GetPositionY() - Gates[i].GetPositionY()) < 80.0
			Return True
		EndIf
		If Night.AnyoneNear(Gates[i].GetPositionX(), Gates[i].GetPositionY(), 46.0)
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction
