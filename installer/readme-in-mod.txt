WHO LIGHTS THE CANDLES
A quest mod for Skyrim VR, and a home to come back to. Version 3.1. This page has no spoilers.

STATUS
It passes its automatic checks. It has not been played yet. If something is off, that's worth writing down.

START
1. In Mod Organizer, choose the profile "Tallowmound" and start the game as usual.
2. Load any character who is past the opening scenes, any level, from a save that has never had an older version of this mod.
3. Go to a city or a town. A courier will find you with a letter. Read it. That's all you need.

If no courier comes: two days of game time later the letter turns up in your pack by itself.
If you don't want to wait: open the console and type    startquest TM_Start

WHEN THE STORY IS OVER
It isn't. Look round the back room. Something there wants your attention.
What you find after that is large, and in a sad state. It mends by itself as you get on, always while you are out or asleep.
The settings (how spooky it is, moving magic, voices, the small helps) are at any bell pull there: "A word with the house itself".
The bug-report power (below) has them too.

Good to know
- Point and press works for everything. If your hands are tracked in the game, try using them.
- You can stay seated. Nothing you need is on the floor.
- You can leave whenever you like, also in the middle of things. It waits for you.
- Losing costs nothing. You start that part again.
- Nothing you keep in the house is ever lost. The chests never empty themselves, whatever happens at night. The one thing that leaves is
  what you put out for the market yourself and say yes to, and until five the next morning you can have that back too.
- Make manual saves, as MGO advises. The mod never saves for you.

IF SOMETHING GETS STUCK
Leave by the front door and come back. That puts most things right. If it doesn't:
1. Open the console and type    startquest TM_Debug
2. Close the console. A power called "Tallowmound bug report" is now in your list. Use it.
3. Choose "Write state to the log". The lines starting with [TALLOW] in Papyrus.0.log are what to send back.
   (The log needs bEnableLogging=1 and bEnableTrace=1 under [Papyrus] in the profile's skyrimvr.ini.)
If walls or whole rooms are missing, or come and go as you turn your head: run the setup script again with --draw-everything.
(By hand: put the plugin from "Optional - Draw everything" over the one in the mod folder.) Slower, but nothing is left out.
If somebody's face looks wrong, stand next to them, use the power, choose "The house..." and then "Another face, please". "Another outfit,
please" goes round the clothes there are for them, some from other mods if you have those. If something they wear sits wrong, choose
"Plainer, please" there. The other choices in these menus skip things. Reading them is a small spoiler.

OPTIONAL, OFF UNLESS YOU DO THIS
If you use Mantella: copy the file in "Optional - Mantella" to Documents/My Games/Mantella/data/Skyrim/character_overrides
It only tells that tool who somebody is. The mod doesn't need it. The file is full of spoilers, so don't read it.

REMOVE
1. Finish what you're doing and walk out of the front door. Take your things with you. If something is on its way to the market,
   say you've changed your mind first (the chest for everything else). Save somewhere else. Quit.
2. Choose your old profile in Mod Organizer and close it.
3. Run    python3 tallowmound_setup.py --remove
   or delete the profile "Tallowmound" and the mod folder "Custom - Tallowmound" by hand,
   and with them every other mod folder whose name begins with "Tallowmound" (voices, dyes, shapes, faces, bodies), if there are any.
Don't remove it from a character who has played it. Skyrim keeps pieces of a mod's scripts in the save for good,
and a save that misses them can misbehave later. Your old profile and its saves never had it, so they're safe.

WHAT IT TOUCHES
One plugin and its own files, all under its own names. It changes nothing that belongs to the game or to another mod.
It needs Skyrim, Dawnguard, Dragonborn and SKSEVR. HIGGS, PLANCK and OStim are used if they're there and not missed if they aren't.

CREDITS
Idea and design: the person this was made for. Built by Claude.
Models, textures and sounds were made from scratch for this mod. Nobody's voice was copied: spoken lines are subtitles, unless you have voices made on your own PC (see the repository).
Built with Mutagen (Noggog), Caprica (Orvid), Blender and Trimesh. Checked against nifly (ousnius) and nif.xml (NifTools).
Hand support follows the public interfaces of HIGGS and PLANCK (FlyingParticle).
SKSE by Ian Patterson, Stephen Abel and Brendan Borthwick. Skyrim belongs to Bethesda.
