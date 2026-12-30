Scriptname TM_BookRead extends ObjectReference
{Tells the story that something has been read. Which: 1 the first ledger, 2 the letter, 3 the last page.}

TM_Main Property Main Auto
int Property Which Auto

Event OnRead()
	Main.OnBook(Which)
EndEvent

Event OnActivate(ObjectReference akActionRef)
	If akActionRef == Main.PlayerRef
		Main.OnBook(Which)
	EndIf
EndEvent
