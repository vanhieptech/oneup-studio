#!/usr/bin/env python3
"""onset-check.py: measure where sounds really start in a rendered file and compare with the plan (librosa).

  python3 pipeline/scripts/onset-check.py <final.mp4|wav> --expect 1.20,3.45,7.80 [--fps 60] [--tol-frames 3]
  python3 pipeline/scripts/onset-check.py <final.mp4|wav> --silences 0.5 [--silence-db -45]
  python3 pipeline/scripts/onset-check.py <final.mp4|wav> --json

Why: aesthetic rule S3/S5 (skills/video-shotcraft): after the timeline moves, SFX must be re-pinned, and the
output audio track can lag the picture (AAC priming, about 1.3 frames at 30 fps). This measures the real lag
instead of guessing. Exit 1 when any expected time has no onset within the window or is off by more than
--tol-frames; exit 2 when librosa or ffmpeg is missing.

Caveats (not calibrated on a real clip yet, run it on one before trusting the defaults):
- Detection is on the full mix. A SFX buried under voice, or a voice syllable next to the SFX, can win the match.
  Pass the SFX-only stem when you have one.
- A plan time is the hit's start; the detector reports the strongest onset peak, which sits a little after the
  true attack on slow sounds. Treat a small constant positive delta as a bias, not as drift.
- --silence-db is an absolute dBFS threshold of RMS; room tone (DL-092) is not digital zero, so tune it.

librosa lives in its own venv (pipeline/paths.py LIBROSA_PYTHON, ~/oneup-tools/librosa-venv); this script
re-executes itself there when the current interpreter has no librosa.
"""
import argparse, json, os, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
import paths as P  # noqa: E402

HOP = 128  # samples; 2.9 ms at 44.1 kHz


def match_expected(onsets, expected, fps, tol_frames=3.0, window=0.25):
    """For each expected time (s) take the nearest onset within `window` s. Pure function, no numpy.
    Returns rows {expected, onset, delta_frames, status} where status is ok | late/early | missing."""
    rows = []
    for t in expected:
        near = [o for o in onsets if abs(o - t) <= window]
        if not near:
            rows.append({"expected": t, "onset": None, "delta_frames": None, "status": "missing"})
            continue
        o = min(near, key=lambda x: abs(x - t))
        d = (o - t) * fps
        status = "ok" if abs(d) <= tol_frames else ("late" if d > 0 else "early")
        rows.append({"expected": t, "onset": round(o, 4), "delta_frames": round(d, 2), "status": status})
    return rows


def find_silent_runs(db_values, hop_s, thresh_db, min_sec):
    """Runs of consecutive frames below thresh_db lasting at least min_sec. Returns [(start_s, end_s)]."""
    runs, start = [], None
    for i, v in enumerate(db_values):
        if v < thresh_db:
            if start is None:
                start = i
        elif start is not None:
            if (i - start) * hop_s >= min_sec:
                runs.append((round(start * hop_s, 3), round(i * hop_s, 3)))
            start = None
    if start is not None and (len(db_values) - start) * hop_s >= min_sec:
        runs.append((round(start * hop_s, 3), round(len(db_values) * hop_s, 3)))
    return runs


def _load_librosa_or_reexec():
    try:
        import librosa  # noqa: F401
        return librosa
    except ImportError:
        py = P.LIBROSA_PYTHON
        if py and Path(py).exists() and not os.environ.get("ONSET_CHECK_REEXEC") and Path(py).resolve() != Path(sys.executable).resolve():
            env = dict(os.environ, ONSET_CHECK_REEXEC="1")
            sys.exit(subprocess.call([py, str(Path(__file__).resolve()), *sys.argv[1:]], env=env))
        print("✖ librosa not found. Create the venv: uv venv --python python3.12 ~/oneup-tools/librosa-venv && "
              "uv pip install --python ~/oneup-tools/librosa-venv/bin/python librosa  (or set LIBROSA_PYTHON)", file=sys.stderr)
        sys.exit(2)


def _to_wav(src, tmpdir):
    if Path(src).suffix.lower() in (".wav", ".flac", ".ogg"):
        return str(src)
    out = str(Path(tmpdir) / "audio.wav")
    r = subprocess.run([P.FFMPEG_BIN, "-v", "error", "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "44100", out],
                       capture_output=True, text=True)
    if r.returncode != 0 or not Path(out).exists():
        print(f"✖ ffmpeg could not read audio from {src}: {r.stderr.strip()[:200]}", file=sys.stderr)
        sys.exit(2)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("media")
    ap.add_argument("--expect", default="", help="comma-separated planned hit times in seconds")
    ap.add_argument("--fps", type=float, default=60.0, help="frame rate used to express deltas (default 60)")
    ap.add_argument("--tol-frames", type=float, default=3.0)
    ap.add_argument("--window", type=float, default=0.25, help="search window around each expected time, seconds")
    ap.add_argument("--silences", type=float, default=0.0, help="report quiet runs of at least this many seconds")
    ap.add_argument("--silence-db", type=float, default=-45.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    if not Path(a.media).is_file():
        print(f"✖ no such file: {a.media}", file=sys.stderr)
        return 2
    try:
        expected = [float(x) for x in a.expect.split(",") if x.strip()]
    except ValueError:
        print("✖ --expect must be comma-separated numbers (seconds)", file=sys.stderr)
        return 2

    librosa = _load_librosa_or_reexec()
    import numpy as np
    with tempfile.TemporaryDirectory() as td:
        y, sr = librosa.load(_to_wav(a.media, td), sr=None, mono=True)
    env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP)
    onsets = [float(t) for t in librosa.onset.onset_detect(onset_envelope=env, sr=sr, hop_length=HOP, units="time")]
    result = {"media": a.media, "duration_s": round(len(y) / sr, 3), "sr": int(sr), "fps": a.fps,
              "onsets": [round(t, 4) for t in onsets]}
    rows = match_expected(onsets, expected, a.fps, a.tol_frames, a.window) if expected else []
    result["matches"] = rows
    if a.silences > 0:
        rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
        db = 20.0 * np.log10(np.maximum(rms, 1e-9))
        result["silences"] = find_silent_runs([float(v) for v in db], 512 / sr, a.silence_db, a.silences)

    bad = [r for r in rows if r["status"] != "ok"]
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"{a.media}: {result['duration_s']}s, {len(onsets)} onsets")
        for r in rows:
            d = "-" if r["delta_frames"] is None else f"{r['delta_frames']:+.2f}f"
            print(f"  {r['status']:<7} expected {r['expected']:.3f}s  onset {r['onset']}  delta {d}")
        if "silences" in result:
            print(f"  quiet runs ≥{a.silences}s below {a.silence_db} dBFS: {result['silences'] or 'none'}")
        if rows:
            print("PASS" if not bad else f"FAIL: {len(bad)}/{len(rows)} outside ±{a.tol_frames}f@{a.fps:g}fps")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
