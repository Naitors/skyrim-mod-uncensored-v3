"""The records of the rest of the house. Called from spec.py at four points with its namespace, so there is one list of
records, one append-only guard and one check that every script property points at the right kind of thing."""
import json, math, os, re, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/checks')   # for safety.py: every rule and every limit that protects people, his saves and his PC
import house_layout as HL, house_texts as HT, annex
from safety import may_be_built_in
D = HL.DATA; WHO = HL.WHO; PEOPLE = D['people']
HOMEQ, FOLKQ, HNIGHTQ, SORTQ, WALLQ, TOUCHQ, PLACESQ, CASTLEQ = 'TM_HomeQuest', 'TM_FolkQuest', 'TM_HouseNightQuest', 'TM_SortQuest', 'TM_WallQuest', 'TM_TouchQuest', 'TM_PlacesQuest', 'TM_CastleQuest'
MASTERS = ('Skyrim.esm', 'Dawnguard.esm', 'Dragonborn.esm')
SW_REF = lambda n: HL.SW[n]['ref']


def things(g):
    "Globals, keys, clothes, tools and small magic. Before the messages."
    rec, V, look, bounds, model, SKY, mgef, spell, value, vmad, script, S = (g[k] for k in 'rec V look bounds model SKY mgef spell value vmad script S'.split())
    for n in ('KeyG', 'HomeG', 'SkyG', 'NineG', 'VersionG', 'SitG', 'StayG', 'DrillG'): rec('GlobalShort', 'TM_' + n, {'Data': 2 if n == 'VersionG' else 0})
    rec('Location', 'TM_Nowhere', {'Name': 'nowhere yet'}); rec('Location', 'TM_Nameless', {'Name': 'somewhere with no name'})
    up = {'PickUpSound': V('SoundDescriptor', 'ITMKeyUpSD'), 'PutDownSound': V('SoundDescriptor', 'ITMKeyDownSD')}
    rec('Key', 'TM_DoorKey', {**look('housekey'), 'Name': 'One of Six Keys', 'Keywords': SKY('Keyword', 'VendorItemKey'), 'Value': 0, 'Weight': 0, **up})
    cl = {'PickUpSound': V('SoundDescriptor', 'ITMGenericClothingUpSD'), 'PutDownSound': V('SoundDescriptor', 'ITMGenericClothingDownSD')}
    rec('MiscItem', 'TM_Ribbon', {**look('ribbon'), 'Name': 'Gold-Thread Ribbon', 'Value': 0, 'Weight': 0, **cl})
    # two commissions, on the game's own models
    gm = {'Model': model('parcel')}; armor = lambda id, name, slot, kw, aa, rating, value_, weight, typ, **k: rec('Armor', id, {'ObjectBounds': bounds('parcel'), 'Name': name, 'WorldModel': {'Male': gm, 'Female': gm}, 'BodyTemplate': {'FirstPersonFlags': slot, 'ArmorType': typ}, 'Race': V('Race', 'DefaultRace'), 'Keywords': SKY('Keyword', *kw), 'Description': '', 'Armature': [V('ArmorAddon', aa)], 'Value': value_, 'Weight': weight, 'ArmorRating': rating, **cl, **k})
    rec('ObjectEffect', 'TM_CoatEnch', {'Name': 'Pockets', 'EnchantmentCost': 0, 'Flags': 'NoAutoCalc', 'CastType': 'ConstantEffect', 'TargetType': 'Self', 'EnchantType': 'Enchantment', 'EnchantmentAmount': 0, 'Effects': [{'BaseEffect': V('MagicEffect', 'EnchFortifyCarryConstantSelf'), 'Data': {'Magnitude': 35}}]})
    armor('TM_WardensCoat', "The Warden's Coat", 'Body', ('ClothingBody', 'ArmorClothing', 'VendorItemClothing', 'MagicDisallowEnchanting'), 'FarmerTorso03AA', 0, 180, 3, 'Clothing', ObjectEffect='TM_CoatEnch')
    for id, name, slot, kw, aa, r, v, w in (('TM_LeathersBody', 'Goldseam Leathers', 'Body', 'ArmorCuirass', 'FullLeatherCuirassAA', 31, 320, 6), ('TM_LeathersFeet', 'Goldseam Boots', 'Feet', 'ArmorBoots', 'FullLeatherBootsAA', 10, 90, 2), ('TM_LeathersHands', 'Goldseam Gloves', 'Hands', 'ArmorGauntlets', 'FullLeatherGlovesAA', 10, 90, 2)):
        armor(id, name, slot, (kw, 'ArmorLight', 'ArmorMaterialLeather', 'VendorItemArmor'), aa, r, v, w, 'LightArmor')
    # two things given, never sold
    wp = {'EquipmentType': V('EquipType', 'EitherHand'), 'PickUpSound': V('SoundDescriptor', 'ITMGenericWeaponUpSD'), 'PutDownSound': V('SoundDescriptor', 'ITMGenericWeaponDownSD'), 'Description': '', 'DetectionSoundLevel': 'Normal'}
    for id, prop, name, kw, anim, skill, bash, mat, imp, dmg, w, speed, stag, eq, un, sw_ in (
            ('TM_AzkaKnife', 'paringknife', "Azka's Paring Knife", ('WeapTypeDagger', 'WeapMaterialSteel', 'VendorItemWeapon'), 'OneHandDagger', 'OneHanded', 'WPNBlockBlade1HandImpactSet', 'MaterialBlockBlade1Hand', 'WPNzBlade1HandImpactSet', 8, 2, 1.3, 0., 'WPNBlade1HandSmallDrawSD', 'WPNBlade1HandSmallSheatheSD', 'WPNSwingBladeMediumSD'),
            ('TM_GudrunHammer', 'gudhammer', "Gudrun's Hammer", ('WeapTypeMace', 'WeapMaterialSteel', 'VendorItemWeapon'), 'OneHandMace', 'OneHanded', 'WPNBlockBlunt1HandImpactSet', 'MaterialBlockBlunt', 'WPNzBluntImpactSet', 13, 13, .8, 1., 'WPNBlade1HandDrawSD', 'WPNBlade1HandSheatheSD', 'WPNSwingBlunt1Hand')):
        rec('Static', id.replace('TM_', 'TM_S_') + '_hand', {**look(prop), 'MaxAngle': 90})
        rec('Weapon', id, {**look(prop), 'Name': name, 'Keywords': SKY('Keyword', *kw), **wp, 'BlockBashImpact': V('ImpactDataSet', bash), 'AlternateBlockMaterial': V('MaterialType', mat), 'ImpactDataSet': V('ImpactDataSet', imp), 'FirstPersonModel': id.replace('TM_', 'TM_S_') + '_hand', 'AttackFailSound': V('SoundDescriptor', sw_), 'EquipSound': V('SoundDescriptor', eq), 'UnequipSound': V('SoundDescriptor', un), 'BasicStats': {'Value': 40, 'Weight': w, 'Damage': dmg},
            'Data': {'AnimationType': anim, 'Speed': speed, 'Reach': .7 if 'Dagger' in anim else 1, 'BaseVATStoHitChance': 5, 'AttackAnimation': 'Default', 'NumProjectiles': 1, 'EmbeddedWeaponAV': 0, 'OnHit': 'NoFormulaBehavior', 'AnimationAttackMult': 1, 'Skill': skill, 'Resist': 'None', 'Stagger': stag}, 'Critical': {'Damage': dmg // 2, 'PercentMult': 1, 'Flags': 'OnDeath'}})
    # small magic
    mgef('TM_FxButton', 'A Button, Properly Sewn', value('CarryWeight'), 'Recover, NoDuration, NoArea', desc='She sewed your cuff to you, more or less. You carry <mag> more.'); spell('TM_ButtonGift', 'A Button, Properly Sewn', 'Ability', [('TM_FxButton', 10, 0, 0, [])])
    mgef('TM_FxHone', 'A Smith Has Had a Look at It', value('AttackDamageMult'), 'Recover, NoArea', 'FireAndForget', desc="Your edge is what it ought to have been. For a day."); spell('TM_HoneGift', 'A Smith Has Had a Look at It', 'Spell', [('TM_FxHone', .05, 0, 4320, [])], 'FireAndForget')
    # what they wear that the game doesn't have: one ability for each layer, each safe without the next
    quiet = g['QUIET'] + ', FXPersist'
    def worn(id, props): rec_ = [(_fx(p), 1, 0, 0, []) for p in props]; return spell(id, 'Dressed', 'Ability', rec_)
    def _fx(p): rec('ArtObject', f'TM_Art_{p}', {**look('worn_' + p), 'Type': 'MagicHitEffect'}); return mgef(f'TM_FxWorn_{p}', 'Dressed', value('Health'), quiet, HitEffectArt=f'TM_Art_{p}')
    for n, p in PEOPLE.items():
        p['head'] and worn(f'TM_Worn{n}1', p['head']); p['more'] and worn(f'TM_Worn{n}2', p['more'])
        if 'crown' in p: worn(f'TM_Worn{n}Lit', [p['crown']])
        glow = lambda id, name, sh: spell(id, 'Dressed', 'Ability', [(mgef(name, 'Dressed', value('Health'), quiet, HitShader=sh), 1, 0, 0, [])])
        for j, q in enumerate(p.get('thaw', ())): worn(f'TM_Worn{n}Thaw{j}', [q]); wash(rec, f'TM_FrostShader{j + 1}', D['washes'][f'TM_FrostShader{j + 1}']); glow(f'TM_Worn{n}Skin{j}', f'TM_FxThaw{n}{j}', f'TM_FrostShader{j + 1}')
        if 'thaw' in p: worn(f'TM_Worn{n}Thaw3', [p['thaw'][-1] + '_still'])
        if 'earned' in p: worn(f'TM_Worn{n}Earned', [p['earned']])
        if 'glows' in p: worn(f'TM_Worn{n}Glow', [p['glows']])
        if 'with_own' in p: worn(f'TM_Worn{n}Own', [p['with_own']])
        for j, q in enumerate(p.get('daily', ())): worn(f'TM_Worn{n}Day{j}', [q])
        if 'glow' in p: p['glow'].startswith('TM_') and wash(rec, p['glow'], D['blue'] if p['glow'] == 'TM_BlueShader' else D['washes'][p['glow']]); spell(f'TM_Worn{n}3', 'Dressed', 'Ability', [(mgef(f'TM_FxGlow{n}', 'Dressed', value('Health'), quiet, HitShader=p['glow'] if p['glow'].startswith('TM_') else V('EffectShader', p['glow'])), 1, 0, 0, [])])


CHORES = lambda i: ['TM_CookSpot0', 'TM_CookSpot1', f'TM_BathSit{i % 3}'] if i < 6 else []  # who cooks and who bathes, and when: TM_Folk.Chore
def people(g):
    "The six, three faces each, and the new callers. After version 1's own."
    rec, V, npc, travel, sit, cond, ev, CALMLY, STAY, W, SKY, OUTFIT, outfit, RAID, KIND_AI, G, R_ = (g[k] for k in 'rec V npc travel sit cond ev CALMLY STAY W SKY OUTFIT outfit RAID KIND_AI G R_'.split())
    B = lambda v: {'$': 'PackageDataBool', 'Data': bool(v)}
    def sleep(id, ref, var):
        d = {'0': {'$': 'PackageDataLocation', 'Location': {'Target': {'$': 'LocationTarget', 'Link': ref}, 'Radius': 200}}, '1': {'$': 'PackageDataTarget', 'Type': 'Target', 'Target': {'$': 'PackageTargetSpecificReference', 'Reference': ref}}, '15': B(0), '13': B(0), '11': B(0), '2': {'$': 'PackageDataObjectList', 'Data': 0}, '8': B(0), '17': B(0), '18': B(1), '19': B(1), '20': B(1), '21': B(1), '25': B(1), '22': B(1), '26': {'$': 'PackageDataFloat', 'Data': 300}, '6': B(0), '24': {'$': 'PackageDataFloat', 'Data': 50}}
        return rec('Package', id, {'Flags': 'PreferredSpeed, IgnoreCombat', 'Type': 'Package', 'PreferredSpeed': 'Walk', 'InterruptFlags': 64, 'ScheduleMonth': -1, 'ScheduleDayOfWeek': 'Any', 'ScheduleDate': 0, 'ScheduleHour': -1, 'ScheduleMinute': -1, 'PackageTemplate': V('Package', 'Sleep'), 'DataInputVersion': 6, 'Data': d, 'XnamMarker': '1B', 'OnBegin': ev(), 'OnEnd': ev(), 'OnChange': ev(), 'Conditions': [cond('GetActorValue', var, ActorValue='Variable01')]})
    go = lambda n, k, ref, code: travel(f'TM_Pk{n}_{k}', ref, code, flags=CALMLY, chat=False, radius=8); bed = {0: 'TM_EiraBed', 2: 'TM_MaudBed', 3: 'TM_GudrunPallet'}; seat7 = {0: 'TM_EiraChair', 1: 'TM_AzhChair', 4: 'TM_QuinChair', 5: 'TM_LinnLedge'}
    for k_, v_ in HL.DATA['levels'].items(): g['TUNE']['levels'].setdefault(k_, v_)
    for i, (n, p) in enumerate(PEOPLE.items()):
        pk = [go(n, 'Work', f'TM_R{i}_work', 1), go(n, 'Stand', f'TM_R{i}_stand', 2), sleep(f'TM_Pk{n}_Rest', bed[i], 3) if i in bed else go(n, 'Rest', f'TM_R{i}_rest', 3), go(n, 'Visit', f'TM_R{i}_visit', 4), go(n, 'Visit2', f'TM_R{i}_visit', 14), (sit(f'TM_Pk{n}_Seat', f'TM_Seat{i}', 5) if i < 6 else go(n, 'Seat', f'TM_Seat{i}', 5)), go(n, 'Lead', f'TM_Lead{i}', 6)]
        if i in seat7: pk.append(sit(f'TM_Pk{n}_Sit', seat7[i], 7))
        if i == 1: pk.append(sit(f'TM_Pk{n}_Watch', 'TM_AzhChair', 8))
        pk.append(sit(f'TM_Pk{n}_Corner', f'TM_Corner{i}', 9) if i != 7 else go(n, 'Corner', f'TM_Corner{i}', 9))  # she stands
        if i < 6: pk.append(sit(f'TM_Pk{n}_Bath', f'TM_BathSit{i % 3}', 10))
        pk.append('TM_PkStayQuiet'); rec('FormList', f'TM_Made{n}', {'Items': []}); OUTFIT[n] = outfit(n, *SKY('Armor', *p['wear']))  # item by item, never a vanilla list: whatever isn't known to be hers is taken off her
        for f, face in enumerate(p['faces'] + [q if q != 'true' else p['faces'][0] for q in p['faces']]):  # the last three are spare: tools/faces.py gives them faces of their own on his PC. Until then they look like the first three, and nobody uses them
            sp = [f'TM_Worn{n}1'] * bool(p['head']) + [V('Spell', s) for s in p.get('always', [])]; k = dict(pk=pk, outfit=n, flags='Unique, Essential, IsGhost, Invulnerable, Female', cls='Citizen', ai=KIND_AI)
            if face != 'true': npc(f'TM_Npc{n}{f}', p['name'], face, 'Resident', spells=sp, **k); continue
            t = D['true_face']; npc(f'TM_Npc{n}{f}', p['name'], p['faces'][0], 'Resident', **k); r = next(x for x in g['REC'] if x['id'] == f'TM_Npc{n}{f}')['f']  # her own face: horns and all, so none of ours
            del r['Template']; r['Configuration']['TemplateFlags'] = '0'; r.update(Race=V('Race', t['race']), Voice=V('VoiceType', t['voice']), HeadParts=[V('HeadPart', h) for h in t['parts']], HairColor=V('ColorRecord', t['hair']))
    rec('FormList', 'TM_MadeReach', {'Items': []})   # filled on his PC as well: the clothes one of her faces can wear only there
    lead = {**R_, 'cls': 'Citizen', 'ai': KIND_AI}
    npc('TM_Antiquary', 'The Antiquarian', 'EncBandit02Boss1HImperialM', 'Vesna', [W('SteelSword'), W('IronDagger')], outfit='tax', **{**R_, 'flags': 'Unique', 'style': 'csHumanMeleeLvl3'})
    npc('TM_Bailiff', 'Bailiff of the Pale', 'EncBandit04Boss2HNordM', 'Bailiff', [W('SteelSword')], outfit='merc', **{**R_, 'flags': 'Unique', 'style': 'csHumanMeleeLvl4'})
    OUTFIT['vigil'] = V('Outfit', 'VigilantOfStendarrOutfitNoHood')
    npc('TM_Ravenna', 'Sister Ravenna', 'EncVigilantOfStendarr04NordF', 'Aldous', outfit='vigil', **{**lead, 'flags': 'Unique, Female'})
    for i, (fc, w) in enumerate((('EncVigilantOfStendarr03NordM01', 'SteelMace'), ('EncVigilantOfStendarr04RedguardF', 'IronMace'), ('EncVigilantOfStendarr03NordM04', 'SteelMace'), ('EncVigilantOfStendarr05NordF', 'IronMace'), ('EncVigilantOfStendarr04NordM02', 'SteelMace'))): npc(f'TM_Vigil{i + 1}', 'Vigilant of Stendarr', fc, 'Vigil', [W(w)], outfit='vigil', **{**R_, 'style': 'csHumanMeleeLvl2', 'flags': 'Female' if fc.endswith('F') else ''})
    npc('TM_CardGuest', "Olfrid's Errand", 'EncBandit02Boss1HNordM', 'Guest', outfit='lost', **G); npc('TM_SampleGuest', "Brightwick's Man", 'EncWarlockIce03ImperialM', 'Guest', outfit='tax', **G); npc('TM_PamphletGuest', 'Pamphleteer', 'EncWarlockNecro02ImperialM', 'Guest', outfit='bard', **G)


NEWS = ['', "The wind has stopped. Somebody has shut the roof.", "The great hall has its colors back.", "There are stars under the roof tonight."]
NEWSBELOW = ['', "Somebody has swept. There are boards down, and the lids are back on.", "It has been put right down here. The old ones have their fires again.", "Down here, something has woken up. It seems to be pleased."]
C = HL.C; WIN = [(C.HX0 + 12, y) for y in C.MID] + [(C.HX0 - 12, C.MID[2])] + [(C.HCX + x, C.HY1 - 12) for x in (-390, 0, 390)]
CHATLINES, TABLELINES, OWNLINES, LEADLINES, LINE = [], [], {}, [], [None]  # LINE: line() below, for those in files of their own
def voices(g):
    "Seven mouths. Subtitles carry them; the sound under each line is silence of the right length, unless voices were made on his PC (TM_Voice, tools/voice.py)."
    rec, look, VOICED = g['rec'], g['look'], g['VOICED']; n = 0; count = {}
    def line(who, text):
        v = (WHO + ('Ravenna',))[who]; k = count.get(who, 0); count[who] = k + 1; tid = 'TMSay' + (v + 'XXXXXXX')[:7] + f'{k:03d}'; assert len(tid) == 15
        rec('DialogTopic', tid, {'Quest': g['VOICE'], 'Priority': 50, 'Category': 'Topic', 'Subtype': 'Custom'})
        rec('DialogResponses', f'~{tid}', {'Flags': {'ResetHours': 0}, 'FavorLevel': 'None', 'Responses': [{'Emotion': 'Neutral', 'EmotionValue': 50, 'ResponseNumber': 1, 'Text': text, 'ScriptNotes': '', 'Edits': '', 'Flags': 0}]}, topic=tid)
        VOICED.append((f'~{tid}', f'TM_Vox{v}', tid, HT.secs(text))); return tid
    LINE[0] = line
    for i, v in enumerate(WHO + ('Ravenna',)):
        rec('VoiceType', f'TM_Vox{v}', {'Flags': 'Female'}); rec('TalkingActivator', f'TM_Voice{v}', {**look('mouth'), 'Name': PEOPLE[v]['name'] if v in PEOPLE else 'Sister Ravenna', 'Voice': f'TM_Vox{v}', 'PNAM': 0, 'FNAM': 0})
        OWNLINES[i] = [line(i, t) for t in HT.VOICES[i]]
    CHATLINES.extend(line(w, t) for w, t in HT.CHAT); TABLELINES.extend(line(w, t) for w, t in HT.TABLE)


def wash(rec, id, b):
    "Our own shader record: a colour that lies over somebody. EnchBlueFXShader is made for swords: it crawls and pulses. This one lies still."
    c = lambda v: list(v[:3]); f, e = b['fill'][3], b['edge'][3]; k = {}
    for i in (1, 2, 3): k |= {f'FillColorKey{i}': c(b['fill']), f'FillColorKey{i}Scale': 1.}  # the same three times: nothing to fade between
    rec('EffectShader', id, {'FillTexture': f'Tallowmound\\tm_{b.get("cloth", "tint")}.dds', 'MembraneSourceBlendMode': 'SourceAlpha', 'MembraneDestBlendMode': 'SourceInvertedAlpha', 'MembraneBlendOperation': 'Add', 'MembraneZTest': 'EqualTo', **k, 'ColorScale': 1.,
        'FillAlphaFadeInTime': 1.5, 'FillFadeOutTime': 1.5, 'FillPersistentAlphaRatio': f, 'FillFullAlphaRatio': f, 'FillTextureScaleU': b.get('over', 1.), 'FillTextureScaleV': b.get('over', 1.), 'EdgeEffectColor': c(b['edge']), 'EdgeEffectFallOff': b['falloff'], 'EdgeEffectAlphaFadeInTime': 1.5, 'EdgeEffectAlphaFadeOutTime': 1.5,
        'EdgeEffectPersistentAlphaRatio': e, 'EdgeEffectFullAlphaRatio': e, 'ParticleSourceBlendMode': 'SourceAlpha', 'ParticleDestBlendMode': 'SourceInvertedAlpha', 'ParticleBlendOperation': 'Add', 'ParticleZTest': 'Normal', 'TextureCountU': 1, 'TextureCountV': 1, 'Flags': 'NoParticleShader'})


def wardrobe(fk):
    "data/wardrobe.json, laid out for TM_Wardrobe. Outfits with an unknown number wait until somebody has looked, and everything out of another mod waits until it has been measured on his PC."
    o = dict(Whose=[], Starts=[0], Fits=[], Wish=[], From=[], Plugins=[], Numbers=[], Labels=[], Reached=[])
    for i, n in [*enumerate(WHO), *enumerate((k for k in HL.DATA['staff'] if k != '_'), len(WHO))]:  # those who work here come after those who live here
        fits = HL.WARDROBE.get(n, []); assert len(fits) <= 2, f'{n}: three choices at most, and one of them is her own'
        for w in fits:
            P = [dict(p, id=f"{fk['Armor'][p['item']][1]:06X}") if p['plugin'] in MASTERS else p for p in w['pieces']]
            if not may_be_built_in(P, w): continue  # nobody wears what hasn't been seen to cover her
            assert 0 < len(P) <= 8 and w['faces'], w['name']; assert all(re.fullmatch('[0-9A-F]{6}', p['id']) for p in P), P
            assert all(fk['Armor'][p['item']][0] == p['plugin'] for p in P if p['plugin'] in MASTERS), P
            o['Whose'].append(i); o['Fits'].append(sum(1 << f for f in w['faces']) | sum(8 << f for f in w.get('made', ()))); o['Wish'].append(int(w['wish'])); o['From'].append(w.get('from', 0))
            for p in P: o['Reached'].append(sum(1 << f for f in p.get('lent', w.get('reached', ())) if f in w['faces'])); o['Plugins'].append(p['plugin']); o['Numbers'].append(int(p['id'], 16)); o['Labels'].append('' if p['plugin'] in MASTERS else p['item'])  # by its name too, always: an update of that mod may give the number to something else
            o['Starts'].append(len(o['Plugins']))
    return o


def quests(g):
    "Seven new quests. Nothing is added to an old one."
    rec, V, S, script, alias, quest, SKY, PLAYER, MAIN, NIGHT, CAST, T, CAND, ITEMS = (g[k] for k in 'rec V S script alias quest SKY PLAYER MAIN NIGHT CAST T CAND ITEMS'.split())
    at = lambda id: next((r['x'], r['y']) for r in HL.LAY[0].REFS if r['id'] == id)
    HM = dict(H=HOMEQ, Main=MAIN, PlayerRef=PLAYER); six = range(6); said = lambda i, t: f'{WHO[i]}: {t}' if i < len(WHO) else f'Sister Ravenna: {t}'
    rec('FormList', 'TM_Ours', {'Items': ['TM_DoorKey', 'TM_Ribbon', 'TM_Invoice', 'TM_WardensCandle'] + ITEMS})
    # a save remembers a switch by its number, so what has been released keeps its place and new ones go behind it (tools/freeze.py writes the list down)
    kept = json.load(open('data/switches.json')) if os.path.exists('data/switches.json') else []; lost = [n for n in kept if n not in HL.SW]; assert not lost, f'saves still count these switches, so they have to stay, whatever they do: {lost}'
    names = kept + [n for n in HL.SW if n not in kept]; a, b = names[:128], names[128:]; assert len(b) <= 128, len(names); col = lambda ns, k: [HL.SW[n][k] for n in ns]
    quest(HOMEQ, 'Tallowmound: the house', [
        script('TM_Home', NightFall='TM_NightFall', Main=MAIN, PlayerRef=PLAYER, Night=NIGHT, Sw=HOMEQ, Folk=FOLKQ, Nights=HNIGHTQ, Sorter=SORTQ, Wall=WALLQ, Fingers=TOUCHQ, Places=PLACESQ, Castle=CASTLEQ, Annex=annex.quests(), Handy=['TM_SlateQuest', 'TM_IndoorsQuest', 'TM_ScoreQuest', 'TM_TopUpQuest', 'TM_MarketQuest', 'TM_ChooseQuest'], HandyMenu='TM_HandyMenu', DoorKey='TM_DoorKey', Chalk=[f'TM_Chalk{i}' for i in six], PenMenu=[f'TM_PenMenu{i}' for i in range(4)], WishBackMenu='TM_WishBackMenu', ThumbMenu='TM_ThumbMenu', PatternMenu='TM_PatternMenu', Looks=[f'TM_House_look{i}' for i in range(6)], KnockerText='TM_KnockerText', RibbonMenu='TM_RibbonMenu', BugMenu='TM_BugMenu', MagicMenu='TM_MagicMenu', Haunt=annex.importlib.import_module('annex_haunt').QUEST,
            KeyG='TM_KeyG', HomeG='TM_HomeG', SkyG='TM_SkyG', NineG='TM_NineG', VersionG='TM_VersionG', HomeSpot='TM_HomeSpot', PorchSpot='TM_PorchSpot', BedSpot='TM_BedSpot', GreatBed='TM_GreatBed', HearthSpot='TM_HearthSpot', PlasterSpot='TM_PlasterSpot', KettleSpot='TM_Kettle', BrickSpots=[f'TM_BrickSpot{i}' for i in six], LampSpots=[f'TM_LampSpot{i}' for i in six], SeenPorch=HL.seen_from(at('TM_PorchSpot'), far=4000), SeenWindow=HL.seen_from(*WIN, far=6000), SeenSeats=HL.seen_from(at('TM_HearthSpot'), *(at(f'TM_Seat{i}') for i in six)), WindowSpot='TM_WindowSpot', ThumbRef='TM_ThumbRef', SongSpot='TM_SongSpot',
            Ribbon='TM_Ribbon', Invoice='TM_Invoice', Wines=[V('Ingestible', w) for w in D['wines']], Left=['TM_LeftCard', 'TM_LeftSample', 'TM_LeftPamphlet', 'TM_LeftWrit', 'TM_LeftNote'], SndSlump=S('slump'), SndBricks=S('bricks'), SndTake=S('take'), SndLamp=S('roomlamp'), SndPen=S('pen'), SndBell=S('brass'), SndKnock=S('knock'), SndDrip=S('drip'), SndSong=S('song'), SndPage=S('page'), SndClang=S('clang')),
        script('TM_Switch', NamesA=a, RefsA=col(a, 'ref'), StartA=col(a, 'on'), StayA=col(a, 'stay'), NamesB=b, RefsB=col(b, 'ref'), StartB=col(b, 'on'), StayB=col(b, 'stay'))])
    al = []; many = HT.many; SK = HL.DATA['skin']; assert not SK['stitches'] or all(os.path.exists(f'build/textures/tallowmound/tm_skin_{p}.dds') for p in ('body', 'hands')), 'the stitches are switched on but not sewn yet: tools/stitches.py'
    for i, (n, p) in enumerate(PEOPLE.items()):
        P = HT.PEOPLE[i]; ms = P['moments']; opens = [f'TM_R{i}M{m}Open{v if v < len(ms[m]["a"]) else 0}' for m in range(4) for v in range(3)]; turns = [f'TM_R{i}M{m}Turn{v if v < len(many(ms[m]["b"])) else 0}' for m in range(4) for v in range(2)]
        after = [m for m in range(4) if ms[m]['after']]; afters = [f'TM_R{i}M{m if m in after else after[0] if after else 0}{"After" if after else "Open0"}' for m in range(4)]
        al.append(alias(FOLKQ, i, n, f'TM_{n}0', [script('TM_Resident', **HM, Who=i, Faces=[f'TM_{n}{f}' for f in range(6)], Made=f'TM_Made{n}', Glows=f'TM_Worn{n}Glow' if 'glows' in p else None, WithOwn=f'TM_Worn{n}Own' if 'with_own' in p else None, Daily=[f'TM_Worn{n}Day{j}' for j in range(len(p.get('daily', ())))], OfDress=[k for k, t in enumerate(HT.VOICES[i]) if any(q in t for q in p.get('of_dress', ()))], LayerTwo=f'TM_Worn{n}2' if p['more'] else None, LayerThree=f'TM_Worn{n}3' if 'glow' in p else None, Crown=f'TM_Worn{n}Lit' if 'crown' in p else None, Thaw=[f'TM_Worn{n}Thaw{j}' for j in range(4)] if 'thaw' in p else [], ThawSkin=[f'TM_Worn{n}Skin{j}' for j in range(3)] if 'thaw' in p else [], Earned=f'TM_Worn{n}Earned' if 'earned' in p else None, Spots=[f'TM_R{i}_{s}' for s in ('first', 'work', 'stand', 'rest', 'visit')], SeenFrom=[HL.seen_spot(f'TM_R{i}_{s}') for s in ('first', 'work', 'stand', 'rest')] + [HL.seen_spot(f'TM_Corner{i}', f'TM_R{i}_corner1', f'TM_R{i}_corner2', *CHORES(i)), HL.seen_spot(f'TM_Seat{i}')], Corners=[f'TM_Corner{i}', f'TM_R{i}_corner1', f'TM_R{i}_corner2', *CHORES(i)], CornerFrom=HL.CORNER[i][4], MomentSpots=[f'TM_M{i}_{m}' for m in range(4)], Lead=f'TM_Lead{i}', Mouth=f'TM_Mouth{n}',
            Greets=[f'TM_R{i}Greet{k}' for k in range(5)], Tonight=f'TM_R{i}Tonight', Opens=opens, Turns=turns, Afters=afters, AfterBits=sum(1 << m for m in after), Hints=[m['hint'] for m in ms], Verbs=[m['verb'] for m in ms], Lines=OWNLINES[i], Texts=[said(i, t) for t in HT.VOICES[i]], At=HT.AT[i], About=HT.ABOUT[i], Stance=V('IdleAnimation', p['stance']), Habit=V('IdleAnimation', p['habit']), Stir=V('IdleAnimation', 'IdleCraftingCookingPotAddIngredient'), Fame=p['fame'], SitG='TM_SitG', StayG='TM_StayG', Own=g['OUTFIT'][n], Closet=FOLKQ, Skin=FOLKQ)], 'AllowReuseInQuest, AllowDisabled, AllowReserved'))
    quest(FOLKQ, 'Tallowmound: the household', [script('TM_Folk', **HM, Night=NIGHT, People=[f'{FOLKQ}#{i}' for i in range(len(WHO))], Seats=[f'TM_Seat{i}' for i in range(len(WHO))], Lady=annex.importlib.import_module('annex_lady').QUEST, Guard=annex.importlib.import_module('annex_guard').QUEST, HumChat=HT.HUM, HallSpot='TM_HallSpot', Rooms=HL.rooms(), Bits=HL.bits(), HallRoom=C.ZONES.index('H'), Chat=CHATLINES, ChatText=[said(w, t) for w, t in HT.CHAT], ChatWho=[w for w, _ in HT.CHAT], ChatStart=HT.CHAT_START, ToastMenu='TM_ToastMenu', Table=TABLELINES, TableText=[said(w, t) for w, t in HT.TABLE], TableWho=[w for w, _ in HT.TABLE],
        KetilMore=[f'TM_KetilHouse{i}' for i in range(len(HT.HOUSE['ketil']))], HrodgirMore=[f'TM_HrodgirHouse{i}' for i in range(len(HT.HOUSE['hrodgir']))], CallerMore=[f'TM_CallerHouse{i}' for i in range(2)], Bottles=[V('Ingestible', x) for x in D['bottles']], Finds=[V('Ingredient', x) for x in D['finds']], Made=['TM_WardensCoat', 'TM_LeathersBody', 'TM_LeathersFeet', 'TM_LeathersHands'], Keep=['TM_AzkaKnife', 'TM_GudrunHammer'], ButtonSpell='TM_ButtonGift', HoneSpell='TM_HoneGift', HatShown='TM_HatShown',
        Stuff=[V('MiscItem', 'RuinsLinenPile01'), V('MiscItem', 'Leather01')], Stores=[f'TM_Chest{c}' for c in HL.CHESTS], GameHour=V('Global', 'GameHour'), Closet=FOLKQ), script('TM_Wardrobe', Castle=CASTLEQ, Lent='TM_MadeReach'), script('TM_Skin', White='Tallowmound\\tm_tint.dds')], al)
    cast, start, size = [], [], []
    for w in D['waves']:
        start.append(len(cast)); size.append(len(w)); cast += [(who, CAST[k], *r) for who, k, *r in w]
    assert max(size) <= 6; g['house_cast'] = cast; g['house_start'] = start; g['house_size'] = size
    quest(HNIGHTQ, 'Tallowmound: other nights', [script('TM_HouseNights', **HM, Night=NIGHT, **{k: [c[j] for c in cast] for j, k in enumerate(('Cast', 'CastKind', 'CastNerve', 'CastGreed', 'CastGap', 'CastTorch'))}, WaveStart=start, WaveSize=size, LeaderMouth='TM_MouthRavenna', Lines=OWNLINES[len(WHO)], Texts=[said(len(WHO), t) for t in HT.VOICES[len(WHO)]], PostStatue='TM_PostStatue', PostSpots=[f'TM_PostSpot{i}' for i in range(4)], Snow=[f'TM_RaidSnow{i}' for i in range(3)], SndSnow=S('IceCreak'), SndStone=S('StoneSlide'), SndSnip=S('snip'), SndRatchet=S('ratchet'), SndPinch=S('farpinch'), SndRing=S('deepring'), SndCork=S('cork'), SndHiss=S('walls'), **D['helps'])])
    room = dict(Clothes=1, Bedside=1, Potions=2, Ingredients=2, Souls=2, Ore=3, Bottles=4, Larder=4)
    quest(SORTQ, 'Tallowmound: the basket', [script('TM_Sort', **HM, Basket='TM_Basket', Chests=[f'TM_Chest{c}' for c in HL.CHESTS], ChestRoom=[room.get(c, -1) for c in HL.CHESTS], Ours='TM_Ours', Pantry=[V(*t.split('/')) for t in dict.fromkeys((*annex.importlib.import_module('annex_kitchen').DRY, 'Ingredient/SaltPile', 'Ingredient/Garlic', 'Ingredient/Wheat'))], KwFood=V('Keyword', 'VendorItemFood'), KwJewel=V('Keyword', 'ArmorJewelry'), KwClothes=V('Keyword', 'ArmorClothing'), KwClothesToo=V('Keyword', 'VendorItemClothing'), KwOre=SKY('Keyword', 'VendorItemOreIngot', 'VendorItemAnimalHide', 'VendorItemGem'), BenchMenu=[f'TM_BenchMenu{i}' for i in range(4)], BenchChest=[HL.CHESTS.index(c) for c in ('Food', 'Ore', 'Ingredients', 'Souls')], SndLid=S('chestlid'))])
    bd = HL.BOARDS + [('TM_Shelf', *HL.C.moved(-1128, 1917, 180), 168)]; fx, fy = ([round(f(math.radians(b[3])), 4) for b in bd] for f in (math.sin, math.cos)); assert [b[0] for b in bd] == [f'TM_Board{i}' for i in range(6)] + ['TM_Shelf'], bd
    quest(WALLQ, 'Tallowmound: the wall', [script('TM_Display', **HM, Boards=[b[0] for b in bd], HalfWide=[b[4] / 2 for b in bd], Low=[62.] * 6 + [57.], High=[176.] * 6 + [92.], FaceX=fx, FaceY=fy, ShelfMenu='TM_ShelfMenu', SndPeg=S('peg'))])
    quest(TOUCHQ, 'Tallowmound: other hands', [script('TM_Touch', **HM, Candles=[c[0] for c in HL.CANDLES_H])])
    pl = [({'ID': i, 'Type': 'Location', 'Name': f'Place{i}', 'Flags': 'Optional, AllowReuseInQuest, StoresText', 'SpecificLocation': 'TM_Nowhere'}, {'Property': {'$': 'ScriptObjectProperty', 'Name': '', 'Flags': 'Edited', 'Object': PLACESQ, 'Alias': i}, 'Version': 5, 'ObjectFormat': 2, 'Scripts': []}) for i in six]; g['PLACE_ALIASES'].update(f'{PLACESQ}#{i}' for i in six)
    # the stages: s123 is there in 1, 2 and 3; l23 burns in 2 and 3
    st = sorted((k for k in names if k[0] in 'slmn' and k[1:].isdigit()), key=lambda k: (k[0] != 's', len(k), k)); bl = sorted(k for k in names if k[0] in 'bc' and k[1:].isdigit()); amount = lambda k: sum(1 << int(c) for c in k[1:]) + {'m': 16, 'n': 32}.get(k[0], 0)
    quest(CASTLEQ, 'Tallowmound: the castle', [script('TM_Castle', **HM, Sets=st, SetBits=[amount(k) for k in st], FirstLamp=sum(k[0] == 's' for k in st), Below=bl, BelowBits=[amount(k) for k in bl], FirstFire=sum(k[0] == 'b' for k in bl), NewsBelow=NEWSBELOW, News=NEWS, Ware=[r['id'] for r in HL.LAY[0].REFS if r.get('ware')], DeepSpot='TM_VoiceSpot', HallSpot='TM_HallSpot', SndMended=S('mended'), SndWonder=S('wonder'), WonderMoves=[int(k[3:]) for k in names if k[:3] == 'mov'], WonderSay=HT.WONDERS, Hoard=[f'TM_Hoard{k}' for k in range(6)], HoardFrom=[100, 1000, 5000, 15000, 40000, 100000], TreasureChest='TM_ChestTreasury', Gold=V('MiscItem', 'Gold001'), SkySay=HT.SKY, PullMenu='TM_PullMenu', PullMore=['TM_PullMore0', 'TM_PullMore1'], PullTo=[0, 1, 5, 6, 2, 7, 3, 8, 4], PullSpots=[f'TM_PullSpot{k}' for k in range(9)], SndPull=S('brass'), Stars=[f'TM_Star{k}' for k in range(len(C.STARS))], Halls=[f'TM_Hall{k}' for k in range(4)], Dolls=[f'TM_Doll{k}' for k in six], SeenHall=HL.seen_from(*WIN, *((x, y) for x in (C.HCX - 300, C.HCX, C.HCX + 300) for y in (1100, 1842, 2700)), far=6000))])
    quest(PLACESQ, 'Tallowmound: six bowls', [script('TM_Places', **HM, Far=[f'TM_Far{i}' for i in six], Names=[f'{PLACESQ}#{i}' for i in six], Nowhere='TM_Nowhere', Nameless='TM_Nameless', KeepMenu='TM_KeepMenu', GoMenu=[f'TM_GoMenu{i}' for i in six], SndWater=S('bowl'))], pl)


def press(g, r):
    "The script on a thing he can press, or None."
    if not r.get('hp'): return None
    kind, extra, *target = r['hp']
    if isinstance(kind, str): n, k = kind.split(':'); kind = 100 * (1 + [m.__name__[6:] for m in annex.each() if hasattr(m, 'QUEST')].index(n)) + int(k)  # 'bath:3' is the third kind of thing in the bath
    return g['script']('TM_HomePress', H=HOMEQ, Kind=kind, Extra=extra, Target=target[0] if target else r['id'])
