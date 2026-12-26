"""Small offline regression suite. Numeric impulses are test data and produce no audio files."""

from pathlib import Path
import unittest, sys, tempfile
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from engine.audio import analyze, SR, save
from engine.timeline import build, template, read_map


def clicks(tempo=120):
    x = np.zeros(SR * 9, dtype="f4")
    x[(np.arange(0.2, 8.9, 60 / tempo) * SR).astype(int)] = 1
    return x


class Core(unittest.TestCase):
    def test_bpm(self):
        for bpm in (70, 85, 90, 100, 110, 120, 128, 140, 150, 162, 180):
            a = analyze(clicks(bpm))
            self.assertAlmostEqual(a["bpm"], bpm, delta=0.45)
            self.assertLess(abs(a["beats"][0]["seconds"] - 0.2), 0.03)

    def test_manual(self):
        a = analyze(clicks(), bpm=85, offset=0.17, drop=2.3)
        self.assertEqual(a["drop"]["frame"], 138)
        self.assertEqual(a["beats"][0]["frame"], 10)
        self.assertEqual(a["tempo_source"], "manual")

    def test_silence(self):
        a = analyze(np.zeros(SR * 3))
        self.assertIsNone(a["bpm"])
        self.assertIsNone(a["drop"])
        self.assertFalse(a["beats"])

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            data = analyze(clicks(), drop=1.5)
            save(data, d)
            b = read_map(Path(d) / "beats.json", 30)
            self.assertEqual(b["drop"]["frame"], 45)
            self.assertEqual(b["frames"], 270)

    def test_template_coverage(self):
        for f in (root / "templates").glob("*.json"):
            plan = build(analyze(clicks(), drop=3.123), template(str(f)))
            self.assertIn(round(3.123 * 60), [s["start"] for s in plan["shots"]])
            intervals = [range(s["start"], s["end"]) for s in plan["shots"]]
            self.assertEqual(
                [i for r in intervals for i in r], list(range(plan["frames"]))
            )


if __name__ == "__main__":
    unittest.main()
