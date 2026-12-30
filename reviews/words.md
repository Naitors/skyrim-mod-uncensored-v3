# words: the eight residents read as one text

Reviewer `words`. Read: `data/voice-lines.json` (all 676 spoken lines), every greeting, "tonight" box and moment box in `tools/house_texts.py`, `tools/lady_texts.py`, `tools/guard_texts.py`, `tools/opinions.py`, `tools/servant_texts.py`, and the voice rules in `expansion-build.md`. Ids below are the topic ids without the `TMSay` prefix (`EiraXXX040` = `TMSayEiraXXX040`). Box text that has no id is given as `file:line`.

Nothing here can cost a save. Everything is "serious" (a rule of the player's is broken: "if two residents could swap a line, rewrite both"; "unnerving at first sight") or "minor" (polish). Certainty is "certain" for anything that is a matter of reading the words; where only a listen can tell, it says so.

Checked and clean, by script: Steinvor asks no question, has no sentence over ten words and never says please/sorry/feel. Isveig never says cold/freeze/frozen. Eira never says dead. Quintilla never says blood. No spoken line is over 200 characters. `consomme` and `3E 390` are respelled for the voice in `data/voices.json`.

---

## 1. Eight different people? (serious)

Covering the names, five are unmistakable in almost every line: **Steinvor** (no "I", numbers), **Linn** (literal questions), **Gudrun** (capitals, money), **Azhkarra** (no contractions, campaign words), **Maud** (flames, "love"). Three pairs bleed into each other.

### 1a. Isveig and Quintilla share "one" (the largest overlap)
Both are grand ladies; both say "one" for "I", and "I do / do go on". With the name covered these are Quintilla's:
- `IsveigX023` "One does so hate to be seen before one's dressed."
- `IsveigX094` "One so rarely meets with manners like that."
- `IsveigX086` "One tidies, and things turn up."
- `IsveigX003` "One doesn't mean to. One sees a whole row of them, all being so brave."
- `IsveigX008` "One has to be indoors to be somebody."
Quintilla has "one" in eight lines (`Quintil005, 008, 010, 028, 033, 059, 065, 066`). Smallest fix: "one" is Quintilla's alone; Isveig says "I", "people" or "a winter". Isveig keeps what is hers: winters, indoors, clear, not knowing what comfort is.

### 1b. Azhkarra and Steinvor both stand guard
Azhkarra is a housekeeper under a pact that forbids her to shed blood; guarding is Steinvor's whole being. These could be Steinvor's with the pronouns cut:
- `Azhkarr048` (night greeting) "I am awake. I am always awake. Go to bed. Nothing has come in, and nothing will." Compare `Steinvo043` "Nothing got in." and `Steinvo054` "Heard a noise, Relief. It was you. Go to bed."
- `Azhkarr028` "Your traps are wound and your door is shut. I checked." Compare Steinvor's greeting "All doors accounted for."
- `Azhkarr035` "You snore in two voices. I stood between them." and `Steinvo043` "You talk in your sleep. Didn't write it down." are the same wake-up joke (sleep noise, sentry).

### 1c. Eira and Maud both look him over by a light
- `EiraXXX038` (lead) "Come over to the light. I want to look at something." is Maud's line; Maud's own is `MaudXXX035` "Come over by the flame, love."
- Eira's partner greeting "Come here where the light is" and Maud's "Come where I can see it. No, closer." are the same request.
- `EiraXXX030` "You've been sitting with the others. Good. ..." and `LinnXXX027` "You sit with all of us. Good. ..." open identically.
- In the hall chats Eira is marked almost only by "dear": 8 of her 22 chat lines have it (`EiraXXX048, 049, 054, 059, 064, 065, 067, 069`), none of her 48 other lines do. "Hold still, dear." is said twice (`054`, `067`). It reads as a label, next to Maud's "love" and Quintilla's "darling".

### 1d. Single lines another resident could say
| id | line | who else |
|---|---|---|
| `GudrunX021` | "Straight through. Go on, laugh. It tickles." | Eira says the same two words in `EiraXXX040` "No. It tickles." |
| `IsveigX036` | "There. Nobody's dripping." | "There." is Eira's word by rule; Eira's own held line `EiraXXX029` also opens "There." Also Linn (dripping) |
| `GudrunX023` | "Try it by the fire. There. That was nearly a hand." | Eira's "There." again |
| `MaudXXX026` / `Quintil029` | both open "Leave it there." | each other; also `EiraXXX026` "Leave it a moment", `GudrunX024` "Just leave it there" |
| `MaudXXX003` | "One of the Brunns hums flat. I'm not saying which." | Eira: `EiraXXX003` "which Brunn is which... I shan't say." Same joke, same Brunns |
| `LinnXXX001` | "I asked the doorman how he stands it. He bowed. I think that was the answer." | Maud: `MaudXXX029` "Your doorman bowed. I took it as a yes." Azhkarra: `Azhkarr000` "I have explained flanking to him. He bowed." |
| `Azhkarr017` | "He bent for a coin." | Quintilla: `Quintil002` "he simply bent down for a coin." Same image for the same man |
| `LinnXXX017` / `IsveigX022` | "I asked it why. It hadn't noticed." / "I've spoken to the icicle. It says it was aiming." | each other: the weather misses the sweeper, she questions the weather |
| `Quintil000` / `Azhkarr001` | "Nine days! I've had colds that lasted longer." / "Nine days a Jarl. In the Deadlands we would call that a lunch." | each other: "nine days is shorter than X" |
| `GudrunX022` | "It's a draught with the best intentions." | Quintilla on Gudrun, `Quintil012` "a warm draught with opinions" |
| `Quintil060` / `LinnXXX050` | "And then?" | identical |
| `EiraXXX039` / `GudrunX054` | "Nothing, yet. I like to have it." / "Nothing. I just like to say it out loud before supper." | each other |
| `Azhkarr033` / `MaudXXX042` | "Good. I wanted that understood." / "Good. That's what I wanted to hear." | each other |

---

## 2. Unnerving first, lovable later (serious where marked)

- **Eira:** works. First greeting, neck measured first, "I'm noting it". Warmth is shown (pockets, doubled elbows). Clean.
- **Azhkarra (serious):** not unnerving at first sight, only rude. First greeting (`house_texts.py:87`) is a comic housekeeper with a rank. The one frightening fact about her (a Daedra who has read the no-bloodshed clause eleven times) is kept for the "tonight" box. After that her arc is good and the warmth is shown.
- **Maud (serious):** the first greeting (`house_texts.py:166`) is cosy from the first word. Her rule is "spooky because she is accurate"; the accuracy only starts in the second greeting ("I knew before you did"). First sight needs one accurate thing she should not know.
- **Gudrun:** never unnerving in words; the stage directions (forge lit by nobody) do it. Lovable from the second sentence. This matches her written voice ("like a window opening"), so I would leave it, but she is the one of the eight who does not meet the rule. `GudrunX029` "I've never felt so looked after" tells the feeling instead of showing it.
- **Quintilla (serious):** first greeting (`house_texts.py:318`) is all charm. The teeth arrive in moment 2 and in `Quintil029` ("enjoying the pulse"). First sight needs the pulse.
- **Linn:** the best of the eight on this rule. Clean.
- **Isveig:** ice lines are right. Afterwards she is the most whimsical speaker in the house; three separate lines have her reasoning with a plant or an icicle (`IsveigX022`, `IsveigX031`, `IsveigX081`). `IsveigX030` "I know how that is" tells.
- **Steinvor:** the first greeting (`guard_texts.py:5`) ends "I'd been saving the word", which gives away the loneliness at first sight; it belongs after moment 1. Otherwise clean.
- **Told, not shown:** Maud moment 4 (`house_texts.py:238`) "Don't look like that, it's romantic."

---

## 3. Tics shared across speakers

1. **"Nobody ever did this before you" as the closer (serious, it is the house's one engine).** `Azhkarr018` "Nobody had asked me that before", `Azhkarr024` "It has not been held before", `EiraXXX015` "I've never had anyone to make towels for", `EiraXXX024` "Nobody ever puts in pockets", `LinnXXX003`, `IsveigX048` "You're the first to ask", `IsveigX076`, `Steinvo049` "I've never had one", `Steinvo073`, `Steinvo119`, `GudrunX040` "first time I've been able to say so", `GudrunX018`. Worst case: **three women get the same beat about their paper**: `Azhkarr047` "You signed the line. Nobody else ever read that far."; Quintilla moment 4 (`house_texts.py:390`) "Read it first. You're the first of them who would."; Steinvor's paper greeting (`guard_texts.py:7`) "You read my slate. All the way down the wall. Nobody ever has."
2. **"I've never been so X"**: `Azhkarr031`, `MaudXXX008`, `MaudXXX013`, `GudrunX029`. Four uses, three people.
3. **"We [don't speak of it]." as the dry last sentence**: `MaudXXX011` "We understand each other.", `Quintil009` "have an understanding", `LinnXXX004` "We have an arrangement.", `Azhkarr019` "We do not speak of the buckle.", `GudrunX012` "We don't speak.", `IsveigX002` "We don't mention her at table.", `IsveigX026` "We've never discussed the distance.", `EiraXXX045` "We've agreed not to settle it.", `Steinvo013` "We're very close." Nine lines, eight people.
4. **"Mind the [my signature thing]. [dry tail]" on touch**: `EiraXXX027`, `Quintil027`, `Steinvo035`.
5. **"Don't tell X" in moment answers**: `EiraXXX040`, `LinnXXX037`, `Steinvo047`.
6. **"Four thousand years"**: `EiraXXX041`, `Azhkarr015`, `GudrunX005`, `GudrunX018`, `GudrunX031`, and Gudrun's moment 3 box. Four times from Gudrun alone.
7. **"I did the decent thing. I'm not an X."**: `GudrunX004` "I'm not an animal." and Quintilla's tonight box "I'm not a savage."
8. **"a very patient ..."**: `EiraXXX044` "a very patient subject" and Linn moment 3 "a very patient heron". Narration for the two: "cool and very clean" / "cool and very strong".
9. **Maud's "Well."** is hers and good, but `MaudXXX005` and `MaudXXX020` are the same joke ("That's not X. Well. It's an X.").
10. **Azhkarra's contractions.** Her delivery note says none. Seven lines have them. In the moments (`026, 042, 044, 046`) it reads as her guard dropping, which is good; in ordinary talk (`003`, `027`, `057`, and the paper greeting "I'm not obliged") it is a slip.
11. **Modern or out of world:** `GudrunX025` "full dance card" (a ballroom idiom from a 4,000-year-old smith); `Azhkarr020` "not my department"; `LinnXXX052` "Tuesday" (Isveig says "Fredas"; the day is Tirdas); `Quintil016` "better than the theatre" (stock phrase).
12. **Quintilla's "A little bat told me"** opens all six forecasts (`Quintil020`-`025`). A formula is fine; six identical openings on six evenings is the nearest thing in the house to a nursery rhyme.

---

## 4. Castle, older house, contradictions

- **Six, now eight (likely, depends on when the line fires):** `Azhkarr027` "Your attention is divided among six" and `Quintil030` "Six of us" are wrong once Isveig and Steinvor can be sat with. Nothing in `tools/` swaps them.
- **Spelling is two countries (certain, visible in subtitles):** the six use British spelling (`draught` at `house_texts.py:186, 272, 336`; `colour` 210, 496; `harbour` 402, 403, 612; `recognised` 325; `practising` 426; `apologise` 484; `theatre` 340) while the same six also say `draft` (`Azhkarr016`, `MaudXXX018`, `Quintil007`), and Isveig and Steinvor are American (`harbor`, `apologized`, `armory`, `gray`). Pick one; the brief says American.
- **Older house showing through:** `EiraXXX006` "climbing through brambles" (far-north coast under snow); `LinnXXX000` "the White River" (a long way south of this castle; fine as a list, but it is the old address); `LinnXXX015`, `LinnXXX031` "every wet night", "it was raining" (here it would snow; Linn says herself she can only go where rain can, so this may be deliberate).
- **Linn's where:** "looked up a well at a ceiling for four hundred years" (moment 2) against "You were holding me. In the fall. The whole time." (`LinnXXX061`) and Isveig's "held her still in the fall for three hundred winters" (`IsveigX019`). "All water is one water" covers it, barely.
- **Steinvor's where:** stood "in the garden with her back to the ice" (build file; Hrodgir's line in `opinions.py`), but `Steinvo009` "Held this hall until the roof came in", `Steinvo063` "Held a door", plinth in the hall. Reads as two posts; one clause would settle it.
- Dates agree: Quintilla 240 years, lease, 3E 390; ice 300 winters; Hrodgir 61 years; the Vigil list (vampire fourth, two names short).

---

## 5. Said aloud

- `Azhkarr013` "One. Every. Where." Three stops; a voice will say "one... every... where" and the sense (one glass per room) is lost even on the page.
- `LinnXXX042` "none of the others' say": the possessive cannot be heard; it sounds like a grammar slip.
- `IsveigX078` "Shut the... ...No." becomes two ellipses back to back after `voice.py:125`. Only a listen can tell; likely a hiccup.
- `EiraXXX028`, `EiraXXX048`, `GudrunX041` "Mm." / "Mm?", and "Hm." in Eira's greeting: many voices spell or swallow these. Only a listen can tell; a `say` entry would fix all at once.
- `voice.py:123` lowers capitals only for words of three letters or more. `GudrunX029` "MY" and `Quintil032` "DO NOT" go to the model as "MY" and "DO not". Only a listen can tell.
- One-word lines (`Steinvo089`-`096`, "There.", "Honey.", "Stand.", "And?") are under half a second; short clips are where voices glitch. The tool's own length check should catch it.
- `EiraXXX028` "That's a shoulder that knows about work. Mine, I mean." is hard to follow by ear: whose shoulder is only clear on the third sentence.
- `GudrunX014` "I've told him, son, you can just ask." has speech inside speech with no quotes; flat when read.

---

## The 40 lines most worth changing, ranked

| # | id | current line | problem | suggested line |
|---|---|---|---|---|
| 1 | `IsveigX023` | She stood with her back to the ice for three hundred winters. It's the most courteous thing anybody has done for me. One does so hate to be seen before one's dressed. | Quintilla's "one"; swappable | She stood with her back to the ice for three hundred winters. It's the most courteous thing anybody has done for me. I wasn't nearly dressed. |
| 2 | `IsveigX094` | It's whole down there again, to the last stone. I went to the bottom step and said good evening, and nobody stirred. One so rarely meets with manners like that. | same | It's whole down there again, to the last stone. I went to the bottom step and said good evening, and nobody stirred. I'd call that manners. |
| 3 | `house_texts.py:166` (Maud, first greeting) | Don't hover in the door, love, you're in my light. Well. Not my light. Come in where there's a flame and let's have a look at you. | cosy at first sight; nothing accurate | You stood on the stair for a count of nine, love, with your hand on the latch. I had you from the candle behind. Come in where there's a flame and let's have a look at you. |
| 4 | `house_texts.py:318` (Quintilla, first greeting) | It says DO NOT. In fairness, it doesn't say what. Sit down, you're making the cellar look untidy. What year is it? No. Don't. Pour first. | all charm, no teeth | It says DO NOT. In fairness, it doesn't say what. Sit down, I can hear your pulse from here and it's fidgeting. What year is it? No. Don't. Pour first. |
| 5 | `house_texts.py:87` (Azhkarra, first greeting) | Warden. I am Azhkarra, Kynreeve, of the Gate of Ash. I have held a breach against four hundred. I am to keep your chambers. Take off your boots. | rude, not unnerving | Warden. I am Azhkarra, Kynreeve, of the Gate of Ash. I have held a breach against four hundred. I am to keep your chambers and shed no blood in them. I have read that clause eleven times. Take off your boots. (check the box length limit) |
| 6 | `Azhkarr047` | You signed the line. Nobody else ever read that far. | one of three "you're the first to read my paper" | You signed the line. I watched you find it. |
| 7 | `house_texts.py:390` (Quintilla, moment 4) | "Sign there. Read it first. You're the first of them who would." | same beat | "Sign there. Read it first. I'd think less of you otherwise." |
| 8 | `guard_texts.py:7` (Steinvor, paper greeting) | Relief. You read my slate. All the way down the wall. Nobody ever has. | same beat | Relief. You read my slate. All the way down the wall. It's a long wall. |
| 9 | `Azhkarr048` | I am awake. I am always awake. Go to bed. Nothing has come in, and nothing will. | Steinvor's job and nearly her words | I am awake. I am always awake. Go to bed. I made it this morning and it has not been used. |
| 10 | `EiraXXX038` | Come over to the light. I want to look at something. | Maud's line | Come here and stand straight. I want to look at something. |
| 11 | `GudrunX021` | Straight through. Go on, laugh. It tickles. | "It tickles" is `EiraXXX040` | Straight through. Go on, laugh. I always do. |
| 12 | `IsveigX036` | There. Nobody's dripping. I'd been so worried about that. | "There." is Eira's; both held lines open with it | Oh. Nobody's dripping. I'd been so worried about that. |
| 13 | `GudrunX023` | Try it by the fire. There. That was nearly a hand. | Eira's "There." | Try it by the fire. NOW. That was nearly a hand. |
| 14 | `MaudXXX003` | One of the Brunns hums flat. I'm not saying which. | Eira's joke (`EiraXXX003`) | One of the Brunns hums flat. I can see it in the flame nearest him. It winces. |
| 15 | `LinnXXX001` | The ones in the niches are so still. I asked the doorman how he stands it. He bowed. I think that was the answer. | third "he bowed, I took it as an answer" | The ones in the niches are so still. I asked the doorman how he stands it. He bowed. I waited for the rest. I am still waiting, and so is he. |
| 16 | `Azhkarr017` | The sweeper. He was in the path of a swinging blade. He bent for a coin. I have written to the Gate of Ash to ask what he is. | coin is `Quintil002` | The sweeper. He was in the path of a swinging blade. He stopped to look at a moth. I have written to the Gate of Ash to ask what he is. |
| 17 | `IsveigX022` | An icicle as long as a sword let go above the man with the broom. He'd stopped a step short, to sneeze. I've spoken to the icicle. It says it was aiming. | same shape as `LinnXXX017`; third time she talks to an object | An icicle as long as a sword let go above the man with the broom. He'd stopped a step short, to sneeze. That one took me all winter. He didn't even look up. |
| 18 | `Quintil000` | Nine days! I've had colds that lasted longer. | same joke as `Azhkarr001` | Nine days. And four thousand years of complaining about it. I do admire stamina in a man. |
| 19 | `GudrunX025` | You've a full dance card. I don't mind. I was never one for dancing. I'll take the hammer hours. | ballroom idiom | You've a lot of irons in the fire. Good. I never trusted a man with one. I'll take the hammer hours. |
| 20 | `Azhkarr027` | Your attention is divided among six. I have drawn up a rota. I'm not going to show it to you. | wrong count with eight; contraction | Your attention is divided among the household. I have drawn up a rota. I will not show it to you. |
| 21 | `Quintil030` | Six of us. In my day that was a quiet household. | wrong count with eight | So many of us. In my day that was a quiet household. |
| 22 | `LinnXXX052` | It was a Tuesday. I remember it. | not a day in this world | It was a Tirdas. I remember it. |
| 23 | `Azhkarr013` | The tenant leaves glasses. One. Every. Where. | unclear on the page, worse aloud | The tenant leaves glasses. One to a room. I have counted the rooms. |
| 24 | `LinnXXX042` | It says the one thing none of the others' say. | cannot be heard | It says the one thing none of their papers say. |
| 25 | `IsveigX003` | I've put out a good many candles in this house. By sighing. One doesn't mean to. One sees a whole row of them, all being so brave. | Quintilla's "one" | I've put out a good many candles in this house. By sighing. I don't mean to. I see a whole row of them, all being so brave. |
| 26 | `IsveigX086` | They've seen to the cellar. I'd mislaid a hand down there, behind the racks, and it came back by itself. It's only housekeeping. One tidies, and things turn up. | same | They've seen to the cellar. I'd mislaid a hand down there, behind the racks, and it came back by itself. It's only housekeeping. You tidy, and things turn up. |
| 27 | `IsveigX008` | There's a great deal of me outdoors, all the way to Atmora, and nobody's ever been introduced to any of it. One has to be indoors to be somebody. | same | There's a great deal of me outdoors, all the way to Atmora, and nobody's ever been introduced to any of it. It takes a roof to be somebody. |
| 28 | `guard_texts.py:5` (Steinvor, first greeting) | ...Steinvor. I hold the lady's door. I'll call you Relief regardless. I'd been saving the word. | lonely at first sight, and told | ...Steinvor. I hold the lady's door. I'll call you Relief regardless. It's the word I've got. |
| 29 | `house_texts.py:238` (Maud, moment 4) | "...It'll burn as long as you do. Don't look like that, it's romantic. Put it by the bed..." | tells; modern | "...It'll burn as long as you do. Don't look like that, I mean it nicely. Put it by the bed..." |
| 30 | `GudrunX029` | They sent bailiffs. For MY nine septims. I've never felt so looked after. | tells; fourth "never been so" | They sent bailiffs. For MY nine septims. I'd have fed them, if I could hold a ladle. |
| 31 | `MaudXXX013` | She put out my work candle with her sleeve and didn't notice. I've never been so offended. I quite like her. | "never been so" (also `MaudXXX008`, `Azhkarr031`) | She put out my work candle with her sleeve and didn't notice. I was offended for a week. I quite like her. |
| 32 | `MaudXXX008` | Tallow burns slow when it's this cold, and I see further by it. There's a whole sea out there. I've never been so surprised by anything as by how much of it there is. | same; long last sentence | Tallow burns slow when it's this cold, and I see further by it. There's a whole sea out there. Nobody said. You'd think somebody would mention a thing that size. |
| 33 | `Azhkarr020` | I put a thing back where it belongs last night. It went off again. That is not my department. | modern; she has her own phrase (`Azhkarr071`) | I put a thing back where it belongs last night. It went off again. That is outside my terms. |
| 34 | `Azhkarr003` | The Kyn keep their word. It is the only true thing mortals have ever said of us. I'd like you to remember it was a lawyer who found a use for it. | contraction in plain talk | The Kyn keep their word. It is the only true thing mortals have ever said of us. I would like you to remember it was a lawyer who found a use for it. |
| 35 | `Azhkarr057` | It doesn't say. It says "her". | contraction | It does not say. It says "her". |
| 36 | `GudrunX022` | Cold? Sorry. It's a draught with the best intentions. | "a draught with X" is `Quintil012`; spelling | Cold? Sorry. That's only me meaning well. |
| 37 | `Steinvo035` | Mind the moss. It joined up eighty winters ago. Never missed a watch. | third "Mind the..." touch line | That's the moss. Joined up eighty winters ago. Never missed a watch. |
| 38 | `Quintil029` | Leave it there. I shan't do anything with it. I'm only enjoying the pulse. | opens like `MaudXXX026` | Don't take it away. I shan't do anything with it. I'm only enjoying the pulse. |
| 39 | `EiraXXX028` | Mm. That's a shoulder that knows about work. Mine, I mean. Thank you. | muddled by ear; "Mm" | That shoulder has lifted a great many people. Mine, not yours. Thank you. |
| 40 | `IsveigX030` | Snowberries. They came up through the step this morning and waited there to be noticed. I know how that is, so I've brought them to you. | tells | Snowberries. They came up through the step this morning and waited there to be noticed. I've stood on that step. So I've brought them to you. |

### Not in the 40, cheap to do with them
- Eira's "dear": cut it from `EiraXXX049`, `059`, `064`, `065`; keep it in `048`, `054`, `069`; change `EiraXXX067` to "Stand as you are. I'm only measuring."
- `EiraXXX030`: "You've been sitting with the others. I can tell by your elbows. You come back with more to mend." (drops the "Good." it shares with `LinnXXX027`)
- `Quintil060`: "And having bowed?" (so it isn't `LinnXXX050`)
- `Quintil016`: "The man with the broom. I've stopped trying. I simply watch. I have paid for a box and seen less."
- `MaudXXX020`: "There's a bottle on the shelf by my door with your name on it. In cord. I don't do letters."
- Quintilla's tonight box: "Nobody's hurt. I have a lease to think of." (so it isn't Gudrun's "I'm not an animal")
- Azhkarra's paper greeting (`house_texts.py:87`, third in the list): "I'm not obliged" to "I am not obliged".
- `IsveigX078`: "Are you going? ...Shut the door. ...No. Leave it. ...I'd like to hear you come in."
- One spelling for the whole house (American: draft, color, harbor, recognized, practicing, apologize, theater).
- Vary three of the six "A little bat told me" openers, for example "The bats are back." and "My bat again."
