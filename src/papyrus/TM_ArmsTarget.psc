Scriptname TM_ArmsTarget extends ObjectReference
{A coil of straw on three legs. A dull thud, a shiver, and one more on the board. What sticks in it is the game's affair.}

TM_Arms Property Arms Auto
int Property Number Auto
{Near, far, farthest.}
Sound Property SndHit Auto
float Property HomeX Auto
float Property HomeY Auto
float Property HomeZ Auto
float Property Turn Auto
float Property BackX Auto
{Which way the arrows go.}
float Property BackY Auto
float[] Property Shiver Auto
{How far off its place, one after the other. The last is nought.}

int Step = -1

Event OnHit(ObjectReference akAggressor, Form akSource, Projectile akProjectile, bool abPowerAttack, bool abSneakAttack, bool abBashAttack, bool abHitBlocked)
	Arms.Guard.Struck(3 + Number, akAggressor)
	If Step >= 0
		Return
	EndIf
	Step = 0
	SndHit.Play(Self)
	Move()
	Arms.Hit(Number)
EndEvent

Event OnUpdate()
	If Step >= 0
		Step += 1
		If Step >= Shiver.Length
			Step = -1
		Else
			Move()
		EndIf
	EndIf
EndEvent

Function Move()
	float o = Shiver[Step]
	TranslateTo(HomeX + BackX * o, HomeY + BackY * o, HomeZ, 0.0, 0.0, Turn + o * 0.6, 9.0, 0.0)
	RegisterForSingleUpdate(0.25)
EndFunction

Function Rest()
	UnregisterForUpdate()
	Step = -1
	If Math.abs(GetPositionX() - HomeX) + Math.abs(GetPositionY() - HomeY) > 0.05
		StopTranslation()
		SetPosition(HomeX, HomeY, HomeZ)
		SetAngle(0.0, 0.0, Turn)
	EndIf
EndFunction
