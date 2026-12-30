Scriptname TM_Castle extends Quest
{How far the castle has healed. Four stages for what everybody shares, one more step for each room, four for the way below.
Nothing changes while he can see it: only when he is out of the house or asleep, one step at a time. Then he gets a moment to see it.}

TM_Home Property H Auto
TM_Main Property Main Auto
Actor Property PlayerRef Auto

string[] Property Sets Auto
{The switches that belong to the stages, and for each the stages it is on in: 1 Ruin, 2 Sheltered, 4 Restored, 8 Enchanted, added up.
16 more for what moves by magic, and 32 for the same thing standing still.}
int[] Property SetBits Auto
int Property FirstLamp Auto
{From here on in that list: what burns. These wait for the moment he sees it.}
string[] Property Below Auto
{The same for the way below, which heals with the raids he wins.}
int[] Property BelowBits Auto
int Property FirstFire Auto
{From here on in that list: what burns down there. It waits for him as well.}
string[] Property NewsBelow Auto
string[] Property News Auto
{One line for each stage, for when he first sees it.}
ObjectReference[] Property Ware Auto
{Plates, cups and what goes with them. Each is there once. One that is taken is gone for good.}
ObjectReference Property HallSpot Auto
ObjectReference Property DeepSpot Auto
{Just inside the way below, where he is when he first sees what has changed there.}
Sound Property SndMended Auto
int Property SeenHall Auto
int[] Property WonderMoves Auto
{The rooms whose surprise has something in it that moves. That part has a twin that stands still.}
string[] Property WonderSay Auto
{One line for each, for the first time.}
ObjectReference[] Property Stars Auto
ObjectReference[] Property Halls Auto
ObjectReference[] Property Dolls Auto
Sound Property SndWonder Auto
ObjectReference[] Property Hoard Auto
{The heaps in the treasury, from a dish of coins to a small mountain.}
int[] Property HoardFrom Auto
{How much gold each of them stands for.}
ObjectReference Property TreasureChest Auto
Message Property PullMenu Auto
{0 to 2 where to, 3 more down here, 4 higher up, 5 stay.}
Message[] Property PullMore Auto
{Those two: three places in each, 3 stay.}
int[] Property PullTo Auto
{Which bell pull each button means: the first three, then three and three.}
ObjectReference[] Property PullSpots Auto
Sound Property SndPull Auto
MiscObject Property Gold Auto
string[] Property SkySay Auto
{What there is to see through the telescope. A new one each night.}

int Property Stage = 0 Auto Hidden
{0 Ruin, 1 Sheltered, 2 Restored, 3 Enchanted.}
int Property Depth = 0 Auto Hidden
{The same for the way below.}
int Property RaidsWon = 0 Auto Hidden
bool Property Still = False Auto Hidden
{He would rather nothing moved by itself.}
bool Property Unseen = False Auto Hidden
{Something has been mended that he hasn't seen yet.}
bool Property UnseenBelow = False Auto Hidden
bool Property Rested = False Auto Hidden
{Nothing has been touched since everything was last seen to.}
int WonBits = 0
int MetBits = 0
int Lamp = -1
int Counted = 0
float LastStep = 0.0
float LastDeep = 0.0

Function Setup()
	If Sets.Length != SetBits.Length || Below.Length != BelowBits.Length
		Debug.Trace("[TALLOW] PROBLEM: the stages and their switches do not match", 1)
	EndIf
EndFunction

; What he has earned: two rooms open, four, then all six with everybody at home.
int Function Earned()
	int n = H.RoomsOpen()
	If n >= 6 && H.AllHome()
		Return 3
	ElseIf n >= 4
		Return 2
	ElseIf n >= 2
		Return 1
	EndIf
	Return 0
EndFunction

int Function EarnedBelow()
	If RaidsWon >= 9
		Return 3
	ElseIf RaidsWon >= 5
		Return 2
	ElseIf RaidsWon >= 2
		Return 1
	EndIf
	Return 0
EndFunction

; He is away or asleep. One step, never two: each is worth seeing.
Function Mend()
	If H.Sw.Shut || H.Night.Phase != 0 || Main.Occupied()
		Return
	EndIf
	If !Main.InBarrow()
		If Rested && Stage >= Earned() && Depth >= EarnedBelow()
			Return
		EndIf
		Rested = True
	EndIf
	If Lamp >= 0
		; he left in the middle of it
		LightAll()
	EndIf
	; several things say that he has gone: only the first of them counts
	float now = Utility.GetCurrentGameTime()
	If Stage < Earned() && now - LastStep > 0.05
		LastStep = now
		Stage += 1
		Unseen = True
		Put(False)
		H.Haunt.Dress()
	EndIf
	If Depth < EarnedBelow() && now - LastDeep > 0.05
		LastDeep = now
		Depth += 1
		UnseenBelow = True
		PutBelow(False)
	EndIf
	int i = 0
	While i < 6
		If H.Room[i] == 2 && H.Folk.Home(i) && H.Folk.Done(i) >= 3
			H.Both("fine" + i, True)
		EndIf
		ShowWonder(i)
		i += 1
	EndWhile
	Tidy()
	CountGold()
EndFunction

; What he carries, and what lies in the chest up there. Never while he stands near it.
Function CountGold()
	If Hoard.Length == 0 || PlayerRef.GetDistance(Hoard[0]) < 900.0
		Return
	EndIf
	int have = PlayerRef.GetItemCount(Gold) + TreasureChest.GetItemCount(Gold)
	int i = 0
	While i < Hoard.Length
		bool on = have >= HoardFrom[i]
		If on == Hoard[i].IsDisabled()
			Show(Hoard[i], on)
		EndIf
		i += 1
	EndWhile
EndFunction

; From one end of the house to the other. It is a long way to walk with sore feet.
Function Pull(int aiFrom, ObjectReference akIt)
	If Main.Walk.Moving || PlayerRef.IsInCombat()
		Return
	EndIf
	SndPull.Play(akIt)
	int to = AskWhere()
	If to < 0 || to == aiFrom || H.Night.Phase != 0 || H.Sw.Shut || PlayerRef.IsInCombat()
		Return
	EndIf
	If to == 1 && H.Room[1] != 2
		Debug.Notification("The wire goes to a room that is still bricked up.")
		Return
	EndIf
	Main.Walk.Go(PullSpots[to], 5)
EndFunction

; Three places at once, and two more menus behind those: a long row of buttons is hard to read in a headset.
int Function AskWhere()
	int b = PullMenu.Show()
	If b == 3 || b == 4
		int c = PullMore[b - 3].Show()
		If c < 0 || c > 2
			Return -1
		EndIf
		Return PullTo[(b - 2) * 3 + c]
	ElseIf b == 5
		H.Settings()
		Return -1
	ElseIf b < 0 || b > 2
		Return -1
	EndIf
	Return PullTo[b]
EndFunction

; Through the telescope.
Function LookUp()
	Debug.Notification(SkySay[(Utility.GetCurrentGameTime() as int) % SkySay.Length])
EndFunction

; Every switch as this stage wants it. What burns stays dark until he is there to see it, unless he already has.
; First everything that comes, then everything that goes: nobody ever looks at a wall that is on its way.
Function Put(bool abLit)
	Turn(abLit, True)
	Turn(abLit, False)
EndFunction

Function Turn(bool abLit, bool abOn)
	int bit = Bit(Stage)
	int i = 0
	While i < Sets.Length
		If abOn == (Wanted(i, bit) && (abLit || i < FirstLamp))
			H.Sw.Set(Sets[i], abOn)
		EndIf
		i += 1
	EndWhile
EndFunction

bool Function Wanted(int i, int aiBit)
	If Math.LogicalAnd(SetBits[i], aiBit) == 0
		Return False
	ElseIf SetBits[i] >= 32
		Return Still
	ElseIf SetBits[i] >= 16
		Return !Still
	EndIf
	Return True
EndFunction

; His own switch, in the same power as the other small mercies.
Function Calm()
	Still = !Still
	Put(True)
	ShowWonders()
	If Still
		Debug.Notification("Everything that moved by itself stands still.")
	Else
		Debug.Notification("What moves by itself may move again.")
	EndIf
EndFunction

Function PutBelow(bool abLit)
	int bit = Bit(Depth)
	int i = 0
	While i < Below.Length
		H.Sw.Set(Below[i], Math.LogicalAnd(BelowBits[i], bit) != 0 && (abLit || i < FirstFire))
		i += 1
	EndWhile
EndFunction

int Function Bit(int aiStage)
	If aiStage == 0
		Return 1
	ElseIf aiStage == 1
		Return 2
	ElseIf aiStage == 2
		Return 4
	EndIf
	Return 8
EndFunction

; Called every second or two while he is in the house. True while the moment lasts.
bool Function Tick()
	If Lamp >= 0
		NextLamp()
		Return True
	EndIf
	Counted += 1
	If Counted >= 20
		Counted = 0
		CountGold()
	EndIf
	If UnseenBelow && !H.Sw.Shut && !Main.Occupied() && H.Night.Phase == 0 && InTheDeep()
		UnseenBelow = False
		PutBelow(True)
		SndMended.Play(DeepSpot)
		Debug.Notification(NewsBelow[Depth])
		Return False
	EndIf
	If !Unseen || H.Sw.Shut || Main.Occupied() || !InHall()
		Return False
	EndIf
	Unseen = False
	Lamp = FirstLamp
	SndMended.Play(HallSpot)
	Debug.Notification(News[Stage])
	Return True
EndFunction

; Light by light, high up and never near him.
Function NextLamp()
	int bit = Bit(Stage)
	While Lamp < Sets.Length
		int i = Lamp
		Lamp += 1
		If Wanted(i, bit)
			H.Sw.Set(Sets[i], True)
			Return
		EndIf
	EndWhile
	Lamp = -1
EndFunction

Function LightAll()
	Lamp = -1
	Put(True)
EndFunction

bool Function InHall()
	Return PlayerRef.GetDistance(HallSpot) < 1500.0 && H.Folk.Open(SeenHall)
EndFunction

; Past the first gate, on the side the dead live on.
bool Function InTheDeep()
	Return PlayerRef.GetPositionY() > 700.0 && PlayerRef.GetPositionX() > -440.0
EndFunction

; For the bug-report power and the self-check: everything as it should be, at once.
Function Fix()
	Unseen = False
	UnseenBelow = False
	LightAll()
	PutBelow(True)
	ShowWonders()
	CountGold()
EndFunction

; ---------------------------------------------------------------- one surprise in each room that is whole again
Function Wonder(int i, ObjectReference akIt)
	int bit = Math.LeftShift(1, i)
	WonBits = Math.LogicalXor(WonBits, bit)
	ShowWonder(i)
	SndWonder.Play(akIt)
	If Math.LogicalAnd(MetBits, bit) == 0
		MetBits += bit
		Debug.Notification(WonderSay[i])
	EndIf
EndFunction

Function ShowWonders()
	int i = 0
	While i < 6
		ShowWonder(i)
		i += 1
	EndWhile
EndFunction

; The cover, or what was under it. The moving part has a twin for when he would rather nothing moved.
Function ShowWonder(int i)
	If !H.Sw.IsOn("fine" + i)
		Return
	EndIf
	bool on = Math.LogicalAnd(WonBits, Math.LeftShift(1, i)) != 0
	H.Sw.Set("hid" + i, !on)
	H.Sw.Set("won" + i, on)
	If WonderMoves.Find(i) >= 0
		H.Sw.Set("mov" + i, on && !Still)
		H.Sw.Set("sti" + i, on && Still)
	EndIf
	int k = 0
	If i == 0
		While k < Halls.Length
			Show(Halls[k], on && k == Stage)
			k += 1
		EndWhile
		k = 0
		While k < 6
			Show(Dolls[k], on && H.Folk.Home(k))
			k += 1
		EndWhile
	ElseIf i == 1
		k = Stars.Length ; each of them is all the stars up to then: the new one first, then the old one goes
		While k > 0
			k -= 1
			Show(Stars[k], on && (k + 1 == RaidsWon || k + 1 == Stars.Length && RaidsWon > k))
		EndWhile
	EndIf
EndFunction

Function Show(ObjectReference akRef, bool abOn)
	If abOn
		akRef.EnableNoWait()
	Else
		akRef.DisableNoWait()
	EndIf
EndFunction

; Whatever has been knocked to the floor goes back to its place. What he took, or put somewhere on purpose, is his affair.
Function Tidy()
	int i = 0
	While i < Ware.Length
		ObjectReference it = Ware[i]
		If it && !it.IsDisabled() && it.GetParentCell() == HallSpot.GetParentCell() && it.GetPositionZ() < 24.0
			it.MoveToMyEditorLocation()
		EndIf
		i += 1
	EndWhile
EndFunction
