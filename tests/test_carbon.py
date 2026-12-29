"""Comprehensive sandboxed test suite for Carbon Launcher.

NEVER touches the user's real GTA V installation or Documents/settings.xml.
"""

from __future__ import annotations

import io
import re
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from carbon_backend.app import create_app
from carbon_backend.builtin_mods import BUILTIN_CS_MODS
from carbon_backend.mod_catalog import CATEGORIES, MOD_BY_ID, MOD_CATALOG, MOD_PACKS
from carbon_backend.mod_installer import (
    get_catalog_view,
    import_local_mod,
    install_mod,
    install_pack,
    load_manifest,
    set_safe_online_mode,
    toggle_mod,
    uninstall_mod,
)
from carbon_backend.settings_manager import (
    GRAPHICS_PRESETS,
    apply_preset,
    get_full_settings,
    list_backups,
    read_commandline_flags,
    restore_backup,
    save_settings,
)

SAMPLE_SETTINGS_XML = """<?xml version="1.0" encoding="utf-8" ?>
<Settings>
    <version value="27" />
    <configSource>SMC_USER</configSource>
    <graphics>
        <TextureQuality value="2" />
        <ShaderQuality value="2" />
        <WaterQuality value="2" />
        <ParticleQuality value="2" />
        <PostFX value="3" />
        <ShadowQuality value="3" />
        <FXAA_Enabled value="true" />
        <TXAA_Enabled value="true" />
        <MSAA value="4" />
        <ReflectionMSAA value="4" />
        <CityDensity value="1.000000" />
        <PedVarietyMultiplier value="1.000000" />
        <VehicleVarietyMultiplier value="1.000000" />
        <LodScale value="1.000000" />
        <GrassQuality value="3" />
        <ReflectionQuality value="3" />
        <Shadow_Distance value="2.000000" />
        <Tessellation value="3" />
        <AnisotropicFiltering value="16" />
        <SSAO value="2" />
        <Shadow_SoftShadows value="5" />
        <UltraShadows_Enabled value="true" />
        <Shadow_ParticleShadows value="false" />
        <Shadow_LongShadows value="true" />
        <DX_Version value="2" />
        <DoF value="true" />
        <HdStreamingInFlight value="true" />
        <MotionBlurStrength value="0.000000" />
        <Lighting_FogVolumes value="false" />
    </graphics>
    <video>
        <ScreenWidth value="1920" />
        <ScreenHeight value="1080" />
        <RefreshRate value="144" />
        <AspectRatio value="0" />
        <Windowed value="2" />
        <VSync value="0" />
    </video>
    <VideoCardDescription>NVIDIA GeForce RTX 3060 Ti</VideoCardDescription>
</Settings>
"""


class TestCatalogAndBuiltinMods(unittest.TestCase):
    def test_catalog_integrity(self) -> None:
        self.assertEqual(len(MOD_CATALOG), 98, f"Expected 98 mods, got {len(MOD_CATALOG)}")
        ids = [m["id"] for m in MOD_CATALOG]
        self.assertEqual(len(ids), len(set(ids)), "Duplicate mod IDs found")
        valid_cats = {c["id"] for c in CATEGORIES if c["id"] != "all"}
        gh_count = 0
        g5m_core_count = 0
        cs_count = 0
        for mod in MOD_CATALOG:
            self.assertIn(mod["category"], valid_cats, f"Invalid category for {mod['id']}")
            self.assertTrue(mod["name"])
            self.assertTrue(mod["short_desc"])
            if mod["source_type"] == "builtin_cs":
                cs_count += 1
                self.assertIn(mod["id"], BUILTIN_CS_MODS)
            if mod["source_type"] == "github_release":
                gh_count += 1
            if mod["source_type"] == "gta5mods_core":
                g5m_core_count += 1
            if mod["source_type"] == "graphics_preset":
                self.assertIn(mod["preset_id"], GRAPHICS_PRESETS)
        self.assertEqual(gh_count, 27)
        self.assertEqual(g5m_core_count, 2)
        self.assertEqual(cs_count, 65)

    def test_packs_reference_valid_mods(self) -> None:
        self.assertEqual(len(MOD_PACKS), 8)
        for pack in MOD_PACKS:
            self.assertTrue(pack["mod_ids"])
            for mid in pack["mod_ids"]:
                self.assertIn(mid, MOD_BY_ID, f"Pack {pack['id']} references unknown mod {mid}")

    def test_all_65_builtin_cs_scripts_valid(self) -> None:
        self.assertEqual(len(BUILTIN_CS_MODS), 65)
        class_names = set()
        filenames = set()
        for mod_id, entry in BUILTIN_CS_MODS.items():
            fn = entry["filename"]
            src = entry["source"]
            self.assertTrue(fn.endswith(".cs"))
            self.assertNotIn(fn, filenames, f"Duplicate filename {fn}")
            filenames.add(fn)

            m = re.search(r"public\s+class\s+(\w+)\s*:\s*Script", src)
            self.assertIsNotNone(m, f"{mod_id} missing ': Script' class")
            cname = m.group(1)
            self.assertNotIn(cname, class_names, f"Duplicate C# class {cname}")
            class_names.add(cname)

            # Balanced braces & parens
            self.assertEqual(src.count("{"), src.count("}"), f"Unbalanced braces in {mod_id}")
            self.assertEqual(src.count("("), src.count(")"), f"Unbalanced parens in {mod_id}")

            # Must not use deprecated SHVDN2 UI.Notify
            self.assertNotIn("UI.Notify", src, f"Deprecated UI.Notify found in {mod_id}")
            self.assertIn("Aborted += OnAborted;", src, f"{mod_id} missing Aborted hook")
            self.assertIn("private void OnAborted", src, f"{mod_id} missing OnAborted handler")


class TestSandboxedSettingsAndInstaller(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.mock_gta = self.root / "GTA_V_MOCK"
        self.mock_gta.mkdir()
        (self.mock_gta / "GTA5.exe").write_bytes(b"MOCK")
        (self.mock_gta / "version.txt").write_text("1.0.231.0", encoding="utf-8")
        (self.mock_gta / "commandline.txt").write_text("-ignoreDifferentVideoCard\n", encoding="utf-8")

        self.settings_xml = self.root / "settings.xml"
        self.settings_xml.write_text(SAMPLE_SETTINGS_XML, encoding="utf-8")
        self.data_dir = self.root / "carbon_data"
        self.data_dir.mkdir()
        self.config_path = self.data_dir / "config.json"
        self.backup_dir = self.data_dir / "backups" / "settings"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_settings_roundtrip_presets_and_backups(self) -> None:
        st = get_full_settings(str(self.mock_gta), self.settings_xml, self.backup_dir)
        self.assertEqual(st["gpu_name"], "NVIDIA GeForce RTX 3060 Ti")
        self.assertEqual(st["video"]["RefreshRate"], 144)

        for preset_id in GRAPHICS_PRESETS:
            res = apply_preset(preset_id, str(self.mock_gta), self.settings_xml, self.backup_dir)
            self.assertTrue(res["ok"])
            self.assertIsNotNone(res["backup"])

        saved = save_settings(
            video_updates={"RefreshRate": 165, "Windowed": 0},
            graphics_updates={"CityDensity": 0.65, "DoF": False},
            commandline_flags=["-ignoreDifferentVideoCard", "-nobattleye", "-high"],
            gta_path=str(self.mock_gta),
            settings_path=self.settings_xml,
            backup_dir=self.backup_dir,
        )
        self.assertEqual(saved["video"]["RefreshRate"], 165)
        self.assertAlmostEqual(saved["graphics"]["CityDensity"], 0.65, places=3)
        self.assertFalse(saved["graphics"]["DoF"])
        self.assertIn("-nobattleye", read_commandline_flags(str(self.mock_gta)))

        backups = list_backups(self.backup_dir)
        self.assertGreaterEqual(len(backups), 5)
        oldest = backups[-1]["filename"]
        restored = restore_backup(oldest, self.settings_xml, self.backup_dir)
        self.assertEqual(restored["settings"]["video"]["RefreshRate"], 144)
        self.assertEqual(restored["settings"]["video"]["Windowed"], 2)

    def test_mod_lifecycle_and_safe_online_quarantine(self) -> None:
        # Install built-in C# mod
        with patch("carbon_backend.mod_installer.ensure_core_dependencies", return_value=([], [])):
            res = install_mod(
                "flash_speedster",
                gta_path=str(self.mock_gta),
                settings_path=self.settings_xml,
                data_dir=self.data_dir,
                config_path=self.config_path,
            )
        self.assertTrue(res["ok"])
        cs_file = self.mock_gta / "scripts" / "Carbon_FlashSpeedster.cs"
        self.assertTrue(cs_file.is_file())
        self.assertIn("-nobattleye", read_commandline_flags(str(self.mock_gta)))

        # Toggle off -> file disappears from scripts/
        t_off = toggle_mod("flash_speedster", False, str(self.mock_gta), self.data_dir, self.config_path)
        self.assertFalse(t_off["enabled"])
        self.assertFalse(cs_file.is_file())

        # Toggle back on -> file restored
        t_on = toggle_mod("flash_speedster", True, str(self.mock_gta), self.data_dir, self.config_path)
        self.assertTrue(t_on["enabled"])
        self.assertTrue(cs_file.is_file())

        # Import mock official ScriptHookV ZIP
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("bin/ScriptHookV.dll", b"SHV")
            zf.writestr("bin/dinput8.dll", b"ASI")
            zf.writestr("bin/NativeTrainer.asi", b"SKIP")
        imp = import_local_mod(
            "ScriptHookV_1.0.3411.zip",
            buf.getvalue(),
            str(self.mock_gta),
            self.data_dir,
            self.config_path,
        )
        self.assertTrue(imp["ok"])
        self.assertTrue((self.mock_gta / "ScriptHookV.dll").is_file())
        self.assertTrue((self.mock_gta / "dinput8.dll").is_file())
        self.assertFalse((self.mock_gta / "NativeTrainer.asi").is_file())

        # Switch to Safe Online mode -> all mod files quarantined, -nobattleye removed
        on_res = set_safe_online_mode(True, str(self.mock_gta), self.data_dir, self.config_path)
        self.assertTrue(on_res["safe_online_mode"])
        self.assertFalse(cs_file.is_file())
        self.assertFalse((self.mock_gta / "ScriptHookV.dll").is_file())
        self.assertFalse((self.mock_gta / "dinput8.dll").is_file())
        self.assertNotIn("-nobattleye", read_commandline_flags(str(self.mock_gta)))

        # Switch back to Mods mode -> everything restored!
        off_res = set_safe_online_mode(False, str(self.mock_gta), self.data_dir, self.config_path)
        self.assertFalse(off_res["safe_online_mode"])
        self.assertTrue(cs_file.is_file())
        self.assertTrue((self.mock_gta / "ScriptHookV.dll").is_file())
        self.assertTrue((self.mock_gta / "dinput8.dll").is_file())
        self.assertIn("-nobattleye", read_commandline_flags(str(self.mock_gta)))

        # Install pack superhero_imba (12 built-in C# mods)
        with patch("carbon_backend.mod_installer.ensure_core_dependencies", return_value=([], [])):
            pack_res = install_pack(
                "superhero_imba",
                gta_path=str(self.mock_gta),
                settings_path=self.settings_xml,
                data_dir=self.data_dir,
                config_path=self.config_path,
            )
        self.assertTrue(pack_res["ok"])
        self.assertIn("flash_speedster", pack_res["skipped"])
        self.assertEqual(len(pack_res["installed"]), 11)

        # Uninstall a mod cleanly
        u_res = uninstall_mod("flash_speedster", str(self.mock_gta), self.data_dir, self.config_path)
        self.assertTrue(u_res["ok"])
        self.assertFalse(cs_file.is_file())
        self.assertNotIn("flash_speedster", load_manifest(self.data_dir))

        cat = get_catalog_view(self.data_dir, str(self.mock_gta))
        self.assertEqual(len(cat["custom_mods"]), 1)

    def test_fastapi_endpoints_smoke(self) -> None:
        app = create_app()
        client = TestClient(app)

        with patch("carbon_backend.app.get_system_status", return_value={"gta_found": True, "gta_path": str(self.mock_gta)}):
            r = client.get("/api/status")
            self.assertEqual(r.status_code, 200)
            self.assertTrue(r.json()["gta_found"])

        with patch("carbon_backend.app.get_catalog_view", return_value=get_catalog_view(self.data_dir, str(self.mock_gta))):
            r = client.get("/api/mods")
            self.assertEqual(r.status_code, 200)
            self.assertEqual(len(r.json()["mods"]), 98)

        r = client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Carbon Launcher", r.text)

    def test_direct_asi_and_auto_extract_zip(self) -> None:
        from carbon_backend.mod_installer import _auto_extract_zip

        # Test auto_extract on nested mock mod archive
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("Gears/Gears.asi", b"ASI")
            zf.writestr("Gears/ManualTransmission/settings.ini", b"CFG")
            zf.writestr("Gears/scripts/Helper.dll", b"DLL")
            zf.writestr("Gears/README.txt", b"SKIP")
            zf.writestr("Gears/debug.pdb", b"SKIP")
        buf.seek(0)
        with zipfile.ZipFile(buf, "r") as zf:
            extracted = _auto_extract_zip(zf, self.mock_gta)
        self.assertIn("Gears.asi", extracted)
        self.assertIn("ManualTransmission/settings.ini", extracted)
        self.assertIn("scripts/Helper.dll", extracted)
        self.assertFalse((self.mock_gta / "README.txt").exists())
        self.assertFalse((self.mock_gta / "debug.pdb").exists())

        # Test direct .asi GitHub release install (mock download)
        def fake_dl(url, dest, timeout=60):
            Path(dest).parent.mkdir(parents=True, exist_ok=True)
            Path(dest).write_bytes(b"FAKE_DISARM_ASI" * 20)
            return Path(dest)

        with patch("carbon_backend.mod_installer._resolve_github_asset", return_value=("https://example.com/Disarm.asi", "Disarm.asi", "v1.0.0")), \
             patch("carbon_backend.mod_installer._download_file", side_effect=fake_dl), \
             patch("carbon_backend.mod_installer.ensure_core_dependencies", return_value=([], [])):
            res = install_mod("gta4_disarm", str(self.mock_gta), self.settings_xml, self.data_dir, self.config_path)
            self.assertTrue(res["ok"])
            self.assertTrue((self.mock_gta / "Disarm.asi").is_file())

    def test_all_107_webp_covers_exist(self) -> None:
        import hashlib
        covers_dir = Path(__file__).resolve().parent.parent / "web" / "covers"
        self.assertTrue((covers_dir / "hero.webp").is_file())
        expected = ["hero.webp"] + [f"{m['id']}.webp" for m in MOD_CATALOG] + [f"pack_{p['id']}.webp" for p in MOD_PACKS]
        self.assertEqual(len(expected), 107)
        mod_hashes = set()
        for name in expected:
            p = covers_dir / name
            self.assertTrue(p.is_file(), f"Missing cover: {name}")
            raw = p.read_bytes()
            header = raw[:12]
            self.assertEqual(header[:4], b"RIFF", f"Invalid RIFF header: {name}")
            self.assertEqual(header[8:12], b"WEBP", f"Invalid WEBP header: {name}")
            if name != "hero.webp" and not name.startswith("pack_"):
                mod_hashes.add(hashlib.sha256(raw).hexdigest())
        self.assertEqual(len(mod_hashes), 98, f"Expected 98 UNIQUE mod cover hashes, got {len(mod_hashes)}")

    def test_all_98_mods_have_control_tutorials(self) -> None:
        from carbon_backend.mod_tutorials import MOD_TUTORIALS, build_gta5mods_tutorial

        for mod in MOD_CATALOG:
            mid = mod["id"]
            self.assertIn(mid, MOD_TUTORIALS, f"Missing tutorial for {mid}")
            tut = MOD_TUTORIALS[mid]
            self.assertIsInstance(tut.get("controls"), list)
            self.assertGreaterEqual(len(tut["controls"]), 1, f"No controls for {mid}")
            for ctrl in tut["controls"]:
                self.assertTrue(ctrl.get("keys"), f"Empty keys in tutorial for {mid}")
                self.assertTrue(ctrl.get("action"), f"Empty action in tutorial for {mid}")
            self.assertGreaterEqual(len(tut.get("steps", [])), 2, f"Too few steps for {mid}")
            self.assertTrue(tut.get("tip"), f"Missing tip for {mid}")

        cat = get_catalog_view(self.data_dir, str(self.mock_gta))
        self.assertEqual(len(cat["mods"]), 98)
        for m in cat["mods"]:
            self.assertIn("tutorial", m)
            self.assertGreaterEqual(len(m["tutorial"]["controls"]), 1)

        # Dynamic GTA5-Mods.ru script tutorial hotkey parsing
        stut = build_gta5mods_tutorial(
            "scripts", "Cool Trainer", "Controls:\nPress F9 to open menu\nCtrl + K to spawn", ["Script"], []
        )
        all_keys = " ".join(c["keys"] for c in stut["controls"])
        self.assertIn("F9", all_keys)
        self.assertIn("Ctrl + K", all_keys)

        # Dynamic GTA5-Mods.ru Add-On vehicle tutorial
        vtut = build_gta5mods_tutorial(
            "vehicles", "BMW M5 [Add-On]", "Spawn name: bmwm5f90", ["Add-On", "BMW"], ["bmwm5f90"]
        )
        self.assertTrue(any("bmwm5f90" in c["keys"] for c in vtut["controls"]))
        self.assertTrue(any("dlclist.xml" in s for s in vtut["steps"]))

    def test_gta5mods_parser_and_smart_deployer(self) -> None:
        from carbon_backend.gta5mods_client import deploy_staged_mod, parse_listing_html

        sample_html = """
        <div class="file-list-obj">
          <a class="preview" href="/ru/vehicles/2017-nissan-gtr-nismo">
            <img src="https://img.gta5-mods.com/q75-w500-h333-cfill/images/gtr/main.jpg" />
            <ul class="categories"><li>Автомобили</li><li>Nissan</li><li>Add-On</li></ul>
            <div class="stats">
              <div><span title="4.85 star rating"><span class="fa fa-star"></span> 4.85</span></div>
              <div><span title="1 500 000 загрузки"><span class="fa fa-download"></span> 1 500 000</span></div>
            </div>
          </a>
          <div class="details">
            <div class="top"><div class="name"><a href="/ru/vehicles/2017-nissan-gtr-nismo">2017 Nissan GTR [Add-On]</a></div><div class="version">1.2</div></div>
            <div class="bottom"><a href="/ru/users/y97y">y97y</a></div>
          </div>
        </div>
        """
        parsed = parse_listing_html(sample_html)
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0]["slug"], "2017-nissan-gtr-nismo")
        self.assertEqual(parsed[0]["category"], "vehicles")
        self.assertEqual(parsed[0]["author"], "y97y")
        self.assertEqual(parsed[0]["version"], "1.2")
        self.assertIn("Add-On", parsed[0]["tags"])
        self.assertIn("img.gta5-mods.com", parsed[0]["image"])

        # Test Add-On dlc.rpf smart deploy (mocking RPF7 & auto-deps)
        stage_addon = self.root / "stage_addon"
        (stage_addon / "gtr17").mkdir(parents=True)
        (stage_addon / "gtr17" / "dlc.rpf").write_bytes(b"DLC_RPF_MOCK")
        with patch("carbon_backend.gta5mods_client.rpf_add_dlc", return_value={"ok": True, "changed": True}) as mock_add, \
             patch("carbon_backend.gta5mods_client.ensure_core_dependencies", return_value=(["RageOpenV"], [])):
            files, dlcs, rpf_targets, note, auto_inst, warns = deploy_staged_mod(
                stage_addon, "2017-nissan-gtr-nismo", self.mock_gta, data_dir=self.data_dir
            )
            mock_add.assert_called_once()
        self.assertIn("mods/update/x64/dlcpacks/gtr17/dlc.rpf", files)
        self.assertIn("gtr17", dlcs)
        self.assertIn("dlclist:gtr17", rpf_targets)
        self.assertTrue((self.mock_gta / "mods" / "update" / "x64" / "dlcpacks" / "gtr17" / "dlc.rpf").is_file())
        self.assertIn("dlclist.xml", note)

        # Test Replace fallback deploy
        stage_rep = self.root / "stage_rep"
        stage_rep.mkdir()
        (stage_rep / "adder.ytf").write_bytes(b"YTF")
        files2, dlcs2, rpf2, _, _, _ = deploy_staged_mod(
            stage_rep, "cool-replace-car", self.mock_gta, data_dir=self.data_dir
        )
        self.assertEqual(dlcs2, [])
        self.assertEqual(rpf2, [])
        self.assertTrue(any("_carbon_gta5mods/cool-replace-car/adder.ytf" in f for f in files2))

        # Smoke test FastAPI endpoint with mock
        app = create_app()
        client = TestClient(app)
        with patch("carbon_backend.app.browse_gta5mods", return_value={"items": parsed, "page": 1, "has_next": True}):
            r = client.get("/api/gta5mods/browse?category=vehicles")
            self.assertEqual(r.status_code, 200)
            self.assertEqual(len(r.json()["items"]), 1)

    def test_colored_map_and_oiv_deploy_filters_backups_and_old_versions(self) -> None:
        from carbon_backend.gta5mods_client import deploy_staged_mod

        # Mimic exact 4K Satellite View Map layout
        stage_map = self.root / "stage_map"
        (stage_map / "MAP").mkdir(parents=True)
        (stage_map / "MAP" / "dlc.rpf").write_bytes(b"MAP_DLC_RPF")
        (stage_map / "radar satalite view" / "BACKUP FILES").mkdir(parents=True)
        (stage_map / "radar satalite view" / "minimap.rpf").write_bytes(b"NEW_MINIMAP")
        (stage_map / "radar satalite view" / "BACKUP FILES" / "minimap.rpf").write_bytes(b"OLD_BACKUP")
        (stage_map / "Copy to scripts folder" / "Radar Zoom").mkdir(parents=True)
        (stage_map / "Copy to scripts folder" / "Radar Zoom" / "RadarZoom.dll").write_bytes(b"DLL")
        (stage_map / "Copy to scripts folder" / "Radar Zoom" / "RadarZoom.ini").write_bytes(b"INI")

        with patch("carbon_backend.gta5mods_client.rpf_add_dlc", return_value={"ok": True, "changed": True}) as mock_dlc, \
             patch("carbon_backend.gta5mods_client.rpf_put_file", return_value={"ok": True}) as mock_put, \
             patch("carbon_backend.gta5mods_client.ensure_core_dependencies", return_value=(["RageOpenV", "SHVDN 3"], [])):
            files, dlcs, rpf_targets, note, auto_inst, _ = deploy_staged_mod(
                stage_map, "satalite-view-map", self.mock_gta, data_dir=self.data_dir
            )
            mock_dlc.assert_called_once_with(self.mock_gta, "map", data_dir=self.data_dir)
            mock_put.assert_called_once()
            put_src = Path(mock_put.call_args.args[3])
            self.assertNotIn("BACKUP", str(put_src).upper())
            self.assertEqual(mock_put.call_args.args[1], "x64e.rpf")
            self.assertIn("minimap.rpf", mock_put.call_args.args[2])

        self.assertIn("map", dlcs)
        self.assertIn("scripts/RadarZoom.dll", files)
        self.assertIn("scripts/RadarZoom.ini", files)
        self.assertTrue((self.mock_gta / "scripts" / "RadarZoom.dll").is_file())

        # Mimic ERO 1.9.4 + Old ver. 1.9.3 layout
        stage_ero = self.root / "stage_ero"
        (stage_ero / "Old ver. 1.9.3").mkdir(parents=True)
        (stage_ero / "ERO1.9.4.oiv").write_bytes(b"OIV_NEW")
        (stage_ero / "Old ver. 1.9.3" / "ERO1.9.3.oiv").write_bytes(b"OIV_OLD")

        with patch("carbon_backend.gta5mods_client.rpf_install_oiv", return_value={"ok": True, "applied": 3, "touched_rpfs": ["update\\update.rpf"], "dlc_items": [], "warnings": []}) as mock_oiv, \
             patch("carbon_backend.gta5mods_client.ensure_core_dependencies", return_value=(["RageOpenV"], [])):
            files_e, _, rpf_e, note_e, _, _ = deploy_staged_mod(
                stage_ero, "euphoria-ragdoll-overhaul-ero", self.mock_gta, data_dir=self.data_dir
            )
            mock_oiv.assert_called_once()
            self.assertTrue(str(mock_oiv.call_args.args[1]).endswith("ERO1.9.4.oiv"))
        self.assertIn("oiv:update\\update.rpf", rpf_e)
        self.assertIn(".oiv", note_e)

    def test_rpf_engine_real_rpf7_and_oiv_sandboxed(self) -> None:
        from carbon_backend.rpf_engine import (
            rpf_add_dlc,
            rpf_create_test_rpf,
            rpf_install_oiv,
            rpf_list_dlc,
            rpf_put_file,
            rpf_remove_dlc,
        )

        # Remove mock GTA5.exe so CodeWalker uses OPEN test RPFs cleanly without retail key scan
        (self.mock_gta / "GTA5.exe").unlink(missing_ok=True)
        (self.mock_gta / "update").mkdir(parents=True, exist_ok=True)
        rpf_create_test_rpf(self.mock_gta / "update" / "update.rpf", data_dir=self.data_dir)
        rpf_create_test_rpf(self.mock_gta / "x64e.rpf", data_dir=self.data_dir)

        # 1. Auto-copy update.rpf -> mods\update\update.rpf + add 'map' to dlclist.xml
        rpf_add_dlc(self.mock_gta, "map", data_dir=self.data_dir)
        self.assertTrue((self.mock_gta / "mods" / "update" / "update.rpf").is_file())
        self.assertIn("map", rpf_list_dlc(self.mock_gta, data_dir=self.data_dir))

        # 2. Remove 'map' from dlclist.xml
        rpf_remove_dlc(self.mock_gta, "map", data_dir=self.data_dir)
        self.assertNotIn("map", rpf_list_dlc(self.mock_gta, data_dir=self.data_dir))

        # 3. Inject minimap.rpf into mods\x64e.rpf -> levels\gta5\minimap.rpf
        fake_mini = self.root / "minimap.rpf"
        fake_mini.write_bytes(b"FAKE_MINIMAP_CONTENT" * 10)
        put_res = rpf_put_file(self.mock_gta, "x64e.rpf", r"levels\gta5\minimap.rpf", fake_mini, data_dir=self.data_dir)
        self.assertTrue(put_res["ok"])
        self.assertTrue((self.mock_gta / "mods" / "x64e.rpf").is_file())

        # 4. Install synthetic .oiv package adding a file + XML dlclist entry
        oiv_path = self.root / "test_mod.oiv"
        assembly = """<?xml version="1.0" encoding="UTF-8"?>
<package version="2.0" target="Five">
  <metadata><name>Test OIV</name></metadata>
  <content>
    <archive path="update\\update.rpf" createIfNotExist="False" type="RPF7">
      <add source="behaviours.xml">\\common\\data\\naturalmotion\\behaviours.xml</add>
      <xml path="common\\data\\dlclist.xml">
        <add xpath="/SMandatoryPacksData/Paths">
          <Item>dlcpacks:/oivtest/</Item>
        </add>
      </xml>
    </archive>
  </content>
</package>"""
        with zipfile.ZipFile(oiv_path, "w") as zf:
            zf.writestr("assembly.xml", assembly)
            zf.writestr("content/behaviours.xml", "<Behaviours />")
        oiv_res = rpf_install_oiv(self.mock_gta, oiv_path, data_dir=self.data_dir)
        self.assertTrue(oiv_res["ok"])
        self.assertGreaterEqual(oiv_res["applied"], 2)
        self.assertIn("oivtest", rpf_list_dlc(self.mock_gta, data_dir=self.data_dir))

    def test_shvdn37_loader_and_outdated_guard(self) -> None:
        from carbon_backend.gta_detector import get_core_status
        from carbon_backend.gta5mods_client import parse_listing_html
        from carbon_backend.mod_installer import _extract_with_rules, repair_all_mods, save_manifest

        # 1. SHVDN 3.7 nightly renamed ScriptHookVDotNet.asi -> ScriptHookVDotNet-Loader.asi
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as zf:
            zf.writestr("ScriptHookVDotNet-Loader.asi", b"LOADER")
            zf.writestr("ScriptHookVDotNet.dll", b"CORE")
            zf.writestr("ScriptHookVDotNet3.dll", b"V3")
        buf.seek(0)
        with zipfile.ZipFile(buf, "r") as zf:
            extracted = _extract_with_rules(zf, MOD_BY_ID["shvdn3_nightly"]["extract_rules"], self.mock_gta)
        self.assertIn("ScriptHookVDotNet-Loader.asi", extracted)
        self.assertIn("ScriptHookVDotNet.dll", extracted)
        self.assertTrue(get_core_status(self.mock_gta)["shvdn"])

        # 2. Parser marks OUTDATED mods
        html = """
        <div class="file-list-obj">
          <a class="preview" href="/ru/misc/world-of-variety"><img src="https://img.gta5-mods.com/x.jpg" /></a>
          <div class="details"><div class="top"><div class="name"><a href="/ru/misc/world-of-variety">World of Variety (CURRENTLY OUTDATED)</a></div></div></div>
        </div>
        """
        items = parse_listing_html(html)
        self.assertTrue(items[0]["outdated"])

        # 3. repair_all_mods skips OUTDATED entries with warning
        save_manifest({
            "g5m_wov": {
                "id": "g5m_wov",
                "name": "World of Variety (CURRENTLY OUTDATED)",
                "source_type": "gta5mods",
                "slug": "world-of-variety",
                "files": ["_carbon_gta5mods/world-of-variety/wov.oiv"],
            }
        }, self.data_dir)
        g5m_cache = self.data_dir / "cache" / "gta5mods"
        g5m_cache.mkdir(parents=True, exist_ok=True)
        (g5m_cache / "world-of-variety_test.zip").write_bytes(b"MOCK")
        with patch("carbon_backend.mod_installer.ensure_core_dependencies", return_value=([], [])):
            rep = repair_all_mods(str(self.mock_gta), self.data_dir, self.config_path)
        self.assertEqual(rep["repaired_mods"], [])
        self.assertTrue(any("OUTDATED" in w for w in rep["warnings"]))

    def test_apply_map_dlc_detection_and_injection(self) -> None:
        from carbon_backend.rpf_engine import rpf_apply_map_dlc, rpf_create_test_rpf

        (self.mock_gta / "GTA5.exe").unlink(missing_ok=True)
        normal_dlc = self.root / "normal_dlc.rpf"
        rpf_create_test_rpf(normal_dlc, data_dir=self.data_dir)
        res_normal = rpf_apply_map_dlc(self.mock_gta, normal_dlc, data_dir=self.data_dir)
        self.assertTrue(res_normal["ok"])
        self.assertFalse(res_normal["is_map_dlc"])

        # Build mock update.rpf with nested scaleform_generic.rpf and a mock map dlc.rpf with minimap_0_0.ytd
        # via deploy_staged_mod mock check (real binary YTD injection verified on live roundtrip).
        from carbon_backend.gta5mods_client import deploy_staged_mod
        stage_map = self.root / "stage_satmap"
        (stage_map / "MAP").mkdir(parents=True)
        (stage_map / "MAP" / "dlc.rpf").write_bytes(b"MOCK_DLC")
        with patch("carbon_backend.gta5mods_client.rpf_apply_map_dlc", return_value={"ok": True, "is_map_dlc": True, "injected_ytds": ["minimap_0_0.ytd"], "injected_meta": ["common\\data\\ui\\mapzoomdata.meta"]}) as mock_map, \
             patch("carbon_backend.gta5mods_client.rpf_add_dlc") as mock_add_dlc, \
             patch("carbon_backend.gta5mods_client.ensure_core_dependencies", return_value=([], [])):
            files, dlcs, rpf_targets, _, _, _ = deploy_staged_mod(stage_map, "satalite-view-map", self.mock_gta, data_dir=self.data_dir)
            mock_map.assert_called_once()
            mock_add_dlc.assert_not_called()
        self.assertIn("scaleform_map:1_ytd", rpf_targets)


if __name__ == "__main__":
    unittest.main(verbosity=2)
