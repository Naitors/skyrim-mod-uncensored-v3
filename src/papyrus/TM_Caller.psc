Scriptname TM_Caller extends ReferenceAlias
{Somebody who got out alive comes back, alone, on her own terms, because she would like to know who beat her.
Two aliases use this: Which 0 is the Captain, 1 is Vesna. It is a conversation. Anything past that is hers to agree to,
only exists if another mod provides it, and nothing is missing when it doesn't.}

TM_Main Property Main Auto
TM_Night Property Night Auto
TM_Caller Property Other Auto
Actor Property PlayerRef Auto
int Property Which Auto
ObjectReference Property WaitSpot Auto
ObjectReference Property NookSpot Auto
ObjectReference Property NookStand Auto
Message[] Property Talk Auto
{Three exchanges, two answers each.}
int[] Property Better Auto
{Which answer she likes.}
Message Property Drink Auto
{0 one more cup, 1 good night, 2 stay a while (only with OStim, only if she has enjoyed herself)}
GlobalVariable Property Willing Auto
Message Property Parting Auto
ObjectReference Property Gift Auto
bool Property Here = False Auto Hidden
int Visits
int Said
int Liked
Actor Me

; After an ordinary night, now and then.
Function Consider()
	If Which == 0 && !Main.VeraOut
		If Other
			Other.Consider()
		EndIf
		Return
	ElseIf Which == 1 && !Main.VesnaOut
		Return
	EndIf
	If Here || Main.Extras.NightsKept % 4 != 2
		Return
	EndIf
	Me = GetActorReference()
	Me.MoveTo(WaitSpot)
	Me.BlockActivation(True)
	Me.SetGhost(True)
	Me.EnableNoWait()
	Me.SetActorValue("Variable01", 243)
	Me.EvaluatePackage()
	Here = True
	Said = 0
	Liked = 0
	Debug.Notification("Someone has knocked. On a barrow.")
	RegisterForSingleUpdateGameTime(10.0)
EndFunction

Event OnUpdateGameTime()
	If Here && !Main.Scenes.Running()
		SeeOut()
	ElseIf Here
		RegisterForSingleUpdateGameTime(2.0)
	EndIf
EndEvent

Function SeeOut()
	If Here
		Here = False
		Me = GetActorReference()
		Me.DisableNoWait(True)
		If Liked >= 2 && Visits == 0
			Gift.EnableNoWait()
		EndIf
		Visits += 1
	EndIf
	If Other && Which == 0
		Other.SeeOut()
	EndIf
EndFunction

Event OnActivate(ObjectReference akActionRef)
	If akActionRef != PlayerRef || !Here || Main.Occupied() || Night.Phase != 0
		Return
	EndIf
	If Said < 3
		int b = Talk[Said].Show()
		If b == Better[Said]
			Liked += 1
		EndIf
		Said += 1
		If Said == 3
			; the chair by the fire, and the good stool
			GetActorReference().MoveTo(NookSpot)
			Main.Walk.Go(NookStand, 0)
		EndIf
		Return
	EndIf
	TM_Home h = TM_Home.Get()
	If h
		h.Folk.CallerSay(Which)
	EndIf
	Main.Scenes.Here()
	Willing.SetValueInt((Liked >= 2) as int)
	int d = Drink.Show()
	If d == 0
		PlayerRef.AddItem(Main.Soup, 1, False)
	ElseIf d == 1
		Parting.Show()
		SeeOut()
	ElseIf d == 2 && Liked >= 2
		If !Main.Scenes.Together(GetActorReference())
			Debug.Notification("She laughs, and pours another instead.")
		EndIf
	EndIf
EndEvent
