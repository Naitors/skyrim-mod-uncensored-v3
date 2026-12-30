Scriptname TM_Slate extends TM_Annex
{A slate by the door that says what is waiting for him: at most four short lines, the most useful first.
It only ever looks. Nothing is taken, told, counted or begun by reading it, so everything on it is still there afterward.}

ObjectReference Property Slate Auto
TM_Kitchen Property Kitchen Auto
string[] Property Names Auto
{Theirs, and last of all the kettle's.}
string[] Property Gift Auto
{What goes after the names: 0 and 1 for one of them, 2 and 3 for two or three, 4 for more.}
string[] Property Word Auto
string[] Property Later Auto
string Property Waits Auto
{For the one he is in the middle of something with.}
string[] Property Table Auto
{0 to 2 a meal, 3 the oven, 4 to 6 both, 7 the long table is laid for everybody, 8 that and the oven.}
string[] Property News Auto
{0 the way below has been mended, 1 somebody is new, 2 both. Nothing of the hall: nobody gets as far as the slate without having seen it.}
string[] Property Quiet Auto
{For when there is nothing.}

; a raid is on
bool Down = False
float ReadAt = -100.0
int LastQuiet = 0
int BadWas = 0

; ---------------------------------------------------------------- whether it hangs there

bool Function Wanted()
	Return Helps && !Down && H.Step >= 3 && !H.Sw.Shut && H.Night.Phase == 0
EndFunction

Function Enter()
	Down = False
	Dress()
EndFunction

Function Bell()
	Down = True
	Dress()
EndFunction

Function Dress()
	; without asking first how it is: the last wish may still be on its way
	If Wanted()
		Slate.EnableNoWait()
	Else
		Slate.DisableNoWait()
	EndIf
EndFunction

Function Flip()
	Helps = !Helps
	Dress()
	If Helps && !Wanted()
		Debug.Notification("The slate will be back when the house is quiet.")
	ElseIf Helps
		Debug.Notification("The slate is back beside the way into the hall. It is up to date.")
	Else
		Debug.Notification("The slate is gone, peg and all. You will have to ask around.")
	EndIf
EndFunction

int Function Check()
	If H.Night.Phase != 0
		; the bell comes right after this, and does the work. A thing told to go is still there for a moment, and that is no fault
		BadWas = 0
		Return 0
	EndIf
	Dress()
	; a thing takes a moment to come or go. It is only wrong if it was wrong the last time as well
	int was = BadWas
	BadWas = (Slate.IsDisabled() == Wanted()) as int
	Return was * BadWas
EndFunction

; ---------------------------------------------------------------- reading it

Function Press(int aiKind, int aiExtra, TM_HomePress akIt)
	float now = Utility.GetCurrentRealTime()
	If !Wanted() || (now >= ReadAt && now - ReadAt < 8.0)
		; the last answer is still in front of him
		Return
	EndIf
	ReadAt = now
	H.SndPen.Play(akIt)
	string[] says = Reading()
	If !Wanted()
		; the bell has gone meanwhile
		Return
	EndIf
	int said = 0
	int i = 0
	While i < says.Length && said < 4
		If says[i] != ""
			Debug.Notification(says[i])
			said += 1
		EndIf
		i += 1
	EndWhile
	If said == 0
		LastQuiet = (LastQuiet + Utility.RandomInt(1, Quiet.Length - 1)) % Quiet.Length
		Debug.Notification(Quiet[LastQuiet])
	EndIf
EndFunction

; What there is to collect, who wants him, what is new, what there is to eat, and who will want him later. Empty where there is nothing.
string[] Function Reading()
	bool[] gives = new bool[9]
	bool[] talks = new bool[9]
	bool[] sleeps = new bool[9]
	string[] says = new string[5]
	TM_Folk f = H.Folk
	bool busy = f.AnyMoment() || f.AtTable()
	int isNew = 0
	int i = 0
	While i < f.People.Length
		TM_Resident her = f.People[i]
		If !her.Here
			; not yet, and nothing here says so
		ElseIf !her.Met
			isNew = 2
		ElseIf her.Moment == 1 || her.Moment == 2
			says[1] = Names[i] + " " + Waits
		Else
			bool thing = her.GiftReady
			; two of them only ever have something to tell him
			bool tale = i == 1 || i == 4
			bool talk = her.HasWord() || (thing && tale) || (i == 6 && f.Lady.HasRemark()) || (i == 7 && f.Guard.Remark >= 0)
			bool sits = !busy && her.Done < 4 && her.MomentDawn < H.Dawns
			If her.Hidden_ || her.Place == 3
				sleeps[i] = thing || talk || sits
			Else
				gives[i] = thing && !tale
				bool here_ = !sits || OnHerFloor(her)
				talks[i] = talk || (sits && here_)
				sleeps[i] = !here_ && !talk && !gives[i]
			EndIf
		EndIf
		i += 1
	EndWhile
	gives[8] = H.KeyWaiting()
	says[0] = Line(gives, Gift)
	If says[1] == ""
		says[1] = Line(talks, Word)
	EndIf
	TM_Household staff = H.Servants()
	If staff && staff.Fresh >= 0 && staff.Staff[staff.Fresh].Up
		isNew = 2
	EndIf
	isNew += H.Castle.UnseenBelow as int
	If isNew > 0
		says[2] = News[isNew - 1]
	EndIf
	says[3] = Eating()
	says[4] = Line(sleeps, Later)
	Return says
EndFunction

; One of them never leads him up or down a stair (TM_Resident.MomentReady, which also says so, and can't be asked for that reason).
bool Function OnHerFloor(TM_Resident akHer)
	If akHer.Who != 7
		Return True
	EndIf
	ObjectReference at = akHer.GetReference()
	Return at && Math.abs(akHer.MomentSpots[akHer.Done].GetPositionZ() - at.GetPositionZ()) <= 200.0
EndFunction

string Function Eating()
	bool baked = Kitchen.Baking >= 0 && (Kitchen.Done || Utility.GetCurrentGameTime() - Kitchen.Since >= 0.0416)
	If H.Supper == 1 || H.Supper == 2
		Return Table[7 + (baked as int)]
	EndIf
	int k = 0
	If Kitchen.Plate()
		k = Kitchen.Out
	EndIf
	If baked
		Return Table[3 + k]
	ElseIf k > 0
		Return Table[k - 1]
	EndIf
	Return ""
EndFunction

; All of them by name, the kettle first. More than seven are everybody.
string Function Line(bool[] akWho, string[] akEnds)
	int n = 0
	int i = 0
	While i < 9
		n += akWho[i] as int
		i += 1
	EndWhile
	If n == 0
		Return ""
	ElseIf n > 7
		Return "Everybody " + akEnds[0]
	EndIf
	string s = ""
	int left = n
	i = 0
	While i < 9
		int k = (i + 8) % 9
		If akWho[k]
			If left == n
				s = Names[k]
			ElseIf left == 1
				s += " and " + Names[k]
			Else
				s += ", " + Names[k]
			EndIf
			left -= 1
		EndIf
		i += 1
	EndWhile
	; the same words all day, and others tomorrow
	int e = H.Dawns % 2
	If n > 3
		e = 4
	ElseIf n > 1
		e += 2
	EndIf
	Return s + " " + akEnds[e]
EndFunction
