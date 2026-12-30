"""Filling his pack again from his own chests, the way he once said he carries it. One of the small helps: he can switch it off, and then there is no trace of it.
What it does: src/papyrus/TM_TopUp.psc. What is always true of it: checks/try_topup.py. Two boxes of its own at the basket by the door, and nothing that stands anywhere."""
import os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/checks')   # for safety.py: every rule and every limit that protects people, his saves and his PC
from safety import NEVER_COUNTED
QUEST = 'TM_TopUpQuest'


def things(g):
    msg = g['T'].msg
    msg('TM_TopUpMenu', 'It takes what it is given and puts it away. It could learn what you like to carry, if somebody told it.', 'Put things in', 'This is what I carry', 'Never mind')
    msg('TM_TopUpAgain', 'It knows what you like to carry. It has kept its opinion of that to itself.', 'Put things in', 'This is what I carry from now on', 'Top me up', 'Never mind')


def quests(g):
    import house_spec as HS
    V = g['V']; g['quest'](QUEST, 'Tallowmound: a small help, his pack', [g['script']('TM_TopUp', H=HS.HOMEQ, Ask='TM_TopUpMenu', AskAgain='TM_TopUpAgain', Lockpick=V('MiscItem', 'Lockpick'), Conjured=V('Ammunition', 'boundArrow'), Never=[V('Keyword', k) for k in NEVER_COUNTED])])
