Scriptname TM_Start extends Quest
{"startquest TM_Start" delivers the letter at once, for anyone the courier never finds.}

TM_Main Property Main Auto

Event OnInit()
	If IsRunning()
		Main.HandLetter()
		Stop()
	EndIf
EndEvent
