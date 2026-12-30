Scriptname TM_Hands extends Quest
{Real fingers and a real flame, when the headset's hands can be read. Everything here has a point-and-press twin that
works without it. Four looks a second, only inside the barrow, and only near a candle.}

TM_Main Property Main Auto
TM_Night Property Night Auto
Actor Property PlayerRef Auto
Light Property WardensCandle Auto
MiscObject[] Property Items Auto
float Property PinchReach = 9.0 Auto
float Property LightReach = 13.0 Auto
float Property TipHigh = 14.0 Auto

bool Property HasHiggs = False Auto Hidden
bool Property HasPlanck = False Auto Hidden
bool Running = False
bool HandsReal = False
int Holds
int HoldOn
float Quiet
float LX
float LY
float LZ
float RX
float RY
float RZ

Function Begin()
	Detect()
	Running = True
	RegisterForSingleUpdate(0.5)
EndFunction

Function End()
	Running = False
	UnregisterForUpdate()
EndFunction

; Which layers are here today. Asked again on every load, because the answer can change.
Function Detect()
	HasHiggs = SKSE.GetPluginVersion("HIGGS") > 0
	HasPlanck = SKSE.GetPluginVersion("PLANCK") > 0
	If HasHiggs
		HookHiggs()
	EndIf
	If HasPlanck
		Spare()
	EndIf
	Debug.Trace("[TALLOW] hands: higgs " + HasHiggs + ", planck " + HasPlanck)
EndFunction

Function HookHiggs()
	HiggsVR.RegisterForDropEvent(Self)
	HiggsVR.RegisterForGrabEvent(Self)
EndFunction

; Patting, bumping or leaning on the staff is not an incident.
Function Spare()
	int i = 0
	While i < 7
		Actor who = Night.Staff[i].GetActorReference()
		If who
			PLANCK.AddAggressionIgnoredActor(who)
			PLANCK.AddRagdollCollisionIgnoredActor(who)
		EndIf
		i += 1
	EndWhile
	SpareOne(Night.Visitor.GetActorReference())
	SpareOne(Night.OldMan.GetActorReference())
	SpareOne(Night.Lord.GetActorReference())
EndFunction

Function SpareOne(Actor akWho)
	If akWho
		PLANCK.AddIgnoredActor(akWho)
	EndIf
EndFunction

; HIGGS calls this by name. (An event and a function are the same thing once compiled.)
Function OnObjectDropped(ObjectReference akRef, bool abLeft)
	If Running && akRef && !Main.Things.TrySnap(akRef)
		TM_Home h = TM_Home.Get()
		If h && h.InWing()
			h.Wall.Let(akRef)
		EndIf
	EndIf
EndFunction

; And this, when something is picked up.
Function OnObjectGrabbed(ObjectReference akRef, bool abLeft)
	If Running && akRef
		TM_Home h = TM_Home.Get()
		If h && h.InWing()
			h.Wall.Grabbed(akRef)
		EndIf
	EndIf
EndFunction

; A small tick, and a soft thump. Vanilla's own rumble call; harmless where it does nothing.
Function Tick()
	Game.ShakeController(0.25, 0.25, 0.08)
EndFunction

Function Thump()
	Game.ShakeController(0.6, 0.6, 0.22)
EndFunction

Event OnUpdate()
	If !Running
		Return
	EndIf
	float next = 0.5
	int n = CandleAtHand()
	If n > 0
		next = 0.25
		ReadHands()
		If HandsReal
			Feel(n)
		EndIf
	Else
		Holds = 0
		HoldOn = 0
	EndIf
	RegisterForSingleUpdate(next)
EndEvent

; The candle within arm's reach, or 0.
int Function CandleAtHand()
	float px = PlayerRef.GetPositionX()
	float py = PlayerRef.GetPositionY()
	int i = 0
	While i < 9
		If Math.abs(Main.CandleX[i] - px) < 115.0 && Math.abs(Main.CandleY[i] - py) < 115.0
			Return i + 1
		EndIf
		i += 1
	EndWhile
	Return 0
EndFunction

Function ReadHands()
	; the hands the headset moves. If a body mod has moved them to the other skeleton, look there.
	bool first = NetImmerse.HasNode(PlayerRef, "NPC R Hand [RHnd]", True)
	RX = NetImmerse.GetNodeWorldPositionX(PlayerRef, "NPC R Hand [RHnd]", first)
	RY = NetImmerse.GetNodeWorldPositionY(PlayerRef, "NPC R Hand [RHnd]", first)
	RZ = NetImmerse.GetNodeWorldPositionZ(PlayerRef, "NPC R Hand [RHnd]", first)
	LX = NetImmerse.GetNodeWorldPositionX(PlayerRef, "NPC L Hand [LHnd]", first)
	LY = NetImmerse.GetNodeWorldPositionY(PlayerRef, "NPC L Hand [LHnd]", first)
	LZ = NetImmerse.GetNodeWorldPositionZ(PlayerRef, "NPC L Hand [LHnd]", first)
	HandsReal = RX != 0.0 || RY != 0.0 || LX != 0.0
EndFunction

float Function Gap(float afX, float afY, float afZ, int aiCandle)
	float dx = afX - Main.CandleX[aiCandle - 1]
	float dy = afY - Main.CandleY[aiCandle - 1]
	float dz = afZ - Main.CandleZ[aiCandle - 1]
	Return Math.sqrt(dx * dx + dy * dy + dz * dz)
EndFunction

Function Feel(int aiCandle)
	If Quiet > 0.0
		Quiet -= 0.25
		Return
	EndIf
	TM_Candle c = Main.Candles[aiCandle - 1]
	bool flame = Main.HoldingCandle()
	If flame && Gap(LX, LY, LZ + TipHigh, aiCandle) < LightReach
		If !c.Lit
			c.Touch()
			Quiet = 1.0
			Holds = 0
			Return
		EndIf
		; held to a flame, and held still
		If HoldOn != aiCandle
			HoldOn = aiCandle
			Holds = 0
		EndIf
		Holds += 1
		If Holds >= 5
			Holds = 0
			Quiet = 1.5
			Main.WalkFrom(c)
		EndIf
		Return
	EndIf
	float fingers = Gap(RX, RY, RZ, aiCandle)
	If !flame
		float other = Gap(LX, LY, LZ, aiCandle)
		If other < fingers
			fingers = other
		EndIf
	EndIf
	If fingers < PinchReach && (c.Lit || c.Number == 9)
		If HoldOn != -aiCandle
			HoldOn = -aiCandle
			Holds = 0
		EndIf
		Holds += 1
		If Holds >= 2
			Holds = 0
			Quiet = 1.0
			c.Touch()
		EndIf
	Else
		Holds = 0
		HoldOn = 0
	EndIf
EndFunction
