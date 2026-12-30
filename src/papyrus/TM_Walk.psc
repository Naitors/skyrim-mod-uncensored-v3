Scriptname TM_Walk extends Quest
{Moves the Warden, once, in the dark, between two frames of a short fade. The fade ends by itself, so it can never stick.}

TM_Main Property Main Auto
Actor Property PlayerRef Auto
ImageSpaceModifier Property WalkFade Auto
Sound Property WalkSound Auto
bool Property Moving = False Auto Hidden
ObjectReference Dest
int How
int Step

Function Go(ObjectReference akDest, int aiHow)
	If Moving || !akDest
		Return
	EndIf
	Moving = True
	Dest = akDest
	How = aiHow
	Step = 0
	Dark()
EndFunction

; A night with somebody takes longer to go by than a step does, and there is more to put right before it is light.
Function Dark()
	WalkSound.Play(PlayerRef)
	If How == 3
		TM_Home.Get().NightFall.Apply()
		RegisterForSingleUpdate(4.3)
	Else
		WalkFade.Apply()
		RegisterForSingleUpdate(0.45)
	EndIf
EndFunction

; The same, but somebody finishes her sentence first.
Function GoSoon(ObjectReference akDest, int aiHow)
	If Moving || !akDest
		Return
	EndIf
	Moving = True
	Dest = akDest
	How = aiHow
	Step = -1
	RegisterForSingleUpdate(4.5)
EndFunction

Function Fade()
	WalkFade.Apply()
EndFunction

Event OnUpdate()
	If !Moving
		Return
	EndIf
	If How == 3 && (!Main.InBarrow() || Main.Night.Phase != 0)
		; he has walked out on it, or the bell has gone
		Moving = False
		Dest = None
		TM_Home.Get().Folk.NoStay()
		Return
	EndIf
	If Step < 0 && Step > -60 && Main.Voice.Speaking() > 0.0
		; with voices it can take longer. Half a minute at the most
		Step -= 1
		RegisterForSingleUpdate(0.5)
	ElseIf Step < 0
		Step = 0
		Dark()
	ElseIf Step == 0
		Step = 1
		PlayerRef.MoveTo(Dest)
		RegisterForSingleUpdate(0.3)
		If How != 3
			; nobody sees the sky change in the dark. After a night with somebody the hour isn't known yet: TM_Folk.InTheMorning
			TM_Home.Get().Afresh()
		EndIf
	Else
		Moving = False
		Dest = None
		Main.Arrived(How)
	EndIf
EndEvent

; After a load, or whenever the self-check asks.
Function Unstick()
	If Moving
		RegisterForSingleUpdate(0.5)
	EndIf
EndFunction
