Scriptname TM_HomePress extends ObjectReference
{Every plain "press this" thing in the house. Kind says which; TM_Home.Press has the list.}

TM_Home Property H Auto
int Property Kind Auto
int Property Extra Auto
ObjectReference Property Target Auto
{What it stands for, where it stands for something else: the seat in a settle, the marker at a frame. Otherwise itself.}

Event OnInit()
	If Kind == 6 || Kind == 7
		; a chest beside a bench asks first, and so may the basket and the chest for everything else: TM_Home opens them
		BlockActivation(True)
	EndIf
EndEvent

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == H.PlayerRef
		H.Press(Kind, Extra, Self)
	EndIf
EndEvent
