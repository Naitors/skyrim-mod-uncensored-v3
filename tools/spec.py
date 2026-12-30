"""Everything the plugin contains, written out as build/spec.json for src/plugin to turn into Tallowmound.esp.

Field names are Mutagen's own. Script properties are checked here against the .psc files: every one must exist, be
filled, and point at the right kind of thing."""
import json, math, os, re, sys
import layout as L, texts as T, house_spec as HS, annex
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
FK = json.load(open(os.environ.get('TM_FK', ROOT + '/build/fk.json'))); PROPS = json.load(open(ROOT + '/build/props.json')); TUNE = json.load(open(ROOT + '/data/tuning.json'))
NAME = 'Tallowmound'; SRC = ROOT + '/src/papyrus'
PLAYER = 'fk:000014:Skyrim.esm'

VTYPE = {}   # resolved vanilla link -> record type
def V(type_, edid):
    m, i = FK[type_][edid]; k = f'fk:{i:06X}:{m}'; VTYPE[k] = type_; return k
def link(s): return V(*s[8:].split('/', 1)) if isinstance(s, str) and s.startswith('vanilla:') else s

# ---------------------------------------------------------------- scripts: what they declare
class Script: pass
SCRIPTS = {}
for f in sorted(os.listdir(SRC)):
    if not f.endswith('.psc'): continue
    s = open(f'{SRC}/{f}').read(); o = Script(); o.name = f[:-4]; o.ext = (re.match(r'\s*Scriptname\s+\w+\s+extends\s+(\w+)', s, re.I) or [0, 'nothing'])[1]; o.props = {}; o.hidden = {}
    for m in re.finditer(r'^\s*(\w+)(\[\])?\s+Property\s+(\w+)(\s*=\s*\S+)?\s+(Auto\w*)([^\n]*)', s, re.I | re.M):
        (o.hidden if 'hidden' in m.group(6).lower() or m.group(5).lower() == 'autoreadonly' else o.props)[m.group(3)] = (m.group(1).lower(), bool(m.group(2)), m.group(4))
    SCRIPTS[o.name.lower()] = o
for o in SCRIPTS.values():  # one of ours that is built on another of ours has what that one has
    if o.ext.lower() in SCRIPTS: b = SCRIPTS[o.ext.lower()]; o.props = {**b.props, **o.props}; o.hidden = {**b.hidden, **o.hidden}
KIND = dict(objectreference='ref', formlist='FormList', actor='actor', actorbase='Npc', sound='SoundMarker', message='Message', book='Book', light='Light', miscobject='MiscItem', potion='Ingestible', armor='Armor', outfit='Outfit', spell='Spell', keyword='Keyword', location='Location', faction='Faction',
            globalvariable='Global', musictype='MusicType', imagespacemodifier='ImageSpaceAdapter', idle='IdleAnimation', activator='Activator', cell='Cell', topic='DialogTopic', voicetype='VoiceType', quest='Quest', key='Key', ingredient='Ingredient', ammo='Ammunition', weapon='Weapon', effectshader='EffectShader', static='Static')
PLACE_ALIASES = set()
NONE_OK = {('TM_Sleeper', 'Partner'), ('TM_Caller', 'Other'), ('TM_Resident', 'LayerThree'), ('TM_Resident', 'Crown'), ('TM_Resident', 'Earned'), ('TM_Resident', 'Glows'), ('TM_Resident', 'WithOwn'), ('TM_Resident', 'LayerTwo'), ('TM_Servant', 'Mouth'), ('TM_Servant', 'Own')}  # the scripts ask first
ATTACHED = {}  # id -> scripts on it
PENDING = []   # checks that need every record to exist

def sprop(script, name, value):
    o = SCRIPTS[script.lower()]; ty, arr, _ = o.props[name]; P = {'Name': name, 'Flags': 'Edited'}
    def obj(v):
        v = link(v)
        if v is None: assert (script, name) in NONE_OK, (script, name, 'None'); return None
        PENDING.append((script, name, ty, v)); q, _, a = v.partition('#'); return {'$': 'ScriptObjectProperty', 'Object': q, 'Alias': int(a) if a else -1, **({} if arr else P)}
    simple = {'int': ('Int', int), 'float': ('Float', float), 'bool': ('Bool', bool), 'string': ('String', str)}
    if arr: assert isinstance(value, (list, tuple)), (script, name)
    if ty in simple:
        n, c = simple[ty]; return {'$': f'Script{n}ListProperty', **P, 'Data': [c(x) for x in value]} if arr else {'$': f'Script{n}Property', **P, 'Data': c(value)}
    if arr: return {'$': 'ScriptObjectListProperty', **P, 'Objects': [{**obj(v), 'Name': '', 'Flags': 'Edited'} for v in value]}
    return obj(value)

def script(name, **kw):
    o = SCRIPTS[name.lower()]; miss = [p for p, d in o.props.items() if p not in kw and not d[2]]; extra = [k for k in kw if k not in o.props]
    assert not miss and not extra, f'{name}: not filled {miss}, not declared {extra}'
    return {'Name': o.name, 'Flags': 'Local', 'Properties': [x for x in (sprop(o.name, k, v) for k, v in kw.items()) if x]}
def vmad(id, *ss, cls='VirtualMachineAdapter', **k): ATTACHED.setdefault(id, []).extend(s['Name'] for s in ss); return {'$': cls, 'Version': 5, 'ObjectFormat': 2, 'Scripts': list(ss), **k}

# ---------------------------------------------------------------- records
REC, IDS = [], {}
def rec(t, id, f=None, **k): assert id not in IDS, id; IDS[id] = t; REC.append(dict(t=t, id=id, f=f if f is not None else {}, **k)); return id
def model(prop): assert prop in PROPS or os.path.exists(f'{ROOT}/build/meshes/tallowmound/{prop}.nif'), prop; return {'File': f"Tallowmound\\{'tm_' + prop if prop in PROPS else prop}.nif", 'Data': '02' + '00' * 11}
def bounds(prop): p = PROPS.get(prop); return {'First': [math.floor(x) for x in p['lo']], 'Second': [math.ceil(x) for x in p['hi']]} if p else {}
def look(prop): return {'ObjectBounds': bounds(prop), 'Model': model(prop)}
def cond(fn, value=1, op='EqualTo', or_=False, on=None, **d): return {'$': 'ConditionFloat', 'CompareOperator': op, **({'Flags': 'OR'} if or_ else {}), 'ComparisonValue': value, 'Data': {'$': fn + 'ConditionData', 'RunOnType': 'Reference' if on else 'Subject', **({'Reference': on} if on else {}), **d}}

SKY = lambda t, *n: [V(t, x) for x in n]

# ---- sounds. Vanilla's own wherever vanilla has a fitting one; our own only where it doesn't
OUT = {k: V('SoundOutputModel', v) for k, v in dict(near='SOMMono00900', room='SOMMono02000', hall='SOMMono04000', all='SOMMono10000', tiny='SOMMono00400').items()}
def snd(id, vanilla=None, own=None, out='room', loop=False, db=0., vary=6, cat='AudioCategorySFX', files=1):
    if own:
        fs = [f'Sound\\FX\\Tallowmound\\{own}{"" if files == 1 else i + 1}.wav' for i in range(files)]
        d = rec('SoundDescriptor', 'TM_SD_' + id, {'Type': 'Standard', 'Category': V('SoundCategory', cat), 'SoundFiles': fs, 'OutputModel': OUT[out], 'LoopAndRumble': {'Loop': 'Loop' if loop else 'None'}, 'PercentFrequencyVariance': 0 if loop else vary, 'Priority': 128, 'Variance': 0, 'StaticAttenuation': db})
    else: d = V('SoundDescriptor', vanilla)
    return rec('SoundMarker', 'TM_SM_' + id, {'SoundDescriptor': d})
SND = {}
for id, k in TUNE['sounds'].items(): SND[id] = snd(id, **k)
S = lambda n: SND[n]

# ---- things with one of our meshes
SHELL = json.load(open(ROOT + '/build/shell.json'))
for k in SHELL: rec('Static', 'TM_Shell_' + re.sub(r'\W', '', k), {'Model': model(k), 'MaxAngle': 90})
for p in sorted({r['base'][5:] for r in L.REFS if r['base'].startswith('TM_S_')}): rec('Static', 'TM_S_' + p, {**look(p), 'MaxAngle': 90})
rec('Static', 'TM_S_ninedayblade_hand', {**look('ninedayblade'), 'MaxAngle': 90})
MAIN, NIGHT = 'TM_MainQuest', 'TM_NightQuest'; HANDS, WALK, THINGS, VOICE, EXTRAS = 'TM_HandsQuest', 'TM_WalkQuest', 'TM_ThingsQuest', 'TMVoiceQst', 'TM_ExtrasQuest'
LOOKS = dict(note=('note', 'NoteOrScroll', V('Static', 'HighPolyNote')), ledger=('ledger', 'BookOrTome', V('Static', 'HighPolyJournal')), tablet=('tablet', 'NoteOrScroll', V('Static', 'HighPolyNote')))
for e, b in T.BOOKS.items():
    m, ty, inam = LOOKS[b['look']]; f = {**look(b.get('prop', m)), 'Name': b['name'], 'BookText': b['text'], 'Type': ty, 'InventoryArt': inam, 'Value': 0, 'Weight': 0 if ty != 'BookOrTome' else 1, 'PickUpSound': V('SoundDescriptor', 'ITMNoteUp'), 'Description': '', 'Teaches': {'$': 'BookTeachesNothing'}}
    if b.get('fixed'): f['Flags'] = 'CantBeTaken'
    if 'which' in b: f['VirtualMachineAdapter'] = vmad(e, script('TM_BookRead', Main=MAIN, Which=b['which']))
    if 'home' in b: f['VirtualMachineAdapter'] = vmad(e, script('TM_HomeRead', H=HS.HOMEQ, Which=b['home']))
    rec('Book', e, f)
CARRY = dict(dyn=dict(Flags='Dynamic'), still={})
for id, (rad, col, fade) in L.LIGHTS.items(): rec('Light', id, {'Time': -1, 'Radius': rad, 'Color': [round(c * 255) for c in col], 'FalloffExponent': 1, 'FOV': 90, 'NearClip': 1, 'FadeValue': fade, **({'Flags': 'Dynamic'} if 'Candle' in id or 'Lantern' in id else {})})
rec('Light', 'TM_WardensCandle', {**look('wardencandle'), 'Name': "The Warden's Candle", 'Time': -1, 'Radius': 420, 'Color': [255, 178, 104], 'Flags': 'Dynamic, CanBeCarried', 'FalloffExponent': 1, 'FOV': 90, 'NearClip': 1, 'Value': 0, 'Weight': 1, 'FadeValue': 1.25})
rec('Light', 'TM_GossipGlow', {'Time': -1, 'Radius': 220, 'Color': [255, 178, 104], 'Flags': 'Dynamic', 'FalloffExponent': 1, 'FOV': 90, 'NearClip': 1, 'FadeValue': 1.0})
for id, b in L.BASE.items():
    k = b['kind']; f = look(b['prop']); name = b['name']
    if k == 'ACTI':
        if name: f['Name'] = name
        if b.get('verb'): f['ActivateTextOverride'] = b['verb']
        if b.get('press'): f['VirtualMachineAdapter'] = vmad(id, script('TM_Press', Main=MAIN, Kind=b['press'], Extra=0))
        rec('Activator', id, f)
    elif k == 'STAT': rec('Static', id, {**f, 'MaxAngle': 90})
    elif k == 'MSTT': rec('MoveableStatic', id, f)
    elif k == 'MISC': rec('MiscItem', id, {**f, 'Name': name, 'Value': 1, 'Weight': 1, 'PickUpSound': V('SoundDescriptor', 'ITMGenericUpSD'), 'PutDownSound': V('SoundDescriptor', 'ITMGenericDownSD')})
    elif k == 'CONT': rec('Container', id, {**f, 'Name': name, 'OpenSound': V('SoundDescriptor', 'DRScBarrelOpenSD'), 'Weight': 0})
    elif k in ('BOOK', 'LIGH', 'WEAP', 'ARMO', 'TACT'): pass  # written elsewhere
    else: raise Exception(k)
rec('Activator', 'TM_GossipCandle', {**look('stubs'), 'VirtualMachineAdapter': vmad('TM_GossipCandle', script('TM_GossipCandle', Glow='TM_GossipGlow'))})
for i, (p, w) in enumerate((('part_blade', 14), ('part_spear', 12), ('part_dart', 9), ('part_oil', 12), ('part_gate', 18), ('skull', 2), ('baitcup', 2), ('soupbowl', 1))):
    e = f'TM_Part{i}' if i < 5 else ('TM_Skull', 'TM_Cup', 'TM_Bowl')[i - 5]; rec('MiscItem', e, {**look(p), 'Name': T.NAMES[e], 'Value': 1, 'Weight': w, 'PickUpSound': V('SoundDescriptor', 'ITMGenericUpSD'), 'PutDownSound': V('SoundDescriptor', 'ITMGenericDownSD')})
ITEMS = [f'TM_Part{i}' for i in range(5)] + ['TM_Skull', 'TM_Cup', 'TM_Bowl']

# ---- small switches
for g in ('TM_StageG', 'TM_OStimHere', 'TM_CallerWilling'): rec('GlobalShort', g, {'Data': 0})
rec('Faction', 'TM_AwakeFaction', {'Name': 'The staff', 'Flags': 'HiddenFromPC', 'Relations': [{'Target': V('Faction', 'PlayerFaction'), 'Reaction': 'Ally'}, {'Target': 'TM_AwakeFaction', 'Reaction': 'Ally'}, {'Target': 'TM_RaiderFaction', 'Reaction': 'Enemy'}, {'Target': 'TM_RivalFaction', 'Reaction': 'Enemy'}]})
rec('Faction', 'TM_RaiderFaction', {'Name': 'The living', 'Flags': 'HiddenFromPC', 'Relations': [{'Target': V('Faction', 'PlayerFaction'), 'Reaction': 'Enemy'}, {'Target': 'TM_RaiderFaction', 'Reaction': 'Ally'}, {'Target': 'TM_AwakeFaction', 'Reaction': 'Enemy'}, {'Target': 'TM_RivalFaction', 'Reaction': 'Enemy'}]})
rec('Faction', 'TM_RivalFaction', {'Name': 'Somebody else', 'Flags': 'HiddenFromPC', 'Relations': [{'Target': V('Faction', 'PlayerFaction'), 'Reaction': 'Enemy'}, {'Target': 'TM_RivalFaction', 'Reaction': 'Ally'}, {'Target': 'TM_AwakeFaction', 'Reaction': 'Enemy'}, {'Target': 'TM_RaiderFaction', 'Reaction': 'Enemy'}]})
rec('Location', 'TM_Location', {'Name': NAME, 'Keywords': [V('Keyword', 'LocTypePlayerHouse')]})
rec('EncounterZone', 'TM_Zone', {'Owner': V('Faction', 'PlayerFaction'), 'Location': 'TM_Location', 'MinLevel': 5, 'MaxLevel': 45, 'Flags': 'NeverResets'})
rec('MusicTrack', 'TM_NoMusicTrack', {'Type': 'SilentTrack', 'Duration': 60.})
rec('MusicType', 'TM_Stillness', {'Flags': 'CycleTracks', 'Data': {'Priority': 1, 'DuckingDecibel': 0}, 'FadeDuration': 3., 'Tracks': ['TM_NoMusicTrack']})

# ---- fades. Each ends by itself; nothing has to remember to take it off
# every other number of the picture, said out loud: left out, the game might take a missing one for nought
SAME = {k + e: [{'Time': 0, 'Value': v}, {'Time': 1, 'Value': v}] for k in ('HdrEyeAdaptSpeed', 'HdrBloomBlurRadius', 'HdrBloomThreshold', 'HdrBloomScale', 'HdrTargetLumMin', 'HdrTargetLumMax', 'HdrSunlightScale', 'HdrSkyScale', 'CinematicSaturation', 'CinematicBrightness', 'CinematicContrast') for e, v in (('Mult', 1), ('Add', 0))}
def fade(id, dur, keys):
    kf = lambda *v: [{'Time': a, 'Value': b} for a, b in v]; col = lambda a: [{'Time': t, 'Color': [0, 0, 0, round(x * 255)]} for t, x in a]
    rec('ImageSpaceAdapter', id, {'Animatable': True, 'Duration': dur, 'TintColor': [{'Time': 0, 'Color': [255, 255, 255, 0]}, {'Time': 1, 'Color': [255, 255, 255, 0]}], 'FadeColor': col(keys), **SAME, **{k: kf((0, 0), (1, 0)) for k in ('BlurRadius', 'DoubleVisionStrength', 'RadialBlurStrength', 'RadialBlurRampUp', 'RadialBlurStart', 'RadialBlurRampDown', 'RadialBlurDownStart', 'DepthOfFieldStrength', 'DepthOfFieldDistance', 'DepthOfFieldRange', 'MotionBlurStrength')}})
def step(id, k):
    "One step lighter or darker, for as long as it is on. Nothing else about the picture changes."
    rec('ImageSpaceAdapter', id, {'Animatable': False, 'Duration': 1., **SAME, 'CinematicBrightnessMult': [{'Time': 0, 'Value': k}, {'Time': 1, 'Value': k}]})
step('TM_LightMore', L.STEP[0]); step('TM_LightLess', L.STEP[1])
fade('TM_WalkFade', 1.25, [(0, 0), (.32, 1), (.68, 1), (1, 0)]); fade('TM_NightFall', 9.4, [(0, 0), (.45, 1), (.75, 1), (1, 0)]); fade('TM_GutterFade', 4.6, [(0, 0), (.28, .55), (.34, 1), (.62, 1), (1, 0)])

# ---- magic, all of it small
def mgef(id, name, arch, flags, cast='ConstantEffect', target='Self', desc='', **k): return rec('MagicEffect', id, {'Name': name, 'Archetype': arch, 'Flags': flags, 'CastType': cast, 'TargetType': target, 'Description': desc, 'BaseCost': 0, 'MagicSkill': 'None', 'ResistValue': 'None', 'SecondActorValue': 'None', 'SkillUsageMultiplier': 0, 'DualCastScale': 1, 'CastingSoundLevel': 'Silent', **k})
def value(av): return {'$': 'MagicEffectPeakValueModArchetype', 'ActorValue': av}
def arch(t, av='None'): return {'$': 'MagicEffectArchetype', 'Type': t, 'ActorValue': av}
def spell(id, name, type_, effects, cast='ConstantEffect', target='Self', desc='', **k):
    return rec('Spell', id, {'Name': name, 'Type': type_, 'CastType': cast, 'TargetType': target, 'BaseCost': 0, 'Flags': 'ManualCostCalc', 'EquipmentType': V('EquipType', 'Voice' if 'Power' in type_ else 'EitherHand'), 'Description': desc, 'Effects': [{'BaseEffect': e, 'Data': {'Magnitude': m, 'Area': a, 'Duration': d}, 'Conditions': c} for e, m, a, d, c in effects], **k})
QUIET = 'Recover, NoDuration, NoArea, HideInUI'
mgef('TM_FxTough', 'A warden\'s thick skin', value('DamageResist'), QUIET); mgef('TM_FxHardy', 'A warden\'s calm', value('Health'), QUIET); mgef('TM_FxMagicTough', 'A warden\'s patience', value('ResistMagic'), QUIET)
spell('TM_NightSkin', 'On duty', 'Ability', [('TM_FxTough', 90, 0, 0, []), ('TM_FxHardy', 60, 0, 0, []), ('TM_FxMagicTough', 25, 0, 0, [])])
mgef('TM_FxHatStrong', 'Well dressed', value('AttackDamageMult'), QUIET)
for h in ('iron', 'fur', 'straw'):
    rec('ArtObject', f'TM_HatArt_{h}', {**look('worn_' + h), 'Type': 'MagicHitEffect'}); mgef(f'TM_FxHat_{h}', 'A hat', value('Health'), QUIET + ', FXPersist', HitEffectArt=f'TM_HatArt_{h}')
    spell(f'TM_Hat_{h}', "The doorman's hat", 'Ability', [(f'TM_FxHat_{h}', 40, 0, 0, []), ('TM_FxHatStrong', .2, 0, 0, [])])
DEAD = [cond('GetIsRace', or_=True, Race=V('Race', 'DraugrRace')), cond('GetIsRace', or_=False, Race=V('Race', 'DraugrMagicRace')), cond('IsUnique', 0)]
CALM = 'NoHitEvent, NoArea, Recover'
mgef('TM_FxCourtesy', 'Professional Courtesy', arch('Calm', 'Aggression'), 'NoHitEvent, Recover, HideInUI', 'FireAndForget', VirtualMachineAdapter=vmad('TM_FxCourtesy', script('TM_Courtesy', PlayerRef=PLAYER, Creak=S('creak'))))
mgef('TM_FxCourtesyNear', 'Professional Courtesy', arch('Calm', 'Aggression'), 'NoHitEvent, Recover, HideInUI', 'Concentration', 'Aimed')
spell('TM_CourtesyNear', 'Professional Courtesy', 'Spell', [('TM_FxCourtesyNear', 99, 0, 3, DEAD)], 'Concentration', 'Aimed')
mgef('TM_FxCourtesyCloak', 'Professional Courtesy', {'$': 'MagicEffectCloakArchetype', 'Association': 'TM_CourtesyNear'}, 'NoHitEvent, NoArea', 'FireAndForget', desc='For a minute, the ordinary dead take you for staff.')
spell('TM_Courtesy', 'Professional Courtesy', 'Power', [('TM_FxCourtesyCloak', 70, 0, 60, []), ('TM_FxCourtesy', 99, 90, 60, DEAD)], 'FireAndForget', desc='Once a day, for sixty seconds, ordinary draugr take you for staff. Some of them nod.')
mgef('TM_FxDebug', 'Tallowmound bug report', arch('Script'), 'NoDuration, NoMagnitude, NoArea', 'FireAndForget', VirtualMachineAdapter=vmad('TM_FxDebug', script('TM_Debug', Main=MAIN, Night=NIGHT, Menu='TM_DebugMenu')))
spell('TM_DebugPower', 'Tallowmound bug report', 'LesserPower', [('TM_FxDebug', 0, 0, 0, [])], 'FireAndForget', desc='For bug reports only.')
rec('ObjectEffect', 'TM_SlipperEnch', {'Name': 'Four Thousand Years of Quiet', 'EnchantmentCost': 0, 'Flags': 'NoAutoCalc', 'CastType': 'ConstantEffect', 'TargetType': 'Self', 'EnchantType': 'Enchantment', 'EnchantmentAmount': 0, 'Effects': [{'BaseEffect': V('MagicEffect', 'EnchMuffleConstantSelf'), 'Data': {'Magnitude': .5}}]})
gm = {'Model': model('slippers')}
rec('Armor', 'TM_SlippersItem', {'ObjectBounds': bounds('slippers'), 'Name': 'Felt Slippers', 'ObjectEffect': 'TM_SlipperEnch', 'WorldModel': {'Male': gm, 'Female': gm}, 'BodyTemplate': {'FirstPersonFlags': 'Feet', 'ArmorType': 'Clothing'}, 'Race': V('Race', 'DefaultRace'), 'Keywords': SKY('Keyword', 'ClothingFeet', 'ArmorClothing', 'VendorItemClothing', 'MagicDisallowEnchanting'),
    'Description': '', 'Armature': [V('ArmorAddon', 'FarmerBoots01AA')], 'Value': 40, 'Weight': 1, 'ArmorRating': 0, 'PickUpSound': V('SoundDescriptor', 'ITMGenericClothingUpSD'), 'PutDownSound': V('SoundDescriptor', 'ITMGenericClothingDownSD')})
for i, (dmg, mag) in enumerate(TUNE['blade']):
    rec('ObjectEffect', f'TM_NineDayEnch{i}', {'Name': 'Nine Winters', 'EnchantmentCost': 12 + 4 * i, 'Flags': 'NoAutoCalc', 'CastType': 'FireAndForget', 'TargetType': 'Touch', 'EnchantType': 'Enchantment', 'EnchantmentAmount': 12 + 4 * i, 'Effects': [{'BaseEffect': V('MagicEffect', 'EnchFrostDamageFFContact'), 'Data': {'Magnitude': mag}}]})
    rec('Weapon', f'TM_NineDayBlade{i}', {**look('ninedayblade'), 'Name': 'The Nine-Day Blade', 'ObjectEffect': f'TM_NineDayEnch{i}', 'EnchantmentAmount': 1200 + 400 * i, 'EquipmentType': V('EquipType', 'EitherHand'), 'BlockBashImpact': V('ImpactDataSet', 'WPNBlockBlade1HandImpactSet'), 'AlternateBlockMaterial': V('MaterialType', 'MaterialBlockBlade1Hand'),
        'PickUpSound': V('SoundDescriptor', 'ITMGenericWeaponUpSD'), 'PutDownSound': V('SoundDescriptor', 'ITMGenericWeaponDownSD'), 'Keywords': SKY('Keyword', 'WeapTypeSword', 'WeapMaterialDraugr', 'VendorItemWeapon', 'MagicDisallowEnchanting'), 'Description': '', 'ImpactDataSet': V('ImpactDataSet', 'WPNzBlade1HandImpactSet'), 'FirstPersonModel': 'TM_S_ninedayblade_hand',
        'AttackFailSound': V('SoundDescriptor', 'WPNSwingBladeMediumSD'), 'EquipSound': V('SoundDescriptor', 'WPNBlade1HandDrawSD'), 'UnequipSound': V('SoundDescriptor', 'WPNBlade1HandSheatheSD'), 'BasicStats': {'Value': 90 + 160 * i, 'Weight': 12, 'Damage': dmg},
        'Data': {'AnimationType': 'OneHandSword', 'Speed': 1, 'Reach': 1, 'BaseVATStoHitChance': 5, 'AttackAnimation': 'Default', 'NumProjectiles': 1, 'EmbeddedWeaponAV': 0, 'OnHit': 'NoFormulaBehavior', 'AnimationAttackMult': 1, 'Skill': 'OneHanded', 'Resist': 'None', 'Stagger': .75}, 'Critical': {'Damage': dmg // 2, 'PercentMult': 1, 'Flags': 'OnDeath'}, 'DetectionSoundLevel': 'Normal'})

HS.things(globals()); annex.call('things', globals())

# ---- messages
for id, m in T.M.items():
    bs = []
    for i, b in enumerate(m['buttons']):
        c = m['conds'].get(i); cs = []
        if c == 'willing': cs = [cond('GetGlobalValue', Global='TM_OStimHere'), cond('GetGlobalValue', Global='TM_CallerWilling')]
        elif c and c[0] in ('on', 'off'): cs = [cond('GetGlobalValue', int(c[0] == 'on'), Global=c[1])]
        elif c: cs = [cond('GetItemCount', 1, 'GreaterThanOrEqualTo', on=PLAYER, ItemOrList='TM_DoorKey' if c[0] == 'key' else ITEMS[c[1]])]
        bs.append({'Text': b, 'Conditions': cs})
    rec('Message', id, {'Description': m['text'], 'Flags': 'MessageBox', 'MenuButtons': bs, **({'Quest': m['quest']} if m.get('quest') else {})})

# ---------------------------------------------------------------- where people walk
WAYS = [f'TM_W{n}_{l}' for n in range(1, 15) for l in range(3)]
def ev(): return {'Topics': [{'$': 'TopicReference'}]}
def travel(id, ref, var, speed='Walk', flags='PreferredSpeed', radius=24, chat=True):
    here = {'$': 'LocationFallback', 'Type': 'NearPackageStart'} if ref is None else {'$': 'LocationTarget', 'Link': ref}
    return rec('Package', id, {'Flags': flags, 'Type': 'Package', 'PreferredSpeed': speed, 'InterruptFlags': 65279 if chat else 64, 'ScheduleMonth': -1, 'ScheduleDayOfWeek': 'Any', 'ScheduleDate': 0, 'ScheduleHour': -1, 'ScheduleMinute': -1, 'PackageTemplate': V('Package', 'Travel'), 'DataInputVersion': 3,
        'Data': {'0': {'$': 'PackageDataLocation', 'Location': {'Target': here, 'Radius': radius}}, '2': {'$': 'PackageDataBool', 'Data': False}, '4': {'$': 'PackageDataBool', 'Data': False}}, 'XnamMarker': '05', 'OnBegin': ev(), 'OnEnd': ev(), 'OnChange': ev(),
        'Conditions': [] if var is None else [cond('GetActorValue', var, ActorValue='Variable01')]})
def sit(id, ref, var):
    return rec('Package', id, {'Flags': 'PreferredSpeed, IgnoreCombat', 'Type': 'Package', 'PreferredSpeed': 'Walk', 'InterruptFlags': 64, 'ScheduleMonth': -1, 'ScheduleDayOfWeek': 'Any', 'ScheduleDate': 0, 'ScheduleHour': -1, 'ScheduleMinute': -1, 'PackageTemplate': V('Package', 'Sit'), 'DataInputVersion': 5,
        'Data': {'0': {'$': 'PackageDataLocation', 'Location': {'Target': {'$': 'LocationTarget', 'Link': ref}, 'Radius': 200}}, '1': {'$': 'PackageDataTarget', 'Type': 'Target', 'Target': {'$': 'PackageTargetSpecificReference', 'Reference': ref}}, **TUNE['sit_rest']}, 'XnamMarker': '0E', 'OnBegin': ev(), 'OnEnd': ev(), 'OnChange': ev(), 'Conditions': [cond('GetActorValue', var, ActorValue='Variable01')]})
STAY = travel('TM_PkStay', None, None, radius=0); travel('TM_PkStayQuiet', None, None, chat=False, radius=0)  # the second is for people who live there: the game's own greetings stay out of it
CALMLY = 'PreferredSpeed, IgnoreCombat, NoCombatAlert'
RAID = [travel(f'TM_PkWay{n}_{l}', f'TM_W{n}_{l}', n * 10 + l) for n in range(1, 15) for l in range(3)]
RAID += [travel(f'TM_PkBait{i}', f'TM_BaitSpot{i}', 200 + i) for i in range(3)] + [travel(f'TM_PkLid{i}', f'TM_LidSpot{i}', 210 + i) for i in range(3)] + [travel(f'TM_PkWick{n}', f'TM_C{n}_Stand', 220 + n) for n in range(1, 8)]
OUTRUN = travel('TM_PkRun', 'TM_Exit', 230, 'Run', CALMLY, 60); OUTWALK = travel('TM_PkOut', 'TM_Exit', 231, 'Walk', CALMLY, 60)
RAID += [OUTRUN, OUTWALK, STAY]
SHORT = dict(Haldrek='Haldrek', Thane='Thane', BrunnW='BrunnW', BrunnE='BrunnE', Sigga='Sigga', GuardW='GuardW', GuardE='GuardE')
STAFFPK = {n: [travel(f'TM_Pk{n}{k}', f'TM_{n}_{s}', v, chat=False, radius=8) for v, (k, s) in enumerate((('Bed', 'sleep'), ('Up', 'front'), ('Post', 'guard')), 1)] + ([travel(f'TM_Pk{n}Dice', f'TM_{n}_dice', 4, chat=False, radius=8)] if n in L.DICE else []) + [STAY] for n in SHORT}
LORDPK = [travel(f'TM_PkLord{n}', f'TM_C{n}_Lord', n, flags=CALMLY, chat=False, radius=8) for n in range(1, 8)] + [travel('TM_PkLordHome', 'TM_LordHome', 8, flags=CALMLY, chat=False, radius=8), travel('TM_PkLordIn', 'TM_LordIn', 9, flags=CALMLY, chat=False, radius=8), STAY]
VISITPK = [travel('TM_PkVisitHall', 'TM_VisitHall', 240, flags=CALMLY, chat=False), travel('TM_PkVisitNiche', 'TM_VisitNiche', 241, flags=CALMLY, chat=False, radius=8), OUTWALK, STAY]
OLDPK = [sit('TM_PkOldSit', 'TM_OldSeat', 242), travel('TM_PkOldWork', 'TM_HrodgirWork', 244, flags=CALMLY, chat=False), OUTWALK, STAY]
SWEEPPK = [travel(f'TM_PkSweep{i}', f'TM_Sweep{i + 1}', 245 + i, flags=CALMLY, chat=False, radius=8) for i in range(3)] + [OUTWALK, STAY]
CALLPK = [travel('TM_PkCallerWait', 'TM_CallerWait', 243, flags=CALMLY, chat=False, radius=8), OUTWALK, STAY]

# ---------------------------------------------------------------- people
def outfit(id, *items): return rec('Outfit', 'TM_Outfit_' + id, {'Items': [link(i) for i in items]})
A = lambda *n: SKY('Armor', *n)
OUTFIT = {
    'none': outfit('None'), 'haldrek': outfit('Haldrek', *A('ArmorDraugrCuirass', 'ArmorDraugrBoots')) if 'ArmorDraugrCuirass' in FK['Armor'] else outfit('Haldrek'),
    'rag': outfit('Robber1', *A('ArmorBanditCuirass1', 'ArmorBanditBoots')), 'rag2': outfit('Robber2', *A('ArmorBanditCuirass2', 'ArmorBanditBoots', 'ArmorBanditGauntlets')), 'ketil': outfit('Ketil', *A('ClothesFarmClothesVariant02', 'ArmorBanditBoots')),
    'pro': outfit('Professional', *A('ArmorBanditCuirass3', 'ArmorBanditBoots', 'ArmorBanditGauntlets', 'ArmorBanditHelmet')), 'priest': outfit('Priest', *A('ClothesMonkRobesColorBrownHooded', 'ClothesMonkBoots')), 'temple': outfit('Temple', *A('ArmorSteelCuirassB', 'ArmorSteelBootsB', 'ArmorSteelGauntletsB')),
    'merc': outfit('Mercenary', *A('ArmorSteelCuirassB', 'ArmorSteelBootsB', 'ArmorSteelGauntletsB', 'ArmorIronHelmet')), 'vero': outfit('Captain', *A('ArmorSteelCuirassB', 'ArmorSteelBootsB', 'ArmorSteelGauntletsB')),
    'old': V('Outfit', 'FarmClothesOutfit03withHat'), 'robe': V('Outfit', 'MonkOutfitNoHood'), 'bard': V('Outfit', 'FarmClothesOutfit04'), 'tax': V('Outfit', 'MerchantClothesOutfit02'), 'lost': V('Outfit', 'FarmClothesOutfit03withHat01')}
def npc(id, name, face, k, items=(), pk=RAID, faction=None, flags='', outfit='none', cls='EncClassBanditMelee', style='csHumanMeleeLvl1', ai=None, voice=None, speed=100, spells=()):
    lv = TUNE['levels'][k]; a = dict(Aggression='Aggressive', Confidence='Foolhardy', EnergyLevel=50, Responsibility='AnyCrime', Mood='Neutral', Assistance='HelpsAllies'); a.update(ai or {})
    f = {'Name': name, 'ShortName': name.split()[-1] if ' ' in name else name, 'Configuration': {'Flags': ', '.join(x for x in ('AutoCalcStats', 'DoesNotBleed' if 'Draugr' in face or 'Skeleton' in face else '', flags) if x), 'Level': {'$': 'PcLevelMult', 'LevelMult': lv[0]}, 'CalcMinLevel': lv[1], 'CalcMaxLevel': lv[2], 'SpeedMultiplier': speed, 'DispositionBase': 35, 'TemplateFlags': 'Traits', 'HealthOffset': lv[3] if len(lv) > 3 else 0},
         'Template': V('Npc', face), 'Race': V('Race', 'DraugrRace' if 'Draugr' in face else 'SkeletonRace' if 'Skeleton' in face else 'GoatDomesticsRace' if 'Goat' in face else 'NordRace'), 'Class': V('Class', cls), 'CombatStyle': V('CombatStyle', style), 'AIData': a, 'Packages': pk, 'Factions': [{'Faction': faction, 'Rank': 0, 'Fluff': '000000'}] if faction else [],
         'Items': [{'Item': {'Item': link(i) if isinstance(i, str) else link(i[0]), 'Count': 1 if isinstance(i, str) else i[1]}} for i in items], 'DefaultOutfit': OUTFIT[outfit], 'Height': 1, 'Weight': 50, 'SoundLevel': 'Normal', 'NAM5': 255, 'PlayerSkills': {'FarAwayModelDistance': 0, 'GearedUpWeapons': 1}}
    if spells: f['ActorEffect'] = list(spells)
    return rec('Npc', id, f)
W = lambda n: V('Weapon', n)
REST = dict(Aggression='Unaggressive', Confidence='Foolhardy', Assistance='HelpsNobody')
KIND_AI = dict(Aggression='Unaggressive', Confidence='Cowardly', Assistance='HelpsNobody')
D1 = dict(cls='EncClassDraugrMelee', style='csDraugrMeleeLvl1', ai=REST, flags='Unique')
npc('TM_NpcHaldrek', 'Haldrek', 'EncDraugr01Melee1HHeadM04', 'Haldrek', [W('DraugrSword')], STAFFPK['Haldrek'], **D1)
npc('TM_NpcThane', 'The Little Thane', 'EncSkeleton01Melee1H', 'Thane', [W('DraugrSword')], STAFFPK['Thane'], **D1)
npc('TM_NpcBrunnW', 'Brunn', 'EncDraugr01Melee1HHeadM02', 'Brunn', [W('DraugrBow'), (V('Ammunition', 'DraugrArrow'), 200)], STAFFPK['BrunnW'], **{**D1, 'cls': 'EncClassDraugrMissile', 'style': 'csDraugrMissile'})
npc('TM_NpcBrunnE', 'The Other Brunn', 'EncDraugr01Melee1HHeadM02', 'Brunn', [W('DraugrBow'), (V('Ammunition', 'DraugrArrow'), 200)], STAFFPK['BrunnE'], **{**D1, 'cls': 'EncClassDraugrMissile', 'style': 'csDraugrMissile'})
npc('TM_NpcSigga', 'Sigga Twice-Buried', 'EncDraugr01Melee1HHeadF02', 'Sigga', [W('DraugrGreatsword')], STAFFPK['Sigga'], **{**D1, 'style': 'csDraugrBerserker', 'flags': 'Unique, Female'})
npc('TM_NpcGuardW', 'Honor Guard', 'EncDraugr05Melee1HHeadM01', 'Guard', [W('DraugrBattleAxe')], STAFFPK['GuardW'], **D1); npc('TM_NpcGuardE', 'Honor Guard', 'EncDraugr05Melee1HHeadM02', 'Guard', [W('DraugrBattleAxe')], STAFFPK['GuardE'], **D1)
npc('TM_NpcHakkeld', 'Hakkeld the Brief', 'EncDraugr05Melee2HEbonyHeadM01', 'Lord', [W('DraugrGreatsword')], LORDPK, **{**D1, 'style': 'csDraugrBoss', 'flags': 'Unique, Essential, IsGhost, Invulnerable'})
LIVE = dict(ai=KIND_AI, flags='Unique, Essential, IsGhost', cls='Citizen')
npc('TM_NpcHildrun', 'Hildrun', 'OlavatheFeeble', 'Guest', pk=VISITPK, outfit='old', **{**LIVE, 'flags': LIVE['flags'] + ', Female'})
npc('TM_NpcHrodgir', 'Hrodgir Tallow-Hand', 'TreasCorpseBeggarNordMaleOld', 'Guest', pk=OLDPK, outfit='robe', **LIVE)
KETIL = 'dunEldergleamPilgrimNordM'; VERO = 'EncVigilantOfStendarr03NordF'; VESNA = 'EncBandit01MissileNordF'
npc('TM_NpcKetilJob', 'Ketil', KETIL, 'Guest', pk=SWEEPPK, outfit='ketil', **LIVE)
npc('TM_NpcVeroCaller', 'Captain Vero', VERO, 'Guest', pk=CALLPK, outfit='vero', **{**LIVE, 'flags': LIVE['flags'] + ', Female'}); npc('TM_NpcVesnaCaller', 'Vesna', VESNA, 'Guest', pk=CALLPK, outfit='rag2', **{**LIVE, 'flags': LIVE['flags'] + ', Female'})
R_ = dict(faction='TM_RaiderFaction'); G = dict(cls='Citizen', ai=KIND_AI)
npc('TM_Rulf', 'Rulf', 'EncBandit01Melee2HNordM', 'Amateur', [W('IronWarAxe')], outfit='rag', **R_)
npc('TM_Amateur1', 'Tomb Robber', 'EncBandit01Melee1HNordM', 'Amateur', [W('IronSword')], outfit='rag', **R_); npc('TM_Amateur2', 'Tomb Robber', 'EncBandit01Melee1HImperialF', 'Amateur', [W('IronMace')], outfit='rag2', **{**R_, 'flags': 'Female'}); npc('TM_Amateur3', 'Tomb Robber', 'EncBandit01MissileImperialM', 'Amateur', [W('IronDagger')], outfit='rag', **R_)
npc('TM_Ketil', 'Ketil', KETIL, 'Ketil', [W('IronDagger')], outfit='ketil', **{**R_, 'flags': 'Unique, Essential', 'ai': dict(Aggression='Unaggressive', Confidence='Cowardly', Assistance='HelpsNobody')})
npc('TM_Vesna', 'Vesna', VESNA, 'Vesna', [W('SteelSword'), W('IronDagger')], outfit='rag2', **{**R_, 'flags': 'Unique, Female', 'style': 'csHumanMeleeLvl3'})
npc('TM_Pro1', 'Grave Broker', 'EncBandit01Melee1HRedguardM', 'Pro', [W('SteelSword')], outfit='pro', **{**R_, 'style': 'csHumanMeleeLvl3'}); npc('TM_Pro2', 'Grave Broker', 'EncBandit01Melee1HRedguardF', 'Pro', [W('SteelWarAxe')], outfit='pro', **{**R_, 'style': 'csHumanMeleeLvl3', 'flags': 'Female'})
npc('TM_Pro3', 'Grave Broker', 'EncBandit01MissileNordM', 'Pro', [W('HuntingBow'), (V('Ammunition', 'IronArrow'), 60), W('IronDagger')], outfit='pro', **{**R_, 'cls': 'EncClassBanditMissile', 'style': 'csHumanMissile'})
npc('TM_Aldous', 'Brother Aldous', 'EncVigilantOfStendarr01NordM02', 'Aldous', pk=RAID, outfit='priest', **{**R_, 'flags': 'Unique', 'ai': KIND_AI, 'cls': 'Citizen'})
for i, (fc, w) in enumerate((('EncVigilantOfStendarr01NordM01', 'IronMace'), ('EncVigilantOfStendarr01NordF', 'SteelSword'), ('EncVigilantOfStendarr01NordM03', 'IronMace'), ('EncVigilantOfStendarr01RedguardM' if 'EncVigilantOfStendarr01RedguardM' in FK['Npc'] else 'EncVigilantOfStendarr01NordM04', 'SteelSword'))): npc(f'TM_Temple{i + 1}', 'Temple Guard', fc, 'Temple', [W(w)], outfit='temple', **{**R_, 'style': 'csHumanMeleeLvl2', 'flags': 'Female' if fc.endswith('F') else ''})
for i, (fc, w) in enumerate((('EncBandit01Melee1HTankNordM', 'SteelSword'), ('EncBandit01Melee1HTankImperialM', 'SteelWarAxe'), ('EncBandit01Melee1HTankNordF', 'SteelSword'), ('EncBandit01Melee2HBerserkNordM', 'IronGreatsword'))): npc(f'TM_Merc{i + 1}', 'Hired Blade', fc, 'Merc', [W(w)], outfit='merc', **{**R_, 'style': 'csHumanMeleeLvl4', 'flags': 'Female' if fc.endswith('F') else ''})
npc('TM_Vero', 'Captain Vero', VERO, 'Vero', [W('SteelSword')], outfit='vero', **{**R_, 'flags': 'Unique, Female', 'style': 'csHumanBoss1H'})
for i in (1, 2, 3): npc(f'TM_Rival{i}', 'Hired Blade', ('EncBandit01Melee1HTankRedguardM', 'EncBandit01Melee1HTankImperialF', 'EncBandit01Melee2HNordM')[i - 1], 'Merc', [W(('SteelSword', 'SteelWarAxe', 'IronGreatsword')[i - 1])], outfit='merc', faction='TM_RivalFaction', style='csHumanMeleeLvl4', flags='Female' if i == 2 else '')
npc('TM_Goat1', 'Somebody\'s Goat', 'EncGoatDomestic', 'Guest', **G); npc('TM_Bard1', 'Travelling Bard', 'EncBandit01MissileWoodElfM', 'Guest', outfit='bard', **G); npc('TM_Tax1', 'Assessor, the Pale', 'EncBandit01MagicBretonM', 'Guest', outfit='tax', **G); npc('TM_Lost1', 'Lost Traveler', 'EncBandit01MagicNordM', 'Guest', outfit='lost', **G)

HS.people(globals()); annex.call('people', globals())

# ---------------------------------------------------------------- nights, as flat tables
CAST = TUNE['cast']; cast = []; start = []; size = []
for w in TUNE['waves']:
    start.append(len(cast)); size.append(len(w))
    for who, kind, nerve, greed, gap, torch in w: cast.append((who, CAST[kind] if isinstance(kind, str) else kind, nerve, greed, gap, torch))
assert max(size) <= 6

# ---------------------------------------------------------------- voices
rec('VoiceType', 'TM_VoxReal', {})  # the folder of the voices made on his PC (tools/voice.py), whoever speaks. Nothing of ours is in it
rec('VoiceType', 'TM_VoxAldous', {}); rec('VoiceType', 'TM_VoxVero', {'Flags': 'Female'}); rec('VoiceType', 'TM_VoxHildrun', {'Flags': 'Female'}); rec('VoiceType', 'TM_VoxHrodgir', {})
VOX = ('Aldous', 'Vero', 'Hildrun', 'Hrodgir')
for v, n in zip(VOX, T.SPEAKERS): rec('TalkingActivator', f'TM_Voice{v}', {**look('mouth'), 'Name': n, 'Voice': f'TM_Vox{v}', 'PNAM': 0, 'FNAM': 0})
LINES, LINEBY, LINETEXT, VOICED = [], [], [], []
for i in range(20):
    who, text, secs = T.LINES.get(i, T.LINES[2]); tid = 'TMSay' + (VOX[who] + 'XXXXXXX')[:7] + f'{i:03d}'; assert len(tid) == 15
    rec('DialogTopic', tid, {'Quest': VOICE, 'Priority': 50, 'Category': 'Topic', 'Subtype': 'Custom'})
    rec('DialogResponses', f'~{tid}', {'Flags': {'ResetHours': 0}, 'FavorLevel': 'None', 'Responses': [{'Emotion': 'Neutral', 'EmotionValue': 50, 'ResponseNumber': 1, 'Text': text, 'ScriptNotes': '', 'Edits': '', 'Flags': 0}]}, topic=tid)
    LINES.append(tid); LINEBY.append(who); LINETEXT.append(f'{T.SPEAKERS[who]}: {text}'); VOICED.append((f'~{tid}', f'TM_Vox{VOX[who]}', tid, secs))

HS.voices(globals()); annex.call('voices', globals())

# ---------------------------------------------------------------- the quests
AL = {}  # alias name -> quest#id
rec('FormList', 'TM_Kit', {'Items': sorted({x['Item']['Item'] for r in REC if r['t'] == 'Npc' for x in r['f'].get('Items', [])} | {x for r in REC if r['t'] == 'Outfit' for x in r['f']['Items']} | {r['f']['DefaultOutfit'] for r in REC if r['t'] == 'Npc'} & set())})  # everything anybody here owns
def alias(q, n, name, ref=None, scripts=(), flags='AllowReuseInQuest, AllowReserved'):
    AL[name] = f'{q}#{n}'; ATTACHED.setdefault(f'{q}#{n}', []).extend(s['Name'] for s in scripts)
    a = {'ID': n, 'Type': 'Reference', 'Name': name, 'Flags': flags + ('' if ref else ', Optional'), **({'ForcedReference': ref} if ref else {})}
    return a, {'Property': {'$': 'ScriptObjectProperty', 'Name': '', 'Flags': 'Edited', 'Object': q, 'Alias': n}, 'Version': 5, 'ObjectFormat': 2, 'Scripts': list(scripts)}
def quest(id, name, scripts, aliases=(), flags='StartGameEnabled', **k):
    al = list(aliases); return rec('Quest', id, {'Name': name, 'Flags': flags, 'Priority': 60, 'NextAliasID': len(al), **({'Aliases': [a for a, _ in al]} if al else {}), 'VirtualMachineAdapter': vmad(id, *scripts, cls='QuestAdapter', ExtraBindDataVersion=2, FileName='', Aliases=[b for _, b in al if b['Scripts']]), **k})
RAIDERS = [f'{NIGHT}#{i}' for i in range(6)]; STAFFA = [f'{NIGHT}#{6 + i}' for i in range(7)]; LORDA, VISITA, OLDA = (f'{NIGHT}#{i}' for i in (13, 14, 15)); SWEEPA, CALL0, CALL1 = (f'{EXTRAS}#{i}' for i in range(3))
SOCK = [f'TM_Sock{i}' for i in range(1, 6)]; CAND = [f'TM_C{i}' for i in range(1, 10)]; cx = [float(L.CANDLES[i][0]) for i in range(1, 10)]; cy = [float(L.CANDLES[i][1]) for i in range(1, 10)]; cz = [float(L.CANDLES[i][3]) for i in range(1, 10)]
EVERY = [r['id'] for r in L.REFS if r['id'] and not r.get('wing') and not r.get('north') and (r['id'].startswith(('TM_Sock', 'TM_Door', 'TM_Bai', 'TM_Lid')) or re.fullmatch(r'TM_C\d(_Lit|_Dark|_Flame|_Light|_Stand)?', r['id']) or r['id'] in ('TM_Slab', 'TM_Exit', 'TM_Arrive', 'TM_NookWake', 'TM_WagesBox', 'TM_BellRef', 'TM_LordHome', 'TM_LordIn'))]; assert len(EVERY) < 120, len(EVERY)
home = [f'TM_Part{i}_Home' for i in range(1, 6)] + ['TM_SkullLoose', 'TM_CupHome', 'TM_CupHome']
com = dict(Main=MAIN, Night=NIGHT)
quest(MAIN, 'Who Lights the Candles', [
    script('TM_Main', PlayerRef=PLAYER, Kit='TM_Kit', Night=NIGHT, Things=THINGS, Hands=HANDS, Walk=WALK, Health=MAIN, Voice=VOICE, Scenes=MAIN, Extras=EXTRAS, Candles=CAND, CandleX=cx, CandleY=cy, CandleZ=cz, Barrow='TM_Barrow', Letter='TM_Letter', WardensCandle='TM_WardensCandle', WICourier=V('Quest', 'WICourier'), MQ101=V('Quest', 'MQ101'),
        SettledPlaces=SKY('Keyword', 'LocTypeCity', 'LocTypeTown', 'LocTypeSettlement', 'LocTypeInn', 'LocTypeHabitation'), NoLeaving=[V('Location', x) for x in TUNE['no_leaving']], JailKeyword=V('Keyword', 'LocTypeJail'), WishMenu='TM_WishMenu', ReturnSpot='TM_ReturnSpot', Arrive='TM_Arrive', DoorL='TM_DoorL', DoorR='TM_DoorR', DoorBlock='TM_DoorBlock', WindShut='TM_Wind', WindOpen='TM_WindOpen', DoorSpot='TM_DoorSound',
        DoorOpenSound=S('door_open'), DoorShutSound=S('door_shut'), CupShown='TM_CupShown', BowlShown='TM_BowlShown', Flowers='TM_FlowersRef', VisitNote='TM_VisitNote', WagesBox='TM_WagesBox', HatStore='TM_HatStore', JournalSpot='TM_JournalSpot', SecondCandle='TM_SecondCandle', Blades=[f'TM_NineDayRef{i}' for i in range(3)], LanternLights=[f'TM_LanternLight{i}' for i in range(3)], Lanterns=[f'TM_Lantern{i}' for i in range(3)],
        RackHats=[f'TM_RackHat{i}' for i in range(3)], Breaths=[f'TM_Breath{i}' for i in (1, 2, 3)], Tones=[f'TM_RoomTone{i}' for i in (1, 2, 3)], Ledgers=[f'TM_LedgerRef{i}' for i in range(16)], Tablets=[f'TM_TabletRef{i}' for i in range(3)], Gold=V('MiscItem', 'Gold001'), Soup=V('Ingestible', 'FoodVegetableSoup'), Sweetroll=V('Ingestible', 'FoodSweetroll'), OfferSpot='TM_OfferSpot',
        JournalOne=T.J1, JournalTwo=T.J2, JournalThree=T.J3, JournalFour='TM_J4', KetilLetter='TM_KetilLetter', SignText='TM_SignText', GoatText='TM_GoatText', SlabText='TM_SlabText', KettleMenu='TM_KettleMenu', HatMenu='TM_HatMenu', GiveCandleMenu='TM_GiveCandleMenu', AwakeFaction='TM_AwakeFaction', HatSpells=['TM_Hat_iron', 'TM_Hat_fur', 'TM_Hat_straw'], Courtesy='TM_Courtesy',
        KwHelmet=V('Keyword', 'ArmorHelmet'), KwHat=V('Keyword', 'ClothingHead'), KwHeavy=V('Keyword', 'ArmorHeavy'), StageG='TM_StageG', Stillness='TM_Stillness', SndTorchOut=S('torch_out'), SndYelp=S('scramble'), SndCreak=S('creak'), SndGutter=S('gutter'), SndCup=S('cup'), SndPour=S('pour'), SndHang=S('hang'), SndSigh=S('sigh')),
    script('TM_Health', **com, Walk=WALK, PlayerRef=PLAYER, Everything=EVERY), script('TM_OStim', Night=NIGHT, PlayerRef=PLAYER, Present='TM_OStimHere', NookBed='TM_Bed')],
    [alias(MAIN, 0, 'Warden', PLAYER, [script('TM_PlayerAlias', **com, WardensCandle='TM_WardensCandle')])], Type='SideQuest',
    Stages=[{'Index': s, **({'LogEntries': [{'Entry': t, **({'Flags': 'CompleteQuest'} if s == 100 else {})}]})} for s, t in T.JOURNAL.items()], Objectives=[{'Index': i, 'DisplayText': t} for i, t in T.OBJECTIVES.items()])
people = [alias(NIGHT, i, f'Raider{i}', None, [script('TM_Raider', **com, Slot=i, PlayerRef=PLAYER)], 'AllowReuseInQuest, AllowDead, AllowDisabled, AllowReserved, AllowDestroyed') for i in range(6)]
wake = ['wake', 'bones_up', 'wake', 'wake', 'wake_sigga', 'wake', 'wake']
for i, (n, d) in enumerate(L.STAFF.items()):
    cn = next(c for c, who in L.SLEEPS_BY.items() if n in who); people.append(alias(NIGHT, 6 + i, n, f'TM_{n}', [script('TM_Sleeper', **com, PlayerRef=PLAYER, Who=i, CandleNumber=cn, Body=f'TM_Npc{n}', SleepSpot=f'TM_{n}_sleep', FrontSpot=f'TM_{n}_front', GuardSpot=f'TM_{n}_guard', DiceSpot=f'TM_{n}_dice' if n in L.DICE else f'TM_{n}_front', BowSpot='TM_BowFar',
        Partner={2: STAFFA[3], 3: STAFFA[2]}.get(i), WakeDelay=TUNE['wake_delay'][i], Leash=TUNE['leash'][i], WakeSound=S(wake[i]), RestSound=S('rest'), FallSound=S('bones_down'), RiseSound=S('bones_up'), BonePile='TM_BonePile')], 'AllowReuseInQuest, AllowDead, AllowDisabled, AllowReserved'))
sx, sy, sz = 0., 4427., 0.
people.append(alias(NIGHT, 13, 'Hakkeld', 'TM_Hakkeld', [script('TM_Lord', **com, PlayerRef=PLAYER, Slab='TM_Slab', HomeSpot='TM_LordHome', InSpot='TM_LordIn', Spots=[f'TM_C{i}_Lord' for i in range(1, 8)], SlabShutX=sx, SlabOpenX=186., SlabY=sy, SlabZ=sz, SlabAngle=180., StepSound=S('lord_step'), SighSound=S('lord_sigh'), SlabSound=S('lid_shut'), WindupSound=S('lord_windup'), SwingSound=S('lord_swing'), SwingIdle=V('IdleAnimation', 'DraugrGSChop'))], 'AllowReuseInQuest, AllowDisabled, AllowReserved'))
people.append(alias(NIGHT, 14, 'Hildrun', 'TM_Hildrun', [script('TM_Visitor', **com, PlayerRef=PLAYER, StartSpot='TM_Spawn0', HallSpot='TM_VisitHall', NicheSpot='TM_VisitNiche', ExitSpot='TM_Exit', NicheLook='TM_Sigga_sleep', BowHead=V('IdleAnimation', 'IdleBowHeadAtGrave_01'), StickSound=S('stick'), SetDown=S('cup'))], 'AllowReuseInQuest, AllowDisabled, AllowReserved'))
people.append(alias(NIGHT, 15, 'Hrodgir', 'TM_Hrodgir', [script('TM_OldMan', **com, PlayerRef=PLAYER, SitSpot='TM_HrodgirSit', ExitSpot='TM_Exit', Blanket='TM_Blanket', NamePlate='TM_NamePlate', BlankPlate='TM_BlankPlaque', Tidied=['TM_Tidy1', 'TM_Tidy2', 'TM_Tidy3'], RestSound=S('old_sigh'))], 'AllowReuseInQuest, AllowDisabled, AllowReserved'))
quest(NIGHT, 'Tallowmound: the night', [script('TM_Night', Main=MAIN, PlayerRef=PLAYER, Raiders=RAIDERS, Staff=STAFFA, Sockets=SOCK, Lord=LORDA, Visitor=VISITA, OldMan=OLDA, Ways=WAYS, BaitSpots=[f'TM_BaitSpot{i}' for i in range(3)], LidSpots=[f'TM_LidSpot{i}' for i in range(3)], CandleSpots=[f'TM_C{i}_Stand' for i in range(1, 8)], Spawns=[f'TM_Spawn{i}' for i in range(6)], ExitSpot='TM_Exit',
    NookWake='TM_NookWake', GalleryDoor='TM_GalleryDoor', BellSpot='TM_BellSpot', SlabSpot='TM_SlabSound', VoiceSpot='TM_VoiceSpot', RaiderFaction='TM_RaiderFaction', Torch=V('Light', 'Torch01'), NightSkin='TM_NightSkin', GutterFade='TM_GutterFade', Cast=[c[0] for c in cast], CastKind=[c[1] for c in cast], CastNerve=[c[2] for c in cast], CastGreed=[c[3] for c in cast], CastGap=[c[4] for c in cast], CastTorch=[c[5] for c in cast],
    WaveStart=start, WaveSize=size, CandleWay=TUNE['candle_way'], SocketWay=TUNE['socket_way'], **{k: TUNE[k] for k in ('GutterAt', 'LidNeeds', 'RaidLimit', 'DarkGrace')}, BellSound=S('bell'), LidScrape=S('lid_scrape'), LongScrape=S('lid_open'), FarStep=S('lord_step'), DraughtSound=S('draught'))], people)
quest(HANDS, 'Tallowmound: hands', [script('TM_Hands', **com, PlayerRef=PLAYER, WardensCandle='TM_WardensCandle', Items=ITEMS)])
quest(WALK, 'Tallowmound: walking', [script('TM_Walk', Main=MAIN, PlayerRef=PLAYER, WalkFade='TM_WalkFade', WalkSound=S('walk'))])
quest(THINGS, 'Tallowmound: things', [script('TM_Things', **com, PlayerRef=PLAYER, Items=ITEMS, Homes=home, Sockets=SOCK, PlinthSpot='TM_SkullSet', CupSpot='TM_CupSet', BowlSpot='TM_BowlSet', SkullShown='TM_SkullShown', CupShown='TM_CupShown', BowlShown='TM_BowlShown', PartMenu='TM_PartMenu', SetDownSound=S('cup'))])
quest(VOICE, 'Tallowmound: voices', [script('TM_Voice', Real='TM_VoxReal', Speakers=[f'TM_Mouth{v}' for v in VOX], Lines=LINES, LineBy=LINEBY, LineText=LINETEXT, Asides=T.ASIDES, Hints=[f'TM_Hint{i if i in T.HINTS else 3}' for i in range(10)])])
call = lambda w: script('TM_Caller', **com, Other=CALL1 if w == 0 else None, PlayerRef=PLAYER, Which=w, WaitSpot='TM_CallerWait', NookSpot='TM_NookSpot', NookStand='TM_NookStand', Talk=[f'TM_Caller{w}_{i}' for i in range(3)], Better=[0 if T.TALK[w][i][2] == 0 else 1 for i in range(3)], Drink=f'TM_CallerDrink{w}', Willing='TM_CallerWilling', Parting=f'TM_CallerPart{w}', Gift='TM_CallerGift0' if w == 0 else 'TM_CallerGift1')
quest(EXTRAS, 'Tallowmound: everything else', [script('TM_Extras', **com, Sweeper=SWEEPA, Caller=CALL0, PlayerRef=PLAYER, DiceSets=['TM_Dice1', 'TM_Dice2', 'TM_DiceCup', 'TM_Winnings', 'TM_Winnings2'], DiceSound=S('dice'), DiceSpot='TM_DiceSound', Notes=['TM_NoteGoat', 'TM_NoteBard', 'TM_NoteTax', 'TM_NoteLost', 'TM_NoteNobody'] + T.REG, GoatSound=S('goat'), DraughtSigh=S('lord_sigh'), SlabSpot='TM_SlabSound', Slippers='TM_SlippersItem',
    CryptKeyword=V('Keyword', 'LocTypeDraugrCrypt'), GossipMark='TM_GossipMark', GossipCandle='TM_GossipCandle', Home='TM_Location')], [
    alias(EXTRAS, 0, 'Sweeper', 'TM_KetilJob', [script('TM_Sweeper', **com, PlayerRef=PLAYER, Spots=['TM_Sweep1', 'TM_Sweep2', 'TM_Sweep3'], WaitSpot='TM_Sweep1', HireMenu='TM_HireMenu', Remarks=[f'TM_Ketil{i}' for i in range(len(T.KETIL))], SweepIdle=V('IdleAnimation', 'IdleLooseSweepingStart'))], 'AllowReuseInQuest, AllowDisabled, AllowReserved'),
    alias(EXTRAS, 1, 'CallerVero', 'TM_VeroCaller', [call(0)], 'AllowReuseInQuest, AllowDisabled, AllowReserved'), alias(EXTRAS, 2, 'CallerVesna', 'TM_VesnaCaller', [call(1)], 'AllowReuseInQuest, AllowDisabled, AllowReserved')])
quest('TM_Debug', 'Tallowmound: bug report', [script('TM_GiveDebug', PlayerRef=PLAYER, Power='TM_DebugPower')], flags='AllowRepeatedStages'); quest('TM_Start', 'Tallowmound: letter', [script('TM_Start', Main=MAIN)], flags='AllowRepeatedStages')

annex.call('quests', globals()); HS.quests(globals())

# ---------------------------------------------------------------- the barrow itself
REFS = []; REFTYPE = {}
def near(n): x, y = L.SOCKETS[n]['c']; return min(range(1, 8), key=lambda i: math.hypot(cx[i - 1] - x, cy[i - 1] - y))
def ref_script(r):
    i = r['id']
    if r.get('candle'): n = r['candle']; return script('TM_Candle', Main=MAIN, Number=n, HeadLit=i + '_Lit', HeadDark=i + '_Dark', Flame=i + '_Flame', LightRef=i + '_Light', Hum=i + '_Hum', StandSpot=i + '_Stand' if n in L.CANDLE_STAND else 'TM_NinthStand', PinchSound=S('pinch'), LightSound=S('light'))
    if i and re.fullmatch(r'TM_C\d_(Lit|Dark)', i): return script('TM_CandleHead', Owner=i[:5])
    if r.get('hp'): return HS.press(globals(), r)
    if r.get('vm'): return r['vm'](globals())  # a later room's own script
    if r.get('socket'):
        n = r['socket']; s = L.SOCKETS[n]; k = f'TM_K{n}_'; gz = {1: 320, 2: 320, 3: 208, 4: 256, 5: 288}[n] - 14
        return script('TM_Socket', **com, Number=n, SetPieces=[f'{k}Set{j}' for j in range(1, 6)], BladeMount=k + 'Mount', Blade=k + 'Blade', SpearPlate=k + 'Plate', Spears=k + 'Spears', Panel=k + 'Panel', Darts=[f'{k}Dart{j}' for j in (1, 2, 3)], DartTargets=[f'{k}Dart{j}{e}' for j in (1, 2, 3) for e in 'AB'], Pool=k + 'Pool', Lamp=k + 'Lamp', Fires=[k + 'Fire1', k + 'Fire2'], Gates=[f'{k}Gate{j + 1}' for j in range(len(s['gates']))],
            NearCandle=f'TM_C{near(n)}', CX=s['c'][0], CY=s['c'][1], HalfX=s['half'][0], HalfY=s['half'][1], LampHigh=s['ceil'] - 150, GateHigh=gz, GateLine=s['gates'][0][1], SeatSound=S('seat'), RearmSound=S('rearm'), BladeWind=S('blade_wind'), BladeSwing=S('blade_swing'), SpearSound=S('spear'), DartWind=S('dart_wind'), DartSound=S('dart'), LampSound=S('lamp'), FireSound=S('fire'), GateDrop=S('gate_drop'), GateLift=S('gate_lift'), DisarmSound=S('disarm'))
def place(id, base, x, y, z=0, h=0, scale=1., on=True, keep=False, actor=False, ax=0, ay=0, **k):
    base = link(base); rid = id or '~' + '_'.join([base.replace(':', ''), *(str(round(v)) for v in (x, y, z)), *([k['sw']] if k.get('below') else [])]); t = 'PlacedNpc' if actor else 'PlacedObject'
    f = {'Base': base, 'Placement': {'Position': [x, y, z], 'Rotation': [math.radians(ax), math.radians(ay), math.radians(h % 360)]}}
    if scale != 1: f['Scale'] = scale
    sc = ref_script(dict(id=id, **k))
    if sc: f['VirtualMachineAdapter'] = vmad(rid, sc)
    if k.get('sw'): f['EnableParent'] = {'Reference': HS.SW_REF(k['sw']), 'Flags': 0}
    fl = [] if on else [0x800]
    if IDS.get(base) in ('Book', 'Weapon', 'Armor', 'MiscItem') or VTYPE.get(base) in ('Book', 'MiscItem', 'Ingestible', 'Ingredient', 'Weapon', 'Armor', 'SoulGem'): fl.append(0x20000000)  # it lies where it was laid until somebody touches it
    assert rid not in REFTYPE, rid; REFTYPE[rid] = (t, base); REFS.append(dict(t=t, id=rid, f=f, flags=fl, persistent=bool(keep)))
for k, v in SHELL.items(): place(None, 'TM_Shell_' + re.sub(r'\W', '', k), *v['pos'], **(dict(sw=v['sw'], on='0' in v['sw']) if 'sw' in v else {}))
for r in L.REFS: place(**r)
WING = [r['id'] if r['id'] else None for r in L.REFS if r.get('wing')]
# rooms and the openings between them: the engine draws the room he is in and what can be seen from there (tools/rooms.py)
import rooms
def marker(id, base, c, size, turn, **k): REFTYPE[id] = ('PlacedObject', base); REFS.append(dict(t='PlacedObject', id=id, flags=[], persistent=True, f={'Base': base, 'Placement': {'Position': [float(v) for v in c], 'Rotation': [0, 0, math.radians(turn)]}, **k}))
for n, b in rooms.ROOMS.items(): h = [(b[i + 1] - b[i]) / 2 for i in (0, 2, 4)]; marker(f'TM_Room_{n}', 'fk:00001F:Skyrim.esm', [(b[i] + b[i + 1]) / 2 for i in (0, 2, 4)], h, 0, BoundHalfExtents=h, Unknown=1, Primitive={'Bounds': [2 * v for v in h], 'Color': [0, 0, 128, 255], 'Unknown': .2, 'Type': 'Box'})
for i, (a, b, k, at, (u0, u1), (z0, z1)) in enumerate(rooms.portals()):
    m = (u0 + u1) / 2; marker(f'TM_Portal{i}', 'fk:000020:Skyrim.esm', (at, m, (z0 + z1) / 2) if k == 0 else (m, at, (z0 + z1) / 2), None, 90 if k == 0 else 0, Primitive={'Bounds': [u1 - u0, 2., z1 - z0], 'Color': [0, 0, 0, 0], 'Unknown': .25, 'Type': 'PortalBox'}, Portals=[{'Origin': f'TM_Room_{a}', 'Destination': f'TM_Room_{b}'}])

nav = json.load(open(ROOT + '/build/navmesh.json')); amb = [round(c * 255) for c in L.AMBIENT]; up = [round(c * 255) for c in L.AMBIENT_UP]; dn = [round(c * 255) for c in L.AMBIENT_DOWN]
CELL = dict(t='Cell', id='TM_Barrow', f={'Name': NAME, 'Flags': 'IsInteriorCell', 'Lighting': {'AmbientColor': amb, 'DirectionalColor': [0, 0, 0], 'FogNearColor': list(L.FOG['near']), 'FogFarColor': list(L.FOG['far']), 'FogNear': L.FOG['a'], 'FogFar': L.FOG['b'], 'FogPower': L.FOG['power'], 'FogMax': L.FOG['most'], 'LightFadeBegin': 5000, 'LightFadeEnd': 6500, 'Inherits': 0,
    'AmbientColors': {**{'Directional' + d: amb for d in ('XPlus', 'XMinus', 'YPlus', 'YMinus')}, 'DirectionalZPlus': dn, 'DirectionalZMinus': up,  # Z-: light on its way down
     'Specular': [0, 0, 0], 'Scale': 1}}, 'ImageSpace': V('ImageSpace', 'DefaultImageSpaceDungeon'), 'Location': 'TM_Location', 'EncounterZone': 'TM_Zone', 'Owner': V('Faction', 'PlayerFaction'), 'AcousticSpace': V('AcousticSpace', 'IntDungeonCatacombsAcousticSpace'), 'Music': V('MusicType', '_NONE')},
    flags=[0x40000], refs=REFS, navmeshes=[dict(id=f"TM_Nav{i}", v=n['v'], t=n['t'], n=n['n']) for i, n in enumerate(nav.values())])
IDS['TM_Barrow'] = 'Cell'

# ---------------------------------------------------------------- does every property point at the right kind of thing?
def bases(s): out = []; 
def lineage(name):
    while name.lower() in SCRIPTS: yield name.lower(); name = SCRIPTS[name.lower()].ext
    yield name.lower()
bad = []
for sc, pn, ty, v in PENDING:
    q, _, a = v.partition('#')
    if ty in SCRIPTS:
        base = REFTYPE.get(q, (None, None))[1]
        ok = any(ty in lineage(n) for n in ATTACHED.get(v, []) + (ATTACHED.get(base, []) if base else [])); kind = list(lineage(ty))[-1]
        ok &= {'referencealias': bool(a), 'quest': not a and IDS.get(q) == 'Quest', 'objectreference': q in REFTYPE}.get(kind, False)
    else:
        if ty == 'locationalias':
            if v not in PLACE_ALIASES: bad.append((sc, pn, ty, v))
            continue
        want = KIND[ty]; got = IDS.get(q) or VTYPE.get(q) or REFTYPE.get(q, (None,))[0] or ('PlacedNpc' if q == PLAYER else None); got = 'Global' if got and got.startswith('Global') else got
        ok = got in ('PlacedObject', 'PlacedNpc') if want == 'ref' else got == 'PlacedNpc' if want == 'actor' else got == want
    if ty == 'objectreference' and q in REFTYPE and not next(r for r in REFS if r['id'] == q)['persistent']: ok = False
    if not ok: bad.append((sc, pn, ty, v))
assert not bad, bad

def main(out):
    json.dump(dict(name=NAME, author='Hrodgir Tallow-Hand (deceased)', description='Who Lights the Candles. A quest for Skyrim VR. Version 3.1.', records=REC, cell=CELL), open(out, 'w'))
    d = json.load(open(out)); d['cell']['refs'] = [r for r in d['cell']['refs'] if not r['id'].startswith(('TM_Room_', 'TM_Portal'))]; json.dump(d, open(out.replace('.json', '-open.json'), 'w'))  # the spare plugin: the same numbers, no rooms, so everything is always drawn
    json.dump(dict(voiced=VOICED, properties=len(PENDING), cast=cast, start=start, size=size, attached=ATTACHED, ids=IDS, reftype={k: list(v) for k, v in REFTYPE.items()}), open(os.path.dirname(out) + '/spec-info.json', 'w'))
    print(f'{len(REC)} records, {len(REFS)} placed, {len(PENDING)} object properties checked')
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else ROOT + '/build/spec.json')
