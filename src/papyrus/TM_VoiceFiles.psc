Scriptname TM_VoiceFiles Hidden
{Which lines have a voice, and how long each of them really takes. This one says: none.
tools/voice.py writes another one of the same name into the folder with the voices, and that one wins while the folder is switched on.
Take the folder away and this one is back: every line is silent again, as it always was.}

; How many lines have a voice.
int Function Lines() Global
	Return 0
EndFunction

; How many of the far-off whispers were made with words in them.
int Function Whispers() Global
	Return 0
EndFunction

; One entry for each line that has a voice: |its number=its seconds. The number is the topic's own, without the place of the plugin in the load order.
; In sixteen drawers, by half the number, so that no text gets long.
string Function List(int aiDrawer) Global
	If aiDrawer == 0
		Return ""
	ElseIf aiDrawer == 1
		Return ""
	ElseIf aiDrawer == 2
		Return ""
	ElseIf aiDrawer == 3
		Return ""
	ElseIf aiDrawer == 4
		Return ""
	ElseIf aiDrawer == 5
		Return ""
	ElseIf aiDrawer == 6
		Return ""
	ElseIf aiDrawer == 7
		Return ""
	ElseIf aiDrawer == 8
		Return ""
	ElseIf aiDrawer == 9
		Return ""
	ElseIf aiDrawer == 10
		Return ""
	ElseIf aiDrawer == 11
		Return ""
	ElseIf aiDrawer == 12
		Return ""
	ElseIf aiDrawer == 13
		Return ""
	ElseIf aiDrawer == 14
		Return ""
	ElseIf aiDrawer == 15
		Return ""
	EndIf
	Return ""
EndFunction
