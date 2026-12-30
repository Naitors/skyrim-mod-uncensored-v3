Scriptname TM_Visitor extends ReferenceAlias
{An old woman who comes once a year. Nothing in the building would dream of touching her.}

TM_Main Property Main Auto
TM_Night Property Night Auto
Actor Property PlayerRef Auto
ObjectReference Property StartSpot Auto
ObjectReference Property HallSpot Auto
ObjectReference Property NicheSpot Auto
ObjectReference Property ExitSpot Auto
ObjectReference Property NicheLook Auto
Idle Property BowHead Auto
Sound Property StickSound Auto
Sound Property SetDown Auto

; 0 not here, 1 to the hall, 2 to the niche, 3 at the niche, 4 going
int Property Mode = 0 Auto Hidden
bool Property Done = False Auto Hidden
Actor Me
ObjectReference Goal
float T
float Last
float LastGap
float Stuck
float X
float Y
float Walked
int Beat
bool Bowed
float Property TICK = 0.5 AutoReadOnly

Function Begin()
	Me = GetActorReference()
	Me.MoveTo(StartSpot)
	Me.SetGhost(True)
	Me.EnableNoWait()
	Me.BlockActivation(True)
	Done = False
	Bowed = False
	Beat = 0
	X = Me.GetPositionX()
	Y = Me.GetPositionY()
	Main.AllLitAhead = False
	Go(1, 240, HallSpot)
	Wake()
EndFunction

Function Wake()
	Last = Utility.GetCurrentRealTime()
	RegisterForSingleUpdate(TICK)
EndFunction

Function Finish()
	UnregisterForUpdate()
	Me = GetActorReference()
	Me.DisableNoWait()
	Mode = 0
	Done = True
EndFunction

Function Go(int aiMode, int aiPackage, ObjectReference akGoal)
	Mode = aiMode
	Goal = akGoal
	T = 0.0
	Stuck = 0.0
	LastGap = 99999.0
	Me.SetActorValue("Variable01", aiPackage)
	Me.EvaluatePackage()
EndFunction

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == PlayerRef
		Debug.Notification("She nods to you, as one does to staff.")
	EndIf
EndEvent

Event OnUpdate()
	If Mode == 0
		Return
	EndIf
	float now = Utility.GetCurrentRealTime()
	float dt = now - Last
	If dt < 0.0 || dt > 2.5
		dt = TICK
	EndIf
	Last = now
	T += dt
	Stick()
	If Mode == 3
		AtNiche()
	Else
		float gap = Me.GetDistance(Goal)
		If !Bowed && Me.GetDistance(Night.Staff[0].GetReference()) < 380.0
			; lower than he has ever bowed to anyone
			Bowed = True
			Night.Staff[0].BowTowards(Me, True)
		EndIf
		If gap < 80.0 || T > 110.0
			Arrive()
		Else
			If gap < LastGap - 20.0
				LastGap = gap
				Stuck = 0.0
			Else
				Stuck += dt
				If Stuck > 10.0
					Stuck = 0.0
					Me.EvaluatePackage()
					If T > 60.0 && !PlayerRef.HasLOS(Me)
						Me.MoveTo(Goal)
					EndIf
				EndIf
			EndIf
		EndIf
	EndIf
	If Mode != 0
		RegisterForSingleUpdate(TICK)
	EndIf
EndEvent

Function Stick()
	float nx = Me.GetPositionX()
	float ny = Me.GetPositionY()
	Walked += Math.abs(nx - X) + Math.abs(ny - Y)
	X = nx
	Y = ny
	If Walked > 95.0
		Walked = 0.0
		StickSound.Play(Me)
	EndIf
EndFunction

Function Arrive()
	If Mode == 1
		Go(2, 241, NicheSpot)
	ElseIf Mode == 2
		Mode = 3
		T = 0.0
		Beat = 0
		Me.SetLookAt(NicheLook)
	ElseIf Mode == 4
		Me.DisableNoWait()
		Mode = 0
		Done = True
	EndIf
EndFunction

Function AtNiche()
	If Beat == 0 && T > 3.0
		Beat = 1
		Main.Flowers.EnableNoWait()
		SetDown.Play(Main.Flowers)
	ElseIf Beat == 1 && T > 6.0
		Beat = 2
		If !Main.SoupSet
			Main.SetSoup()
		EndIf
		Main.VisitNote.EnableNoWait()
	ElseIf Beat == 2 && T > 8.0
		Beat = 3
		Me.PlayIdle(BowHead)
	ElseIf Beat == 3 && T > 18.0
		Beat = 4
		Main.AllLitAhead = Main.Count == 7
		Me.ClearLookAt()
		If Main.AllLitAhead
			; to nobody in particular
			Main.Say(6, Me)
		EndIf
	ElseIf Beat == 4 && T > 22.0
		Bowed = False
		Go(4, 231, ExitSpot)
	EndIf
EndFunction
