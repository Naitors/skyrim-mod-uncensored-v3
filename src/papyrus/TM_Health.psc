Scriptname TM_Health extends Quest
{The self-check. It runs on every load and before every bell, mends what it can, and writes down what it can't.}

TM_Main Property Main Auto
TM_Night Property Night Auto
TM_Walk Property Walk Auto
Actor Property PlayerRef Auto
ObjectReference[] Property Everything Auto
{Every placed thing that must exist.}
int Property Problems = 0 Auto Hidden

Function Check()
	Problems = 0
	Night.Setup()
	Main.Things.Setup()
	int i = 0
	While i < Everything.Length
		If !Everything[i]
			Trouble("missing reference " + i)
		EndIf
		i += 1
	EndWhile
	i = 0
	While i < 7
		If !Night.Staff[i].GetActorReference()
			Trouble("nobody in staff slot " + i)
		EndIf
		i += 1
	EndWhile
	If !Night.Lord.GetActorReference()
		Trouble("his lordship is missing")
	EndIf
	i = 0
	While i < 9
		Main.Candles[i].Show()
		i += 1
	EndWhile
	If Main.Count != CountAgain()
		Trouble("the count was wrong, now mended")
		Main.Recount()
	EndIf
	If Night.Phase == 0
		; nothing is going on, so nothing may be left over from when something was
		PlayerRef.SetGhost(False)
		i = 0
		While i < 6
			If Night.Raiders[i].StillHere()
				Trouble("a raider was still in slot " + i)
				Night.Raiders[i].Wipe()
			EndIf
			i += 1
		EndWhile
	EndIf
	TM_Home h = TM_Home.Get()
	If h
		h.Check()
	EndIf
	Walk.Unstick()
	Debug.Trace("[TALLOW] check: stage " + Main.Stage + ", phase " + Night.Phase + ", lit " + Main.Count + ", problems " + Problems)
EndFunction

int Function CountAgain()
	int n = 0
	int i = 0
	While i < 7
		If Main.Candles[i].Lit
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

Function Trouble(string asWhat)
	Problems += 1
	Debug.Trace("[TALLOW] PROBLEM: " + asWhat, 1)
EndFunction

Function Report()
	Debug.Notification("[TALLOW] stage " + Main.Stage + " phase " + Night.Phase + " lit " + Main.Count + " tries " + Main.Tries)
	int i = 0
	While i < 6
		TM_Raider r = Night.Raiders[i]
		Debug.Trace("[TALLOW] raider " + i + ": kind " + r.Kind + " mode " + r.Mode + " nerve " + r.Nerve + " step " + r.Way + " at " + r.X + ", " + r.Y)
		i += 1
	EndWhile
	i = 0
	While i < 7
		Debug.Trace("[TALLOW] staff " + i + ": mode " + Night.Staff[i].Mode + " hostile " + Night.Staff[i].Hostile)
		i += 1
	EndWhile
	i = 0
	While i < 5
		Debug.Trace("[TALLOW] socket " + i + ": part " + Night.Sockets[i].Part + " armed " + Night.Sockets[i].Armed)
		i += 1
	EndWhile
	Debug.Trace("[TALLOW] lord mode " + Night.Lord.Mode + " target " + Night.Lord.Target)
	TM_Home h = TM_Home.Get()
	If h
		Debug.Trace("[TALLOW] house: step " + h.Step + " opened " + h.Opened + " keys " + h.Keys + " dawns " + h.Dawns + " supper " + h.Supper + " next " + h.Nights.Next + " shut " + h.Sw.Shut)
		Debug.Trace("[TALLOW] castle: stage " + h.Castle.Stage + " of " + h.Castle.Earned() + ", below " + h.Castle.Depth + " of " + h.Castle.EarnedBelow() + ", raids won " + h.Castle.RaidsWon + ", not seen yet " + h.Castle.Unseen + " " + h.Castle.UnseenBelow + ", standing still " + h.Castle.Still)
		i = 0
		While i < h.Folk.People.Length
			TM_Resident w = h.Folk.Who(i)
			Debug.Trace("[TALLOW] resident " + i + ": here " + w.Here + " place " + w.Place + " face " + w.Face + " done " + w.Done + " moment " + w.Moment + " wearing " + w.Wearing + " asked " + w.Asked)
			i += 1
		EndWhile
		If h.Folk.Closet
			h.Folk.Closet.Report()
		EndIf
	EndIf
EndFunction
