Scriptname TM_Market extends TM_Annex
{What he wants to be rid of goes to market, and comes back as gold a day later.
This is the only thing in the house that gives away what is his, so it takes three steps of his own: he asks for it at the chest for everything else,
he puts each thing into the sack himself, in the game's own window, and he says yes to the number and the price. The chest itself is never searched:
what the basket sorts in there, or what waits in there for a room, can't go. Until the next dawn he can have all of it back, and whatever nobody has
said yes to goes into that chest.}

ObjectReference Property Sack Auto
{Never seen. What he picks out for the market lies in it, and nothing else ever does.}
int[] Property Goes Auto
{Who can be sent, as in TM_Household.Staff: the two who are living, grown and paid.}
string[] Property Names Auto
Message Property Menu Auto
{0 open the chest, 1 put things out for the market, 2 leave it}
Message Property Packed Auto
{Something is waiting to go: 0 open the chest, 1 look through it again, 2 he has changed his mind, 3 leave it}
Message[] Property Ask Auto
{How many things and how much gold. 0 put it all in the chest, 1 send it. Which one: 1 for plain prices, and 2 for more than the market can pay for.}
Keyword[] Property Rare Auto
{What the game itself marks as a thing no trader takes, or one of a kind.}
int Property Purse = 750 AutoReadOnly
{Gold, for one dawn. A third of what a thing is worth, and nobody learns to haggle from it.}

; How far it has come. 0 the sack is empty, 1 something is in it that nobody has said yes to: it belongs in the chest, 2 he has said yes, and it goes at the
; next dawn, 3 that dawn has come: gold first, and only then the things are gone
int Far = 0
; what he has said yes to, and how much of it. Only this is ever sold
Form[] What
int[] Many
int Kinds = 0
int Count = 0
int Due = 0
int Who = -1
; the day he said yes on. A day begins at five in the morning: the house's own dawn may come in the afternoon, when he has only been out for a moment
int SaidOn = 0
; he is choosing, or about to be asked
bool Choosing = False
; goes up whenever somebody else takes over. Whoever began under another number stops
int Turn = 0
bool Open_ = False
int Late = 0
Form[] Marked
float Pressed = -100.0
float Since = 0.0
; somebody is carrying things out of the sack: one at a time, or the same thing would be counted twice
bool Busy = False
float BusySince = 0.0

; ---------------------------------------------------------------- when

bool Function Quiet()
	If !H.Main.InBarrow() || H.Night.Phase != 0 || H.Sw.Shut || H.Main.Walk.Moving
		Return False
	EndIf
	Return !H.Main.Occupied() && !H.PlayerRef.IsInCombat()
EndFunction

; Who can go: she lives here, he has met her, and she has not been asked for anything else today. If both can, they take turns. -1: nobody.
int Function Someone()
	TM_Household staff = H.Servants()
	If !staff || !staff.Here
		Return -1
	EndIf
	int i = 0
	While i < Goes.Length
		int k = (i + H.Dawns) % Goes.Length
		If staff.Here[Goes[k]] && staff.Fresh != Goes[k] && staff.Agreed != Goes[k]
			Return k
		EndIf
		i += 1
	EndWhile
	Return -1
EndFunction

; ---------------------------------------------------------------- what the house calls

; Coming in, a raid that is over, a game that was loaded: nobody is choosing anything now. Unless this comes late, and he has begun in the meantime.
Function Enter()
	If Begun()
		Return
	EndIf
	Stop()
	Strange()
	Dawn()
	Settle(Helps)
EndFunction

; Something in the sack, and nobody knows of it: it goes into the chest, and never to market.
Function Strange()
	If Far == 0 && !Choosing && Sack.GetNumItems() > 0
		Far = 1
	EndIf
EndFunction

; The things stay where they are. Two chests are only sure to hear of each other while he is in the place, so nothing is moved from afar.
Function Leave()
	Stop()
EndFunction

; Nothing is said and nothing moves until the night is over. The sack can't be found by anybody.
Function Bell()
	Stop()
EndFunction

; She goes, if there is something to take. The rest is done as soon as he is home and it is quiet: Settle.
Function Dawn()
	If Far == 2 && Today() > SaidOn
		Far = 3
	EndIf
EndFunction

int Function Today()
	Return Math.Floor(Utility.GetCurrentGameTime() - 0.2083)
EndFunction

Function Tick(float afDt)
	Dawn()
	If Far == 1 || Far == 3
		Settle(Helps)
	ElseIf Far == 0
		If Sack.GetNumItems() > 0
			If Late == 0
				; not from him: some other mod puts things into every box there is
				Far = 1
			ElseIf !Open_
				; the window was slower than we were. He has filled the sack all the same, and hasn't been asked yet
				Late = 0
				Far = 1
				Begin()
				RegisterForSingleUpdate(0.5)
			EndIf
		ElseIf Late > 0
			Late -= 1
			If Late == 0
				UnregisterForMenu("ContainerMenu")
			EndIf
		EndIf
	EndIf
EndFunction

Function Flip()
	Helps = !Helps
	If Helps
		If Someone() >= 0
			Debug.Notification("The chest for everything else asks first now. Somebody can go to market.")
		Else
			Debug.Notification("Somebody could go to market, once there is somebody to send.")
		EndIf
		Return
	EndIf
	Stop()
	bool had = Far == 1 || Far == 2 || Due > 0
	If Far == 2 || Due > 0
		Due = 0
		Far = 1
	EndIf
	If had
		Debug.Notification("Nobody goes to market now. What was put out for it belongs in the chest again.")
	Else
		Debug.Notification("Nobody goes to market now. That chest is only a chest.")
	EndIf
	Settle(False)
EndFunction

; ---------------------------------------------------------------- moving things. Whatever is in the sack is his until it is paid for

Function Begin()
	Choosing = True
	Turn += 1
	Since = Utility.GetCurrentRealTime()
EndFunction

; Has he begun just now, and is it still going on?
bool Function Begun()
	float now = Utility.GetCurrentRealTime()
	Return Choosing && now >= Since && now - Since < 30.0
EndFunction

Function Stop()
	Choosing = False
	Open_ = False
	Turn += 1
	Late = 0
	UnregisterForMenu("ContainerMenu")
EndFunction

; Is it my turn to carry? The clock begins again with every game that is loaded, so nobody can hold this for good.
bool Function Mine()
	float now = Utility.GetCurrentRealTime()
	If Busy && now >= BusySince && now - BusySince < 20.0
		Return False
	EndIf
	Busy = True
	BusySince = now
	Return True
EndFunction

; What is still to be done, if this is the time for it.
Function Settle(bool abSay)
	If Choosing || (Far != 1 && Far != 3) || !Quiet() || !Mine()
		Return
	EndIf
	; asked again, because somebody else may have done it while we waited
	If Far == 3 && !Choosing
		Pay()
	ElseIf Far == 1 && !Choosing && ToChest() && abSay
		Debug.Notification("What you had put out for the market is in the chest for everything else.")
	EndIf
	Busy = False
EndFunction

; He has changed his mind, or never made it up. True: all of it is in the chest now. If not, Tick goes on trying.
bool Function GiveBack()
	If !Quiet() || !Mine()
		Return False
	EndIf
	bool went = Far == 1 && ToChest()
	Busy = False
	If went
		H.Sorter.SndLid.Play(H.Sorter.Chests[9])
	EndIf
	Return went
EndFunction

; All of it in one go, by the one way the game has that takes each thing as it is: sharpened, enchanted, named, half used up, or somebody else's.
; Nothing is ever made anew. What wouldn't go stays his, and is tried again. True: something went, and the sack is empty.
bool Function ToChest()
	If Sack.GetNumItems() == 0
		Far = 0
		Return False
	EndIf
	ObjectReference chest = H.Sorter.Chests[9]
	Sack.RemoveAllItems(chest, True, True)
	int i = Sack.GetNumItems()
	While i > 0
		i -= 1
		Form f = Sack.GetNthForm(i)
		If f
			Sack.RemoveItem(f, Sack.GetItemCount(f), True, chest)
		EndIf
	EndWhile
	If Sack.GetNumItems() > 0
		Return False
	EndIf
	Far = 0
	Return True
EndFunction

; The gold is in the chest before anything is gone. Each number is crossed out before it is used, so that doing this twice does it once.
; Without a price there is no sale.
Function Pay()
	int gold = Due
	Due = 0
	If gold < 1
		Far = 1
		ToChest()
		Return
	EndIf
	H.Sorter.Chests[9].AddItem(H.Main.Gold, gold, True)
	int i = 0
	While i < Kinds
		int n = Many[i]
		Many[i] = 0
		If n > 0 && What[i]
			Sack.RemoveItem(What[i], n, True)
		EndIf
		i += 1
	EndWhile
	; whatever else is in there was never sold
	Far = 1
	ToChest()
	Debug.Notification(Names[Who] + " is back from market. " + gold + " gold, in the chest for everything else.")
EndFunction

; ---------------------------------------------------------------- the chest

bool Function Opened(int aiChest)
	If aiChest != 9
		Return False
	EndIf
	float now = Utility.GetCurrentRealTime()
	If now >= Pressed && now - Pressed < 1.5
		; the same press twice
		Return True
	ElseIf Begun()
		; a full pack takes a while, and he hears that it is being seen to
		If now - Since > 1.0 || Pressed > 0.0
			Debug.Notification("Hold on. One thing after the other.")
		EndIf
		Return True
	EndIf
	Pressed = now
	If Choosing
		; it never came. What is in the sack goes into the chest, and he begins again
		Stop()
	EndIf
	; he begins with an empty sack, or with what he has already said yes to
	Strange()
	Dawn()
	Settle(Helps)
	bool mine = Helps && (Far == 2 || (Far == 0 && Someone() >= 0))
	If mine
		If Far == 2
			Waiting()
		Else
			Offer()
		EndIf
	EndIf
	Pressed = -100.0
	Return mine
EndFunction

Function Offer()
	int b = Menu.Show()
	If b == 0
		H.Sorter.Chests[9].Activate(H.PlayerRef, True)
	ElseIf b == 1 && Helps && Quiet() && Far == 0
		Choose()
	EndIf
EndFunction

Function Waiting()
	int b = Packed.Show(Count, Due)
	If b == 0
		H.Sorter.Chests[9].Activate(H.PlayerRef, True)
	ElseIf (b == 1 || b == 2) && Far != 2
		Debug.Notification("Too late. She has already gone.")
	ElseIf b == 1 && Quiet()
		Choose()
	ElseIf b == 2
		Due = 0
		Far = 1
		If GiveBack()
			Debug.Notification("All of it is back in the chest.")
		EndIf
	EndIf
EndFunction

; The game's own window. Out of his pack and into the sack, by his own hand, one thing after the other: nothing goes that he didn't put there himself.
; The game itself won't let go of what a quest still needs.
Function Choose()
	Begin()
	int mine = Turn
	H.Sorter.SndLid.Play(H.Sorter.Chests[9])
	bool known = Mark()
	If mine != Turn
		Return
	EndIf
	; that may have taken a while, with a full pack
	Since = Utility.GetCurrentRealTime()
	If !known || !Quiet() || H.PlayerRef.GetDistance(H.Sorter.Chests[9]) > 600.0
		; or he has walked off meanwhile: no window opens by itself in another room
		Choosing = False
		If !known
			Debug.Notification("You have marked more things than anybody can keep apart. It stays as it was.")
		EndIf
		Return
	EndIf
	If Far == 3
		; the dawn was quicker than his hand
		Choosing = False
		Debug.Notification("Too late. She has already gone.")
		Return
	EndIf
	; from here on nobody has said yes to anything
	Due = 0
	If Far == 2
		Far = 1
	EndIf
	Open_ = False
	RegisterForMenu("ContainerMenu")
	Sack.Activate(H.PlayerRef, True)
	RegisterForSingleUpdate(0.5)
EndFunction

; A mark is gone from a thing as soon as it has left his pack. So it is written down before: what is marked as a favorite, and what he has on.
bool Function Mark()
	Marked = new Form[128]
	int n = 0
	int all = H.PlayerRef.GetNumItems()
	int had = -1
	int round = 0
	If all > 40
		Debug.Notification("You turn out your pack. There is a good deal of it.")
	EndIf
	While all != had && round < 4
		; whatever comes or goes meanwhile moves the rows, and one may slip past. So again, until nothing does
		had = all
		round += 1
		int i = all
		While i > 0 && n < 128
			i -= 1
			Form f = H.PlayerRef.GetNthForm(i)
			If f && Marked.Find(f) < 0 && (Game.IsObjectFavorited(f) || ((f as Weapon || f as Armor) && H.PlayerRef.IsEquipped(f)))
				Marked[n] = f
				n += 1
			EndIf
		EndWhile
		all = H.PlayerRef.GetNumItems()
	EndWhile
	Return n < 128
EndFunction

; Only for those whose windows don't stop the clock. For everybody else the timer waits by itself until the window is shut.
Event OnMenuOpen(string asMenu)
	Open_ = Choosing || Late > 0
EndEvent

Event OnMenuClose(string asMenu)
	Open_ = False
	If Choosing
		Since = Utility.GetCurrentRealTime()
		RegisterForSingleUpdate(0.5)
	EndIf
EndEvent

Event OnUpdate()
	If !Choosing
		Return
	EndIf
	If Sack.GetNumItems() == 0
		If Open_
			RegisterForSingleUpdate(0.5)
		Else
			; nothing in it: he has thought better of it. Or the window isn't there yet, so for a while somebody still looks
			Choosing = False
			Turn += 1
			Far = 0
			Late = 5
		EndIf
	ElseIf Open_ || Utility.IsInMenuMode()
		RegisterForSingleUpdate(0.5)
	Else
		Look()
	EndIf
EndEvent

; ---------------------------------------------------------------- what goes, and for how much

; Why this one stays with him: 1 a key, gold, or this house's own, 2 marked or worn, 3 nobody would give a coin for it, 4 one of a kind. 0: it may go.
int Function Refused(Form akWhat, int aiWorth)
	; our own have the same first two figures as this quest
	If akWhat as Key || akWhat == H.Main.Gold || H.Sorter.Ours.HasForm(akWhat) || Math.LogicalAnd(akWhat.GetFormID(), -16777216) == Math.LogicalAnd(GetFormID(), -16777216)
		Return 1
	ElseIf Marked.Find(akWhat) >= 0
		Return 2
	ElseIf aiWorth < 1 || !akWhat.IsPlayable()
		Return 3
	EndIf
	int i = 0
	While i < Rare.Length
		If Rare[i] && akWhat.HasKeyword(Rare[i])
			Return 4
		EndIf
		i += 1
	EndWhile
	Return 0
EndFunction

; Has he another of this book, in his pack or in a chest of the house?
bool Function Another(Form akBook)
	If H.PlayerRef.GetItemCount(akBook) > 0
		Return True
	EndIf
	ObjectReference[] all = H.Sorter.Chests
	int i = all.Length
	While i > 0
		i -= 1
		If all[i] && all[i].GetItemCount(akBook) > 0
			Return True
		EndIf
	EndWhile
	Return False
EndFunction

; One is like the other. Of blades, armor and soul gems, one may be sharpened, named or full, and a script can't say which: of those all go, or none.
bool Function Alike(Form akWhat)
	Return !(akWhat as Weapon || akWhat as Armor || akWhat as SoulGem)
EndFunction

; He has closed the window. What can't go is back in his pack, what is too much for one day stays, and then he is asked.
Function Look()
	Begin()
	int mine = Turn
	Form[] of = new Form[128]
	int[] howMany = new int[128]
	int n = 0
	int things = 0
	int gold = 0
	int over = 0
	int why = 0
	int plain = 0
	int i = Sack.GetNumItems()
	While i > 0
		i -= 1
		Since = Utility.GetCurrentRealTime()
		Form f = Sack.GetNthForm(i)
		int has = 0
		If f
			has = Sack.GetItemCount(f)
		EndIf
		If mine != Turn || !Quiet()
			; the bell, or he has gone, and nobody has told us yet. It is all in the sack still, and Tick knows
			If mine == Turn
				Choosing = False
			EndIf
			Return
		EndIf
		If has > 0
			int v = f.GetGoldValue()
			int no = Refused(f, v)
			int back = has
			If no == 0
				back = 0
				If f as Book && !Another(f)
					no = 5
					back = 1
				EndIf
				If has > back && v < 3 && (has - back) * v < 3
					; a third of nothing much is nothing
					back = has
					If no == 0
						no = 3
					EndIf
				EndIf
			EndIf
			If back > 0
				Sack.RemoveItem(f, back, True, H.PlayerRef)
				has -= back
				If why == 0 || why == no
					why = no
				Else
					why = 6
				EndIf
			EndIf
			If has > 0
				int room = Purse - gold
				int k = has
				If n > 127
					k = 0
				ElseIf has > (3 * room + 2) / v
					; not all of it. Asked this way round, because a very large number times another is a negative one
					k = 0
					If Alike(f)
						k = 3 * room / v
					EndIf
				EndIf
				int fetches = k * v / 3
				If fetches < 1
					k = 0
				Else
					of[n] = f
					howMany[n] = k
					n += 1
					things += k
					gold += fetches
					If !Alike(f)
						plain = 1
					EndIf
				EndIf
				over += has - k
			EndIf
		EndIf
	EndWhile
	If mine != Turn
		Return
	EndIf
	UnregisterForMenu("ContainerMenu")
	If why > 0
		Debug.Notification(Because(why))
	EndIf
	If !Quiet()
		Choosing = False
		Return
	EndIf
	int b = 0
	If n > 0
		int which = plain
		If over > 0
			which += 2
		EndIf
		b = Ask[which].Show(things, gold, over)
	EndIf
	int goer = Someone()
	int today_ = Today()
	bool now_ = Quiet() && Helps
	If mine != Turn
		Return
	EndIf
	Choosing = False
	If b == 1 && now_ && goer >= 0
		What = of
		Many = howMany
		Kinds = n
		Count = things
		Due = gold
		Who = goer
		SaidOn = today_
		Far = 2
		If Mine()
			TakeOut()
			Busy = False
		EndIf
		Debug.Notification(Names[goer] + " takes it down before morning. Until then it is all still yours.")
	ElseIf now_
		Far = 1
		bool went = GiveBack()
		If went && n == 0
			Debug.Notification("That is more than the market can pay for in a day. It is in the chest.")
		ElseIf went && b == 1
			Debug.Notification("There is nobody to send just now. All of it is in the chest.")
		ElseIf went
			Debug.Notification("All of it is in the chest.")
		EndIf
	EndIf
EndFunction

string Function Because(int aiWhy)
	If aiWhy == 1
		Return "Keys, coins and what belongs to the house don't go. You have them back."
	ElseIf aiWhy == 2
		Return "What you had on or marked doesn't go. You have it back. Mark it again."
	ElseIf aiWhy == 3
		Return "Nobody at the market would give a coin for that. You have it back."
	ElseIf aiWhy == 4
		Return "There may be only one of those in the world. You have it back."
	ElseIf aiWhy == 5
		Return "The only copy of a book doesn't go. You have it back."
	EndIf
	Return "Some of that isn't for the market. You have it back."
EndFunction

; What he has said yes to stays in the sack, and everything above that goes into the chest.
Function TakeOut()
	int i = Sack.GetNumItems()
	While i > 0 && Far == 2
		i -= 1
		Form f = Sack.GetNthForm(i)
		If f
			int more = Sack.GetItemCount(f)
			int k = What.Find(f)
			If k >= 0
				more -= Many[k]
			EndIf
			If more > 0
				Sack.RemoveItem(f, more, True, H.Sorter.Chests[9])
			EndIf
		EndIf
	EndWhile
EndFunction

; Nothing here can be wrong: what lies in the sack without a yes is only waiting for Tick.
int Function Check()
	If Late == 0
		Strange()
	EndIf
	Return 0
EndFunction
