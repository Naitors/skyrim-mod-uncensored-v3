Scriptname TM_GossipCandle extends ObjectReference
{A small light somebody left. It burns out by itself, a day or so on, and takes everything with it.}

Light Property Glow Auto
ObjectReference Lit

Event OnInit()
	If Is3DLoaded()
		Burn()
	EndIf
EndEvent

Event OnLoad()
	Burn()
EndEvent

Function Burn()
	If !Lit
		Lit = PlaceAtMe(Glow)
		Lit.MoveTo(Self, 0.0, 0.0, 22.0)
		RegisterForSingleUpdateGameTime(30.0)
	EndIf
EndFunction

Event OnUpdateGameTime()
	If Lit
		Lit.DisableNoWait()
		Lit.Delete()
		Lit = None
	EndIf
	DisableNoWait()
	Delete()
EndEvent
