Scriptname TM_Sweeper extends ReferenceAlias
{Ketil's job. He has the porch, a broom, and one eye on the dead man by the door.}

TM_Main Property Main Auto
TM_Night Property Night Auto
Actor Property PlayerRef Auto
ObjectReference[] Property Spots Auto
ObjectReference Property WaitSpot Auto
Message Property HireMenu Auto
Message[] Property Remarks Auto
Idle Property SweepIdle Auto
bool Property Here = False Auto Hidden
Actor Me
int At
int Said
int BowCool
float T
float Property TICK = 1.5 AutoReadOnly

; He turns up on the first visit after his letter.
Function Enter()
	If Main.Stage < 100 || Main.KetilTally == 0 || Main.KetilTally == 9
		Return
	EndIf
	Me = GetActorReference()
	Me.MoveTo(WaitSpot)
	Me.BlockActivation(True)
	Me.SetGhost(True)
	Me.EnableNoWait()
	Here = True
	T = 0.0
	At = 0
	Step()
	RegisterForSingleUpdate(TICK)
EndFunction

Function Leave()
	UnregisterForUpdate()
	Here = False
EndFunction

; When the bell goes he remembers something he had to check outside.
Function Hide()
	If Here
		UnregisterForUpdate()
		Here = False
		Me.DisableNoWait(True)
		Debug.Notification("Ketil remembers something he had to do outside.")
	EndIf
EndFunction

Event OnActivate(ObjectReference akActionRef)
	If akActionRef != PlayerRef || Main.Occupied()
		Return
	EndIf
	Me = GetActorReference()
	If !Main.KetilHired
		int b = HireMenu.Show()
		If b == 0
			Main.KetilHired = True
			Main.Kind += 3
			Step()
		ElseIf b == 1
			Main.KetilTally = 9
			UnregisterForUpdate()
			Here = False
			Me.SetActorValue("Variable01", 231)
			Me.EvaluatePackage()
			Me.DisableNoWait(True)
		EndIf
	Else
		Said += 1
		If Said % 2 == 0
			TM_Home h = TM_Home.Get()
			If h && h.Folk.KetilSay()
				Return
			EndIf
		EndIf
		Remarks[Said % Remarks.Length].Show()
	EndIf
EndEvent

Function Step()
	Me.SetActorValue("Variable01", 245 + At)
	Me.EvaluatePackage()
	T = 0.0
EndFunction

Event OnUpdate()
	If !Here || Night.Phase != 0
		Return
	EndIf
	Me = GetActorReference()
	T += TICK
	If BowCool > 0
		BowCool -= 1
	ElseIf Me.GetDistance(Night.Staff[0].GetReference()) < 260.0
		; every single time
		BowCool = 14
		Night.Staff[0].BowTowards(Me, False)
		Me.SetLookAt(Night.Staff[0].GetReference())
	EndIf
	If Main.KetilHired
		If T > 14.0
			At = (At + 1) % 3
			Me.ClearLookAt()
			Step()
		ElseIf T > 6.0 && T <= 6.0 + TICK
			Me.PlayIdle(SweepIdle)
		EndIf
	EndIf
	RegisterForSingleUpdate(TICK)
EndEvent
