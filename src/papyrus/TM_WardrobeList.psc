Scriptname TM_WardrobeList Hidden
{Written by tools/worn_list.py out of data/wardrobe.json and data/house.json. Don't change it here.
A save keeps every property as it was, but never what a script says. So this is what may change from one build to the next on his PC: TM_Wardrobe and TM_Skin
read it anew every time a game is loaded.}

int[] Function Whose() Global
	int[] a = new int[4]
	a[0] = 0
	a[1] = 2
	a[2] = 3
	a[3] = 6
	Return a
EndFunction

int[] Function Starts() Global
	int[] a = new int[5]
	a[0] = 0
	a[1] = 1
	a[2] = 2
	a[3] = 3
	a[4] = 5
	Return a
EndFunction

int[] Function Fits() Global
	int[] a = new int[4]
	a[0] = 7
	a[1] = 7
	a[2] = 7
	a[3] = 7
	Return a
EndFunction

int[] Function Wish() Global
	int[] a = new int[4]
	a[0] = 0
	a[1] = 0
	a[2] = 0
	a[3] = 0
	Return a
EndFunction

int[] Function From() Global
	int[] a = new int[4]
	a[0] = 0
	a[1] = 0
	a[2] = 0
	a[3] = 0
	Return a
EndFunction

string[] Function Plugins() Global
	string[] a = new string[5]
	a[0] = "Skyrim.esm"
	a[1] = "Skyrim.esm"
	a[2] = "Skyrim.esm"
	a[3] = "Skyrim.esm"
	a[4] = "Skyrim.esm"
	Return a
EndFunction

int[] Function Numbers() Global
	int[] a = new int[5]
	a[0] = 1017619
	a[1] = 765171
	a[2] = 458551
	a[3] = 1101809
	a[4] = 559448
	Return a
EndFunction

string[] Function Labels() Global
	string[] a = new string[5]
	a[0] = ""
	a[1] = ""
	a[2] = ""
	a[3] = ""
	a[4] = ""
	Return a
EndFunction

int[] Function Reached() Global
	int[] a = new int[5]
	a[0] = 0
	a[1] = 0
	a[2] = 0
	a[3] = 0
	a[4] = 0
	Return a
EndFunction

bool Function Stitches() Global
	Return False
EndFunction

bool Function Wash() Global
	Return False
EndFunction

int Function Blue() Global
	Return 4622280
EndFunction

float Function Much() Global
	Return 0.45
EndFunction

string Function SeamBody() Global
	Return ""
EndFunction

string Function SeamHands() Global
	Return ""
EndFunction
