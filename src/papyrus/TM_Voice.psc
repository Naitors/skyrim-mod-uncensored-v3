Scriptname TM_Voice extends Quest
{Everything anyone says aloud. Subtitles over silence: every line has a silent sound file of the right length, said by a hidden mouth.
If somebody has made voices for them on this PC (tools/voice.py), the speaker says the real file herself, and her lips move if it came with its lips.
Without one, or with voices switched off, all of it is exactly as it was.}

ObjectReference[] Property Speakers Auto
{0 Brother Aldous, 1 the Captain, 2 Hildrun, 3 Hrodgir}
Topic[] Property Lines Auto
int[] Property LineBy Auto
string[] Property LineText Auto
string[] Property Asides Auto
Message[] Property Hints Auto
VoiceType Property Real Auto
{The folder the real voices are in. The silent files are in others, so neither can ever get in the way of the other.}

bool Property On = True Auto Hidden
{The setting. It only means something if there are voices.}
ObjectReference[] Property Mouths Auto Hidden
{Who is saying something real just now, and for how much longer.}
float[] Property Still Auto Hidden
float Property TICK = 0.5 AutoReadOnly
TM_Resident[] Waiting
int[] WaitsFor
bool Woken = False
bool Counting
float Counted
ActorBase[] Bases
VoiceType[] Theirs
bool Traced
float Property SaidAt = -100.0 Auto Hidden
{When somebody last said something that can only be read.}

; 0 to 19 are spoken by somebody. 20 and up are only noticed.
Function Speak(int aiLine, ObjectReference akWhere)
	If aiLine >= 20
		If aiLine - 20 < Asides.Length
			Debug.Notification(Asides[aiLine - 20])
		EndIf
		Return
	EndIf
	If aiLine < 0 || aiLine >= Lines.Length || !akWhere
		Return
	EndIf
	ObjectReference mouth = Speakers[LineBy[aiLine]]
	mouth.MoveTo(akWhere, 0.0, 0.0, 100.0)
	Utter(Lines[aiLine], LineText[aiLine], mouth, akWhere as Actor)
EndFunction

; Every spoken line goes through here. akMouth is already where the speaker is; akBody is the speaker.
; Returns how many seconds of real voice there are to wait for, or 0 if there is only something to read.
float Function Utter(Topic akLine, string asText, ObjectReference akMouth, Actor akBody)
	float left = Speaking(akMouth)
	If left > 0.0
		; nobody is ever cut off, not even by herself
		Debug.Notification(asText)
		Return left
	EndIf
	float long = 0.0
	If On && TM_VoiceFiles.Lines() > 0 && akBody && !akBody.IsDead()
		long = Seconds(akLine)
		left = Speaking(akMouth)
		If left > 0.0
			; she has begun another one while that was looked up
			Debug.Notification(asText)
			Return left
		ElseIf long > 0.0
			Keep(akMouth, long) ; first of all, so that nobody can begin another line on top of this one
			If !Aloud(akLine, akMouth, akBody)
				Forget(akMouth)
				long = 0.0
			EndIf
		EndIf
	EndIf
	If long == 0.0
		akMouth.Say(akLine)
		SaidAt = Utility.GetCurrentRealTime()
	EndIf
	If !Utility.GetINIBool("bGeneralSubtitles:Interface")
		Debug.Notification(asText)
	EndIf
	Return long
EndFunction

; The real file, from her own mouth. For as long as it takes to begin, her voice is ours; then she has her own again, for everything else she says.
; If she isn't there to be seen, the hidden mouth says it for her. False if it can't be done at all.
bool Function Aloud(Topic akLine, ObjectReference akMouth, Actor akBody)
	ActorBase her = akBody.GetActorBase()
	bool can = Lend(her, akBody)
	If !can
		; a borrowed face can hang on a sheet of its own
		her = akBody.GetLeveledActorBase()
		can = Lend(her, akBody)
	EndIf
	If !can && !Traced
		Traced = True
		Debug.Trace("[TALLOW] voices: the game would not lend " + akBody + " another voice, so she keeps to subtitles")
	EndIf
	If can && akBody.Is3DLoaded() && !akBody.IsDisabled() && akBody.IsAIEnabled()
		akBody.Say(akLine)
	ElseIf can
		akMouth.Say(akLine, akBody)
	EndIf
	If can
		her.SetVoiceType(Owns(her, akBody))
	EndIf
	Return can
EndFunction

; Puts our voice in place of hers. If the game won't have it, hers goes straight back.
bool Function Lend(ActorBase akHer, Actor akBody)
	If !akHer
		Return False
	EndIf
	VoiceType own = Owns(akHer, akBody)
	If !own
		; nobody could give it back to her
		Return False
	EndIf
	akHer.SetVoiceType(Real)
	If akBody.GetVoiceType() == Real
		Return True
	EndIf
	akHer.SetVoiceType(own)
	Return False
EndFunction

; Whose voice is whose, written down the first time, so that two lines at once can never leave anybody with the wrong one.
VoiceType Function Owns(ActorBase akHer, Actor akBody)
	If !Bases
		Bases = new ActorBase[64]
		Theirs = new VoiceType[64]
	EndIf
	int i = Bases.Find(akHer)
	If i >= 0
		Return Theirs[i]
	EndIf
	VoiceType own = akHer.GetVoiceType()
	If !own
		; a borrowed face can keep its voice on the sheet it was borrowed from. What she speaks with is hers all the same
		own = akBody.GetVoiceType()
	EndIf
	If !own
		Return None
	ElseIf own == Real
		; the game was loaded in the middle of a loan. Nothing to write down, and she can still speak
		Return Real
	EndIf
	i = Bases.Find(None)
	If i >= 0
		Bases[i] = akHer
		Theirs[i] = own
	EndIf
	Return own
EndFunction

; How long the real file of this line is, or 0 if it has none.
float Function Seconds(Topic akLine)
	If !akLine || TM_VoiceFiles.Lines() == 0
		Return 0.0
	EndIf
	int number = Math.LogicalAnd(akLine.GetFormID(), 0x00FFFFFF)
	string these = TM_VoiceFiles.List((number / 2) % 16)
	string mark = "|" + number + "="
	int at = StringUtil.Find(these, mark)
	If at < 0
		Return 0.0
	EndIf
	Return StringUtil.Substring(these, at + StringUtil.GetLength(mark), 5) as float
EndFunction

; How much longer this one goes on, or anybody if it is nobody in particular. Always 0 without voices.
float Function Speaking(ObjectReference akMouth = None)
	If !Mouths
		Return 0.0
	EndIf
	If Counting && !Woken
		float gone = Utility.GetCurrentRealTime() - Counted
		If gone > 6.0 || gone < 0.0
			; its clock has been lost, or he stood in a menu. Half the house waits for this to come to nought
			Woken = True
			RegisterForSingleUpdate(TICK)
		EndIf
	EndIf
	float most = 0.0
	int i = 0
	While i < 8
		If Still[i] > most && (!akMouth || Mouths[i] == akMouth)
			most = Still[i]
		EndIf
		i += 1
	EndWhile
	Return most
EndFunction

; Lets her finish before something else wants his eyes. False if there is nothing to wait for: then it can be done now.
; Otherwise she is told when she has ended (TM_Resident.Voiced), with everything that was asked for meanwhile. 1 his press on her, 2 what comes after a moment.
; No script stands still for it, so he can walk away, save, load or ring the bell in the middle.
bool Function After(TM_Resident akHer, int aiWhat)
	If Speaking(akHer.Mouth) == 0.0
		Return False
	EndIf
	If !Waiting
		Waiting = new TM_Resident[16]
		WaitsFor = new int[16]
	EndIf
	Waiting[akHer.Who] = akHer
	WaitsFor[akHer.Who] = Math.LogicalOr(WaitsFor[akHer.Who], aiWhat)
	If Speaking(akHer.Mouth) == 0.0
		; she ended while that was written down, and nobody would tell her
		Waiting[akHer.Who] = None
		WaitsFor[akHer.Who] = 0
		Return False
	EndIf
	Return True
EndFunction

; Everybody who has waited and needn't any more. After a load that is everybody.
Function Tell(bool abLoaded)
	If !Waiting
		Return
	EndIf
	int i = 0
	While i < 16
		TM_Resident her = Waiting[i]
		If her && Speaking(her.Mouth) == 0.0
			int what = WaitsFor[i]
			Waiting[i] = None
			WaitsFor[i] = 0
			her.Voiced(what, abLoaded)
		EndIf
		i += 1
	EndWhile
EndFunction

; Writes down who is talking, and for how long.
Function Keep(ObjectReference akMouth, float afLong)
	If !Mouths
		Mouths = new ObjectReference[8]
		Still = new float[8]
	EndIf
	int i = 0
	While i < 7 && Still[i] > 0.0
		i += 1
	EndWhile
	Mouths[i] = akMouth
	Still[i] = afLong
	If Counting
		; the step that is under way began before she did
		float since = Utility.GetCurrentRealTime() - Counted
		If since > 0.0 && since < TICK * 2.0
			Still[i] = afLong + since
		EndIf
	Else
		Counting = True
		Counted = Utility.GetCurrentRealTime()
		RegisterForSingleUpdate(TICK)
	EndIf
EndFunction

Function Forget(ObjectReference akMouth)
	int i = 0
	While i < 8
		If Mouths[i] == akMouth
			Still[i] = 0.0
		EndIf
		i += 1
	EndWhile
EndFunction

; A load stops every voice, so nobody waits for one. Tell comes later, when everything else is awake.
Function Hush()
	; its own clock is in the save too, and would go off before anybody else is awake
	UnregisterForUpdate()
	Counting = False
	Woken = False
	Still = new float[8]
	Mouths = new ObjectReference[8]
	SaidAt = -100.0
	; and whoever still has the borrowed voice gets her own back. Then it is all looked up afresh, so nothing wrong lasts longer than one evening
	If Bases
		int i = 0
		While i < 64
			If Bases[i] && Bases[i].GetVoiceType() == Real
				Bases[i].SetVoiceType(Theirs[i])
			EndIf
			i += 1
		EndWhile
		Bases = new ActorBase[64]
		Theirs = new VoiceType[64]
	EndIf
EndFunction

; A step at a time and not simply by the clock on the wall: a menu stops the voice, and it stops this too. What the game takes longer over a step than it should is counted.
Event OnUpdate()
	Woken = False
	float now = Utility.GetCurrentRealTime()
	float went = now - Counted
	Counted = now
	If went < TICK || went > TICK * 2.0
		went = TICK
	EndIf
	bool more = False
	int i = 0
	While i < 8
		If Still[i] > 0.0
			Still[i] = Still[i] - went
			If Still[i] > 0.0
				more = True
			EndIf
		EndIf
		i += 1
	EndWhile
	Counting = more
	If more
		RegisterForSingleUpdate(TICK)
	EndIf
	Tell(False)
EndEvent

; Next to the switch for moving magic.
Function Switch()
	On = !On
	If TM_VoiceFiles.Lines() == 0
		Debug.Notification("Nobody has given them voices yet. It's all still there to read.")
	ElseIf On
		Debug.Notification("They clear their throats.")
	Else
		Debug.Notification("They'll keep it to themselves. It's all still there to read.")
	EndIf
EndFunction

; One useful thing, in Hrodgir's hand. 9 is not useful.
Function Hint(int aiWhich)
	If aiWhich >= 0 && aiWhich < Hints.Length && Hints[aiWhich]
		Hints[aiWhich].Show()
	Else
		Debug.Notification("In the Ledger, another small stroke.")
	EndIf
EndFunction
