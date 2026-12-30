# Faces, bodies, marks, stone: how it can be built (29 December 2026)

Research only. Nothing was built, downloaded or changed.

**How far to trust each line**

| Mark | Meaning |
|---|---|
| **code** | read in the source code of the tool or mod itself, or in this repository |
| **tested** | somebody wrote down an experiment in the running game, link beside it. Always Skyrim SE, never VR |
| **snippet** | a web search quoted a page I couldn't open. A word can be off |
| **inferred** | follows from the above. Nobody was seen saying it |
| **memory** | general knowledge without a page. Check before use |
| **unknown** | can't be known from here |

nexusmods.com, ck.uesp.net and most Skyrim sites can't be reached from here; GitHub can. Links are numbered at the end.

**What is on his PC, if his list is MGO 3.8.8.1** (public list, state of 25 December 2026 [1]; *which version he runs is unknown*):
Miggyluv's Presets - All-in-One 2.0.6 (Nexus 89150), High Poly Head SE 1.4, KS Hairdos SSE 1.10 (6817), Expressive Facegen Morphs (35785), RaceMenu VR 0.5, Face Discoloration Fix (42441), OBody NG **4.4.3**, "OBodies - 3BA Preset Pack" 2.0.3, CBPC 1.6.4 (21224), CBBE 3BA 2.47, a finished "Bodyslide Output", BnP female skin, SkyPatcher 6.2.1, powerofthree's Papyrus Extender VR 6.1, Skyrim VR ESL Support 1.2, "Modpocalypse NPCs - All Vanilla NPCs". No Faster HDT-SMP. *The last one means that the borrowed faces are already remade on his PC and don't look like the plain game's.*
The All-in-One page says the mod is no longer available (snippet). So what lies on his PC is all there is, and it can never be shipped or fetched again.

---

## The short answer

| | Way | Fallback |
|---|---|---|
| **Faces** | A new tool, `tools/faces.py`, makes a mod folder "Tallowmound - local faces" with a small **normal** plugin. It holds one donor NPC per chosen face, with a finished head file and face picture, and an override of our own resident records in which **only the template** points at the donor. No script change: "Another face, please" works as it does now | Folder or plugin gone, or a face refused by the checks: the borrowed faces are back by themselves |
| **Bodies** | The same tool writes eight body presets of our own, one per woman, thin and full values equal, and ties them to our NPC numbers in OBody's settings: a file of our own from OBody 5.0 on; with 4.4.3 a merged copy of his settings file inside our folder | Papyrus `OBodyNative.AssignPresetToActor`; below that, the weight in the donor record |
| **Marks** | Painted into the local face picture, placed by the head's own shape | leave the picture as it was |
| **Stone woman, body** | One CBPC file of our own with `IsActorBase`; no cloth or hair with physics on her | none needed: she only jiggles a little |
| **Stone woman, on watch** | `EnableAI(False)` after a second in her pose, repeated each time she loads, `EnableAI(True)` before anything else is asked of her. The game's own mannequins are done that way | the present carving |

---

# A. Faces

## A1. What the game needs

**The record.** An NPC_ record of her own (code: field list from two working converters [2][3]):

| Field | What | Needed? |
|---|---|---|
| EDID, OBND, ACBS (flag Female), RNAM race, VTCK voice, CNAM class, AIDT, DATA, NAM5, NAM8, WNAM | a normal, complete record. Simplest: copy the record of the vanilla NPC she borrows today and change only the face fields | yes |
| **PNAM** (one per head part) | the head parts. They decide which shapes must be in the head file, see A2 | **yes** |
| **NAM7** weight | the neck of the head file is baked for one weight, see A3 | **yes** |
| **QNAM** (3 floats) | color of body, neck and hands | **yes**, or two-colored skin |
| HCLF hair color | a CLFM record. The game doesn't recolor a finished head [2], but wigs, hoods and RaceMenu read it | should match |
| FTST head texture set | only if the preset has its own skin picture. The baked head carries its pictures in the .nif | optional |
| NAM9, NAMA morphs, TINI/TINC/TINV/TIAS tint layers | only used if the game rebuilds the head. Then they save something of the face | optional, helpful |

**The two files**
- `meshes\actors\character\facegendata\facegeom\<plugin.esp>\<00XXXXXX>.nif`
- `textures\actors\character\facegendata\facetint\<plugin.esp>\<00XXXXXX>.dds`

`<plugin.esp>` is the plugin that **defines** the NPC, not one that overrides her. The number always begins with `00`, eight digits. No search anywhere else [4] (code, tested). For a light plugin the number is cut to three digits (`00000XXX`); RaceMenu itself does `& 0xFFF` for light and `& 0xFFFFFF` for others [5] (code). **With numbers from 0x800 to 0xFFF both spellings are the same**, so the files stay right whichever flag the plugin has.

**Light plugin in VR.** VR 1.4.15 knows none by itself. "Skyrim VR ESL Support" adds it [6]. Nothing there speaks about face files (unknown). **A normal plugin is safer**: numbers from 0x800, header 1.70, no light flag. Price: one of the 254 places. If his list is full, set the flag; the file names don't change.

## A2. When a face turns dark

The best source is a series of controlled experiments in the running game [7] (tested):
- The game works out which head parts she must have: every PNAM part, **their extra parts** (hairline, lashes), and **the race's default parts for every kind that PNAM leaves open**, the mouth among them.
- **If one PNAM or race default part that has a model finds no shape of the same name in the head file, the whole head is thrown away and rebuilt, without the face picture: dark face.** Name means the EditorID of the HDPT record.
- Extra parts are judged more mildly: a hairline only has to be *there*, under whatever name; missing altogether means dark. A second part of a kind that can exist only once (brows, for example) isn't missed. **Our tool should be stricter than the game: every part by name, else refuse or ask.**
- Extra shapes in the file do no harm. Of a kind that can exist only once, the first PNAM entry counts. Scars may be several. Vampire races that work with an overlay list don't add their defaults.
- **The face picture is read only from its fixed place.** The path inside the .nif (slot 6) is ignored for NPCs.
- A missing picture: listed as a cause by another project [4], not tested in [7].

Other pictures of the same illness (snippets and [4]): **purple or white** = a texture is missing. **Gray or dark only on some** = head file from another plugin wins, or a plugin that changed head parts comes later than the files. Changing number or plugin name without renaming the files. "Face Discoloration Fix" keeps the tint but still rebuilds the head: it hides the mistake and the face is wrong. The tool must not count on it.

## A3. When the neck shows a seam

| Seam | Cause | How sure |
|---|---|---|
| **Gap or ring, one can see through** | the head was baked at another body weight than NAM7. The file holds its weight; the game adds none [8]. One project made the same mistake, saw the ring, exported again at the right weight, and it was gone [9][10] | tested |
| **Color step** | QNAM isn't the color the face picture has at the neck | code (how both are blended, C1) |
| **Step in shine or structure** | the head file names other skin pictures (slots 0, 1, 2, 7) than the body's skin: other race, or another skin mod | code/tested [4] |
| **Different race's head** | race default parts and skin differ. Race and sex must be those of the preset [2] | code |

So: **weight, race, skin pictures and QNAM belong to the face.** Nobody may change them afterwards.

## A4. What is in the preset files

**.jslot** (JSON; read in RaceMenu's own code [5]):
`version` {signature, formatVersion 3, skseVersion, runtimeVersion}; `mods`, `modNames`; `headParts` [{type, formId, formIdentifier}]; `actor` {weight, hairColor (one number, R·65536 + G·256 + B), headTexture}; `tintInfo` [{index, color, texture}] (skin tone first); `faceTextures`; `morphs` {`default` {morphs, presets}, `custom`, `sculptDivisor`, `sculpt` [{host, vertices, data}]}; then transforms, overrides, body morphs.
- `formIdentifier` looks like `Plugin.esp|hexnumber` (the exact spelling wasn't seen: *check one file*). `type` is **not** the head part kind and must not be used [9].
- **I found no field for the race.** It has to come from folder or file name and be checked against the head parts' list of races.
- Sculpt and custom sliders have no field in an NPC record. They exist only in the head file [9].

**What "Export head" writes** (code [5]): one .nif and one .dds in `Data\SKSE\Plugins\CharGen\`.
- .nif: root node without a name, below it the node `BSFaceGenNiNodeSkinned` with all shapes hanging on the live face, and the bones. Head, mouth, eyes, brows, lashes, hair, hairline, whatever was on it. **Shapes keep the EditorID of their head part as name.** Skinned, neutral expression. Texture paths filled in, slot 6 = the exported .dds.
- Also inside if they were there: RaceMenu's face paint shapes ("... [Ovl0]") and stray parts such as elf ears. Harmless for A2, but ugly: remove.
- .dds: the finished face picture, uncompressed, most likely without smaller steps (mipmaps).

**What Miggyluv's files are.** Search results say that the sculpt is loaded with "Import Head" in RaceMenu's Sculpt tab (snippet). Such files are usually exports as above, so they probably hold every shape, but **a head-only file is possible (unknown)**. The first step of the tool is to look.

## A5. Can the exported head be used as it is?

**Yes, for the most part.** RaceMenu's own function for custom followers, `LoadExternalCharacterEx`, copies exactly these two files, unchanged, to the facegeom and facetint places of the NPC [5] (code). A project with a goal like ours put such a head on an NPC and checked it in the game: right parts, no dark face; the only fault was the neck ring from the wrong weight [9][10] (tested, SE).

What has to be right or be changed:

| Thing | What the tool does |
|---|---|
| Shape names = EditorIDs | They are, if PNAM lists the **same** head parts. So PNAM is built from the file: shape name -> HDPT record of that name. Must agree with the .jslot |
| Missing shapes | work out the full list as in A2. One missing and the preset is refused |
| **Vertex count** | shapes move by the head part's .tri files (blinking, speech). The .tri of the HDPT must have as many vertices as the shape, or she can't blink or the face tears. High Poly Head's head has **3832** vertices (measured by another project [11]); the plain one fewer. Fine as long as the shape hangs on High Poly Head's own part |
| Bones and skin instance | keep |
| Slot 6 | set to the new path. The game ignores it, tools don't |
| Face paint shapes, strays | remove, or make invisible if removing breaks the file |
| Root node | give it a name such as the file name. One tool does [2]; if needed is unknown |
| Hair color | sits in each hair-kind shape (hair, hairline, brows). Leave, or see A8 |
| Texture paths | every one must be found with `pc.find`. Paths with a drive letter or `data\` in front get cut |
| Picture | add mipmaps, keep at most 1024 or 2048, see C1 |

**Never** make her head from the .jslot alone: a slider-only copy lost more than half of the shape (41 to 42 percent explained by plain sliders, measured on two heads [11]).

## A6. How others do it, and what we can use

| Tool | What it does | On his Linux PC |
|---|---|---|
| **SSE NPC Manager (185193)** | Port of the author's Fallout 4 tool. Preview, edit, reads .jslot, bakes heads; the page itself warns that the Skyrim build isn't tested on large mod lists (snippet). Needs the .NET 8 **Desktop** Runtime and has to run inside Mod Organizer (snippet). The Fallout 4 source is `net8.0-windows`, a window program with Direct3D/OpenGL parts [12] (code) | **Not a Linux program.** Only through Wine/Proton with that runtime inside, untested by anybody I found. It has a command line for baking (`--bake-all --windowless --esptarget ... --outdir ...` in the FO4 source; for the port: unknown). **Don't build on it.** At most a second opinion |
| EasyNPC, NPC Plugin Chooser 2 | choose between NPC mods, copy records and head files into one plugin | .NET, Windows. A Linux mod manager starts the second one with special arguments, so Wine may work [13]. They need an NPC mod as source, not presets |
| NPC Replacer Converter | turns NPC replacers into SkyPatcher or template form | needs replacers as source (memory) |
| RaceMenu Atelier [2], FollowerForge [3] | the player's face or an exported head -> NPC with record and head file. **Same as our plan** | first: SKSE plugin for SE/AE; second: Windows, .NET 10, header 1.71. Good as patterns, not as tools |
| A Python set `jslot2npc.py`, `facegen_install.py` [9] | the same steps on Linux with Python, tested in the game with one face | closest to ours. Its rules are in A2 to A5. No licence was looked up, so take the rules, not the code |
| Proteus | saves and applies the player's looks in the game. **Its "clear NPC edits" deletes face files on disk, even of installed mods** [9] | don't |
| RSV, SynthEBD | hand out skins, bodies, head parts to everybody by rules, through scripts or patches | for crowds, not for eight women. SynthEBD writes OBody's settings too |
| Creation Kit, Ctrl+F4 | bakes a head from record fields. Knows no sculpt, and can't bake the high poly sculpt again (snippet) | Wine; loses the face |
| RaceMenu by script, in the game | `CharGen.LoadCharacter...` for an NPC | works on live actors, heavy, and writes into game folders. In VR the riskiest way |

## A7. How our residents get such a face

**Today** (code): three placed actors per resident, `Faces[0..2]`. Each has her own NPC record `TM_Npc<Who><n>` with `TemplateFlags = Traits` and a vanilla NPC as template. The game walks to the last NPC in the template chain and takes race, head parts, weight, colors and **the head file of that NPC, in the folder of the plugin that defines it** [14] (reverse engineering of the game, confirmed by today's working faces). `NextFace()` swaps the actors.

**Recommended: change where the template points, from outside.**
The local plugin holds
1. donors `TML_Face_<Who>_<k>`: complete NPC records, never placed anywhere;
2. overrides of `TM_Npc<Who><k>`: byte for byte ours, **only TPLT changed** to the donor.

- "Another face, please" needs no change. Our plugin gets no new master and doesn't know about it.
- Local plugin missing: the borrowed faces are there again, also in a running save (inferred: face, weight and tone are read from records when she is loaded).
- **Trick for the overrides:** give the local plugin the same masters as `Tallowmound.esp` in the same order, then `Tallowmound.esp` itself, then the rest. Every number inside our record then stays valid without translation.
- **Drawback 1:** an override grows old when our plugin is updated. The tool stores a checksum of our eight times three records; `check`, and the installer's "STILL TO DO before playing" line, must say when it has to run again.
- **Drawback 2:** a preset *replaces* the borrowed face in its slot. Three presets hide all three. Fewer presets leave the rest borrowed. That matches the order ("the borrowed faces stay as fallback").
- **Azhkarra's third face** (`true`) has no template but her own record with horns and red eyes. Leave that slot alone; presets go into 0 and 1.

**If he should be able to reach all six in the headset:** add `Faces[3..5]` to our own plugin (disabled actors, borrowed faces as templates), and let `NextFace()` skip them unless the local plugin is there, asked the way `TM_Wardrobe.Loaded` does (`Game.GetModByName(x) != 255`, else `Game.GetFormFromFile(number, x)`). Costs 24 actors, new bits in the wardrobe's `Fits`, and a new save state. **I would not do it at first.**

Weighed and dropped: SkyPatcher's `copyVisualStyle` (one more DLL between us and the face, behavior with template NPCs unknown); `PlaceActorAtMe` with local records (new actors in the save); setting faces by script.

**After a change of face the wardrobe has to be measured again** (`look.py fit`): weight and hair may differ, and `faces` in `data/wardrobe.json` says which outfit goes with which face.

## A8. What can be changed in a baked head

| Change | Safe? | How |
|---|---|---|
| **Hair color** | yes | the hair color in every hair-kind shape of the .nif, and a CLFM of the same color for HCLF. The numbers aren't the same: one tool's notes say the .nif holds **twice** the CLFM color (color/128, not /255) [2][3]. Copy the relation from a vanilla head on that PC |
| **Brow color** | yes | the same field in the brow shape |
| **Eye color** | yes | another iris picture in slot 0 of the **same** eye shape. Name and PNAM stay. Pictures only from the same eye mesh layout, best from the same eye mod |
| **Makeup, freckles, scars, lips** | yes | paint the face picture, C1 |
| **Age, freckles of the game** | yes, small effect | the "detail" picture in slot 3 of the head shape. The game has some for age and freckles, names like `femaleheaddetail_age40` (memory: look them up on the PC) |
| **Brow shape** | only the picture (slot 0), within one brow mod | the brow mesh was bent to this face. Another brow mesh floats or sinks in |
| **Other hair** | with care | take hair **and** its hairline from KS Hairdos, both names into PNAM, drop the old ones. The stored mesh is for weight 100: add the hair .tri's `SkinnyMorph` times (1 - weight/100) [8][12]. Needs the skin instance copied with its bones. Plain hair only, none with cloth physics |
| Skin tone | with care | face picture and QNAM together, never one alone |
| Head, mouth, eyes from another woman, race, weight | **no** | shapes, neck and expression files belong together |
| The game's scars and brows on High Poly Head | **no** | they stretch and flicker (community notes [15]) |

**Order of work: choose first, change second.** Hair color, eye picture and marks are enough to make eight women of one author's hand look different. Hair mesh swaps only where the hairdo is part of her core (the vampire's piled hair, the plaits, the low knot).

## A9. Choosing three per woman

The tool makes the list, a person (the PC session, then he in the headset) picks from pictures.

1. **Collect.** Every .jslot below `SKSE\Plugins\CharGen\Presets` and every .nif/.dds pair in the winning files of that mod. Pair by file name.
2. **Name and race.** Split folder and file name into woman's name and race. Unknown race: read it from the race lists (RNAM) of the head parts. *Only a guess until the files are seen.*
3. **Refuse** when: a head part's plugin isn't active; no HDPT of that name; a shape is missing (A2); vertex count of shape and .tri differ; any picture isn't found; the .dds can't be read or isn't square; race or sex don't fit; `skin` says more than 12 at the neck. Always print the reason.
4. **One name, one resident.** Group by name without race, sex and version words. Give each name once, starting with the resident who has the fewest candidates. Agnes, Chara and Raelin therefore count once each, whatever the race.
5. **Look.** `look.py`'s pictures above the collar, all of one race on a sheet. Who looks girlish is dropped **by eye**. No tool can judge that.
6. The pick goes into a small list in the local mod folder (names of files only), so that `make` gives the same result again.

| Resident | Race for presets | Her own marks from the order |
|---|---|---|
| Eira | Breton | black hair, low smooth knot |
| Azhkarra | Dark Elf, slots 0 and 1 only | red eyes, own hair, horns come as separate pieces |
| Maud | Redguard | long loose honey hair. Fewest candidates: choose for her first |
| Gudrun | Nord | the most mature, thick plaits |
| Quintilla | Imperial | black piled hair. Stay with the living Imperial race; red eyes by picture. A vampire race brings other default parts |
| Linn | **not said in the order.** Today Dark Elf, Breton, Nord. I'd take Breton | wet strands |
| Isveig | Breton, or Nord | pale, frost |
| Steinvor | Nord | hair up and close to the head, no physics |

Two pairs share a race (Eira/Linn/Isveig, Gudrun/Steinvor). There the choice needs the most care.

---

# B. Bodies

## B1. OBody NG

**VR.** The author says one build serves SE, AE, VR and GOG, has no VR himself, and calls reports from VR mixed (snippet/readme [16]). MGO ships it, so it runs in that list. Needs RaceMenu VR and PapyrusUtil VR.

**The file.** `Data\SKSE\Plugins\OBody_presetDistributionConfig.json`

```json
"npcFormID": { "Tallowmound.esp": { "000ABC": ["TML Eira"], "000ABD": ["TML Eira"], "000ABE": ["TML Eira"] } }
```

- Hex digits as text, no `0x`, at most eight, leading zeros don't matter; the load order part is thrown away. More than eight characters run past the buffer: never do it [16] (code, 4.4.3).
- The numbers are those of our **NPC records** (`TM_NpcEira0..2`), not of the placed actors, and not of the donors (inferred from the lookup by actor base: *check the log*).
- **Order in 4.4.3** (code, and [17]): blacklists (`blacklistedNpcs`, `blacklistedNpcsFormID`) -> `npcFormID` -> `npc` (by name) -> then groups: faction, class, plugin, race -> random (the order of the groups was read in 5.3, not in 4.4.3). An NPC on a blacklist never gets her body.
- **Trap in 4.4.3** [17]: if there are no presets left for random use for a sex, it stops before it looks at single NPCs. Never blacklist all the others.
- Presets are found by exact name among the BodySlide .xml files. Skipped are names with *cloth, outfit, nevernude, bikini, feet, hands, push, cleavage, armor*. Sets with *himbo, talos, sam, sos, savren* count as male [17]. Our names must avoid all of these letters in a row.
- Slider value = thin + (full - thin) · weight/100, then divided by 100, not capped (code, [17]).
- Someone who has a body already keeps it. New settings only count for people met afterwards, or after pressing its key (O) or a call from a script (code, [15]).

**A second file?** **From OBody 5.0.0 on:** `Data\SKSE\Plugins\OBody\obody_includes\*.json`, read in alphabetical order, later wins; only `npc`, `npcFormID` and `npcPluginFemale/Male` allowed; broken JSON stops the reading [16][18] (code; release notes). **Version 4.4.3, the one in MGO 3.8.8.1, has none** (code: no such lookup in its reader). There, only the one file counts, and Mod Organizer lets us win with a **merged copy in our own folder** without touching his.

## B2. What happens to clothes

- OBody and RaceMenu bend a body through the `.tri` file named inside the mesh (BODYTRI), made by BodySlide with "Build Morphs". Clothes built **with** it follow her. Clothes **without** keep the shape they were built with, and skin comes through (code/[15]).
- **Two ways that fit, and never a mix of both:**
  a) outfit built with the *same base* as the installed body, **with** `.tri`: follows any body. This is what MGO's own output should be;
  b) outfit built with *her* preset, **without** `.tri`: fits only her.
  Her preset **and** `.tri` counts the shape twice.
- The base matters: OBody expects a body built with zeroed sliders. If the installed body was built with a real preset, our values add to it [17]. The tool measures that from `femalebody_0/_1.nif`.
- "ORefit" changes everybody a little once dressed. It can be switched off, or an outfit can be put on its blacklist [15].
- Many of the eight outfits have to be built by BodySlide on the PC anyway: `tools/shapes.py` already passes `--trimorphs`. Recommendation: way a) for every outfit that has a BodySlide project. For the ones without, choose a body close to the plain one.

## B3. Other ways to fix one body

| Way | Works? | Trouble |
|---|---|---|
| **Weight NAM7** in the donor | always, without any mod | tied to the neck of the face (A3); a difference between slim and full only |
| `OBodyNative.AssignPresetToActor(actor, name, True, False)` | yes, one call, no random fallback; other follower makers use it for exactly this and leave his settings alone [19] | in our own plugin: needs a dummy script to compile, and preset names fixed there. In 4.4.3 presumably there (the tracking behind it began after 4.3.7 [20]): *check the script file on the PC* |
| `NiOverride.SetBodyMorph(actor, "slider", "Tallowmound", value)`, then `UpdateModelWeight(actor)` | yes, under a name of our own, kept in the save. Our `TM_Skin` has the test for RaceMenu already | OBody gives its random body on top (values of different names presumably add up). Only if she is blacklisted there |
| RaceMenu BodyGen: `meshes\actors\character\BodyGenData\<plugin>\morphs.ini` and `templates.ini` | needs `bEnableBodyGen=1` | **not together with OBody**; guides tell people to switch it off [15] |
| Another body mesh of her own (WNAM skin with its own armor addon) | yes, even with no body mod | local mesh per woman, no `.tri` = no clash with OBody. Heavy, keep as last resort |

## B4. One body per woman, whatever her face

Weight belongs to the face (A3), and OBody mixes thin and full by weight. **So a preset with two different ends would give one woman three bodies.** Our eight presets therefore have the **same value for both ends** in every slider. Then face, neck and body no longer disturb each other. This works best on a zeroed base, where thin and full mesh are alike (measure it).

Outlines by the order: Gudrun broad shoulders, arms, waist; Linn slight; Quintilla long and narrow; Steinvor broad and straight (stone, no softness); the other four spread between. Height stays with the placed actors' scale (0.96 to 1.05 today; the order wants the sentinel *clearly* the tallest, and today she shares 1.05 with the smith).
Starting point: his 3BA preset pack, closest preset by measured widths, then its values with both ends equal. Sliders that move the ring of vertices at neck, wrists and ankles must stay 0; the tool can read that from `femalebody.tri`.

---

# C. Three smaller questions

## C1. Makeup, freckles, scars, a beauty mark, lip color

**File:** only `facetint\Tallowmound - local faces.esp\<id>.dds` of our own folder. Size: keep what the preset has. 1024 is enough for freckles; the game's own are smaller (memory: look on the PC).

**What a painted pixel does.** The shader mixes softly, per color channel (code: Community Shaders' copy of the game's shader [21], same formula as `soft` in `tools/look.py`):

    seen = skin² + 2 · tint · skin · (1 - skin)      then · 3.98 · detail picture

| skin (0-1) | tint 0 | .25 | **.5 = no change** | .75 | tint 1 |
|---|---|---|---|---|---|
| .80 pale | .64 | .72 | .80 | .88 | .96 |
| .65 | .42 | .54 | .65 | .76 | .88 |
| .50 | .25 | .38 | .50 | .62 | .75 |
| .30 dark | .09 | .20 | .30 | .40 | .51 |

- So paint **around the tint already there**, never plain color on top. Wanted color -> tint = (wanted - skin²) / (2 · skin · (1 - skin)), cut to 0..1. The tool needs the skin picture for that, at the same spot.
- It can't get darker than skin². On pale skin that is a soft brown, right for freckles, too weak for black lines. Dark lips work: green and blue down, red kept.
- Color only. A scar has no depth and no shine. Two strokes, a light line and a thin dark edge, make it read. Real depth would need a normal map of her own: not worth it.
- **Never paint the lowest part of the neck.** It has to equal QNAM.

**Same picture layout on High Poly Head?** Community notes say: made from the game's head, picture layout close to the original, skins for the plain head fit [15]. An optional file changes the eye sockets. *The tool doesn't have to believe it*: it uses the UVs of the very head file it paints for.

**Finding the places from the head file.** `pc.shapes` gives vertices and UVs of the shape of kind 4 (face). Best trick: draw the triangles into UV space and store **the 3D position of every pixel**. Then marks are drawn as round spots and lines *on the face*, not on a stretched picture.

| Place | How | How sure |
|---|---|---|
| Nose tip | most forward vertex near the middle | sure |
| Middle line, left and right | x = 0 of the head | sure |
| Neck edge | open edge, lowest (`PC.edges`) | sure |
| Eyes, their corners | the eye shape lies in the same space: its left and right half; the head's open edges around them | sure |
| Brows, start and end | the brow shape, nearest face pixels | sure |
| Mouth corners, lips | the mouth shape lies behind the lips. Better: vertices that move most in the head's own .tri for "Aah"/"Oh"/lip morphs, or the color change in the skin picture | fairly sure, look at the picture |
| Cheeks, chin | measured from the points above | sure enough |

Test first that no pixel is used by two triangles far apart (mirrored halves). As I remember the female head isn't mirrored, so a scar on one side only is possible (memory).

**Pitfalls**
- **Compression.** Freckles and thin lines suffer in BC1 (blocks). BC7 is fine and `tools/dye.py`'s `Dds` can write it; uncompressed also works and is 5.6 MB with all steps at 1024. Reports of black faces with very large uncompressed pictures (snippet): stay at 1024 or 2048.
- **Mipmaps.** Write all steps, each made from the painted large one. Without them the face glitters in the headset; with old ones the marks vanish at two steps' distance.
- **Freckles below about 2 pixels** disappear. Some 60 to 120 spots of uneven size and strength, in noise, denser on nose and cheekbones.
- **Paint once from the untouched original**, kept beside it by checksum; painting twice doubles.
- **RaceMenu** writes these files only if somebody calls its export or load functions for that NPC. For NPCs nobody does. A RaceMenu face overlay would lie on top.
- **Face Discoloration Fix** only acts when head and record don't agree (A2). If the marks don't show, that is a sign of A2, not of the paint.

## C2. One resident whose body doesn't move

**CBPC (sure, code [22]).** Every `Data\SKSE\Plugins\CBPConfig*.txt` is read. One file of our own, `CBPConfig_Tallowmound.txt`:

```
Conditions = IsActorBase(Tallowmound.esp|000ABC) OR IsActorBase(Tallowmound.esp|000ABD) OR IsActorBase(Tallowmound.esp|000ABE)
Priority = 1000
```

then **every** setting for **every** node, because a file with conditions stands alone. The highest priority that fits wins; everybody else keeps his files. The tool copies all node names and keys from the installed `CBPConfig*.txt` and `CBPCMasterConfig*.txt` and writes: all `...minOffset` and `...maxOffset`, `linear*`, `rotational*`, `amplitude`, gravity, push-up and collision values = 0; stiffness and damping as they were. With both limits 0 the node can't leave its place.
- Whether version **1.6.4** knows `IsActorBase` is unknown. The comment at the top of the installed `CBPConfig.txt` lists what it knows. Second choice: `IsInFaction(Tallowmound.esp|...)`, then `ActorName(Steinvor)`.
- **No armor keyword for "no bounce"** was found in its code, only `CBPCNoPushUp...` and a few about armor kinds.
- From a script: `CBPCPluginScript.StopPhysics(actor, "node")`, once per node, whether it survives a load is unknown. Not needed.

**3BA** has switches for everybody in its menu. No keyword or spell for one person was found (unknown).

**Faster HDT-SMP.** Moves only meshes that name a physics .xml inside, or whose shapes stand in `SKSE\Plugins\hdtSkinnedMeshConfigs\defaultBBPs.xml`. **So give her none:** hair, outfit and body without `HDT Skinned Mesh Physics Object`. `look.py dangles` already looks for that text; the tool should check her head file too. No setting per person is needed. If one piece must have it: `DynamicHDT.SwapPhysicsFile(actor, old, new, persist)` swaps it for one actor, `TogglePhysics(actor, bones, False)` stops single bones, both per actor (code [23]). MGO 3.8.8.1 has no FSMP at all.

**Hair** without physics is bound to the head bone and can't swing. **Idle movement** (breathing, shifting weight) is animation, not physics: C3 while on watch; otherwise a calm idle.

## C3. One resident held perfectly still

| Way | Pose | Blinks, breathes | Pushed, collision | Can be pressed | Verdict |
|---|---|---|---|---|---|
| **`EnableAI(False)`** | frozen at the last frame: with that switch off the game leaves her out of the animation job [14][24] (reverse engineering, SE/AE) | breathing stops. Blinking belongs to the normal update that is skipped as well, so it should stop (inferred, **look**) | the shell around her stays solid | **yes**: the game's mannequins are actors with AI off, and pressing them opens their box | **take this** |
| `SetDontMove(True)` | keeps moving: idle plays on | yes | can't walk | yes | not still |
| `SetRestrained(True)` | the same, no walking (life state "restrained", [14]) | yes | solid | yes | not still. Useful together with the first, against drifting |
| Paralysis | falls over as a ragdoll | | loose | | no |
| A "freeze" idle | needs an animation of ours in Pandora's output | face still blinks | solid | yes | no: his animation files would have to be made anew |
| Effect shader | only paint. Keep the stone look (`TM_StoneShader`) | | | | together with the first |
| powerofthree's `FreezeActor(actor, 0, True)` | the same switch, plus: can't be pushed, no collision with characters, no hits [25] (code) | as first | **he could walk through her** | probably | second choice |

**What to watch**
- **Moving her.** With AI off, body and shell part: the CK page says that the shell moves and the visible figure stays behind, or that she hovers (snippets). So `EnableAI(True)`, wait, `MoveTo`, wait for `Is3DLoaded()`, pose, wait, `EnableAI(False)`. Exactly what the game's mannequin script does in `ResetPosition` [26].
- **Loading and saving.** The mannequin script does the whole thing again at `OnCellLoad` and `OnLoad` [26]. Take that as proof that the state can't be trusted after a load. Repeat it in `Wake()` and whenever she is loaded.
- **Events need a live graph.** With AI off, idles and unequipping did nothing for another modder [27]. So AI on before: a greeting or any spoken line (lip movement), looking at him, any idle, changing clothes, another face, a moment, a blow. Then wait a second and off again.
- **Caught in mid-blink.** A blink takes about 0.2 seconds, every 0.5 to 2.5 seconds [8]: roughly one freeze in nine would catch her with eyes half shut. If the headset shows it: on for a second and off again, when he is far away or looks elsewhere.
- **The pose.** One idle, `IdleForceDefaultState` as now, then 1 to 2 seconds before the freeze. Never while she is still turning.
- **Another report** says that AI switched off by script isn't always deep, and packages took over while waiting or sleeping (SE, a display mod's comment). So a "stay here" package under it as well, and `SetRestrained(True)`.
- **PLANCK** (touching people in VR) runs its own body physics. She is already spared by `SpareOne`. Try pushing her.

**Cost.** Less than a standing woman: no packages, no thinking, no animation. She is still loaded, skinned and drawn, so the picture costs the same (inferred). Whether she still counts among the 20 or so fully simulated people (memory) is unknown; with one person it doesn't matter.

**Compared with today's carving:** the carving is safer. The living way gives the same clothes on watch and off, without copying anybody's armor, which is what the order asks. It keeps to the limits. *Keep the carving in the plugin* and choose it when her outfit isn't there or the headset test fails.

---

# D. Recommendation, step by step

## D1. Faces: `tools/faces.py`, after the pattern of `tools/dye.py`

Commands: `see`, `make`, `on`, `undo`. Everything under `T.alone(p.mo)`, with Mod Organizer and game closed.

1. **`see`** (changes nothing): collect, pair, check (A9). Print per file: shapes, vertex counts, head parts with their plugins, missing things, weight, size of the picture. **The very first run decides whether the .nif files are whole heads.** Sheets of pictures above the collar into `build/`.
2. **Pick:** up to three per resident, one name once. The pick list lies in the local folder.
3. **`make`** for each pick:
   1. PNAM from the shape names (`p.table('HDPT')` by EditorID); compare with the .jslot; work out extra and default parts; refuse if one is missing.
   2. **Weight:** compare the neck edge of the head with the body's neck edge at weights 0 to 100 and take the best fit. It should be the .jslot's weight. More than a hair's breadth (0.1 units) apart: refuse. *This is the check against the ring.*
   3. **QNAM** = average of the .dds along the neck edge. Average, not one pixel. Skin pictures in slots 0, 1, 2, 7 = those of her race's body skin, unless the preset's are the same mod's.
   4. Donor = copy of the vanilla donor's record with PNAM, HCLF, FTST, QNAM, NAM7, NAM9/NAMA (if the .jslot has them) changed; EDID `TML_Face_<Who>_<k>`; no template; number from 0x800, kept in the list as `ids`.
   5. Head file: strays out, slot 6, hair color, eye picture, marks (C1). Written with `tools/nif.py`, read back with `pc.shapes`, same vertices.
   6. Overrides of our records with TPLT changed.
   7. Plugin **normal**, header 1.70, version 44 records, masters as in A7. High Poly Head, KS Hairdos and eye mods become masters **of the local plugin only**. *(If such a mod is ever removed, the game won't start with a missing master: Mod Organizer warns, and `check` should.)*
   8. List first, then files (`write`), then read everything back the way the game will: donor found, head and picture found, names complete, `look.py skin` at most 12 apart, `look.py fit` for every outfit.
   9. A face that fails is left out, **with its override**, so the borrowed one stays.
4. **`on`**: `+Tallowmound - local faces` in the profile Tallowmound, plugin **directly after `Tallowmound.esp`** and after its other masters. (The dyes go *before* ours; this one must not.)
5. **`undo`**: lines out, listed files away.

**Places in our own files that count on two local folders today** (code): `MADE` in `installer/tallowmound_setup.py` line 19; line 513 (`zip(MADE.items(), ('dye', 'shapes'))`); `tools/pc.py` line 7 unpacks exactly two; `look.py`'s `faces` list knows vanilla names, so it needs a switch to look at `TML_Face_...`.

**If the files aren't whole heads:** he exports them once himself, two to three minutes per face, tested on SE [10]: RaceMenu open; click another race and back (without that the old head parts are exported); load the preset, import the head; **set the weight slider**; Sculpt tab, export; leave without saving. Whether these keys are reachable in RaceMenu **VR** is unknown.

**The PC session checks:** `see` and its reasons; pictures side by side, eight women in one light; `skin`, `fit`. **He checks in the headset:** dark or gray, neck from the side while she turns her head, blinking, lips when she speaks, hair at crown, comb, horns and hood, two steps away and close.

## D2. Bodies: part of the same tool (`faces.py bodies`) or of `shapes.py`

1. Read OBody's version. Does `OBody.dll` contain the text `obody_includes`? Is there an `AssignPresetToActor` in `OBodyNative.pex`?
2. Measure the installed body: zeroed or built with a preset? Neck ring the same at both weights?
3. Write `CalienteTools\BodySlide\SliderPresets\` + one .xml with eight presets "TML Eira" ..., both ends equal, set and group names copied from a 3BA preset that OBody accepts there. In **our local folder**.
4. Settings: with includes, `obody_includes\Tallowmound.json` with `npcFormID` only. Without, his winning `OBody_presetDistributionConfig.json` read, our entries merged, everything else untouched, saved in our folder; store the checksum of his. **When his changes, ours is old:** `check` says so and `make` runs again.
5. Our folder must win over his OBody folder **and over "overwrite"**, where OBody or its tools may have saved a changed copy. If one is there: stop and say so.
6. Build the outfits: `shapes.py` with the base the installed body has, with `.tri` (B2 a).
7. **PC checks:** OBody's log names our presets; in the game press its key at each woman and read the name. If she was met before, reset her there once. **He checks:** clothes at waist, chest, arms while she walks and sits; the outlines side by side.

**Fallbacks:** OBody ignores us -> the Papyrus call in `Ready()`, behind `SKSE.GetPluginVersion`. An outfit without `.tri` clips -> body closer to plain for her, or outfit built with her preset and no `.tri`. All fails -> random bodies as today.

## D3. Order of work

1. `faces.py see` on the PC, before anything else is built on it. 2. One single face for one resident, from file to headset. 3. Then all. 4. Marks. 5. Bodies, then outfits built to them. 6. The stone woman: CBPC file, then the frozen watch, tried for one evening next to the carving.

## What can go wrong, most likely first

| | Seen as | Then |
|---|---|---|
| Preset files are head-only, or shapes are missing | `see` refuses many | export by hand, or fewer faces |
| Weight or tone wrong | ring or color step at the neck | the tool measures both; he sees the rest |
| Local override older than our plugin | old packages, wrong clothes after an update | checksum, "STILL TO DO", `make` again |
| Another mod changes the same head parts | dark face | `see` again after each change to the mod list |
| His OBody settings change, our merged copy hides them | his own changes seem to have no effect | checksum; OBody 5 ends the problem |
| Body differs from outfit | skin through cloth | `look.py fit`, B2 |
| Eight faces by one author | sisters | choose by nose, jaw, brow, age; marks and hair; the side-by-side review |

## What can't be known from here

- What exactly the All-in-One holds: names, races, how many, whole heads or not, whether the .dds are true face pictures.
- Which MGO version he has, and so OBody's, CBPC's and RaceMenu's versions.
- Whether everything read for SE holds in VR 1.4.15. The face rules sit in old engine code and today's borrowed faces use them, so I expect it; **no VR test was found**.
- Whether VR's RaceMenu touches the heads of NPCs while they load.
- Whether blinking stops with AI off, and what a save does to that state.
- How the faces look. Beauty, age, girlish or not, and whether eight look like eight: only pictures from his PC, and he in the headset.

---

# Sources

1. MGO 3.8.8.1, public list: https://github.com/synergyvr-org/mgo/blob/main/assets/mgo-3.8.8.1.csv
2. RaceMenu Atelier (readme, guide, `src/FaceExport.cpp`): https://github.com/rustyoldsword/RaceMenuAtelier
3. FollowerForge (readme, `FaceGenSwapper.cs`): https://github.com/SenjuWoo/FollowerForge
4. houseCARL, `docs/facegen.md`: https://github.com/Avick3110/houseCARL
5. RaceMenu source, folder `skee64` (`PresetInterface.cpp`, `NifUtils.cpp`, `PapyrusCharGen.cpp`, `BodyMorphInterface.cpp`): https://github.com/expired6978/SKSE64Plugins
6. Skyrim VR ESL Support: https://github.com/Nightfallstorm/SkyrimVRESL
7. Dark face experiments, August 2026: https://github.com/Piranha91/NPC-Plugin-Chooser-2/blob/HEAD/docs/DarkFaceTriggerInvestigation-2026-08.md
8. OpenSky, `docs/skyrim/actors/face-morphs.md` (weight, blinking): https://github.com/jjgroenendijk/opensky
9. Preset to NPC on Linux, `wf/workflows/racemenu/bake.md`: https://github.com/justty32/modding_skyrim
10. The same, `bake-export.md` and `wf/lessons/faces-racemenu-runtime.md` (exported head on an NPC, neck ring by weight)
11. FaceForge, `app/qa/measure-exported-head.py`: https://github.com/SenjuWoo/FaceForge
12. NPC Manager, Fallout 4 source: https://github.com/MANOLOV02/FO4_NPC_Manager ; the Skyrim page only through search results: https://www.nexusmods.com/skyrimspecialedition/mods/185193 , https://schaken-mods.com/forums/topic/329999-sse-npc-manager/
13. Amethyst Mod Manager: https://github.com/ChrisDKN/Amethyst-Mod-Manager
14. SkyrimCoop, `docs/re/systems/copy-face-tints.md`, `actor-ai-and-copies.md`: https://github.com/blockheads/SkyrimCoop
15. Community notes on High Poly Head, OBody, BodyGen (Chinese): https://github.com/lambertyu233/skyrim-docs (folder `character-appearance-kb`)
16. OBody NG, tag 4.4.3 `src/JSONParser/JSONParser.cpp`, main `ConfigLoader.cpp`, releases: https://github.com/Aietos/OBody-NG/releases?page=2
17. `tools/bodyslide_obody_config.py` in [9]: rules of OBody 4.4.3 as found by its author
18. `docs/obody-feature-map.md`: https://github.com/ReidenXerx/fo4-silhouette
19. GenerateFollower, `src/BodyPresets.cs`: https://github.com/858e-byte/GenerateFollower
20. `inc/obody/OBodyNative.psc`: https://github.com/sltriggersredux/sltriggersredux
21. Community Shaders, `Lighting.hlsl`: https://github.com/doodlum/skyrim-community-shaders
22. CBPC, `CBPC/config.cpp`, `config/Basic/skse/plugins/CBPConfig.txt`: https://github.com/Acro748/CBPCSSE
23. Faster HDT-SMP, `dhdtPapyrusFunctions.cpp`: https://github.com/Tonycubed2/Fast-HDT-SMP-Variant-Patch , https://github.com/DaymareOn/hdtSMP64
24. A frozen actor gets no animation: https://github.com/blockheads/SkyrimCoop/pull/121
25. Papyrus Extender, `src/Papyrus/Functions/Actor.cpp`: https://github.com/powerof3/PapyrusExtenderSSE
26. The game's mannequin script as rewritten by the Unofficial Patch: https://github.com/russo-2025/papyrus-compiler-test-sources/blob/HEAD/USSEP/mannequinactivatorscript.psc
27. `ZNC_ZenScript.psc`, comments from play tests: https://github.com/zenematics/zenderal-patches
