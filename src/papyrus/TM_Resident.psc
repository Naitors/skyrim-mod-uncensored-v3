Scriptname TM_Resident extends ReferenceAlias
{One of the six. Where she is, what she says, what she has been asked, and how far the two of them have got.
Eight aliases use this, each with her own data. 0 Eira, 1 Azhkarra, 2 Maud, 3 Gudrun, 4 Quintilla, 5 Linn, 6 Isveig, 7 Steinvor.}

TM_Home Property H Auto
TM_Main Property Main Auto
Actor Property PlayerRef Auto
int Property Who Auto
Actor[] Property Faces Auto
{The same woman six times, and one of them is ever in use. The first three each have a borrowed face and always work. The last three
are spare: a small plugin that is made on his own PC may give them faces of their own (tools/faces.py), and says how many in Made.}
FormList Property Made Auto
{Empty here. The plugin with the faces fills it.}
Spell Property LayerTwo Auto
{What is worn below the neck.}
Spell Property LayerThree Auto
{The risky part of her look, or nothing much.}
Spell Property Crown Auto
{The seven flames, for the one who wears them. Nothing for anybody else.}
Spell Property Glows Auto
{What lights up only while the contract has her at work. Never while the two of them have something between them.}
Spell Property WithOwn Auto
{What is worn with the dress that is her own, and with no other.}
Spell[] Property Daily Auto
{Something small that is never the same two days running.}
int[] Property OfDress Auto
{Lines about the dress that is her own. She doesn't say them in somebody else's.}
Spell[] Property Thaw Auto
{For the one who changes with the castle: what is on her head from the second stage on, from the third, from the fourth.}
Spell[] Property ThawSkin Auto
{The same for the frost on the rest of her.}
Spell Property Earned Auto
{Something that is only there after the fourth moment.}
ObjectReference[] Property Spots Auto
{0 where she is first seen, 1 work, 2 stand, 3 rest, 4 a visit to the hall}
int[] Property SeenFrom Auto
{The parts of the place each of those can be seen from, and last of all her chair}
ObjectReference[] Property Corners Auto
{Places of her own in the great hall. The first is a seat, and only there once the hall has been mended that far.}
int Property CornerFrom Auto
ObjectReference[] Property MomentSpots Auto
ObjectReference Property Lead Auto
{A marker of her own that is moved to wherever she is taking him.}
ObjectReference Property Mouth Auto
Message[] Property Greets Auto
{0 first, 1 usual, 2 her paper settled, 3 partner, 4 one more: for some of them, somewhere else in the house}
Message Property Tonight Auto
Message[] Property Opens Auto
{Three to a moment, for those that begin in more than one way.}
Message[] Property Turns Auto
{Two to a moment. The buttons are his two answers.}
Message[] Property Afters Auto
int Property AfterBits Auto
{Which moments have a last box.}
string[] Property Hints Auto
int[] Property Verbs Auto
{0 hold still, 1 her hand, 2 the thing itself, 3 stay near}
Topic[] Property Lines Auto
string[] Property Texts Auto
int[] Property At Auto
{Where each kind of line begins: 0 talk, 1 the others, 2 the morning after, 3 a gift, 4 a touch, 5 a hand held, 6 has noticed,
7 what he is known for, 8 her paper and other occasions, 9 more of those, 10 upstairs in the morning, 11 a toast, 12 come with me,
13 his first answers, 14 his second, 15 his third, 16 drowsy, 17 the end}
int[] Property About Auto
{Who each line about the others is about. 6 and 7 are staff, 8 is the man with the broom, 9 the lady, 10 her guard, 11 those who work here.}
Idle Property Stance Auto
Idle Property Habit Auto
Idle Property Stir Auto
{At the pot.}
int Property Fame Auto
{Which of his three quiet reputations she values. -1 none.}
GlobalVariable Property SitG Auto
GlobalVariable Property StayG Auto
Outfit Property Own Auto
{Her own clothes. Every list of what she might wear ends here.}
TM_Wardrobe Property Closet Auto
TM_Skin Property Skin Auto

bool Property Here = False Auto Hidden
bool Property Met = False Auto Hidden
bool Property Settled = False Auto Hidden
{Her paper is signed.}
int Property SignedOn = 0 Auto Hidden
int Property Days = 0 Auto Hidden
{Dawns since she came.}
int Property Done = 0 Auto Hidden
{Moments behind them.}
int Property MomentDawn = -1 Auto Hidden
int Property Face = 0 Auto Hidden
bool Property Plain = False Auto Hidden
int Property Asked = -1 Auto Hidden
{What he asked her to wear: -1 nothing, so the best there is; 0 her own; 1 and up, the others in the order of the wardrobe.}
int Property Wearing = 0 Auto Hidden
{What she has on, counted the same way.}
bool Property Hailed = False Auto Hidden
{Whether she has said the first thing she has to say, from across the room.}
; where she is meant to be: 0 nowhere, 1 work, 2 stand, 3 at rest, 4 visiting, 5 her chair in the hall, 6 leading him somewhere
int Property Place = 0 Auto Hidden
; 0 nothing, 1 on the way there, 2 the first box has been read and she is waiting for his hand
int Property Moment = 0 Auto Hidden
int Property Corner = -1 Auto Hidden
{Which corner of the hall she is using.}
bool Property GiftReady = False Auto Hidden
bool Property Noticed = False Auto Hidden
bool Property Famed = False Auto Hidden
bool Property Dark = False Auto Hidden
{Her candles are out: his fingers did it.}
bool Property Hidden_ = False Auto Hidden
{At rest where nobody can see her.}

Actor Me
int[] Queued
int QueuedN = 0
int NextTalk = 0
int NextOther = 0
int NextGift = 0
int NextTouch = 0
int Tells = 0
float TouchedAt = 0.0
float Since = 0.0
bool Talking = False
float TalkingAt = 0.0
bool Woken = False
Armor Outer
int Glanced = -1
bool Again = False
bool Picked = False
; he has chosen a face for her himself

Function Setup()
	If !Queued
		Queued = new int[12]
	EndIf
	Me = GetActorReference()
EndFunction

Function Wake()
	Setup()
	Talking = False
	If Moment != 0
		; a box or a held hand doesn't survive a load. She'll ask again.
		Moment = 0
		If Place == 6
			Place = 0
		EndIf
	EndIf
	If Here && Me
		Ready()
	EndIf
	If Face >= 3 && Face - 3 >= MadeN()
		; the plugin with that face in it is gone. One of the borrowed ones, and at once
		Picked = False
		Turn(0)
	EndIf
EndFunction

; How many faces of her own have been made for her on his PC.
int Function MadeN()
	int n = 0
	If Made
		n = Made.GetSize()
	EndIf
	If n > Faces.Length - 3
		n = Faces.Length - 3
	EndIf
	Return n
EndFunction

; The one she has as long as nobody has asked for another.
int Function First()
	If MadeN() > 0
		Return 3
	EndIf
	Return 0
EndFunction

; The faces came after she did, or have been taken away: put right where nobody sees it, and never against his own choice.
Function BestFace()
	If Face >= 3 && Face - 3 >= MadeN()
		Picked = False
		Turn(0)
	ElseIf !Picked && Face == 0 && MadeN() > 0 && (Hidden_ && !Watching() || !H.Folk.Near(Me))
		Turn(3)
	EndIf
EndFunction

Function Check()
	Setup()
	If Here && !Me
		Main.Health.Trouble("nobody in the house at " + Who)
		ForceRefTo(Faces[Face])
		Me = Faces[Face]
	EndIf
EndFunction

; Whoever she is just now, also before she has come.
Actor Function Body()
	Setup()
	If !Me
		If Face == 0
			Face = First()
		EndIf
		ForceRefTo(Faces[Face])
		Me = Faces[Face]
	EndIf
	Return Me
EndFunction

; Where he finds her. abLooks: also if she is a stone just now, herself or carved. None: nowhere.
ObjectReference Function Figure(bool abLooks = False)
	If About()
		Return Me
	ElseIf abLooks && Who == 7
		Return H.Folk.Guard.Stone()
	EndIf
	Return None
EndFunction

; On watch: she is there for everybody to see, and held still.
bool Function Watching()
	Return Who == 7 && H.Folk.Guard.Held >= 0
EndFunction

; Nothing can hurt her, anger her, rob her or carry her off.
Function Ready()
	If Who == 7
		H.Folk.Guard.Loosen(Me)
	EndIf
	Me.SetGhost(True)
	Me.BlockActivation(True)
	Me.IgnoreFriendlyHits(True)
	Me.SetActorValue("Aggression", 0)
	Clothe()
	Dress()
	If Main.Hands.HasPlanck
		Main.Hands.SpareOne(Me)
	EndIf
EndFunction

Function Dress()
	If Crown
		If Dark
			Me.RemoveSpell(Crown)
		ElseIf !Me.HasSpell(Crown)
			Me.AddSpell(Crown, False)
		EndIf
	EndIf
	If Plain
		If LayerTwo
			Me.RemoveSpell(LayerTwo)
		EndIf
		If LayerThree
			Me.RemoveSpell(LayerThree)
		EndIf
	Else
		If LayerTwo && !Me.HasSpell(LayerTwo)
			Me.AddSpell(LayerTwo, False)
		EndIf
		If LayerThree && !Me.HasSpell(LayerThree)
			Me.AddSpell(LayerThree, False)
		EndIf
	EndIf
	Light()
	int day = 0
	While day < Daily.Length
		Wear(Daily[day], day == H.Dawns % Daily.Length && !Plain)
		day += 1
	EndWhile
	If Thaw.Length > 0
		int now_ = H.Castle.Stage - 1
		If now_ < 0
			now_ = 0
		EndIf
		int i = 0
		While i < ThawSkin.Length
			Wear(ThawSkin[i], i == now_ && !Plain)
			i += 1
		EndWhile
		If now_ == 2 && H.Castle.Still
			; the last of them again, without the slow light in it
			now_ = 3
		EndIf
		i = 0
		While i < Thaw.Length
			Wear(Thaw[i], i == now_)
			i += 1
		EndWhile
	EndIf
	If Earned
		Wear(Earned, Done >= 4)
	EndIf
	If Skin
		Skin.Put(Me, Who, Plain)
	EndIf
EndFunction

; The writing at her throat. It is lit while she does what it tells her to, and goes dark the moment she does as she likes: in every
; moment between the two of them, and for good once the paper is signed.
Function Light()
	If Glows && Me
		Wear(Glows, Place == 1 && Moment == 0 && !Settled && !Hidden_ && !Plain)
	EndIf
	If WithOwn && Me
		; what a dress of somebody else's brings with it
		Wear(WithOwn, Wearing == 0 && !Plain)
	EndIf
EndFunction

Function Wear(Spell akWhat, bool abOn)
	If abOn && !Me.HasSpell(akWhat)
		Me.AddSpell(akWhat, False)
	ElseIf !abOn && Me.HasSpell(akWhat)
		Me.RemoveSpell(akWhat)
	EndIf
EndFunction

; ---------------------------------------------------------------- what she has on

; Somebody else's dress if it is really there and whole, her own wherever that leaves room. The new goes on before the old
; comes off, and everything is asked for twice, so that she is never seen without.
Function Clothe()
	If !Own || !Me
		Return
	EndIf
	Armor[] borrowed = new Armor[8]
	int pick = 0
	If Closet
		pick = Closet.Choose(Who, Face, Asked)
		If pick > 0
			borrowed = Closet.Pieces(Who, pick, Face)
			If !borrowed[0]
				pick = 0
			EndIf
		EndIf
	EndIf
	Wearing = pick
	PutOn(borrowed)
	Sweep(borrowed)
	PutOn(borrowed)
	If Me.Is3DLoaded() && !Me.GetWornForm(4)
		; whatever went wrong with somebody else's dress, her own goes on. (Of somebody who isn't loaded the game can't say what she wears.)
		Wearing = 0
		PutOn(new Armor[8])
	EndIf
	Light()
EndFunction

; Hers, whatever any list says. Nothing in this script ever takes these off her for good.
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
	Outer = None
	While i < 8 && akBorrowed[i]
		covered = Math.LogicalOr(covered, akBorrowed[i].GetSlotMask())
		One(akBorrowed[i], True)
		i += 1
	EndWhile
	Outer = akBorrowed[0]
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
	If Me.GetItemCount(akWhat) == 0
		Me.AddItem(akWhat, 1, True)
	EndIf
	If !Me.IsEquipped(akWhat)
		Me.EquipItem(akWhat, abHold, True)
	EndIf
EndFunction

; Nothing in her pockets but her own things and what is borrowed just now. Other mods hand things out to everybody.
Function Sweep(Armor[] akBorrowed)
	int i = Me.GetNumItems()
	If i > 40
		i = 40
	EndIf
	While i > 0
		i -= 1
		Form f = Me.GetNthForm(i)
		If f && !Hers(f) && !Main.Kit.HasForm(f)
			Armor a = f as Armor
			If (a && akBorrowed.Find(a) < 0) || f as Weapon || f as Ammo
				If a && Me.IsEquipped(a)
					Me.UnequipItem(a, False, True)
				EndIf
				Me.RemoveItem(f, Me.GetItemCount(f), True)
			EndIf
		EndIf
	EndWhile
EndFunction

; The game likes to put people back into what it first gave them. Set right when he isn't looking.
Function Straighten()
	If Here && Me && !Hidden_ && Outer && !Me.IsEquipped(Outer) && !PlayerRef.HasLOS(Me)
		Clothe()
	EndIf
EndFunction

; Asked every two seconds. If something has taken the dress off her altogether, that doesn't wait until he looks away.
; A statue is asked too: she may stand there before she has ever come, and nobody else looks after her then.
Function Decent()
	If Me && (Here && !Hidden_ || Watching()) && Me.Is3DLoaded() && !Me.GetWornForm(4)
		Clothe()
		If Watching()
			H.Folk.Guard.Redraw()
		EndIf
	EndIf
EndFunction

Event OnLoad()
	If Me && (Here && !Hidden_ || Watching())
		Clothe()
		If Skin
			Skin.Put(Me, Who, Plain)
		EndIf
	EndIf
EndEvent

; "Another outfit, please." The next one that is there. False: there is nothing else.
bool Function NextOutfit()
	If !Closet || !Here || (Hidden_ && !Watching())
		Return False
	EndIf
	int k = Closet.After(Who, Face, Wearing)
	If k == Wearing
		Return False
	EndIf
	Asked = k
	Clothe()
	If Watching()
		H.Folk.Guard.Again()
	EndIf
	Return True
EndFunction

; ---------------------------------------------------------------- arriving, and being about

Function Arrive()
	Setup()
	Here = True
	Days = 0
	If Face == 0
		Face = First()
	EndIf
	If Who == 1 && H.NineStruck
		; the clause about her looks was struck before she came
		Face = 2
	EndIf
	ForceRefTo(Faces[Face])
	Me = Faces[Face]
	Me.MoveTo(Spots[0])
	Me.EnableNoWait()
	Place = 0
	Hailed = False
	Ready()
	; she stays where she is until he has seen her
	Me.SetActorValue("Variable01", Code(0))
	Me.EvaluatePackage()
EndFunction

; New here, and not seen yet.
bool Function Waiting()
	Return Here && !Hailed && Place == 0
EndFunction

; He has seen her, and she has said the first thing. A little later she goes back to what she was doing.
Function TickNew(float afDt)
	If Here && Hailed && Place == 0 && Moment == 0
		Since += afDt
		If Since > 9.0
			Be(H.Folk.Meant(Who), False)
		EndIf
	EndIf
EndFunction

; Here, and to be seen somewhere.
bool Function About()
	Return Here && Me && !Hidden_ && !Me.IsDisabled()
EndFunction

; She should be about, and there has been no way yet to come without being seen to.
bool Function Out()
	Return Here && Me && !Hidden_ && Moment == 0 && Me.IsDisabled()
EndFunction

; Could she simply be there? Not if he would see her go, and not if he would see her come.
bool Function Free(int aiPlace)
	If !Main.InBarrow()
		Return True
	EndIf
	Return !(About() && H.Folk.Near(Me)) && !Seen(aiPlace)
EndFunction

; Take her where she should be. abNow: nobody is watching, so she is simply there.
Function Be(int aiPlace, bool abNow)
	If !Here || !Me
		Return
	EndIf
	bool gone = Hides(aiPlace)
	If Who > 5 && !Rises(aiPlace, gone, abNow)
		; not just now. She is asked again in a little while
		Return
	EndIf
	If gone
		If !Hidden_
			If !abNow && !Watching() && !Me.IsDisabled() && (H.Folk.Near(Me) || Main.Voice.Speaking(Mouth) > 0.0)
				; nor in the middle of a sentence, however far off he is by then. (Of a statue that has been asked before she was put there.)
				Return
			EndIf
			Hidden_ = True
			If !Watching()
				Me.DisableNoWait()
			EndIf
		EndIf
		Place = aiPlace
		Return
	EndIf
	bool moved = Place != aiPlace
	If aiPlace == 4 && (moved || Corner != PickCorner())
		Corner = PickCorner()
		Spots[4].MoveTo(Corners[Corner])
		Again = !Again
		moved = True
	EndIf
	ObjectReference spot = Where(aiPlace)
	If Hidden_ || Me.IsDisabled()
		; she gets up where he can't see it, and walks the rest
		ObjectReference start = spot
		If !abNow && Seen(aiPlace)
			start = Spots[2]
			If Seen(2)
				start = Spots[1]
				If Seen(1)
					Return
				EndIf
			EndIf
		EndIf
		Hidden_ = False
		Me.MoveTo(start)
		Me.EnableNoWait()
		If Hidden_
			; somebody has sent her to rest in that very moment, and the later word counts
			Me.DisableNoWait()
			Return
		EndIf
		Ready()
		moved = True
	ElseIf abNow
		If moved || Me.GetDistance(spot) > 260.0
			Me.MoveTo(spot)
		EndIf
	EndIf
	If moved || abNow
		Place = aiPlace
		Me.SetActorValue("Variable01", Code(aiPlace))
		Me.EvaluatePackage()
		Since = 0.0
	EndIf
	Light()
EndFunction

; For the two who aren't quite people. One is only ever a statue where nobody saw her climb up, and neither has ever been met on the stairs:
; a place on another floor is simply where she is the next time he looks. False: not possible just now.
bool Function Rises(int aiPlace, bool abGone, bool abNow)
	bool watched = !Hidden_ && Me.Is3DLoaded() && H.Folk.Near(Me)
	If Who == 7 && abGone && !Hidden_
		Return !watched && Main.Voice.Speaking(Mouth) == 0.0 && H.Folk.Guard.Stand(True, False)
	ElseIf !abGone && Hidden_
		If !H.Folk.Dim && (aiPlace == 6 && !abNow || aiPlace < 6 && (!Watching() && !H.Folk.MayRise() || Seen(aiPlace)))
			Return False
		ElseIf Who == 6
			Return H.Folk.Lady.Gone(H.Folk.Dim)
		EndIf
		Return H.Folk.Guard.Stand(False, H.Folk.Dim)
	ElseIf !abGone && !abNow && Math.abs(Spot(aiPlace).GetPositionZ() - Me.GetPositionZ()) > 200.0
		If watched || Seen(aiPlace)
			Return False
		EndIf
		Me.MoveTo(Spot(aiPlace))
	EndIf
	Return True
EndFunction

; Those two keep hours of their own, and are asked again every few seconds until it can be done.
Function Keep(int aiPlace)
	If Here && Me && Moment == 0 && !Waiting() && H.Supper != 2 && !(Hailed && Place == 0) && !H.Folk.AtTable() && !H.Folk.Staying(Who) && Main.Voice.Speaking(Mouth) == 0.0
		If Place != aiPlace || Hides(aiPlace) != Hidden_ || (aiPlace == 4 && Corner != PickCorner())
			Be(aiPlace, False)
		EndIf
	EndIf
EndFunction

; What her packages are told. The same place can mean standing one day and sitting the next.
int Function Code(int aiPlace)
	If aiPlace == 6 && ((Who == 1 && Done == 1) || (Who == 4 && Done == 0) || (Who == 5 && Done < 3))
		Return 7
	ElseIf aiPlace == 3 && Who == 1 && Done >= 4
		; the good chair, once she has admitted it is one
		Return 8
	ElseIf aiPlace == 4 && Corner == 0
		Return 9
	ElseIf aiPlace == 4 && Corner == 5
		; on the edge of the pool, with her feet in
		Return 10
	ElseIf aiPlace == 4 && Again
		; the marker has moved since the last time: another number, so that she sets out again
		Return 14
	ElseIf aiPlace == 1 && (Who == 0 || Who == 4)
		; these two do their work sitting down
		Return 7
	ElseIf aiPlace == 0
		; and three are found sitting, the first time: at the long table, in the wrong chair, with her feet in the water
		If Who == 0
			Return 5
		ElseIf Who == 4 || Who == 5
			Return 7
		EndIf
	EndIf
	Return aiPlace
EndFunction

; Which corner of the hall it is now: another every two hours, and not the same one two days running.
int Function PickCorner()
	int k = H.Folk.Chore(Who)
	If k > 0
		Return k
	EndIf
	k = H.Clock() as int
	If Who > 5
		k = (H.Dawns + Who + k / 2) % 3
	Else
		; she only comes every third time (TM_Folk.Meant), so count those
		k = ((H.Dawns + Who * 2 + k / 2) / 3 + Who) % 3
	EndIf
	If k == 0 && (H.Castle.Stage < CornerFrom || (Who == 6 && Done < 2))
		; and one of them has not sat down in her chair yet
		k = 1 + (Who + H.Dawns) % 2
	EndIf
	Return k
EndFunction

; Some of them rest where they can't be seen: one under a stone lid, one under water, one in the fall; and one is a statue.
bool Function Hides(int aiPlace)
	Return aiPlace == 3 && (Who == 4 || Who == 5 || Who == 6 || Who == 7)
EndFunction

; Is that place in his view, or near enough to be?
bool Function Seen(int aiPlace)
	If aiPlace > 5
		Return True
	EndIf
	ObjectReference spot = Spot(aiPlace)
	If PlayerRef.GetDistance(spot) < 420.0
		Return True
	EndIf
	Return H.Folk.Open(SeenFrom[aiPlace]) && !H.Folk.Behind(spot)
EndFunction

; Where she would be if she were sent there now, which for her visits isn't where she stood the last time.
ObjectReference Function Spot(int aiPlace)
	If aiPlace == 4
		Return Corners[PickCorner()]
	EndIf
	Return Where(aiPlace)
EndFunction

ObjectReference Function Where(int aiPlace)
	If aiPlace == 5
		Return H.Folk.Seats[Who]
	ElseIf aiPlace == 6
		Return Lead
	ElseIf aiPlace < 1
		Return Spots[0]
	EndIf
	Return Spots[aiPlace]
EndFunction

Function Bell()
	If Here && Me
		Moment = 0
		Me.DisableNoWait()
		Hidden_ = False
	EndIf
EndFunction

; A small thing to do with her hands. Never while sitting: it would stand her up.
Function Fidget(bool abHabit)
	If Here && Me && !Hidden_ && Moment == 0 && Me.GetSitState() == 0 && Me.GetSleepState() == 0
		If Place == 4 && (Corner == 3 || Corner == 4) && Me.GetDistance(Spots[4]) < 120.0
			; she has something on the stove
			Me.PlayIdle(Stir)
		ElseIf abHabit
			Me.PlayIdle(Habit)
		Else
			Me.PlayIdle(Stance)
		EndIf
	EndIf
EndFunction

; The first words out of her, from across a room, once he is looking.
Function Hail()
	If Here && Me && !Hailed && !Hidden_ && Moment == 0
		float d = PlayerRef.GetDistance(Me)
		If d < 620.0 && d > 230.0 && PlayerRef.HasLOS(Me) && Main.Voice.Speaking() == 0.0
			Hailed = True
			Since = 0.0
			If Who == 7
				H.Folk.Guard.Greet()
			EndIf
			Say(8, 0)
		EndIf
	EndIf
EndFunction

Function Glance()
	; after the second moment she knows it is him before he has said anything
	If Here && Me && !Hidden_ && Done >= 2 && PlayerRef.GetDistance(Me) < 700.0
		Me.SetLookAt(PlayerRef)
	ElseIf Here && Me && !Hidden_
		Me.ClearLookAt()
	EndIf
EndFunction

; ---------------------------------------------------------------- saying things

; Both say how many seconds of real voice that is, or 0 if there is none.
float Function Say(int aiKind, int aiWhich)
	int k = At[aiKind] + aiWhich
	If k >= At[aiKind + 1] || k >= Lines.Length
		Return 0.0
	EndIf
	Return SayLine(Lines[k], Texts[k])
EndFunction

float Function SayLine(Topic akLine, string asText)
	If Hidden_ || !Here
		Mouth.MoveTo(Spots[3], 0.0, 0.0, 60.0)
	Else
		Mouth.MoveTo(Me, 0.0, 0.0, 100.0)
	EndIf
	Return Main.Voice.Utter(akLine, asText, Mouth, Me)
EndFunction

int Function Many(int aiKind)
	Return At[aiKind + 1] - At[aiKind]
EndFunction

; Something she means to mention the next time he stops to talk. 0 to 9: her own occasions, in the order of her data.
; 20: what happened last night. 21: the house has noticed.
Function Queue(int aiWhat)
	Setup()
	int i = 0
	While i < QueuedN
		If Queued[i] == aiWhat
			Return
		EndIf
		i += 1
	EndWhile
	If QueuedN < 12
		Queued[QueuedN] = aiWhat
		QueuedN += 1
	EndIf
EndFunction

; Whether there is anything of that kind. Only looks.
bool Function HasWord()
	Return QueuedN > 0 || Famed
EndFunction

Function Drowsy()
	Say(16, 0)
EndFunction

; All seven, out or lit again. She notices.
Function Snuff(bool abPut)
	Dark = abPut
	If abPut
		Main.Candles[0].PinchSound.Play(Me)
	Else
		Main.Candles[0].LightSound.Play(Me)
	EndIf
	Dress()
EndFunction

Function Clang()
	; the smith's own noise
	H.SndClang.Play(Me)
EndFunction

; ---------------------------------------------------------------- being spoken to

Event OnActivate(ObjectReference akActionRef)
	If Watching()
		; a statue
		If akActionRef == PlayerRef && !Main.Occupied() && H.Night.Phase == 0
			H.Folk.Guard.Press(1, 0, None)
		EndIf
		Return
	EndIf
	If akActionRef != PlayerRef || Main.Occupied() || !Here || H.Night.Phase != 0
		Return
	EndIf
	float now = Utility.GetCurrentRealTime()
	If Talking && now >= TalkingAt && now - TalkingAt < 30.0
		Return
	EndIf
	Talking = True
	TalkingAt = now
	Setup()
	If !Main.Voice.After(Self, 1) ; she ends her sentence first
		Answer()
		Talking = False
	EndIf
EndEvent

; She has ended, and somebody was waiting for it. Only with voices.
Function Voiced(int aiWhat, bool abLoaded)
	If Math.LogicalAnd(aiWhat, 2) != 0
		Afters[Done - 1].Show()
	EndIf
	If Math.LogicalAnd(aiWhat, 1) != 0
		; not if he has gone meanwhile. If she has, that isn't his fault
		bool near = PlayerRef.GetDistance(Me) < 500.0 || PlayerRef.GetDistance(Mouth) < 500.0
		If near && !abLoaded && Here && H.Night.Phase == 0 && !Main.Occupied()
			TalkingAt = Utility.GetCurrentRealTime()
			Answer()
		EndIf
		Talking = False
	EndIf
EndFunction

Function Answer()
	If !Hailed
		Hailed = True
		Since = 0.0
	EndIf
	If Moment == 1
		If Me.GetDistance(Lead) < 230.0 || PlayerRef.GetDistance(Lead) < 230.0 || Since > 90.0
			OpenMoment()
		Else
			Me.EvaluatePackage()
		EndIf
		Return
	ElseIf Moment == 2
		; the point-and-press twin of whatever his hands were asked to do
		TurnMoment()
		Return
	EndIf
	If Place == 3 && !Woken
		Woken = True
		Drowsy()
		Return
	EndIf
	If H.Supper == 2
		H.Folk.NextAtTable()
		Return
	EndIf
	Me.SetLookAt(PlayerRef)
	If !Met
		Met = True
		If Fame >= 0 && Main.Reputation() == Fame
			Famed = True
		EndIf
	EndIf
	SitG.SetValueInt(MomentReady() as int)
	StayG.SetValueInt((Done >= 4 && H.Room[1] == 2) as int)
	If Who == 7
		If H.Folk.Guard.Drilling > 0
			H.Folk.Guard.Stop_(1)
			Return
		EndIf
		If H.Folk.Guard.Remark < 0
			; she salutes for a report as well, and once is enough
			H.Folk.Guard.Greet()
		EndIf
		H.Folk.Guard.DrillG.SetValueInt(H.Folk.Guard.CanDrill() as int)
	EndIf
	int b = Greets[Greeting()].Show()
	If b == 0
		TalkALittle()
	ElseIf b == 1
		Other()
	ElseIf b == 2
		AskTonight()
	ElseIf b == 3
		BeginMoment()
	ElseIf b == 4
		H.Folk.StayTheNight(Self)
	ElseIf b == 5 && Who == 7
		H.Folk.Guard.Drill()
	EndIf
	Tells += 1
EndFunction

int Function Greeting()
	If Tells == 0
		Return 0
	ElseIf Done >= 4
		Return 3
	ElseIf Who == 4 && Place >= 4 && Tells % 2 == 0
		Return 4
	ElseIf Settled
		Return 2
	EndIf
	Return 1
EndFunction

Function TalkALittle()
	If (Who == 6 && H.Folk.Lady.Remark()) || (Who == 7 && H.Folk.Guard.Comment())
		Return
	EndIf
	If QueuedN > 0
		int what = Queued[0]
		int i = 1
		While i < QueuedN
			Queued[i - 1] = Queued[i]
			i += 1
		EndWhile
		QueuedN -= 1
		If what == 20
			Say(2, 0)
		ElseIf what == 21
			Say(6, 0)
		Else
			Say(8, what)
		EndIf
		Return
	EndIf
	If Famed
		Famed = False
		Say(7, 0)
		Return
	EndIf
	If GiftReady
		GiftReady = False
		Give()
		Return
	EndIf
	int tries = 0
	int k = NextTalk % Many(0)
	While tries < Many(0) && OthersDress(0, k)
		NextTalk += 1
		k = NextTalk % Many(0)
		tries += 1
	EndWhile
	Say(0, k)
	NextTalk += 1
EndFunction

; Whether this line is about a dress she isn't wearing.
bool Function OthersDress(int aiKind, int aiWhich)
	Return Wearing != 0 && OfDress && OfDress.Find(At[aiKind] + aiWhich) >= 0
EndFunction

; Only about people who are here to be talked about.
Function Other()
	int n = Many(1)
	int tries = 0
	While tries < n
		int k = NextOther % n
		NextOther += 1
		If H.Folk.Known(About[k]) && !OthersDress(1, k)
			Say(1, k)
			Return
		EndIf
		tries += 1
	EndWhile
EndFunction

Function AskTonight()
	If Who == 1
		H.Nights.BellAsked = True
	EndIf
	Tonight.Show()
	If Who == 0
		H.PressHelp(12, None)
	ElseIf Who == 2
		H.ChooseThumb()
	ElseIf Who == 3
		H.Mark()
	EndIf
EndFunction

Function Give()
	int k = H.Folk.Gift(Self, NextGift)
	If k >= 0
		Say(3, k)
		NextGift += 1
	Else
		Say(0, NextTalk % Many(0))
		NextTalk += 1
	EndIf
EndFunction

; ---------------------------------------------------------------- hands

; His hand has found hers, or her shoulder.
Function Touched(bool abHeld)
	float now = Utility.GetCurrentRealTime()
	If Main.Voice.Speaking(Mouth) > 0.0 || (now >= TouchedAt && now - TouchedAt < 25.0)
		Return
	EndIf
	TouchedAt = now
	If Who == 1 && Done == 0
		; a look, and nothing else
		Me.SetLookAt(PlayerRef)
		Return
	EndIf
	If abHeld && Done >= 2
		Say(5, 0)
	Else
		Say(4, NextTouch % Many(4))
		NextTouch += 1
	EndIf
	Main.Hands.Tick()
EndFunction

; ---------------------------------------------------------------- the refactored

bool Function MomentReady()
	Return True
EndFunction

Function BeginMoment()
EndFunction

Function OpenMoment()
	Moment = 2
	Since = 0.0
	Me.SetLookAt(PlayerRef)
	If Who == 6 && Done == 0
		H.Folk.Lady.Behind()
	EndIf
	Opens[Done * 3 + H.Folk.Variant(Who, Done)].Show()
	H.Fingers.Want(Self, Verbs[Done])
	Debug.Notification(Hints[Done])
EndFunction

; It has been done: by his hand, by his feet, or by pressing her or the thing itself.
Function TurnMoment()
EndFunction

; He has wandered off. It keeps.
Function LetGo()
	If Moment == 1 || Moment == 2
		Moment = 0
		H.Fingers.Want(None, 0)
		Be(1, False)
	EndIf
EndFunction

; Once every couple of seconds while something is going on between them.
Function TickMoment(float afDt)
	If !Here
		; through the ice: TM_Lady minds that one
		Return
	EndIf
	Since += afDt
	If Moment == 1
		If Me.GetDistance(Lead) > 200.0 && Since > 25.0
			If Since > 60.0 && PlayerRef.GetDistance(Lead) > 900.0 && !H.Folk.Near(Me) && !H.Folk.Near(Lead)
				Me.MoveTo(Lead)
			ElseIf (Since as int) % 10 < 2
				; something is in her way
				Me.EvaluatePackage()
			EndIf
		EndIf
		If PlayerRef.GetDistance(Lead) > 1500.0 && Since > 90.0
			LetGo()
		EndIf
	ElseIf Moment == 2 && PlayerRef.GetDistance(Me) > 1200.0 && Since > 20.0
		LetGo()
	EndIf
EndFunction

; ---------------------------------------------------------------- Dawn

Function Dawn()
	If !Here
		Return
	EndIf
	Days += 1
	Woken = False
	If Dark && Me
		Snuff(False)
	EndIf
	If Moment == 3
		Moment = 0
	EndIf
	GiftReady = Days % 2 == 1
	Setup()
	BestFace()
	Dress()
	If Days == 4 && (Who == 0 || Who > 4)
		; no paper to sign, only time
		Settled = True
	EndIf
EndFunction

; Which one that is, counted the way he meets them: those made on his PC first, then the borrowed ones.
string Function FaceCount()
	int m = MadeN()
	int k = Face - 2
	If Face < 3
		k = m + Face + 1
	EndIf
	Return "Face " + k + " of " + (m + 3) + "."
EndFunction

; Another borrowed face, or the same one with less on it.
Function NextFace()
	int k = Face + 1
	If k >= 3 + MadeN()
		k = 0
	EndIf
	Picked = True
	Turn(k)
EndFunction

Function Turn(int aiFace)
	If aiFace == Face || !Here
		Return
	EndIf
	bool stands_ = Watching()
	int at_ = -1
	If stands_
		at_ = H.Folk.Guard.Held
		H.Folk.Guard.Drop()
	EndIf
	Actor was = Me
	Actor now = Faces[aiFace]
	Face = aiFace
	now.MoveTo(was)
	was.DisableNoWait()
	ForceRefTo(now)
	Me = now
	If !Hidden_ && H.Night.Phase == 0
		; while the bell is out, everybody is away, whatever face she comes back with
		Me.EnableNoWait()
		Ready()
		Me.SetActorValue("Variable01", Code(Place))
		Me.EvaluatePackage()
	ElseIf stands_
		H.Folk.Guard.Stand(True, True, at_)
	EndIf
EndFunction
