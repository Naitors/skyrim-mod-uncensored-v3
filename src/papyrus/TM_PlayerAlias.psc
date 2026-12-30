Scriptname TM_PlayerAlias extends ReferenceAlias
{The only part of the mod that listens outside the barrow: loads, changes of place, and the candle being taken in hand.}

TM_Main Property Main Auto
TM_Night Property Night Auto
Light Property WardensCandle Auto
bool Wishing = False
float SleptFrom = 0.0
float WaitFrom = 0.0

Event OnPlayerLoadGame()
	Main.Voice.Hush()
	Main.Health.Check()
	If Main.InBarrow()
		Main.Hands.Begin()
		Main.Extras.Enter()
	EndIf
	Night.Wake()
	Rooms()
	; last of all: whoever was in the middle of a sentence
	Main.Voice.Tell(True)
EndEvent

; The part of the house that a save from before may never have heard of.
Function Rooms()
	UnregisterForSleep()
	RegisterForSleep()
	UnregisterForMenu("Sleep/Wait Menu")
	RegisterForMenu("Sleep/Wait Menu")
	TM_Home h = TM_Home.Get()
	If h
		h.Wake()
	EndIf
EndFunction

Event OnInit()
	RegisterForSleep()
	RegisterForMenu("Sleep/Wait Menu")
EndEvent

Event OnMenuOpen(string asMenu)
	WaitFrom = Utility.GetCurrentGameTime()
EndEvent

; He has waited an hour or more. The windows know before he looks up.
Event OnMenuClose(string asMenu)
	TM_Home h = TM_Home.Get()
	If h && Main.InBarrow() && Night.Phase == 0 && Utility.GetCurrentGameTime() - WaitFrom > 0.03
		h.Waited()
	EndIf
EndEvent

Event OnSleepStart(float afSleepStartTime, float afDesiredSleepEndTime)
	SleptFrom = Utility.GetCurrentGameTime()
EndEvent

; An hour or more, anywhere in the barrow, is another day.
Event OnSleepStop(bool abInterrupted)
	If Main.InBarrow() && Utility.GetCurrentGameTime() - SleptFrom > 0.04
		TM_Home h = TM_Home.Get()
		If h
			h.Castle.Mend()
			h.Dawn(False)
			If Night.Phase == 0
				h.Afresh()
			EndIf
		EndIf
	EndIf
EndEvent

Event OnLocationChange(Location akOldLoc, Location akNewLoc)
	If !Main.InBarrow()
		TM_Home h = TM_Home.Get()
		If h && h.Step >= 3
			h.Castle.Mend()
		EndIf
	EndIf
	Main.OnTravel(akNewLoc)
	Main.Extras.OnPlace(akNewLoc)
EndEvent

Event OnObjectEquipped(Form akBaseObject, ObjectReference akReference)
	If akBaseObject == WardensCandle && !Wishing
		Wishing = True
		; menus stop the clock, so this lands once the pack is closed
		RegisterForSingleUpdate(0.6)
	EndIf
EndEvent

Event OnUpdate()
	If Wishing
		Wishing = False
		Main.Wish()
	EndIf
EndEvent
