// CarbonRpfTool — Native GTA V RPF7, OIV, and dlclist.xml helper CLI for Carbon Launcher.
// Targets .NET Framework 4.8 (built into every Windows 10/11 PC) and dynamically loads
// CodeWalker.Core.dll + companion managed DLLs from --lib <dir> via AssemblyResolve.

using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;
using System.Xml;
using CodeWalker.GameFiles;

namespace CarbonRpfTool
{
    // Thin bootstrap class — MUST NOT reference CodeWalker types so AssemblyResolve
    // registers BEFORE the JIT resolves CodeWalker.Core.dll.
    static class Program
    {
        private static string _libDir = "";

        static int Main(string[] args)
        {
            Console.OutputEncoding = Encoding.UTF8;
            var filtered = new List<string>();
            for (int i = 0; i < args.Length; i++)
            {
                if (args[i] == "--lib" && i + 1 < args.Length)
                {
                    _libDir = args[++i];
                }
                else
                {
                    filtered.Add(args[i]);
                }
            }

            if (string.IsNullOrEmpty(_libDir))
            {
                _libDir = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    "CarbonLauncher", "tools", "rpf");
            }

            AppDomain.CurrentDomain.AssemblyResolve += ResolveFromLib;

            try
            {
                return RpfCommands.Run(filtered.ToArray());
            }
            catch (Exception ex)
            {
                var ser = new JavaScriptSerializer();
                Console.WriteLine(ser.Serialize(new
                {
                    ok = false,
                    error = ex.Message,
                    detail = ex.GetType().Name + ": " + ex.Message
                }));
                return 1;
            }
        }

        private static Assembly ResolveFromLib(object sender, ResolveEventArgs e)
        {
            var shortName = new AssemblyName(e.Name).Name;
            if (string.IsNullOrEmpty(shortName)) return null;
            string candidate = Path.Combine(_libDir, shortName + ".dll");
            if (File.Exists(candidate))
            {
                return Assembly.LoadFrom(candidate);
            }
            return null;
        }
    }

    static class RpfCommands
    {
        private static readonly JavaScriptSerializer Json = new JavaScriptSerializer { MaxJsonLength = int.MaxValue };
        private const int ERROR_SHARING_VIOLATION = unchecked((int)0x80070020);
        private static readonly byte[] EmptyXmlStub = Encoding.UTF8.GetBytes("<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n<SMandatoryPacksData><Paths/></SMandatoryPacksData>");

        public static int Run(string[] args)
        {
            if (args.Length == 0)
                throw new ArgumentException("Usage: CarbonRpfTool <command> --lib <dir> [args...]");

            string cmd = args[0].ToLowerInvariant();
            switch (cmd)
            {
                case "add-dlc":
                    if (args.Length < 3) throw new ArgumentException("Usage: add-dlc <gtaDir> <dlcName>");
                    return CmdAddDlc(args[1], args[2]);
                case "remove-dlc":
                    if (args.Length < 3) throw new ArgumentException("Usage: remove-dlc <gtaDir> <dlcName>");
                    return CmdRemoveDlc(args[1], args[2]);
                case "list-dlc":
                    if (args.Length < 2) throw new ArgumentException("Usage: list-dlc <gtaDir>");
                    return CmdListDlc(args[1]);
                case "put-file":
                    if (args.Length < 5) throw new ArgumentException("Usage: put-file <gtaDir> <rpfRelPath> <internalPath> <sourceFile>");
                    return CmdPutFile(args[1], args[2], args[3], args[4]);
                case "apply-map-dlc":
                    if (args.Length < 3) throw new ArgumentException("Usage: apply-map-dlc <gtaDir> <dlcRpfPath>");
                    return CmdApplyMapDlc(args[1], args[2]);
                case "install-oiv":
                    if (args.Length < 3) throw new ArgumentException("Usage: install-oiv <gtaDir> <oivPath>");
                    return CmdInstallOiv(args[1], args[2]);
                case "create-test-rpf":
                    if (args.Length < 2) throw new ArgumentException("Usage: create-test-rpf <outRpfPath>");
                    return CmdCreateTestRpf(args[1]);
                case "test-keys":
                    if (args.Length < 2) throw new ArgumentException("Usage: test-keys <gtaDir>");
                    return CmdTestKeys(args[1]);
                default:
                    throw new ArgumentException("Unknown command: " + cmd);
            }
        }

        private static void WriteOk(object obj)
        {
            Console.WriteLine(Json.Serialize(obj));
        }

        private static T WithIoRetry<T>(Func<T> body, int maxAttempts = 6)
        {
            int delayMs = 100;
            for (int attempt = 1; ; attempt++)
            {
                try { return body(); }
                catch (IOException ex)
                {
                    if (attempt < maxAttempts && ex.HResult == ERROR_SHARING_VIOLATION)
                    {
                        GC.Collect();
                        GC.WaitForPendingFinalizers();
                        Thread.Sleep(delayMs);
                        delayMs = Math.Min(delayMs * 2, 700);
                        continue;
                    }
                    throw;
                }
            }
        }

        private static void EnsureKeysLoaded(string gtaDir)
        {
            if (GTA5Keys.PC_AES_KEY != null) return;
            bool isGen9 = File.Exists(Path.Combine(gtaDir, "GTA5_Enhanced.exe"))
                       || File.Exists(Path.Combine(gtaDir, "eboot.bin"));
            bool hasExe = isGen9 || File.Exists(Path.Combine(gtaDir, "GTA5.exe"));
            if (!hasExe) return;
            try
            {
                GTA5Keys.LoadFromPath(gtaDir, isGen9, null);
            }
            catch
            {
                // OPEN test RPFs do not need retail keys; encrypted RPFs will report cleanly on scan.
            }
        }

        private static int CmdTestKeys(string gtaDir)
        {
            EnsureKeysLoaded(gtaDir);
            bool loaded = GTA5Keys.PC_AES_KEY != null;
            WriteOk(new { ok = loaded, keys_loaded = loaded, aes_len = loaded ? GTA5Keys.PC_AES_KEY.Length : 0 });
            return loaded ? 0 : 1;
        }

        private static string StripModsPrefix(string relPath)
        {
            string norm = relPath.Replace("/", "\\").TrimStart('\\');
            if (norm.StartsWith("mods\\", StringComparison.OrdinalIgnoreCase))
                norm = norm.Substring(5);
            return norm;
        }

        private static string EnsureCopiedToMods(string gtaDir, string relPath, bool createIfNotExist)
        {
            string cleanRel = StripModsPrefix(relPath);
            string modsRoot = Path.Combine(gtaDir, "mods");
            string modsPath = Path.Combine(modsRoot, cleanRel);
            string vanillaPath = Path.Combine(gtaDir, cleanRel);

            string parent = Path.GetDirectoryName(modsPath);
            if (!string.IsNullOrEmpty(parent) && !Directory.Exists(parent))
                Directory.CreateDirectory(parent);

            if (!File.Exists(modsPath))
            {
                if (File.Exists(vanillaPath))
                {
                    File.Copy(vanillaPath, modsPath, overwrite: false);
                }
                else if (createIfNotExist)
                {
                    RpfFile.CreateNew(modsRoot, cleanRel, RpfEncryption.OPEN);
                }
                else
                {
                    throw new FileNotFoundException("Vanilla archive not found: " + vanillaPath);
                }
            }
            return modsPath;
        }

        private static RpfFile OpenRpfForWrite(string gtaDir, string relPath, bool createIfNotExist)
        {
            EnsureKeysLoaded(gtaDir);
            string cleanRel = StripModsPrefix(relPath);
            string modsPath = EnsureCopiedToMods(gtaDir, cleanRel, createIfNotExist);
            var rpf = new RpfFile(modsPath, "mods\\" + cleanRel);
            string scanErr = null;
            rpf.ScanStructure(null, err => { scanErr = err; });
            if (rpf.Root == null)
                throw new InvalidDataException("Failed to open RPF: " + cleanRel + (string.IsNullOrEmpty(scanErr) ? "" : " (" + scanErr + ")"));
            if (rpf.Encryption != RpfEncryption.OPEN)
            {
                RpfFile.EnsureValidEncryption(rpf, null, true);
            }
            return rpf;
        }

        private static RpfDirectoryEntry EnsureDirectory(RpfDirectoryEntry root, string dirPath)
        {
            RpfDirectoryEntry cur = root;
            string norm = dirPath.Replace("/", "\\").Trim('\\');
            if (string.IsNullOrEmpty(norm)) return cur;

            foreach (string part in norm.Split(new[] { '\\' }, StringSplitOptions.RemoveEmptyEntries))
            {
                var next = cur.Directories != null
                    ? cur.Directories.FirstOrDefault(d => d.Name.Equals(part, StringComparison.OrdinalIgnoreCase))
                    : null;
                if (next == null)
                {
                    next = RpfFile.CreateDirectory(cur, part);
                }
                cur = next;
            }
            return cur;
        }

        private static RpfFileEntry FindFileEntry(RpfDirectoryEntry root, string internalPath)
        {
            string norm = internalPath.Replace("/", "\\").TrimStart('\\');
            string[] parts = norm.Split(new[] { '\\' }, StringSplitOptions.RemoveEmptyEntries);
            if (parts.Length == 0) return null;

            RpfDirectoryEntry cur = root;
            for (int i = 0; i < parts.Length - 1; i++)
            {
                if (cur.Directories == null) return null;
                cur = cur.Directories.FirstOrDefault(d => d.Name.Equals(parts[i], StringComparison.OrdinalIgnoreCase));
                if (cur == null) return null;
            }
            string fileName = parts[parts.Length - 1];
            return cur.Files != null
                ? cur.Files.FirstOrDefault(f => f.Name.Equals(fileName, StringComparison.OrdinalIgnoreCase)) as RpfFileEntry
                : null;
        }

        private static RpfFile OpenNestedRpf(RpfFile parentRpf, string nestedPath, bool createIfNotExist)
        {
            string norm = nestedPath.Replace("/", "\\").Trim('\\');
            if (parentRpf.Children != null)
            {
                foreach (var child in parentRpf.Children)
                {
                    string cPath = child.Path ?? "";
                    if (cPath.StartsWith(parentRpf.Path ?? "", StringComparison.OrdinalIgnoreCase))
                        cPath = cPath.Substring((parentRpf.Path ?? "").Length).TrimStart('\\');
                    if (cPath.Equals(norm, StringComparison.OrdinalIgnoreCase) ||
                        (child.Name != null && child.Name.Equals(Path.GetFileName(norm), StringComparison.OrdinalIgnoreCase) &&
                         cPath.EndsWith("\\" + Path.GetFileName(norm), StringComparison.OrdinalIgnoreCase)))
                    {
                        if (child.Encryption != RpfEncryption.OPEN)
                            RpfFile.EnsureValidEncryption(child, null, true);
                        return child;
                    }
                }
            }
            if (!createIfNotExist) return null;
            string dirPart = Path.GetDirectoryName(norm) ?? "";
            string fileName = Path.GetFileName(norm);
            var targetDir = EnsureDirectory(parentRpf.Root, dirPart);
            var created = RpfFile.CreateNew(targetDir, fileName, RpfEncryption.OPEN);
            return created;
        }

        private static string TrimBom(string s)
        {
            if (!string.IsNullOrEmpty(s) && s[0] == '\uFEFF')
                return s.Substring(1);
            return s;
        }

        private static string ExtractDlcName(string itemText)
        {
            if (string.IsNullOrWhiteSpace(itemText)) return "";
            string s = itemText.Trim().Replace('\\', '/');
            int idx = s.IndexOf(":/", StringComparison.Ordinal);
            if (idx >= 0) s = s.Substring(idx + 2);
            const string prefix = "dlcpacks/";
            if (s.Length >= prefix.Length && s.Substring(0, prefix.Length).Equals(prefix, StringComparison.OrdinalIgnoreCase))
                s = s.Substring(prefix.Length);
            return s.Trim('/').Trim();
        }

        private static XmlNode FindDlcNode(XmlNode paths, string dlcName)
        {
            foreach (XmlNode child in paths.ChildNodes)
            {
                if (child.NodeType != XmlNodeType.Element) continue;
                if (!child.Name.Equals("Item", StringComparison.OrdinalIgnoreCase)) continue;
                if (string.Equals(ExtractDlcName(child.InnerText), dlcName, StringComparison.OrdinalIgnoreCase))
                    return child;
            }
            return null;
        }

        private static void AppendWithIndent(XmlNode paths, XmlElement item)
        {
            XmlNode lastWs = null;
            for (int i = paths.ChildNodes.Count - 1; i >= 0; i--)
            {
                var ch = paths.ChildNodes[i];
                if (ch.NodeType == XmlNodeType.Element)
                {
                    if (i - 1 >= 0 && paths.ChildNodes[i - 1].NodeType == XmlNodeType.Whitespace)
                        lastWs = paths.ChildNodes[i - 1];
                    break;
                }
            }
            if (lastWs != null)
                paths.AppendChild(paths.OwnerDocument.CreateWhitespace(lastWs.Value));
            else
                paths.AppendChild(paths.OwnerDocument.CreateWhitespace("\n\t\t"));
            paths.AppendChild(item);
        }

        private sealed class Utf8StringWriter : StringWriter
        {
            public override Encoding Encoding { get { return new UTF8Encoding(false); } }
        }

        private static byte[] SaveXmlUtf8(XmlDocument doc)
        {
            using (var sw = new Utf8StringWriter())
            {
                doc.Save(sw);
                return new UTF8Encoding(false).GetBytes(sw.ToString());
            }
        }

        private static int CmdAddDlc(string gtaDir, string dlcName)
        {
            if (string.IsNullOrWhiteSpace(dlcName))
                throw new ArgumentException("DLC name is empty.");

            bool changed = WithIoRetry(() =>
            {
                var rpf = OpenRpfForWrite(gtaDir, "update\\update.rpf", false);
                var entry = FindFileEntry(rpf.Root, "common\\data\\dlclist.xml");
                if (entry == null)
                    throw new FileNotFoundException("dlclist.xml not found inside mods\\update\\update.rpf.");

                byte[] raw = entry.File.ExtractFile(entry);
                string xml = TrimBom(Encoding.UTF8.GetString(raw));
                var doc = new XmlDocument { PreserveWhitespace = true };
                doc.LoadXml(xml);

                var paths = doc.SelectSingleNode("/SMandatoryPacksData/Paths");
                if (paths == null)
                    throw new InvalidDataException("dlclist.xml missing <Paths> element.");

                if (FindDlcNode(paths, dlcName) != null)
                    return false;

                var item = doc.CreateElement("Item");
                item.InnerText = "dlcpacks:/" + dlcName + "/";
                AppendWithIndent(paths, item);

                byte[] newBytes = SaveXmlUtf8(doc);
                var dir = (RpfDirectoryEntry)entry.Parent;
                RpfFile.CreateFile(dir, entry.Name, newBytes, overwrite: true);
                return true;
            });

            WriteOk(new { ok = true, dlc = dlcName, changed = changed });
            return 0;
        }

        private static int CmdRemoveDlc(string gtaDir, string dlcName)
        {
            string updateRpf = Path.Combine(gtaDir, "mods", "update", "update.rpf");
            if (!File.Exists(updateRpf))
            {
                WriteOk(new { ok = true, dlc = dlcName, changed = false });
                return 0;
            }

            bool changed = WithIoRetry(() =>
            {
                var rpf = OpenRpfForWrite(gtaDir, "update\\update.rpf", false);
                var entry = FindFileEntry(rpf.Root, "common\\data\\dlclist.xml");
                if (entry == null) return false;

                byte[] raw = entry.File.ExtractFile(entry);
                string xml = TrimBom(Encoding.UTF8.GetString(raw));
                var doc = new XmlDocument { PreserveWhitespace = true };
                doc.LoadXml(xml);

                var paths = doc.SelectSingleNode("/SMandatoryPacksData/Paths");
                if (paths == null) return false;

                var existing = FindDlcNode(paths, dlcName);
                if (existing == null) return false;

                var prev = existing.PreviousSibling;
                paths.RemoveChild(existing);
                if (prev != null && prev.NodeType == XmlNodeType.Whitespace)
                    paths.RemoveChild(prev);

                byte[] newBytes = SaveXmlUtf8(doc);
                var dir = (RpfDirectoryEntry)entry.Parent;
                RpfFile.CreateFile(dir, entry.Name, newBytes, overwrite: true);
                return true;
            });

            WriteOk(new { ok = true, dlc = dlcName, changed = changed });
            return 0;
        }

        private static int CmdListDlc(string gtaDir)
        {
            string updateRpf = Path.Combine(gtaDir, "mods", "update", "update.rpf");
            if (!File.Exists(updateRpf))
            {
                WriteOk(new { ok = true, dlc_items = new string[0], exists = false });
                return 0;
            }

            var items = WithIoRetry(() =>
            {
                EnsureKeysLoaded(gtaDir);
                var rpf = new RpfFile(updateRpf, "mods\\update\\update.rpf");
                rpf.ScanStructure(null, _ => { });
                if (rpf.Root == null)
                    throw new InvalidDataException("Cannot read mods\\update\\update.rpf.");

                var entry = FindFileEntry(rpf.Root, "common\\data\\dlclist.xml");
                if (entry == null) return new List<string>();

                byte[] raw = entry.File.ExtractFile(entry);
                string xml = TrimBom(Encoding.UTF8.GetString(raw));
                var doc = new XmlDocument();
                doc.LoadXml(xml);

                var list = new List<string>();
                var nodes = doc.SelectNodes("/SMandatoryPacksData/Paths/Item");
                if (nodes != null)
                {
                    foreach (XmlNode n in nodes)
                    {
                        string name = ExtractDlcName(n.InnerText);
                        if (!string.IsNullOrEmpty(name)) list.Add(name);
                    }
                }
                return list;
            });

            WriteOk(new { ok = true, dlc_items = items, exists = true });
            return 0;
        }

        private static int CmdPutFile(string gtaDir, string rpfRelPath, string internalPath, string sourceFile)
        {
            if (!File.Exists(sourceFile))
                throw new FileNotFoundException("Source file not found: " + sourceFile);

            byte[] data = File.ReadAllBytes(sourceFile);

            WithIoRetry(() =>
            {
                var rpf = OpenRpfForWrite(gtaDir, rpfRelPath, false);
                string norm = internalPath.Replace("/", "\\").TrimStart('\\');
                string[] parts = norm.Split(new[] { '\\' }, StringSplitOptions.RemoveEmptyEntries);
                if (parts.Length == 0)
                    throw new ArgumentException("Internal path is empty.");

                // Walk segments; descend into nested .rpf archives if present!
                RpfFile curRpf = rpf;
                int startIdx = 0;
                for (int i = 0; i < parts.Length - 1; i++)
                {
                    if (parts[i].EndsWith(".rpf", StringComparison.OrdinalIgnoreCase))
                    {
                        string nested = string.Join("\\", parts.Skip(startIdx).Take(i - startIdx + 1));
                        var child = OpenNestedRpf(curRpf, nested, false);
                        if (child == null)
                            throw new FileNotFoundException("Nested RPF not found: " + nested + " inside " + curRpf.Path);
                        curRpf = child;
                        startIdx = i + 1;
                    }
                }

                string dirPart = string.Join("\\", parts.Skip(startIdx).Take(parts.Length - startIdx - 1));
                string fileName = parts[parts.Length - 1];
                var targetDir = EnsureDirectory(curRpf.Root, dirPart);
                RpfFile.CreateFile(targetDir, fileName, data, overwrite: true);
                return true;
            });

            WriteOk(new
            {
                ok = true,
                rpf = StripModsPrefix(rpfRelPath),
                internal_path = internalPath.Replace("/", "\\").TrimStart('\\'),
                bytes = data.Length
            });
            return 0;
        }

        private static void CollectMapEntries(
            RpfFile rpf,
            Dictionary<string, byte[]> ytds,
            Dictionary<string, byte[]> metas)
        {
            if (rpf.AllEntries != null)
            {
                foreach (var e in rpf.AllEntries)
                {
                    var fe = e as RpfFileEntry;
                    if (fe == null || string.IsNullOrEmpty(fe.Name)) continue;
                    string nl = fe.Name.ToLowerInvariant();
                    if (nl.StartsWith("minimap_") && nl.EndsWith(".ytd"))
                    {
                        if (!ytds.ContainsKey(fe.Name))
                        {
                            byte[] raw = fe.File.ExtractFile(fe);
                            var re = fe as RpfResourceFileEntry;
                            if (re != null)
                                ytds[fe.Name] = ResourceBuilder.AddResourceHeader(re, raw);
                            else
                                ytds[fe.Name] = raw;
                        }
                    }
                    else if (nl == "mapzoomdata.meta")
                    {
                        if (!metas.ContainsKey("mapzoomdata.meta"))
                        {
                            metas["mapzoomdata.meta"] = fe.File.ExtractFile(fe);
                        }
                    }
                }
            }
            if (rpf.Children != null)
            {
                foreach (var c in rpf.Children)
                {
                    CollectMapEntries(c, ytds, metas);
                }
            }
        }

        private static int CmdApplyMapDlc(string gtaDir, string dlcRpfPath)
        {
            if (!File.Exists(dlcRpfPath))
                throw new FileNotFoundException("DLC RPF not found: " + dlcRpfPath);

            EnsureKeysLoaded(gtaDir);
            var ytds = new Dictionary<string, byte[]>(StringComparer.OrdinalIgnoreCase);
            var metas = new Dictionary<string, byte[]>(StringComparer.OrdinalIgnoreCase);

            var dlc = new RpfFile(dlcRpfPath, Path.GetFileName(dlcRpfPath));
            dlc.ScanStructure(null, _ => { });
            CollectMapEntries(dlc, ytds, metas);

            if (ytds.Count == 0)
            {
                WriteOk(new
                {
                    ok = true,
                    is_map_dlc = false,
                    injected_ytds = new string[0],
                    injected_meta = new string[0]
                });
                return 0;
            }

            var injectedYtds = new List<string>();
            var injectedMeta = new List<string>();

            WithIoRetry(() =>
            {
                var updRpf = OpenRpfForWrite(gtaDir, "update\\update.rpf", false);
                var sfRpf = OpenNestedRpf(updRpf, "x64\\data\\cdimages\\scaleform_generic.rpf", false);
                if (sfRpf == null)
                    throw new FileNotFoundException("Nested scaleform_generic.rpf not found inside mods\\update\\update.rpf.");

                foreach (var kv in ytds)
                {
                    RpfFile.CreateFile(sfRpf.Root, kv.Key, kv.Value, overwrite: true);
                    injectedYtds.Add(kv.Key);
                }

                if (metas.ContainsKey("mapzoomdata.meta"))
                {
                    var uiDir = EnsureDirectory(updRpf.Root, "common\\data\\ui");
                    RpfFile.CreateFile(uiDir, "mapzoomdata.meta", metas["mapzoomdata.meta"], overwrite: true);
                    injectedMeta.Add("common\\data\\ui\\mapzoomdata.meta");
                }
                return true;
            });

            WriteOk(new
            {
                ok = true,
                is_map_dlc = true,
                injected_ytds = injectedYtds,
                injected_meta = injectedMeta
            });
            return 0;
        }

        private static int CmdCreateTestRpf(string outRpfPath)
        {
            string parent = Path.GetDirectoryName(Path.GetFullPath(outRpfPath));
            string fileName = Path.GetFileName(outRpfPath);
            if (!Directory.Exists(parent))
                Directory.CreateDirectory(parent);
            if (File.Exists(outRpfPath))
                File.Delete(outRpfPath);

            var rpf = RpfFile.CreateNew(parent, fileName, RpfEncryption.OPEN);
            var dataDir = EnsureDirectory(rpf.Root, "common\\data");
            string initialXml =
                "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\r\n" +
                "<SMandatoryPacksData>\r\n" +
                "\t<Paths>\r\n" +
                "\t\t<Item>platform:/dlcPacks/mpbeach/</Item>\r\n" +
                "\t</Paths>\r\n" +
                "</SMandatoryPacksData>\r\n";
            RpfFile.CreateFile(dataDir, "dlclist.xml", new UTF8Encoding(false).GetBytes(initialXml), overwrite: true);
            WriteOk(new { ok = true, path = outRpfPath });
            return 0;
        }

        private static string ResolveCaseInsensitivePath(string rootDir, string relPath)
        {
            string norm = relPath.Replace("/", "\\").TrimStart('\\');
            string direct = Path.Combine(rootDir, norm);
            if (File.Exists(direct)) return direct;

            string cur = rootDir;
            foreach (string part in norm.Split(new[] { '\\' }, StringSplitOptions.RemoveEmptyEntries))
            {
                if (!Directory.Exists(cur)) return null;
                string next = Directory.GetFileSystemEntries(cur)
                    .FirstOrDefault(e => string.Equals(Path.GetFileName(e), part, StringComparison.OrdinalIgnoreCase));
                if (next == null) return null;
                cur = next;
            }
            return File.Exists(cur) ? cur : null;
        }

        private static XmlNode SelectNodeCaseTolerant(XmlDocument doc, string xpath)
        {
            try
            {
                var node = doc.SelectSingleNode(xpath);
                if (node != null) return node;
            }
            catch { }

            // Fallback: walk segments case-insensitively
            string clean = xpath.Trim().TrimStart('/');
            if (string.IsNullOrEmpty(clean)) return doc.DocumentElement;
            string[] parts = clean.Split(new[] { '/' }, StringSplitOptions.RemoveEmptyEntries);
            XmlNode cur = doc;
            foreach (string p in parts)
            {
                string tag = p;
                int bracket = p.IndexOf('[');
                if (bracket >= 0) tag = p.Substring(0, bracket);
                XmlNode found = null;
                foreach (XmlNode ch in cur.ChildNodes)
                {
                    if (ch.NodeType == XmlNodeType.Element && ch.Name.Equals(tag, StringComparison.OrdinalIgnoreCase))
                    {
                        found = ch;
                        break;
                    }
                }
                if (found == null) return null;
                cur = found;
            }
            return cur;
        }

        private static void RecordDlcIfApplicable(string destPath, HashSet<string> dlcItems)
        {
            string norm = destPath.Replace("/", "\\").ToLowerInvariant();
            int idx = norm.IndexOf("dlcpacks\\", StringComparison.Ordinal);
            if (idx >= 0 && norm.EndsWith("\\dlc.rpf", StringComparison.Ordinal))
            {
                string rest = norm.Substring(idx + "dlcpacks\\".Length);
                string name = rest.Split('\\')[0];
                if (!string.IsNullOrWhiteSpace(name))
                    dlcItems.Add(name);
            }
        }

        private static int CmdInstallOiv(string gtaDir, string oivPath)
        {
            if (!File.Exists(oivPath))
                throw new FileNotFoundException("OIV package not found: " + oivPath);

            EnsureKeysLoaded(gtaDir);
            string tmpDir = Path.Combine(Path.GetTempPath(), "carbon_oiv_" + Guid.NewGuid().ToString("N"));
            Directory.CreateDirectory(tmpDir);

            var touchedRpfs = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var dlcItems = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var warnings = new List<string>();
            int applied = 0;

            try
            {
                ZipFile.ExtractToDirectory(oivPath, tmpDir);
                string asmPath = ResolveCaseInsensitivePath(tmpDir, "assembly.xml");
                if (asmPath == null)
                    throw new InvalidDataException("assembly.xml not found inside OIV package.");

                string contentDir = Path.Combine(tmpDir, "content");
                if (!Directory.Exists(contentDir))
                {
                    string alt = Directory.GetDirectories(tmpDir)
                        .FirstOrDefault(d => Path.GetFileName(d).Equals("content", StringComparison.OrdinalIgnoreCase));
                    contentDir = alt ?? tmpDir;
                }

                var asmDoc = new XmlDocument();
                asmDoc.LoadXml(TrimBom(File.ReadAllText(asmPath, Encoding.UTF8)));
                var contentNode = asmDoc.SelectSingleNode("/package/content") ?? asmDoc.SelectSingleNode("//content");
                if (contentNode == null)
                    throw new InvalidDataException("No <content> section in assembly.xml.");

                Action<XmlNode, RpfFile> processNode = null;
                processNode = (node, parentRpf) =>
                {
                    foreach (XmlNode op in node.ChildNodes)
                    {
                        if (op.NodeType != XmlNodeType.Element) continue;
                        string opName = op.Name.ToLowerInvariant();

                        if (opName == "archive")
                        {
                            string aPath = (op.Attributes != null && op.Attributes["path"] != null ? op.Attributes["path"].Value : "").Trim();
                            if (string.IsNullOrEmpty(aPath)) continue;
                            bool createIfMissing = op.Attributes != null && op.Attributes["createIfNotExist"] != null &&
                                string.Equals(op.Attributes["createIfNotExist"].Value, "true", StringComparison.OrdinalIgnoreCase);
                            RpfFile targetRpf = null;
                            try
                            {
                                targetRpf = WithIoRetry(() =>
                                    parentRpf == null
                                        ? OpenRpfForWrite(gtaDir, aPath, createIfMissing)
                                        : OpenNestedRpf(parentRpf, aPath, createIfMissing));
                            }
                            catch (Exception ex)
                            {
                                warnings.Add("archive " + aPath + ": " + ex.Message);
                            }
                            if (targetRpf == null)
                            {
                                warnings.Add("Could not open archive: " + aPath);
                                continue;
                            }
                            touchedRpfs.Add(StripModsPrefix(aPath));
                            processNode(op, targetRpf);
                        }
                        else if (opName == "add")
                        {
                            string srcRel = (op.Attributes != null && op.Attributes["source"] != null ? op.Attributes["source"].Value : "").Trim();
                            string dstRel = (op.InnerText ?? "").Trim().Replace("/", "\\").TrimStart('\\');
                            if (string.IsNullOrEmpty(srcRel) || string.IsNullOrEmpty(dstRel)) continue;

                            string srcFile = ResolveCaseInsensitivePath(contentDir, srcRel);
                            if (srcFile == null)
                            {
                                warnings.Add("Missing OIV content file: " + srcRel);
                                continue;
                            }

                            if (parentRpf == null)
                            {
                                string cleanDst = StripModsPrefix(dstRel);
                                string outFile = Path.Combine(gtaDir, "mods", cleanDst);
                                string outDir = Path.GetDirectoryName(outFile);
                                if (!string.IsNullOrEmpty(outDir) && !Directory.Exists(outDir))
                                    Directory.CreateDirectory(outDir);
                                File.Copy(srcFile, outFile, overwrite: true);
                                RecordDlcIfApplicable(cleanDst, dlcItems);
                                applied++;
                            }
                            else
                            {
                                byte[] bytes = File.ReadAllBytes(srcFile);
                                string dirPart = Path.GetDirectoryName(dstRel) ?? "";
                                string fileName = Path.GetFileName(dstRel);
                                WithIoRetry(() =>
                                {
                                    var targetDir = EnsureDirectory(parentRpf.Root, dirPart);
                                    RpfFile.CreateFile(targetDir, fileName, bytes, overwrite: true);
                                    return true;
                                });
                                applied++;
                            }
                        }
                        else if (opName == "delete")
                        {
                            string dstRel = (op.InnerText ?? "").Trim().Replace("/", "\\").TrimStart('\\');
                            if (string.IsNullOrEmpty(dstRel)) continue;
                            if (parentRpf == null)
                            {
                                string p = Path.Combine(gtaDir, "mods", StripModsPrefix(dstRel));
                                if (File.Exists(p)) File.Delete(p);
                                applied++;
                            }
                            else
                            {
                                var entry = FindFileEntry(parentRpf.Root, dstRel);
                                if (entry != null)
                                {
                                    WithIoRetry(() => { RpfFile.DeleteEntry(entry); return true; });
                                    applied++;
                                }
                            }
                        }
                        else if (opName == "xml" && parentRpf != null)
                        {
                            string xmlRel = (op.Attributes != null && op.Attributes["path"] != null ? op.Attributes["path"].Value : "").Trim().Replace("/", "\\").TrimStart('\\');
                            var entry = FindFileEntry(parentRpf.Root, xmlRel);
                            if (entry == null)
                            {
                                warnings.Add("XML target not found: " + xmlRel);
                                continue;
                            }
                            bool modified = false;
                            var doc = new XmlDocument { PreserveWhitespace = true };
                            doc.LoadXml(TrimBom(Encoding.UTF8.GetString(entry.File.ExtractFile(entry))));
                            foreach (XmlNode act in op.ChildNodes)
                            {
                                if (act.NodeType != XmlNodeType.Element) continue;
                                string actName = act.Name.ToLowerInvariant();
                                string xpath = (act.Attributes != null && act.Attributes["xpath"] != null ? act.Attributes["xpath"].Value : "").Trim();
                                var target = SelectNodeCaseTolerant(doc, xpath);
                                if (target == null)
                                {
                                    warnings.Add("XPath not found in " + xmlRel + ": " + xpath);
                                    continue;
                                }
                                if (actName == "add")
                                {
                                    var frag = doc.CreateDocumentFragment();
                                    frag.InnerXml = act.InnerXml;
                                    foreach (XmlNode child in frag.ChildNodes)
                                    {
                                        if (child.NodeType == XmlNodeType.Element &&
                                            xmlRel.EndsWith("dlclist.xml", StringComparison.OrdinalIgnoreCase) &&
                                            child.Name.Equals("Item", StringComparison.OrdinalIgnoreCase))
                                        {
                                            string dn = ExtractDlcName(child.InnerText);
                                            if (!string.IsNullOrEmpty(dn))
                                            {
                                                if (FindDlcNode(target, dn) != null) continue;
                                                dlcItems.Add(dn);
                                            }
                                        }
                                    }
                                    var toAppend = new List<XmlNode>();
                                    foreach (XmlNode n in frag.ChildNodes)
                                    {
                                        if (n.NodeType == XmlNodeType.Element &&
                                            xmlRel.EndsWith("dlclist.xml", StringComparison.OrdinalIgnoreCase) &&
                                            n.Name.Equals("Item", StringComparison.OrdinalIgnoreCase))
                                        {
                                            string dn = ExtractDlcName(n.InnerText);
                                            if (!string.IsNullOrEmpty(dn) && FindDlcNode(target, dn) != null)
                                                continue;
                                        }
                                        toAppend.Add(n);
                                    }
                                    foreach (var n in toAppend)
                                    {
                                        target.AppendChild(doc.CreateWhitespace("\n\t\t"));
                                        target.AppendChild(n);
                                        modified = true;
                                        applied++;
                                    }
                                }
                                else if (actName == "replace")
                                {
                                    target.InnerXml = act.InnerXml;
                                    modified = true;
                                    applied++;
                                }
                                else if (actName == "remove" && target.ParentNode != null)
                                {
                                    target.ParentNode.RemoveChild(target);
                                    modified = true;
                                    applied++;
                                }
                            }
                            if (modified)
                            {
                                byte[] newBytes = SaveXmlUtf8(doc);
                                var dir = (RpfDirectoryEntry)entry.Parent;
                                WithIoRetry(() => { RpfFile.CreateFile(dir, entry.Name, newBytes, overwrite: true); return true; });
                            }
                        }
                        else if (opName == "text" && parentRpf != null)
                        {
                            string txtRel = (op.Attributes != null && op.Attributes["path"] != null ? op.Attributes["path"].Value : "").Trim().Replace("/", "\\").TrimStart('\\');
                            var entry = FindFileEntry(parentRpf.Root, txtRel);
                            if (entry == null)
                            {
                                warnings.Add("Text target not found: " + txtRel);
                                continue;
                            }
                            string text = Encoding.UTF8.GetString(entry.File.ExtractFile(entry));
                            bool modified = false;
                            foreach (XmlNode act in op.ChildNodes)
                            {
                                if (act.NodeType != XmlNodeType.Element) continue;
                                string actName = act.Name.ToLowerInvariant();
                                if (actName == "add")
                                {
                                    string val = act.InnerText;
                                    if (!text.Contains(val.Trim()))
                                    {
                                        text = text.TrimEnd() + "\r\n" + val + "\r\n";
                                        modified = true;
                                        applied++;
                                    }
                                }
                                else if (actName == "replace")
                                {
                                    string line = act.Attributes != null && act.Attributes["line"] != null ? act.Attributes["line"].Value : "";
                                    string with = act.InnerText ?? "";
                                    if (!string.IsNullOrEmpty(line) && text.Contains(line))
                                    {
                                        text = text.Replace(line, with);
                                        modified = true;
                                        applied++;
                                    }
                                }
                                else if (actName == "delete")
                                {
                                    string val = (act.InnerText ?? "").Trim();
                                    if (!string.IsNullOrEmpty(val) && text.Contains(val))
                                    {
                                        text = text.Replace(val, "");
                                        modified = true;
                                        applied++;
                                    }
                                }
                            }
                            if (modified)
                            {
                                byte[] newBytes = Encoding.UTF8.GetBytes(text);
                                var dir = (RpfDirectoryEntry)entry.Parent;
                                WithIoRetry(() => { RpfFile.CreateFile(dir, entry.Name, newBytes, overwrite: true); return true; });
                            }
                        }
                    }
                };

                processNode(contentNode, null);
            }
            finally
            {
                try { Directory.Delete(tmpDir, recursive: true); } catch { }
            }

            WriteOk(new
            {
                ok = true,
                touched_rpfs = touchedRpfs.ToList(),
                dlc_items = dlcItems.ToList(),
                applied = applied,
                warnings = warnings
            });
            return 0;
        }
    }
}
