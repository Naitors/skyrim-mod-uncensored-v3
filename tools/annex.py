"""The rooms that came after the castle stood: each minds itself, in files of its own that nobody else writes in.

    tools/annex_<name>_props.py   what is in it: functions with @prop() from props.py, or (function, numbers...) like room_props.py
    tools/annex_<name>.py         furnish(dress)  what stands where, at which stage          called by dress.py
                                  place(k)        things of their own: lights, seats, chests  called by house_layout.install
                                  things(g)       records                                     called by spec.py, with its own names
                                  people(g)       whoever belongs to it
                                  voices(g)       spoken lines
                                  quests(g)       its quest. The script extends TM_Annex, and QUEST = 'TM_...Quest' says which
    src/papyrus/TM_<Name>*.psc    its scripts
A thing with hp=('<name>:3', 7) ends up in its script as Press(3, 7, the thing).
    checks/try_<name>.py          report() -> [(name, [what is wrong], a line about what was tried)]
A module leaves out what it doesn't need."""
import importlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
NAMES = [n for n in ('bath', 'arms', 'kitchen', 'servants', 'household', 'haunt', 'lady', 'guard', 'slate', 'indoors', 'score', 'paintings', 'topup', 'market', 'choose') if os.path.exists(f'{HERE}/annex_{n}.py')]
FILES = [f'annex_{n}_props' for n in NAMES if os.path.exists(f'{HERE}/annex_{n}_props.py')]
def each(): return [importlib.import_module('annex_' + n) for n in NAMES]
def props(): return [importlib.import_module(f) for f in FILES]
def call(what, *a): return [getattr(m, what)(*a) for m in each() if hasattr(m, what)]
def shown(stage, much=1, night=True):
    "What each of them has standing about at a stage without a named switch, before anything has moved: names as in house_layout.SW."
    return set().union(*call('shown', stage, much, night))
def quests(): return [m.QUEST for m in each() if hasattr(m, 'QUEST')]
