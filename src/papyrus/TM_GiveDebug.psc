Scriptname TM_GiveDebug extends Quest
{"startquest TM_Debug" puts the bug-report power in the player's list. Nothing else ever does.}

Actor Property PlayerRef Auto
Spell Property Power Auto

Event OnInit()
	If IsRunning()
		PlayerRef.AddSpell(Power, True)
		Stop()
	EndIf
EndEvent
