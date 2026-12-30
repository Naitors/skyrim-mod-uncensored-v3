Scriptname TM_Switch extends Quest
{Everything behind the plaster hangs on a named switch: one marker, and whatever takes its state from it. A room changes
with one call, and when the bell goes the whole of it goes dark at once.}

string[] Property NamesA Auto
ObjectReference[] Property RefsA Auto
bool[] Property StartA Auto
bool[] Property StayA Auto
{True for the few that a raid leaves alone.}
string[] Property NamesB Auto
ObjectReference[] Property RefsB Auto
bool[] Property StartB Auto
bool[] Property StayB Auto

bool Property Shut = False Auto Hidden
bool[] WantA
bool[] WantB

Function Setup()
	If WantA
		Return
	EndIf
	bool[] a = new bool[128]
	bool[] b = new bool[128]
	int i = 0
	While i < 128
		If i < StartA.Length
			a[i] = StartA[i]
		EndIf
		If i < StartB.Length
			b[i] = StartB[i]
		EndIf
		i += 1
	EndWhile
	WantA = a
	WantB = b
EndFunction

Function Set(string asName, bool abOn)
	int i = NamesA.Find(asName)
	If i >= 0
		If WantA[i] != abOn
			WantA[i] = abOn
			ThrowA(i)
		EndIf
		Return
	EndIf
	i = NamesB.Find(asName)
	If i < 0
		Debug.Trace("[TALLOW] PROBLEM: no switch called " + asName, 1)
	ElseIf WantB[i] != abOn
		WantB[i] = abOn
		ThrowB(i)
	EndIf
EndFunction

bool Function IsOn(string asName)
	int i = NamesA.Find(asName)
	If i >= 0
		Return WantA[i]
	EndIf
	i = NamesB.Find(asName)
	Return i >= 0 && WantB[i]
EndFunction

; Two scripts can want different things of one switch at the same moment, and the game may carry out the older wish last.
; So whoever threw it looks once more at what is wanted now.
Function ThrowA(int i)
	int tries = 0
	While tries < 3
		bool on = WantA[i] && (!Shut || StayA[i])
		Throw(RefsA[i], on)
		If on == (WantA[i] && (!Shut || StayA[i]))
			Return
		EndIf
		tries += 1
	EndWhile
EndFunction

Function ThrowB(int i)
	int tries = 0
	While tries < 3
		bool on = WantB[i] && (!Shut || StayB[i])
		Throw(RefsB[i], on)
		If on == (WantB[i] && (!Shut || StayB[i]))
			Return
		EndIf
		tries += 1
	EndWhile
EndFunction

Function Throw(ObjectReference akRef, bool abOn)
	If abOn
		akRef.EnableNoWait()
	Else
		akRef.DisableNoWait()
	EndIf
EndFunction

; The bell: everything goes but the walls.
Function Close()
	If !Shut
		Shut = True
		All()
	EndIf
EndFunction

Function Reopen()
	If Shut
		Shut = False
		All()
	EndIf
EndFunction

; Put every one of them where it should be. Safe at any time.
Function All()
	Setup()
	int i = 0
	While i < RefsA.Length
		ThrowA(i)
		i += 1
	EndWhile
	i = 0
	While i < RefsB.Length
		ThrowB(i)
		i += 1
	EndWhile
EndFunction

; How many are not as they should be. For the self-check.
int Function Wrong()
	int n = 0
	int i = 0
	While i < RefsA.Length
		If RefsA[i].IsEnabled() != (WantA[i] && (!Shut || StayA[i]))
			n += 1
		EndIf
		i += 1
	EndWhile
	i = 0
	While i < RefsB.Length
		If RefsB[i].IsEnabled() != (WantB[i] && (!Shut || StayB[i]))
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction
