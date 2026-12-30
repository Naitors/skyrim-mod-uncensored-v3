# Report: Who Lights the Candles, version 3.1

Spoiler-free. The full version, with the story in it, is `REPORT-SPOILERS.md`. Open that one after you've played, or not at all.

**This version is packaged and passes its automatic checks. It is not installed yet. It has not been played yet, by you or by anybody, and neither has any earlier version.**
I built it in the cloud and had no connection to your gaming PC. So the save backup, the comparison with your real mod list, the fitting of clothes,
the voices and the install still have to happen there.

## Do this first
**Best:** on the gaming PC, open Claude Code in this repository, on branch `claude/version-3`, and tell it:

> Read PC-FINISH.md and do all of it. Ask me nothing. Keep your messages free of spoilers.

It backs up your saves first. Then it matches clothes with your mods by name, measures how they fit, rebuilds, checks and installs. What doesn't fit well is worn all the same, and it gives you a list of what to look at. If your PC can make voices, it also leaves you a page to listen to: three voices for each person, saying one ordinary greeting.
Your part is to put the headset on, and to pick the voices whenever you like. Only then are they all made. While it works, names scroll past on the screen. Look away if you'd rather not see them.

Or by hand, without the clothes and the voices:

1. Download the three files in `release/` (repository `naitors/skyrim-mod`, branch `claude/version-3`) into one folder, outside the MGO folder.
2. Close Mod Organizer and the game.
3. In that folder, run `python3 tallowmound_setup.py`

If it can't find your Mod Organizer, add `--mo2 /path/to/MGO_Install`. If it sees a clash or an open program, it says so and installs nothing.
Its answer is saved in `~/Tallowmound-backup/<date>/setup-report.txt`.

If this version turns out too much for your PC, version 2.1 is finished as well, on branch `claude/version-2`.

## 1. What was built
The castle you asked for, and everything you added to it on December 29. The story and its evenings are the same.

**New since 3.0**

| | |
|---|---|
| Bathhouse, 10 x 12 m | a hot pool and a cold one, off the garden. You can walk into both. Resting in one for a few seconds gives a small bonus that ends by itself |
| Armory and training floor, 10 x 14 m | 120 places for your own things, on stands, racks, cases, a cabinet and an arrow rack. Three practice dummies and three archery targets that react when hit. Drills, ten calls to a round, only when you ask |
| Kitchen, 8 x 10 m | a working cooking pot, an oven with five things to bake, a pantry, and a nook with two beds for followers. Three times a day a meal comes to the long table |
| Servants' hall, 8 x 10 m | next to the kitchen, a bed for each of them |
| A household | they arrive one at a time, as a reward for getting on. You see each arrival. They carry, sweep, cook and serve, and stay out of raids. No two groups of them are alike |
| Two more residents | with as much to say and do as the others. That is all you'll read about them here |
| A haunted, darker tone | everywhere. Warm pools of light with real darkness between them, moonlight, mist, and a castle that notices you. Nothing sudden, and nothing within four meters of you |
| How spooky it is | your choice: gentle, normal or strong |
| A new look for all eight | each has her own outline, main color, face, way of standing and signature piece. Dresses from mods you have, faces from your presets and a fixed body for each are made on your PC, and none of that is needed |
| Twelve paintings, all original | on bare walls all over the castle, each with a brass plate. Look at them more than once |
| Voices, optional | made on your own PC. Without them, every line is there to read |
| Outfits for the household, optional | from other mods, if you have them. Without them, each group has its own set of Skyrim's own clothes |
| Many fixes | ten fresh reviewers read everything. What they found is in `REVIEW.md`, with a spoiler-free list at the top |

**Six small helps,** from the list of ideas. Each can be switched off, and then nothing of it is left:

| | |
|---|---|
| A slate by the door | says in up to four short lines what is waiting for you |
| The candle works indoors | raise it anywhere in the home for every bell-pull place, the way back and the settings |
| Drills that count | your best round stays on a board; a good one gives a short edge for the road, once a day, never in a raid |
| Top me up | the basket by the door remembers what you like to carry, and fills you back up from your own chests at one press |
| Choose who you face tonight | after the story, the chain lets you name a crew you have beaten before. The house only counts those who come unasked, and pays better for them |
| Send things to market | put out what you don't want and say yes; the next morning a third of its worth lies in the chest, at most 750 gold a day. Until five that morning you can have it all back |

**As before**

| | |
|---|---|
| Size | the great hall is 24 x 32 x 22 m. Everything else has the sizes you gave. `previews/castle-size.jpg` shows the bare building with a 1.8 m post |
| Four states | the shared spaces, each room and the way below heal in steps, always while you are away or asleep, and you get a short moment to see each step |
| Never empty | from 46,822 to 73,616 standing places were checked in each state: something to look at or use is within 3 m of every one, and no bare wall is wider than 4 m |
| Tables | every seat is laid with the game's own silver and glazed pieces. They stay put until you touch them. Each exists once, so it can't be farmed |
| Getting about | nine bell pulls take you between far places. What you use every day is close together. There are three secret passages |

**What I decided myself, and why**
- **You train against dummies and targets, not against a person.** You said: if sparring can't be made completely safe, do drills instead. I can't prove from here that it is safe. So there is no fight, nobody can be hurt, there is no bounty, and it is built so that no skill goes up from it.
- **Weapons lift off by hand. For everything else in the armory, point and press.** That is how HIGGS works, going by its public source. "Take everything back" does it all at once.
- **Mark quest things as favorites before you put the rest back.** "Put the rest back" at a storage chest takes everything of that kind you have on you, except what you wear or have marked. Quest ingredients, soul gems and ore look like any others to it.
- **At most 13 people are up at once,** and two of those places are kept for followers you bring. If you bring more, there are more. The rest are asleep or away. That is for your frame rate.
- **What you hang in the armory is never thrown away.** If a thing can't go back into your pack, it lies at your feet and you are told. If it ever isn't where you put it, one like it, but plain, is in the armory chest, and you are told that too.
- **Quest items are refused there.** They stay in your pack.
- **Dusk comes once, slowly.** When you wait or sleep, the light simply fits the hour afterward. When you are just there, the picture goes dark once within a few minutes, slowly, and comes back in evening light. Morning works the same way.
- **Nearly everybody who lives there stays on the ground floor.** Stairs work in every check I have, but I can't watch the game take one.
- **The household's skirts don't swing.** Moving cloth costs frame rate for each person who wears it, and I can't check it from here. If you want it anyway, the session on your PC can change that.
- **Real voices have a folder of their own.** Take the folder away and everything is as it was.
- **Home and dungeon stay in one cell,** with no loading screen between them. The limits for triangles and draw calls are kept without splitting it.
- **"Simpler shapes far away" is done by hand.** Whatever nobody can get close to is built simpler from the start. The game's own distance system depends on settings in your pack that I can't see.
- **No more rooms after these,** as you asked.

## 2. What was installed or changed on your PC
Nothing so far. This is what will be added, and nothing else is touched:

- `mods/Custom - Tallowmound` and `profiles/Tallowmound`, by the setup script. It copies every Skyrim VR save and all profile lists first and verifies the copies. It was tested on a pretend Mod Organizer, not on yours.
- `mods/Tallowmound voices`, only if voices are made.
- `mods/Tallowmound - local dyes`, only if you have an outfit that needs another color.
- `mods/Tallowmound - local shapes`, only if one of the outfits you have was never built in BodySlide.
- `mods/Tallowmound - local faces` and `mods/Tallowmound - local bodies`, only if faces are made from your preset mod and bodies set through OBody. They stay on your PC and are never uploaded.
- Outside Mod Organizer: the building tools in `~/.local/share/tallowmound-tools` (about 4 GB, and about 1 GB more for voices), and a page to choose voices on in `~/Tallowmound-voices`.
- `~/Tallowmound-backup`: one full copy of all your saves and lists for each session, and beside it what has changed since. It is the largest thing of all of these.
- The session on your PC also saves its work in this repository and pushes it to GitHub.
- When you open Mod Organizer the next time, it lists the new folders, unticked, in your own profile too. That is Mod Organizer's own doing, harmless, and gone after a removal.

## 3. What failed, what is simpler, what only the headset can show
**Nothing was tested in a headset or in the game.** The checks run the mod's real scripts against a model of Skyrim that I wrote. They are good at finding
dead ends. They can't tell what the game engine itself will do. "Fixed" in `REVIEW.md` means: changed, and tried in that model.

- **Frame rate, by counting.** I counted 260,284 views, with everybody at home and a follower. The worst has 913,000 triangles, and the worst for draw calls has 446. Your limits are a million and 500.
  A usual view of the finished castle has about 454,000 and 166. People and the game's own things are **estimates** in that sum: I can't measure them here. How many frames that gives on your PC, only your PC can say.
- **That count depends on the game drawing only what is in view.** The mod marks its rooms and openings for that, the way the game's own editor does, but it is untested.
  If walls or rooms are missing, run the setup script again with `--draw-everything`. In the worst view that means about 2.6 million triangles and 1,950 draw calls, far over your limits, so it is for finding out what is wrong and not for playing.
- **Paintings after dark.** A few have no lamp of their own and hang by what light there is. By my count they can be read; your headset decides. The two meant for the great hall hang in other rooms, because its view has no draw calls left, and the armory and the kitchen have no free wall for one.
- **Darkness.** A picture on a screen can't show whether near-black turns to gray murk in your headset. Your lighting mods change it as well. That is why it is high on the list below.
- **Difficulty.** A made-up average player wins the four story evenings on the first try in 81, 66, 50 and 37 percent of tries, and the three later ones in 62, 60 and 50.
- **Faces are unchecked.** I couldn't look at MGO's. Each resident has three to choose from, nearly all borrowed from nameless adults in the game. The bug-report power switches between them. Whoever gets new faces out of your preset mod wears the first of those from the start.
- **What new faces and bodies leave in a save.** If a save was made with the new faces and they are taken out, the game says once that something is missing. It is these faces. Say yes: everybody has a borrowed face again. A body once given stays in the save. To be rid of it, load a save from before you met her, or give her another body in OBody's own menu.
- **Clothes from other mods are unconfirmed** until your PC has matched and measured them: standing, walking and sitting. You chose them, so how much skin they show is no reason to leave one out. If one fits badly, she wears it all the same, and the session lists it for you by her number, so that you can judge it in the headset. It stays out only if it is missing, can't be loaded, would crash the game or would leave a part of her missing. Then she wears clothes from the game itself. "Another outfit, please" always has her own clothes among the choices.
- **The session on your PC won't install clothes mods for you,** because Nexus wants your login. It sends you the ones that are missing, with what to choose in each. Add them in the profile `Tallowmound`, so your usual game stays as it is.
- **Building outfits in BodySlide** is a step of its own, only for outfits you have that were never built. It works on a copy and puts the result into a folder of ours. It was tried here with a pretend BodySlide only. If the real one won't play along,
  those people wear Skyrim's own clothes, and you are told what to click.
- **Colors of borrowed clothes.** From each outfit the session picks the color nearest to the house it belongs to. Three outfits are always dyed, unless their authors don't allow changed copies. Others are dyed if even the nearest color is far off. The rest are worn in the colors their makers gave them.
  You asked for every color to be aged to the haunted tone: for borrowed clothes that is done only in part.
- **Followers.** I found no reliable source on whether every follower will sleep in a bed of this castle. They also don't walk into the pools. They should wait at the edge.
- **The game's own cups and plates** stand at heights I estimated. The session on your PC measures them.
- **Built but switched off:** two finishing touches to people's looks that need your RaceMenu's scripts compared first.
- **Also unknown:** whether your HIGGS and PLANCK answer as their public sources say. Pointing and pressing does everything in any case.

**Voices,** if you want them:
- A speech model on your PC makes them, from the voices it brings along. No actor and no real person is copied. The package has none.
- You get three to choose from for each person. They say one ordinary greeting and nothing else, so nothing is spoiled. You pick first. Then everything is made, and you are told how many of the spoken lines have a voice.
- The making was tried here with the real Kokoro model. The more expressive one and the lip programs were only tried as stand-ins. Nobody has heard the result in the game.
- They keep to the pace, the loudness and the pauses written for each line. Don't expect acting: this kind of model can't be told a mood.
- Lips move only if your PC has a program that makes lip files. Mantella may bring one. Without one, there is a voice and a still mouth.
- After each new install of the mod, the voices rest until the session on your PC runs `voice.py make` once more, so that nobody says what an older version said. Only changed lines take time.
- If words flash past unread, run `voice.py make`, or switch the voices off.

## 4. How it starts
Choose the profile `Tallowmound`, load a character who is past the opening scenes, from a save that never had this mod, and go to a town. A courier brings a letter. Read it.
No courier after two game days? The letter turns up by itself. Or type `startquest TM_Start` in the console.
The castle comes after the story. To get there sooner, the bug-report power has a "Skip ahead" that jumps one step of the story at a time. Reading its menu is a small spoiler.

**The settings.** Use any bell pull in the castle and choose "A word with the house itself":

| Setting | What it does |
|---|---|
| Haunting: gentle | one step lighter, and it notices you less often |
| Haunting: normal | how it is meant. It starts like this |
| Haunting: strong | one step darker, and it notices you more often |
| Moving magic, on or off | whether anything moves by magic |
| Voices, on or off | only matters if you made some |

"Small helps..." in the same menu switches each of them on or off.

**The bug-report power** is for when something is wrong. Type `startquest TM_Debug` in the console and use the power "Tallowmound bug report". The settings are in there too, under "The house...".

## 5. How to remove it
1. If something is on its way to the market, say you've changed your mind first. Take your things with you, leave through the front door, save somewhere outside, and quit.
2. Choose your old profile in Mod Organizer and close it.
3. Run `python3 tallowmound_setup.py --remove`. It takes out the mod, its profile, the voices, the dyed clothes, the shapes, and the faces and bodies made on your PC. Or delete those folders by hand: they all have "Tallowmound" in their names.

Don't remove it from a character who has played it, because script leftovers stay in that save for good. Your old profile and its saves never contained it.
The backups (`~/Tallowmound-backup`, one full copy of your saves for each session), the building tools (`~/.local/share/tallowmound-tools`, 4 to 5 GB) and the page with the voices (`~/Tallowmound-voices`) stay until you delete them.

## 6. Headset test list
Most important first. Before the first repairs, the pools are ice and the oven is full of snow. That is meant.
Do the tests on a save you can throw away. To get to them early, the bug-report power has "Skip ahead", and "Everybody home" under "The house...". Both spoil a little.
For anything that goes wrong, also send the lines starting with `[TALLOW]` from the script log. The bug-report power writes them.

**Before everything else: two faces**

| # | Do | Should happen | If not, write back |
|---|---|---|---|
| 0 | Meet the water lady and the witch. Look at every face each of them has: bug-report power, "The house...", "Another face, please", standing next to her. Near, from the side, and from across a room | Each one is a clearly grown woman, at once, without having to think about it. Each time the game says which it is, for example "Face 2 of 5." New faces made on your PC come first, then the borrowed ones | Whose face, and the number the game said. That face goes, whatever else is good about it |

**First, because everything else rests on it**

| # | Do | Should happen | If not, write back |
|---|---|---|---|
| 1 | In every place, stand in the doorway and turn round slowly. Then lean through the doorway | No wall or room is missing, and nothing pops in or out | Where you stood and which way you looked. Then run the setup script with `--draw-everything` and say whether that helped |
| 2 | In the evening, with everybody home, stand at the throne end of the great hall and look back down its length. Bring a follower | It stays smooth enough for you. Nobody knows the number yet: it is the fullest view there is | Your usual number, the lowest you saw, and where you stood |
| 3 | Look round the great hall, the foot of the grand stair, the landing and the oldest rooms at all three spooky settings, by day and by night | You always see the floor in front of you, every step, every door and everything you can use. Day is clearly lighter than night. Gentle is one step lighter than normal, strong one step darker. Dark is dark, not gray, and the colors stay | Which place, which setting, day or night, and your lighting mod |
| 4 | At night, at the normal setting, find a corner with no light. Look at the floor, then at the ceiling | The floor is a little lighter than the ceiling | "The ceiling is lighter." That is two numbers the wrong way round, and quickly put right |
| 5 | Save first. In the armory, try to hang a quest item. Then hang a weapon you have improved or enchanted. Go away, come back, and take it back with the button. Count | The quest item stays in your pack. You get exactly one weapon back: the real one, as good as it was, with its name | What came back and how many, and what lay on the floor or in the armory chest |
| 6 | Lay 20 arrows on the arrow rack by hand, pick them up again (point and press) and count. Then lay one gem into a case by hand and take it out by pointing | You have 20 arrows, and the gem. Nothing lies on the floor without a message | Which piece, how you put it there, and what came back |
| 7 | Put ten different things you don't care about in the basket and hang three on the wall. Save, quit, load | The ten are in the chests with the right names. The three hang where you left them | What is missing or moved |
| 8 | After the story, follow the first new thing you notice in the back room, as far as it goes. Sleep or go away now and then. After a raid, walk home | You always know what to do next. Now and then something large has been mended. The door into the home is open again | The last thing that did happen, or which door stayed shut |
| 9 | Each time the great hall has changed, look round it with a follower beside you | Nothing hangs in the air or blocks the way, and the follower gets everywhere you do | What was wrong, and where the follower stopped |

**The people**

| # | Do | Should happen | If not, write back |
|---|---|---|---|
| 10 | At home with company, look round often: when the hour turns, after waiting an hour, and just after waking | Nobody ever appears or vanishes in sight. They walk in and out, and nobody is stuck for more than about twenty seconds | Who, in which room, how far from you, and what time it was |
| 11 | When the hour turns, keep your body still and turn only your head to watch a doorway far away | The same: nobody appears or vanishes there | How far away it was, and how far you had turned your head |
| 12 | Look at every new person from close by, then watch them walk, sit and bend | If the session on your PC found new outfits, that is what they wear. Begin with those on its list of warnings: do you like how they sit? Everybody is dressed at every moment. Nobody looks old, plain or dark-faced | Who, in which outfit. Try "Another outfit", "Another face" and "Plainer, please" in the bug-report power, and say what helped |
| 12a | Stand in front of the sentinel on her plinth in the great hall at noon, for a minute. Go out and come in again. Save and load right in front of her. Stay until two in the afternoon | She holds perfectly still, in a natural pose, the same one every time: no breath, no blink, no cloth that moves. After loading she lives for about four seconds and then holds still again, that is meant. At two she walks away like anybody else | Arms spread, or what moved. The session on your PC can put a real carving in her place for those hours |
| 12b | Look at what each of the eight has on her head, close up and when she goes through a door | It sits in her hair or comes through it. Nothing floats, sinks in, or goes through a door frame | Who, and with which face. "Plainer, please" takes most of it off at once |
| 12c | Only if you added cloth physics (57339): measure the frame rate in the place of number 2 once without it and once with it. Then watch the one who wears the moving robe walk, climb a stair and get up from a chair | The cloth falls and comes back, and the rate stays good enough for you | Both numbers. If it costs too much or looks torn, switch off 57339 and 164917 in the profile `Tallowmound`: she then wears another robe |
| 12d | Only after a second round, when outfits were added or taken back on your PC after you had played: load the save you had before | The new outfits are worn, and whoever lost one is in her own clothes | Who, and that it was an old save |
| 13 | A new one of the household waits somewhere in the great hall until you have seen her. Notice her, then press each of them once, and then again | You see her from some way off, standing still. Each has a name when you point at her, and each answers | Who doesn't answer, whether her name shows, or that you only came across her later |
| 14 | Watch the household work: one sweeping, one carrying something, one stirring. Keep watching until she walks off | You see the work, not empty hands. She stops first, then walks off normally | Who, what she was doing, and what she went on doing |
| 15 | After dark, look at each of them from the far end of the great hall. Do it again the next evening, when she has been to bed and come back | You can tell whose people they are, from the front and from the side. Whatever glows on her still does | Who, from which side, and on which evening |
| 16 | Walk into one of them while she works, and listen | She lets you through, and nobody says anything you would hear from a guard or a bandit | What was said |
| 17 | Only if voices were made: greet one resident. Then listen to somebody you can't see, and press somebody who is asleep | You hear the voice, it says what the words say, and the words stay up until it has ended. Mouths move if lip files were made | "Words flash past": run `voice.py make`, or switch voices off, and report it. "Never any voice", or only not when she is out of sight or asleep: say which |

**The rooms**

| # | Do | Should happen | If not, write back |
|---|---|---|---|
| 18 | Walk down into both pools and out again. Sit down on the edge, rest a little in the water, and stand where the steam is at eye level | You get out easily, a line says what the rest gave you, and the steam looks like steam | Where you stuck, or whether the steam looked like flat pictures |
| 19 | Wade into the warm pool with a follower, wait a minute, and walk away to the great hall | The follower waits at the edge or comes in, and either way follows you out | Where the follower stood, and any mod that manages them |
| 20 | Go up every stair and down again with a follower. Later, let them stay by the two beds next to the kitchen for a night | Nobody falls through or sticks, and the follower arrives. They use a bed | Which stair, and who stuck. Which follower, and any mod that manages them |
| 21 | Be at home at 6 in the evening, game time, and stay until 8 without using the wait menu. That is about six minutes | Soon after 7 the picture goes dark once, slowly, and comes back in evening light. Nothing jumps | What you were doing, how long it took, and what jumped |
| 22 | Strike each dummy with a blade, swung by hand, and shoot each target, fast and slow | Dummies lean away from you and settle. Targets thud, and the board counts one more. Your skills don't go up | Which one, with which weapon, and what it did. If only swings by hand don't count, say so |
| 23 | On the training floor, talk to the one who keeps it and choose "Call the drill". Do a round with each kind of weapon you use: fists, blade, bow, spell | She calls ten, and you are told what to hit. Every clean hit is counted once, never twice, and the number at the end is right | The weapon, the last call you heard, what you hit, and what was counted |
| 24 | Start another drill, with a follower near, and step off the floor in the middle. Start one more and ask her to stop | It is over at once, both times. No fight, nobody joins in, no bounty, and no skill has shot up | Who joined, or which skill |
| 25 | Bake bread (1 wheat, 1 salt pile), wait an hour, and take it from the oven's sill. Once somebody lives there, look at the long table at half past 8, half past 1 or half past 7 in the evening. Pick up a cup and put it back | The bread is there. Somebody has cooked, and there is a meal on the table. Nothing floats or sinks in, and the cup stays where you put it | What was missing, and the time. Which piece, and by how much |
| 25a | Walk down the long stair along each side wall with a hand on it | It is solid all the way | Where your hand went through |
| 25b | Walk slowly along the great hall and the gallery, look up at the vault from the wall behind the throne with everybody at home, and pass a few tall doorways slowly. Look at the windows at the top of the tower from inside | Nothing changes its light as you pass, nothing flickers at the edges of a doorway, and there is no hole round a window. It stays smooth | Which piece, doorway or window, and the lowest number you saw |
| 25c | Point at everything you can use in the kitchen and the household's room, and press it. After dark, listen in the great hall for a while | Each thing has a name and answers. Now and then something can be heard from far off | What doesn't answer, or that it is always silent |
| 25d | Put a two-handed weapon into a case with both hands. Walk with a light in your hand where three lamps burn | It lies there once. No lamp goes out | What you see twice, or where a lamp went out |
| 25e | After dark, walk along the east side of the gallery and down the grand stair. Stop at each painting, then step up to its brass plate. Point at it and press. Look at the one in the bathhouse too | You can make out each painting without a torch, and it looks like paint. You can read the plate, and pressing says one short line. One of them shows the castle as it is now | Which one is too dark, which plate is blurred, or that a canvas shines or flickers |
| 26 | Do a few things with your hands instead of the button | An answer within a second when your hand is right there | Which thing, which hand, and your controllers |

**The small helps**

| # | Do | Should happen | If not, write back |
|---|---|---|---|
| 27 | Come in on foot, walk to the end of the low passage, and press the slate on the right-hand wall. Do the first thing it says, come back, press again. Then switch it off at the bell pull beside that doorway ("A word with the house itself", "Small helps...") and on again | Chalk you can make out as chalk, also after dark. Up to four lines, each up long enough to read. The second time, what you did is gone from it. Switched off: a bare wall. On: it hangs there again | Which line went by too fast, what it said and what was really there, or whether the slate is a black square |
| 28 | Raise the candle somewhere in the home, far from any bell pull, and pick a place. Do it with a follower too. Then, on the training floor, change from a bow to a sword with the candle in your left hand | You are taken there, and the follower comes after you. "Back to where you were" takes you out again. Changing weapons opens nothing | What you picked, where you ended up, and where the follower stayed |
| 29 | Do a whole round of drills, then press the small black board in the corner by the bench. Do it once with eight or more of ten | You are told your number, and there are as many chalk strokes on the board. After eight or more, "Warmed Up" is under Magic, Active Effects, and gone after about twenty minutes, or when a raid begins | The number you were told, the number of strokes, and whether you could read them |
| 30 | With arrows, a few potions (one you brewed yourself) and lockpicks on you, press the basket by the door and choose "This is what I carry". Put some of each in with "Put things in", wait for "Put away", press again and choose "Top me up". Let a stolen potion be one of them, if you have one | "Counted. N kinds of things." Then, within some seconds, "Packed. You have all you like to carry." and the same numbers as before; or "Still short of ..." with its name. One box to a press | Any number that differs, and of what; how long it took; whether your own brew came back; whether the stolen one is still marked as stolen |
| 31 | After the story, win raids until the chain asks you something. Pull it twice quickly and choose "Not tonight". Pull again and choose a crew. Win, then look in the kettle. Then switch "Choosing who comes" off under "Small helps..." and pull once more | One box, not two, and nothing happens after "Not tonight". Then the crew you named, as strong as before, and 75 gold, but no knock from the kettle. Switched off: the bell at once, no box | How many boxes came, which button you pressed, who came, whether the kettle knocked, and whether the box closed by itself |
| 32 | Save first. When somebody lives there who can be sent, put into your pack a sharpened weapon you don't need, some junk, a key, and a sharpened thing you have marked as a favorite. Press the chest for everything else, "Put things out for the market...", move all four over, close the window and choose "Send it to market". Press the chest again, "I've changed my mind", and look inside. Then do it again, say yes, and sleep there until morning | The window, then a question with two numbers in it. The key and the marked thing are back in your pack, still sharpened. After changing your mind the weapon is in the chest, still sharpened. In the morning one line with the amount, and that much gold in the chest | Whether the window came, whether there were numbers in the question, whether anything lost its sharpening, the gold you were told and the gold you found, and anything that is missing |
