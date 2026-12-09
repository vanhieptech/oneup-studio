#!/usr/bin/env python3
"""Build a final clip from ONE source spec (content/clips/<clip>/final/spec.json).

  build-final.py <spec.json> [--stage voice-phrase|voice|plans|render|assemble|all]   (default all)
                 [--voice-mode auto|direct|vieneu|f5]   (or spec.voice.engine / voice_engine)
                 [--preview]   make-video v3: 540×960 CRF28, out/<id>-preview-540p.mp4 + contact-sheet.png (DL-094)
                 [--draft]     legacy alias of fast scale (still supported)
  voice-phrase: lines with {nhấn:} → voice-phrase-f5.py gen → F5 batches → pick → stitch (L-036); cached by final/voice-stt-<prefix>.json
                [--scenes b01,b01b,...]  partial preview: only these scene/section ids (parts left empty are dropped);
                                         outputs go to <final>/preview/ (plan-*-preview, timing-preview.json, <id>-preview.mp4)

Stages (each reuses cached output; edit the spec, never the generated files):
  voice    : every line -> the speaker profile's voice (rule-46). Default since DL-035: F5-TTS (hynt ViVoice, CC-BY-NC-SA,
             risk accepted) with synthetic refs (Hiệp: F5 · Thái Sơn, Omi: F5 · Mỹ Duyên), always via voice-prosody.py
             (phrase-level, leakage trim, 3 takes + STT pick). Lines without `phrases` become one phrase.
             Legacy profiles with engine vieneu-tts keep the DL-030/033 paths.
             cached in video-engine/public/voice/<key>.wav|json (key = engine+voice+ref+phrases)
  plans    : Remotion parts -> <final>/plan-<part>.voiced.json (timed from real audio, captions per line, lip-sync envelope)
             HyperFrames parts -> <final>/<dir>/index.html (from index.html.tpl) + <final>/out/<part>-voice.wav
  render   : npm run render (Remotion) / hyperframes render (explainer), then mux explainer voice
  assemble : xfade parts + acrossfade audio, in-house SFX, light grain (rule-20), -14 LUFS (rule-4), no music (rule-21)
Outputs: <final>/out/*.mp4 (gitignored) and <final>/<id>.mp4, timing.json (for STT/QA + script table).
"""
import hashlib, json, os, re, subprocess, sys, math, wave, struct
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import paths as P  # rule-65 canonical paths
REPO = str(P.ROOT)
VE = str(P.VE)
NODE_BIN = P.NODE_BIN
PY = P.VIENEU_PYTHON
FFMPEG = P.FFMPEG_BIN
FFPROBE = P.FFPROBE_BIN
HF_VER = P.HYPERFRAMES_VERSION
FPS = 30
XF = 0.35  # cross-part transition
INTER_CRF = 10  # per-part renders are intermediates: near-lossless so only the final encode is lossy (no double generation loss)


def beat_hash(scene: dict, voice_sha: str = "") -> str:
    """Stable per-beat fingerprint for rule-36 rebuild skip (DL-094)."""
    lines = scene.get("lines") or []
    line0 = lines[0] if lines else {}
    payload = [
        scene.get("id"),
        line0.get("text"),
        line0.get("emotion"),
        scene.get("framing"),
        scene.get("fx"),
        scene.get("sfx"),
        scene.get("props"),
        voice_sha,
    ]
    return hashlib.sha1(json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()[:16]


def load_build_cache(fdir: str) -> dict:
    p = os.path.join(fdir, "out", ".build-cache.json")
    if os.path.isfile(p):
        try:
            return json.load(open(p, encoding="utf-8"))
        except Exception:
            return {}
    return {}


def save_build_cache(fdir: str, cache: dict) -> None:
    os.makedirs(os.path.join(fdir, "out"), exist_ok=True)
    json.dump(cache, open(os.path.join(fdir, "out", ".build-cache.json"), "w"), ensure_ascii=False, indent=2)


def summarize_beat_cache(spec: dict, fdir: str) -> tuple[list[str], list[str]]:
    """Return (hits, rebuilt) scene ids vs previous .build-cache.json; rewrite cache."""
    old = load_build_cache(fdir).get("beats") or {}
    new, hits, rebuilt = {}, [], []
    vpre = spec.get("voice_prefix")
    for _, sc, l in all_lines(spec):
        key = l.get("_key") or ""
        vp = os.path.join(VE, "public/voice", key + ".wav") if key else ""
        vsha = _file_sha(vp)[:16] if vp and os.path.isfile(vp) else ""
        # scene-level hash (one line scenes typical)
        h = beat_hash(sc, vsha)
        sid = sc["id"]
        new[sid] = h
        if old.get(sid) == h:
            hits.append(sid)
        else:
            rebuilt.append(sid)
    save_build_cache(fdir, {"beats": new})
    print(f"cache hit: {len(hits)}/{len(new)} beats, rebuilt: {rebuilt}", flush=True)
    return hits, rebuilt


def render_cover_still(spec: dict, fdir: str) -> None:
    """Cover template A → cover/cover-a.png + cover.png (best-effort; skip if Remotion Cover missing)."""
    cover = spec.get("cover") or {}
    if not cover:
        return
    cdir = os.path.join(fdir, "cover")
    os.makedirs(cdir, exist_ok=True)
    props = os.path.join(cdir, "cover-props.json")
    json.dump(cover, open(props, "w"), ensure_ascii=False)
    out_a = os.path.join(cdir, "cover-a.png")
    out = os.path.join(fdir, "cover.png")
    try:
        sh(["npx", "remotion", "still", "src/index.ts", "Cover", out_a, f"--props={props}"], cwd=VE)
        if os.path.isfile(out_a):
            import shutil
            shutil.copy2(out_a, out)
            print(f"cover → {_rel(out)}", flush=True)
    except Exception as e:
        print(f"warn: cover still skipped ({e})", flush=True)


def make_contact_sheet(mp4: str, out_png: str, cols: int = 3, rows: int = 4) -> None:
    """Sparse frame grid for Gate 2 QA (L-001)."""
    if not os.path.isfile(mp4):
        return
    dur = float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp4], capture_output=True, text=True).stdout or "0")
    n = cols * rows
    if dur <= 0 or n < 1:
        return
    # tile filter: pick n frames evenly
    sel = "+".join(f"eq(n\\,{max(0, int(i * (dur * 30) / max(1, n - 1)))})" for i in range(n))
    vf = f"select='{sel}',scale=180:-1,tile={cols}x{rows}"
    try:
        sh([FFMPEG, "-y", "-loglevel", "error", "-i", mp4, "-vf", vf, "-frames:v", "1", "-update", "1", out_png])
        print(f"contact-sheet → {_rel(out_png)}", flush=True)
    except Exception as e:
        print(f"warn: contact-sheet skipped ({e})", flush=True)

def _rel(path):
    try:
        return os.path.relpath(path, REPO)
    except Exception:
        return path

def _file_sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

def _dir_sha(root, skip=frozenset({"node_modules", ".git", ".bundle-cache", "__pycache__"})):
    h = hashlib.sha256()
    for r, ds, fs in os.walk(root):
        ds[:] = sorted(d for d in ds if d not in skip)
        for fn in sorted(fs):
            p = os.path.join(r, fn)
            h.update(os.path.relpath(p, root).encode())
            h.update(open(p, "rb").read())
    return h.hexdigest()

def _split_scene_chunks(plan_obj):
    """Split a Remotion plan into transition-closed scene chunks for per-scene render caching.
    Scenes connected by non-'cut' transitions stay in the same chunk so Remotion renders the overlap seamlessly."""
    chunks = []
    for sc in plan_obj.get("scenes", []):
        tr = sc.get("transition")
        tr_type = tr.get("type", "cut") if isinstance(tr, dict) else (tr or "cut")
        if not chunks or tr_type == "cut":
            chunks.append([sc])
        else:
            chunks[-1].append(sc)
    return chunks

def _plan_chunk_sha(plan_obj, crf, scale, src_sha):
    h = hashlib.sha256()
    h.update(json.dumps({"engine": "remotion-chunk", "crf": crf, "scale": scale}, sort_keys=True).encode())
    h.update(src_sha.encode())
    h.update(json.dumps(plan_obj, sort_keys=True, ensure_ascii=False).encode())
    for sc in plan_obj.get("scenes", []):
        for d in sc.get("dialogue", []):
            src = (d.get("audio") or {}).get("src")
            if src:
                fp = os.path.join(VE, "public", src)
                if os.path.exists(fp):
                    h.update(src.encode()); h.update(_file_sha(fp).encode())
        for pr in sc.get("props", []):
            if pr.get("kind") == "plate" and pr.get("src"):
                fp = os.path.join(VE, "public", pr["src"])
                if os.path.exists(fp):
                    h.update(pr["src"].encode()); h.update(_file_sha(fp).encode())
    return h.hexdigest()[:16]

def _part_cache_key(q, crf, scale, src_sha):
    h = hashlib.sha256()
    h.update(json.dumps({"engine": q["engine"], "crf": crf, "scale": scale}, sort_keys=True).encode())
    if q["engine"] == "remotion":
        h.update(src_sha.encode())
        plan_txt = open(q["plan"], "rb").read()
        h.update(plan_txt)
        plan_obj = json.loads(plan_txt)
        for sc in plan_obj.get("scenes", []):
            for d in sc.get("dialogue", []):
                src = (d.get("audio") or {}).get("src")
                if src:
                    fp = os.path.join(VE, "public", src)
                    if os.path.exists(fp):
                        h.update(src.encode()); h.update(_file_sha(fp).encode())
            for pr in sc.get("props", []):
                if pr.get("kind") == "plate" and pr.get("src"):
                    fp = os.path.join(VE, "public", pr["src"])
                    if os.path.exists(fp):
                        h.update(pr["src"].encode()); h.update(_file_sha(fp).encode())
    else:
        h.update(HF_VER.encode())
        h.update(_dir_sha(q["dir"]).encode())
        vw = os.path.join(os.path.dirname(q["mp4"]), f"{q['id']}-voice.wav")
        if os.path.exists(vw):
            h.update(_file_sha(vw).encode())
    return h.hexdigest()[:16]

def sh(cmd, **kw):
    print("+", cmd if isinstance(cmd, str) else " ".join(cmd), flush=True)
    ff_dir = os.path.dirname(FFMPEG) if os.path.isabs(FFMPEG) else ""
    extra = ":".join(x for x in (NODE_BIN, ff_dir) if x)
    env = dict(os.environ, PATH=(extra + ":" if extra else "") + os.environ["PATH"])
    subprocess.run(cmd, shell=isinstance(cmd, str), check=True, env=env, **kw)

def profiles():
    d = os.path.join(VE, "src/characters/profiles")
    return {j["id"]: j for j in (json.load(open(os.path.join(d, f))) for f in os.listdir(d) if f.endswith(".json"))}

sys.path.insert(0, os.path.join(REPO, "pipeline/tts"))
import markup as MK  # DL-039 fillers/particles markup

def spoken(line):
    if line.get("phrases"): return MK.spoken(" ".join(re.sub(r"\[[^\]]*\]\s*", "", p["t"]) for p in line["phrases"]), line.get("speaker"))
    return line.get("say") or re.sub(r"\*\*|[“”\"]", "", line["text"]).replace("…", ",").strip()

def all_lines(spec):
    for p in spec["parts"]:
        for s in p.get("scenes", []) + p.get("sections", []):
            for l in s["lines"]:
                yield p, s, l

def voice_key(preset, emotion, text, take=1):
    return hashlib.sha1(json.dumps(["vieneu-tts", preset, emotion, text, 4] + ([take] if take != 1 else []), ensure_ascii=False).encode()).hexdigest()[:12]

def sync_shared():
    subprocess.run([sys.executable, str(P.SCRIPTS / "sync-shared.py")], check=True)

def stage_voice(spec):
    prof = profiles(); jobs = []; pjobs = []
    vpre = spec.get("voice_prefix")
    for _, sc, l in all_lines(spec):
        if l.get("voice_file"):  # pre-voiced take (picked by STT outside the pipeline); <key>.wav/.json under public/voice
            l["_key"] = os.path.splitext(os.path.basename(l["voice_file"]))[0]
            if not os.path.exists(os.path.join(VE, "public/voice", l["_key"] + ".wav")): raise SystemExit(f"missing voice_file {l['voice_file']} (see media/MANIFEST.json)")
            continue
        if vpre:  # DL-087/DL-088: auto-reuse <voice_prefix>-<line>.wav from voice-phrase-f5 / voice-direct / voice-vieneu
            li = sc["lines"].index(l)
            lkey = sc["id"] + ("abcdef"[li] if len(sc["lines"]) > 1 else "")
            cand = f"{vpre}-{lkey}"
            if os.path.exists(os.path.join(VE, "public/voice", cand + ".wav")) and os.path.exists(os.path.join(VE, "public/voice", cand + ".json")):
                l["_key"] = cand
                continue
        pv = prof[l["speaker"]].get("voice") or {}
        if pv.get("engine") == "f5-tts" and not l.get("phrases"):
            l["phrases"] = [{"t": spoken(l), "gap": 0}]
        if l.get("phrases"):  # DL-033: phrase-level prosody path (voice-prosody.py), preferred for all new lines
            v = pv["preset"]; ph = [{k: x for k, x in p.items() if k != "en"} for p in l["phrases"]]
            if pv.get("engine") == "f5-tts":  # DL-035 (include checkpoint fingerprint so 2000h/6000h never collide)
                ck_fp = P.ckpt_fingerprint()
                l["_key"] = "f5-" + hashlib.sha1(json.dumps([v, pv["ref"], ph, "vp5", ck_fp] + ([l["takes"]] if l.get("takes") else []) + ([l.get("speed"), l.get("gap_max"), l.get("energetic"), l.get("whole"), l.get("alts")] + ([l.get("emph_tail"), l.get("emph_db")] if l.get("emph_tail") else []) + ([l.get("emph_head")] if l.get("emph_head") else []) if any(l.get(k) is not None for k in ("speed", "gap_max", "energetic", "whole", "alts")) else []), ensure_ascii=False).encode()).hexdigest()[:12]
                pjobs.append({"engine": "f5-tts", "speaker": l["speaker"], "voice": v, "ref": pv["ref"], "ref_text": pv["refText"], "phrases": l["phrases"], "takes": l.get("takes"), "speed": l.get("speed"), "gap_max": l.get("gap_max"), "energetic": l.get("energetic"), "whole": l.get("whole"), "alts": l.get("alts"), "emph_tail": l.get("emph_tail"), "emph_db": l.get("emph_db"), "emph_head": l.get("emph_head"), "out": os.path.join(VE, "public/voice", l["_key"])})
            else:
                l["_key"] = "vp-" + hashlib.sha1(json.dumps([v, ph, "vp1"], ensure_ascii=False).encode()).hexdigest()[:12]
                pjobs.append({"voice": v, "phrases": l["phrases"], "out": os.path.join(VE, "public/voice", l["_key"])})
            continue
        v = prof[l["speaker"]].get("voice")
        if not v: raise SystemExit(f"{l['speaker']} has no voice preset in its profile (rule-46)")
        k = voice_key(v["preset"], l["emotion"], spoken(l), l.get("take", 1))  # bump "take" in the spec to re-roll a line that fails STT
        l["_key"] = k
        jobs.append({"text": spoken(l), "voice": v["preset"], "emotion": l["emotion"], "out": os.path.join(VE, "public/voice", k)})
    todo = [j for j in jobs + pjobs if not os.path.exists(j["out"] + ".wav")]
    print(f"voice: {len(jobs) + len(pjobs)} lines ({len(pjobs)} prosody), {len(jobs) + len(pjobs) - len(todo)} cached")
    if jobs: sh([PY, os.path.join(REPO, "pipeline/tts/vieneu_tts.py"), json.dumps({"fps": FPS, "jobs": jobs}, ensure_ascii=False)], stdout=subprocess.DEVNULL)
    if pjobs:
        jf = os.path.join(VE, "public/voice", "_prosody-job.json"); json.dump({"jobs": pjobs}, open(jf, "w"), ensure_ascii=False)
        sh([PY, os.path.join(REPO, "pipeline/scripts/voice-prosody.py"), jf], stdout=subprocess.DEVNULL)
    for _, _, l in all_lines(spec):
        m = json.load(open(os.path.join(VE, "public/voice", l["_key"] + ".json")))
        l["_dur"], l["_env"], l["_engine"], l["_phr"] = m["duration"], m["envelope"], m["engine"], m.get("phrases")
        if m.get("stt_sim", 1) < 0.85: print(f"warn: {l['_key']} line STT sim {m['stt_sim']}: {m.get('stt')}")

def en_words(text, start, end, hl):
    ws = text.split(); w = [len(x) + 2 for x in ws]; tot = sum(w); acc = start; out = []
    for i, x in enumerate(ws):
        d = (end - start) * w[i] / tot; out.append({"word": x, "start": round(acc, 3)}); acc += d
    return out

def remotion_plan(spec, part):
    scenes = []; timing = []
    for si, sc in enumerate(part["scenes"]):
        tr = sc.get("transition", "cut"); trd = 0.0 if tr == "cut" else 0.4
        hook = sc.get("part") == "hook"  # rule-55: rapid hook, near-zero lead + short tail on cut scenes
        pc = spec.get("pacing") or {}  # optional per-clip pacing (clip-02 v17: match the approved listen file)
        t = 0.12 if (si == 0 and part is spec["parts"][0]) else (0.02 if hook and tr == "cut" else max(pc.get("lead", 0.3), trd + pc.get("lead_tr", 0.15)))
        ex = pc.get("exact")  # clip-04 v18: lines are frame-aligned slices of one approved voice file → no lead/gap/tail, scenes butt-joined
        if ex: t = 0.0
        cast = {c["id"]: {"characterId": c["id"], "x": c["x"], "pose": c.get("pose", "standing"), "action": c.get("action", "idle"),
                          "expression": c.get("expression", "neutral"), "facing": c.get("facing", "right"), "enter": c.get("enter", "none"),
                          "expressionChanges": [], "actionChanges": []} for c in sc["cast"]}
        dlg = []; segs = []
        for li, l in enumerate(sc["lines"]):
            st = round(t, 3); en = round(st + l["_dur"], 3)
            for cid, ch in (l.get("set") or {}).items():
                if "expression" in ch: cast[cid]["expressionChanges"].append({"at": st, "value": ch["expression"]})
                if "action" in ch: cast[cid]["actionChanges"].append({"at": st, "value": ch["action"]})
            dlg.append({"speaker": l["speaker"], "text": l["text"], "start": st, "end": round(en if ex else en + 0.25, 3), "emotion": l["emotion"], "bubble": l.get("bubble", True), **({"anchor": l["anchor"]} if l.get("anchor") else {}),
                        "audio": {"src": f"voice/{l['_key']}.wav", "duration": l["_dur"], "envelope": l["_env"], "engine": l["_engine"]}})
            c0, c1 = (l["cap"] if ex and l.get("cap") else (0.05, l["_dur"] + 0.2))  # v18: caption window = speech span inside the slice (word-synced)
            segs.append({"text": l["en"], "start": 0.0 if (si == 0 and li == 0 and part is spec["parts"][0]) else round(st + c0, 3), "end": round(st + c1, 3), "highlight": l.get("hl", [])})  # rule-55/L-021: caption on frame 0
            timing.append({"beat": sc["beat"], "scene": sc["id"], "speaker": l["speaker"], "say": spoken(l), "en": l["en"], "emotion": l["emotion"], "key": l["_key"], "local": st, "dur": l["_dur"]})
            t = en + ((0.08 if hook else pc.get("gap", 0.2)) if li < len(sc["lines"]) - 1 and not ex else 0)  # clip-04 v14b: pacing.gap
        dur = round(t + (0 if ex else 0.06 if hook else sc.get("tail", pc.get("tail", 0.45))), 3)
        dlg[-1]["end"] = min(dlg[-1]["end"], dur); segs[-1]["end"] = min(segs[-1]["end"], round(dur - 0.05, 3))
        for i in range(len(segs) - 1): segs[i]["end"] = min(segs[i]["end"], segs[i + 1]["start"])
        scene = {"id": sc["id"], "beat": sc["beat"], "duration": dur, "background": {"kind": sc["background"]},
                 "camera": {"framing": sc.get("framing", "medium"), "push": sc.get("push", 0.04)},
                 "transition": {"type": tr, "duration": trd or 0.4}, "characters": list(cast.values()), "dialogue": dlg,
                 "caption": {"text": " ".join(s["text"] for s in segs), "start": segs[0]["start"], "segments": segs},
                 "sfx": [{"name": x["name"], "at": round(max(0, dlg[x["atLine"]]["start"] + x.get("offset", 0)), 3)} for x in sc.get("sfx", [])]}
        if sc.get("props"):  # DL-056: prop times are relative to the first line start
            b0 = dlg[0]["start"]; sh = lambda v: round(v + b0, 3)
            scene["props"] = [{**p_, **{k: (sh(p_[k]) if not isinstance(p_[k], list) else [sh(v) for v in p_[k]]) for k in ("at", "until", "tearAt", "dropAt", "roomAt", "growAt", "switchAt", "fixAt", "phoneAt", "plugAt", "liftAt", "fadeAt", "glanceAt") if k in p_}, **({"mv": [[sh(r[0]), *r[1:]] for r in p_["mv"]]} if p_.get("mv") else {})} for p_ in sc["props"]]
        if sc.get("narration"): scene["narration"] = {"text": sc["narration"], "start": 0.0 if (si == 0 and part is spec["parts"][0]) else 0.05}  # rule-55: hook text on frame 0
        scenes.append(scene)
    ec = spec.get("endcard")
    if ec and part is spec["parts"][-1]:  # clip-04 v18: end card scene (hard cut + swish, blurred last set, soft-land 0.3s); not a spec beat
        last = scenes[-1]
        scenes.append({"id": "endcard", "beat": last["beat"], "duration": ec["duration"], "background": last["background"], "camera": {"framing": last["camera"]["framing"], "push": 0},
                       "transition": {"type": "cut", "duration": 0.4}, "characters": [dict(c, expressionChanges=[], actionChanges=[], action="idle") for c in last["characters"]], "dialogue": [],
                       "sfx": [], "props": [p_ for p_ in last.get("props", []) if p_.get("kind") not in ("tag",)] + [{"kind": "endcard", "at": 0, "y": ec.get("y", 560), "text": ec["safety"], "sub": ec["sources"], "stamp": ec["credit"]}]})
    plan = {"version": 1, "id": f"{spec['id']}-{part['id']}", "title": spec["title"], "meta": {"clip": spec["clip"], "week": spec["week"], "source": "final/spec.json"},
            "video": {"width": 1080, "height": 1920, "fps": FPS, "theme": spec["theme"], "layout": spec.get("layout", "tiktok"), **({"captionAccent": True} if spec.get("caption_accent") else {}), **({"sceneBg": spec["scene_bg"]} if spec.get("scene_bg") else {}), **({"floorBg": spec["floor_bg"]} if spec.get("floor_bg") else {})}, "scenes": scenes}
    return plan, timing, sum(s["duration"] for s in scenes)

def explainer(spec, part, fdir):
    pc = spec.get("pacing") or {}  # clip-04 v14b: optional explainer pacing (ex_start/ex_lead/ex_gap/ex_tail), defaults = old values
    t = pc.get("ex_start", 0.35); secs = []; timing = []; mix = []
    for sec in part["sections"]:
        s0 = t; t += pc.get("ex_lead", 0.3); lines = []
        for li, l in enumerate(sec["lines"]):
            st = round(t, 3); d = l["_dur"]
            words = []
            if l.get("_phr"):  # real phrase boundaries from voice-prosody: spread words inside each phrase only
                for ph in l["_phr"]:
                    vw = re.sub(r"\[[^\]]*\]\s*", "", ph["text"]).split(); w = [len(x) + 2 for x in vw]; tot = sum(w); acc = st + ph["start"]
                    for i, x in enumerate(vw): words.append({"w": x, "start": round(acc, 3)}); acc += (ph["end"] - ph["start"]) * w[i] / tot
            else:
                vw = spoken(l).split(); w = [len(x) + 2 for x in vw]; tot = sum(w); acc = st
                for i, x in enumerate(vw): words.append({"w": x, "start": round(acc, 3)}); acc += d * w[i] / tot
            lines.append({"start": st, "end": round(st + d, 3), "capEnd": round(st + d + 0.25, 3), "words": words, "hl": l.get("hl", []),
                          "cap": ([w for ph, q in zip(l["phrases"], l["_phr"]) if ph.get("en") for w in en_words(ph["en"], st + q["start"], st + q["end"], [])]
                                  if l.get("_phr") and any(ph.get("en") for ph in l["phrases"]) else en_words(l["en"], st + 0.05, st + d - 0.1, l.get("hl", [])))})
            mix.append((l["_key"], st))
            timing.append({"beat": sec["beat"], "scene": sec["id"], "speaker": l["speaker"], "say": spoken(l), "en": l["en"], "emotion": l["emotion"], "key": l["_key"], "local": st, "dur": d})
            t = st + d + pc.get("ex_gap", 0.25)
        t += pc.get("ex_tail", 0.3)
        for i, ln in enumerate(lines[:-1]): ln["capEnd"] = min(ln["capEnd"], lines[i + 1]["start"])
        a0 = lines[0]["start"]; b0 = lines[-1]["capEnd"]  # same formula as the template's A(id, f)
        hits = [{"id": h["id"], "t": round(a0 + h["f"] * (b0 - a0), 3), "sfx": h.get("sfx")} for h in sec.get("hits", [])]
        secs.append({"id": sec["id"], "start": round(s0, 3), "end": round(t, 3), "lines": lines, "hits": hits})
    dur = round(t + 0.1, 2)
    # every *.tpl under the explainer dir (host index + sub-compositions) gets real timing (audit #2, DL-033):
    # __DUR__, __TIMING__ and per-section __START_<id>__ / __DUR_<id>__ for the clip's data-start/data-duration
    reps = {"__DUR__": str(dur), "__TIMING__": json.dumps({"sections": secs}, ensure_ascii=False)}
    for i, sc in enumerate(secs):
        end = secs[i + 1]["start"] if i + 1 < len(secs) else dur
        reps[f"__START_{sc['id']}__"] = str(sc["start"] if i else 0); reps[f"__DUR_{sc['id']}__"] = str(round(end - (sc["start"] if i else 0), 3))
    for root, _, files in os.walk(os.path.join(fdir, part["dir"])):
        if "node_modules" in root: continue
        for f in files:
            if f.endswith(".tpl"):
                txt = open(os.path.join(root, f)).read()
                for k, v in reps.items(): txt = txt.replace(k, v)
                open(os.path.join(root, f[:-4]), "w").write(txt)
    # voice track
    out = os.path.join(fdir, "out", f"{part['id']}-voice.wav")
    ins = []; flt = []
    for i, (k, st) in enumerate(mix):
        ins += ["-i", os.path.join(VE, "public/voice", k + ".wav")]
        flt.append(f"[{i}:a]aresample=48000,adelay={int(st*1000)}:all=1[a{i}]")
    flt.append("".join(f"[a{i}]" for i in range(len(mix))) + f"amix=inputs={len(mix)}:normalize=0,apad,atrim=0:{dur}[o]")
    sh(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", ";".join(flt), "-map", "[o]", "-ac", "1", "-ar", "48000", out])
    explainer.hits = [{"section": sc["id"], **h} for sc in secs for h in sc["hits"]]
    return timing, dur

SFX = {  # in-house synthesized (no third-party license; logged in assets/sfx/SOURCES.md)
    "pop": "sine=f=520:d=0.09,afade=t=out:st=0.02:d=0.07,volume=0.35",
    "ding": "sine=f=1318:d=0.5,afade=t=out:st=0.03:d=0.47,volume=0.22",
    "roomtone": "anoisesrc=d=120:c=brown:a=0.0025:r=48000,highpass=f=60,lowpass=f=3500",  # DL-033: bed under the whole clip, no digital silence between lines
    "whoosh": "anoisesrc=d=0.3:c=pink:a=0.25,bandpass=f=1500:w=900,afade=t=in:d=0.12,afade=t=out:st=0.14:d=0.16",
    # DL-042: transition SFX + ambience bed (in-house synthesized, see assets/sfx/SOURCES.md)
    "whoosh-soft": "anoisesrc=d=0.45:c=pink:a=0.32:r=48000,highpass=f=500,lowpass=f=2500,afade=t=in:d=0.2,afade=t=out:st=0.2:d=0.25",   # part change (xfade) ≈ −37 dBFS RMS pre-mix (bandpass made it inaudible, fixed)
    "swish": "anoisesrc=d=0.28:c=white:a=0.07:r=48000,highpass=f=2000,lowpass=f=6000,afade=t=in:d=0.1,afade=t=out:st=0.1:d=0.18",       # scene/section change ≈ −40 dBFS RMS pre-mix
    "ambience": "anoisesrc=d=120:c=brown:a=0.004:r=48000,highpass=f=50,lowpass=f=2200",                                          # continuous bed, replaces bare roomtone
    # Micro-SFX levels ≈ −18…−22 dB under voice (−14 LUFS); ducking via quieter synthesis (rule-50/51)
    "whoosh-duck": "anoisesrc=d=0.35:c=pink:a=0.12:r=48000,highpass=f=600,lowpass=f=2400,afade=t=in:d=0.12,afade=t=out:st=0.18:d=0.17,volume=0.55",
}
# DL-043: accent SFX for key animation hits (in-house, ≈ −32…−37 dBFS RMS pre-mix → ~12–16 dB under voice)
SFX.update({
    "tick": "sine=f=2400:d=0.03:r=48000,afade=t=out:st=0.005:d=0.025,volume=0.25",
    "click": "anoisesrc=d=0.025:c=white:a=0.07:r=48000,highpass=f=1500,afade=t=out:st=0.003:d=0.022",
    "snap": "sine=f=180:d=0.08:r=48000,afade=t=out:st=0.01:d=0.07,volume=0.4",
    "pen": "anoisesrc=d=0.4:c=pink:a=0.5:r=48000,highpass=f=1800,lowpass=f=5000,tremolo=f=14:d=0.8,afade=t=in:d=0.05,afade=t=out:st=0.25:d=0.15",
    "stamp": "aevalsrc='0.08*sin(2*PI*95*t)*exp(-14*t)+0.02*(random(0)*2-1)*exp(-40*t)':d=0.2:s=48000",
    "sigh": "anoisesrc=d=0.75:c=pink:a=0.35:r=48000,highpass=f=250,lowpass=f=1800,afade=t=in:d=0.12,afade=t=out:st=0.2:d=0.55,volume=0.9",  # L-025: audible exhale on Haizz
    "rise": "aevalsrc='0.03*sin(2*PI*(300*t+500*t*t))':d=0.6:s=48000,afade=t=in:d=0.35,afade=t=out:st=0.45:d=0.15",
})
TRANS_SFX = {"part": "whoosh-soft", "scene": "swish"}
SFX_LEAD = 0.12  # SFX starts slightly before the cut so it overlaps across it

def stage_voice_phrase(specp, spec, force=False):
    """L-036: spec text with {nhấn:} → per-phrase F5 (voice-phrase-f5.py gen/F5/pick/stitch). Skips when cached unless force."""
    if "{nhấn:" not in json.dumps(spec, ensure_ascii=False): return False
    prefix = spec.get("voice_prefix", "vp"); fdir = os.path.dirname(specp)
    if not force and os.path.exists(os.path.join(fdir, f"voice-stt-{prefix}.json")):
        print(f"voice-phrase: cached (final/voice-stt-{prefix}.json)"); return True
    vp = os.path.join(REPO, "pipeline/scripts/voice-phrase-f5.py"); work = str(P.VOICE_WORK_DIR / f"{spec.get('clip', 'clip')}-{prefix}")
    f5py = P.F5_PYTHON; asrpy = P.ASR_PYTHON
    # L-041 + Mac MPS: default single batch (1 model load, per-unit hash cache skips unchanged units); F5_PARALLEL=1 splits into 2 parallel batches
    par = os.environ.get("F5_PARALLEL") == "1"
    sh([sys.executable, vp, "gen", specp, "--work", work, "--split", "2" if par else "1"])
    env = dict(os.environ, F5_THREADS=os.environ.get("F5_THREADS", "4" if par else str(os.cpu_count() or 8)))
    if par:
        cmds = [[f5py, os.path.join(REPO, "pipeline/tts/f5tts_gen.py"), os.path.join(work, f"batch{i}.json")] for i in (0, 1)]
        rcs = [pr.wait() for pr in [subprocess.Popen(c, env=env) for c in cmds]]
    else:
        rcs = [subprocess.run([f5py, os.path.join(REPO, "pipeline/tts/f5tts_gen.py"), os.path.join(work, "batch.json")], env=env).returncode]
    if any(rcs): sys.exit(f"voice-phrase: F5 batch failed rc={rcs} (outputs kept; re-run resumes)")
    sh([asrpy, vp, "pick", specp, "--work", work])
    sh([asrpy, vp, "stitch", specp, "--work", work, "--prefix", prefix, "--listen", os.path.join(work, "listen.mp3")])
    return True

def _voice_mode(spec):
    """CLI --voice-mode wins; else spec.voice_engine / voice_mode; default auto (reuse prefix files, else F5)."""
    if "--voice-mode" in sys.argv:
        return sys.argv[sys.argv.index("--voice-mode") + 1].strip().lower()
    eng = (spec.get("voice_engine") or spec.get("voice_mode") or "auto")
    return {"f5-tts": "f5", "direct-voice": "direct"}.get(str(eng).lower(), str(eng).lower())

def main():
    specp = os.path.abspath(sys.argv[1]); stage = sys.argv[sys.argv.index("--stage") + 1] if "--stage" in sys.argv else "all"
    preview = "--preview" in sys.argv
    draft = "--draft" in sys.argv or preview  # --preview is the v3 fast path (540p)
    no_cache = "--no-cache" in sys.argv; scene_cache = "--no-scene-cache" not in sys.argv
    sync_shared()  # rule-65: fonts/logo copies from brand/ (gitignored)
    fdir = os.path.dirname(specp); spec = json.load(open(specp)); os.makedirs(os.path.join(fdir, "out"), exist_ok=True)
    sel = sys.argv[sys.argv.index("--scenes") + 1].split(",") if "--scenes" in sys.argv else None
    sfxn = ("-preview" if sel else "") + ("-draft" if draft and not preview else "") + ("-preview-540p" if preview and not sel else "")
    odir = os.path.join(fdir, "preview") if sel else (os.path.join(fdir, "out") if preview else (os.path.join(fdir, "preview") if draft else os.path.join(fdir, "out")))
    if draft and not preview and not sel:
        odir = os.path.join(fdir, "preview")
    os.makedirs(odir, exist_ok=True)
    tj = os.path.join(odir, f"timing{sfxn}.json") if (sel or draft) else os.path.join(fdir, "timing.json")
    out_fps = 24 if preview else FPS
    if sel:
        for p in spec["parts"]:
            for k in ("scenes", "sections"):
                if k in p: p[k] = [x for x in p[k] if x["id"] in sel]
        spec["parts"] = [p for p in spec["parts"] if p.get("scenes") or p.get("sections")]
        spec["parts"][-1]["transitionOut"] = None
        print("preview scenes:", sel, "parts:", [p["id"] for p in spec["parts"]])
    vmode = _voice_mode(spec)
    vpre = spec.get("voice_prefix")

    def _prefix_complete(prefix):
        """True when every line already has <prefix>-<lkey>.wav/.json (skip regenerating)."""
        if not prefix:
            return False
        for _, sc, l in all_lines(spec):
            li = sc["lines"].index(l)
            lkey = sc["id"] + ("abcdef"[li] if len(sc["lines"]) > 1 else "")
            base = os.path.join(VE, "public/voice", f"{prefix}-{lkey}")
            if not (os.path.isfile(base + ".wav") and os.path.isfile(base + ".json")):
                return False
        return True

    # direct/vieneu: generate only when explicitly requested (raw path via VOICE_RAW env for direct)
    if stage in ("voice-phrase", "all", "voice") and vmode == "vieneu" and vpre:
        if _prefix_complete(vpre) and stage != "voice-phrase":
            print(f"voice: reuse complete prefix {vpre} (skip voice-vieneu)", flush=True)
        else:
            sh([sys.executable, os.path.join(REPO, "pipeline/scripts/voice-vieneu.py"),
                "--spec", specp, "--prefix", vpre])
    elif stage in ("voice-phrase", "all", "voice") and vmode == "direct" and vpre:
        raw = os.environ.get("VOICE_RAW") or spec.get("voice_raw")
        if not raw: raise SystemExit("voice-mode=direct needs VOICE_RAW env or spec.voice_raw")
        sh([sys.executable, os.path.join(REPO, "pipeline/scripts/voice-direct.py"),
            "--raw", raw, "--spec", specp, "--prefix", vpre])
    elif stage in ("voice-phrase", "all", "voice") and vmode in ("auto", "f5"):
        # Prefer existing stitched/vieneu/direct beats over launching F5 again (Value-First)
        if vpre and _prefix_complete(vpre) and stage != "voice-phrase":
            print(f"voice: reuse complete prefix {vpre} (skip F5 voice-phrase)", flush=True)
        else:
            stage_voice_phrase(specp, spec, force=stage == "voice-phrase")
    if stage == "voice-phrase": return
    stage_voice(spec)
    summarize_beat_cache(spec, fdir)
    parts = []; timing = []; offset = 0.0
    for p in spec["parts"]:
        if p["engine"] == "remotion":
            plan, tm, dur = remotion_plan(spec, p); pp = os.path.join(odir if (sel or draft) else fdir, f"plan-{p['id']}{sfxn}.voiced.json"); plan["id"] += sfxn
            json.dump(plan, open(pp, "w"), ensure_ascii=False, indent=1)
            # absolute times: Remotion scene starts are cumulative
            starts = {}; acc = 0
            for s in plan["scenes"]: starts[s["id"]] = acc; acc += s["duration"]
            sfx = [(x["name"], offset + starts[s["id"]] + x["at"]) for s in plan["scenes"] for x in s["sfx"]]
            beat_only = (spec.get("pacing") or {}).get("swish") == "beat"  # v18: swish only where the beat changes (+ end card), not on every in-beat cut
            ss = [starts[s["id"]] for k, s in enumerate(plan["scenes"]) if k and (not beat_only or s["beat"] != plan["scenes"][k - 1]["beat"] or s["id"] == "endcard")]
            parts.append({"id": p["id"], "engine": "remotion", "plan": pp, "dur": dur, "mp4": os.path.join(VE, "out", plan["id"] + ".mp4"), "sfx": sfx, "fx": p.get("transitionOut"),
                          "scene_starts": ss})
            for x in tm: x["t"] = round(offset + starts[x["scene"]] + x["local"], 3); timing.append(x)
        else:
            tm, dur = explainer(spec, p, fdir)
            parts.append({"id": p["id"], "engine": "hyperframes", "dir": os.path.join(fdir, p["dir"]), "dur": dur, "mp4": os.path.join(fdir, "out", f"{p['id']}{sfxn}.mp4"),
                          "sfx": [(h["sfx"], offset + h["t"]) for h in explainer.hits if h.get("sfx")], "fx": p.get("transitionOut"),
                          "hits": [dict(h, t=round(offset + h["t"], 3)) for h in explainer.hits]})
            sec0 = {}
            for x in tm: sec0[x["scene"]] = min(sec0.get(x["scene"], 1e9), x["local"])
            parts[-1]["scene_starts"] = sorted(max(0, v - 0.3) for v in sec0.values())[1:]
            for x in tm: x["t"] = round(offset + x["local"], 3); timing.append(x)
        parts[-1]["_off"] = offset
        offset += parts[-1]["dur"] - XF
    total = round(offset + XF, 2)
    def _part_rec(q):
        d = {k: v for k, v in q.items() if k not in ("sfx", "hits")}
        for k in ("plan", "mp4", "dir"):
            if k in d and d[k]: d[k] = _rel(d[k])
        return d
    json.dump({"total": total, "parts": [_part_rec(q) for q in parts], "lines": timing}, open(tj, "w"), ensure_ascii=False, indent=1)
    print(f"plans: total ≈ {total}s")
    sh(["npx", "tsx", "src/cli.ts", "validate", *[q["plan"] for q in parts if q["engine"] == "remotion"]], cwd=VE)
    if stage in ("voice", "plans"): return
    part_crf = 28 if draft else INTER_CRF
    part_scale = 0.5 if draft else 1

    def _branch_cover():
        print("[parallel] cover", flush=True)
        render_cover_still(spec, fdir)

    def _branch_render():
        print("[parallel] remotion/hyperframes render", flush=True)
        _do_render()

    def _do_render():
        src_sha = _dir_sha(os.path.join(VE, "src"))
        rem_todo = []
        chunk_jobs = []       # (chunk_plan_path, chunk_mp4_path, chunk_ck)
        chunk_concats = []    # (part_dict, [chunk_mp4_paths], part_ck)
        cdir = os.path.join(VE, "out", "chunks")
        for q in parts:
            ck = _part_cache_key(q, part_crf, part_scale, src_sha)
            cf = q["mp4"] + ".sha256"
            if not no_cache and os.path.exists(q["mp4"]) and os.path.exists(cf) and open(cf).read().strip() == ck:
                print(f"render cache hit: {q['id']} ({_rel(q['mp4'])}, {ck[:8]})", flush=True)
                continue
            q["_ck"] = ck
            if q["engine"] == "remotion":
                plan_obj = json.load(open(q["plan"]))
                chunks = _split_scene_chunks(plan_obj) if scene_cache else [plan_obj.get("scenes", [])]
                if len(chunks) > 1:
                    os.makedirs(cdir, exist_ok=True)
                    cmp4s = []; hits = 0
                    for ci, ch_scenes in enumerate(chunks):
                        # Exclude index from hash so inserting/reordering scenes never busts unaffected chunks
                        cplan = dict(plan_obj, id=ch_scenes[0]["id"], scenes=ch_scenes)
                        c_ck = _plan_chunk_sha(cplan, part_crf, part_scale, src_sha)
                        cname = f"{ch_scenes[0]['id']}-{c_ck[:10]}"
                        cplan["id"] = cname
                        cp_path = os.path.join(cdir, cname + ".json")
                        cm_path = os.path.join(cdir, cname + ".mp4")
                        cs_path = cm_path + ".sha256"
                        cmp4s.append(cm_path)
                        if not no_cache and os.path.exists(cm_path) and os.path.exists(cs_path) and open(cs_path).read().strip() == c_ck:
                            hits += 1
                        else:
                            json.dump(cplan, open(cp_path, "w"), ensure_ascii=False)
                            chunk_jobs.append((cp_path, cm_path, c_ck))
                    print(f"scene cache {q['id']}: {hits}/{len(chunks)} chunk hit(s), {len(chunks) - hits} to render", flush=True)
                    chunk_concats.append((q, cmp4s, ck))
                else:
                    rem_todo.append(q)
        rem_flags = []
        if draft:
            # Cold preview speed: more Remotion workers + ANGLE on macOS (Value-First sprint)
            rem_flags += ["--concurrency", str(max(2, (os.cpu_count() or 4) // 2)), "--gl", "angle"]
        if chunk_jobs:
            sh(["npx", "tsx", "src/cli.ts", "render", *[cp for cp, _, _ in chunk_jobs], "--out-dir", "out/chunks", "--crf", str(part_crf), "--scale", str(part_scale), *rem_flags], cwd=VE)
            for _, cm_path, c_ck in chunk_jobs:
                # Ensure silent chunks (e.g. endcard) carry a silent AAC track so ffmpeg concat streams match 100%
                has_a = subprocess.run([FFPROBE, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", cm_path], capture_output=True, text=True).stdout.strip()
                if not has_a:
                    tmp_a = cm_path.replace(".mp4", "-aud.mp4")
                    sh([FFMPEG, "-loglevel", "error", "-y", "-i", cm_path, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", tmp_a])
                    os.replace(tmp_a, cm_path)
                open(cm_path + ".sha256", "w").write(c_ck + "\n")
        for q, cmp4s, ck in chunk_concats:
            lst = os.path.join(cdir, f"{q['id']}-concat.txt")
            open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in cmp4s))
            os.makedirs(os.path.dirname(q["mp4"]), exist_ok=True)
            sh([FFMPEG, "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", q["mp4"]])
            open(q["mp4"] + ".sha256", "w").write(ck + "\n")
        if rem_todo:
            rem_flags = []
            if draft:
                rem_flags += ["--concurrency", str(max(2, (os.cpu_count() or 4) // 2)), "--gl", "angle"]
            sh(["npx", "tsx", "src/cli.ts", "render", *[q["plan"] for q in rem_todo], "--out-dir", "out", "--crf", str(part_crf), "--scale", str(part_scale), *rem_flags], cwd=VE)
            for q in rem_todo:
                open(q["mp4"] + ".sha256", "w").write(q["_ck"] + "\n")
        for q in parts:
            if q["engine"] == "hyperframes" and "_ck" in q:
                silent = q["mp4"].replace(".mp4", "-silent.mp4")
                sh(["npx", "--yes", f"hyperframes@{HF_VER}", "lint"], cwd=q["dir"])  # audit #1: lint gate (exit≠0 on error)
                open(os.path.join(fdir, "hf-check.txt"), "w").write(f"hyperframes@{HF_VER} lint {q['id']}: 0 errors (build-final gate)\n")  # L-014
                hf_args = ["npx", "--yes", f"hyperframes@{HF_VER}", "render", ".", "-o", silent, "-f", str(FPS), "--quality", "draft" if draft else "delivery", "--crf", str(part_crf)]
                sh(hf_args, cwd=q["dir"])
                sh([FFMPEG, "-loglevel", "error", "-y", "-i", silent, "-i", os.path.join(fdir, "out", f"{q['id']}-voice.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", q["mp4"]])
                open(q["mp4"] + ".sha256", "w").write(q["_ck"] + "\n")

    if stage in ("render", "all"):
        # DL-094: cover still ∥ remotion/hf render (independent after plans+voice)
        with ThreadPoolExecutor(max_workers=2) as pool:
            futs = {pool.submit(_branch_cover): "cover", pool.submit(_branch_render): "render"}
            for fut in as_completed(futs):
                name = futs[fut]
                try:
                    fut.result()
                    print(f"[parallel] {name} ok", flush=True)
                except Exception as e:
                    raise SystemExit(f"[parallel] {name} FAILED: {e}") from e
    # assemble (two passes: audio graph first, then video + mux; one big graph with lavfi sources can deadlock)
    for q in parts:
        real = float(subprocess.run([FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", q["mp4"]], capture_output=True, text=True).stdout)
        if abs(real - q["dur"]) > 0.1: print(f"warn: part {q['id']} is {real:.2f}s, planned {q['dur']:.2f}s")
        q["dur"] = round(min(real, q["dur"] + 0.4), 3)
    ins = []; vf = []; af = []
    scale_sz = "540:960:" if draft else ""
    for i, q in enumerate(parts):
        ins += ["-i", q["mp4"]]
        vf.append(f"[{i}:v]trim=0:{q['dur']},setpts=PTS-STARTPTS,fps={out_fps},scale={scale_sz}in_color_matrix=bt709:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[v{i}]")
        af.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=mono,apad,atrim=0:{q['dur']},asetpts=PTS-STARTPTS[a{i}]" if not spec.get("voice_track") else f"anullsrc=r=48000:cl=mono,atrim=0:{q['dur']}[a{i}]")
    vprev, aprev, acc = "v0", "a0", parts[0]["dur"]; starts = [0.0]
    for i in range(1, len(parts)):
        off = round(acc - XF, 3); fx = parts[i - 1]["fx"] or "fade"; starts.append(off)
        vf.append(f"[{vprev}][v{i}]xfade=transition={fx}:duration={XF}:offset={off}[vx{i}]"); af.append(f"[{aprev}][a{i}]acrossfade=d={XF}:c1=tri:c2=tri[ax{i}]")
        vprev, aprev, acc = f"vx{i}", f"ax{i}", acc + parts[i]["dur"] - XF
    total = round(acc, 3)
    trans = [{"at": round(st + XF / 2, 3), "kind": "part", "sfx": TRANS_SFX["part"]} for st in starts[1:]]
    for q, st in zip(parts, starts):
        trans += [{"at": round(st + t0, 3), "kind": "scene", "sfx": TRANS_SFX["scene"]} for t0 in q.get("scene_starts", [])]
    trans.sort(key=lambda x: x["at"])
    # Layer 2 bed: prefer real assets/sfx/room-tone.wav (−55 dB-ish) over synthetic ambience (Value-First audio depth)
    room_tone_src = str(P.SFX / "room-tone.wav")
    bed_name = "roomtone" if os.path.isfile(room_tone_src) else "ambience"
    sfx = [(n, round(a - q["_off"] + st, 3)) for q, st in zip(parts, starts) for n, a in q["sfx"]] + [(t["sfx"], round(t["at"] - SFX_LEAD, 3)) for t in trans] + [(bed_name, 0.0)]
    tjd = json.load(open(tj)); tjd["transitions"] = trans; tjd["sfx_mix"] = [{"name": n, "at": a} for n, a in sfx]
    # absolute (clip-time) hits; part offsets shift by xfade, so re-base on assembled starts
    tjd["hits"] = [dict(h, t=round(h["t"] - q["_off"] + st, 3)) for q, st in zip(parts, starts) for h in q.get("hits", [])]
    json.dump(tjd, open(tj, "w"), ensure_ascii=False, indent=1)
    tmp = os.path.join(fdir, "out", "sfx"); os.makedirs(tmp, exist_ok=True); mixl = [f"[{aprev}]"]
    amb_dur = max(120, math.ceil(total) + 2)  # L-099: support clips up to 300s without ambience cutting off at 120s
    for j, (name, at) in enumerate(sfx):
        fname = f"{name}-{amb_dur}" if name in ("ambience", "roomtone") else name
        w = os.path.join(tmp, fname + ".wav")
        if not os.path.exists(w):
            if name == "roomtone" and os.path.isfile(room_tone_src):
                # Loop/trim real room tone; volume≈−55 dB relative to digital full scale for bed
                sh([FFMPEG, "-loglevel", "error", "-y", "-stream_loop", "-1", "-i", room_tone_src,
                    "-t", str(amb_dur), "-af", "aresample=48000,volume=-28dB", "-ac", "1", "-ar", "48000", w])
            else:
                src_flt = re.sub(r"d=\d+", f"d={amb_dur}", SFX[name], count=1) if name in ("ambience", "roomtone") else SFX[name]
                sh([FFMPEG, "-loglevel", "error", "-y", "-f", "lavfi", "-i", src_flt, "-ac", "1", "-ar", "48000", w])
        ins_a = len(parts) + j; af.append(f"[{ins_a}:a]aresample=48000,adelay={int(max(0, at)*1000)}:all=1[s{j}]"); mixl.append(f"[s{j}]")
    sfx_in = [x for (name, _) in sfx for x in ("-i", os.path.join(tmp, (f"{name}-{amb_dur}" if name in ("ambience", "roomtone") else name) + ".wav"))]
    vt = spec.get("voice_track")  # clip-04 v18: the approved voice file itself (sample-exact) replaces the per-line part audio
    if vt:
        vi = len(parts) + len(sfx); sfx_in += ["-i", os.path.join(fdir, vt)]
        af.append(f"[{vi}:a]aresample=48000,aformat=channel_layouts=mono,apad,atrim=0:{total},asetpts=PTS-STARTPTS[vt]"); mixl.insert(0, "[vt]")
    lin = spec.get("mix", "linear") == "linear"  # default: no dynamic loudnorm (it pumps the voice); one linear gain to −14 LUFS + limiter below. "mix": "loudnorm" = legacy
    af.append("".join(mixl) + f"amix=inputs={len(mixl)}:normalize=0:duration=first" + ("" if lin else ",loudnorm=I=-14:TP=-1.5:LRA=11") + f",aresample=48000,atrim=0:{total}[a]")
    wav = os.path.join(fdir, "out", f"mix{sfxn}.wav")
    sh([FFMPEG, "-loglevel", "error", "-y", *ins, *sfx_in, "-filter_complex", ";".join(af), "-map", "[a]", "-ac", "1", "-ar", "48000", wav])
    # measure once, then one linear gain to -14 LUFS (rule-4) + conservative peak limiter (0.78 ≈ -2.15 dBFS sample so post-AAC true peak stays ≤ -1.0 dBTP)
    def _measure_lufs(wpath):
        m = subprocess.run([FFMPEG, "-hide_banner", "-i", wpath, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
        li_ = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", m)[-1])
        tp_ = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", m)[-1])
        return li_, tp_
    li, _ = _measure_lufs(wav); gain = round(-14.0 - li, 2)
    if lin or abs(gain) > 0.2:
        # Measure from the untouched raw mix each iteration (up to 3 passes) so we hit -14.0 ±0.2 LUFS without double-limiting
        raw_wav = wav.replace(".wav", "-raw.wav"); out_wav = wav.replace(".wav", "-g.wav")
        os.replace(wav, raw_wav)
        li2, tp2 = li, 0.0
        for _ in range(3):
            sh([FFMPEG, "-loglevel", "error", "-y", "-i", raw_wav, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.78:attack=1:release=30:level=disabled", out_wav])
            li2, tp2 = _measure_lufs(out_wav)
            if abs(li2 + 14.0) <= 0.2:
                break
            gain = round(gain + (-14.0 - li2), 2)
        os.replace(out_wav, wav)
        if os.path.exists(raw_wav): os.remove(raw_wav)
        print(f"audio master: {li2:.1f} LUFS, true peak {tp2:.1f} dBTP")
        if tp2 > -1.0:
            print(f"warn: true peak {tp2:.1f} dBTP > -1.0 dBTP")
    if draft:
        vf.append(f"[{vprev}]format=yuv420p[v]")
        v_enc = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "28"]
    else:
        vf.append(f"[{vprev}]noise=alls=4:allf=t,format=yuv420p[v]")  # light film grain over the whole clip (rule-20)
        v_enc = ["-c:v", "libx264", "-profile:v", "high", "-crf", "20", "-maxrate", "14M", "-bufsize", "28M"]
    if preview and not sel:
        os.makedirs(os.path.join(fdir, "out"), exist_ok=True)
        out = os.path.join(fdir, "out", spec["id"] + "-preview-540p.mp4")
    else:
        out = os.path.join(odir, spec["id"] + sfxn + ".mp4")
    sh([FFMPEG, "-loglevel", "error", "-y", *ins, "-i", wav, "-filter_complex", ";".join(vf), "-map", "[v]", "-map", f"{len(parts)}:a", *v_enc,
        "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-r", str(out_fps), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out])
    t2 = json.load(open(tj)); t2["total"] = total; t2["partStarts"] = starts
    json.dump(t2, open(tj, "w"), ensure_ascii=False, indent=1)
    print("final →", out, f"({total}s)")
    if preview or draft:
        make_contact_sheet(out, os.path.join(fdir, "contact-sheet.png"))
    
    # Generate SRT sidecar (English captions synced to TTS timing)
    if not sel and not draft:  # only for full clips, not preview/draft
        sh([sys.executable, os.path.join(REPO, "pipeline/scripts/generate_srt.py"), tj])

if __name__ == "__main__":
    main()
