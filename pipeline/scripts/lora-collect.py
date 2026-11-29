#!/usr/bin/env python3
"""Collect clean 4–10s clips from voice-direct / listen takes for LoRA hiep-oneup-v1 (Pha 3).

  python3 pipeline/scripts/lora-collect.py [--out $ONEUP_TOOLS_DIR/voices/hiep-oneup-v1/dataset] [--dry-run]

Does NOT train. Writes a manifest + copies candidate WAVs for Colab Pro training (gate Hiệp).
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths as P


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(P.TOOLS_DIR / "voices" / "hiep-oneup-v1" / "dataset"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    out = Path(args.out)
    candidates = []
    # hiep refs (already clean 4-block)
    for wav in sorted((P.VOICE_REFS).glob("hiep-*.wav")):
        candidates.append({"src": str(wav), "kind": "ref", "id": wav.stem})
    # listen / direct work dirs
    work = P.VOICE_WORK_DIR
    if work.is_dir():
        for wav in work.rglob("_listen*.wav"):
            candidates.append({"src": str(wav), "kind": "listen", "id": wav.parent.name + "-" + wav.stem})
        for wav in work.rglob("*direct*.wav"):
            candidates.append({"src": str(wav), "kind": "direct", "id": wav.stem})
    print(f"lora-collect: {len(candidates)} candidate(s) → {out}")
    if args.dry_run:
        for c in candidates[:20]:
            print(" ", c)
        return 0
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    for c in candidates:
        src = Path(c["src"])
        if not src.is_file():
            continue
        dst = out / f"{c['id']}{src.suffix}"
        if not dst.exists():
            shutil.copy2(src, dst)
        manifest.append({**c, "dst": str(dst)})
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out.parent / "README.md").write_text(
        "# hiep-oneup-v1 LoRA dataset\n\n"
        "1. Review WAVs in `dataset/` (keep 4–10s clean speech).\n"
        "2. Train LoRA on Colab Pro (VieNeu / compatible backbone).\n"
        "3. Place checkpoint under this folder; wire via `paths.py` / env.\n"
        "Gate: Hiệp only — agent does not train remotely.\n",
        encoding="utf-8",
    )
    print(f"wrote {len(manifest)} files + manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
