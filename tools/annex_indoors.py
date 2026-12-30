"""The candle, raised inside: every bell pull, the way back, and how the house should be. One of the small helps: he can switch it off, and then there is no trace of it.
What it does: src/papyrus/TM_Indoors.psc. What is always true of it: checks/try_indoors.py. One box of its own; the others are the bell pulls'."""
QUEST = 'TM_IndoorsQuest'


def things(g): g['T'].msg('TM_IndoorsMenu', 'The flame looks up the stairs, and then at the door. It could be either.', 'Somewhere in the house', 'Back to where you were', 'A word with the house itself', 'Never mind')


def quests(g):
    import house_spec as HS
    g['quest'](QUEST, 'Tallowmound: a small help, indoors', [g['script']('TM_Indoors', H=HS.HOMEQ, Ask='TM_IndoorsMenu')])
