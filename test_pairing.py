import os
import tempfile
import unittest
from pathlib import Path

from process_folder import get_sidecars


class PairingTests(unittest.TestCase):
    def pairs(self, media, sidecars):
        with tempfile.TemporaryDirectory() as folder:
            for name in media:
                (Path(folder) / name).write_bytes(b"\xff\xd8")
            for name in sidecars:
                (Path(folder) / (name + ".json")).write_text("{}")
            pairs = get_sidecars(folder, "edited")
            return {Path(js).stem: os.path.basename(src) if src else None
                    for js, src in pairs}

    def test_each_sidecar_gets_its_own_media(self):
        for suffix in ("", ".supplemental-metadata", ".supplemental", ".suppl", ".supp"):
            with self.subTest(suffix=suffix):
                base = "a.b.jpg" + suffix
                expected = {base: "a.b.jpg", base + "(1)": "a.b(1).jpg",
                            base + "(23)": "a.b (23).jpg"}
                self.assertEqual(self.pairs(expected.values(), expected), expected)

    def test_no_guessing(self):
        for sidecar, media in [
            ("a.jpg.supplemental-metadata(2)", ["a.jpg", "a(1).jpg", "a(20).jpg"]),
            ("a.jpg(1)", ["a(1).jpg", "a (1).jpg"]),
            ("a.jpg", ["a(1).jpg", "a(2)-edited.jpg"]),
            ("a(1).jpg", ["a(1)(2).jpg"]),
        ]:
            with self.subTest(sidecar=sidecar):
                self.assertEqual(self.pairs(media, [sidecar]), {sidecar: None})

    def test_other_names(self):
        expected = {"photo.jpg": "photo-edited.jpg", "IMG..": "IMG.jpeg",
                    "trip (1).jpg.supp": "trip (1).jpg", "x.h": "x.h.jpeg",
                    "y.JPG (3)": "y(3).jpg", "z(1).jpg": "z(1)-edited.jpg"}
        self.assertEqual(self.pairs(expected.values(), expected), expected)
