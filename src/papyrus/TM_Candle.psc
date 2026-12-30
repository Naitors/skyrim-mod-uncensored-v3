Scriptname TM_Candle extends ObjectReference
{One of the nine. The stand itself is the switch for walking by candlelight; the wax on top is TM_CandleHead.}

TM_Main Property Main Auto
int Property Number Auto
{1 to 9. 8 is the one without an owner, 9 is nobody's.}
ObjectReference Property HeadLit Auto
ObjectReference Property HeadDark Auto
ObjectReference Property Flame Auto
ObjectReference Property LightRef Auto
ObjectReference Property Hum Auto
ObjectReference Property StandSpot Auto
Sound Property PinchSound Auto
Sound Property LightSound Auto

bool Property Lit = false Auto Hidden

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == Main.PlayerRef
		Main.WalkFrom(Self)
	EndIf
EndEvent

; who: 0 nobody (setting the stage), 1 the Warden, 2 a raider, 3 his lordship, 4 a trap or the draught
Function SetLit(bool abLit, int aiWho)
	If abLit == Lit
		Return
	EndIf
	Lit = abLit
	Show()
	If aiWho != 0
		If abLit
			LightSound.Play(Flame)
		Else
			PinchSound.Play(HeadDark)
		EndIf
	EndIf
	Main.OnCandle(Self, aiWho)
EndFunction

; Put every part of the candle where the flag says it should be. Safe to call at any time.
Function Show()
	bool shown = !Lit
	int goes = 0
	; if somebody changes it while it is being changed, go round again
	While shown != Lit && goes < 6
		shown = Lit
		goes += 1
		If shown
			HeadLit.EnableNoWait()
			HeadDark.DisableNoWait()
			Flame.EnableNoWait()
			LightRef.EnableNoWait()
			Hum.EnableNoWait()
		Else
			HeadDark.EnableNoWait()
			HeadLit.DisableNoWait()
			Flame.DisableNoWait()
			LightRef.DisableNoWait()
			Hum.DisableNoWait()
		EndIf
	EndWhile
EndFunction

; The Warden's fingers, or the Warden's flame.
Function Touch()
	If Number == 9
		Main.TouchNinth()
	ElseIf Lit
		If Main.MayPinch(Self)
			SetLit(False, 1)
			Main.Hands.Tick()
		EndIf
	ElseIf Main.MayLight(Self)
		SetLit(True, 1)
		Main.Hands.Tick()
	EndIf
EndFunction
