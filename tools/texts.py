"""Every word in the mod that isn't inside a script. Plain Python so the pages can be checked, counted and reused."""

HAND = "<font face='$HandwrittenFont'>"
def note(*paras): return HAND + '\n\n'.join(paras) + '</font>'
def pages(*pp): return '[pagebreak]\n'.join(pp)
def title(t): return f"<p align='center'><font size='26'>{t}</font></p>\n<p align='left'>\n"

BOOKS = {}   # edid -> dict(name, text, model, ...)
def book(edid, name, text, look='note', **k): BOOKS[edid] = dict(name=name, text=text, look=look, **k); return edid

# ------------------------------------------------------------------ how it starts
book('TM_Letter', 'Letter from Dawnstar', note(
    "To whoever the courier found,",
    "I am Ingmund Thrice-Sealed, executor of estates, Dawnstar. It is my solemn duty to inform you that Hrodgir Tallow-Hand is dead, that he left a will, and that you are in it.",
    "You will say you never met him. The will expects this. It reads: \"To the first traveler my courier meets who still has both hands and asks no sensible questions.\" The courier was confident.",
    "You have inherited one stone property. It is very old, holds its temperature, and the neighbors are quiet. There is a staff. They came with the building.",
    "The candle is enclosed. Hold it and wish to be at work. I am told it knows the way.",
    "There is no fee. Please do not write back.",
    "Ingmund",
    "The will also says, \"Count the lights.\" I don't know what it means and have decided not to."), which=2)

# ------------------------------------------------------------------ the ledger
L = []
def ledger(*pp): e = f'TM_Ledger{len(L)}'; L.append(e); return book(e, "The Warden's Ledger", HAND + pages(*pp) + '</font>', 'ledger', fixed=True, which=1)

ledger(
    "If you are reading this I am dead, or at any rate not available.\n\nYou'll have been in a barrow or two. Door sealed four thousand years, nobody home, and every candle lit. You must have wondered. Everyone wonders. Nobody asks.\n\nIt was me. Now it's you.",
    "RULES OF THE HOUSE\n\nOne. A lit candle is a sleeping room.\n\nTwo. Put it out and the room gets up.\n\nThree. Light it and they lie back down. They won't hold it against you. They don't hold much.\n\nFour. Count the lights. Seven is a good number. One is a number. Never none.\n\nFive. There are two Brunns. Don't ask which.",
    "The living come for the grave-goods. They come at night, as if it weren't dark in here all day. See them out. How is between you and your conscience, but a dead robber tells nobody. A frightened one tells everybody, and then you get a quiet month.\n\nOne, Two and Three have burned down while nobody was here. See to those first. The candle that brought you will do it.",
    "THE STAFF\n\nHALDREK, at the door. Was a doorman. Is a doorman. Bows to everyone, robbers included. It's mostly the neck, these days. I've stopped correcting it.\n\nTHE LITTLE THANE, long hall. Ruled eleven people and a goat. Comes apart when touched. Put his head where his head goes and he sees to the rest.\n\nBRUNN and BRUNN, archers. Each will tell you the other one is the other one.",
    "SIGGA TWICE-BURIED, the good niche. The first time was a misunderstanding. Slow to get up, worth the wait. Something warm on the ledge helps. She doesn't eat it. She likes to be asked. Stand behind her.\n\nTHE HONOR GUARD, his lordship's room. Two of them. They have never once been needed. Be gentle.\n\nHIS LORDSHIP. Jarl Hakkeld, called the Brief. Held the high seat nine days. He is the reason there are seven candles and not one. Leave him be.",
    "They sleep standing. It saves on linen.\n\nUSEFUL PHRASES\n\nDir volaan. \"Die, intruder.\" Also, good morning.\n\nAav dilon. \"Join the dead.\" It's an invitation. Decline politely.\n\nUnslaad krosis. \"Unending sorrow.\" Haldrek says it when he steps on your foot.",
    "Go on. Put one out. Everyone wants to. Do Candle 4, they're good lads.\n\nThen light it again before they start to feel responsible.",
    "There is a shelf behind you with a blade hub on it. There are five stone sockets about the place with nothing in them. You'll work it out.\n\nWhen you're ready for company, pull the chain. They always seem to be waiting for it. I never found out why.")

ledger(
    "FOR THE MORNING AFTER YOUR FIRST LOT\n\nI wrote this one ahead, so if they won, turn back a page and we'll say no more about it.\n\nIf they didn't: there. You were the thing in the dark. How was it?",
    "Now tidy up. It's most of the work.\n\nShut the front door. Wind the traps. If the Thane is in pieces his head will be on the bench across from his plinth. It rolls there. I've never asked how.\n\nWhat they dropped is yours by custom. I kept a box for it in the porch and wrote Lost Property on it, in case anyone came back for something. Nobody has.",
    "The next lot will be better than the last. They always are, until they aren't.\n\nThere's a good cup on the table. It has no other use. Set it on the pedestal in the offering room and see who can walk past it.\n\nThe ones who mean business fix the first trap they find. So let them find one.")

ledger(
    "PROFESSIONALS\n\nI liked them best. They plan. You can't surprise a fool, he's surprised already.\n\nThere's a kettle on the hearth, if you've not used it. It was never for me.",
    "In a day or so you'll hear the bell and nobody will have pulled it. Stay where you are. Leave the chain alone.\n\nShe's slow on the steps. Count to a hundred before you worry and then count it again.")

ledger(
    "So you've met.\n\nHer mother came, and hers. I used to light the hall ahead of them. They never once looked round to see who was doing it. That was how I knew they knew.",
    "PRIESTS\n\nYou'll get one eventually. He'll bring his own light and he'll mean well by it.\n\nPriests are easy. Give them what they came for.")

ledger(
    "Well.\n\nIn sixty-one years I managed that twice, and the second time the priest had a cold and couldn't see much.\n\nNobody hurt, nobody chased, nothing broken. You could eat off this floor. Don't. But you could.",
    "WHEN THEY COME IN NUMBERS\n\nThey'll come in two lots. Someone clever always keeps a second lot.\n\nYou have five parts and five sockets now. Use the lot. Wake who you need and let the rest sleep. And whatever else you do tonight, count.")

ledger(
    "A priest is only a man with a candle. We've that in common.\n\nThe ones who light things can be led about by the dark. Put one out behind him and he'll go back for it. He can't help it. Neither could I.",
    "WHEN THEY COME IN NUMBERS\n\nThey'll come in two lots. Someone clever always keeps a second lot.\n\nYou have five parts and five sockets now. Use the lot. Wake who you need and let the rest sleep. And whatever else you do tonight, count.")

ledger(
    "The law says the niches are for lords, and for those who fell beside them. It says nothing about the man who dusts.\n\nSixty-one years. I know every stone in here and there isn't one with my name on it. The healer in Dawnstar gives me until the thaw, and she was being kind about the thaw.",
    "So I died, on paper, so that you'd come. And I sold the map, so that they'd come. And while you were all busy with each other I meant to walk in, lie down in the empty one, and be no trouble to anybody.\n\nI didn't think you'd be good at it.",
    "The eighth candle never had an owner. I used to dust it and not think about it.\n\nIt's your house. You can light it. You can give me my own back and I'll work until I stop. Or you can pull the chain and I'll go; I know what it means, I hung it.\n\nI won't say which. I'd only say it badly.")

END = {1: ("There is a line here in a different hand, very large, cut more than written, as if by someone who last held a pen four thousand years ago.\n\nHRODGIR. WARDEN. FELL HERE.\n\nUnder it, smaller:\n\nit was the thaw. it counts.",),
       2: ("I've put myself down for the gallery and the lord's room. You have everything south of the Brunns, when you're in, and nothing at all when you aren't.\n\nThere's another candle on the lectern. I had it made years ago. I thought it would be for my replacement and I was right, I only had the order wrong.",
           "When it comes, it comes. I know which niche. You know which candle. We needn't discuss it."),
       3: ("The last page has been cut out, neatly, with a good knife.\n\nIn the place where it was, a pressed flower and a scrap of paper:\n\nLeft the place as I found it. The kettle wants descaling. He takes the draft very personally. Good luck.",)}
REP = ("People have stopped coming along the coast road after dark. In Dawnstar they tell each other the lights go out one at a time, and that someone is doing it. They're afraid of you. They sleep better for it, oddly. A thing that has a warden is a thing that's shut.",
       "Every trap wound. Every wick trimmed. The door closes without a sound. I've seen lords buried with less care than you give the urns. Nobody living will ever know how well this is done. The rest of us noticed.",
       "Haldrek has been seen to wave. The Thane has left something on his plinth for you; it's a button, and he won't say whose. Whoever told you the dead don't hold much was going easy on you. They hold that.")
for e in (1, 2, 3):
    for r in range(3): ledger(*END[e], REP[r])

# ------------------------------------------------------------------ Ketil
def pair(name, base, head, lines, blurb=''):
    out = []
    for a in range(6):
        for b in range(6):
            body = [lines[a]] if a == b else [lines[a], lines[b]]
            out.append(book(f'{base}{a}{b}', name, note(*head, *body)) if a <= b else None)
    return [x or out[(i % 6) * 6 + i // 6] for i, x in enumerate(out)]

J1 = pair("Ketil's Journal", 'TM_J1_', (
    "Rulf says nobody robs this one because it's cursed. I say nobody knows it's cursed because nobody's robbed it. He's still thinking about that.",
    "Went in. Door wasn't locked. A dead man bowed to me. I bowed back. You do, don't you."), (
    "The candles go out. Not all at once. One, then a wait, then one more. That's what I keep telling them. Somebody is DOING that.",
    "There's a blade in the hallway. Whoever looks after it should be proud.",
    "Not one working trap in the place. Standards have slipped.",
    "There's a person in there. Just a person. I felt better for a bit. Then I thought about it.",
    "Nobody was hurt. I want that written down. We all just remembered something we had to do outside.",
    "I hit a skeleton and it fell over. Then it got its head back. It didn't even look angry. It looked PATIENT."))
J2 = pair("Ketil's Second Journal", 'TM_J2_', (
    "They've hired me as an expert. I was in there about as long as it takes to boil an egg, but I came out, so.",
    "Vesna's got a drawing of the whole place. Every hall, every niche. I asked who draws a map of a tomb. She said, someone who's dusted it."), (
    "I told her the cup was bait. She said it was GOLD bait.",
    "The one at the door has a hat now. He seems happier.",
    "Vesna fixed a trap in four breaths and turned round to see if we'd watched. That's when the other one went.",
    "Saw the person again. Waved. Nothing. I expect they're working.",
    "Seven of us have been in there now, counting twice for me, and nobody's come to any harm. You'd think that would make it less frightening.",
    "I've started counting the candles. I don't know why. It feels like somebody ought to be."))
BASE3 = ("Working for a priest. Brother Aldous says the dead only rise because nobody lights them a candle or says a kind word. I said somebody lights the candles. He went quiet, and then he asked me to carry the bag.",)
J3 = [book('TM_J3_0', "Ketil's Third Journal", note(*BASE3, "We walked in and every light was burning and they were all lying there with their arms crossed, neat as you like. He cried a little. Then we left. Best job I ever had.")),
      book('TM_J3_1', "Ketil's Third Journal", note(*BASE3, "He went round lighting them and somebody went round after him putting them out. Nobody got hurt and nobody got anywhere. He says it was the most honest argument he's had in years.")),
      book('TM_J3_2', "Ketil's Third Journal", note(*BASE3, "He says he'll pray for whoever's down there. I said they seem to be doing fine."))]
J4 = book('TM_J4', "Ketil's Fourth Journal", note(
    "The Captain has a floor plan, a schedule, and no questions for the expert.",
    "She says it's darkness keeps them asleep. It's written on the plan. I said I thought it was the other way about. She said it was written on the PLAN.",
    "There's an old man come along with us. No blade. He's carrying a blanket. I asked him if he'd been before and he said, \"Once or twice.\""))
book('TM_KetilLetter', 'Letter from Ketil', note(
    "To the Warden,",
    "I have been inside your barrow four times, which I believe is more than most people who aren't buried in it. I know the hall, the blade, the other blade, and where not to stand. I am punctual at leaving.",
    "I would like to be considered.", "Ketil",
    "I don't need a niche. Not yet. I'm only saying I noticed there are some nice ones."))

# ------------------------------------------------------------------ small papers
book('TM_VisitNoteBook', "A Folded Note", note(
    "For Grandmother Sigga, from Hildrun, as every year.",
    "My mother brought you something warm, and so did hers, for the trouble of being buried twice. I'm slower on the steps now. If I miss a winter, it isn't that I forgot.",
    "Whoever keeps the lights: thank you. It makes the hall look less long."), fixed=True)
book('TM_NoteAmongst', 'Note Tucked in a Book', note(
    "She was no trouble. Stayed for months. Wrote everything down. Haldrek still looks up when the door goes.",
    "She got most of it right. They do take turns getting up. She never asked who told them whose turn it was."))
book('TM_NinthNote', 'Note Under a Candle', note("Not mine. Not yours. I leave it be."), fixed=True)
book('TM_SlipperNote', 'Note in a Slipper', note("Four thousand years of quiet and you want to wear boots."))
book('TM_NoteGoat', 'Note Tied to a Gatepost', note(
    "LOST. One goat, brown, answers to nothing.", "If found please do not eat. If eaten please say.",
    "Added underneath: Found. She walked out of a hole in the hill by herself with a very straight back. She has been different since. Won't say what she saw."))
book('TM_NoteBard', 'A Page of Verse', note(
    "On the Acoustics of a Certain Tomb", "I sang one note and it came back improved.\nI sang it twice. The echo was not moved.\nI sang a third. A slow and steady clap.\nI've played to worse. I didn't take the wrap.",
    "NOTE TO SELF: nothing rhymes with 'sarcophagus'. Leave quietly, as I did."))
book('TM_NoteTax', 'Form of Assessment, the Pale', pages(
    title('FORM OF ASSESSMENT') + "Hold of the Pale. To be completed by the occupier.\n\nName of property: Tallowmound\n\nNumber of hearths: One\n\nNumber of windows: None. (Commendable.)\n\nNumber of residents over the age of fourteen: Eight, by a wide margin.",
    "Livestock: One goat, stone.\n\nIs any part of the property used for trade? Not willingly.\n\nHas any resident been absent for more than four thousand years? See attached sheet. (No sheet is attached.)\n\nAmount owed: Nothing. The assessor was shown out with such courtesy by the doorman that he didn't like to raise it.</p>"), 'note')
book('TM_NoteLost', 'A Traveler\'s Apology', note(
    "Sorry. I was looking for the Hall of the Dead in Windhelm, for my aunt. I took the wrong turning at the wrong cliff.",
    "Your man on the door was very kind about it. He pointed. I hope he gets his arm back on."))
book('TM_NoteNobody', 'A Blank Sheet of Paper', note(
    "There is nothing written on it. It is very cold, as if it had been carried a long way in the snow by someone without a pocket."))
REG = [book('TM_Regular0', 'A Receipt, of Sorts', note("One (1) torch, dropped. One (1) boot, left. I was only seeing if my friend was still in there. He was never in there. I don't have a friend. Good night.")),
       book('TM_Regular1', 'A Scrap of Paper', note("This time I wasn't robbing anybody. I was going past. I was going past inside.")),
       book('TM_Regular2', 'A Folded Scrap', note("Same time next month? Not that I'm coming. Only the lads were asking.")),
       book('TM_Regular3', 'Terms and Conditions', note("1. We come in. 2. You do the candles. 3. We leave. 4. Nobody mentions the skeleton.\n\nIf this suits, do nothing."))]

# ------------------------------------------------------------------ the complaints: plain, with a sweetroll, and with a sweetroll and three hats
C = ("THE COMPLAINTS OF HAKKELD, JARL NINE DAYS, SET DOWN BY HIMSELF\n\nThe first. The draft.", "The second. The draft, again.", "The ninth. That it was nine days and not ten. Ten is a reign.",
     "The forty-first. That Brunn hums.\n\nThe forty-second. That the other Brunn joins in.", "The hundred and twelfth. That the goat has a statue.", "The three-hundredth. That I was promised a statue.\n\nThe three-hundred-and-first. That I have seen the statue.",
     "The last. That the new Warden has cold hands. It may stay.")
def complaints(edid, skip, extra=''): book(edid, "Fresh Stone Tablet", "<p align='left'>" + pages('\n\n'.join(c for i, c in enumerate(C[:4]) if i not in skip), '\n\n'.join([c for i, c in enumerate(C[4:], 4) if i not in skip] + ([extra] if extra else []))) + '</p>', 'tablet', fixed=True)
complaints('TM_Tablet0', ()); complaints('TM_Tablet1', (4,), "Struck out, with some care: one complaint. There are crumbs in the lettering.")
complaints('TM_Tablet2', (4, 2), "Added. That the doorman has three hats and I have none. This is not a complaint. It is an observation. I will know if it is ignored.")

# ------------------------------------------------------------------ messages: text and buttons
M = {}
def msg(edid, text, *buttons, conds=None, quest=None): M[edid] = dict(text=text, buttons=list(buttons) or ['Ok'], conds=conds or {}, quest=quest)
msg('TM_WishMenu', "The flame stands up very straight, as if it had been asked something.", 'Wish to be at work', 'Only the light', 'Wish to be home', 'Remember this place', conds={2: ('on', 'TM_HomeG'), 3: ('on', 'TM_SkyG')})
msg('TM_PartMenu', "You're carrying more than one part. Which goes in?", 'Blade hub', 'Spear crank', 'Dart bellows', 'Oil jar', 'Gate weight', 'Nothing', conds={i: ('item', i) for i in range(5)})
msg('TM_SignText', "CLOSE THE DOOR.\nTHE DEAD FEEL IT.")
msg('TM_GoatText', "HERE STANDS GOAT.\nSHE KEPT THE HALL WHEN HE WAS OUT.\n\nWorn smooth between the ears. You are not the first.")
msg('TM_SlabText', "HAKKELD, JARL.\n\nThere is a great deal of empty stone after that, as if more had been expected.")
msg('TM_KettleMenu', "It has been warm for sixty-one years. It's best not to ask what was in it first.", 'A bowl for the ledge', 'A bowl for yourself', 'Leave it', 'Feel around the bottom', conds={3: ('on', 'TM_KeyG')})
msg('TM_HatMenu', "He looks at the hat. He looks at it for some time. It is hard to say what a man with no eyes is hoping for, and you are fairly sure he's hoping for it.", 'Give him the hat', 'Keep it')
msg('TM_GiveCandleMenu', "The candle in your hand leans toward him. It was his for sixty-one years. It hasn't forgotten.", 'Give it back to him', 'Not yet')
msg('TM_HireMenu', "\"I got no reply, so I came in case the reply was yes. I've brought my own broom. I'd want the porch. Not the hall. I've SEEN the hall.\"", 'The porch is yours', 'Not today', 'Let me think')
KETIL = ["\"He bowed again. That's nine today. I've been doing it back. My neck's gone.\"",
         "\"I found a finger. I didn't know who to give it to, so I put it on the bench. It was gone when I looked. So that's sorted.\"",
         "\"You know what nobody tells you about a barrow? It's the quiet. I've started to like the quiet. Don't tell anyone I said so. Who would you tell?\"",
         "\"The big one at the end. Does he ever... no. No, don't say. I do the porch.\"",
         "\"Rulf came by. I said, we're closed. He said, it's a tomb. I said, and what does the SIGN say? He'd no answer to that.\"",
         "\"I'm the luckiest man in Skyrim. I've worked it out. Everyone else had to leave.\""]
for i, t in enumerate(KETIL): msg(f'TM_Ketil{i}', t)
HINTS = {0: "In the Ledger, in the old hand:\n\n\"You've a blade, two Brunns and a very long hall. Let them get well inside before you put anything out. A man with the door behind him only leaves. A man with the dark behind him runs.\"",
         1: "In the Ledger, in the old hand:\n\n\"The clever one mends the first trap she meets. So the first one is hers, and the second one is yours. And the cup is not for drinking.\"",
         2: "In the Ledger, in the old hand:\n\n\"He goes back for every dark wick. Twice, if you let him. His friends stand about waiting. I'd think about where they're standing.\"",
         3: "In the Ledger, in the old hand:\n\n\"Drop the gate when half of them are through. Then you have two small problems.\"",
         4: "In the Ledger, in the old hand:\n\n\"She thinks the dark is her friend. I shouldn't argue with her for long.\"",
         9: "In the Ledger, in the old hand:\n\n\"I once had this night eleven times. I'm only telling you because you can't tell anyone.\""}
for i, t in HINTS.items(): msg(f'TM_Hint{i}', t)
msg('TM_DebugMenu', "Tallowmound, for bug reports.", 'Write state to the log', 'Ring the bell', 'Light all seven', 'Leave one lit', 'Lose this night', 'Send everyone home', 'Skip ahead', 'Go to the barrow', 'Nothing', 'The house...')

# somebody comes back to see who beat her. Three exchanges; she likes one answer better than the other.
TALK = {0: [("\"Vero. We've met. You put my lads' lights out and I put mine out for you.\" She's sitting very straight on your bench. \"I've had the plan checked. It was upside down.\"", ('It was a good plan, upside down', 'You should have asked the expert'), 1),
            ("\"Fourteen years in the Legion. I've been beaten by weather, by paperwork and once by a goat. Never by one person with a candle.\" She holds out her hand for it, looks at it, gives it back. \"What was I doing wrong?\"", ('Everything loud', 'Nothing. I was better'), 1),
            ("She laughs. It surprises both of you and, from the scrape down the hall, somebody else. \"There. I came all this way to hear that said plainly. Is there anywhere in this tomb a person can sit that isn't cold?\"", ('There is a chair by the fire', 'There are several very good niches'), 0)],
        1: [("\"I walked past that cup four times in my head on the way here,\" says Vesna. \"FOUR times. And then I saw it.\" She's turning a trap pin over in her fingers. It's one of yours. \"I've come to give this back.\"", ('Keep it. You earned it', 'Which one is it from?'), 1),
            ("\"Second socket, left side, bent a hair so it drags. You'd have heard it next time you wound it.\" She's enjoying herself. \"Nobody's ever asked me which one. They only ever ask how much.\"", ('How much?', 'Show me how you found it'), 1),
            ("She shows you. It takes a while, and there is some argument about springs. \"You know,\" she says, not looking up, \"most people who catch me at this are holding a crossbow.\"", ('The night is young', 'I have a kettle'), 1)]}
CALLER_MORE = ("\"One cup. Then I've a road to walk.\" She has the good chair. You have the stool. Neither of you mentions it.", 'Pour another', 'Good night, then', 'Stay a while')
PARTING = {0: "\"I'll come by again. Unarmed, or near enough.\" At the door she stops and bows to Haldrek, correctly, from the waist. \"THAT'S a doorman,\" she says.",
           1: "\"I'll come back and break in properly one day,\" says Vesna, \"just so you know I still could.\" She steps over the exact stone you'd have warned her about."}
for w in (0, 1):
    for i, (t, b, _) in enumerate(TALK[w]): msg(f'TM_Caller{w}_{i}', t, *b)
    msg(f'TM_CallerDrink{w}', CALLER_MORE[0], *CALLER_MORE[1:], conds={2: 'willing'}); msg(f'TM_CallerPart{w}', PARTING[w])

# ------------------------------------------------------------------ the lines anyone says aloud: (who, words, seconds)
SPEAKERS = ['Brother Aldous', 'Captain Vero', 'Hildrun', 'Hrodgir']
LINES = {
    0: (1, "Lights out as you go. Dark keeps them down. It's on the plan.", 4.5), 1: (1, "Next one. Put it out.", 3.0), 2: (1, "Hold the line. It's a tomb. Nothing in it is in a hurry.", 4.5),
    6: (2, "There, now. Somebody's lit the hall. Isn't that nice.", 4.5),
    7: (3, "You kept the count.", 3.0), 8: (3, "He's in a mood tonight, isn't he. Did he do the looking?", 4.5), 9: (3, "It's all in the book. I put it better there. I had time to cross things out.", 5.5),
    10: (0, "Look at that. Every light burning. Every one of them at peace.", 5.0), 11: (0, "Arkay keep you all. Someone has been so very kind to you.", 5.0), 12: (0, "Come away, lads. We're finished here. There was never anything to do.", 5.0),
    13: (3, "I only came for the corner. It's a good corner. No draft.", 4.5), 14: (3, "Sixty-one years. You'd think I'd have asked one of them what it's like.", 5.0), 15: (3, "Haldrek's got a look about him. Has somebody been feeding him?", 4.5),
    16: (3, "You needn't say anything. I never did. They seem to prefer it.", 4.5), 17: (3, "Take your time. I've brought a blanket.", 3.5), 18: (3, "Well. I'll start with the gallery, then. You've missed a bit.", 4.5), 19: (3, "Quite right. No, quite right. I'd have done the same. I'll see myself out.", 5.5)}
ASIDES = ["From the far room, stone turns over in its sleep.", "The front door is standing open. It's getting cold very quickly."]

OBJECTIVES = {10: "Hold the Warden's Candle and wish to be at work", 20: "Read the Ledger in the Warden's Nook", 30: "Light Candles 1, 2 and 3", 35: "Go on. Put out Candle 4", 36: "Light Candle 4 again", 40: "Set the blade hub in a stone socket",
              45: "Pull the bell chain when you're ready for company", 46: "Tidy up, then pull the bell chain", 47: "Somebody has rung the bell", 48: "They're coming back. Pull the chain, or wait", 50: "See the living out", 70: "His lordship is up. Light the candles", 80: "Light the seventh candle", 90: "Somebody is sitting in the empty niche"}
JOURNAL = {10: "A stranger in Dawnstar has left me one stone property, with staff. There was a candle in with the letter, already burning. I'm to hold it and wish to be at work.",
           20: "It's a barrow. I appear to own it. A dead man bowed to me at the door. There is a ledger in the back room.",
           30: "Lit candle, sleeping room. Put it out and the room gets up. I'm the Warden now, and the living come at night.",
           40: "I put out Candle 4 and the Brunns stood up and waited to be told why. When I've set a trap I can pull the bell chain and see who comes.",
           50: "The first lot have been and gone. There's tidying to do before the next.", 60: "Professionals this time. They had a drawing of the place. Somebody sold it to them.",
           70: "An old woman came to see Sigga. Haldrek bowed lower than I've ever seen him bow. She'd brought something warm.", 80: "A priest came to light candles for the dead. The Ledger has opinions about what comes next.",
           85: "The first half of them have gone. The Captain is outside with the rest, reading a floor plan aloud.", 90: "Every light went out and Jarl Hakkeld got up to see about it. I lit all seven. He's back in bed. He'll mention it.",
           100: "Tallowmound is mine to keep. The chain still works. So do the staff."}

NAMES = {'TM_Part0': 'Blade Hub', 'TM_Part1': 'Spear Crank', 'TM_Part2': 'Dart Bellows', 'TM_Part3': 'Jar of Lamp Oil', 'TM_Part4': 'Gate Weight', 'TM_Skull': "The Little Thane's Skull", 'TM_Cup': 'The Good Cup', 'TM_Bowl': 'Warm Bowl of Soup'}

import sys, house_texts as HOUSE
HOUSE.install(sys.modules[__name__])
