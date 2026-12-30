Scriptname TM_Courtesy extends ActiveMagicEffect
{Professional courtesy. Lands on one ordinary draugr near the Warden, lasts a few seconds, and takes itself off again.
It never touches factions, so there is nothing to clean up.}

Actor Property PlayerRef Auto
Sound Property Creak Auto
Actor Him
int Step

Event OnEffectStart(Actor akTarget, Actor akCaster)
	If !akTarget || akTarget.GetActorBase().IsUnique() || akTarget.IsDead()
		Dispel()
		Return
	EndIf
	Him = akTarget
	If Him.GetCombatTarget() == PlayerRef
		Him.StopCombat()
	EndIf
	; some of them nod, the way one does
	If Utility.RandomInt(0, 2) == 0 && Him.GetDistance(PlayerRef) < 900.0
		Him.SetLookAt(PlayerRef)
		Step = 1
		RegisterForSingleUpdate(1.6)
	EndIf
EndEvent

Event OnUpdate()
	If Him && Step == 1
		Step = 2
		Creak.Play(Him)
		Him.ClearLookAt()
	EndIf
EndEvent

Event OnEffectFinish(Actor akTarget, Actor akCaster)
	If Him
		Him.ClearLookAt()
	EndIf
EndEvent
