"""A slate by the door that says what is waiting for him. One of the small helps: he can switch it off, and then there is no trace of it.
What it does: src/papyrus/TM_Slate.psc. What is always true of it: checks/try_slate.py.
It hangs in the low way, a stride inside the door to the great hall: one passes it coming in on foot, and it is around the corner from the fire.
In there, and that far in, the hall's fullest view doesn't have to draw it."""
QUEST = 'TM_SlateQuest'
AT = (-2030, 1440, 98, 180)  # x, y, the height of its middle, where it looks

# what goes after the names. The first two for one name, the next two for two or three, the last for more: all of a line is under 80 letters
GIFT = ['has something for you.', 'has put something by for you.', 'have something for you.', 'have something put by for you.', 'each have something.']
WORD = ['would like a word.', 'is looking out for you.', 'would like a word.', 'are looking out for you.', 'want a word.']
LATER = ['will want you later on.', 'wants you, but not just yet.', 'will want you later on.', 'want you, but not just yet.', 'want you later.']
TABLE = ['Breakfast is out.', 'There is something hot on the long table.', 'Supper is out.', 'What you put in the oven is done.',
         'Breakfast is out, and so is what you put in the oven.', 'It is hot on the long table, and your baking is done.', 'Supper is out, and your baking is done.',
         'The long table is laid for everybody. One of the chairs is yours.', 'The long table is laid for everybody, and your baking is done.']
# the way below has been mended, somebody is new, both. Not the hall: whoever stands before the slate has seen it on the way there, and the house has told him so itself
NEWS = ['Something has been mended, a long way below.', 'There is somebody here you have not met.', 'Somebody is new here, and something far below has been mended.']
QUIET = ['Nothing wants you. Sit down.', 'Wiped clean. Somebody has even done the frame.', 'Nobody needs anything. It never lasts.', 'Nothing. The fire would like some company.', 'Only yesterday, crossed out twice.',
         'It says to put your feet up. It is underlined.', 'Nothing today. Somebody has drawn a duck.', 'No news. That is the news.', 'All done, it says, in three different hands.']


def place(k):
    x, y, z, h = AT; k.P('TM_Slate', k.base('TM_SlateBase', 'doorslate', 'ACTI', 'Slate', verb='Read'), x, y, z, h, 1., False, True, wing=True, hp=('slate:0', 0))


def shown(stage, much=1, night=True): return {'Slate'}
def quests(g):
    import annex_kitchen, house_layout as HL, house_spec as HS
    g['quest'](QUEST, 'Tallowmound: a small help, slate', [g['script']('TM_Slate', H=HS.HOMEQ, Slate='TM_Slate', Kitchen=annex_kitchen.QUEST, Names=[*HL.WHO, 'The kettle'], Gift=GIFT, Word=WORD, Later=LATER, Waits='is waiting for you.', Table=TABLE, News=NEWS, Quiet=QUIET)])
