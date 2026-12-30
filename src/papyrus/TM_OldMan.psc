Scriptname TM_OldMan extends ReferenceAlias
{Hrodgir Tallow-Hand, ninety-one, officially dead, sitting in the only empty place.}

TM_Main Property Main Auto
TM_Night Property Night Auto
Actor Property PlayerRef Auto
ObjectReference Property SitSpot Auto
ObjectReference Property ExitSpot Auto
ObjectReference Property Blanket Auto
ObjectReference Property NamePlate Auto
ObjectReference Property BlankPlate Auto
ObjectReference[] Property Tidied Auto
{Small things that are always dusted before the Warden gets to them.}
Sound Property RestSound Auto

; 0 not here, 1 sitting, 2 asleep for good, 3 back at work, 4 walking out
int Property Mode = 0 Auto Hidden
int Line
Actor Me
float T
float Last
float Property TICK = 1.0 AutoReadOnly

Function Arrive()
	If Mode == 0 && Main.Ending == 0
		Me = GetActorReference()
		Me.MoveTo(SitSpot)
		Me.SetGhost(True)
		Me.BlockActivation(True)
		Me.EnableNoWait()
		Me.SetActorValue("Variable01", 242)
		Me.EvaluatePackage()
		Mode = 1
	EndIf
EndFunction

; A night that starts over hasn't let him in yet.
Function Hide()
	If Mode == 1 && Main.Stage < 90
		Me = GetActorReference()
		Me.DisableNoWait()
		Mode = 0
	EndIf
EndFunction

Event OnActivate(ObjectReference akActionRef)
	If akActionRef != PlayerRef || Main.Occupied() || Main.Voice.Speaking() > 0.0
		Return
	EndIf
	Me = GetActorReference()
	If Mode == 1
		If Main.Stage < 90
			Debug.Notification("He puts a finger to his lips and points, politely, at the dark.")
			Return
		EndIf
		If Line >= 3 && Main.HoldingCandle()
			If Main.GiveCandleMenu.Show() == 0
				BackToWork()
				Return
			EndIf
		EndIf
		Talk()
	ElseIf Mode == 3
		TM_Home h = TM_Home.Get()
		If h && Line % 2 == 1 && h.Folk.HrodgirSay()
			Line += 1
			Return
		EndIf
		Talk()
	EndIf
EndEvent

Function Talk()
	If Line == 2
		Main.ShowLedger(6)
	EndIf
	If Line > 7
		Line = 5
	EndIf
	Me.SetLookAt(PlayerRef)
	Main.Say(7 + 3 * ((Line > 2) as int) + Line, Me)
	Line += 1
EndFunction

; ---------------------------------------------------------------- the eighth candle

Function LieDown()
	If Mode != 1
		Return
	EndIf
	Me = GetActorReference()
	Mode = 2
	T = 0.0
	Me.ClearLookAt()
	RestSound.Play(Me)
	Me.EnableAI(False)
	; everyone who can stand, stands, and looks the same way
	int i = 1
	While i < 7
		Night.Staff[i].Attend(Me)
		i += 1
	EndWhile
	Night.Staff[0].BowTowards(Me, True)
	Main.End(1)
	Wake()
EndFunction

Function Wake()
	Last = Utility.GetCurrentRealTime()
	RegisterForSingleUpdate(TICK)
EndFunction

Function BackToWork()
	Mode = 3
	Me.SetActorValue("Variable01", 244)
	Me.EvaluatePackage()
	Night.Staff[0].BowTowards(PlayerRef, True)
	Main.Say(18, Me)
	Main.End(2)
EndFunction

Function ShowOut()
	If Mode != 1
		Return
	EndIf
	Me = GetActorReference()
	Mode = 4
	T = 0.0
	Main.Say(19, Me)
	Main.OpenDoor()
	Me.SetActorValue("Variable01", 231)
	Me.EvaluatePackage()
	Night.Staff[0].Stare()
	Main.End(3)
	Wake()
EndFunction

Event OnUpdate()
	Me = GetActorReference()
	float now = Utility.GetCurrentRealTime()
	float dt = now - Last
	If dt < 0.0 || dt > 4.0
		dt = TICK
	EndIf
	Last = now
	T += dt
	If Mode == 2
		If T > 12.0 && (!PlayerRef.HasLOS(Me) || T > 240.0 || !Main.InBarrow())
			Me.DisableNoWait()
			Blanket.EnableNoWait()
			NamePlate.EnableNoWait()
			BlankPlate.DisableNoWait()
			int i = 0
			While i < Tidied.Length
				Tidied[i].EnableNoWait()
				i += 1
			EndWhile
			i = 1
			While i < 7
				Night.Staff[i].Dismiss()
				i += 1
			EndWhile
			Mode = 0
			Return
		EndIf
	ElseIf Mode == 4
		If Me.GetDistance(ExitSpot) < 190.0 || T > 260.0 || !Main.InBarrow()
			Me.DisableNoWait()
			Main.ShutDoor()
			Mode = 0
			Return
		ElseIf T > 90.0 && !PlayerRef.HasLOS(Me)
			Me.MoveTo(ExitSpot)
		EndIf
	Else
		Return
	EndIf
	RegisterForSingleUpdate(TICK)
EndEvent
