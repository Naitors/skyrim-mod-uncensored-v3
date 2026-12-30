Scriptname TM_Touch extends Quest
{Real fingers, on the house side of the curtain: small candles, and people. Four looks a second when there is something in
reach, and none at all when there isn't. Everything here can also be done by pressing.}

TM_Home Property H Auto
TM_Main Property Main Auto
Actor Property PlayerRef Auto
ObjectReference[] Property Candles Auto
float Property WickHigh = 17.4 Auto
float Property PinchReach = 9.0 Auto
float Property HandReach = 15.0 Auto
float Property ShoulderReach = 17.0 Auto
float Property CrownReach = 21.0 Auto

bool Running = False
bool Real = False
float RX
float RY
float RZ
float LX
float LY
float LZ
float LastRX
float LastRY
float LastLX
float LastLY
int Pinch = 0
int PinchOn = -1
int Held = 0
int Still = 0
int Crowned = 0
float Quiet = 0.0
TM_Resident Wants
int WantsVerb = 0
float NearFor = 0.0
bool Asked = False
; where the candles stand, read once: they never move
float[] CX
float[] CY
float[] CZ

Function Begin()
	Running = True
	If !CX
		CX = new float[64]
		CY = new float[64]
		CZ = new float[64]
		int i = 0
		While i < Candles.Length
			CX[i] = Candles[i].GetPositionX()
			CY[i] = Candles[i].GetPositionY()
			CZ[i] = Candles[i].GetPositionZ()
			i += 1
		EndWhile
	EndIf
	RegisterForSingleUpdate(1.0)
EndFunction

Function End()
	Running = False
	UnregisterForUpdate()
EndFunction

; Somebody has asked him for something his hands could do.
Function Want(TM_Resident akWho, int aiVerb)
	Wants = akWho
	WantsVerb = aiVerb
	Held = 0
	Still = 0
	NearFor = 0.0
	Asked = akWho != None
	If Asked && Running
		RegisterForSingleUpdate(0.25)
	EndIf
EndFunction

Event OnUpdate()
	If !Running
		Return
	EndIf
	If !Main.InBarrow() || H.Night.Phase != 0 || !H.InWing()
		RegisterForSingleUpdate(2.5)
		Return
	EndIf
	float next = 0.8
	int c = -1
	TM_Resident who = None
	bool close = False
	If !Asked
		; in the middle of something with somebody there is no need to look who else is near
		c = CandleNear()
		who = H.Folk.Nearest()
		close = who && PlayerRef.GetDistance(who.GetReference()) < 150.0
	EndIf
	If c >= 0 || close || Asked
		next = 0.25
		ReadHands()
		If Asked
			TickVerb()
		ElseIf Real && Quiet <= 0.0
			If c >= 0 && Fingers(c)
				; done
			ElseIf close
				Reach(who)
			EndIf
		EndIf
	EndIf
	If Quiet > 0.0
		Quiet -= next
	EndIf
	RegisterForSingleUpdate(next)
EndEvent

int Function CandleNear()
	float px = PlayerRef.GetPositionX()
	float py = PlayerRef.GetPositionY()
	int i = 0
	While i < Candles.Length
		If Math.abs(CX[i] - px) < 110.0 && Math.abs(CY[i] - py) < 110.0 && H.CandleThere(i)
			Return i
		EndIf
		i += 1
	EndWhile
	Return -1
EndFunction

Function ReadHands()
	bool first = NetImmerse.HasNode(PlayerRef, "NPC R Hand [RHnd]", True)
	RX = NetImmerse.GetNodeWorldPositionX(PlayerRef, "NPC R Hand [RHnd]", first)
	RY = NetImmerse.GetNodeWorldPositionY(PlayerRef, "NPC R Hand [RHnd]", first)
	RZ = NetImmerse.GetNodeWorldPositionZ(PlayerRef, "NPC R Hand [RHnd]", first)
	LX = NetImmerse.GetNodeWorldPositionX(PlayerRef, "NPC L Hand [LHnd]", first)
	LY = NetImmerse.GetNodeWorldPositionY(PlayerRef, "NPC L Hand [LHnd]", first)
	LZ = NetImmerse.GetNodeWorldPositionZ(PlayerRef, "NPC L Hand [LHnd]", first)
	Real = RX != 0.0 || RY != 0.0 || LX != 0.0
EndFunction

float Function Nearer(float afX, float afY, float afZ)
	float a = Math.sqrt((RX - afX) * (RX - afX) + (RY - afY) * (RY - afY) + (RZ - afZ) * (RZ - afZ))
	float b = Math.sqrt((LX - afX) * (LX - afX) + (LY - afY) * (LY - afY) + (LZ - afZ) * (LZ - afZ))
	If b < a
		Return b
	EndIf
	Return a
EndFunction

bool Function Fingers(int i)
	If Nearer(CX[i], CY[i], CZ[i] + WickHigh) < PinchReach
		If PinchOn != i
			PinchOn = i
			Pinch = 0
		EndIf
		Pinch += 1
		If Pinch >= 2
			Pinch = 0
			Quiet = 1.0
			H.TouchCandle(i)
			Return True
		EndIf
	Else
		Pinch = 0
		PinchOn = -1
	EndIf
	Return False
EndFunction

float Function ToNode(Actor akWho, string asNode)
	If !NetImmerse.HasNode(akWho, asNode, False)
		Return 9999.0
	EndIf
	Return Nearer(NetImmerse.GetNodeWorldPositionX(akWho, asNode, False), NetImmerse.GetNodeWorldPositionY(akWho, asNode, False), NetImmerse.GetNodeWorldPositionZ(akWho, asNode, False))
EndFunction

float Function ToHand(Actor akWho)
	float a = ToNode(akWho, "NPC R Hand [RHnd]")
	float b = ToNode(akWho, "NPC L Hand [LHnd]")
	If b < a
		Return b
	EndIf
	Return a
EndFunction

; Near hers for two seconds, and it is taken. A shoulder only wants a touch.
Function Reach(TM_Resident akWho)
	Actor her = akWho.GetActorReference()
	If ToHand(her) < HandReach
		Held += 1
		If Held >= 8
			Held = 0
			Quiet = 3.0
			akWho.Touched(True)
		EndIf
		Return
	EndIf
	Held = 0
	If akWho.Crown && ToNode(her, "NPC Head [Head]") < CrownReach
		Crowned += 1
		If Crowned >= 3
			Crowned = 0
			Quiet = 3.0
			akWho.Snuff(!akWho.Dark)
		EndIf
		Return
	EndIf
	Crowned = 0
	If ToNode(her, "NPC L UpperArm [LUar]") < ShoulderReach || ToNode(her, "NPC R UpperArm [RUar]") < ShoulderReach
		Quiet = 3.0
		akWho.Touched(False)
	EndIf
EndFunction

; What she asked for. If hands can't be read, standing there is enough; pressing her always is.
Function TickVerb()
	If !Wants || Wants.Moment != 2
		Asked = False
		Return
	EndIf
	Actor her = Wants.GetActorReference()
	If PlayerRef.GetDistance(her) > 190.0
		NearFor = 0.0
		Held = 0
		Still = 0
		Return
	EndIf
	NearFor += 0.25
	bool done = False
	If WantsVerb == 0
		If Real
			float moved = Math.abs(RX - LastRX) + Math.abs(RY - LastRY) + Math.abs(LX - LastLX) + Math.abs(LY - LastLY)
			If moved < 9.0
				Still += 1
			Else
				Still = 0
			EndIf
			LastRX = RX
			LastRY = RY
			LastLX = LX
			LastLY = LY
			done = Still >= 12
		Else
			done = NearFor >= 6.0
		EndIf
	ElseIf WantsVerb == 1 && Real
		If ToHand(her) < HandReach
			Held += 1
		Else
			Held = 0
		EndIf
		done = Held >= 8
	ElseIf WantsVerb == 3
		done = NearFor >= 5.0
	ElseIf Real && Wants.Crown
		; seven, one at a time: a pinch every half second for as long as his fingers are among them
		If ToNode(her, "NPC Head [Head]") < CrownReach
			Held += 1
			If Held % 2 == 0
				Main.Candles[0].PinchSound.Play(her)
				Main.Hands.Tick()
			EndIf
		EndIf
		done = Held >= 14
	EndIf
	If done
		TM_Resident who = Wants
		Asked = False
		who.TurnMoment()
	EndIf
EndFunction
