Scriptname TM_ArmsDummy extends ObjectReference
{Straw and sacking on a post. Hit it and it leans away from him, comes back and settles: always away, never toward him.
It is a thing and not a person, so nobody learns anything from beating it.}

TM_Arms Property Arms Auto
int Property Number Auto
{Left, middle, right.}
Sound Property SndHit Auto
float Property HomeX Auto
float Property HomeY Auto
float Property HomeZ Auto
float[] Property Lean Auto
{How far over, in degrees, one after the other. The last is nought.}

float UX = 0.0
float UY = 0.0
int Step = -1

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked)
	Arms.Guard.Struck(Number, akAggressor)
	If Step >= 0 || !akAggressor
		; still moving from the last one
		Return
	EndIf
	Step = 0
	float dx = HomeX - akAggressor.GetPositionX()
	float dy = HomeY - akAggressor.GetPositionY()
	float d = Math.sqrt(dx * dx + dy * dy)
	If d < 1.0
		d = 1.0
	EndIf
	UX = dx / d
	UY = dy / d
	SndHit.Play(Self)
	Sway()
EndEvent

Event OnUpdate()
	If Step >= 0
		Step += 1
		If Step >= Lean.Length
			Step = -1
		Else
			Sway()
		EndIf
	EndIf
EndEvent

; A finger's breadth along the floor with it, hidden in the sandbags: the lean is spread over the way.
Function Sway()
	float a = Lean[Step]
	float o = a * 0.16
	TranslateTo(HomeX + UX * o, HomeY + UY * o, HomeZ, a * UY, 0.0 - a * UX, 0.0, 3.2, 0.0)
	RegisterForSingleUpdate(0.45)
EndFunction

Function Rest()
	UnregisterForUpdate()
	Step = -1
	If Math.abs(GetPositionX() - HomeX) + Math.abs(GetPositionY() - HomeY) > 0.05 || Math.abs(GetAngleX()) + Math.abs(GetAngleY()) > 0.1
		StopTranslation()
		SetPosition(HomeX, HomeY, HomeZ)
		SetAngle(0.0, 0.0, 0.0)
	EndIf
EndFunction
