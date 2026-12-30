Scriptname TM_Bath extends TM_Annex
{The bathhouse. He can walk into the water, the hot and the cold. Whoever stays in it a while, in peace, comes out a little better than he went in.}

Spell Property Warm Auto
Spell Property Cold Auto
{One or the other, never both, never twice over. Each ends by itself.}
Sound Property SndStep Auto
ObjectReference Property Chair Auto
{The bench under the water.}
float[] Property Hot Auto
float[] Property Chill Auto
{Where each water lies: west, east, south, north.}
float Property Level Auto
{How high the water stands. His feet have to be under it.}
float Property Rest = 8.0 AutoReadOnly
float Property Beat = 0.5 AutoReadOnly

; 0 dry, 1 the hot one, 2 the cold one
int In = 0
float Rested = 0.0
; he has had what this water gives, for this time in it
bool Had = False
bool Near = False
float LastX = 0.0
float LastY = 0.0

; Also after loading a game: whatever was running is begun again by the next Tick.
Function Enter()
	Quiet()
EndFunction

Function Leave()
	Quiet()
EndFunction

Function Bell()
	Quiet()
EndFunction

Function Quiet()
	Near = False
	UnregisterForUpdate()
	Dry()
EndFunction

Function Dry()
	In = 0
	Rested = 0.0
	Had = False
EndFunction

; Is it quiet enough for a bath?
bool Function Open()
	Return H.Castle.Stage > 0 && !H.Sw.Shut && H.Night.Phase == 0
EndFunction

; Every second or two, from the house. It only looks whether he is anywhere near; closer than that he is looked after twice a second.
Function Tick(float afDt)
	Actor him = H.PlayerRef
	float x = him.GetPositionX()
	float y = him.GetPositionY()
	bool close = Open() && x > Chill[0] - 200.0 && x < Hot[1] + 200.0 && y > Chill[2] - 200.0 && y < Hot[3] + 300.0
	If close && !Near
		Near = True
		RegisterForSingleUpdate(Beat)
	ElseIf !close && Near
		Quiet()
	EndIf
EndFunction

Event OnUpdate()
	If !Near
		Return
	EndIf
	If !Open()
		Quiet()
		Return
	EndIf
	Look()
	If Near
		RegisterForSingleUpdate(Beat)
	EndIf
EndEvent

int Function Which()
	Actor him = H.PlayerRef
	If him.GetPositionZ() > Level || him.GetPositionZ() < Level - 140.0
		Return 0
	EndIf
	float x = him.GetPositionX()
	float y = him.GetPositionY()
	If x > Hot[0] && x < Hot[1] && y > Hot[2] && y < Hot[3]
		Return 1
	ElseIf x > Chill[0] && x < Chill[1] && y > Chill[2] && y < Chill[3]
		Return 2
	EndIf
	Return 0
EndFunction

Function Look()
	Actor him = H.PlayerRef
	int now = Which()
	If now != In
		Dry()
		In = now
	EndIf
	If now == 0
		Return
	EndIf
	; the water moves when he does
	float dx = him.GetPositionX() - LastX
	float dy = him.GetPositionY() - LastY
	If dx * dx + dy * dy > 900.0
		LastX = him.GetPositionX()
		LastY = him.GetPositionY()
		SndStep.Play(him)
	EndIf
	If him.IsInCombat()
		Rested = 0.0
	ElseIf !Had && him.GetPositionZ() < Level - 16.0
		; further in than the first step
		Rested += Beat
		If Rested >= Rest
			Had = True
			Give(now)
		EndIf
	EndIf
EndFunction

Function Give(int aiWhich)
	Actor him = H.PlayerRef
	him.DispelSpell(Warm)
	him.DispelSpell(Cold)
	If aiWhich == 1
		Warm.Cast(him, him)
		Debug.Notification("Warm to the bone. It will keep for a while.")
	Else
		Cold.Cast(him, him)
		Debug.Notification("Cold, and very much awake.")
	EndIf
	H.Main.Hands.Tick()
EndFunction

; 1: the towel on the kerb. He sits down in the water below it.
Function Press(int aiKind, int aiExtra, TM_HomePress akIt)
	If aiKind == 1 && Open()
		akIt.Target.Activate(H.PlayerRef)
	EndIf
EndFunction

int Function Check()
	If Hot.Length != 4 || Chill.Length != 4 || Chair == None
		Return 1
	EndIf
	Return 0
EndFunction
