Scriptname TM_Score extends TM_Annex
{A round of drills that counts: his best is chalked on a board, and a good one leaves his arm warm for the road, once a day.
It hears of a round only when that is over (TM_Guard.Finish), so it can't be in the way of one. A round in which nothing was hit is no news to it.}

Actor Property PlayerRef Auto
TM_Guard Property Guard Auto
{She counts. Before she is here there is nobody to drill him, and no board.}
ObjectReference Property Board Auto
ObjectReference[] Property Marks Auto
{What is chalked on it: one stroke, two, and so on to ten. Never more than one of these is there.}
Spell Property Warmth Auto
{Small, and gone by itself. Never more than one of it, and none once the bell has gone.}
int Property Enough = 8 Auto
{From so many of ten on it is a good round.}

int Property Best = 0 Auto Hidden
int Property WarmDawn = -1 Auto Hidden
{Which of the house's days had its good round already, and when that was.}
float Property WarmAt = -9.0 Auto Hidden

int Hung = -1                                        ; what hangs there: -1 can't say, 0 nothing, 1 an empty board, 2 one stroke on it, and so on

; ---------------------------------------------------------------- the board

int Function Meant()
	If !Helps || !Guard || !Guard.Her || !Guard.Her.Here || H.Night.Phase != 0 || H.Sw.Shut
		Return 0
	EndIf
	Return 1 + Best
EndFunction

Function Put(int aiWhat)
	If aiWhat == Hung || !Board
		Return
	EndIf
	Hung = aiWhat
	Show(Board, aiWhat > 0)
	int i = 0
	While i < Marks.Length
		Show(Marks[i], i == aiWhat - 2)
		i += 1
	EndWhile
EndFunction

Function Show(ObjectReference akWhat, bool abOn)
	If !akWhat
		Return
	ElseIf abOn && akWhat.IsDisabled()
		akWhat.EnableNoWait()
	ElseIf !abOn && akWhat.IsEnabled()
		akWhat.DisableNoWait()
	EndIf
EndFunction

Function Dress()
	int want = Meant()
	If want == Hung
		Return
	ElseIf want > 0 && Board && Board.IsDisabled() && Guard.OnFloor()
		; he would see it being hung up. It can wait until he has gone
		Return
	EndIf
	Put(want)
EndFunction

Function Enter()
	; the one time to look at all of it, whatever it was
	Hung = -1
	Dress()
EndFunction

Function Leave()
	Dress()
EndFunction

; Raids are as hard as they are: what he has from the floor stays behind, and nothing is said about it.
Function Bell()
	Cool()
	Hung = -1
	Put(0)
EndFunction

Function Press(int aiKind, int aiExtra, TM_HomePress akIt)
	If !Helps
		Return
	ElseIf Best < 1
		Debug.Notification("Nothing on it yet. It is waiting for the best round of ten.")
	ElseIf Fresh()
		Debug.Notification("Your best is " + Best + " of ten. " + Enough + " or more today, and your arm is warm for the road.")
	Else
		Debug.Notification("Your best is " + Best + " of ten. The next good round counts after a night's sleep.")
	EndIf
EndFunction

; ---------------------------------------------------------------- a round is over

; Once to each of the house's days, to each day of the calendar, and never twice within eight hours, however he waits.
bool Function Fresh()
	float now = Utility.GetCurrentGameTime()
	Return H.Dawns != WarmDawn && (now as int) != (WarmAt as int) && now - WarmAt >= 0.333
EndFunction

Function Scored(int aiGood)
	If !Helps || aiGood < 1 || H.Night.Phase != 0 || H.Sw.Shut
		Return
	EndIf
	If aiGood > 10
		aiGood = 10
	EndIf
	bool warm = aiGood >= Enough && Warmth && Fresh()
	If warm
		WarmDawn = H.Dawns
		WarmAt = Utility.GetCurrentGameTime()
		Warmth.Cast(PlayerRef, PlayerRef)
		If H.Night.Phase != 0
			; the bell has gone in the very same moment
			Cool()
		EndIf
	EndIf
	If aiGood > Best
		Best = aiGood
		Put(Meant())
		If warm
			Debug.Notification("The best so far. It goes on the board, and your arm is warm for the road.")
		Else
			Debug.Notification("The best so far. It goes on the board.")
		EndIf
	ElseIf warm
		; once a day at the most, and otherwise he would never know
		Debug.Notification("Your arm is warm for the road.")
	EndIf
EndFunction

Function Cool()
	If Warmth
		PlayerRef.DispelSpell(Warmth)
	EndIf
EndFunction

; Off: no board, and what is left of today's is gone as well. His best is kept, and so is the day: off and on again is no second round.
Function Flip()
	Helps = !Helps
	If Helps
		Put(Meant())
		Debug.Notification("On. Your best round of drills is kept, and a good one is worth something.")
	Else
		Cool()
		Put(0)
		Debug.Notification("Off. A round of drills is only a round of drills.")
	EndIf
EndFunction

int BadWas = 0
int Function Check()
	; a night looks round before its bell takes the board down: that is no fault
	If !Board || H.Night.Phase != 0
		Return 0
	EndIf
	int up = 0
	int i = 0
	While i < Marks.Length
		If Marks[i].IsEnabled()
			up += 1
		EndIf
		i += 1
	EndWhile
	If up > 1 || (up == 1 && Board.IsDisabled()) || (Board.IsEnabled() && Meant() == 0)
		; two counts on one board, or a board where there should be none. Things take a moment to go: it is only wrong if it was wrong last time as well
		Hung = -1
		Put(Meant())
		BadWas += 1
		If BadWas > 1
			Return 1
		EndIf
		Return 0
	EndIf
	BadWas = 0
	Return 0
EndFunction
