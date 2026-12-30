Scriptname TM_Servant extends ReferenceAlias
{One of those who work here. Where she is sent, what she does there, and what she says when somebody asks her something: ask my mistress.}

TM_Household Property HH Auto
Actor Property PlayerRef Auto
int Property Who Auto
Actor Property Body Auto
ObjectReference Property Goal Auto
{A marker of her own, moved to wherever she is wanted next.}
ObjectReference Property Bed Auto
{Where she stands when she gets up.}
ObjectReference Property Nap Auto
{What lies in the bed while she sleeps.}
ObjectReference Property Mouth Auto
{Nothing, for those who only show what they mean.}
bool Property Person Auto
{Made like a person: she can carry, sweep and curtsy.}
int Property Kind Auto
{What she is, and so how she goes about, and her one odd habit: 0 sewn, 1 living, 2 fire, 3 in thrall, 4 drowned. No two households are alike.}
ObjectReference[] Property Trail Auto
{What she leaves behind, for those who leave something: put down where she was, and gone again a little later.}
ObjectReference[] Property Stands Auto
{The tall candlesticks, for those who bow to them. They stand there once the hall is restored.}
Outfit Property Own Auto
{Her own clothes, out of the game itself. Whatever else is missing, she has these. Nothing, for those who wear none.}
TM_Wardrobe Property Closet Auto
{Clothes out of other people's mods, the same list as for the residents. There she counts from 6 up.}
bool Property Behind Auto
{Her mistress has a finer dress to put on. As long as she has it on, this one may have a borrowed dress too; otherwise her own, so that rank shows.}
Topic[] Property Lines Auto
string[] Property Texts Auto
{Five and no more: 0 the first time, 1 to 3 when she is asked something, 4 the day after a night he has won.}
Idle[] Property Does Auto
{By the kind of work: 0 nothing, 1 sweeping, 2 wiping, 3 a basket, 4 a tray, 5 cupping a candle, 6 a bucket, 7 looking about, 8 sitting down to eat, 9 stirring, 10 hands behind her back, 11 studying a seam.}
Idle Property Still Auto
{Puts down whatever she carries.}
Idle Property Bow Auto

bool Property Up = False Auto Hidden
bool Property Going = False Auto Hidden
{On her way to bed.}
float Property Changed = 0.0 Auto Hidden
{When she last got up or went to bed, in days of the game.}
bool Property There = False Auto Hidden
int Property Doing = 0 Auto Hidden
float Property Left = 0.0 Auto Hidden
{How long until she is wanted elsewhere.}
int Property Asked = -1 Auto Hidden
{What he asked her to wear: -1 nothing, so the best there is; 0 her own; 1 and up, the others in the order of the wardrobe.}
int Property Wearing = 0 Auto Hidden
{What she has on, counted the same way.}
Armor Outer
float Held = 0.0
float Shy = 0.0
int Step = 0
float Since = 0.0
float Again = 0.0
int Turn = 1
int Told = 0
bool Talking = False
float TalkingAt = 0.0

; Nothing can hurt her, anger her, rob her or carry her off.
Function Ready()
	Body.SetGhost(True)
	Body.BlockActivation(True)
	Body.IgnoreFriendlyHits(True)
	Body.SetActorValue("Aggression", 0)
	Clothe()
	If HH.Main.Hands.HasPlanck
		HH.Main.Hands.SpareOne(Body)
	EndIf
EndFunction

; ---------------------------------------------------------------- what she has on, by the same rules as her mistress

; Whatever has happened to her, she is dressed.
Function Decent()
	If Own && Up && Body.Is3DLoaded() && !Body.GetWornForm(4)
		Clothe()
	EndIf
EndFunction

; Somebody else's dress if it is really there and whole, her own wherever that leaves room. The new goes on before the old
; comes off, and everything is asked for twice, so that she is never seen without.
Function Clothe()
	If !Own || !Body
		Return
	EndIf
	Armor[] borrowed = new Armor[8]
	int pick = 0
	If Closet && Rank()
		pick = Closet.Choose(8 + Who, 0, Asked)
		If pick > 0
			borrowed = Closet.Pieces(8 + Who, pick, 0)
			If !borrowed[0]
				pick = 0
			EndIf
		EndIf
	EndIf
	Wearing = pick
	PutOn(borrowed)
	Sweep(borrowed)
	PutOn(borrowed)
	If Body.Is3DLoaded() && !Body.GetWornForm(4)
		; only asked when there is somebody to look at: before that the game may say no to anything
		Wearing = 0
		PutOn(new Armor[8])
	EndIf
EndFunction

; Never finer than her mistress.
bool Function Rank()
	If !Behind
		Return True
	EndIf
	TM_Wardrobe all = HH.H.Folk.Closet
	int m = HH.Mistress[Who]
	int k = all.Nth(m, HH.H.Folk.People[m].Wearing)
	; the plain things on a mistress's own list don't count as finer
	Return HH.H.Folk.People[m].Wearing > 0 && k >= 0 && all.Wish[k] == 1
EndFunction

bool Function Hers(Form akWhat)
	int i = Own.GetNumParts()
	While i > 0
		i -= 1
		If Own.GetNthPart(i) == akWhat
			Return True
		EndIf
	EndWhile
	Return False
EndFunction

Function PutOn(Armor[] akBorrowed)
	int covered = 0
	int i = 0
	Outer = akBorrowed[0]
	While i < 8 && akBorrowed[i]
		covered = Math.LogicalOr(covered, akBorrowed[i].GetSlotMask())
		One(akBorrowed[i], True)
		i += 1
	EndWhile
	i = 0
	int n = Own.GetNumParts()
	While i < n
		Armor a = Own.GetNthPart(i) as Armor
		If a
			If Math.LogicalAnd(covered, a.GetSlotMask()) == 0
				One(a, False)
			EndIf
			If !Outer
				Outer = a
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

Function One(Armor akWhat, bool abHold)
	If Body.GetItemCount(akWhat) == 0
		Body.AddItem(akWhat, 1, True)
	EndIf
	If !Body.IsEquipped(akWhat)
		Body.EquipItem(akWhat, abHold, True)
	EndIf
EndFunction

; Nothing in her pockets but her own things and what is borrowed just now. Other mods hand things out to everybody.
Function Sweep(Armor[] akBorrowed)
	int i = Body.GetNumItems()
	If i > 40
		i = 40
	EndIf
	While i > 0
		i -= 1
		Form f = Body.GetNthForm(i)
		If f && !Hers(f)
			Armor a = f as Armor
			If (a && akBorrowed.Find(a) < 0) || f as Weapon || f as Ammo
				If a && Body.IsEquipped(a)
					Body.UnequipItem(a, False, True)
				EndIf
				Body.RemoveItem(f, Body.GetItemCount(f), True)
			EndIf
		EndIf
	EndWhile
EndFunction

; The game likes to put people back into what it first gave them. Set right when he isn't looking.
Function Straighten()
	If Own && Up && Outer && !Whole() && !PlayerRef.HasLOS(Body)
		Clothe()
	EndIf
EndFunction

; Everything of her own is on, wherever a borrowed dress leaves room for it: boots, gloves and the piece that shows her rank.
bool Function Whole()
	If !Body.IsEquipped(Outer) || (Wearing > 0 && !Rank())
		Return False
	EndIf
	int i = Own.GetNumParts()
	While i > 0
		i -= 1
		Armor a = Own.GetNthPart(i) as Armor
		If a && !Body.IsEquipped(a) && !Covered(a)
			Return False
		EndIf
	EndWhile
	Return True
EndFunction

; Is anything else on her where this would go? A hooded robe goes on the head and the body, and a borrowed dress is only on one of them.
bool Function Covered(Armor akWhat)
	int all = akWhat.GetSlotMask()
	int bit = 1
	int n = 0
	While n < 30
		If Math.LogicalAnd(all, bit) != 0 && Body.GetWornForm(bit)
			Return True
		EndIf
		bit *= 2
		n += 1
	EndWhile
	Return False
EndFunction

; "Another outfit, please." False: there is nothing else.
bool Function NextOutfit()
	If !Own || !Closet || !Up || !Rank()
		Return False
	EndIf
	int k = Closet.After(8 + Who, 0, Wearing)
	If k == Wearing
		Return False
	EndIf
	Asked = k
	Clothe()
	Return True
EndFunction

Event OnLoad()
	If Up
		Clothe()
	EndIf
EndEvent

; ---------------------------------------------------------------- coming and going

; Out of bed, or simply there. Only ever where nobody can see it happen.
Function Rise(ObjectReference akWhere)
	If !Nap.IsDisabled()
		Nap.DisableNoWait()
	EndIf
	Up = True
	Changed = Utility.GetCurrentGameTime()
	Going = False
	Body.MoveTo(akWhere)
	Body.EnableNoWait()
	Ready()
	If HH.H.Sw.Shut || HH.H.Night.Phase != 0 || !Up
		; the bell has gone in the very same moment
		Up = True
		Sleep_(True)
	EndIf
EndFunction

Function Send(ObjectReference akWhere, int aiDo, float afLeft)
	If Person && Doing != 0
		If Doing != 3 && Doing != 4 && Doing != 6 && Doing != 8 && Body.GetSitState() == 0
			; these go round and round until somebody says that will do
			Body.PlayIdle(Does[0])
		EndIf
		Body.PlayIdle(Still)
	EndIf
	If Kind != 3
		Body.ClearLookAt()
	EndIf
	If Kind == 2 && There
		; an ember, where she has stood
		Print_()
		Shy = 24.0
	EndIf
	Held = 0.0
	Goal.MoveTo(akWhere)
	Doing = aiDo
	There = False
	Since = 0.0
	Again = 0.0
	Left = afLeft
	Turn = 3 - Turn
	Go()
	If Person && (aiDo == 3 || aiDo == 4)
		; these two are for the way there
		Body.PlayIdle(Does[aiDo])
	EndIf
EndFunction

; On her way, or on with it.
Function Go()
	If Doing == 8
		; the only place anybody here sits, and not at his table
		Body.SetActorValue("Variable01", 3)
	Else
		Body.SetActorValue("Variable01", Turn)
	EndIf
	Body.EvaluatePackage()
EndFunction

; Stands where she is, for so many seconds.
Function Hold(float afSeconds)
	Held = afSeconds
	Body.SetActorValue("Variable01", 0)
	Body.EvaluatePackage()
EndFunction

; Is she somewhere people can get past her? Between two rooms she isn't.
bool Function Room()
	Return HH.H.Folk.RoomOf(Body) >= 0
EndFunction

; Her one odd habit. Asked every two seconds while she is up.
Function Odd(float afDt)
	Shy -= afDt
	If Held > 0.0
		Held -= afDt
		If Held <= 0.0
			If Kind == 0
				Body.ClearLookAt()
			EndIf
			Go()
		EndIf
		Return
	EndIf
	If Kind == 0
		If !There && Shy <= 0.0 && PlayerRef.GetDistance(Body) < 1600.0 && PlayerRef.HasLOS(Body) && Room()
			; put down like a doll, until he has finished looking
			Body.SetLookAt(PlayerRef)
			Hold(5.0)
			Shy = 45.0
		EndIf
	ElseIf Kind == 1
		If !There && Shy <= 0.0 && HH.H.Castle.Stage >= 2 && Room()
			int i = Stands.Length
			While i > 0
				i -= 1
				If Body.GetDistance(Stands[i]) < 400.0
					; from where she walks, across the width of the carpet
					Hold(3.5)
					Body.PlayIdle(Bow)
					Shy = 16.0
					i = 0
				EndIf
			EndWhile
		EndIf
	ElseIf Kind == 2
		If Shy <= 0.0 && Shy > -30.0
			; what she left has gone cold
			Shy = -60.0
			Clear()
		EndIf
	ElseIf Kind == 3
		ObjectReference her = HH.MistressOf(Who)
		If her
			Body.SetLookAt(her)
		Else
			Body.ClearLookAt()
		EndIf
	ElseIf !There && Trail[(Step + Trail.Length - 1) % Trail.Length].GetDistance(Body) > 90.0
		Print_()
	EndIf
EndFunction

; One more of what she leaves behind. The oldest goes: there is always one of them free.
Function Print_()
	ObjectReference p = Trail[Step]
	Step = (Step + 1) % Trail.Length
	If !Trail[Step].IsDisabled()
		Trail[Step].DisableNoWait(True)
	EndIf
	If p.IsDisabled()
		p.MoveTo(Body, 0.0, 0.0, 1.0)
		p.EnableNoWait(True)
	EndIf
EndFunction

Function Clear()
	int i = Trail.Length
	While i > 0
		i -= 1
		If !Trail[i].IsDisabled()
			Trail[i].DisableNoWait(True)
		EndIf
	EndWhile
EndFunction

; Every few seconds while she is up.
Function Work(float afDt)
	Since += afDt
	If There || Since > 180.0
		; the way there is not the work
		Left -= afDt
	EndIf
	Decent()
	Straighten()
	If !There
		If Held > 0.0
			Since -= afDt
		EndIf
		If Body.GetDistance(Goal) < 90.0
			There = True
			Again = 0.0
		ElseIf Since > 50.0 && !Seen() && HH.H.Folk.Behind(Goal)
			Body.MoveTo(Goal)
		EndIf
		Return
	EndIf
	Again -= afDt
	If Again <= 0.0 && Person && Doing > 0 && Doing != 8 && Held <= 0.0 && Body.GetSitState() == 0
		Again = 24.0
		Body.PlayIdle(Does[Doing])
	EndIf
EndFunction

bool Function Seen()
	Return HH.H.Folk.Near(Body)
EndFunction

; To bed. abGone: she is not in the way of anything any more, but there is no bed to be seen in either.
Function Sleep_(bool abGone)
	If Up
		Changed = Utility.GetCurrentGameTime()
	EndIf
	Up = False
	Going = False
	There = False
	Doing = 0
	Held = 0.0
	Clear()
	If !Body.IsDisabled()
		Body.DisableNoWait()
	EndIf
	If abGone
		Nap.DisableNoWait()
	Else
		Nap.EnableNoWait()
	EndIf
EndFunction

Function Curtsy()
	If Person && Up && Body.GetSitState() == 0
		Body.PlayIdle(Bow)
		Again = 6.0
	EndIf
EndFunction

Function Say(int aiWhich)
	If Mouth
		Mouth.MoveTo(Body, 0.0, 0.0, 100.0)
		HH.Main.Voice.Utter(Lines[aiWhich], Texts[aiWhich], Mouth, Body)
		Return
	EndIf
	Debug.Notification(Texts[aiWhich])
EndFunction

; Asked something. She says who to ask.
Function Refer()
	If Kind != 3
		Body.SetLookAt(PlayerRef)
	EndIf
	If HH.Told(Who)
		Say(4)
	Else
		Say(1 + Told % 3)
		Told += 1
	EndIf
EndFunction

Event OnActivate(ObjectReference akActionRef)
	If akActionRef != PlayerRef || !Up || !HH.Quiet() || HH.Main.Occupied()
		Return
	ElseIf Mouth && HH.Main.Voice.Speaking(Mouth) > 0.0
		; she ends her sentence first
		Return
	EndIf
	float now = Utility.GetCurrentRealTime()
	If Talking && now >= TalkingAt && now - TalkingAt < 30.0
		Return
	EndIf
	Talking = True
	TalkingAt = now
	HH.Asked(Who)
	Talking = False
EndEvent
