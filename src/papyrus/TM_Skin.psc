Scriptname TM_Skin extends Quest
{Gold stitches in one skin and blue in another, painted on through RaceMenu's script functions. Extra to an extra: both
switches are off until somebody has read the scripts that are really installed (tools/wardrobe.py racemenu), nothing is
asked of RaceMenu when it isn't there, and "Plainer, please" takes it off again. It always uses the last layer RaceMenu
has, because everybody else begins with the first. Never the face: layers there are known to crash the game on a beheading. So
the blue is only as strong as brings body and hands to the colour of her face.}

; these six out of TM_WardrobeList every time a game is loaded, for the reason given in TM_Wardrobe
bool Property Stitches = False Auto Hidden
bool Property Wash = False Auto Hidden
int Property Blue = 0 Auto Hidden
float Property Much = 0.0 Auto Hidden
{How much of the blue: 0 none, 1 paint.}
string Property SeamBody Auto Hidden
string Property SeamHands Auto Hidden
string Property White Auto

Function Afresh()
	Stitches = TM_WardrobeList.Stitches()
	Wash = TM_WardrobeList.Wash()
	Blue = TM_WardrobeList.Blue()
	Much = TM_WardrobeList.Much()
	SeamBody = TM_WardrobeList.SeamBody()
	SeamHands = TM_WardrobeList.SeamHands()
EndFunction

; the numbers RaceMenu gives to what can be changed: 7 tint, 8 how much of it shows, 9 the picture, whose first place is 0
Function Put(Actor akWho, int aiWho, bool abPlain)
	If !((aiWho == 0 && Stitches) || (aiWho == 5 && Wash))
		Return
	EndIf
	If !akWho || !akWho.Is3DLoaded() || SKSE.GetPluginVersion("skee") <= 0
		Return
	EndIf
	int body = NiOverride.GetNumBodyOverlays()
	int hands = NiOverride.GetNumHandOverlays()
	If body <= 0
		Return
	EndIf
	If abPlain
		If NiOverride.HasOverlays(akWho)
			Fade(akWho, "Body", body)
			Fade(akWho, "Hands", hands)
			Fade(akWho, "Feet", NiOverride.GetNumFeetOverlays())
		EndIf
		Return
	EndIf
	; what to paint is written down first, so that a layer made later comes up right the first time
	If aiWho == 0
		Paint(akWho, "Body", body, SeamBody, 0xFFFFFF, 1.0)
		Paint(akWho, "Hands", hands, SeamHands, 0xFFFFFF, 1.0)
	Else
		Paint(akWho, "Body", body, White, Blue, Much)
		Paint(akWho, "Hands", hands, White, Blue, Much)
		Paint(akWho, "Feet", NiOverride.GetNumFeetOverlays(), White, Blue, Much)
	EndIf
	If !NiOverride.HasOverlays(akWho)
		NiOverride.AddOverlays(akWho)
	EndIf
EndFunction

Function Paint(Actor akWho, string asPart, int aiLayers, string asPicture, int aiTint, float afMuch)
	If aiLayers > 0
		string node = asPart + " [Ovl" + (aiLayers - 1) + "]"
		NiOverride.AddNodeOverrideString(akWho, True, node, 9, 0, asPicture, True)
		NiOverride.AddNodeOverrideInt(akWho, True, node, 7, -1, aiTint, True)
		NiOverride.AddNodeOverrideFloat(akWho, True, node, 8, -1, afMuch, True)
	EndIf
EndFunction

Function Fade(Actor akWho, string asPart, int aiLayers)
	If aiLayers > 0
		string node = asPart + " [Ovl" + (aiLayers - 1) + "]"
		NiOverride.AddNodeOverrideFloat(akWho, True, node, 8, -1, 0.0, False)
		NiOverride.RemoveNodeOverride(akWho, True, node, 9, 0)
		NiOverride.RemoveNodeOverride(akWho, True, node, 7, -1)
		NiOverride.RemoveNodeOverride(akWho, True, node, 8, -1)
	EndIf
EndFunction
