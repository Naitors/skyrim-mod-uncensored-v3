Scriptname TM_Household extends TM_Annex
{Those who work for the residents. They come when their mistress has settled in, one at a time, and each of them is seen once before she starts.
Never more than five are up at once; the others sleep. On a night they are not there at all.}

TM_Main Property Main Auto
Actor Property PlayerRef Auto
TM_Servant[] Property Staff Auto
int[] Property Mistress Auto
{Whose she is: 0 to 5, as everywhere.}
int[] Property After Auto
{Who has to have been here for three days before she comes. -1: nobody.}
bool[] Property Caught Auto
{She comes with a night he has won.}
int[] Property FromHour Auto
int[] Property ToHour Auto
{Two shifts each, one after the other: who * 2 and who * 2 + 1. The end may be past midnight: 25 is one in the morning.}
ObjectReference[] Property TaskAt Auto
int[] Property TaskWho Auto
int[] Property TaskFrom Auto
int[] Property TaskTo Auto
int[] Property TaskDo Auto
{What she does there, as in TM_Servant.Does.}
int[] Property TaskRoom Auto
{Which resident's room it is in, which has to be open. -1: none.}
int[] Property TaskSeen Auto
{The parts of the place it can be seen from.}
int[] Property BedSeen Auto
ObjectReference Property Meet Auto
{Where he sees each of them for the first time: in good light, and standing still.}
int Property MeetSeen Auto
string[] Property News Auto
{What he sees.}
int[] Property Asks Auto
{Which of the boxes below is hers. -1, for everybody who isn't living, grown and free: there is no box for them at all.}
Message[] Property Offers Auto
{Her own asking.}
Message[] Property Choices Auto
string[] Property NotTonight Auto

int Property Most = 5 AutoReadOnly
bool[] Property Here Auto Hidden
int[] Property Came Auto Hidden
{The dawn she came.}
int Property Fresh = -1 Auto Hidden
{Who is standing there and has not been seen yet.}
int Property Agreed = -1 Auto Hidden
{Who has said yes, today. -1: nobody.}
int WonAt = 0
int LastDawn = -1
int Won = 0
int[] Last
int[] TellAt
bool[] Offered
bool[] Never
bool Hailed = False
bool Began = False
float Since = 0.0
int Turn = 0
float Polite = 0.0

Function Setup()
	If !Here
		Here = new bool[8]
		Came = new int[8]
		Last = new int[8]
		TellAt = new int[8]
		Offered = new bool[8]
		Never = new bool[8]
	EndIf
EndFunction

bool Function Quiet()
	Return Main.InBarrow() && !H.Sw.Shut && H.Night.Phase == 0
EndFunction

; ---------------------------------------------------------------- who, and when

bool Function OnDuty(int k)
	float t = H.Clock()
	Return Between(t, FromHour[k * 2], ToHour[k * 2]) || Between(t, FromHour[k * 2 + 1], ToHour[k * 2 + 1])
EndFunction

bool Function Between(float afT, int aiFrom, int aiTo)
	Return (afT >= aiFrom && afT < aiTo) || (afT + 24.0 >= aiFrom && afT + 24.0 < aiTo)
EndFunction

; One fewer for each of the two who came with the castle, from the hour she should be about until she really is out of the way. The second one never is.
int Function MostNow()
	int n = Most
	int hr = H.Clock() as int
	If H.Folk.Lady.Due() || (H.Folk.People[6].Here && (!H.Folk.People[6].Hidden_ || H.Folk.Lady.Meant(hr) != 3))
		n -= 1
	EndIf
	If H.Folk.Guard.Herself() || H.Folk.People[7].Here && (!H.Folk.People[7].Hidden_ || H.Folk.Guard.Meant(hr) != 3)
		n -= 1
	EndIf
	If Fresh >= 0 && !Staff[Fresh].Up
		; a place is kept for whoever is new
		n -= 1
	EndIf
	Return n
EndFunction

bool Function Anyone()
	Return Here && Here.Find(True) >= 0
EndFunction

; Somebody has to go to bed early: the last on the list who is up.
bool Function Spare(int k)
	If HowManyUp() <= MostNow() || k == Fresh || k == Agreed
		Return False
	EndIf
	int i = k + 1
	While i < Staff.Length
		If Staff[i].Up && i != Fresh && i != Agreed
			Return False
		EndIf
		i += 1
	EndWhile
	Return True
EndFunction

; The house is full and somebody else's hour has come: whoever has been up the longest, two hours at least, lies down for one. But not on the way to supper.
bool Function GivesWay(int k)
	float now = Utility.GetCurrentGameTime()
	If !Staff[k].Up || k == Fresh || k == Agreed || (Staff[k].Doing == 8 && OnDuty(k)) || now - Staff[k].Changed < 0.083 || HowManyUp() < MostNow()
		Return False
	EndIf
	bool waits = False
	int i = 0
	While i < Staff.Length
		If i != k && Here[i] && i != Fresh && i != Agreed
			If Staff[i].Up
				If Staff[i].Changed < Staff[k].Changed || (Staff[i].Changed == Staff[k].Changed && i < k)
					Return False
				EndIf
			ElseIf OnDuty(i) && now - Staff[i].Changed >= 0.042
				waits = True
			EndIf
		EndIf
		i += 1
	EndWhile
	Return waits
EndFunction

; In the dark, when others have come: as many go to bed at once as there are too many.
Function Trim()
	int i = Staff.Length
	While i > 0 && HowManyUp() > MostNow()
		i -= 1
		If Staff[i].Up && i != Fresh && i != Agreed
			Staff[i].Sleep_(False)
		EndIf
	EndWhile
EndFunction

int Function HowManyUp()
	int n = 0
	int i = 0
	While i < Staff.Length
		If Staff[i].Up
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

; Is it time for her to come?
bool Function Ripe(int k)
	If Here[k]
		Return False
	EndIf
	TM_Resident her = H.Folk.People[Mistress[k]]
	If !her.Here || !her.Settled || H.Room[Mistress[k]] != 2 || H.Castle.Stage < 1
		Return False
	EndIf
	If After[k] >= 0 && (!Here[After[k]] || H.Dawns - Came[After[k]] < 3)
		Return False
	EndIf
	If Caught[k] && After[k] >= 0
		; one of those who came in the night, since the first of them has been here
		Return Won > WonAt
	EndIf
	Return True
EndFunction

Function Dawn()
	Setup()
	Agreed = -1
	If H.Castle.RaidsWon > Won
		Won = H.Castle.RaidsWon
		int i = 0
		While i < 8
			TellAt[i] = H.Dawns
			i += 1
		EndWhile
	EndIf
	If Fresh >= 0 || LastDawn == H.Dawns
		Return
	EndIf
	int k = 0
	While k < Staff.Length
		If Ripe(k)
			Fresh = k
			LastDawn = H.Dawns
			Here[k] = True
			Came[k] = H.Dawns
			Hailed = False
			If Caught[k]
				WonAt = Won
			EndIf
			k = Staff.Length
		EndIf
		k += 1
	EndWhile
EndFunction

; ---------------------------------------------------------------- the first time

; She stands there when he comes, or she isn't there yet. She never walks up to him.
Function Newcomer(float afDt)
	TM_Servant s = Staff[Fresh]
	If !s.Up
		If Quiet() && HowManyUp() <= MostNow() && PlayerRef.GetDistance(Meet) > 700.0 && (!H.Folk.Open(MeetSeen) || (PlayerRef.GetDistance(Meet) > 1500.0 && H.Folk.Behind(Meet)))
			s.Rise(Meet)
			s.Send(Meet, 0, 0.0)
			Hailed = False
		EndIf
		Return
	EndIf
	If Hailed
		Since += afDt
		If Since > 9.0
			int k = Fresh
			Fresh = -1
			Next(k)
		EndIf
		Return
	EndIf
	float d = PlayerRef.GetDistance(s.Body)
	If d < 650.0 && d > 280.0 && PlayerRef.HasLOS(s.Body)
		Greet()
	EndIf
EndFunction

Function Greet()
	TM_Servant s = Staff[Fresh]
	Hailed = True
	Since = 0.0
	s.Curtsy()
	Debug.Notification(News[Fresh])
	s.Say(0)
EndFunction

; ---------------------------------------------------------------- the round

bool Function Allowed(int t, int k)
	If TaskWho[t] != k || !Between(H.Clock(), TaskFrom[t], TaskTo[t])
		Return False
	EndIf
	If TaskRoom[t] >= 0 && (H.Room[TaskRoom[t]] != 2 || H.Folk.People[TaskRoom[t]].Moment != 0)
		Return False
	EndIf
	; they stand back: nobody is sent to where he is standing
	Return PlayerRef.GetDistance(TaskAt[t]) > 200.0
EndFunction

; What she does next. -1: nothing just now.
int Function Pick(int k)
	int n = TaskWho.Length
	int i = 0
	While i < n
		; at mealtimes, every other thing she does is sitting down to it
		If TaskDo[i] == 8 && Last[k] != i && Allowed(i, k)
			Return i
		EndIf
		i += 1
	EndWhile
	i = 1
	While i <= n
		int t = (Last[k] + i) % n
		If Allowed(t, k)
			Return t
		EndIf
		i += 1
	EndWhile
	Return -1
EndFunction

Function Next(int k)
	int t = Pick(k)
	If t < 0
		Staff[k].Send(Staff[k].Bed, 0, 60.0)
		Return
	EndIf
	Last[k] = t
	Staff[k].Send(TaskAt[t], TaskDo[t], Utility.RandomFloat(70.0, 130.0))
EndFunction

; Is that spot out of his sight, and not near him?
bool Function Unseen(ObjectReference akSpot, int aiSeen)
	float d = PlayerRef.GetDistance(akSpot)
	Return d > 420.0 && (!H.Folk.Open(aiSeen) || H.Folk.Behind(akSpot))
EndFunction

Function One(int k, float afDt)
	TM_Servant s = Staff[k]
	If k == Agreed
		If Main.Scenes.Running()
			; left alone until that is over
			Began = True
			Return
		ElseIf Began
			; and it was a yes to that, not to anything somebody else thinks of later
			Began = False
			Agreed = -1
		EndIf
	EndIf
	bool want = OnDuty(k) && !Spare(k) && !GivesWay(k)
	If !want && !s.Up && s.Nap.IsDisabled() && Unseen(s.Bed, BedSeen[k])
		s.Sleep_(False)
	EndIf
	If want && !s.Up
		If HowManyUp() < MostNow() && Quiet() && Utility.GetCurrentGameTime() - s.Changed >= 0.042 && (Unseen(s.Bed, BedSeen[k]) || Walled(s))
			s.Rise(s.Bed)
			Next(k)
		EndIf
	ElseIf !want && s.Up
		If !s.Going
			s.Send(s.Bed, 0, 60.0)
			s.Going = True
		ElseIf !s.Seen() && (s.There || Unseen(s.Bed, BedSeen[k]))
			; if she can't be seen standing by it, nor can the bed
			s.Sleep_(False)
		Else
			s.Work(afDt)
		EndIf
	ElseIf s.Up
		s.Going = False
		s.Work(afDt)
		If s.Left <= 0.0
			Next(k)
		ElseIf s.There && Polite <= 0.0 && Defers(s)
			Polite = 45.0
			s.Curtsy()
		EndIf
	EndIf
EndFunction

; He looks that way, and there is a wall in it: the game knows, because somebody is lying there.
bool Function Walled(TM_Servant akHer)
	If akHer.Nap.IsDisabled() || H.Folk.Near(akHer.Bed)
		Return False
	EndIf
	Return Math.abs(PlayerRef.GetHeadingAngle(akHer.Bed)) < 45.0 && !PlayerRef.HasLOS(akHer.Nap)
EndFunction

; The one who runs all this has come by.
bool Function Defers(TM_Servant akHer)
	TM_Resident a = H.Folk.People[1]
	If !a.Here || a.Hidden_
		Return False
	EndIf
	ObjectReference r = a.GetReference()
	Return r && r.GetDistance(akHer.Body) < 260.0
EndFunction

Function Tick(float afDt)
	If !Quiet()
		Return
	EndIf
	Setup()
	Polite -= afDt
	If Fresh >= 0
		Newcomer(afDt)
	EndIf
	; two things don't wait for her turn: being dressed, whatever has undressed her, and her odd habit
	int i = 0
	While i < Staff.Length
		If Staff[i].Up && (i != Agreed || !Main.Scenes.Running())
			Staff[i].Decent()
			Staff[i].Odd(afDt)
		EndIf
		i += 1
	EndWhile
	; two of them every time, and each with all the time that has gone by since her last turn
	int n = 0
	While n < 2
		Turn = (Turn + 1) % Staff.Length
		If Here[Turn] && Turn != Fresh
			One(Turn, afDt * Staff.Length / 2.0)
		EndIf
		n += 1
	EndWhile
EndFunction

; ---------------------------------------------------------------- coming in, going out, the bell

Function Enter()
	Setup()
	int n = HowManyUp()
	int k = 0
	While k < Staff.Length
		If H.Sw.Shut || H.Night.Phase != 0
			; the bell has gone meanwhile
			Return
		EndIf
		If Here[k] && k != Fresh
			TM_Servant s = Staff[k]
			If OnDuty(k)
				If !s.Up && n < MostNow()
					int t = Pick(k)
					If t >= 0 && Unseen(TaskAt[t], TaskSeen[t])
						Last[k] = t
						s.Rise(TaskAt[t])
						s.Send(TaskAt[t], TaskDo[t], Utility.RandomFloat(40.0, 120.0))
						n += 1
					EndIf
				EndIf
			ElseIf (!s.Up || !s.Seen()) && Unseen(s.Bed, BedSeen[k])
				If s.Up
					n -= 1
				EndIf
				s.Sleep_(False)
			EndIf
			If s.Up
				s.Ready()
			EndIf
		EndIf
		k += 1
	EndWhile
	If Fresh >= 0 && Staff[Fresh].Up
		Staff[Fresh].Ready()
	EndIf
EndFunction

Function Bell()
	Setup()
	int k = 0
	While k < Staff.Length
		Staff[k].Sleep_(True)
		k += 1
	EndWhile
	If Hailed
		; he has met her. She doesn't begin again tomorrow
		Fresh = -1
	EndIf
	Hailed = False
	Agreed = -1
	Began = False
EndFunction

Function Leave()
	Agreed = -1
EndFunction

; ---------------------------------------------------------------- being asked

; Something about last night, once each.
bool Function Told(int k)
	; he may have slept on it
	If TellAt[k] > 0 && H.Dawns - TellAt[k] <= 1
		TellAt[k] = 0
		Return True
	EndIf
	Return False
EndFunction

; Living, grown, free, and her mistress has long made up her own mind about him.
bool Function May(int k)
	Return Asks[k] >= 0 && !Never[k] && H.Folk.People[Mistress[k]].Done >= 4 && Main.Scenes.Here()
EndFunction

Function Asked(int k)
	If k == Fresh
		If !Hailed
			; he has come round a corner faster than she could look up
			Greet()
		EndIf
		Return
	EndIf
	If !May(k)
		Staff[k].Refer()
		Return
	EndIf
	int b = 0
	If !Offered[k]
		; she is the one who asks, and only once
		Offered[k] = True
		b = Offers[Asks[k]].Show()
		If b == 2
			Never[k] = True
			Return
		EndIf
	Else
		b = Choices[Asks[k]].Show()
	EndIf
	If !Quiet()
		Return
	EndIf
	If b == 1
		Staff[k].Refer()
	ElseIf b == 0
		If Utility.RandomInt(1, 4) == 1
			Debug.Notification(NotTonight[k])
			Return
		EndIf
		Began = False
		Agreed = k
		ObjectReference bed = Main.Scenes.NookBed
		If H.Room[1] == 2
			bed = H.GreatBed
		EndIf
		If !Main.Scenes.ByChoice(Staff[k].Body, bed)
			Agreed = -1
		EndIf
	EndIf
EndFunction

; For TM_OStim: whoever works here is left alone, by every other mod too, unless she has said yes today.
bool Function Guarded(Actor akWho)
	Return False
EndFunction

; Where the one she belongs to is. Nothing, if she isn't about.
ObjectReference Function MistressOf(int k)
	TM_Resident her = H.Folk.People[Mistress[k]]
	If !her.Here || her.Hidden_
		Return None
	EndIf
	Return her.GetReference()
EndFunction

; The nearest of them who is up, for the bug-report power.
TM_Servant Function Nearest()
	TM_Servant best = None
	float gap = 99999.0
	int i = 0
	While i < Staff.Length
		If Staff[i].Up
			float d = PlayerRef.GetDistance(Staff[i].Body)
			If d < gap
				gap = d
				best = Staff[i]
			EndIf
		EndIf
		i += 1
	EndWhile
	Return best
EndFunction

; ---------------------------------------------------------------- the self-check

int Function Check()
	Setup()
	int bad = 0
	int k = 0
	While k < Staff.Length
		TM_Servant s = Staff[k]
		If s.Up == s.Body.IsDisabled()
			bad += 1
			If s.Up
				s.Body.EnableNoWait()
			Else
				s.Body.DisableNoWait()
			EndIf
		EndIf
		If s.Up && !s.Nap.IsDisabled()
			bad += 1
			s.Nap.DisableNoWait()
		EndIf
		k += 1
	EndWhile
	Return bad
EndFunction
