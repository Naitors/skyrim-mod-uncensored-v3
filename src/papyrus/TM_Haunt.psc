Scriptname TM_Haunt extends TM_Annex
{The castle notices him. Candles light themselves some way ahead of him and go out when he has passed; something small lies somewhere else when he
comes back; a door stands ajar; a stone head has turned; somebody walks where nobody is. Slow, far off and rare.
Never within four meters of him, never where he is looking, never while somebody is talking to him, never on a night.}

Actor Property PlayerRef Auto
TM_Main Property Main Auto
GlobalVariable Property GameHour Auto
ObjectReference Property BedSpot Auto
ObjectReference[] Property Wakes Auto
{Flames on candles that are there anyway.}
float[] Property WakeX Auto
float[] Property WakeY Auto
float[] Property WakeZ Auto
int[] Property WakeFrom Auto
{The stage from which there is a candle to light.}
ObjectReference[] Property Heads Auto
{Three for each of the stone watchers: looking to the left, straight on, to the right.}
int[] Property HeadFrom Auto
{The stage from which that one is there.}
ObjectReference[] Property Moved Auto
{Three places for each of the small things.}
int[] Property MovedFrom Auto
{The stage from which that one is there.}
int Property Canvas = 99 Auto
{The last of the small things, from this one on, are paintings that change a little. They are held to stricter rules.}
ObjectReference[] Property Doors Auto
{Two for each: shut, and ajar.}
ObjectReference[] Property Mists Auto
{What lies on the floors, and one more layer of it.}
ObjectReference[] Property Far Auto
{Where things can be heard from: one in every part of the castle.}
Sound[] Property Heard Auto
{0 steps, 1 a door, 2 a bell, 3 steps overhead, 4 whispering, 5 somebody humming. The first three are for daylight too.}
ObjectReference[] Property HighLamps Auto
{Light from what hangs high in the hall. Out by day, when the sun does it better.}
ImageSpaceModifier Property LightMore Auto
{One step lighter, for the gentle setting. The other is a step darker, for the strong one.}
ImageSpaceModifier Property LightLess Auto
int[] Property NightAir Auto
{The color of the air close by and far off, by night and everywhere below; and by day, in the home.}
int[] Property DayAir Auto
Sound Property Words Auto
{The whispering again, as somebody on this PC has made it: with words in it, though not ones he could swear to.}
Sound Property SndDoor Auto
string[] Property DoorSay Auto

int Property Much = 1 Auto Hidden
{0 gentle, 1 normal, 2 strong.}
int WasIn = -1
float Property Wait = 90.0 Auto Hidden
int[] Property Facing Auto Hidden
int[] Property Lies Auto Hidden
float Property Retouched = -9.0 Auto Hidden
{The day on which a painting changed last.}
bool[] Property Ajar Auto Hidden
bool[] Property Burning Auto Hidden
bool[] Property Passed Auto Hidden
float Property Haze Auto Hidden
{How much daylight hangs in the air, 0 to 1. It never changes by more than a little at a time.}
int Property Stepped = 0 Auto Hidden
{Which of the two steps is on: -1 darker, 1 lighter.}
int Last = -1

Function Setup()
	If !Facing
		Facing = new int[16]
		Lies = new int[16]
		Ajar = new bool[8]
		Burning = new bool[32]
		Passed = new bool[32]
		int i = 0
		While i < 16
			Facing[i] = 1
			i += 1
		EndWhile
	EndIf
EndFunction

bool Function Dark()
	float hour = GameHour.GetValue()
	Return hour >= 18.5 || hour < 7.0
EndFunction

Function Enter()
	Air(True)
	Step(False)
	Dress()
EndFunction

; He has gone out. Whatever has a mind to move, moves now.
Function Leave()
	AllOut()
	Step(True)
	If H.Sw.Shut
		Return
	EndIf
	bool restored = Restore()
	If Much == 0
		Tame()
		Dress()
		Return
	EndIf
	int n = Much
	If restored
		n -= 1
	EndIf
	While n > 0
		Shift(Utility.RandomInt(0, Moved.Length / 3 - 1), True)
		n -= 1
	EndWhile
	If Heads.Length > 0 && Utility.RandomInt(1, 3) <= Much
		Turn(Utility.RandomInt(0, Heads.Length / 3 - 1), True)
	EndIf
	If Doors.Length > 0
		int d = Utility.RandomInt(0, Doors.Length / 2 - 1)
		; one homecoming in six, or in three
		Ajar[d] = Utility.RandomInt(1, 6) <= Much
	EndIf
	Dress()
EndFunction

; The bell. Nothing here is in anybody's way, but nobody should be led anywhere by a candle tonight.
Function Bell()
	AllOut()
	Step(True)
	Air(True)
	int i = 0
	While i < HighLamps.Length
		Only(HighLamps[i], False)
		i += 1
	EndWhile
EndFunction

; Gray-gold by day, where there are windows to let it in; and at night, and below, the old cold dark. abNow: nobody has seen it yet.
Function Air(bool abNow)
	If !Main.InBarrow()
		Return
	EndIf
	float want = 0.0
	If H.HallDay() && H.InWing() && !H.Sw.Shut
		want = 1.0
	EndIf
	If abNow
		Haze = want
	ElseIf Haze < want
		Haze += 0.05
		If Haze > want
			Haze = want
		EndIf
	ElseIf Haze > want
		Haze -= 0.05
		If Haze < want
			Haze = want
		EndIf
	Else
		Return
	EndIf
	int[] c = new int[6]
	int i = 0
	While i < 6
		c[i] = NightAir[i] + ((DayAir[i] - NightAir[i]) * Haze) as int
		i += 1
	EndWhile
	BedSpot.GetParentCell().SetFogColor(c[0], c[1], c[2], c[3], c[4], c[5])
EndFunction

; One step lighter or darker than it was made, in the home and on quiet days only. A load forgets it, so it is always said again.
Function Step(bool abOff)
	If Stepped != 0
		If abOff
			ImageSpaceModifier.RemoveCrossFade(0.5)
		Else
			ImageSpaceModifier.RemoveCrossFade(4.0)
		EndIf
	EndIf
	Stepped = 0
	If abOff || H.Sw.Shut || !Main.InBarrow()
		Return
	EndIf
	If Much == 0
		; slowly: nothing about the light ever jumps
		LightMore.ApplyCrossFade(4.0)
		Stepped = 1
	ElseIf Much == 2
		LightLess.ApplyCrossFade(4.0)
		Stepped = -1
	EndIf
EndFunction

Function AllOut()
	int i = 0
	While i < Wakes.Length
		If Burning[i]
			Burning[i] = False
			Wakes[i].DisableNoWait(True)
		EndIf
		Passed[i] = False
		i += 1
	EndWhile
EndFunction

Function Tick(float afDt)
	Air(False)
	If Main.Occupied() || H.Folk.AnyMoment() || Main.Voice.Speaking() > 0.0
		Return
	EndIf
	float quiet = Utility.GetCurrentRealTime() - Main.Voice.SaidAt
	If quiet >= 0.0 && quiet < 8.0
		; somebody has just said something, and he may still be reading it
		Return
	EndIf
	float x = PlayerRef.X
	float y = PlayerRef.Y
	int here_ = H.Folk.RoomOf(PlayerRef)
	If here_ >= 0
		WasIn = here_
	EndIf
	Wake(x, y, PlayerRef.Z)
	Wait -= afDt
	If Wait <= 0.0
		Wait = Pause()
		If !H.Folk.AtTable()
			Notice()
		EndIf
	EndIf
EndFunction

; How long until the next small thing. By day it leaves him alone for longer.
float Function Pause()
	float t = 420.0
	If Much == 0
		t = 900.0
	ElseIf Much == 2
		t = 170.0
	EndIf
	If !Dark()
		t *= 2.0
	EndIf
	Return Utility.RandomFloat(t * 0.7, t * 1.4)
EndFunction

; At most two flames at a time change their minds. A flame he is standing next to never does.
Function Wake(float afX, float afY, float afZ)
	bool on = Dark() || Much == 2
	int left = 2
	int i = 0
	While i < Wakes.Length && left > 0
		float dx = WakeX[i] - afX
		float dy = WakeY[i] - afY
		float d = Math.sqrt(dx * dx + dy * dy)
		If Math.abs(WakeZ[i] - afZ) > 300.0
			d += 1200.0
		EndIf
		If d < 330.0
			If Burning[i]
				Passed[i] = True
			EndIf
		ElseIf Burning[i]
			If (Passed[i] && d > 560.0) || d > 1050.0 || !on
				Burning[i] = False
				Wakes[i].DisableNoWait(True)
				left -= 1
			EndIf
		ElseIf d > 1050.0
			Passed[i] = False
		ElseIf on && !Passed[i] && d < 860.0 && H.Castle.Stage >= WakeFrom[i]
			Burning[i] = True
			Wakes[i].EnableNoWait(True)
			left -= 1
		EndIf
		i += 1
	EndWhile
EndFunction

; One thing, and then a long time nothing.
Function Notice()
	int roll = Utility.RandomInt(0, 9)
	If Much == 0 || roll < 6
		Hear()
	ElseIf !Something(roll < 8)
		; he sees too much from there. It can wait a little
		Wait = 20.0
	EndIf
EndFunction

; The first one it could be, beginning anywhere.
bool Function Something(bool abHead)
	int n = Moved.Length / 3
	If abHead
		n = Heads.Length / 3
	EndIf
	If n < 1
		Return True
	EndIf
	int i = Utility.RandomInt(0, n - 1)
	int k = 0
	While k < n
		If abHead && Turn(i, False) || !abHead && Shift(i, False)
			Return True
		EndIf
		i = (i + 1) % n
		k += 1
	EndWhile
	Return False
EndFunction

; From a part of the castle he isn't in. At least twenty meters off, and nothing at all while he is in his bed or near it.
Function Hear()
	If PlayerRef.GetDistance(H.GreatBed) < 700.0 || PlayerRef.GetDistance(BedSpot) < 420.0
		Return
	EndIf
	int mine = H.Folk.RoomOf(PlayerRef)
	If mine < 0
		; in a doorway: the one he has come from, or is looking into
		mine = WasIn
	EndIf
	int k = Utility.RandomInt(0, 2)
	If Dark() && Much > 0
		k = Utility.RandomInt(0, Heard.Length - 1)
	EndIf
	If k == Last
		k = (k + 1) % 3
	EndIf
	int n = Far.Length
	int i = Utility.RandomInt(0, n - 1)
	While n > 0
		float d = PlayerRef.GetDistance(Far[i])
		; steps overhead are overhead
		bool fits = k != 3 || Far[i].GetPositionZ() > PlayerRef.GetPositionZ() + 200.0
		If fits && d > 1450.0 && d < 3600.0 && (mine < 0 || H.Folk.RoomOf(Far[i]) != mine)
			If k == 4 && Main.Voice.On && TM_VoiceFiles.Whispers() > 0
				Words.Play(Far[i])
			Else
				Heard[k].Play(Far[i])
			EndIf
			Last = k
			Return
		EndIf
		i = (i + 1) % Far.Length
		n -= 1
	EndWhile
EndFunction

; Is it safe to touch this? Never near him. Further off only behind his back. What the game calls out of sight isn't asked:
; a stone head behind its own shoulders is, for the game.
bool Function Unseen(ObjectReference akRef)
	Return PlayerRef.GetDistance(akRef) > 600.0 && Math.abs(PlayerRef.GetHeadingAngle(akRef)) > 120.0
EndFunction

; The stone ones like to know where he is.
bool Function Turn(int i, bool abAway)
	ObjectReference mid = Heads[i * 3 + 1]
	If H.Castle.Stage < HeadFrom[i] || !(abAway || Unseen(Heads[i * 3 + Facing[i]]))
		Return False
	EndIf
	int to = 1
	float a = mid.GetHeadingAngle(PlayerRef)
	If a < -22.0
		to = 0
	ElseIf a > 22.0
		to = 2
	EndIf
	If abAway
		; he is somewhere else, and they can only guess
		to = (Facing[i] + Utility.RandomInt(1, 2)) % 3
	EndIf
	If to == Facing[i]
		Return False
	EndIf
	Facing[i] = to
	Heads_(i)
	Return True
EndFunction

Function Heads_(int i)
	int k = 0
	While k < 3
		Only(Heads[i * 3 + k], H.Castle.Stage >= HeadFrom[i] && Facing[i] == k)
		k += 1
	EndWhile
EndFunction

bool Function Shift(int i, bool abAway)
	int to = (Lies[i] + Utility.RandomInt(1, 2)) % 3
	If Same(Moved[i * 3 + to], Moved[i * 3 + Lies[i]])
		; some only have two places
		to = 3 - to - Lies[i]
	EndIf
	If H.Castle.Stage < 1 || H.Castle.Stage < MovedFrom[i] || !(abAway || (Unseen(Moved[i * 3 + Lies[i]]) && Unseen(Moved[i * 3 + to])))
		Return False
	EndIf
	If i >= Canvas
		If !MayPaint(abAway)
			Return False
		EndIf
		Retouched = Utility.GetCurrentGameTime()
	EndIf
	Lies[i] = to
	Moved_(i)
	Return True
EndFunction

; Never two paintings in three days, never on the gentle setting, and never while he sleeps or is near a bed of his.
bool Function MayPaint(bool abAway)
	If Much == 0 || Utility.GetCurrentGameTime() - Retouched < 3.0
		Return False
	EndIf
	Return abAway || (PlayerRef.GetSleepState() == 0 && PlayerRef.GetDistance(H.GreatBed) > 700.0 && PlayerRef.GetDistance(BedSpot) > 700.0)
EndFunction

; He has gone out. A painting that has been different for some days is as it was again: one of them, on any setting.
bool Function Restore()
	If Utility.GetCurrentGameTime() - Retouched < 3.0
		Return False
	EndIf
	int i = Canvas
	While i < Moved.Length / 3
		If Lies[i] == 1
			Lies[i] = 0
			Retouched = Utility.GetCurrentGameTime()
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

bool Function Same(ObjectReference akOne, ObjectReference akOther)
	Return akOne.GetDistance(akOther) < 5.0 && Math.abs(akOne.GetAngleZ() - akOther.GetAngleZ()) < 3.0
EndFunction

Function Moved_(int i)
	int k = 0
	While k < 3
		Only(Moved[i * 3 + k], H.Castle.Stage >= MovedFrom[i] && Lies[i] == k)
		k += 1
	EndWhile
EndFunction

Function Only(ObjectReference akRef, bool abOn)
	If abOn
		If akRef.IsDisabled()
			akRef.EnableNoWait()
		EndIf
	ElseIf !akRef.IsDisabled()
		akRef.DisableNoWait()
	EndIf
EndFunction

Function Dress()
	int i = 0
	While i < Heads.Length / 3
		Heads_(i)
		i += 1
	EndWhile
	i = 0
	While i < Moved.Length / 3
		Moved_(i)
		i += 1
	EndWhile
	i = 0
	While i < Doors.Length / 2
		Only(Doors[i * 2], !Ajar[i])
		Only(Doors[i * 2 + 1], Ajar[i])
		i += 1
	EndWhile
	i = 0
	While i < Mists.Length
		If Mists[i].IsDisabled() == (Much > i % 2)
			If Much > i % 2
				Mists[i].EnableNoWait(True)
			Else
				Mists[i].DisableNoWait(True)
			EndIf
		EndIf
		i += 1
	EndWhile
	bool lit = H.Castle.Stage >= 2 && !H.HallDay() && !H.Sw.Shut
	i = 0
	While i < HighLamps.Length
		Only(HighLamps[i], lit)
		i += 1
	EndWhile
EndFunction

; He pushes a door shut that he never opened, or tries one that is.
Function Press(int aiKind, int aiExtra, TM_HomePress akIt)
	SndDoor.Play(akIt)
	If Ajar[aiExtra]
		Ajar[aiExtra] = False
		Dress()
		Debug.Notification(DoorSay[1])
	Else
		Debug.Notification(DoorSay[0])
	EndIf
EndFunction

; Next to the switch for moving magic.
Function SetMuch(int aiMuch)
	Much = aiMuch
	Step(False)
	Wait = Pause()
	If Much == 0
		; heads and doors see to themselves when he has gone out. Not while he watches
		Debug.Notification("The house will be on its best behavior.")
		If !Main.InBarrow()
			Tame()
		EndIf
	ElseIf Much == 1
		Debug.Notification("The house will be itself.")
	Else
		Debug.Notification("The house is delighted.")
	EndIf
	Dress()
EndFunction

; Gentle: every head to the front, every door shut.
Function Tame()
	int i = 0
	While i < Doors.Length / 2
		Ajar[i] = False
		i += 1
	EndWhile
	i = 0
	While i < Heads.Length / 3
		Facing[i] = 1
		i += 1
	EndWhile
EndFunction

int BadWas = 0
int Function Check()
	Dress()
	int bad = 0
	int i = 0
	While i < Heads.Length / 3
		If H.Castle.Stage >= HeadFrom[i] && Heads[i * 3 + Facing[i]].IsDisabled()
			bad += 1
		EndIf
		i += 1
	EndWhile
	; things take a moment to appear. It is only wrong if it was wrong last time as well
	int was = BadWas
	BadWas = bad
	If was == 0
		Return 0
	EndIf
	Return bad
EndFunction
