# Who Lights the Candles

A quest mod for Skyrim VR 1.4.15 with SKSEVR, made to live inside the Mad God Overhaul modpack. Version 3 has a part that begins after the story ends. That part is a vast, haunted castle that mends as you get on, and a home.

Everything on this page is spoiler-free. If the mod was made for you, stay on this page, `REPORT.md`, and the lists at the top of `REVIEW.md` and `SUGGESTIONS.md`:
the source, `PROGRESS.md`, `PC-FINISH.md`, the build orders, the setup script's data file and anything with SPOILERS in its name give the story away.

**Status: version 3.1, passes its automatic checks. Not yet played by anyone, in a headset or otherwise. That goes for every earlier version too.**

How big it is, with a 1.8 m post for scale: [`previews/castle-size.jpg`](previews/castle-size.jpg). The tone, by day and by night: `previews/hall-day.jpg` and `previews/hall-night.jpg`.
`castle-stages.jpg` and `hall-finished.jpg` are older and brighter than it is now. The three new rooms: `previews/new-rooms.jpg`. All twelve paintings, if you want to see them before you find them: `previews/paintings.jpg`. Most of them show the largest room: look if you'd rather know, or let it surprise you.

## New since 3.0
- A bathhouse, an armory with a training floor, a kitchen, and a servants' hall.
- A household that arrives bit by bit, as a reward, and two more residents.
- A darker, haunted tone, with a setting for how spooky it is: gentle, normal or strong. No jump scares at any setting.
- Voices, if you want them, made on your own PC.
- Outfits for the household from mods you may have. None of them is needed.
- Many fixes, after ten fresh reviewers had read all of it.
- Small helps for every day, each with its own switch: a slate by the door that says what is waiting, the candle that also works indoors, drills that keep your best score, a basket by the door that fills your pack back up, a way to send what you don't want to market, and, after the story, a say in who you face tonight.
- Twelve paintings, all original. Look at them more than once.
- A new look for all eight residents. Your PC can add dresses from mods you have, faces made from your own presets, and a body shape of her own for each. None of that is needed.
- Daylight in every room, and light on everything you can read or use.

## Get it
The finished package is in [`release/`](release): the mod as a zip, a setup script and its data file. Keep the three together. (`release/v1/` is only there for one of the tests.)

## Install
**Best:** on the gaming PC, open Claude Code in this folder, on branch `main`, and tell it:

> Read PC-FINISH.md and do all of it. Ask me nothing. Keep your messages free of spoilers.

It backs up your saves, matches and measures clothes from mods you have, checks what that touches, installs, and makes the voices if your PC can. Clothes and voices can only be done there.

**Or by hand.** Close Mod Organizer and the game, then:

    python3 tallowmound_setup.py

It backs up your saves and profile lists and checks every copy, and compares the mod with everything you have switched on.
It installs into a **new** profile called `Tallowmound`. Your current profile, saves and other mods are not touched.
Without the session above, everybody simply wears clothes from the game itself wherever a match isn't certain, and every line is there to read.

`--scan` only looks. If it can't find your Mod Organizer, add `--mo2 /path/to/MGO_Install`.
If walls or whole rooms are missing in the game, run it again with `--draw-everything`. That is slower but leaves nothing out.

You can also do without the script: make a copy of your profile, switch on local saves for it, and install the zip there like any other mod.

**If you ever played an older version, 3.0 included:** those saves don't fit. Start from a save that has never had this mod.

## Play
Choose the profile `Tallowmound`, load a character who is past the opening scenes, and go to a town. A courier will find you.
If none comes, wait two game days, or type `startquest TM_Start` in the console.

What you keep in the house is never thrown away: not in a raid, not when something is mended, not on loading. The one thing that leaves is what you put out for the market yourself and say yes to, and until five the next morning you can have that back too. All of that is tested by the automatic checks, and the headset list in `REPORT.md` has a test for it.
Until you have done that test, don't store the only one of anything there.

## Settings
Use any bell pull in the castle and choose "A word with the house itself". There you set how spooky it is, and switch moving magic and voices on or off.

## Remove
Take your things with you, leave by the front door, save somewhere else, quit, choose your old profile, then run `python3 tallowmound_setup.py --remove`.
If there is a mod folder called `Tallowmound - local dyes`, run `python tools/dye.py undo` in this folder first.
Don't take it away from a character who has played it: script leftovers stay in that save for good.

## Report a problem
What to look at, most important first, is the list at the end of `REPORT.md`.
`startquest TM_Debug` in the console gives you a power that writes the mod's state to the Papyrus log. Send the lines that start with `[TALLOW]`.
The same power can change a face that looks wrong, or an outfit, or take off a worn piece that sits badly: choose "The house...", standing next to them. Its other choices skip things, and reading them is a small spoiler.

## Rebuild it
Ubuntu 24.04 with Python 3.13, about 4 GB of space, and no game files:

    tools/bootstrap.sh      # needs root. Compiler, libraries and reference data, each from its own public repository, pinned
    ./build.sh check        # models, textures, sounds, scripts, plugin, package, then all seventeen checks
    ./build.sh check touched   # the same, but only the checks that the changes since the last time touch

On any other Linux, or without root, run `tools/bootstrap-nosudo.sh` instead and do what its last line says.

**Voices:** `tools/voice.py` makes them on your PC, with a speech model that runs there and brings its own voices. `PC-FINISH.md` says how. After every new install of the mod, run `python tools/voice.py make` once more.

Numbers worth tuning are in `data/tuning.json` and `data/house.json`.

## Credits
Idea and design by the person this was made for, built by Claude. Models, textures and sounds are original. No real voice was copied, and none is in here.
Tools: Mutagen, Caprica, Blender, Trimesh, nifly, nif.xml. Voices on your PC: Kokoro, if you make them. Hand support follows the public interfaces of HIGGS and PLANCK.

