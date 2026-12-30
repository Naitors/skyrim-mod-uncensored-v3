# Outfits: what is known about each clothes mod (29 December 2026)

SPOILERS. Facts only, for `data/wardrobe.json` and `PC-FINISH.md`. Nothing was downloaded or copied.

**How far to trust this.** nexusmods.com, modbooru.com, synergyvr.org and reddit can't be opened from here. What is marked *seen* was quoted or summed up by a web search from the page that is linked, so a word can be off. Two sources were really opened and read, both on GitHub: the mod list of MGO 3.8.8.1 and the FSMP wiki.

| Mark | Meaning |
|---|---|
| **seen** | a page says so, link beside it |
| **inferred** | follows from what a page says, or from how the engine works |
| **unknown** | no page said it. Don't fill it in from imagination |

## The short of it

| # | Outfit | Plugin and items known? | Fully dressed? | Main trouble |
|---|---|---|---|---|
| 1 | 1660 Gown 30277 + 20878 | yes, with numbers | long gown, neckline unknown | The BodySlide mod is older and brings its own plugin, without the lace collar |
| 2 | Apachii's Maid Armor 67952 + 69613 | yes, with numbers | unknown. ModBooru tags the whole set "skimpy outfit" | Moving skirts, needs FSMP |
| 3 | Wild Witch 81085 | plugin yes, names and numbers no | unknown | Cloth physics is optional: leave it off |
| 4 | Deze Clothing 50446 | yes, with numbers. **Our names lack the word "Deze"** | **Doubtful: its own page calls it "lore friendly and sexy", ModBooru tags it "skimpy"** | see left |
| 5 | Queen's Gambit 200350 | item name yes, plugin and number no | unknown. The neckline shows skin | The still version had a badly weighted lower dress |
| 5b | Vampire armor 143980 + 95284 | pieces yes, plugin and numbers no | corset and pants, open places unknown | It is a **replacer**. High boots sink into the floor without a heels mod |
| 6 | Nocturnal II 164917 | pieces yes, plugin and numbers no | unknown | Skirt needs FSMP |
| 7 | Silverleaf 187554 + 191129 | pieces yes, plugin and numbers no | unknown. Parts can be switched off in BodySlide | The patch wanted is the **optional** file, the main file is for another body |
| 8 | Centurion 44981 + 52527 | yes, with numbers | **Doubtful: the author's own page says "Lore Friendly Skimpy Armor", a second site rates it "high exposure"** | It also brings a quest, soldiers' lines and a load screen that stays |
| 9 | Vestments 37589 + 39198 | names and plugin no | long mash-up of robes and armor, not described as open | 61882 was wrong, the player is right |
| 9b | Vampire Clothing 97185 + 98772 | no | one "Mini Dress" among them: not for us | the player is right |

**Four things that change the plan**
1. **MGO 3.8.8.1 has no FSMP (57339) at all**, and no heels mod. Every outfit with an SMP skirt (2, 5 in SMP, 6, 7 without its patch) needs FSMP to be added first. Users report stretched and clipping skirts without it.
2. **Three of the eight sets are called revealing by their own page or by a catalogue** (4 and 8 clearly, 2 as a set). Everybody here stays clothed, so `look.py fit` decides, piece by piece, before anyone wears them. Have the fallback ready: apron from the game, carved Nordic armor.
3. **Item names in `data/wardrobe.json` are shorter than the real ones** (see 1 and 4). `TM_Wardrobe` compares the whole name and refuses anything else, so those outfits would never be put on as the file stands.
4. **136007 is not Common Clothing Expansion.** That is 134088. 136007 is "Tops And Bottoms - Common Clothing Expansion Separated" (seen: [136007](https://www.nexusmods.com/skyrimspecialedition/mods/136007), [134088](https://www.nexusmods.com/skyrimspecialedition/mods/134088)). `_mods` and PC-FINISH step 5 have the wrong number.

## Does MGO 3.8.8.1 already hold any of them?

Read directly: [mgo-3.8.8.1.csv](https://github.com/synergyvr-org/mgo/blob/main/assets/mgo-3.8.8.1.csv) in the public documentation of the list, 1,730 lines, exported from Mod Organizer, state of 25 December 2026. The page calls it the NSFW version; whether SFW differs in clothes is unknown.

| In the list | Nexus | Version |
|---|---|---|
| **Mage Clothing Expansion** | 128173 | 2.0.1 |
| Mage Clothing Expansion - 3BA (Uniboob) | 128838 | 1.1 |
| Mage Clothing Expansion Expanded - Skypatched | 128950 | 2.0 |
| Common Clothing Expansion, its CBBE 3BA, its SkyPatched | **134088**, 134131, 134253 | 1.7, 1.0.2, 1.2 |
| Skyrim VR ESL Support, and PapyrusUtil ESL Patch | 106712 | 1.2.0 |
| CBBE 3BA / CBBE / BodySlide | 30174 / 198 / 201 | 2.47 / 2.0.3 / 5.6.3 |
| CBPC, XP32 skeleton (XPMSSE), OBody NG, OBodies presets | 21224, 1988, 77016, 163386 | 1.6.4, 5.06, 4.4.3, 2.0.3 |
| RaceMenu VR, SPID VR, SkyPatcher | 156898, 59121, 106659 | 0.5, 7.1.3, 6.2.1 |
| VR Address Library | 58101 | 0.194.0 |
| A folder "Bodyslide Output" (shapes already built for the list) | none | |

**Not in the list:** 30277, 20878, 67952, 69613, 40217, 43472, 81085, 50446, 200350, 95284, 143980, 164917, **57339 (FSMP)**, 187554, 191129, 44981, 52527, 37589, 39198, 150009, 97185, 98772, RaceMenu High Heels or any other heels fix. All of them have to be added by him, and all but the ones with finished shapes have to be built in BodySlide.
MGO 4 RC5, a different and newer list, does have FSMP (4.0.1.0), but none of these outfits, and it no longer has Mage Clothing Expansion or Common Clothing Expansion either (read: [mgo-4-rc5.csv](https://github.com/synergyvr-org/mgo/blob/main/assets/mgo-4-rc5.csv)).

**About headers, for all mods below.** No page names a header version. Two rules help:
- A plugin with a number above `000FFF` can't be light. So numbers below tell which are full plugins and use up one of the 254 places (inferred).
- 1.71 exists since the game version of December 2023. Older files that were not updated since are almost surely 1.70; newer ones may be either (inferred). ESL Support is in the list, so 1.71 is no obstacle by itself.

## 1. The 1660 Gown

| What | Plugin | Item | Id | Body | Header | Needs | Sure |
|---|---|---|---|---|---|---|---|
| gown | `Kozakowy1660Gown.esp` | **Kozakowy 1660 Gown Black** | `001D8E` | slot 32 | full plugin, 1.70 | nothing | seen, header inferred |
| collar | same | **Kozakowy 1660 Lace Collar Gold** | `00332C` | slot 45 | | | seen |
| other gowns | same | Kozakowy 1660 Gown `000D62` (silver, inferred), Gown Gold `0012C6`, Gown Bronze (number unknown) | | 32 | | | seen |
| other collars | same | ... Lace Collar Black `00332A`, White `003328` | | 45 | | | seen |
| headpieces and hoods | same | ... Lace Headpiece Black `002DC2`, Gold `002DC4`, White `0022F6`; Lace Hood Black, White | | 42 (hood: seen) | | | seen. Leave out: her needles sit there |

Names and numbers: [ModBooru 861](https://modbooru.com/mods/kozakowys-1660-gown.861).

- **30277** is "Kozakowy's 1660 Gown UNP CBBE - SSE", the official port, version 1.4.2, women only, with finished shapes for UNP and CBBE. Seen: [30277](https://www.nexusmods.com/skyrimspecialedition/mods/30277). Who ported it: unknown.
- **20878** is "Kozakowy's 1660 Gown - SSE CBBE BodySlide" by docteure, Jeir and kozakowy, 3 November 2018. In BodySlide search `1660 Gown`; it has sliders "Tighten Corset" and "Bustle". Seen: [20878](https://www.nexusmods.com/skyrimspecialedition/mods/20878).
- **The trap:** 20878 brings an .esp of its own, and the 30277 page says it is out of date and lacks what 1.4 added. The lace collars, hoods and headpieces came with 1.4 (seen: [LE page 90889](https://www.nexusmods.com/skyrim/mods/90889)). If its plugin has the same name and wins, the gold collar is gone. So 30277's plugin has to win, and only shapes and BodySlide files are taken from 20878 (inferred).
- **Body:** CBBE, not 3BA. No 3BA version was found; docteure wrote that they only do CBBE. How well it builds with a 3BA preset: unknown. The finished shapes of 30277 have no weight slider and were made for weight 0.
- **Cloth:** no physics. The skirt loops into itself, which makes physics hard to add (seen, comments).
- **Known trouble:** skirt odd in some poses, small clipping, the puffed sleeves cut into the chest while standing still, a wrist seam with CBBE. 1.4.2 hides the seam by bringing its own hands, so watch the skin tone of the hands (seen).
- **Rules:** 20878: no use in anything sold, no conversion to other bodies. 30277: no extra note from the author (seen).
- **Dressed?** A long court gown with sleeves and a separate lace collar. How low the neck is cut: unknown.

**Only the PC can confirm:** which plugin wins; both full item names; neckline and whether the lace collar closes it; wrists; whether the chatelaine sits on the skirt; the skirt while walking and sitting.

## 2. The maid

| What | Plugin | Item | Id | Slot | Sure |
|---|---|---|---|---|---|
| **armored dress** | `Apachii_Maids.esp` | **Maid Armor Elsa Cuirass** | `002E49` | 32 | name and number seen; that this is the one with the breastplate: inferred |
| its gloves | same | Maid Armor Elsa Gauntlets | `002E4C` | 33 | seen |
| its boots, one of two | same | Maid Armor Elsa Greaves / Elsa Boots | `004F70` / `002E4E` | 37 | seen |
| its collar (for the wax seal) | same | Maid Armor Elsa Collar | `004456` | 55 | seen |
| its headband | same | Maid Armor Elsa Headband | `002E4B` | 42 | seen. Leave out: horns |
| **plain dress, best guess** | same | **Maid Clothing Elsa Dress Black** | `002E41` | 32 | name and number seen; that it has the white lace bib: guess |
| with it | same | Maid Clothing Elsa Collar `00445F`, Gloves `002E45`, Shoes `002E47`, Boots `002E40`, Headband `002E3A` | | 55, 33, 37, 37, 42 | seen |
| other black ones | same | Maid Armor Iris Black `003EC0` (shoes `006FE2`), Bella Black `004428` / clothing `004458`, Diana Black `00443C`; Maid Clothing Anna Dress `0033C3` | | 32 | seen, not every search agreed on Anna |
| the one on file | `zzMaidOutfits.esp` | Maid Outfit Black | `000D7D` | 32 | seen |

Numbers: [ModBooru 2124](https://modbooru.com/mods/apachii-maid-armor.2124) and [ModBooru 438](https://modbooru.com/mods/maid-outfits.438).

- **69613** is "Apachii Maid Armor CBBE 3BA BodySlide with SMP Physics" by calaverx11, version 1.4. **The original is 67952**, "Apachii Maid Armor CBBE HDT" by Apachii: 12 outfits as light armor, heavy armor and clothing. Seen: [69613](https://www.nexusmods.com/skyrimspecialedition/mods/69613), [67952](https://www.nexusmods.com/skyrimspecialedition/mods/67952).
- **Why Elsa:** 69613 lists its BodySlide outfits as Anna, Bella Black, Bella Pink, Clara, Diana, Elin, Elsa, **Elsa Armor**, Iris ([Schaken-Mods copy of the page](https://schaken-mods.com/file/apachii-maid-armor-cbbe-3ba-bodyslide-with-smp-physics)). Only Elsa has pieces called Cuirass, Gauntlets and Greaves. No page describes the breastplate.
- **The plain dress with bib and tights:** no page describes any dress in those words. `zzMaidOutfits` is one dress in 23 colors on the game's barkeeper shape, one single piece, no tights named (seen: [40217](https://www.nexusmods.com/skyrimspecialedition/mods/40217)). Apachii's set does have stockings (a comment speaks of their shapes, [2game 67952](https://skyrimspecialedition.2game.info/detail.php?id=67952)). So look there first, Elsa Dress Black before the others.
- **Needs:** 67952, CBBE 3BA, CBPC, FSMP for the skirts ([2game 69613](https://skyrimspecialedition.2game.info/detail.php?id=69613)). 69613 brings its own copy of the plugin, which has to win over the original's. No version without cloth physics was found.
- **Numbers above `000FFF`:** a full plugin (inferred). 2022, so 1.70 (inferred).
- **Known trouble:** petticoats come through the skirt in places because of how the original is made, says calaverx11; knees come through when crouching; with 67952 in version 1.1 stockings and shoes became separate shapes and legs showed bare with the older 3BA files. Whether 1.4 cured that: unknown.
- **Extra files to leave out:** a plugin and a SPID file that hand maid dresses to people all over the land, and a merchant.
- **Dressed?** ModBooru tags the set "sexy" and "skimpy outfit", 2game marks it for adults. The set is mixed, and nothing was found on Elsa alone.
- **Rules:** Apachii's other store mod asks for written permission before its clothes are used elsewhere. For 67952 itself: unknown. We only link.
- **For the dress on file:** its shapes come from 43472 (docteure and Jeir, "Maid Outfits - SSE CBBE BodySlide (with Physics)") or **144137** (Nekomata17, 3BA and BHUNP, in BodySlide `3BA - Maid Outfit`). Both seen. If the Apachii set fails, this pair is the plain second outfit: `zzMaidOutfits.esp` with 144137.

**Only the PC can confirm:** that Elsa Cuirass is the dress he means; legs covered; which dress has the bib and tights; collar large enough for seal and script; skirts still or moving well; horns with nothing in slot 42.

## 3. The witch: Wild Witch 81085

| What | Plugin | Item | Id | Body | Header | Needs | Sure |
|---|---|---|---|---|---|---|---|
| robes, two kinds | `ksws03.esp` | unknown | unknown | CBBE, 3BA, UUNP, BHUNP, HIMBO, vanilla | light, seen; 1.70 or 1.71 unknown | CBPC only with body physics; XP32 skeleton | plugin inferred |
| cape, bracers, shoes, boots, hat | same | unknown | unknown | | | | pieces seen |

- "Wild Witch Outfit - CBBE 3BA UUNP BHUNP HIMBO Vanilla - HDT-SMP" by Kreiste, wSkeever and tatururutia, version 0.5.6 at last. Pieces: hat, cape, bracers, shoes, boots, robes in two variants, two pumpkin helmets, a staff. Seen: [81085](https://www.nexusmods.com/skyrimspecialedition/mods/81085).
- **Plugin:** its page says the BodySlide ending was changed from "KSWS03" to "Wild Witch". Several published load orders have `ksws03.esp` and `ksws03_quest.esp` ([one](https://loadorderlibrary.com/lists/list-1601/embed/plugins.txt)). The second is its optional quest ([84492](https://skyrimspecialedition.2game.info/detail.php?id=84492)): not needed.
- **BodySlide:** type `Wild Witch`, or take it from the outfit groups. For the vanilla choice take CBBE and build nothing.
- **Cloth:** cape, skirt, hat and sleeves can move with HDT-SMP, **optional**. Without FSMP take the version without it.
- **Names:** since a later version they begin with "Witch" instead of "Wicce" (seen, unclear whether that means the items or only BodySlide). So search the PC for all three: `wild witch`, `witch`, `wicce`, or better everything in `ksws03.esp`.
- **Colors:** no page names any. A PBR version exists ([147866](https://www.nexusmods.com/skyrimspecialedition/mods/147866)).
- **Rules:** shared openly (one mod quotes CC BY-SA 4.0), but not for mods with closed permissions (seen).
- **Dressed?** Unknown. The change log speaks of a cleavage and of calves, so the neck is open and the legs perhaps too (seen: words of the change log).

**Only the PC can confirm:** plugin, names, numbers, slots; which of the two robes is the more closed one; colors against honey and russet; the cape against long loose hair.

## 4. The smith: Deze Clothing Set 50446

| What | Plugin | Item | Id | Slot | Sure |
|---|---|---|---|---|---|
| apron | `ralfetas-deze-clothing.esp` | **Deze Blacksmith's Apron** | `000BCE` | 32 | seen |
| gloves | same | **Deze Blacksmith's Gloves** | `000BD0` | 33 | seen |
| boots | same | **Deze Crafter Boots** | `000BD2` | 37 | seen |
| (alchemist's apron, gloves) | same | Deze Alchemist Apron `000BD4`, Gloves `000BD8` | | 32, 33 | seen |

Names and numbers: [ModBooru 776](https://modbooru.com/mods/deze-clothing-set.776). **On file they stand as "Blacksmith's Apron", "Gloves" and "Crafter Boots". The numbers agree, the names don't.**

- "Deze Clothing Set CBBE 3BA" by ralfetas. Women only. ModBooru saw it in May 2021; the present version is 2.0 with more in it (merchant, mage robes), a main file, a body file and an update, and an installer that asks for a normal or a light plugin and with or without changes to the people of the land. Seen: [50446](https://www.nexusmods.com/skyrimspecialedition/mods/50446), [2game](https://skyrimspecialedition.2game.info/detail.php?id=50446).
- **Choose "without NPCs"**, otherwise it changes other people. If the light plugin is chosen the numbers may be others (inferred), and the plugin's name could change too.
- **Body:** CBBE 3BA with finished shapes; BodySlide names unknown. Extra edits: 81321 (UniString Edits), 174542. Cloth physics: none mentioned; one user added some to the apron himself.
- **Header:** the numbers allow a light plugin. 1.70 likely (inferred).
- **Dressed? This is the doubt.** The mod's own words are "in a lore friendly and sexy way". ModBooru tags it "sexy, skimpy", 2game sums it up as everyday clothes "with more exposure" and marks it for adults. No page says what is under or behind the blacksmith's apron.
- **Rules:** unknown.

**Only the PC can confirm:** whether back, sides and legs are covered. If `look.py fit` says `NOT CLOTHED ENOUGH`, she keeps the game's apron.

## 5. The vampire: The Queen's Gambit 200350

| What | Plugin | Item | Id | Body | Header | Needs | Sure |
|---|---|---|---|---|---|---|---|
| maroon leather dress | unknown | "Queen of the Seven II" (words of the page, item name may differ) | unknown | CBBE or 3BA, Standard or SMP | probably 1.71, unknown | Standard: only the body. SMP: FSMP and skeleton. PBR pictures: Community Shaders | dress seen, rest unknown |

- "The Queen's Gambit by JudeINC", version 1.03, change log up to 1.04. Dresses: Queen of the Seven, **Queen of the Seven II (maroon, dark burgundy leather)**, Queen Regent, Wayfarers Dress with gloves of its own. "Ensemble II" is a separate file with three others, not wanted: its "Queen of the Seven III" is a different dress. Seen: [200350](https://www.nexusmods.com/skyrimspecialedition/mods/200350).
- **How to find it:** the page gives it out by a quest, not by number: `setstage JudeSetGambitQueenOfTheSevenII 10`. No number was found anywhere.
- **BodySlide:** 1.04 added the group "Queen's Gambit 3BA SMP" and a group for each dress. After 1.03 both Queen of the Seven dresses have to be rebuilt. The name of the group for Standard: unknown.
- **Files:** one main file, Vanilla or PBR pictures, 2K or 4K, CBBE or 3BA, Standard or SMP. For us: **3BA Standard, Vanilla or PBR 2K**.
- **Known trouble, important for "Standard":** a user found the lower part of the dresses distorted in the version without physics (CBBE); the author said he would check the weighting. With SMP the dress collapsed behind a person who sat down, and the author named a fix. Somebody got Queen of the Seven in grey where others got black, reason unknown. Seen: [comments](https://www.nexusmods.com/skyrimspecialedition/mods/200350?tab=posts).
- [201966](https://www.nexusmods.com/skyrimspecialedition/mods/201966) by Xtudo has smaller pictures and a version without physics and BodySlide. It replaces the plugin: not needed.
- **Dressed?** The neckline shows skin: 1.02 and 1.03 worked on "neckline skin coverage" and chest clipping. How deep, whether it has sleeves, a slit or shoes: unknown.
- **Rules:** unknown.

**Only the PC can confirm:** plugin, number, name; whether the skirt holds while walking and sitting in Standard; neckline and neck seam under the silver chain; whether shoes have to be hers.

### On request: the black armor 143980

| What | Plugin | Item | Id | Needs | Sure |
|---|---|---|---|---|---|
| standalone, in pieces: collar, corset and pants, bracers, boots, belt, skirt; black, silver, red | unknown | unknown | unknown | 95284, CBBE 3BA, a heels mod; FSMP only for its SMP patch | pieces and needs seen |

- **143980** is "Kozakowy - Female Vampire Armor Replacer 3BA UBE SMP", version 1.3, by Toto, uploaded by Riholu, March 2025. **The original is 95284**, "Kozakowy's Female Vampire Armor Replacer" by kozakowy, 1.0-beta. Seen: [143980](https://www.nexusmods.com/skyrimspecialedition/mods/143980), [95284](https://www.nexusmods.com/skyrimspecialedition/mods/95284).
- **It is a replacer.** 95284 changes the game's own women's vampire armor in all three colors, on everybody. That is also what she wears as her own (`DLC1ArmorVampireArmorRed`). 143980 holds two plugins, replacer and **standalone**, both light. Use the standalone one and switch the replacer off. The page warns that the armor may still be replaced with the plugin gone, and points to a standalone original outside Nexus.
- **BodySlide:** `[TOTOxKozakowy] Vampire Armor 3BA/UBE - Black` (also Silver, Red), each as Complete, Main and Collar.
- **Cloth:** the skirt is still, weighted to the legs. The SMP patch is optional: leave it out.
- **Boots:** they sink into the floor without RaceMenu High Heels or a height fix, and MGO has neither. Give her other boots.
- **Rules:** kozakowy has to be asked for any change or reuse, besides the converter.
- **Dressed?** Corset, pants, sleeves with see-through parts (a fix for "sleeve transparency" in red and silver). No gloves. The rest unknown.

**Only the PC can confirm:** plugin and item names of the standalone; whether the red one from the game stays as it was; the chest over the corset; boots.

## 6. The water lady: Nocturnal II Robe 164917

| What | Plugin | Item | Id | Body | Header | Needs | Sure |
|---|---|---|---|---|---|---|---|
| dress with skirt and belt; hood with or without hair; collar; necklace; shoes. In gold, black, green | unknown | unknown | unknown | CBBE 3BA | light, seen; 1.71 likely | BodySlide, CBBE 3BA, FSMP | pieces and needs seen |

- "DDV Nocturnal II Robe CBBE 3BA FSMP" by DarkDukla and Vayura, version 2.6 of 18 April 2026; a translation names 2.9. Can be crafted. Seen: [164917](https://www.nexusmods.com/skyrimspecialedition/mods/164917).
- **Barefoot works:** the shoes are a piece of their own. Whether the dress brings feet: unknown.
- **Hood:** a piece of its own. Hood and necklace also come **without HDT**. The hood "with hair" brings its own hair: take the one without, or her wet strands are doubled (inferred). Its slot is unknown, and with it whether it hides her hair and head piece.
- **Cloth:** the skirt moves with FSMP, and no still version of it is named. Without FSMP: the fallback.
- **No blue one.** Green is the nearest to her color.
- **Rules (seen):** ask before changing files or making other versions, also when done by AI; nothing from it in anything sold; no upload elsewhere. So `tools/dye.py` must never touch it. Linking and reading it is no change.
- **Dressed?** Unknown. No page describes how closed the front or the skirt is, and that is typical for a robe after the game's Nocturnal. Check first.
- BodySlide names for the 3BA version: unknown (its UBE sister uses `[UBE] [TOTOxDDV]`, [167933](https://www.nexusmods.com/skyrimspecialedition/mods/167933)). That page says the skirt may clip.

**FSMP 57339.** Read in its [wiki](https://github.com/DaymareOn/hdtSMP64/wiki) on GitHub:
- One mod for SE, AE **and VR**; the installer finds the game version by itself. There is no separate VR download any more.
- Stable is **4.1.1**. 3.5.0 is the last with the old menu in SkyUI. **4.2.0 (beta) needs VR Address Library 0.207.0; MGO has 0.194.0**, and then FSMP does not load. Take the stable file. MGO 4 runs 4.0.1, so that line is tried in VR.
- Needs the XP32 skeleton (there) and VR Address Library (there; which version 4.1.1 asks for is not written). Its settings can limit how many people get physics and at what distance: good for a full house.

**Fallback: a blue robe from Mage Clothing Expansion** (in MGO already)

| Plugin | Items | Ids | Slot | Sure |
|---|---|---|---|---|
| `Mage Clothing Expansion.esp` | Mage Robes | `000D66` to `000D69`, `000004` | 32 | seen |
| same | Mage Robes Variant (the darker ones) | `000D6E` to `000D71` | 32 | seen |
| same | Mage Hood | `000002` | 31, 42 | seen |

- From [ModBooru 1999](https://modbooru.com/mods/mage-clothing-expansion.1999), September 2024. MGO has the later 2.0.1 with four outfits more, so there are other numbers too.
- **No name says a color, and many share one name.** `wardrobe.py find blue` will find nothing. The choice has to be made by the pictures (`look.py colours`, `look.py pieces`) and written down with number **and** name.
- Numbers below `000800`: if it is a light plugin, its header is 1.71 (inferred). ESL Support is there.
- "Expanded" (128950) is a plugin of its own, `Mage Clothing Expansion Expanded.esp`, with other numbers.
- Whether one of them is blue at all: unknown. Lore-friendly mage robes with a modesty shape added later (seen: [128173](https://www.nexusmods.com/skyrimspecialedition/mods/128173)), so covered most likely.

**Only the PC can confirm:** everything about names and numbers of 164917; front, skirt and legs covered; fins through the hood; frame time; which mage robe is blue.

## 7. The lady of the castle: Silverleaf Dress 187554

| What | Plugin | Item | Id | Body | Header | Needs | Sure |
|---|---|---|---|---|---|---|---|
| dress, boots, mantle, necklace; as light armor and as clothing | unknown | unknown | unknown | CBBE 3BA | light, seen; 1.71 likely | CBBE 3BA, CBPC, FSMP; SPID only for its two hand-out files | pieces and needs seen |

- "Silverleaf Dress (3BA SMP)" by SmolSaltLemon, August 2026, version 1.02, a change log entry also names 1.1. Seen: [187554](https://www.nexusmods.com/skyrimspecialedition/mods/187554).
- **191129** is "Silverleaf Dress - BHUNP - 3BA Non SMP Patch" by Nekomata17. **Its main file is for another body (BHUNP). The 3BA patch is under the optional files**, in two kinds: body physics without SMP, and neither. It needs the original. Seen: [191129](https://www.nexusmods.com/skyrimspecialedition/mods/191129).
- **SPID files:** the mod gives the dress to Maven and Valerica, always. Leave them out.
- **BodySlide:** parts of the outfit can be switched off with "zap" sliders. Leave every zap that removes cloth alone. Names of the group: unknown. After 1.01: neck clipping at full weight cured.
- Optional: a patch for Female Hands Redone (not in MGO's list by that name: leave out).
- **Rules:** assets from several authors, permission needed for any reuse (seen). We only link.
- **Dressed?** Unknown: neck, sleeves, slits and length are nowhere described.
- Colors: silver, by its name and by a red recolor of it (188406). Not described further.

**Only the PC can confirm:** names, numbers, slots; clothing version rather than armor; coverage; whether the skirt is still and whole with the patch; frost on hem and hands; ice against mantle and necklace.

## 8. The sentinel: Imperial Centurion Battle Dress - Evolution 44981

| What | Plugin | Item | Id | Slot | Sure |
|---|---|---|---|---|---|
| armor | `Imperial Centurion Battle Dress Evolution.esp` | Imperial Centurion Armor | `000D65` | 32 | seen |
| bracers | same | Imperial Centurion Bracelet | `0012CB` | 34 (forearms) | seen |
| her own boots | same | Imperial Centurion Boots | `001D94` | 38 (calves) | seen |
| **damaged:** armor, bracers, boots | same | Imperial Centurion Damaged Armor / Damaged Bracelet / Damaged Boots | `000D64` / `0012C8` / `001D95` | 32 / 34 / 38 | seen |
| ebony version | same | Imperial Centurion Ebony Armor / Bracelet / Boots | `00436E` / `00436D` / `00436B` | 32 / 34 / 38 | seen |
| leave out: winged headpiece | same | Wing of Warrior Circlet `00182F`, damaged `001831`, Wing of Darkness `00436C` | | 42 | seen |
| leave out: shield, three kinds | same | The Imperial Barrier `00333E`, `00500F`, `005010` | | 39 | seen |
| leave out: swords | same | The Eternal Judgement `002304`, The False Judgement `002302` | | weapon | seen |

From [ModBooru 526](https://modbooru.com/mods/imperial-centurion-battle-dress-evolution.526).

- **Everything he wants left out is a piece of its own.** So that is easy, and so is the damaged version.
- 44981 is "IMPERIAL CENTURION BATTLE DRESS - EVOLUTION BHUNP SSE" by egilvar (Skyforge), for another body. **52527** is "... EVOLUTION 3BA Bodyslide". Its page has one sentence; author, needs and BodySlide names: unknown. It surely needs 44981 for plugin and pictures (inferred). Seen: [44981](https://www.nexusmods.com/skyrimspecialedition/mods/44981), [52527](https://www.nexusmods.com/skyrimspecialedition/mods/52527).
- **Numbers above `000FFF`:** a full plugin; 2021, so 1.70 (inferred).
- **Dressed? This is the greatest doubt of all.** The author's page of the original calls it "Lore Friendly **Skimpy** Armor" ([LE 102546](https://www.nexusmods.com/skyrim/mods/102546)). A Japanese showcase of the Evolution version rates its exposure as "high" ([kagura-den](https://www.kagura-den.com/skyrimmodshowcase/item/imperialcenturionbattledress-evolution)). Which places are open is not said. Dyeing her whole body as stone doesn't make it clothing.
- **It brings more than clothes:** a middle-sized quest in which the armor is found damaged and repaired, many lines for Imperial soldiers when they see it worn ([141032](https://www.nexusmods.com/skyrimspecialedition/mods/141032)), and a load screen that keeps coming up. A small mod exists only to stop that ([156050](https://www.nexusmods.com/skyrimspecialedition/mods/156050), light, loads after it). All this enters his whole game, for one dress.
- **Boots:** they cover slot 38 only, so feet (37) may be left to something else, and the carved Nordic boots could be worn with or without them (inferred). Heavy, flat or with heels: no page says.
- **Bracers:** slot 34, not hands (33). Hands stay bare unless she keeps gloves.
- **Cloth:** no word of physics in the item list or the 3BA page. "Nothing swings" fits, unconfirmed.
- **Rules:** egilvar gives permission case by case; the small mod's page forbids changes without asking. For 44981 itself: unknown. We only link.

**Only the PC can confirm:** whether armor, damaged armor and boots cover her (measure both: the damaged one will hardly cover more); the wrists; whether the quest starts by itself. If either fails: carved Nordic armor, as he said.

## 9. The household

| Number | What it really is | By | Sure |
|---|---|---|---|
| **37589** | **The Alchemist's Vestments, the original.** Version 1.4. The player is right | Quillweave | seen: [37589](https://www.nexusmods.com/skyrimspecialedition/mods/37589) |
| **61882** | **Requiem - Outfitted (Anniversary Edition)**, a big collection for the Requiem overhaul with the vestments among other things. Never install it for us | QuillweaveMods named on the page | seen: [61882](https://www.nexusmods.com/skyrimspecialedition/mods/61882?tab=description) |
| **39198** | The Alchemist's Vestments - SSE CBBE BodySlide (with Physics) | docteure, Jeir | seen: [39198](https://www.nexusmods.com/skyrimspecialedition/mods/39198) |
| 150009 | ... with SMP - 3BA - BHUNP - HIMBO - SOMBody, the real 3BA version | Nekomata17 | seen: [150009](https://www.nexusmods.com/skyrimspecialedition/mods/150009) |
| **97185** | **Vampire Clothing Expansion.** Version 1.4 | hornophobic | seen: [97185](https://www.nexusmods.com/skyrimspecialedition/mods/97185) |
| **98772** | **Hornophobic-Vampire Clothing and Armor Expansion-3BA Conversion.** The player is right. It covers 97185 and 98671 together | heimao1075372628 (inferred from 97185's list) | seen: [98772](https://www.nexusmods.com/skyrimspecialedition/mods/98772) |
| 98671 | Vampire **Armor** Expansion, a sister mod. Not needed | hornophobic | seen |

**The Alchemist's Vestments**
- Robe in a clothing and a light armor version, gloves, boots, hood, cloak (from Cloaks of Skyrim). Women and men. It is made from the game's guild armor, apprentice robes, barkeeper and blacksmith sleeves. Plugin, item names, numbers: unknown.
- Whether 39198 needs 37589 is not written in what I saw. It brings .esp, shapes and pictures of its own according to its install notes. Install both, 39198 after 37589, as planned.
- For a 3BA body 150009 fits better than 39198, but it asks for **3BA 2.48, MGO has 2.47**, and its cape needs FSMP. So 39198 first; "(with Physics)" there probably means the body (inferred).
- Without gloves the forearms had a gap; a later version has a plugin that closes it (seen). Tove wears no gloves: check her wrists.
- Small clipping of sleeves into the cloak: leave the cloak out. 2020, so 1.70 (inferred). Probably a full plugin: somebody asked whether it may be made light.
- Rules: nothing from the BodySlide version without permission (seen).

**Vampire Clothing Expansion**
- 8 new shapes, half of them women's, made from the game's own clothes. Light plugin (seen). Not craftable; its page says to use `help "Vampire Clothing"`, so the names begin so (inferred). Plugin: `Vampire Clothing Expansion.esp` inferred, another page writes "Vampire Clothing Extension.esp" ([117687](https://www.nexusmods.com/skyrimspecialedition/mods/117687)). 2023, so 1.70 (inferred).
- Finished shapes for HIMBO and CBBE Curvy, no cloth physics mentioned. 98772 has 3BA for most of it.
- **Avoid "Mini Dress" and the two "Red Hood" outfits.** The conversion made the Mini Dress' shorts a separate shape and added shorts to the Red Hood ones to close a hole ([Schaken-Mods](https://schaken-mods.com/forums/topic/134916-hornophobic-vampire-clothing-and-armor-expansion-3ba-conversion/)). So legs are bare there. Take a long one.
- Leave out the SPID file and the plugin for leveled lists. "Do not reupload to Bethesda.net" (seen).

**Only the PC can confirm:** names and numbers of both; which of the vampire women's clothes is long and plain; wrists without gloves.

## To correct in our files

| Where | Now | Should be |
|---|---|---|
| wardrobe, Eira | "Gown Black", "Lace Collar Gold" | "Kozakowy 1660 Gown Black", "Kozakowy 1660 Lace Collar Gold" |
| wardrobe, Gudrun | "Blacksmith's Apron", "Gloves", "Crafter Boots" | "Deze Blacksmith's Apron", "Deze Blacksmith's Gloves", "Deze Crafter Boots" |
| wardrobe, Maud | plugin unknown | `ksws03.esp`, still to be confirmed |
| wardrobe, Linn | item to be found by the word "blue" | names say no color: choose by picture, write number and name |
| wardrobe `_mods`, Aslaug, Tove, PC-FINISH step 5 | 61882 | 37589 |
| wardrobe `_mods`, PC-FINISH step 5 | 136007 Common Clothing Expansion | 134088 (in MGO); 136007 is something else |
| PC-FINISH, where cloth physics comes in | FSMP is asked for, not said to be missing | not in MGO 3.8.8.1. Stable 4.1.1, not the beta |

All other sources were search summaries of the pages linked above. No reddit page and no loverslab page was used.
