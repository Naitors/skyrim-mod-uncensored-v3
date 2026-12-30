Scriptname TM_Annex extends Quest
{A room that came later and minds itself. TM_Home calls these and nothing else; each room writes only the ones it needs.}

TM_Home Property H Auto
bool Property Helps = True Auto Hidden
{Only for the small helps: he can tell each of them to stop. Then it is as if it had never been there.}

; First thing on every load, before anything else. Make arrays here, once.
Function Setup()
EndFunction

; He is in the house and it is quiet: he has just come in, or a raid is over, or the game was loaded. Put everything where it belongs.
Function Enter()
EndFunction

; He has left the place.
Function Leave()
EndFunction

; The bell has gone. Whatever could be in the way, or lost, sees to itself now.
Function Bell()
EndFunction

; A new day.
Function Dawn()
EndFunction

; Every second or two while he is in the place and no raid is on.
Function Tick(float afDt)
EndFunction

; Everything as it should look, from what has happened. Safe at any time.
Function Dress()
EndFunction

; He has pressed something of this room's: which kind, which one of that kind, and the thing itself. Never on a night.
Function Press(int aiKind, int aiExtra, TM_HomePress akIt)
EndFunction

; The small helps only. On if it was off, and the other way round.
Function Flip()
	Helps = !Helps
	Dress()
EndFunction

; The small helps only: he has raised the candle inside. True: this one has seen to it.
bool Function Wished()
	Return False
EndFunction

; The small helps only: a round of drills is over, and so many of ten were good.
Function Scored(int aiGood)
EndFunction

; The small helps only: he has pressed the basket (-1) or one of the chests (which one: as in TM_Sort.Chests). True: this one has seen
; to it, and it doesn't open by itself any more.
bool Function Opened(int aiChest)
	Return False
EndFunction

; The small helps only: he has pulled the chain, and nothing in the story stands in the way. True: this one has seen to it.
bool Function Pulled()
	Return False
EndFunction

; The small helps only: a night after the story has been kept, everything about it is done, and it was this one (99: his lordship ended it).
Function Kept(int aiWave)
EndFunction

; For the self-check. How many things are not as they should be, after trying to put them right.
int Function Check()
	Return 0
EndFunction
