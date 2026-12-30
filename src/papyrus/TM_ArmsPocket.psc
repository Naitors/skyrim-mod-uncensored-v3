Scriptname TM_ArmsPocket extends ReferenceAlias
{Hears what comes into his pack out of the world, so that the armory knows the difference between taken and lost.}

TM_Arms Property Arms Auto

Event OnItemAdded(Form akBaseItem, int aiItemCount, ObjectReference akItemReference, ObjectReference akSourceContainer)
	If !akSourceContainer
		If akItemReference
			; the boards in the hall want to know as well
			Arms.H.Wall.Forget(akItemReference)
		EndIf
		Arms.Took(akBaseItem, akItemReference)
	EndIf
EndEvent
