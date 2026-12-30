"""After the story he may say who comes tonight, out of those he has beaten before. One of the small helps: he can switch it off, and then there is no trace of it.
What it does: src/papyrus/TM_Choose.psc. What is always true of it: checks/try_choose.py.

Two boxes, the second one only for whoever has met more than the first three crews: a long row of buttons is hard to read in a headset."""
QUEST = 'TM_ChooseQuest'
CREWS = ((5, 'The tomb robbers'), (6, 'The grave brokers'), (7, 'The hired blades'), (8, 'The robbers, and hired blades after them'), (14, 'The Antiquarian'), (15, 'The Bailiff of the Pale'))   # as the script counts them (WaveOf), and as they are called when he looks at them
FIRST = 3                                                 # so many of them are in the first box


def things(g):
    KNOWN = [f'TM_ChooseG{i}' for i in range(len(CREWS))]
    for n in KNOWN + ['TM_ChooseMoreG']: g['rec']('GlobalShort', n, {'Data': 0})
    msg = g['T'].msg; names = [n for _, n in CREWS]
    msg('TM_ChooseMenu', 'Is it anybody in particular tonight? The house only counts those who come unasked, and it pays better for them.', 'Whoever comes', *names[:FIRST], 'Somebody else...', 'Not tonight', conds={**{1 + i: ('on', KNOWN[i]) for i in range(FIRST)}, 1 + FIRST: ('on', 'TM_ChooseMoreG')})
    msg('TM_ChooseMore', 'There are others who know the way by now.', *names[FIRST:], 'Not tonight', conds={i: ('on', n) for i, n in enumerate(KNOWN[FIRST:])})


def quests(g):
    import house_spec as HS
    g['quest'](QUEST, 'Tallowmound: a small help, who comes', [g['script']('TM_Choose', H=HS.HOMEQ, Ask='TM_ChooseMenu', AskMore='TM_ChooseMore', KnownG=[f'TM_ChooseG{i}' for i in range(len(CREWS))], MoreG='TM_ChooseMoreG')])
