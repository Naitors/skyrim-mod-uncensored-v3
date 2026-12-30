Scriptname TM_TopUp extends TM_Annex
{Filling his pack again from his own chests, the way he once said he carries it. It asks at the basket.
Two rules hold everywhere in here: a thing only ever goes from one of his chests to him, in one move that the game does by itself, and never
more of it than the chest has or than he is short of. Nothing is made, nothing is thrown away, and nothing is taken from him.}

Message Property Ask Auto
{As long as it knows nothing: 0 put things in, 1 this is what I carry, 2 never mind}
Message Property AskAgain Auto
{From then on: 0 put things in, 1 this is what I carry from now on, 2 top me up, 3 never mind}
MiscObject Property Lockpick Auto
Ammo Property Conjured Auto
{Is in his pack only for as long as the bow is.}
Keyword[] Property Never Auto
{Whatever has one of these is left alone: what the game itself marks as not to be parted with, and what is conjured.}

; what he said he carries. A thing that no longer exists keeps its place until he has been told, and then the place is empty
Form[] What
int[] Many
string[] Called
int Known = 0

; the list being made. It takes the place of the other one only when it is whole
Form[] NewWhat
int[] NewMany
string[] NewCalled
int NewN = 0
bool TooMany = False
int Seen = 0
int Round = 0
bool Fresh = False

; 0 nothing, 1 looking through his pack, 2 filling it, 3 saying how that went
int Job = 0
; which one is next. Whoever takes a number takes it away: after a load there may be two at this, and nothing may be brought twice
int At = 0
int Moved = 0
int Waited = 0
int InBasket = 0
int Hands = 0
bool[] Short
float Since = 0.0
; the sorter was carrying things from one chest to another meanwhile, and how often it has been gone through again for that
bool Stirred = False
int Again = 0
bool Asking = False
float AskedAt = 0.0

; ---------------------------------------------------------------- the basket has been pressed

bool Function Opened(int aiChest)
	If aiChest >= 0 || !Helps || !Ask
		Return False
	EndIf
	; asked before the next line, because each of these two can keep a script waiting, and between that line and the box nothing may
	bool other = Utility.IsInMenuMode() || H.PlayerRef.IsInCombat()
	float now = Utility.GetCurrentRealTime()
	If Asking && now >= AskedAt && now - AskedAt < 1.0
		; twice in one breath is once
		Return True
	ElseIf other
		Return False
	EndIf
	If Job > 0 && now >= Since && now - Since < 30.0
		If Job == 1
			Debug.Notification("Still counting. Hold on.")
		Else
			Debug.Notification("Still packing. Hold on.")
		EndIf
		Return True
	EndIf
	Job = 0
	Asking = True
	AskedAt = now
	int b = 0
	If Known > 0 && AskAgain
		b = AskAgain.Show()
	Else
		b = Ask.Show()
		If b == 2
			b = 3
		EndIf
	EndIf
	Asking = False
	If b <= 0
		; just as if nobody had asked: it opens, and what goes in is put away. Also if the box could not come up, which is less than nought: it is his basket
		Return False
	ElseIf !Quiet() || H.Main.Occupied() || H.PlayerRef.IsInCombat()
		; something has begun while he was reading
		Return True
	EndIf
	If b == 1
		Remember()
	ElseIf b == 2
		Fetch()
	EndIf
	Return True
EndFunction

bool Function Quiet()
	Return Helps && H.Night.Phase == 0 && !H.Sw.Shut && H.Main.InBarrow()
EndFunction

Function Begin(int aiJob)
	Since = Utility.GetCurrentRealTime()
	Job = aiJob
	RegisterForSingleUpdate(0.25)
EndFunction

Event OnUpdate()
	If Job == 0
		Return
	ElseIf !Quiet()
		; the bell, or he has gone. What has moved has moved
		Leave()
		Return
	EndIf
	Since = Utility.GetCurrentRealTime()
	If !Utility.IsInMenuMode()
		If Job == 1
			Look()
		ElseIf Job == 2
			Bring()
		ElseIf Job == 3
			Tell()
		EndIf
	EndIf
	If Job > 0
		RegisterForSingleUpdate(0.25)
	EndIf
EndEvent

; ---------------------------------------------------------------- what he carries

; Arrows and bolts, potions, poisons, food, soul gems, scrolls and lockpicks. Everything not named here stays out of it.
bool Function Listed(Form akWhat)
	Return akWhat as Ammo || akWhat as Potion || akWhat as SoulGem || akWhat as Scroll || akWhat == Lockpick
EndFunction

bool Function Fits(Form akWhat)
	If !Listed(akWhat) || akWhat == Conjured || H.Sorter.Ours.HasForm(akWhat)
		Return False
	EndIf
	int i = 0
	While i < Never.Length
		If Never[i] && akWhat.HasKeyword(Never[i])
			Return False
		EndIf
		i += 1
	EndWhile
	Return True
EndFunction

Function Remember()
	NewWhat = new Form[64]
	NewMany = new int[64]
	NewCalled = new string[64]
	NewN = 0
	TooMany = False
	Round = 0
	Fresh = False
	Seen = H.PlayerRef.GetNumItems()
	At = Seen
	Begin(1)
EndFunction

; From the last row to the first, so that nothing slips past when something above it goes.
Function Look()
	int did = 0
	While did < 40 && Job == 1 && At > 0
		At -= 1
		int row = At
		did += 1
		Form f = H.PlayerRef.GetNthForm(row)
		If f && NewWhat.Find(f) < 0 && Fits(f)
			Note(f, H.PlayerRef.GetItemCount(f), f.GetName())
		EndIf
	EndWhile
	If Job != 1 || At > 0
		Return
	EndIf
	int n = H.PlayerRef.GetNumItems()
	If (Fresh || n != Seen) && Round < 4
		; whatever comes or goes meanwhile moves the rows. So again, until a whole round has nothing new in it: what is noted already stays as it is
		Round += 1
		Fresh = False
		Seen = n
		At = n
		Return
	ElseIf Job != 1
		Return
	EndIf
	Job = 0
	If NewN == 0
		Debug.Notification("You carry nothing it could keep count of.")
		Return
	EndIf
	What = NewWhat
	Many = NewMany
	Called = NewCalled
	Known = NewN
	If TooMany
		Debug.Notification("Counted. It is a great deal, so it keeps to the 64 kinds you have most of.")
	ElseIf Known == 1
		Debug.Notification("Counted. One kind of thing. That is easily remembered.")
	Else
		Debug.Notification("Counted. " + Known + " kinds of things.")
	EndIf
EndFunction

; One kind onto the new list. When that is full, the one he has least of makes room.
Function Note(Form akWhat, int aiMany, string asName)
	If aiMany < 1 || NewWhat.Find(akWhat) >= 0
		Return
	EndIf
	int to = NewN
	If NewN < 64
		NewN += 1
	Else
		TooMany = True
		to = 0
		int i = 1
		While i < 64
			If NewMany[i] < NewMany[to]
				to = i
			EndIf
			i += 1
		EndWhile
		If NewMany[to] >= aiMany
			Return
		EndIf
	EndIf
	Fresh = True
	NewWhat[to] = akWhat
	NewMany[to] = aiMany
	NewCalled[to] = asName
EndFunction

; Is there still such a thing? What came with a mod that isn't there any more isn't None after a load: it is something with the number nought.
; And what he brewed himself (0xFF......) is forgotten by the game with the last bottle of it, and the next brew may get its number: then it has another name.
bool Function Gone(int i)
	Form f = What[i]
	If !f
		Return True
	EndIf
	int number = f.GetFormID()
	Return number == 0 || !Listed(f) || (number < 0 && number >= -16777216 && f.GetName() != Called[i])
EndFunction

; ---------------------------------------------------------------- filling his pack

Function Fetch()
	Short = new bool[64]
	Moved = 0
	Waited = 0
	InBasket = 0
	Hands = 0
	Stirred = False
	Again = 0
	At = 0
	Begin(2)
EndFunction

Function Bring()
	If At == 0 && (Waited < 12 || (H.Sorter.Busy && Waited < 40))
		int lies = H.Sorter.Basket.GetNumItems()
		If lies > 0
			; what he has just put in goes where it belongs first, or it would be missed. If nothing moves there for a while, it isn't waited for
			Waited += 1
			If lies != InBasket
				InBasket = lies
				Waited = 0
			EndIf
			H.Sorter.Watch()
			Return
		ElseIf H.Sorter.Busy
			; a room has just been lit, and its things are on their way down to it: what is in nobody's chest at this moment would be missed
			Waited += 1
			Return
		EndIf
	EndIf
	If H.Sorter.Busy
		Stirred = True
	EndIf
	int did = 0
	While did < 40 && Job == 2 && At < 64
		int i = At
		At += 1
		If Many[i] > 0
			did += 1
			Hands += 1
			If Gone(i)
				Short[i] = True
			Else
				int left = Many[i] - H.PlayerRef.GetItemCount(What[i])
				If left > 0
					Short[i] = True
					did += Fill(What[i], left)
				EndIf
			EndIf
			Hands -= 1
			If Utility.IsInMenuMode()
				; he has opened something. It waits until he has closed it
				Return
			EndIf
		EndIf
	EndWhile
	If Job == 2 && At >= 64
		Waited += 1
		bool stir = H.Sorter.Busy
		If (stir || Stirred) && Again < 3 && Waited < 40
			; a room has been lit meanwhile, and what the sorter had in its hands was in no chest. So once more, when it is done and nobody else is at this
			Stirred = True
			If !stir && Hands <= 0 && Job == 2
				Stirred = False
				Again += 1
				Waited = 0
				At = 0
			EndIf
		ElseIf Hands <= 0 || Waited > 24
			; and a breath, so that the last of it has arrived before anybody counts
			Job = 3
		EndIf
	EndIf
EndFunction

; So many of one thing, out of the chest where it belongs, and then out of any other. How many were asked.
int Function Fill(Form akWhat, int aiLeft)
	TM_Sort s = H.Sorter
	int asked = 0
	int first = s.Goes(akWhat)
	int i = -1
	While i < s.Chests.Length && aiLeft > 0 && Job > 1
		int c = i
		If i < 0
			c = first
		EndIf
		If c >= 0 && (i < 0 || i != first) && Open(c)
			asked += 1
			int n = s.Chests[c].GetItemCount(akWhat)
			If n > aiLeft
				n = aiLeft
			EndIf
			If n > 0
				s.Chests[c].RemoveItem(akWhat, n, True, H.PlayerRef)
				aiLeft -= n
				Moved += n
			EndIf
		EndIf
		i += 1
	EndWhile
	Return asked
EndFunction

; Does this chest stand in a room he has opened?
bool Function Open(int aiChest)
	TM_Sort s = H.Sorter
	Return s.Chests[aiChest] && (s.ChestRoom[aiChest] < 0 || H.Room[s.ChestRoom[aiChest]] == 2)
EndFunction

; Counted again, in his own pack: what is said is what is so.
Function Tell()
	bool[] lost = new bool[64]
	int n = 0
	int most = 0
	int next = 0
	string first = ""
	string second = ""
	int i = 0
	While i < 64
		If Short[i] && Many[i] > 0
			int left = Many[i]
			string name = Called[i]
			lost[i] = Gone(i)
			If !lost[i]
				left -= H.PlayerRef.GetItemCount(What[i])
				name = What[i].GetName()
			EndIf
			If left > 0
				n += 1
				If name != "" && left > most
					If name != first
						second = first
						next = most
					EndIf
					first = name
					most = left
				ElseIf name != "" && name != first && left > next
					second = name
					next = left
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
	If Job != 3
		Return
	EndIf
	Job = 0
	; what no longer exists is said once, and then it is let go
	i = 0
	While i < 64
		If lost[i]
			What[i] = None
			Many[i] = 0
			Called[i] = ""
			Known -= 1
		EndIf
		i += 1
	EndWhile
	If Moved > 0
		H.Sorter.SndLid.Play(H.Sorter.Basket)
	EndIf
	If n > 0
		Debug.Notification("Still short of " + Names(first, second, n) + ".")
	ElseIf Moved > 0
		Debug.Notification("Packed. You have all you like to carry.")
	Else
		Debug.Notification("You have all of it already.")
	EndIf
EndFunction

; Two by name, and how many more. One if the names are long: a line in the headset has only so much room.
string Function Names(string asFirst, string asSecond, int aiMany)
	string s = asFirst
	If asSecond != ""
		If aiMany > 2
			s = asFirst + ", " + asSecond + " and " + (aiMany - 2) + " more"
		Else
			s = asFirst + " and " + asSecond
		EndIf
		If StringUtil.GetLength(s) <= 62
			Return s
		EndIf
	EndIf
	s = asFirst
	If asFirst != "" && aiMany > 1
		s = asFirst + " and " + (aiMany - 1) + " more"
	EndIf
	If asFirst != "" && StringUtil.GetLength(s) <= 62
		Return s
	ElseIf aiMany == 1
		Return "one thing"
	EndIf
	Return "" + aiMany + " things"
EndFunction

; ---------------------------------------------------------------- coming, going, and being told to stop

Function Enter()
	Asking = False
	If Job > 0
		; a load in the middle. The clock should still be running; if it isn't, it runs again. And his pack is gone through once more, to be sure
		Seen = -1
		Round = 0
		Since = Utility.GetCurrentRealTime()
		RegisterForSingleUpdate(0.25)
	EndIf
EndFunction

Function Leave()
	int was = Job
	Job = 0
	If Helps && H.Night.Phase == 0 && !H.Main.InBarrow()
		If was == 1
			Debug.Notification("You were gone before it had finished counting.")
		ElseIf was == 2
			Debug.Notification("You were gone before it had finished packing.")
		EndIf
	EndIf
EndFunction

Function Bell()
	Job = 0
EndFunction

; Off: the basket opens at once, as it always did. What he said he carries is kept for when he wants it again.
Function Flip()
	Helps = !Helps
	Job = 0
	If Helps
		Debug.Notification("On. The basket asks first, and it can fill your pack.")
	Else
		Debug.Notification("Off. The basket only takes things in again.")
	EndIf
EndFunction
