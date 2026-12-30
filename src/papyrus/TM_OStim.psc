Scriptname TM_OStim extends Quest
{Optional. Detects whether OStim is present and starts a scene when asked.}

TM_Night Property Night Auto
Actor Property PlayerRef Auto
GlobalVariable Property Present Auto
ObjectReference Property NookBed Auto

bool Function Here()
	int at = Game.GetModByName("OStim.esp")
	bool yes = at != 255 && at >= 0
	Present.SetValueInt(yes as int)
	Return yes
EndFunction

bool Function Running()
	If !Here()
		Return False
	EndIf
	Return OThread.GetThreadCount() > 0
EndFunction

bool Function AtHome(TM_Resident akHer, ObjectReference akBed)
	If !Here() || !akHer
		Return False
	EndIf
	Actor[] both = new Actor[2]
	both[0] = PlayerRef
	both[1] = akHer.GetActorReference()
	Return OThread.QuickStart(both, "", akBed) >= 0
EndFunction

bool Function Together(Actor akHer)
	If !Here() || !akHer
		Return False
	EndIf
	Actor[] both = new Actor[2]
	both[0] = PlayerRef
	both[1] = akHer
	Return OThread.QuickStart(both, "", NookBed) >= 0
EndFunction

bool Function ByChoice(Actor akHer, ObjectReference akBed)
	If !Here() || !akHer
		Return False
	EndIf
	Actor[] both = new Actor[2]
	both[0] = PlayerRef
	both[1] = akHer
	Return OThread.QuickStart(both, "", akBed) >= 0
EndFunction
