Scriptname TM_Extras extends Quest
{Everything that isn't needed. Each piece checks for itself whether it should be happening, so none of it can break the rest.}

TM_Main Property Main Auto
TM_Night Property Night Auto
TM_Sweeper Property Sweeper Auto
TM_Caller Property Caller Auto
Actor Property PlayerRef Auto

; the Brunns' game
ObjectReference[] Property DiceSets Auto
{Added one at a time: dice, more dice, a cup, winnings, more winnings.}
Sound Property DiceSound Auto
ObjectReference Property DiceSpot Auto

; ordinary nights
Book[] Property Notes Auto
{What gets left on the bench: 0 goat, 1 bard, 2 assessor, 3 lost man, 4 nobody, 5 to 8 regulars and their excuses.}
Sound Property GoatSound Auto

; the draught
Sound Property DraughtSigh Auto
ObjectReference Property SlabSpot Auto

; barrow gossip
Armor Property Slippers Auto
Keyword Property CryptKeyword Auto
ObjectReference Property GossipMark Auto
Activator Property GossipCandle Auto
Location Property Home Auto

int Property Regulars = 0 Auto Hidden
int Property NightsKept = 0 Auto Hidden
int Property OddSeen = 0 Auto Hidden
bool Playing = False
int Games = 0
bool Inside = False
bool Rolled = False
float GossipDay = 0.0
bool GossipSet = False
float DraughtT = 0.0
float RollT = 0.0

Function Enter()
	Inside = True
	Sweeper.Enter()
	If Main.Stage >= 50 && Night.Phase == 0
		StartGame()
	EndIf
	RegisterForSingleUpdate(2.0)
EndFunction

Function Leave()
	Inside = False
	Playing = False
	Sweeper.Leave()
EndFunction

Function Bell()
	Playing = False
	Sweeper.Hide()
	Caller.SeeOut()
EndFunction

Function Morning()
	Games += 1
	int i = 0
	While i < DiceSets.Length
		If i < Games
			DiceSets[i].EnableNoWait()
		EndIf
		i += 1
	EndWhile
	If Inside
		RegisterForSingleUpdate(6.0)
	EndIf
EndFunction

; Only while nobody can see them sit down to it.
Function StartGame()
	If Playing || !Main.CandleLit(4) || Night.Phase != 0 || Main.Stage < 50 || Main.Stage == 60
		Return
	EndIf
	If Night.Staff[2].Mode != 0 || Night.Staff[3].Mode != 0
		Return
	EndIf
	If PlayerRef.GetDistance(DiceSpot) < 1100.0
		Return
	EndIf
	Playing = True
	Night.Staff[2].Play()
	Night.Staff[3].Play()
EndFunction

Event OnUpdate()
	If !Inside
		If GossipSet
			LeaveGossip()
		EndIf
		Return
	EndIf
	If Night.Phase == 0
		TickGame()
		TickDraught()
	EndIf
	RegisterForSingleUpdate(1.0)
EndEvent

; Bone on stone, from two rooms away. It stops when you look.
Function TickGame()
	If !Playing
		RollT += 1.0
		If RollT > 20.0
			RollT = 0.0
			StartGame()
		EndIf
		Return
	EndIf
	If Night.Staff[2].Mode != 7 || Night.Staff[3].Mode != 7
		Playing = False
		If Night.Staff[2].Mode == 7
			Night.Staff[2].Bell()
		EndIf
		If Night.Staff[3].Mode == 7
			Night.Staff[3].Bell()
		EndIf
		Return
	EndIf
	bool watched = PlayerRef.GetDistance(DiceSpot) < 1000.0 && PlayerRef.HasLOS(Night.Staff[2].GetReference())
	If watched
		If !Rolled
			Rolled = True
			Night.Staff[2].StopPlaying()
			Night.Staff[3].StopPlaying()
		EndIf
	Else
		If Rolled
			Rolled = False
			Night.Staff[2].KeepPlaying()
			Night.Staff[3].KeepPlaying()
		EndIf
		RollT += 1.0
		If RollT > 5.0
			RollT = 0.0
			DiceSound.Play(DiceSpot)
		EndIf
	EndIf
EndFunction

; A door left open. His lordship feels it before anyone.
Function TickDraught()
	If Main.DoorOpen
		DraughtT += 1.0
		If DraughtT > 45.0
			DraughtT = 0.0
			DraughtSigh.Play(SlabSpot)
		EndIf
	Else
		DraughtT = 20.0
	EndIf
EndFunction

; ---------------------------------------------------------------- after the story: a night like any other

; Two plain ones, then an odd one, and round again.
int Function PickNight()
	NightsKept += 1
	TM_Home h = TM_Home.Get()
	If h
		int theirs = h.Nights.Take()
		If theirs >= 14
			Return theirs
		EndIf
	EndIf
	If NightsKept % 3 != 0
		If NightsKept % 6 == 4
			Return 8
		EndIf
		Return 5 + (NightsKept + Regulars) % 3
	EndIf
	int odd = 9 + OddSeen % 5
	OddSeen += 1
	Return odd
EndFunction

Function OrdinaryDone(int aiWave)
	If Night.Chosen
		; he has had their note, and a knock goes by the count of nights, which stands still
		Return
	EndIf
	If aiWave == 9
		Main.LeaveBook(Notes[0])
	ElseIf aiWave == 10
		Main.LeaveBook(Notes[1])
	ElseIf aiWave == 11
		Main.LeaveBook(Notes[2])
	ElseIf aiWave == 12
		Main.LeaveBook(Notes[3])
	ElseIf aiWave == 13
		Main.ShutDoor()
		Main.LeaveBook(Notes[4])
	ElseIf aiWave >= 5 && aiWave < 14 && Regulars > 0
		Main.LeaveBook(Notes[5 + NightsKept % 4])
	EndIf
	Caller.Consider()
EndFunction

; ---------------------------------------------------------------- the dice table

Function PressDice()
	If Playing
		Debug.Notification("It's Brunn's turn. They're waiting for you to look somewhere else.")
	Else
		Debug.Notification("Bone dice, worn round. Someone is owed a great deal.")
	EndIf
EndFunction

; ---------------------------------------------------------------- barrow gossip

; Slippers on, somebody else's barrow. Where you came in, a while after you came in, there is a light.
Function OnPlace(Location akNew)
	If Inside || !akNew || akNew == Home || Main.Stage < 100
		Return
	EndIf
	If !akNew.HasKeyword(CryptKeyword) || !PlayerRef.IsEquipped(Slippers) || !PlayerRef.IsInInterior()
		Return
	EndIf
	float today = Utility.GetCurrentGameTime()
	If today - GossipDay < 1.0 || Utility.RandomInt(0, 2) != 0
		Return
	EndIf
	GossipDay = today
	GossipMark.MoveTo(PlayerRef)
	GossipSet = True
	RegisterForSingleUpdate(150.0)
EndFunction

Function LeaveGossip()
	GossipSet = False
	If GossipMark.GetParentCell() == PlayerRef.GetParentCell() && PlayerRef.GetDistance(GossipMark) > 1200.0 && !PlayerRef.HasLOS(GossipMark) && !PlayerRef.IsInCombat()
		GossipMark.PlaceAtMe(GossipCandle)
	EndIf
EndFunction
