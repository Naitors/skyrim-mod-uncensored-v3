Scriptname TM_CandleHead extends ObjectReference
{The wax. Pointing at it and pressing does what fingers would.}

TM_Candle Property Owner Auto

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == Owner.Main.PlayerRef
		Owner.Touch()
	EndIf
EndEvent
