Scriptname TM_Display extends Quest
{Somewhere to show things off. Hold anything against a board and let go: it stays as he left it. Forty things at most.}

TM_Home Property H Auto
TM_Main Property Main Auto
Actor Property PlayerRef Auto
ObjectReference[] Property Boards Auto
{Six boards, then the long shelf.}
float[] Property HalfWide Auto
float[] Property Low Auto
float[] Property High Auto
float[] Property FaceX Auto
{Which way each board looks.}
float[] Property FaceY Auto
Message Property ShelfMenu Auto
Sound Property SndPeg Auto

ObjectReference[] Things
float[] PX
float[] PY
float[] PZ
float[] AX
float[] AY
float[] AZ
int[] NextPeg
; what hangs here is put away for the length of a raid
bool Away = False
; let go of a moment ago: two hands, two things
ObjectReference[] Fresh

Function Setup()
	If !Things
		Things = new ObjectReference[40]
		PX = new float[40]
		PY = new float[40]
		PZ = new float[40]
		AX = new float[40]
		AY = new float[40]
		AZ = new float[40]
		NextPeg = new int[8]
	EndIf
	If !Fresh
		Fresh = new ObjectReference[4]
	EndIf
EndFunction

int Function Many()
	Setup()
	int n = 0
	int i = 0
	While i < 40
		If Things[i]
			n += 1
		EndIf
		i += 1
	EndWhile
	Return n
EndFunction

; Is this point in front of one of the boards, and close to it? Which one, or -1.
int Function Against(float afX, float afY, float afZ)
	int i = 0
	While i < Boards.Length
		float dx = afX - Boards[i].GetPositionX()
		float dy = afY - Boards[i].GetPositionY()
		float out = dx * FaceX[i] + dy * FaceY[i]
		float along = dx * FaceY[i] - dy * FaceX[i]
		If out > -6.0 && out < 34.0 && Math.abs(along) < HalfWide[i] && afZ > Low[i] && afZ < High[i]
			If i == 0 || i == 6 || (i == 1 && H.Room[1] == 2) || (i > 1 && i < 6 && H.Room[5] > 0)
				Return i
			EndIf
		EndIf
		i += 1
	EndWhile
	Return -1
EndFunction

; Something was let go of. A third of a second later, if it is against a board, it is part of the wall.
Function Let(ObjectReference akRef)
	Setup()
	int n = Fresh.Find(None)
	If n >= 0 && Against(akRef.GetPositionX(), akRef.GetPositionY(), akRef.GetPositionZ()) >= 0
		; hold it where the hand left it
		Fresh[n] = akRef
		akRef.SetMotionType(4)
		RegisterForSingleUpdate(0.33)
	Else
		Forget(akRef)
	EndIf
EndFunction

Event OnUpdate()
	int i = 0
	While Fresh && i < Fresh.Length
		ObjectReference it = Fresh[i]
		If it
			Fresh[i] = None
			If !Dropped(it)
				; nobody holds it up after all
				it.SetMotionType(1)
			EndIf
		EndIf
		i += 1
	EndWhile
EndEvent

bool Function Dropped(ObjectReference akRef)
	Setup()
	If !akRef || !H.InWing() || H.Sw.Shut
		Return False
	EndIf
	int b = Against(akRef.GetPositionX(), akRef.GetPositionY(), akRef.GetPositionZ())
	If b < 0
		Forget(akRef)
		Return False
	EndIf
	Return Keep(akRef)
EndFunction

; Taken down again by hand.
Function Grabbed(ObjectReference akRef)
	Setup()
	int n = Fresh.Find(akRef)
	If n >= 0
		Fresh[n] = None
	EndIf
	If Things.Find(akRef) >= 0
		Forget(akRef)
		akRef.SetMotionType(1)
	EndIf
EndFunction

Function Forget(ObjectReference akRef)
	If !Things
		Return
	EndIf
	int i = Things.Find(akRef)
	If i >= 0
		Things[i] = None
	EndIf
EndFunction

bool Function Keep(ObjectReference akRef)
	int i = Things.Find(akRef)
	If i < 0
		i = Free()
	EndIf
	If i < 0
		Debug.Notification("Forty is a collection. Forty-one is a problem.")
		Return False
	EndIf
	; still first, so it can't swing away while it is being written down
	akRef.SetMotionType(4)
	Things[i] = akRef
	PX[i] = akRef.GetPositionX()
	PY[i] = akRef.GetPositionY()
	PZ[i] = akRef.GetPositionZ()
	AX[i] = akRef.GetAngleX()
	AY[i] = akRef.GetAngleY()
	AZ[i] = akRef.GetAngleZ()
	SndPeg.Play(akRef)
	Main.Hands.Tick()
	Return True
EndFunction

int Function Free()
	int i = 0
	While i < 40
		If !Things[i] || Gone(Things[i])
			Return i
		EndIf
		i += 1
	EndWhile
	Return -1
EndFunction

bool Function Gone(ObjectReference akRef)
	Return akRef.IsDeleted() || akRef.IsDisabled() || akRef.GetParentCell() != Boards[0].GetParentCell()
EndFunction

bool Function Holds(ObjectReference akIt)
	Return Things.Find(akIt) >= 0
EndFunction

; Motion isn't saved, so on every load and every homecoming each thing is put back as it was left.
Function Pin()
	Setup()
	int i = 0
	If Away
		; the night is over: out with all of it again
		While i < 40
			If Things[i] && Things[i].IsDisabled() && !Things[i].IsDeleted()
				; the one that waits: the next question is whether it is there
				Things[i].Enable()
			EndIf
			i += 1
		EndWhile
		Away = False
		i = 0
	EndIf
	While i < 40
		; his hand may take it down while this goes on: asked again before each thing is touched
		ObjectReference it = Things[i]
		If it
			If Gone(it)
				Form what = it.GetBaseObject()
				If what && PlayerRef.GetItemCount(what) == 0
					Debug.Notification("Something is missing from the wall: " + what.GetName() + ". You didn't take it, and nobody here did.")
				EndIf
				Forget(it)
			ElseIf Things[i] == it
				it.SetMotionType(4)
				If Math.abs(it.GetPositionX() - PX[i]) + Math.abs(it.GetPositionY() - PY[i]) + Math.abs(it.GetPositionZ() - PZ[i]) > 0.5 && Things[i] == it
					it.SetPosition(PX[i], PY[i], PZ[i])
					it.SetAngle(AX[i], AY[i], AZ[i])
				EndIf
				If Things[i] != it
					; it was taken in that very moment, and is his
					it.SetMotionType(1)
				EndIf
			EndIf
		EndIf
		i += 1
	EndWhile
EndFunction

; The walls stay up when the bell goes. What hangs on them is put away for the night, so that nobody can take it down in a fight.
; The house is bolted by then, and it all hangs there again before he can see it.
Function Bell()
	Setup()
	Away = True
	int i = 0
	While i < 40
		If Things[i] && !Gone(Things[i])
			Things[i].DisableNoWait()
		EndIf
		i += 1
	EndWhile
EndFunction

; ---------------------------------------------------------------- without hands: press the board

Function Hang(int aiBoard)
	Setup()
	Form what = PlayerRef.GetEquippedWeapon(False)
	If !what
		what = PlayerRef.GetEquippedShield()
	EndIf
	If !what
		Debug.Notification("Pegs, brackets, and room. Hold something up to it.")
		Return
	EndIf
	Put(what, aiBoard)
EndFunction

Function Put(Form akWhat, int aiBoard)
	If Free() < 0
		Debug.Notification("Forty is a collection. Forty-one is a problem.")
		Return
	EndIf
	If PlayerRef.GetItemCount(akWhat) > 1
		; the game would choose which, and it might be the wrong one
		Debug.Notification("You carry more than one of those. Hang it with your own hand, or leave the others in a chest first.")
		Return
	EndIf
	PlayerRef.UnequipItem(akWhat, False, True)
	ObjectReference it = PlayerRef.DropObject(akWhat, 1)
	If !it && PlayerRef.GetItemCount(akWhat) == 0
		; a thing with a story of its own comes out of the pack without a word. It lies there all the same
		it = Game.FindClosestReferenceOfTypeFromRef(akWhat, PlayerRef, 300.0)
		If !it || Things.Find(it) >= 0 || it.IsDisabled()
			Debug.Notification("It lies at your feet. Hang it with your own hand.")
			Return
		EndIf
	ElseIf !it
		Debug.Notification("That one stays in your pack.")
		Return
	EndIf
	it.SetMotionType(4)
	int n = NextPeg[aiBoard]
	NextPeg[aiBoard] = n + 1
	int across = (HalfWide[aiBoard] / 22.0) as int
	If across < 1
		across = 1
	EndIf
	float along = ((n % (across * 2)) - across + 0.5) * 21.0
	float z = High[aiBoard] - 26.0 - ((n / (across * 2)) % 3) * 30.0
	If z < Low[aiBoard] + 6.0
		z = Low[aiBoard] + 6.0
	EndIf
	If aiBoard == 6
		; on the shelf, not in it: side by side, lying down
		along = ((n % 6) - 2.5) * 26.0
		it.SetPosition(Boards[6].GetPositionX() + FaceY[6] * along + FaceX[6] * 12.0, Boards[6].GetPositionY() - FaceX[6] * along + FaceY[6] * 12.0, Low[6] + 4.0)
		it.SetAngle(0.0, 0.0, Boards[6].GetAngleZ() + 90.0)
		Keep(it)
		Return
	EndIf
	it.SetPosition(Boards[aiBoard].GetPositionX() + FaceY[aiBoard] * along + FaceX[aiBoard] * 7.0, Boards[aiBoard].GetPositionY() - FaceX[aiBoard] * along + FaceY[aiBoard] * 7.0, z)
	it.SetAngle(0.0, 90.0, Boards[aiBoard].GetAngleZ())
	Keep(it)
EndFunction

; The long shelf takes whatever is in his hands, too. It has a lip, so nothing rolls.
Function Shelve()
	If ShelfMenu.Show() == 0
		Hang(6)
	EndIf
EndFunction
