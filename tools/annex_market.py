"""What he wants to be rid of goes to market, and comes back as gold a day later. One of the small helps: he can switch it off, and then there is no trace of it.
What it does: src/papyrus/TM_Market.psc. What is always true of it: checks/try_market.py.
Nothing new stands anywhere. It hangs on the chest for everything else, and what he picks out for the market lies in a sack nobody ever sees, inside that chest.
He fills it himself, in the game's own window. The chest is not searched: the basket sorts things in there by itself, and things wait in there for a room."""
import os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/checks')   # for safety.py: every rule and every limit that protects people, his saves and his PC
import annex_household as AH
from safety import FREE, RARE
QUEST = 'TM_MarketQuest'; CHEST = 'TM_ChestElse'
WHO = [i for i, s in enumerate(AH.STAFF) if s['ask']]; assert [AH.STAFF[i]['id'] for i in WHO] == FREE  # living, grown, and paid for it

GOES = 'Put out for the market: %.0f.\nWhat it fetches: %.0f gold, a third of what it is worth.\n\n'
PLAIN = 'Nobody there looks twice. Whatever has been sharpened, filled or enchanted, or has a name of its own, fetches the price of a plain one.\n\n'
OVER = 'The market has no more to give than that in one day. The rest stays in the chest: %.0f.\n\n'
ASKS = 'It goes before morning, and until then you can have it back. After that it is gone.'


def place(k):
    r = next(r for r in k.L.REFS if r['id'] == CHEST); k.put('TM_MarketSack', k.base('TM_MarketSackBase', 'mouth', 'CONT', 'For the Market'), r['x'], r['y'], r['z'] + 20, 0, sw_='house_')


def things(g):
    M = g['T'].msg
    M('TM_MarketMenu', 'Everything else. If there is something you would rather have as gold, somebody can take it down to the market.', 'Open the chest', 'Put things out for the market...', 'Never mind')
    M('TM_MarketPacked', 'Put out for the market: %.0f.\nWhat it fetches: %.0f gold, in this chest by morning.\n\nIt hasn\'t gone yet.', 'Open the chest', 'Look through it again...', 'I\'ve changed my mind', 'Never mind')
    for i in range(4): M(f'TM_MarketAsk{i}', GOES + OVER * (i // 2) + PLAIN * (i % 2) + ASKS, 'No. Put it all in the chest', 'Send it to market')


def quests(g):
    import house_spec as HS
    g['quest'](QUEST, 'Tallowmound: a small help, the market', [g['script']('TM_Market', H=HS.HOMEQ, Sack='TM_MarketSack', Goes=WHO, Names=[AH.STAFF[i]['id'] for i in WHO], Menu='TM_MarketMenu', Packed='TM_MarketPacked', Ask=[f'TM_MarketAsk{i}' for i in range(4)], Rare=[g['V']('Keyword', q) for q in RARE])])
