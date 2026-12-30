Scriptname TM_Things extends Quest
{Keeps track of the few objects that matter, so none of them can ever be lost for good.
0 blade hub, 1 spear crank, 2 dart bellows, 3 oil jar, 4 gate weight, 5 the Thane's skull, 6 the good cup, 7 a bowl of soup}

TM_Main Property Main Auto
TM_Night Property Night Auto
Actor Property PlayerRef Auto
MiscObject[] Property Items Auto
ObjectReference[] Property Homes Auto
TM_Socket[] Property Sockets Auto
ObjectReference Property PlinthSpot Auto
ObjectReference Property CupSpot Auto
ObjectReference Property BowlSpot Auto
ObjectReference Property SkullShown Auto
ObjectReference Property CupShown Auto
ObjectReference Property BowlShown Auto
Message Property PartMenu Auto
{Buttons 0 to 4 are the parts, each shown only if it is carried. Button 5 is "Nothing".}
Sound Property SetDownSound Auto

ObjectReference[] Refs
int[] Place
bool Working = False
float WorkingAt
; Place: 0 not in play, 1 lying somewhere in the barrow, 2 in the Warden's pack (or was), 3 set where it belongs

Function Setup()
	If !Refs
		Refs = new ObjectReference[8]
		Place = new int[8]
	EndIf
EndFunction

; One pair of hands. True if something is already being set down this very moment.
bool Function Taken()
	float now = Utility.GetCurrentRealTime()
	If Working && now >= WorkingAt && now - WorkingAt < 4.0
		Return True
	EndIf
	Working = True
	WorkingAt = now
	Return False
EndFunction

Function Free()
	Working = False
EndFunction

; Each part exists once. If two things happened at once and there are two of something, keep the one that is set.
Function OnlyOne()
	int i = 0
	While i < 5
		bool found = False
		int s = 0
		While s < Sockets.Length
			If Sockets[s].Part == i
				If found
					Sockets[s].Clear()
				EndIf
				found = True
			EndIf
			s += 1
		EndWhile
		If found && (Place[i] != 3 || PlayerRef.GetItemCount(Items[i]) > 0)
			Remove(i)
			Place[i] = 3
		EndIf
		i += 1
	EndWhile
EndFunction

int Function PlaceOf(int i)
	Setup()
	If Place[i] == 1 && PlayerRef.GetItemCount(Items[i]) > 0
		Place[i] = 2
		Refs[i] = None
	EndIf
	Return Place[i]
EndFunction

; Bring a thing back to its shelf, wherever it has got to.
Function PutHome(int i)
	Setup()
	Remove(i)
	Refs[i] = Homes[i].PlaceAtMe(Items[i])
	Place[i] = 1
EndFunction

Function Remove(int i)
	Setup()
	int n = PlayerRef.GetItemCount(Items[i])
	If n > 0
		PlayerRef.RemoveItem(Items[i], n, True)
	EndIf
	; let go of the name first: a load can bring a second one through here before the first is done
	ObjectReference gone = Refs[i]
	Refs[i] = None
	If gone
		gone.DisableNoWait()
		gone.Delete()
	EndIf
	Place[i] = 0
EndFunction

; The thing has gone into a socket, onto a plinth, onto a ledge.
Function Spend(int i)
	Remove(i)
	Place[i] = 3
	Main.Hands.Thump()
EndFunction

Function Give(int i)
	Remove(i)
	PlayerRef.AddItem(Items[i], 1, True)
	Place[i] = 2
EndFunction

bool Function Carried(int i)
	Setup()
	If PlayerRef.GetItemCount(Items[i]) > 0
		Return True
	EndIf
	; held in a hand, or left within reach
	Return Place[i] == 1 && Refs[i] && PlayerRef.GetDistance(Refs[i]) < 90.0 && i != 5
EndFunction

; -1 nothing to set, -2 changed his mind, otherwise the part
int Function ChoosePart()
	int found = -1
	int n = 0
	int i = 0
	While i < 5
		If PlayerRef.GetItemCount(Items[i]) > 0
			found = i
			n += 1
		EndIf
		i += 1
	EndWhile
	If n == 0
		i = 0
		While i < 5 && found < 0
			If Carried(i)
				found = i
			EndIf
			i += 1
		EndWhile
		Return found
	ElseIf n == 1
		Return found
	EndIf
	int b = PartMenu.Show()
	If b < 0 || b > 4 || PlayerRef.GetItemCount(Items[b]) == 0
		Return -2
	EndIf
	Return b
EndFunction

; Before each night: this many parts exist. Missing ones turn up on the shelf.
Function Stock(int aiHowMany)
	Setup()
	OnlyOne()
	int i = 0
	While i < 5
		If i < aiHowMany
			If PlaceOf(i) == 0 || Strayed(i)
				PutHome(i)
			EndIf
		ElseIf PlaceOf(i) != 0
			Unset(i)
			Remove(i)
		EndIf
		i += 1
	EndWhile
	If PlaceOf(6) == 0 || Strayed(6)
		PutHome(6)
	EndIf
EndFunction

Function Unset(int i)
	int s = 0
	While s < Sockets.Length
		If Sockets[s].Part == i
			Sockets[s].Clear()
		EndIf
		s += 1
	EndWhile
EndFunction

; Lost: not carried, not set, and either gone or somewhere silly.
bool Function Strayed(int i)
	int p = PlaceOf(i)
	If p == 1
		Return !Refs[i] || Refs[i].IsDeleted() || Refs[i].IsDisabled() || Refs[i].GetPositionZ() < -40.0 || Refs[i].GetParentCell() != Homes[i].GetParentCell()
	ElseIf p == 2
		Return PlayerRef.GetItemCount(Items[i]) == 0
	ElseIf p == 3 && i < 5
		int s = 0
		While s < Sockets.Length
			If Sockets[s].Part == i
				Return False
			EndIf
			s += 1
		EndWhile
		Return True
	EndIf
	Return False
EndFunction

; Something was let go of in mid air. If it is close to where it belongs, it goes there.
bool Function TrySnap(ObjectReference akRef)
	If !akRef || Taken()
		Return False
	EndIf
	bool done = Snap(akRef)
	Free()
	Return done
EndFunction

bool Function Snap(ObjectReference akRef)
	Form b = akRef.GetBaseObject()
	int i = 0
	While i < 8
		If b == Items[i]
			If i < 5
				int s = 0
				While s < Sockets.Length
					If akRef.GetDistance(Sockets[s]) < 95.0 && Above(akRef, Sockets[s].GetPositionX(), Sockets[s].GetPositionY(), 45.0) && Sockets[s].Part < 0 && !Sockets[s].Firing
						Adopt(i, akRef)
						Spend(i)
						Sockets[s].SetPart(i, True)
						Return True
					EndIf
					s += 1
				EndWhile
			ElseIf i == 5 && Above(akRef, PlinthSpot.GetPositionX(), PlinthSpot.GetPositionY(), 45.0)
				Adopt(i, akRef)
				Main.SkullBack()
				Return True
			ElseIf i == 6 && Above(akRef, CupSpot.GetPositionX(), CupSpot.GetPositionY(), 45.0)
				Adopt(i, akRef)
				Main.SetBait()
				Return True
			ElseIf i == 7 && Above(akRef, BowlSpot.GetPositionX(), BowlSpot.GetPositionY(), 45.0)
				Adopt(i, akRef)
				Main.SetSoup()
				Return True
			EndIf
			Return False
		EndIf
		i += 1
	EndWhile
	Return False
EndFunction

Function Adopt(int i, ObjectReference akRef)
	ObjectReference old = Refs[i]
	If old != akRef
		Refs[i] = akRef
		If old
			old.DisableNoWait()
			old.Delete()
		EndIf
	EndIf
EndFunction

bool Function Above(ObjectReference akRef, float afX, float afY, float afReach)
	Return Math.abs(akRef.GetPositionX() - afX) < afReach && Math.abs(akRef.GetPositionY() - afY) < afReach && akRef.GetPositionZ() > 25.0
EndFunction

; Morning: if he is whole, his head is on him and nowhere else.
Function SkullTidy()
	If PlaceOf(5) != 0
		SkullShown.DisableNoWait()
		Remove(5)
	EndIf
EndFunction

; The Thane's head: out on the bench until someone does something about it.
Function SkullLoose()
	SkullShown.DisableNoWait()
	PutHome(5)
EndFunction

Function SkullSet()
	Spend(5)
	SkullShown.EnableNoWait()
	SetDownSound.Play(SkullShown)
EndFunction

Function SkullWorn()
	SkullShown.DisableNoWait()
	Remove(5)
EndFunction
