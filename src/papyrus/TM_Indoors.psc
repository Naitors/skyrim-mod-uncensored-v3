Scriptname TM_Indoors extends TM_Annex
{The candle, raised inside: every bell pull, the way back, and how the house should be.
It has no road of its own. Whatever a bell pull refuses, it refuses, because it pulls one.}

Message Property Ask Auto
{0 somewhere in the house, 1 back to where he was, 2 how the house should be, 3 never mind. Only shown when there is a way back:
without one, the box of the bell pulls has everything in it already, and that saves him a menu.}

bool Function Wished()
	; before the hearth burns he has only his way about with a light in his hand, and nothing is offered
	If !Helps || H.Step < 3
		Return False
	EndIf
	; the end of a raid night: the bolt is still on, and no bell pull answers either
	If H.Sw.Shut
		Return True
	EndIf
	If H.PlayerRef.IsInCombat()
		Debug.Notification("It won't come steady. Not while someone is trying to kill you.")
	ElseIf H.PlayerRef.GetSitState() != 0 || H.PlayerRef.GetSleepState() != 0
		; the game can't move somebody who is in a chair without breaking one of the two
		Debug.Notification("The flame leans, and waits. You'd have to get up first.")
	ElseIf AskedToStay() || H.Folk.Guard.Drilling > 0 || SpokenTo()
		Debug.Notification("The flame won't lean. Somebody here isn't finished with you.")
	ElseIf !H.CanGoBack || !Ask
		H.Castle.Pull(-1, H.PlayerRef)
	Else
		Offer()
	EndIf
	Return True
EndFunction

Function Offer()
	int b = Ask.Show()
	If H.Night.Phase != 0 || H.Sw.Shut || H.Main.Walk.Moving || H.PlayerRef.IsInCombat()
		; the bell has gone while he was reading. Not another box now
		Return
	EndIf
	If b == 0
		H.Castle.Pull(-1, H.PlayerRef)
	ElseIf b == 1
		H.CanGoBack = False
		H.Main.Walk.Go(H.Main.ReturnSpot, 2)
	ElseIf b == 2
		H.Settings()
	EndIf
EndFunction

; He sits at the one supper, or somebody has asked him to stay a while: only near her or the place she means. At the other end of the house he may go wherever a bell pull would take him, and she keeps it for another time.
bool Function AskedToStay()
	If H.Supper == 2 && H.PlayerRef.GetDistance(H.Folk.Seats[0]) < 1300.0
		Return True
	EndIf
	int i = 0
	While i < H.Folk.People.Length
		TM_Resident her = H.Folk.People[i]
		If her.Moment != 0
			ObjectReference at = her.GetReference()
			If (at && H.PlayerRef.GetDistance(at) < 900.0) || (her.Lead && H.PlayerRef.GetDistance(her.Lead) < 900.0)
				Return True
			EndIf
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

; Somebody within a few steps of him is in the middle of a sentence. The other end of the hall may talk as it likes. Only with voices.
bool Function SpokenTo()
	TM_Voice v = H.Main.Voice
	If v.Speaking() == 0.0
		Return False
	EndIf
	int i = 0
	While i < v.Mouths.Length
		If v.Still[i] > 0.0 && v.Mouths[i] && H.PlayerRef.GetDistance(v.Mouths[i]) < 300.0
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Function Flip()
	Helps = !Helps
	If Helps
		Debug.Notification("Raise the candle indoors, and it will ask you where.")
	Else
		Debug.Notification("Indoors, the candle only remembers the way back now.")
	EndIf
EndFunction
