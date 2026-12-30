# What the reviewers found

Agents who had not written any of it read the mod on 29 December, in several rounds. Some of them were Fable agents. They only read and reported; the main session decided what to fix. Fresh reviewers then read the fixes.
Nothing here has been seen in the game. "Fixed" means: changed, and tried in the simulator. Nobody has played it.

**As of 30 December, 07:00 UTC, with version 3.1.** On the 29th every finding of the 29 reports was looked up once more in the code, by a reader who had fixed none of it. With the same things put together there are 291 findings. What was open then has been worked on since, and each piece was read by a fresh reviewer before it went in:

| | |
|---|---|
| Fixed | 250 |
| Left as it is, on purpose | 28 |
| Only the game can show | 12 |
| Somebody has to listen first | 1 |

## In short, worst first (no spoilers)

| What you would have noticed | State |
|---|---|
| One long night could go on forever if you were caught often enough | Fixed, at the second try. The first repair worked only in the simulator, and a new check now catches that kind of mistake |
| The package in `release/` had none of the fixes below | Fixed: it is version 3.1 now, made after all of them |
| A thing hung in the armory could come back as a plain copy, without its tempering or enchantment | Fixed. Nothing is ever deleted there now; what can't be handed over lies at your feet, and you are told |
| Heaps of arrows laid out by hand could be counted wrongly when taken back | Fixed |
| What hangs in the armory could be picked up by whoever got into the house during a raid | Fixed: it is put away when the bell rings, and hangs there again when the house opens. **Partly** outside a raid: a companion who picks things up by herself still can, and you are told |
| After a raid you may read that something is missing from the wall, though it hangs there | Fixed as far as can be told from here. Nothing is lost either way |
| The front door of the home stayed bolted after every raid until you slept | Fixed |
| Walking out of a raid left some of that night's effects on indoors | Fixed |
| Giving a helmet away could cost you your best one | Fixed: it is named first, and what you wear or marked as a favorite comes last |
| Day never became night while you stayed at home, and you woke to moonlit windows | Fixed: it falls slowly, or has already happened when you have waited or slept |
| People could vanish or appear in the room you were in as soon as you looked the other way | Fixed: they walk, or wait until you are somewhere else. Whether you can still catch it by turning only your head, the headset has to show |
| After loading a save in the house, somebody further off could jump to another place | Fixed |
| Called to the table or when dusk fell, people could still be moving as the light came back | Fixed |
| An evening that comes only once could be lost if you left in the middle | Fixed: it is held again |
| Things in the house could change while you looked at them | Fixed: only behind your back, or when you are far away |
| Something could be missing from the house after the first raid | Fixed |
| Your hands stayed locked for a second or two after walking between candles in a raid | Fixed |
| With two companions, 14 people could be up instead of 13 | Fixed. On one single day it can still happen for a few minutes |
| Somebody new could be kept waiting for many visits | Fixed: a place is kept |
| Somebody could wear something else altogether after an update of a clothes mod, or go without gloves and boots | Fixed |
| A meal never came while you sat and watched the table | Fixed. See the list below: this one is for you to decide |
| With voices: a second line on top of an answer, a line cut off in the middle, or the wrong voice | Fixed. Whether the voices are heard at all, only the game can show |
| Wishing yourself home seemed to do nothing for a few seconds | **Left as it is.** You are told that it worked. In that second or two everybody is put in place, so that nobody appears before your eyes |
| After a later update, rooms could be in the wrong state in a running save | Fixed: the order in which a save remembers them is written down with this package, and a check looks after it. 3.1 itself wants a save that has never had this mod |
| Two small boards in the armory are too dark to read | Fixed: a small lamp hangs over them |
| Views with everybody at home go over the frame-rate limits | Fixed, by counting: the worst one is a little under both limits. How many frames that gives, only your PC can say |
| Outside the great hall, night was too even and day hardly brighter; some corners too dark, some furniture in other furniture | Fixed |
| Steps in PC-FINISH.md that were unclear, missing or out of order, and tools for your PC that could stop halfway | Fixed |
| Things for you to try in the headset that were on no list | All of them are on it now |
| Two people who said nearly the same thing, jokes told twice, lines that promised what the game doesn't do | Fixed |

## The rounds after that list (no spoilers)

What was made later was read the same way before it went in: a fresh reader who had written none of it, then the repairs, then a test that fails without them.

| What was read | Worst thing found | State |
|---|---|---|
| The twelve paintings | Two of their own tests couldn't notice what they were there for, and the darkness check skipped them. The two meant for the great hall hung behind columns | Fixed. Those two hang in other rooms now |
| The final looks of all eight | Somebody could stay stone after her watch was over, and one of the settings no longer worked for those who work here | Fixed |
| The tools for faces and bodies on your PC | They could have pushed your load order past the plugin limit, and a black or grey face could have passed as whole | Fixed. They count first, and refuse with one sentence |
| The same tools, read a second time | Outfits added later would never have reached a save you had already begun | Fixed |
| "Top me up" | If you walked out while it was still packing, it stopped without a word | Fixed: it says so |
| "Choose who you face tonight" | Whoever always chose would have brought the castle to a standstill without being told, and the easiest crew paid best | Fixed: the box says it, and a raid you ask for pays the least a raid can |
| "Send things to market" | "Until the next morning you can have it back" wasn't true: things could be sold within the hour, and three times a day | Fixed: morning means five o'clock, and there is one market a day |

Nothing in these rounds could lose a thing of yours or harm a save, apart from the plugin limit above, and that never left this workshop.

## The backup, read once more (30 December, OPEN: nothing here is fixed)

A fresh reader tried the setup script's backup on copies, after the round before had been fixed. The order that day was to change nothing else, so this is only written down. Lines are those of `installer/tallowmound_setup.py`. Until it is fixed: close the game and Mod Organizer before every step, name every odd save folder with its full path, and look whether the number of files it reports is about right.

| | What can happen | Where | Smallest fix |
|---|---|---|---|
| 1 | On Linux, two profiles or two save folders whose names differ only in capitals: one of them isn't seen. Taking the mod out can then delete a save that is in no backup | 175, 185, 464, 487 | list with `os.scandir`, and `saves_in` in line 175 |
| 2 | The game is started while the mod is being taken out, and saves in the second between comparing and deleting: that save is gone | 665 | ask `busy` once more right before `remove` |
| 3 | A save folder inside another one that can't be read, or is a link, is left out without a word | 45 | `onerror` that stops; stop at links |
| 4 | `--saves` with `~` behind an `=`, or with a slip in the path, is ignored. Given twice, only the last one counts | 184, 648 | `expanduser`, stop if it is no folder, `action='append'` |
| 5 | A damaged backup is replaced by a full one without `--saves` this time: the odd folder isn't in it, and nothing says so | 482 | name the folders of the old list that are missing |
| 6 | A profile, or a first save in an empty folder, that appears during the run isn't mentioned | 493 | list the folders again at the end |
| 7 | If saves are found in the usual place, those in another Wine folder are neither looked for nor mentioned | 191 | say that only these were found |
| 8 | A later copy is called "only what has changed since the full one". It holds what changed since the copy before it, so putting a save back can need several | 658 | say so |
| 9 | Taking out stops halfway at a locked file and says that the saves are as they were. Part of our own profile's are gone by then. They are in the backup | 683 | another sentence once it has begun |
| 10 | The newest later copy has disappeared: it still says that everything is whole | 457 | say how many there are |
| 11 | More than ten changed files: only ten are named, and not that there are more | 665, 676 | "and N more" |
| 12 | A backup made by the script as it was before 30 December doesn't say which Mod Organizer it is of, and is accepted for another one | 449 | not known counts as another one |
| 13 | A run cut off just before a copy gets its real name leaves `unfinished-...`, which `--again` accepts as whole | 442 | refuse that name |

No test covers these. Without one as well: comparing a copy while it is made (81, 472), two files that become one name in a full backup (79), too little space.

## Left as it is, on purpose

- **For you to decide:** if you sit and watch an empty table at a meal hour, the food is there after 45 seconds, slowly, with a sound and a line of words. You asked that food comes, and you asked that nothing changes while you look. If the second matters more, say so.
- If the optional other mod starts a scene with one of the residents, this mod goes on dressing her every two seconds. Everyone here stays dressed as far as this mod is concerned.
- The same if that other mod is only half installed: nothing of ours can tell, and the choice then does nothing.
- That choice is only for grown people who can freely say yes. Creatures are never part of it, so OCreatures is not used.
- Weapons on the armory's stands can be lifted off by hand; for everything else there, point and press.
- Thirteen people at once is counted with two companions. If you bring more, there are more.
- Stolen and honest things of the same kind in one heap may come back all as one or the other. Keep them apart if it matters to you.
- From a chair, the candle answers nothing. Get up first.

The full reports are in `reviews/`, and what the code says to each finding is in `reviews/ledger.md`. Both are full of spoilers.

---

# STOP: SPOILERS BELOW

**From here on, people are named or described and parts of the story are given away. If you haven't played yet, close this file.**

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

&nbsp;

## The list, finding by finding, worst first

Each group has its worst first. The numbers are the same as in `reviews/ledger.md`, where the line of code stands beside each.

### The thirty that were still open at 17:47, and what became of them

1. The last night can still go on forever when his lordship keeps catching you, and the old man stays standing about after you walk out of it. Fixed at the second try. A check refuses two pieces of one name now.
2. The package in `release/` is older than all the fixes, and a new one would be too big for GitHub. Fixed. `release/` holds 3.1, and it fits.
3. After a raid the hall boards may say that something is missing from the wall while it hangs there. Fixed as far as can be told from here.
4. After a later update of the mod, rooms could be in the wrong state in a running save. Fixed. `data/switches.json` holds the order from this release on, and `checks/files.py` refuses another one.
5. Outside a raid, a companion can still pick up something that hangs in the armory, and it is replaced by a plain one. Left as it is, on purpose. In a raid nobody can take anything. Outside a raid you are told, and a plain one lies in the chest.
6. Wishing yourself home still does nothing for a few seconds before the picture fades. Left as it is, on purpose. A line of words tells you that it worked, and in the meantime everybody is put in place.
7. On the morning after a night with the seventh or the eighth, she still walks away about eight seconds after her line. Fixed. She stays for a minute, whatever the clock says.
8. The two small boards in the armory are a little too dark to read, and it isn't known whether any light reaches the slate by the door. Fixed. A lamp burns over the boards from the first repairs on. No lamp reaches the slate by the door, but it was measured and can be read.
9. Hand gestures may still react a little slower than meant. Fixed. It no longer looks who else is near while something is going on.
10. For a few minutes one more than thirteen people can be up, on the day the seventh first stands up. Left as it is, on purpose. A place is kept for her. Somebody goes to bed soon after.
11. One single gem or potion laid down by hand counts as a heap, so "Take everything back" leaves it. Left as it is, on purpose. Take it by pointing at it. Nothing is lost.
12. One of the staff still shows an open neck that doesn't fit what she is made of. Fixed.
13. Only one borrowed outfit is always aged to the colors of the house. Partly fixed. The others get the nearest color, and your PC session dyes the ones that are far off.
14. Two people still both ask you over to the light when you come home. Fixed.
15. A line says a statue has crossed to the other side, and it hasn't. Fixed.
16. Two scenes still describe a hand in nearly the same words. Fixed.
17. One person stands guard in another one's words. Fixed.
18. "Mm" and "Hm" may be spelled out or swallowed by a made voice. Not fixed. Somebody has to listen first.
19. One British spelling is left in a message. Fixed.
20. The design document still quotes lines that were changed in the game. Fixed.
21. Three tests are looser than the scripts they test. Fixed. The stricter tests found one more fault, and that is fixed too.
22. The pretend game is still kinder than the real one in two ways. Fixed. It also refuses what the finished script would read in another way.
23. Nine gaps are still marked in the final report. Fixed. They come from the last full run, and `tools/package.py` refuses to pack while one is open.
24. Nothing keeps two of our own PC tools from running at the same moment. Fixed: they take turns.
25. In some passages there is no lamp at all, only even gray. Not changed. Look in the headset first.
26. By day the great hall is lit partly by haze. Not changed. Look in the headset first.
27. By day the fireside is only a little lighter than at night. Fixed. It is 1.6 times as bright by day now.
28. Some reds and blues still look rather clean by day. Measured and left: lit as in the game, the reds come out as dark, brownish reds, about a quarter as bright as they could be.
29. The low mist lies only in the hall, the garden, the bath and one room below. Left as it is, on purpose. More mist costs frame rate.
30. Stepping outside finishes a bake at once. Left as it is, on purpose. Harmless.

### Only the game can show (12)

All of them have a row in the headset lists now, 41 as part of the armory's.

31. Whether anybody still appears in the corner of your eye when you turn only your head.
32. Whether all that happens in the dark of a slow fade fits into its 2.8 seconds.
33. Whether the fire creature among the staff answers when pressed.
34. Whether swings with a hand controller count on the dummies, and whether the shield call works.
35. Whether her stand-in in the doorway really turns raiders away.
36. Whether a companion who walks into the warm pool finds the way out.
37. Whether a new part of the castle ever stands where you, a companion or a dropped thing is.
38. Whether the change of brightness gets on with another mod that also fades the picture.
39. Whether two work movements of the staff ever run into each other.
40. A thing held in one hand and let go with the other, with HIGGS.
41. Whether the counting plugin (PO3) goes by the expected name in its VR build.
42. Whether more than three lights on one wall piece flicker when somebody carries one more.

### Fixed: the tools for your PC, their instructions and the report (37)

43. The full check couldn't pass on the real PC, and nothing said what to do then.
44. Steps 4 to 7 of PC-FINISH.md made step 9 fail.
45. The setup script couldn't be told which profile you really play.
46. The guard against pictures of bare skin had a hole.
47. Whoever has a glow was treated as the blue one.
48. Making lip movements used your own Wine folder.
49. The session would have shown you spoilers on the screen.
50. The two instruction files contradicted each other.
51. A dyeing run that was interrupted blocked itself for good.
52. Two things you asked for weren't in the instructions.
53. Wrong words about Ubuntu, and commands that run longer than allowed.
54. Nothing said that built files may differ in the last digits on another processor.
55. A mod folder that isn't where the ini says was guessed without a word.
56. Under WSL it would have written with Mod Organizer open.
57. "If it says a program is open": it never said so on a first look.
58. One step wanted xEdit, which the session can't click.
59. The last words to you claimed more checks than may have run.
60. Undo forgot the dyed clothes and could stop halfway.
61. Backup on a full disk, files that aren't UTF-8, and a push that fails.
62. "The three AMBIENT values" could mean two things.
63. The cost of real people can't be measured until the frame-rate branch is in.
64. "Use these voices: 1b 2a 7c" meant nothing to a new session.
65. Three lists of Mod Organizer were written in place instead of swapped in.
66. Headset tests you asked for were in neither list, and smaller gaps in the instructions.
67. The backup copies Mod Organizer's ini whole; two smaller notes on tools.
68. With the better speech model neither trying nor making voices could finish.
69. No headset test for the voices.
70. Making one voice again after a cleanup took away all the others.
71. One of the voices to choose from was built on a disputed likeness.
72. The tool looked for the speech model in the wrong folder, or in the whole home folder.
73. After an update, voices would say old words under new subtitles.
74. Words could flash past unread if a sound file is missing, and nobody was told what to do.
75. Two words in capitals could come out wrong with voices.
76. Building clothes in BodySlide had been left out without telling you.
77. Bath, beds and kitchen had no line in the headset list.
78. The household had no list of what to look at in the headset.
79. No headset test for the drills you had asked for by name.

### Fixed: light and furniture (the first four), and frame rate (24)

Three of them stay in part. 92 and 97: what a person costs is a guess here (30,000 triangles and 10 draw calls each), and `tools/look.py cost` measures the real ones on your PC. 93: knives and forks at the other places stay fixed to the table, those at your own place are loose again.

80. Darkness with pools of light was only true in the great hall.
81. Day and night were the same light in most other rooms.
82. The 5 percent rule can be fooled, and isn't measured at the strong setting.
83. Some furniture stands in other furniture, some corners are too dark at night.
84. Three things on the hall's east wall vanish, one just when you use it.
85. Large faces that can be seen through a gap were taken away.
86. Part of the hall's floor and walls hangs on the switch for its stages.
87. The limits weren't met yet by the branch's own count.
88. From the balcony one looks through the hall's west wall.
89. A few checks got looser.
90. Four large checks still have to run there.
91. The end of the way behind the cellar vanishes from one side.
92. What a person costs is still a guess.
93. Knives and forks can't be picked up any more.
94. A few things in the hall look plainer.
95. The count missed the worst place.
96. Sleepers were counted as people.
97. People are counted too cheaply for a modded game.
98. What you hang up isn't counted.
99. Boxes are tested instead of balls.
100. Companions, your own hands and meals aren't counted.
101. Four people are drawn twice because of their shimmer.
102. One thing would be in no room at all.
103. The twelve proposed cuts.

### Left as it is, on purpose (19)

104. With the optional scene mod, a resident is dressed again every two seconds during a scene.
105. If that mod is only half installed, a yes leads to nothing.
106. Only two of the eight in the household can be asked; OCreatures isn't used.
107. Only weapons can be lifted off a stand by hand.
108. If you sit and watch an empty table at a meal hour, the food appears in front of you after 45 seconds.
109. More than two companions make more than thirteen people.
110. Stolen and honest things in one heap may come back all as one or the other.
111. Of three equal things with two missing at once, one may not be replaced.
112. The mod is told about everything that ever goes into your pack.
113. The last night is meant to get easier after each fall.
114. A candle that lights itself in the distance gives no light of its own.
115. The "somebody is speaking" refusal of the candle only works with voices.
116. The candle refuses from a chair, also for the settings.
117. Whoever comes home by the candle doesn't walk past the slate.
118. The bucket and the tray are simpler than they sound.
119. She speaks of moss in her hair, and only the statue has it.
120. One of them was in a well and also in the ice.
121. One of them is never unnerving in words.
122. Very short lines may glitch with voices.

### Fixed (169)

Changed and tried in the simulator. Not played.

123. Your own enchanted blade could be destroyed and a plain one given back if the pack wouldn't take it.
124. An artifact or a scripted weapon fell to the floor, and a plain copy hung in its place.
125. One more copy of a lost thing every 40 seconds, forever, all in the save.
126. A heap laid down by hand lost all but one piece.
127. "Take everything back" made up missing arrows out of nothing.
128. Picking up something of the same kind wiped out the note about a missing thing.
129. A missing thing could be replaced by somebody else's.
130. More than 32,767 of one thing couldn't be counted, and filled and empty soul gems were mixed.
131. The wrong one of two alike went up, on the racks and on the boards.
132. A quest or scripted blade hung on a board just fell down.
133. Two hands, or hand and menu, in the same second: one thing hung there and wasn't written down.
134. After something was taken off a board by pressing, you were told it had gone missing.
135. Things on the hall wall lay on the floor after some loads.
136. The regular look could catch a thing in the moment you take it off the wall.
137. Two hands letting go at the wall at once: one thing fell after a load.
138. A book laid in a case opened in your face, and later there were two.
139. A press on a stand often did nothing, without a word.
140. The house's own things could be put away, and another key turned up.
141. Something taken on the way out was copied at the next visit.
142. One unknown thing in the tray hid everything behind it.
143. What you were putting up when the bell rang seemed gone until morning. (Fixed another way.)
144. Giving somebody a hat could cost you your best helmet.
145. A bucket laid on a shelf by hand was gone later.
146. After "Take everything back" a really lost thing wasn't noticed.
147. A heap taken from a case was noted as one piece.
148. "Put the rest back" could put quest things into a chest. (Fixed another way.)
149. A missing chest would have swallowed what was sorted.
150. The mod did work at every change of place anywhere in the world.
151. After every raid the front door of the home stayed bolted.
152. After walking out of a raid it snowed indoors and a statue stood in a doorway.
153. Snow indoors went on through his lordship's walk.
154. His lordship could start a later night already worn out.
155. The first bell took the eighth one's statue away for good.
156. Your hands stayed locked for a second or two after walking between candles in a raid.
157. Somebody of the household could still be up in the first seconds of a raid.
158. Nine lamps you can't see burned on through every raid.
159. The peg stayed in a doorway after the night it was for.
160. The raid nights hadn't been measured with the two newest.
161. At the stroke of an hour, or after waiting, residents appeared or vanished a few steps away.
162. Servants vanished or jumped in the room you stood in as soon as you looked away.
163. Farther than 37 meters everything could appear in plain sight.
164. Loading a save inside the house made people jump to another place in front of you.
165. Called to the table or at dusk, people and windows moved as the light came back.
166. The morning after a night with one of them, she jumped away and back, and the windows changed in view.
167. A new day happened in plain view when you stayed at home all day.
168. The one great supper appeared before your eyes, and the laid table vanished.
169. Leaving in the middle of the great supper lost it for good.
170. The great supper could begin without one of them, who then spoke from an empty chair.
171. Following somebody's lead, she could appear at arm's length.
172. Wishing home by day, you stood nose to nose with somebody.
173. Day never became night while you stayed at home.
174. Waiting a whole day at home never made a new day.
175. Statue heads turned while you looked straight at them.
176. Then they hardly ever turned while you were at home.
177. Four statues had no heads after a short sleep.
178. Loading a save in the bathhouse mended the castle around you.
179. The brightness of the gentle and strong settings jumped, and went out of the door with you.
180. After a raid by day the air would jump from night to day. (Fixed another way.)
181. After a raid the sky in the porch could change in one blink.
182. The change could come at the start of the fade.
183. A dusk or a call to the table outlived your leaving.
184. You sat down at the head of the table and nothing happened.
185. Waiting in the barrow early on could leave a day sky at night.
186. Wishing home with his lordship still up locked you in the dark house.
187. A note about having slept wasn't cleared on a raid night.
188. New arrivals could appear in the open, 21 meters off.
189. The eighth one could appear at last time's corner in your view.
190. After the fourth moment the seventh walked at the door you had just shut for her.
191. Her chair could be turned while she sat in it.
192. The lady sat in her chair before the story let her.
193. 14 people instead of 13 when you came home in the evening with two companions.
194. In the evening the last newcomer of the staff never appeared and held up all after her.
195. The household stopped changing shifts while you sat facing the fire.
196. They worked facing whichever way they had arrived.
197. Somebody walked through the hall still sweeping.
198. The slow one arrived and turned round without working.
199. Some of them stopped dead in a doorway in front of you.
200. A newcomer pressed too early did nothing, or was never counted as met.
201. Her first moment could pass unnoticed.
202. After one question she turned her head after you for good.
203. The line for the morning after a raid was gone by the morning.
204. After a yes, she stayed without her guard until the next morning.
205. The bell could cut into a greeting.
206. After an update of a clothes mod, somebody could wear something else altogether.
207. A servant could be dressed finer than her mistress.
208. Boots, gloves or a collar that something took off stayed off.
209. One of them was dressed over and over out of sight.
210. A dress without a shape for her face went on all the same.
211. With a borrowed dress the safety net might always have chosen her own.
212. In the dark, from the side, two households couldn't be told apart.
213. The seventh or eighth could be asked only once an hour to go to bed, and others stayed up in the hall.
214. A meal never came while you sat and watched the table.
215. After waiting at the table, the old meal stayed until you looked away.
216. After a raid the meal was laid in front of you.
217. Most meals were cooked by nobody until the house was nearly full, and the same two cooked three running.
218. While a supper was laid and nobody sat, nobody cooked, bathed or ate.
219. Salt, flour, eggs and garlic went to the stillroom, not to the pantry by the pot.
220. A meal could appear or vanish while you looked from the far end of the table.
221. A dish was laid into something you had put on the table.
222. A loaf on the sill that nobody could take.
223. She could say a stock greeting of the game before her own first line.
224. Somebody moved in while you were out, and her bed and things were missing.
225. Sent to another corner, she stayed put or stirred the air.
226. If you walked out on an invitation, you were pulled back to bed anyway.
227. Two residents were missing in the bug report.
228. People who weren't there could chat.
229. "They wait two minutes" was five.
230. The seventh and the eighth could be cut off in the middle of a line.
231. One swing counted twice in a drill, and a blow could start a call that was thrown away.
232. Her gifts didn't match her words.
233. She promised a warm stone in the bed, and it never got there. (Fixed another way.)
234. A line about the snow promised more than the script does.
235. Whispers reached you in your own bed.
236. Statues turned once when you left and never again that way.
237. A far sound could come in the middle of somebody's words.
238. A third of the small changes couldn't be seen.
239. Sounds came from the room you stood in, or looked into.
240. The same door stood ajar at every other homecoming.
241. Choosing gentle straightened everything in front of you, or did the wrong thing while you were out.
242. Two seconds after a gesture another line landed on top of her answer.
243. With voices, perhaps nobody would ever have spoken, and nothing said why.
244. With voices, somebody could lose her ordinary game voice, or get a wrong one for good.
245. With voices, a line was cut off when the hour struck.
246. Two lines for one person in the same instant: one vanished.
247. After a load a talk menu could open by itself or before the house was awake.
248. A second press on a servant put the next line over the first.
249. A press in the instant she ended was held for up to 30 seconds.
250. Without voices each line asked one question too many.
251. If "somebody is speaking" ever got stuck, half the house would have waited forever.
252. The slate could practically never say that the hall had been mended.
253. The slate promised something from one of them, and she handed over something else.
254. Self-checks reported faults that weren't there.
255. The slate was tested against flags, never against the house.
256. Switched on by the bug-report power, the slate could say something untrue.
257. The candle's refusals reached through the whole castle and took your way back away.
258. The candle offered the whole castle before the hearth was lit.
259. Raising the candle brought back the story's first task.
260. The candle could be raised in the middle of a drill.
261. The same record numbers were used by the three helps.
262. After your best round nothing told you that you had earned the day's edge.
263. The board hung where you had to look for it.
264. The builder's report on the drills had no results.
265. One forecast could be read as if the attackers were already inside.
266. One of them told the same joke twice.
267. "Four thousand years" was said seven times.
268. Two nearly equal answers: "Nothing, yet".
269. Two nearly equal answers: "Good. I wanted that understood".
270. "Nobody ever did this before you" closed a dozen lines.
271. "We don't speak of it" ended nine lines.
272. "Don't tell X" ended three answers.
273. Rain in a place where it snows.
274. One of them had stood in two places at once.
275. A quote inside a line fell flat when read aloud.
276. The same whim with plants and icicles three times.
277. Two were cozy or all charm from the first word, one gave a feeling away.
278. A scene explained its own mood.
279. Two of them shared "one" for "I".
280. One word marked one of them, and others used it too.
281. The same small sentences from two people ("It tickles", "Leave it there", "And then?").
282. The same joke or picture from two or three people.
283. Turns of phrase used by several ("I've never been so", "Mind the", "I'm not an animal", "a very patient").
284. One joke told twice, and contractions from somebody who has none.
285. Four words from our own world, and brambles under snow.
286. Four lines that were lost or odd when spoken.
287. No test held that at most 13 are up when you come home, that the mistress is dressed finest, or that a number still means the same piece.
288. No test held the household's opinions of the two newest, or that no two of them share a face.
289. In the long simulated lives a rest in the pool gave no bonus. (Fixed another way.)
290. A test of the kitchen was out of date, and new ones had to go in.
291. The design document promised things nobody had built: silent steps, making way, a joke told otherwise, beds in use on a raid night, two who are never in one room.
