# Bug hunt: 503ac9a, the people of the house (TM_Folk, TM_Resident, TM_Voice; with TM_Lady, TM_Guard)

Line numbers are those of `review2`. Read, not run. "New" = comes from this change. "Old" = was there before and the change left it.

## Serious

### 1. Loading a save inside the house: people jump, vanish and appear in front of the player. New. Certain.
`TM_Home.psc:210` (`Folk.Settle(True)` in `Entered()`), `TM_Folk.psc:458`.
`abDark` skips the whole test (`Near`, `Seen`) for everybody whose place is more than 280 units from the player. It is meant for "he is only just coming in". But `Entered()` is also what every load runs: `OnPlayerLoadGame` -> `Voice.Hush`, `Health.Check`, `Night.Wake` -> `Home.Wake` -> `Entered`. That is some seconds after the picture is up.
What the player sees after a load in the hall:
- Whoever `Wander()` has sent somewhere else than the hour says (every 200 s somebody) is moved at once (`moved` is true in `Be`, `MoveTo`). Same for whoever was on her way.
- Whoever was leading him somewhere: `Resident.Wake()` sets `Place` 6 to 0 (`TM_Resident.psc:128-132`), so she jumps to her work.
- Save in the middle of the supper: `Supper` 2 -> 1, and all of them are moved off their chairs in the same moment, across the table from him.
- After 23 h Quintilla or Linn, still in the hall because he was near: `Be(3, True)` switches them off before his eyes.
Before the change a load used `!watched`, so those in view walked.
The flag has no good use: when he really comes in, he is at the barrow's door or was brought there by a wish (`WishHome` has settled everybody before the walk), and `Free()` says yes for all of them anyway.
**Fix:** `Folk.Settle()` at `TM_Home.psc:210`, and drop the parameter. (Or: `Entered(bool abLoaded)`, dark only if not a load.)

### 2. A stay for the night: she walks out on him in the moment the morning comes. New. Likely (needs a 2-second tick inside a job of several seconds).
`TM_Folk.psc:932-949`, `:648-660`; for the lady and the guard `TM_Resident.psc:488-494`.
`InTheMorning()` sets the clock, puts her beside the bed (`Place` 6) and calls `H.Dawn(True)`. While that runs (hundreds of switches, everybody's clothes), `TM_Folk` is not locked, and its own `OnUpdate` comes every 2 s. `Tick` sees `hr != HourWas` (HourWas is only written at the end of `Settle`) and runs `Shift()`. `Settle` skips `Order_`; `Shift` does not. Her place 6 is not what the hour says, so `Be(Meant, Free)`: near him, so she sets out on foot for her work. Then comes "The candle has burned down an inch" and her morning line, from somebody on her way out of the door.
The old code put her back with a second `her.Be(6, True)` after `Dawn`; the change removed it.
Numbers 6 and 7 have a second way: `Lady.Tick`/`Guard.Tick` -> `Keep()` every 8 s, which knows nothing of `Order_` either. For the lady this also happens after the line, within 8 s, every time. The guard can't leave while he is near (other floor), so she stays.
(The lady's 8 seconds are old; the race for the six is new.)
**Fix:** in `Shift()`, line 651: `&& i != Order_`. Move `Order_ = -1` (line 945) below `her.Say(10, 0)`. For the lady a public number on TM_Folk, say `Stayed`: set to `her.Who` in `InTheMorning`, back to -1 in `Shift()` when the next hour strikes; `Keep()` returns while `H.Folk.Stayed == Who`. That also gives him the same minute or two with each of them.

### 3. The supper can begin without the guard (or the lady), and then she talks from an empty spot. Old, but the new dark moment was the chance to mend it. Certain.
`TM_Resident.psc:471-477`, called from `TM_Folk.psc:957-970` (`ToTable`) and `TM_Home.psc:850`.
The guard is a statue (`Hidden_`) before 7, 12-14, 17-19 and from 22 on; the lady is out of sight 23-5. The player sits down at the table at, say, 18 h. In the dark `ToTable` calls `Be(5, True)` -> `Rises(5, False, True)`: she is hidden, and `aiPlace < 6 && (... || Seen(5))`. He sits in the hall, her chair is in the hall, `Seen(5)` is true -> refused. `abNow` is not asked. Even if it were, `Guard.Stand(False)` refuses because her statue stands in the same hall (`CanStand`), and `MayRise()` can refuse at the cap of 13.
Nobody asks her again: `Tick` isn't run while `Supper == 2`, and `Keep()` stops at `AtTable()`. `NextAtTable` still gives her a turn (`People[Seated].Here`), so her line, and the last two lines of the table talk, come out of the statue or the ice while her chair is empty.
**Fix:** in `Rises`: `(!abNow && Seen(aiPlace))` instead of `Seen(aiPlace)`, and in the `abNow` case take her statue away without asking (the loop of `Guard.Now()`), the same for `Lady.Gone()`. Only safe together with fix 1, or a load would do it in the light. If `MayRise()` stays, send one of the servants to bed first, or skip the cap for the supper.
If that is too much: in `NextAtTable` ask `People[i].About()` instead of `Here`, so at least nobody speaks from an empty chair.

## Minor

### 4. Somebody whose sheet shows no voice of her own never gets the real one. New. Certain in the script; whether it ever happens only the game can show.
`TM_Voice.psc:109-111`, `:122-142`.
`Lend` gives up if `Owns()` is None. `Owns` returns None in two cases where lending would have worked before:
a) the base's own voice reads as None (our records have no `Voice`, only a template with Traits; if the engine keeps the voice at the template, this is **everybody**, and voices are dead for all);
b) it already reads as `Real` the first time it is written down (another save was loaded in the split second she was on the borrowed voice). Then she keeps to subtitles until the game is restarted. The old code still spoke in both cases.
**Fix:** in `Lend`: ask only `!akHer`; call `Owns(akHer)` for the note; `SetVoiceType(Real)`; test. Put a voice back only if `Owns()` gives one (here and at line 103). With a trace that names the case.

### 5. After a load a box can still open before the house is awake. New, only with voices. Certain by reading, rare.
`TM_Voice.psc:245-250`, `:275`, `TM_PlayerAlias.psc:11-20`.
`Hush()` no longer calls `Tell(True)`; that now comes at the very end. But the voice's own half-second update is in the save and goes off during `Health.Check`, long before. `Speaking()` is 0 by then, so it runs `Tell(False)`: `Voiced(1, False)` -> `Answer()` -> her box, and whatever he picks (a moment, say) is wiped by `Resident.Wake()` right after. The `Tell(True)` at the end finds nobody.
**Fix:** `UnregisterForUpdate()` as the first line of `Hush()`.

### 6. People who are switched off can chat. New in effect. Certain in the script, seldom.
`TM_Folk.psc:685-692`. The change makes "here, not hidden, switched off, waiting for a way to come" a state that lasts (`Out()`). `InHall()` only asks `Here` and `Hidden_`, so somebody switched off within 1000 units of him counts as standing in the hall, and a chat gives her lines to thin air. It needs him in the house while somebody is still out. After a raid he is usually far enough away for all of them to come back at once, so this is seldom.
**Fix:** `If !People[i].About() || ...` in `InHall`. The same in `Nearest()` (line 419).

### 7. The guard can appear at the corner of last time, in his view. Old line, new gap. Certain by reading, rare.
`TM_Resident.psc:478-482`. `Rises` now tests `Seen(aiPlace)`, which looks at the corner of **this** hour (`Spot`), but moves her to `Where(4)`, which is `Spots[4]`: still at the corner she used last. `Be` moves the marker only afterwards. So she is put somewhere that was never tested, and walks from there.
When: she couldn't become a statue from 17 h on because he was near, and at 19 h she is wanted downstairs.
**Fix:** `Me.MoveTo(Spot(aiPlace))` and `Spot(aiPlace)` in the height test.

### 8. New arrivals may still appear in the open, 1500 units off. Old, missed by the change. Certain in the script, seldom.
`TM_Folk.psc:375`, `TM_Lady.psc:98`, `TM_Guard.psc:151`: `!Open(...) || distance > 1500`. More than 1500 units away, and in full view, is allowed. Usually nothing comes of it, because arrivals fall due when he enters the barrow or sleeps. It shows if one falls due while he stands in the hall: the lady's first spot is in sight from the hall (room 17 is in her `SeenFrom[0]`) and more than 1500 units from most of it, so she would step out of the ice while he looks at it through the arch.
**Fix:** `|| Behind(spot)` instead of `|| ... > 1500.0` in all three (as `TM_Household` now does).
The same gap, new, in `Behind()` itself (`TM_Folk.psc:345`): farther than 2600 units counts as "behind", also straight ahead of him. Inside the hall nothing is that far. But from the far end of the hall the lady's places by the fall are 2600-3500 off and in sight through the arch (room 17 is in `SeenFrom[1]`), and so are Azhkarra's from the opposite wall. At 5 h the lady can then appear there while he looks. In the dimness at 37 m or more few would notice.
**Fix:** beyond 2600 units ask for the 75 degrees too, only leave out the "another room" part.

### 9. Quintilla and Linn are asked only once an hour to go to bed. New (stricter test, no new question). Certain, harmless looking.
`TM_Resident.psc:416-420`, `TM_Folk.psc:584`, `:648`. If he is near at 23 h, `Be(3, ..)` returns and `Place` stays. The new loop in `Tick` only looks after those who should come, not after those who should go. The next try is at the next full hour (3 minutes), and only if he happens to be away at that very moment. With him in and out of the hall they can sit there the whole night. `Asleep(4)`/`Asleep(5)` stay false: the box and the well behave as if empty.
**Fix:** in the loop at 584 also `(People[i].Here && People[i].Moment == 0 && !People[i].Hidden_ && People[i].Place != 3 && (i == 4 || i == 5) && Meant(i) == 3)`.

### 10. "They wait two minutes" is five outside the wing. New. Certain.
`TM_Folk.psc:552` with `:561-565`: the step is always counted as 2 s, but the update comes every 5 s when he isn't in the wing. Same for the waiting times of a moment (25, 60, 90 s; old).
**Fix:** a variable with the interval last asked for, passed to `TickSupper` and `Tick`.

### 11. In the dark at the table, the sky is done first and the people last. New. Only the game can show it.
`TM_Home.psc:840-853`. It is quite dark from 4.2 to 5.5 s of the 9.4; the call comes at 4.6 s, and `Afresh()` (windows, haunting) runs before `ToTable()` moves eight people one after the other. In a heavy list the last ones may sit down when it is getting light.
**Fix:** `ToTable()` first, `Afresh()` after it.

### 12. The lady and the guard can still be cut off. Old. Likely, faint.
`TM_Resident.psc:488`: `Shift` and `Wander` now wait until nobody speaks, `Keep()` doesn't. He has to be more than 800 units away and in another room, or she isn't switched off.
**Fix:** `&& Main.Voice.Speaking(Mouth) == 0.0` in `Keep`.

## Looked at and clean
- Package numbers: every number `Code()` can give (0-10, 14) has its package on the sheets that need it, once each, all three faces; 7 and 8 only where they are used; 10 not on the lady and the guard, who never get it. `Visit2` = 14 goes to the same marker. The `Again` flip always ends on another number than the one she has.
- Two in one spot: corner sums for the pairs that visit at the same time give different corners; every shared corner number is a different marker per person; the pool takes neighbours, who have different seats; cook and helper differ, also from one meal to the next and over midnight.
- Coming back after the bell: everybody switched off is found by `Out()` every tick, also with an unchanged `Place`.
- A moment on foot: opens at the spot, if he is there, or after 90 s; let go if he leaves. No way found to be stuck in 1 or 2.
- A supper broken off (left, bell, load, sleep) goes back to 1 and can be called again.
- Script time: the new loop is eight cheap questions a tick; the room tests run at the turn of the hour, or per person who can't come.

## Not looked at / only the game can show
- `GetHeadingAngle(PlayerRef)` in VR: whether it follows the head or the play space. `Behind()` hangs on it.
- Two threads in `Be` for the same person at once (Home's `Settle` and Folk's `Tick`).
- The new parts of TM_Household, TM_Servant, TM_Haunt, TM_Night (others have them).
