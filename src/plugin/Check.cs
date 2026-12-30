// Reads a finished plugin back and prints everything the Python checks need to know about it.
using System.Text.Json;
using Mutagen.Bethesda;
using Mutagen.Bethesda.Plugins;
using Mutagen.Bethesda.Plugins.Records;
using Mutagen.Bethesda.Skyrim;

static class Check {
    public static int Run(string[] a) {
        using var m = SkyrimMod.Create(SkyrimRelease.SkyrimVR).FromPath(a[0]).Construct(); var key = m.ModKey;
        var recs = m.EnumerateMajorRecords().Select(r => new { form = r.FormKey.ToString(), edid = r.EditorID, type = r.GetType().Name.Replace("BinaryOverlay", ""), own = r.FormKey.ModKey == key, version = r.FormVersion, deleted = r.IsDeleted }).ToArray();
        var links = m.EnumerateMajorRecords().SelectMany(r => r.EnumerateFormLinks().Where(l => !l.IsNull).Select(l => new { from = r.EditorID ?? r.FormKey.ToString(), to = l.FormKey.ToString(), want = l.Type.Name })).Distinct().ToArray();
        // write it again from a full parse: same bytes in, same bytes out
        var copy = SkyrimMod.Create(SkyrimRelease.SkyrimVR).FromPath(a[0]).Mutable().Construct(); var tmp = Path.Combine(Path.GetTempPath(), Path.GetRandomFileName()); Directory.CreateDirectory(tmp); var p2 = Path.Combine(tmp, key.FileName);
        copy.WriteToBinary(p2, Writing.How(key)); bool same = File.ReadAllBytes(p2).AsSpan().SequenceEqual(File.ReadAllBytes(a[0])); Directory.Delete(tmp, true);
        Console.WriteLine(JsonSerializer.Serialize(new { version = m.ModHeader.Stats.Version, flags = (int)m.ModHeader.Flags, masters = m.ModHeader.MasterReferences.Select(x => x.Master.FileName.String), records = recs, links, roundtrip = same }));
        return 0;
    }
}
