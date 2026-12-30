Scriptname TM_Choose extends TM_Annex
{After the story he may say who comes tonight, out of those he has beaten before and who would come again anyway.
It only asks. The bell, the night and what a night like that counts for are TM_Main.Ring's business. Whatever isn't quite in order, it leaves
the chain alone, and then it rings as if there had never been a question.}

Message Property Ask Auto
{0 whoever comes, 1 to 3 the first three crews, 4 the others, 5 not tonight}
Message Property AskMore Auto
{0 to 2 the last three crews, 3 not tonight}
GlobalVariable[] Property KnownG Auto
{One for each crew, in the order of WaveOf: its button is only there when this is 1. They are set right before the question.}
GlobalVariable Property MoreG Auto
{The same for the way to the second box.}

int Property Beaten = 0 Auto Hidden
{Who has been seen off once, one bit for each of the first four crews. TM_HouseNights keeps count of the other two.}

bool Asking = False
float AskedAt = -1.0
float Answered = -9.0

; ---------------------------------------------------------------- whom he may ask for

; Which wave is behind which button. Only those: everybody else comes once, comes visiting, or belongs to the story.
int Function WaveOf(int aiCrew)
	If aiCrew < 4
		Return 5 + aiCrew
	EndIf
	Return 10 + aiCrew
EndFunction

bool Function Known(int aiCrew)
	If aiCrew < 4
		Return Math.LogicalAnd(Beaten, Math.LeftShift(1, aiCrew)) != 0
	EndIf
	; neither of these two ever comes again before both have been here (TM_HouseNights.Choose)
	Return H.Nights.Came(14) && H.Nights.Came(15)
EndFunction

; How many buttons there would be, and each of them put in or left out.
int Function Lay()
	int n = 0
	int more = 0
	int i = 0
	While i < 6
		bool yes = Known(i)
		KnownG[i].SetValueInt(yes as int)
		If yes
			n += 1
			If i > 2
				more = 1
			EndIf
		EndIf
		i += 1
	EndWhile
	MoreG.SetValueInt(more)
	Return n
EndFunction

; Told after every night that was kept after the story, whether or not this help is switched on.
Function Kept(int aiWave)
	If aiWave >= 5 && aiWave <= 8
		Beaten = Math.LogicalOr(Beaten, Math.LeftShift(1, aiWave - 5))
	EndIf
	If H.Night.Chosen
		; there may be no new day after this one, and what he had asked the house for is used up all the same
		H.Dress()
	EndIf
EndFunction

; ---------------------------------------------------------------- a load, and the switch

; No box outlives a load, and whoever was waiting for its answer may not have either.
Function Setup()
	Asking = False
	AskedAt = -1.0
EndFunction

Function Flip()
	Helps = !Helps
	If Helps
		Debug.Notification("The chain will ask first, when it is nobody's turn in particular.")
	Else
		Debug.Notification("The chain only rings now. Whoever comes, comes.")
	EndIf
EndFunction

; ---------------------------------------------------------------- the question

bool Function Pulled()
	If !Helps
		Return False
	ElseIf Asking && !Forgotten()
		; he has pulled twice, and the question is on its way or on his screen
		Return True
	EndIf
	; before anything that lets go of this script, or the second pull gets past the line above
	Asking = True
	AskedAt = Utility.GetCurrentRealTime()
	bool mine = True
	If AskedAt >= Answered && AskedAt - Answered < 1.0
		; that was still the second of two pulls
	ElseIf !H || !H.Main || !H.Night || !H.Nights || !H.Sw
		mine = False
	ElseIf H.Night.Chosen && H.Sw.Shut
		; the last one he asked for is only just over, and the house is still counting
		Debug.Notification("Not just now.")
	ElseIf !Quiet() || H.Nights.Next != -1 || !Ask || !AskMore || !KnownG || !MoreG || Lay() < 2
		mine = False
	Else
		Offer()
	EndIf
	Asking = False
	AskedAt = -1.0
	Return mine
EndFunction

Function Offer()
	float x = H.PlayerRef.GetPositionX()
	float y = H.PlayerRef.GetPositionY()
	int who = AskWho()
	Answered = Utility.GetCurrentRealTime()
	If who == -2
		Return
	EndIf
	; the world stands still behind a box, unless he has a mod that lets it run on
	x -= H.PlayerRef.GetPositionX()
	y -= H.PlayerRef.GetPositionY()
	If !Helps || !Quiet() || x * x + y * y > 62500.0 || (who >= 0 && H.Nights.Next != -1)
		If H.Night.Phase == 0
			Debug.Notification("Not just now.")
		EndIf
		Return
	EndIf
	H.Main.Ring(who)
EndFunction

; -1 whoever comes, -2 nobody, otherwise which wave.
int Function AskWho()
	int b = Ask.Show()
	If b == 0
		Return -1
	ElseIf b >= 1 && b <= 3 && Known(b - 1)
		Return WaveOf(b - 1)
	ElseIf b == 4
		b = AskMore.Show()
		If b >= 0 && b <= 2 && Known(3 + b)
			Return WaveOf(3 + b)
		EndIf
	EndIf
	Return -2
EndFunction

; He is on the working side of the curtain, and nothing is going on.
bool Function Quiet()
	TM_Main m = H.Main
	Return m.Stage > 90 && H.Night.Phase == 0 && !H.Sw.Shut && m.InBarrow() && !H.InWing() && !m.Occupied() && !m.Walk.Moving && !m.PlayerRef.IsInCombat()
EndFunction

; A question can't stay open for ten minutes with him at the chain again. Something has gone wrong with it, and the chain must not hang on that.
bool Function Forgotten()
	float now = Utility.GetCurrentRealTime()
	Return AskedAt >= 0.0 && (now < AskedAt || now - AskedAt > 600.0)
EndFunction
