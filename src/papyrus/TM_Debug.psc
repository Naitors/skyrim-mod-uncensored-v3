Scriptname TM_Debug extends ActiveMagicEffect
{For bug reports. The power is only ever given by a console command.}

TM_Main Property Main Auto
TM_Night Property Night Auto
Message Property Menu Auto
{0 state, 1 next night, 2 light all, 3 put out all but one, 4 end the night, 5 win the night, 6 next stage of the tale, 7 come here, 8 nothing, 9 the house}

Event OnEffectStart(Actor akTarget, Actor akCaster)
	int b = Menu.Show()
	If b == 0
		Main.Health.Check()
		Main.Health.Report()
	ElseIf b == 1
		If Main.Stage < 40
			Main.SetTale(40)
		EndIf
		Night.Chain()
	ElseIf b == 2
		Main.Everyone(7)
	ElseIf b == 3
		Main.Everyone(1)
	ElseIf b == 4
		Night.Gutter()
	ElseIf b == 5
		Night.SendAllHome()
	ElseIf b == 6
		Main.Skip()
	ElseIf b == 7
		Main.HandLetter()
		Main.ReturnSpot.MoveTo(Main.PlayerRef)
		Main.Walk.Go(Main.Arrive, 1)
	ElseIf b == 9
		TM_Home h = TM_Home.Get()
		If h
			h.Bug()
		EndIf
	EndIf
EndEvent
