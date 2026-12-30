Scriptname TM_Paintings extends TM_Annex
{Twelve paintings. Pointing at one gives its title, as on the plate; pressing it says one line.
What changes in them isn't done here: the picture of the house goes with the stages of the hall, and TM_Haunt sees to the other two.}

string[] Property Say Auto
{One for each painting, and one for those still in their sacking.}

Function Press(int aiKind, int aiExtra, TM_HomePress akIt)
	Debug.Notification(Say[aiExtra])
EndFunction
