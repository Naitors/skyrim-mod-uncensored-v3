Scriptname TM_Press extends ObjectReference
{Every plain "press this" thing in the barrow. Kind says which.
1 door, 2 bell chain, 3 thane's plinth, 4 offering pedestal, 5 stone ledge, 6 kettle, 7 offering ledge, 8 hook board,
9 sign, 10 hat rack, 11 goat, 12 sarcophagus, 13 the dice table}

TM_Main Property Main Auto
int Property Kind Auto
int Property Extra Auto

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == Main.PlayerRef
		Main.Press(Kind, Extra, Self)
	EndIf
EndEvent
