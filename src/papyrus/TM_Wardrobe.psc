Scriptname TM_Wardrobe extends Quest
{Clothes out of other people's mods. Looked up by plugin and number every time and never kept, so nothing here needs any of
them: an outfit that isn't there, or isn't all there, or isn't what its label says, simply isn't offered.
Why not SkyPatcher: it changes outfits once, when the game starts. It can't change them while somebody is watching, can't be
remembered in a save, and an outfit emptied for a mod that is missing stays empty.}

; All nine lists come out of TM_WardrobeList every time a game is loaded (Afresh). As properties filled by the plugin they would stay in a save the
; way they were on the day it was begun, and nothing he adds, measures or withdraws later would ever arrive in it.

; one entry to an outfit, in the order of data/wardrobe.json
int[] Property Whose Auto Hidden
int[] Property Starts Auto Hidden
{Where its pieces begin. One more at the end.}
int[] Property Fits Auto Hidden
{Which of her faces can wear it: 1, 2, 4 for the borrowed ones, 8, 16, 32 for those made on his PC, added up.}
FormList Property Lent Auto
{Every piece that plugin does it for. Empty in our own, so without that plugin she is in her own dress at once, and nothing has to be built anew.}
int[] Property Wish Auto Hidden
{1: she puts it on by herself.}
int[] Property From Auto Hidden
{From which stage of the castle on. Before that nobody hears of it. 0: always.}
TM_Castle Property Castle Auto

; one entry to a piece
string[] Property Plugins Auto Hidden
int[] Property Numbers Auto Hidden
string[] Property Labels Auto Hidden
{What it has to be called. Always asked, because an update of its mod can give its number to something else. Empty only for a piece of the game's own.}
int[] Property Reached Auto Hidden
{Which of her faces can wear this piece only because a small plugin made on his PC says so (tools/reach.py). Added up like Fits.}

; The nth outfit of hers, counted from 1. -1: there is no such thing.
int Function Nth(int aiWho, int aiNth)
	If !Whose
		Afresh()
	EndIf
	int i = 0
	int n = 0
	While i < Whose.Length
		If Whose[i] == aiWho
			n += 1
			If n == aiNth
				Return i
			EndIf
		EndIf
		i += 1
	EndWhile
	Return -1
EndFunction

; What has turned out not to be here since this game was loaded.
string[] Missing
int MissingN = 0

; SKSE may never have heard of a light plugin that something else loads into Skyrim VR. So one it doesn't know is tried for real, once:
; that costs a line in the log for a mod he hasn't got, and only one.
bool Function Loaded(string asPlugin, int aiNumber)
	If Game.GetModByName(asPlugin) != 255
		Return True
	ElseIf Missing && Missing.Find(asPlugin) >= 0
		Return False
	ElseIf Game.GetFormFromFile(aiNumber, asPlugin)
		Return True
	EndIf
	If !Missing
		Afresh()
	EndIf
	Missing[MissingN] = asPlugin
	MissingN = (MissingN + 1) % Missing.Length
	Return False
EndFunction

; Every time a game is loaded: he may have put in what was missing, or this may be a newer build than the one the save is from.
Function Afresh()
	Whose = TM_WardrobeList.Whose()
	Starts = TM_WardrobeList.Starts()
	Fits = TM_WardrobeList.Fits()
	Reached = TM_WardrobeList.Reached()
	Wish = TM_WardrobeList.Wish()
	From = TM_WardrobeList.From()
	Plugins = TM_WardrobeList.Plugins()
	Numbers = TM_WardrobeList.Numbers()
	Labels = TM_WardrobeList.Labels()
	Missing = new string[32]
	MissingN = 0
EndFunction

Armor Function Piece(int aiPiece)
	If !Loaded(Plugins[aiPiece], Numbers[aiPiece])
		Return None
	EndIf
	Armor a = Game.GetFormFromFile(Numbers[aiPiece], Plugins[aiPiece]) as Armor
	If a && Labels[aiPiece] != "" && a.GetName() != Labels[aiPiece]
		Return None
	EndIf
	Return a
EndFunction

; All of it, or nothing: always eight places, and an empty first one means no.
Armor[] Function Pieces(int aiWho, int aiNth, int aiFace)
	Armor[] all = new Armor[8]
	int o = Nth(aiWho, aiNth)
	If o < 0 || Math.LogicalAnd(Fits[o], Math.LeftShift(1, aiFace)) == 0 || (From[o] > 0 && Castle.Stage < From[o])
		Return all
	EndIf
	int i = Starts[o]
	int n = 0
	While i < Starts[o + 1] && n < 8
		all[n] = Piece(i)
		If !all[n] || (Math.LogicalAnd(Reached[i], Math.LeftShift(1, aiFace)) != 0 && (!Lent || !Lent.HasForm(all[n])))
			all[0] = None
			Return all
		EndIf
		n += 1
		i += 1
	EndWhile
	Return all
EndFunction

bool Function Whole(int aiWho, int aiNth, int aiFace)
	Armor[] all = Pieces(aiWho, aiNth, aiFace)
	Return all[0] != None
EndFunction

; Which one to wear. aiAsked: -1 nobody has said, 0 her own, 1 and up one of these.
int Function Choose(int aiWho, int aiFace, int aiAsked)
	If aiAsked > 0
		If Whole(aiWho, aiAsked, aiFace)
			Return aiAsked
		EndIf
		Return 0
	ElseIf aiAsked == 0
		Return 0
	EndIf
	int k = 1
	While Nth(aiWho, k) >= 0
		If Wish[Nth(aiWho, k)] == 1 && Whole(aiWho, k, aiFace)
			Return k
		EndIf
		k += 1
	EndWhile
	Return 0
EndFunction

; The next one along that is really there. After the last comes her own.
int Function After(int aiWho, int aiFace, int aiNow)
	int k = aiNow + 1
	While Nth(aiWho, k) >= 0
		If Whole(aiWho, k, aiFace)
			Return k
		EndIf
		k += 1
	EndWhile
	Return 0
EndFunction

; Is something hanging there that only another of her faces can wear?
bool Function OtherFace(int aiWho, int aiFace)
	int f = 0
	While f < 6
		If f != aiFace && After(aiWho, f, 0) > 0
			Return True
		EndIf
		f += 1
	EndWhile
	Return False
EndFunction

; For the log: what is missing, and what turned out to be something else.
Function Report()
	If !Whose
		Afresh()
	EndIf
	int i = 0
	While i < Whose.Length
		int k = Starts[i]
		While k < Starts[i + 1]
			string found = "there"
			If !Loaded(Plugins[k], Numbers[k])
				found = "plugin not loaded"
			Else
				Form f = Game.GetFormFromFile(Numbers[k], Plugins[k])
				If !f
					found = "no such number"
				ElseIf !(f as Armor)
					found = "not clothing, but " + f.GetName()
				ElseIf Labels[k] != "" && f.GetName() != Labels[k]
					found = "called " + f.GetName() + ", not " + Labels[k]
				EndIf
			EndIf
			Debug.Trace("[TALLOW] wardrobe: resident " + Whose[i] + " outfit " + i + ": " + Plugins[k] + " " + Numbers[k] + ": " + found)
			k += 1
		EndWhile
		i += 1
	EndWhile
EndFunction
