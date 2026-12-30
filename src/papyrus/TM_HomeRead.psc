Scriptname TM_HomeRead extends ObjectReference
{On the papers that change something by being read.}

TM_Home Property H Auto
int Property Which Auto
{0 the slip, 1 the letter on the pillow, 2 a stone chip, 3 the last paper}

Event OnRead()
	H.Read(Which)
EndEvent
