// Turns build/spec.json into Tallowmound.esp. The JSON uses Mutagen's own field names, so this file knows how to fill
// any record without knowing what any of them mean. Unknown names, unresolved links and wrong types are errors.
using System.Collections;
using System.Drawing;
using System.Globalization;
using System.Reflection;
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Assets;
using Mutagen.Bethesda.Plugins.Binary.Parameters;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;
using Mutagen.Bethesda.Strings;
using Noggog;

CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
if (args[0] == "check") return Check.Run(args[1..]);
var spec = JsonDocument.Parse(File.ReadAllText(args[0])).RootElement; string outDir = args[1], idFile = args[2];
var name = spec.GetProperty("name").GetString(); var key = ModKey.FromFileName(name + ".esp");
var mod = new SkyrimMod(key, SkyrimRelease.SkyrimVR);
mod.ModHeader.Stats.Version = 1.70f; mod.ModHeader.Author = spec.GetProperty("author").GetString(); mod.ModHeader.Description = spec.GetProperty("description").GetString();

// ---- FormIDs are remembered between builds, so an updated plugin never renumbers anything a save knows about
var ids = File.Exists(idFile) ? JsonSerializer.Deserialize<SortedDictionary<string, uint>>(File.ReadAllText(idFile)) : new();
uint next = ids.Count == 0 ? 0x800u : ids.Values.Max() + 1; var used = new HashSet<string>();
FormKey Id(string edid) { if (!used.Add(edid)) throw new Exception("duplicate id " + edid); if (!ids.TryGetValue(edid, out var v)) ids[edid] = v = next++; return new FormKey(key, v); }
var all = new List<(JsonElement e, string id)>();
foreach (var r in spec.GetProperty("records").EnumerateArray()) all.Add((r, r.GetProperty("id").GetString()));
var cellJ = spec.GetProperty("cell"); all.Add((cellJ, cellJ.GetProperty("id").GetString()));
foreach (var r in cellJ.GetProperty("refs").EnumerateArray()) all.Add((r, r.GetProperty("id").GetString()));
foreach (var r in cellJ.GetProperty("navmeshes").EnumerateArray()) all.Add((r, r.GetProperty("id").GetString()));
foreach (var (e, id) in all) Fill.Own[id] = Id(id);

// ---- records
var types = typeof(SkyrimMod).Assembly; var made = new Dictionary<string, SkyrimMajorRecord>();
SkyrimMajorRecord Make(JsonElement e) {
    var id = e.GetProperty("id").GetString(); var t = types.GetType("Mutagen.Bethesda.Skyrim." + e.GetProperty("t").GetString()) ?? throw new Exception("no type " + e.GetProperty("t"));
    var rec = (SkyrimMajorRecord)System.Activator.CreateInstance(t, Fill.Own[id], SkyrimRelease.SkyrimVR); rec.FormVersion = 44;
    if (!id.StartsWith("~")) rec.EditorID = id;
    if (e.TryGetProperty("flags", out var fl)) foreach (var f in fl.EnumerateArray()) rec.MajorRecordFlagsRaw |= f.GetInt32();
    try { Fill.Object(rec, e.GetProperty("f"), id); } catch (Exception x) { throw new Exception(id + ": " + x.Message, x); }
    made[id] = rec; return rec;
}
foreach (var r in spec.GetProperty("records").EnumerateArray()) {
    var rec = Make(r);
    if (rec is DialogResponses info) { ((DialogTopic)made[r.GetProperty("topic").GetString()]).Responses.Add(info); continue; }
    var g = mod.TryGetTopLevelGroup(rec is Mutagen.Bethesda.Skyrim.Global ? typeof(Mutagen.Bethesda.Skyrim.Global) : rec.GetType()) ?? throw new Exception("no group for " + rec.GetType()); g.AddUntyped(rec);
}
// ---- the cell and everything standing in it
var cell = (Cell)Make(cellJ); uint cid = cell.FormKey.ID;
foreach (var r in cellJ.GetProperty("refs").EnumerateArray()) { var p = (IPlaced)Make(r); if (r.GetProperty("persistent").GetBoolean()) { ((SkyrimMajorRecord)p).MajorRecordFlagsRaw |= 0x400; cell.Persistent.Add(p); } else cell.Temporary.Add(p); }
foreach (var r in cellJ.GetProperty("navmeshes").EnumerateArray()) cell.NavigationMeshes.Add(Nav.Mesh(r, cell, SkyrimRelease.SkyrimVR));
var sub = new CellSubBlock { BlockNumber = (int)(cid / 10 % 10), GroupType = GroupTypeEnum.InteriorCellSubBlock }; sub.Cells.Add(cell);
var blk = new CellBlock { BlockNumber = (int)(cid % 10), GroupType = GroupTypeEnum.InteriorCellBlock }; blk.SubBlocks.Add(sub); mod.Cells.Records.Add(blk);
mod.NavigationMeshInfoMaps.Add(Nav.Map(cell, key));

Directory.CreateDirectory(outDir); var path = Path.Combine(outDir, name + ".esp");
mod.WriteToBinary(path, Writing.How(key));
foreach (var gone in ids.Keys.Where(k => !used.Contains(k)).ToList()) ids.Remove(gone);
File.WriteAllText(idFile, JsonSerializer.Serialize(ids, new JsonSerializerOptions { WriteIndented = true }));

// ---- quests that start with the game must be listed in a .seq file
using (var back = SkyrimMod.Create(SkyrimRelease.SkyrimVR).FromPath(path).Construct()) {
    uint mi = (uint)back.ModHeader.MasterReferences.Count; Directory.CreateDirectory(Path.Combine(outDir, "Seq"));
    var seq = back.Quests.Where(q => q.Flags.HasFlag(Quest.Flag.StartGameEnabled)).Select(q => q.FormKey.ID | mi << 24).OrderBy(x => x).ToArray();
    File.WriteAllBytes(Path.Combine(outDir, "Seq", name + ".seq"), seq.SelectMany(BitConverter.GetBytes).ToArray());
    Console.WriteLine($"{path}: {back.EnumerateMajorRecords().Count()} records, masters {string.Join(", ", back.ModHeader.MasterReferences.Select(m => m.Master))}, {seq.Length} start-enabled quests");
}
return 0;

static class Writing { public static BinaryWriteParameters How(ModKey key) => new BinaryWriteParameters { ModKey = ModKeyOption.CorrectToPath, FormIDUniqueness = FormIDUniquenessOption.Iterate, NextFormID = NextFormIDOption.Iterate, MastersListOrdering = new MastersListOrderingByLoadOrder(new ModKey[] { "Skyrim.esm", "Update.esm", "Dawnguard.esm", "HearthFires.esm", "Dragonborn.esm", key }), MinimumFormID = AMinimumFormIdOption.Force(true) }; }

static class Fill {
    public static readonly Dictionary<string, FormKey> Own = new();
    static readonly Assembly Asm = typeof(SkyrimMod).Assembly;
    public static FormKey Link(string s) {
        if (s.StartsWith("fk:")) { var p = s.Split(':'); return new FormKey(ModKey.FromFileName(p[2]), Convert.ToUInt32(p[1], 16)); }
        return Own.TryGetValue(s, out var k) ? k : throw new Exception("unresolved link " + s);
    }
    public static void Object(object o, JsonElement j, string at) {
        foreach (var p in j.EnumerateObject()) {
            if (p.Name == "$") continue; var where = at + "." + p.Name;
            var pi = o.GetType().GetProperty(p.Name, BindingFlags.Public | BindingFlags.Instance | BindingFlags.FlattenHierarchy) ?? throw new Exception("no field " + where + " on " + o.GetType().Name);
            try { Set(o, pi, p.Value, where); } catch (Exception x) when (x is not Bad) { throw new Bad(where + ": " + (x.InnerException ?? x).Message); }
        }
    }
    class Bad : Exception { public Bad(string m) : base(m) { } }
    static void Set(object o, PropertyInfo pi, JsonElement v, string at) {
        var t = pi.PropertyType; var cur = pi.GetValue(o);
        if (typeof(IFormLinkGetter).IsAssignableFrom(t) && v.ValueKind == JsonValueKind.String) { ((dynamic)cur).SetTo(Link(v.GetString())); return; }
        if (t.Name.StartsWith("FormLinkOrIndex") || t.Name.StartsWith("IFormLinkOrIndex")) { ((dynamic)cur).Link.SetTo(Link(v.GetString())); return; }
        if (cur is IDictionary d && v.ValueKind == JsonValueKind.Object) { var a = t.GetGenericArguments(); foreach (var e in v.EnumerateObject()) d[Convert.ChangeType(e.Name, a[0])] = Value(a[1], e.Value, at); return; }
        if (t.IsGenericType && t.Name.StartsWith("IDictionary")) { var a = t.GetGenericArguments(); foreach (var e in v.EnumerateObject()) ((dynamic)cur)[(dynamic)(a[0].IsEnum ? Enum.Parse(a[0], e.Name) : Convert.ChangeType(e.Name, a[0]))] = (dynamic)Value(a[1], e.Value, at); return; }
        if (v.ValueKind == JsonValueKind.Array && t.IsGenericType && t.Name.Contains("List")) {
            var et = t.GetGenericArguments()[0]; if (cur == null) { cur = System.Activator.CreateInstance(typeof(ExtendedList<>).MakeGenericType(et)); pi.SetValue(o, cur); }
            foreach (var e in v.EnumerateArray()) ((IList)cur).Add(Value(et, e, at)); return;
        }
        if (v.ValueKind == JsonValueKind.Object && cur != null && !t.IsValueType && !v.TryGetProperty("$", out _) && !t.Name.Contains("Gendered")) { Object(cur, v, at); return; }
        pi.SetValue(o, Value(t, v, at));
    }
    static object Value(Type t, JsonElement v, string at) {
        t = Nullable.GetUnderlyingType(t) ?? t;
        if (v.ValueKind == JsonValueKind.Null) return null;
        if (typeof(IFormLinkGetter).IsAssignableFrom(t)) { var g = t.GetGenericArguments()[0]; return System.Activator.CreateInstance((t.Name.Contains("Nullable") ? typeof(FormLinkNullable<>) : typeof(FormLink<>)).MakeGenericType(g), Link(v.GetString())); }
        if (t.IsEnum) return v.ValueKind == JsonValueKind.Number ? Enum.ToObject(t, v.GetInt64()) : Enum.Parse(t, v.GetString());
        if (t == typeof(string)) return v.GetString();
        if (t == typeof(TranslatedString) || t.Name.Contains("TranslatedString")) return new TranslatedString(Language.English, v.GetString());
        if (t == typeof(bool)) return v.GetBoolean();
        if (t == typeof(float)) return v.GetSingle();
        if (t == typeof(Percent)) return new Percent(v.GetDouble());
        if (t == typeof(Color)) { var c = v.EnumerateArray().Select(x => x.GetInt32()).ToArray(); return Color.FromArgb(c.Length > 3 ? c[3] : 0, c[0], c[1], c[2]); }
        if (t == typeof(P3Float)) { var c = v.EnumerateArray().Select(x => x.GetSingle()).ToArray(); return new P3Float(c[0], c[1], c[2]); }
        if (t == typeof(P3Int16)) { var c = v.EnumerateArray().Select(x => (short)x.GetInt32()).ToArray(); return new P3Int16(c[0], c[1], c[2]); }
        if (t == typeof(MemorySlice<byte>) || t == typeof(ReadOnlyMemorySlice<byte>)) return new MemorySlice<byte>(Convert.FromHexString(v.GetString()));
        if (t.IsPrimitive) return Convert.ChangeType(v.GetDouble(), t);
        if (t.Name.Contains("AssetLink")) { var g = t.GetGenericArguments()[0]; return System.Activator.CreateInstance(typeof(AssetLink<>).MakeGenericType(g), v.GetString()); }
        if (t.Name.Contains("Gendered")) { var g = t.GetGenericArguments()[0]; return System.Activator.CreateInstance(typeof(GenderedItem<>).MakeGenericType(g), Value(g, v.GetProperty("Male"), at), Value(g, v.GetProperty("Female"), at)); }
        var ct = v.TryGetProperty("$", out var tn) ? Asm.GetType("Mutagen.Bethesda.Skyrim." + tn.GetString()) ?? throw new Exception("no type " + tn) : t;
        if (ct.IsInterface) ct = Asm.GetType(ct.Namespace + "." + ct.Name[1..]) ?? throw new Exception("no class for " + ct);
        if (ct == typeof(MagicEffectArchetype)) { var m = new MagicEffectArchetype(Enum.Parse<MagicEffectArchetype.TypeEnum>(v.GetProperty("Type").GetString())); if (v.TryGetProperty("ActorValue", out var av)) m.ActorValue = Enum.Parse<ActorValue>(av.GetString()); return m; }
        var o = System.Activator.CreateInstance(ct); Object(o, v, at); return o;
    }
}

static class Nav {
    public static NavigationMesh Mesh(JsonElement j, Cell cell, SkyrimRelease rel) {
        var nm = new NavigationMesh(Fill.Own[j.GetProperty("id").GetString()], rel) { FormVersion = 44 }; nm.MajorRecordFlagsRaw |= 0x40000;
        var v = j.GetProperty("v").EnumerateArray().Select(p => { var c = p.EnumerateArray().Select(x => x.GetSingle()).ToArray(); return new P3Float(c[0], c[1], c[2]); }).ToArray();
        var t = j.GetProperty("t").EnumerateArray().Select(p => p.EnumerateArray().Select(x => x.GetInt16()).ToArray()).ToArray();
        var n = j.GetProperty("n").EnumerateArray().Select(p => p.EnumerateArray().Select(x => x.GetInt16()).ToArray()).ToArray();
        var g = new NavigationMeshData { NavmeshVersion = 12, CrcHash = 0xA5E9A03C };
        var par = new CellNavmeshParent(); par.UnusedWorldspaceParent.SetTo(FormKey.Null); par.Parent.SetTo(cell.FormKey); g.Parent = par;
        g.Vertices.AddRange(v);
        for (int i = 0; i < t.Length; i++) g.Triangles.Add(new NavmeshTriangle { Vertices = new P3Int16(t[i][0], t[i][1], t[i][2]), EdgeLink_0_1 = n[i][0], EdgeLink_1_2 = n[i][1], EdgeLink_2_0 = n[i][2], Flags = NavmeshTriangle.Flag.Found });
        var min = new P3Float(v.Min(p => p.X), v.Min(p => p.Y), v.Min(p => p.Z)); var max = new P3Float(v.Max(p => p.X), v.Max(p => p.Y), v.Max(p => p.Z));
        int div = Math.Clamp((int)Math.Ceiling(Math.Max(max.X - min.X, max.Y - min.Y) / 512), 1, 12); float dx = (max.X - min.X) / div, dy = (max.Y - min.Y) / div;
        g.NavmeshGridDivisor = (uint)div; g.MaxDistanceX = dx; g.MaxDistanceY = dy; g.Min = min; g.Max = max;
        using var ms = new MemoryStream(); using var w = new BinaryWriter(ms);
        for (int gy = 0; gy < div; gy++) for (int gx = 0; gx < div; gx++) {
            float x0 = min.X + gx * dx, x1 = x0 + dx, y0 = min.Y + gy * dy, y1 = y0 + dy;
            var hit = Enumerable.Range(0, t.Length).Where(i => { var p = t[i].Select(k => v[k]).ToArray(); return p.Max(q => q.X) >= x0 && p.Min(q => q.X) <= x1 && p.Max(q => q.Y) >= y0 && p.Min(q => q.Y) <= y1; }).ToArray();
            w.Write((uint)hit.Length); foreach (var i in hit) w.Write((short)i);
        }
        g.NavmeshGrid = new MemorySlice<byte>(ms.ToArray()); nm.Data = g; return nm;
    }
    public static NavigationMeshInfoMap Map(Cell cell, ModKey key) {
        // NAVI is one shared record; the engine merges each plugin's own entries at load. This holds ours and nothing else.
        var map = new NavigationMeshInfoMap(new FormKey("Skyrim.esm", 0x012FB4), SkyrimRelease.SkyrimVR) { FormVersion = 44, NavMeshVersion = 12 };
        foreach (var nm in cell.NavigationMeshes) {
            var d = nm.Data; var c = d.Triangles.Select(t => (d.Vertices[t.Vertices.X], d.Vertices[t.Vertices.Y], d.Vertices[t.Vertices.Z])).Aggregate(new P3Float(0, 0, 0), (a, t) => new P3Float(a.X + (t.Item1.X + t.Item2.X + t.Item3.X) / 3, a.Y + (t.Item1.Y + t.Item2.Y + t.Item3.Y) / 3, a.Z + (t.Item1.Z + t.Item2.Z + t.Item3.Z) / 3)); int k = d.Triangles.Count;
            var i = new NavigationMapInfo { Unknown = 0, Point = new P3Float(c.X / k, c.Y / k, c.Z / k), PreferredMergesFlag = 0, Unknown2 = -1511415748 }; i.NavigationMesh.SetTo(nm.FormKey);
            var pc = new NavigationMapInfoCellParent { Unused = 0 }; pc.ParentCell.SetTo(cell.FormKey); i.Parent = pc; map.MapInfos.Add(i);
        }
        return map;
    }
}
