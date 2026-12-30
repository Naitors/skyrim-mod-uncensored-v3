"""A round of drills that counts: the best is kept, and a good one is worth something on the road. One of the small helps: he can switch it off, and then there is no trace of it.
What it does: src/papyrus/TM_Score.psc. What is always true of it: checks/try_score.py.

A black board with chalk strokes, in the corner of the training floor between the bench and the oils, under the lamp. Two things at the most stand there at once: the board, and as many strokes as his best round had."""
import annex_arms as AR
QUEST = 'TM_ScoreQuest'
BOARD = AR.MARK[0] - 63, AR.S + 5, AR.Z + 116, 0          # its middle, low enough to be read and pressed from the mark in front of the bench, and the way it looks: into the room. Beside the way below as she keeps it, and as far off the wall, because of the panels behind both
WARM = .05, 1200                                          # how much, and for how many seconds: a twentieth, and twenty minutes. Eight hours of the game's are longer than that, so there is never one on top of the other


def furnish(dress): pass
def place(k):
    one = lambda id, base, **q: k.P(id, base, *BOARD, 1., False, True, wing=True, **q)
    one('TM_ScoreBoard', k.base('TM_ScoreBoardBase', 'scoreboard', 'ACTI', 'Drill Board', verb='Read'), hp=('score:0', 0))
    for n in range(1, 11): one(f'TM_ScoreMark{n}', f'TM_S_scoremark{n}')
def shown(stage, much=1, night=True): return {'ScoreBoard', 'ScoreMark9'} if stage else set()  # with her in the house and a good round behind him: what it costs at the most


def things(g):
    mgef, spell, value = g['mgef'], g['spell'], g['value']
    mgef('TM_FxScoreWarm', 'Warmed Up', value('AttackDamageMult'), 'Recover, NoArea', 'FireAndForget', desc='Your arm still knows what it did on the training floor. It keeps for a while, though not past a bell.')
    spell('TM_ScoreWarm', 'Warmed Up', 'Spell', [('TM_FxScoreWarm', WARM[0], 0, WARM[1], [])], 'FireAndForget')
def quests(g):
    import house_spec as HS
    g['quest'](QUEST, 'Tallowmound: a small help, score', [g['script']('TM_Score', H=HS.HOMEQ, PlayerRef=g['PLAYER'], Guard='TM_GuardQuest', Board='TM_ScoreBoard', Marks=[f'TM_ScoreMark{n}' for n in range(1, 11)], Warmth='TM_ScoreWarm')])
