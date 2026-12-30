Scriptname TM_Places extends Quest
{Six stone bowls, each with water from one place he chose. The candle fills them; his hand spends them.}

TM_Home Property H Auto
TM_Main Property Main Auto
Actor Property PlayerRef Auto
ObjectReference[] Property Far Auto
{Six markers of our own. One moves to where he stands when he asks it to.}
LocationAlias[] Property Names Auto
{So a box can say where the water is from.}
Location Property Nowhere Auto
Location Property Nameless Auto
Message Property KeepMenu Auto
{0 to 5 the bowls, 6 none of them}
Message[] Property GoMenu Auto
Sound Property SndWater Auto

bool[] Full
int WetDay = -1

Function Setup()
	If !Full
		Full = new bool[6]
	EndIf
	int i = 0
	While i < 6
		If !Names[i].GetLocation()
			Names[i].ForceLocationTo(Nowhere)
		EndIf
		i += 1
	EndWhile
EndFunction

bool Function Holds(int i)
	Return Full && Full[i]
EndFunction

; Only places the rain can reach. The wish has already refused everything else it refuses.
Function Remember()
	Setup()
	If PlayerRef.IsInInterior()
		Debug.Notification("The flame won't lean. Somewhere the rain can reach.")
		Return
	EndIf
	int b = KeepMenu.Show()
	If b < 0 || b > 5 || PlayerRef.IsInInterior()
		Return
	EndIf
	Far[b].MoveTo(PlayerRef)
	Full[b] = True
	Location here = PlayerRef.GetCurrentLocation()
	If here && here.GetName() != ""
		Names[b].ForceLocationTo(here)
		SndWater.Play(PlayerRef)
		Debug.Notification("Far off, one bowl fills. " + here.GetName() + ".")
	Else
		Names[b].ForceLocationTo(Nameless)
		SndWater.Play(PlayerRef)
		Debug.Notification("Far off, one bowl fills. It doesn't know what to call this.")
	EndIf
EndFunction

Function Touch(int i)
	Setup()
	If H.Room[5] != 2
		Debug.Notification("A stone bowl, and the light too low to see what is in it.")
		Return
	EndIf
	If !Full[i]
		Debug.Notification("Still water, from nowhere in particular. Stand somewhere under open sky and ask the candle to remember it.")
		Return
	EndIf
	If GoMenu[i].Show() != 0
		Return
	EndIf
	If PlayerRef.IsInCombat() || Main.Walk.Moving || H.Night.Phase != 0
		Return
	EndIf
	H.CanGoBack = False
	SndWater.Play(PlayerRef)
	Main.Walk.Go(Far[i], 4)
EndFunction

; He has arrived. Somebody may have seen him off.
Function Arrived()
	int day = Utility.GetCurrentGameTime() as int
	If H.Folk.Home(5) && day != WetDay
		WetDay = day
		Debug.Notification("The stones here are wet. Somebody saw you off.")
	EndIf
EndFunction
