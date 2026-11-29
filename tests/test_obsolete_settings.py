"""A kivezetett funkciók (térkép, menü, böngésző) beállításkulcsai: a régi settings.json-ból betöltéskor kiesnek, és egy régi
exportból sem kerülnek a motor beállításai közé; a megmaradó kulcsok érintetlenek."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import config
import preset_ops
from tests.stubs import make_engine

OLD_SETTINGS = {"menu_hotkey": "Shift+Tab", "map_hotkey": "F10", "map_interact_hotkey": "F11", "map_auto": False,
                "map_alpha": 0.5, "map_rect": [1, 2, 3, 4], "map_last": "woods", "map_learned": {"ujpalya": "terminal"},
                "web_rect": [5, 6, 7, 8], "tarkov_path": "C:/Games/Tarkov", "bookmarks": {"": [{"title": "x", "url": "https://x.hu"}]}}


class ObsoleteSettingsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(self.tmp, ignore_errors=True))

    def test_a_regi_settings_json_kivezetett_kulcsai_betolteskor_kiesnek(self):
        settings_file = self.tmp / "settings.json"
        settings_file.write_text(json.dumps({**OLD_SETTINGS, "night_strength": 42}), encoding="utf-8")
        with mock.patch.object(config, "SETTINGS_FILE", settings_file):
            loaded = config.load_settings()
        for key in OLD_SETTINGS:
            self.assertNotIn(key, loaded, key)
        self.assertEqual(loaded["night_strength"], 42)

    def test_a_regi_export_kivezetett_kulcsai_nem_kerulnek_a_motor_beallitasai_koze(self):
        eng, _ = make_engine(self, settings={"night_strength": 30})
        exported = json.loads(json.dumps(preset_ops.export_data(eng)))
        exported["settings"].update({**OLD_SETTINGS, "night_strength": 55})
        preset_ops.import_config(eng, exported, preset_ops.importable_config(exported), self.tmp / "regi.json")
        for key in OLD_SETTINGS:
            self.assertNotIn(key, eng.set, key)
        self.assertEqual(eng.set["night_strength"], 55)


if __name__ == "__main__":
    unittest.main()
