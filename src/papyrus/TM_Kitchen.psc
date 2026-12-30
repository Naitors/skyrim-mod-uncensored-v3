Scriptname TM_Kitchen extends TM_Annex
{The kitchen: what is in the oven, and what is on the long table at which hour.}

Message Property OvenMenu Auto
ObjectReference Property Oven Auto
ObjectReference Property Steam Auto
ObjectReference[] Property Bakes Auto
{What lies on the sill when it is done. The same order as the menu.}
Ingredient[] Property Dry Auto
Potion[] Property Fresh Auto
{What can go in.}
int[] Property TakesWhat Auto
{Which of those, line by line: from 0 on what is dry, from 100 on what is fresh.}
int[] Property TakesMany Auto
string[] Property TakesName Auto
int[] Property TakesOf Auto
{Which bake each line belongs to.}
Potion[] Property Gives Auto
int[] Property GivesMany Auto
ObjectReference[] Property Meals Auto
{Breakfast, midday, evening.}
Potion[] Property Plates Auto
ObjectReference[] Property Looks Auto
{Around the long table: if he sees one of these, he sees the table.}
int Property TableBits Auto
{The parts of the place the table can be seen from, see TM_Folk.Open.}
Sound Property SndDoor Auto
Sound Property SndFire Auto
Sound Property SndTake Auto
Sound Property SndPlate Auto

int Property Meal = 0 Auto Hidden
{Which mealtime it is, for whoever cooks and whoever eats: 0 none, 1 breakfast, 2 midday, 3 evening.}
int Property Out = 0 Auto Hidden
{Which meal is on the table.}
int Property Baking = -1 Auto Hidden
{What is in the oven or on the sill. -1: nothing.}
bool Property Done = False Auto Hidden
{It is baked.}
float Property Since = 0.0 Auto Hidden

bool Away = False
bool Steaming = False
bool OnSill = False
bool Busy = False
float Looked = 0.0
bool Rang = False
float Waits = 0.0
int[] Had

Function Setup()
	If !Had
		Had = new int[3]
	EndIf
	Busy = False
EndFunction

Function Enter()
	If Away && Baking >= 0
		Done = True
	EndIf
	Away = False
	Dress()
EndFunction

Function Leave()
	Away = True
	Meal = 0
	SetTable(0)
	Smoke(False)
EndFunction

Function Bell()
	Meal = 0
	Rang = True
	SetTable(0)
	Smoke(False)
	Sill(False)
EndFunction

Function Tick(float afDt)
	Look(afDt)
EndFunction

Function Dress()
	Look()
EndFunction

; ---------------------------------------------------------------- the hours

bool Function Quiet()
	Return H.Step >= 2 && !H.Sw.Shut && H.Night.Phase == 0
EndFunction

; Which mealtime, by the clock alone.
int Function Due(float afHour)
	If afHour >= 7.0 && afHour < 9.0
		Return 1
	ElseIf afHour >= 12.0 && afHour < 14.0
		Return 2
	ElseIf afHour >= 18.0 && afHour < 21.0
		Return 3
	EndIf
	Return 0
EndFunction

; The first hour of a mealtime: somebody is at the pot.
bool Function Cooking()
	If Meal == 0
		Return False
	EndIf
	float t = H.Clock()
	Return Due(t) == Meal && Due(t - 1.0) != Meal
EndFunction

; The table has been laid with something older than us.
bool Function Taken()
	Return H.Supper == 1 || H.Supper == 2 || H.Sw.IsOn("Breakfast")
EndFunction

; Could he see something come or go on the long table?
bool Function Watched()
	If !H.Folk.Open(TableBits)
		Return False
	EndIf
	int i = 0
	While i < Looks.Length
		If H.PlayerRef.GetDistance(Looks[i]) < 600.0 || H.PlayerRef.HasLOS(Looks[i])
			Return True
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

; Everything as the hour has it. What he could see happen waits until he looks elsewhere.
Function Look(float afDt = 0.0)
	If !Quiet()
		Bell()
		Return
	EndIf
	If H.Folk.AnyCook()
		Meal = Due(H.Clock())
	Else
		Meal = 0
	EndIf
	bool cook = Cooking()
	Smoke(cook)
	float now = Utility.GetCurrentGameTime()
	; he has waited or slept: what was on the table then isn't any more
	bool later = (now - Looked > 0.02 || now < Looked) && !Rang
	Looked = now
	Rang = False
	If Busy
		; he has his hands in the oven
	ElseIf Baking >= 0 && !Done && Utility.GetCurrentGameTime() - Since >= 0.0416
		Done = True
	EndIf
	If !Busy && Done && !OnSill && !H.PlayerRef.HasLOS(Oven)
		Sill(True)
	EndIf
	If Taken()
		SetTable(0)
		Return
	EndIf
	int want = Meal
	If cook || H.Castle.Stage < 1
		want = 0
	EndIf
	If want == Out
		Waits = 0.0
	ElseIf later || !Watched()
		Waits = 0.0
		SetTable(want)
	ElseIf want > 0 && Out == 0
		; he sits there and waits for it. After a while it is simply there, as it would be if he had looked away
		Waits += afDt
		If Waits > 45.0
			Waits = 0.0
			SetTable(want, True)
			SndPlate.Play(Meals[want - 1])
			Debug.Notification("The dishes are on the table. You were looking straight at it, and you missed it.")
		EndIf
	EndIf
EndFunction

Function SetTable(int aiMeal, bool abSlow = False)
	If aiMeal == Out
		Return
	EndIf
	If Out > 0
		Meals[Out - 1].DisableNoWait()
	EndIf
	Out = aiMeal
	If Out > 0
		Meals[Out - 1].EnableNoWait(abSlow)
	EndIf
EndFunction

Function Smoke(bool abOn)
	If abOn == Steaming
		Return
	EndIf
	Steaming = abOn
	If abOn
		Steam.EnableNoWait(True)
	Else
		Steam.DisableNoWait(True)
	EndIf
EndFunction

Function Sill(bool abOn)
	If abOn == OnSill || Baking < 0
		Return
	EndIf
	OnSill = abOn
	If abOn
		Bakes[Baking].EnableNoWait()
	Else
		Bakes[Baking].DisableNoWait()
	EndIf
EndFunction

; ---------------------------------------------------------------- what he presses

Function Press(int aiKind, int aiExtra, TM_HomePress akIt)
	If Busy || !Quiet()
		Return
	EndIf
	Busy = True
	If aiKind == 1
		OvenPressed()
	ElseIf aiKind == 2
		HelpHimself(aiExtra)
	ElseIf aiKind == 3
		TakeBake(aiExtra)
	EndIf
	Busy = False
EndFunction

Function OvenPressed()
	If H.Castle.Stage < 1
		Debug.Notification("There is snow in the oven. It wants a roof over it first.")
		Return
	EndIf
	If Baking >= 0
		If OnSill
			Debug.Notification("What is done is on the sill. Take it before you start another.")
		ElseIf Done || Utility.GetCurrentGameTime() - Since >= 0.0416
			Done = True
			SndDoor.Play(Oven)
			Sill(True)
		Else
			Debug.Notification("Not yet. Leave the door shut.")
		EndIf
		Return
	EndIf
	int b = OvenMenu.Show()
	; a bell may have gone while he was choosing
	If b < 0 || b >= Bakes.Length || Baking >= 0 || !Quiet()
		Return
	EndIf
	string short = ""
	int i = 0
	While i < TakesOf.Length
		If TakesOf[i] == b && H.PlayerRef.GetItemCount(Thing(TakesWhat[i])) < TakesMany[i]
			If short != ""
				short += ", "
			EndIf
			short += TakesName[i]
		EndIf
		i += 1
	EndWhile
	If short != ""
		Debug.Notification("You are short of something: " + short + ".")
		Return
	EndIf
	Baking = b
	Done = False
	Since = Utility.GetCurrentGameTime()
	i = 0
	While i < TakesOf.Length
		If TakesOf[i] == b
			H.PlayerRef.RemoveItem(Thing(TakesWhat[i]), TakesMany[i], True)
		EndIf
		i += 1
	EndWhile
	SndDoor.Play(Oven)
	SndFire.Play(Oven)
	Debug.Notification("In it goes. An hour, or near enough.")
EndFunction

Form Function Thing(int aiWhat)
	If aiWhat >= 100
		Return Fresh[aiWhat - 100]
	EndIf
	Return Dry[aiWhat]
EndFunction

Function TakeBake(int aiWhich)
	If !OnSill || aiWhich != Baking
		Return
	EndIf
	; all of it written down before the game is asked for anything
	Baking = -1
	Done = False
	OnSill = False
	Bakes[aiWhich].DisableNoWait()
	SndTake.Play(Oven)
	H.PlayerRef.AddItem(Gives[aiWhich], GivesMany[aiWhich], False)
EndFunction

; Whether there is still one for him on the table just now. Only looks.
bool Function Plate()
	Return Out > 0 && Had && Had[Out - 1] != Math.Floor(Utility.GetCurrentGameTime()) + 1
EndFunction

; One plate, once per meal and day.
Function HelpHimself(int aiMeal)
	If Out != aiMeal + 1
		Return
	EndIf
	int today = Math.Floor(Utility.GetCurrentGameTime()) + 1
	If Had[aiMeal] == today
		Debug.Notification("You have had yours. The rest is spoken for.")
		Return
	EndIf
	Had[aiMeal] = today
	SndPlate.Play(Looks[0])
	H.PlayerRef.AddItem(Plates[aiMeal], 1, False)
EndFunction

; ---------------------------------------------------------------- the self-check

int Function Put(ObjectReference akIt, bool abOn)
	If akIt.IsEnabled() == abOn
		Return 0
	EndIf
	If abOn
		akIt.EnableNoWait()
	Else
		akIt.DisableNoWait()
	EndIf
	Return 1
EndFunction

int Function Check()
	int n = 0
	int i = 0
	While i < Meals.Length
		n += Put(Meals[i], Out == i + 1)
		i += 1
	EndWhile
	i = 0
	While i < Bakes.Length
		n += Put(Bakes[i], OnSill && Baking == i)
		i += 1
	EndWhile
	; the steam comes and goes slowly, so it is put right and not counted
	Put(Steam, Steaming)
	If n == 0
		Return 0
	EndIf
	; once more, to see that it held
	n = 0
	i = 0
	While i < Meals.Length
		n += (Meals[i].IsEnabled() != (Out == i + 1)) as int
		i += 1
	EndWhile
	i = 0
	While i < Bakes.Length
		n += (Bakes[i].IsEnabled() != (OnSill && Baking == i)) as int
		i += 1
	EndWhile
	Return n
EndFunction
