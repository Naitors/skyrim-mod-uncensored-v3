"""SPOILERS. What everybody in the house thinks of Isveig and Steinvor. Order of residents as in tools/house_texts.py: 0 Eira, 1 Azhkarra, 2 Maud, 3 Gudrun, 4 Quintilla, 5 Linn; 6 Isveig, 7 Steinvor."""
# true at every stage, also while she is still in the ice
OF_SEVENTH = ["I measured her twice and she came out different. She says it depends on the winter. I've left room on the page.",
              "I come from a country of fire. She is a winter. By every precedent we are at war. She asked whether I was comfortable. Nobody had asked me that before.",
              "I can't see her at all, love. I go by which of mine are holding their breath. Last night it was the row by the garden door, one after another. She was only saying goodnight.",
              "I asked her in to the fire. She said it was a handsome fire and she'd only put it out. That's MANNERS. I've had customers spit in it.",
              "She received me in the garden, and did so hope I hadn't had far to come. I live in the cellar, darling. I heard myself say it had been no trouble at all.",
              "I said we must be sisters, since we're the same water. She thought about it for two days. Then she said, perhaps cousins."]
# from the day the guard has stepped down from her plinth
OF_EIGHTH = ["There isn't a seam on her. There's one crack. I've offered thread. I've offered gold. She says it's what holds her up. I've known people like that.",
             "At last, a soldier. I inspected her post for one hour and found nothing. Then she inspected mine. We do not speak of the buckle.",
             "I stood one of mine at her feet, for company. Three nights and not a word. The fourth night she'd moved it out of the draft for me.",
             "I went to walk through her, same as I do everybody. She said, \"No.\" I went ROUND. I've not gone round a thing in four thousand years.",
             "One of the statues has told me to stand up straight. Two governesses and an Emperor's mother failed at that, darling. I stood up straight.",
             "I told her that I wear stone away. It seemed fair to say so first. She moved her foot a little, so that I could reach."]
# the second: he still takes her for a statue, so it can be said at any time
KETIL = ["The lady in the garden asked if I'd had a good crossing. I've not crossed anything. I said lovely, thanks. She was so pleased. So now I came by sea, and I've got to remember it.",
         "One of the statues has a good arm for a coat, so I hang mine on it. I forgot it there one night, and in the morning it was on my own peg, folded. I've thanked all of them, to be safe."]
HRODGIR = ["There was a shape in the ice, in that garden. Might have been a lady. Might have been the light. I took my hat off to it every year, going by. You get a cold head. It's better than getting it wrong.",
           "The statue out there had its back to the ice. I dusted the snow off it one year, and it thanked me. I put that down to the bottle. The bottle was for the cellar. It still had the wax on."]
CHIPS = ["The draft. That it has called on me. That it curtsied. That I am not to be won round.",
         "That the stone guard does not bow. That I waited. That she is better at waiting."]
CHATS = [[(4, "I've read the guard's orders. The man quite plainly meant his wife."), (3, "We all KNOW. Nobody's to tell the lady."), (4, "And does the guard know?"), (1, "Since the first day. She has overruled him.")],
         [(3, "She asked after my health."), (2, "Who did, love?"), (3, "The lady. I said I'm DEAD. She said she did hope it would pass.")],
         [(0, "There's a cushion on his chair. There's another one under the chair."), (1, "That was the lady. I have let them stand."), (0, "Have you?"), (1, "I looked at them all night. I would have been awake regardless.")],
         # not after Isveig's second moment, when she has had the rest of it
         [(2, "There's somebody hums in the hall after dark, and it isn't a Brunn."), (5, "It's the lady. It stops in the middle."), (2, "In the middle of what?"), (5, "A dance. Then the roof came in.")],
         [(6, "The cook has only stepped out. She'll want her apron when she's back."), (0, "How long has she been out?"), (6, "Three hundred winters. She'll have stopped to talk."), (0, "I'll put a new string on it, then.")],
         [(7, "You've left the balcony open, my lady."), (6, "Only on the latch. The evening so seldom gets to come indoors."), (7, "It's in.")],
         [(4, "Doesn't one tire of simply standing there?"), (7, "Did once. Eighty winters back."), (4, "And what did you do, darling?"), (7, "Stood on the other foot.")],
         [(5, "What do you do when nobody comes?"), (7, "Stand."), (5, "And when somebody comes?"), (7, "Stand closer.")]]
# each closes a toast to herself, if she is at the table
SUPPER = [(6, "I wrote one invitation, once, and never sent it. How good of you all to come."),
          (7, "Guarded a great many toasts. Never been handed one.")]
