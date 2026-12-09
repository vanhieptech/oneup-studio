"""onset-check.py: pure matching/silence logic always runs; the librosa CLI test runs only when the venv exists."""
import importlib.util, json, math, random, struct, subprocess, sys, tempfile, unittest, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import paths as P  # noqa: E402

spec = importlib.util.spec_from_file_location("onset_check", ROOT / "pipeline/scripts/onset-check.py")
oc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oc)


def write_clicks(path, times, dur=3.5, sr=44100):
    rnd = random.Random(7)  # deterministic noise
    n = int(dur * sr)
    buf = [0.0] * n
    for t in times:
        i0 = int(t * sr)
        for k in range(int(0.03 * sr)):
            if i0 + k < n:
                buf[i0 + k] += (rnd.random() * 2 - 1) * math.exp(-k / (0.006 * sr)) * 0.8
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, v)) * 32767)) for v in buf))


class Pure(unittest.TestCase):
    def test_match_ok_late_missing(self):
        rows = oc.match_expected([1.0, 2.1], [1.0, 2.0, 5.0], fps=60, tol_frames=3)
        self.assertEqual([r["status"] for r in rows], ["ok", "late", "missing"])
        self.assertAlmostEqual(rows[1]["delta_frames"], 6.0, places=1)
        self.assertIsNone(rows[2]["onset"])

    def test_match_early(self):
        rows = oc.match_expected([0.9], [1.0], fps=60, tol_frames=3)
        self.assertEqual(rows[0]["status"], "early")

    def test_silent_runs(self):
        db = [-10, -60, -60, -60, -10, -60, -10]
        self.assertEqual(oc.find_silent_runs(db, 0.1, -45, 0.25), [(0.1, 0.4)])
        self.assertEqual(oc.find_silent_runs(db, 0.1, -45, 0.5), [])
        self.assertEqual(oc.find_silent_runs([-60, -60, -60], 0.2, -45, 0.5), [(0.0, 0.6)])


@unittest.skipUnless(P.LIBROSA_PYTHON and Path(P.LIBROSA_PYTHON).exists(), "librosa venv not installed (LIBROSA_PYTHON)")
class Cli(unittest.TestCase):
    def run_cli(self, wav, *args):
        return subprocess.run([P.LIBROSA_PYTHON, str(ROOT / "pipeline/scripts/onset-check.py"), str(wav), "--json", *args],
                              capture_output=True, text=True, timeout=180)

    def test_synthetic_clicks_within_tolerance(self):
        with tempfile.TemporaryDirectory() as td:
            wav = Path(td) / "clicks.wav"
            write_clicks(wav, [0.5, 1.5, 2.5])
            r = self.run_cli(wav, "--expect", "0.5,1.5,2.5", "--silences", "0.4")
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            out = json.loads(r.stdout)
            self.assertEqual([m["status"] for m in out["matches"]], ["ok", "ok", "ok"])
            self.assertTrue(any(s[0] < 1.0 and s[1] > 1.2 for s in out["silences"]), out["silences"])

    def test_wrong_plan_fails(self):
        with tempfile.TemporaryDirectory() as td:
            wav = Path(td) / "clicks.wav"
            write_clicks(wav, [0.5, 1.5, 2.5])
            r = self.run_cli(wav, "--expect", "0.5,1.7,2.9")  # 1.7 is 0.2 s after the real click, 2.9 is 0.4 s after
            self.assertEqual(r.returncode, 1, r.stderr + r.stdout)
            self.assertEqual([m["status"] for m in json.loads(r.stdout)["matches"]], ["ok", "early", "missing"])


if __name__ == "__main__":
    unittest.main()
