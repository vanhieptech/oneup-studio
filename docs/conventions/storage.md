---
title: "Quy ước lưu trữ (luật 65, L-034)"
date: 2026-10-15
source: "oneup-studio (soạn trong repo)"
id: storage
type: convention
status: active
updated: 2026-11-27
tags: [storage, rule-65, rule-66, source-of-truth]
---
# Quy ước lưu trữ (luật 65, L-034)

Một chỗ cho mỗi loại file. Đường dẫn khai báo tập trung trong `pipeline/paths.py`; mọi script sinh file phải import từ đó. `pipeline/scripts/check-assets.py` chặn (FAIL) khi sai.

| Loại | Nơi lưu (canonical) | Ghi chú |
|---|---|---|
| Font (Be Vietnam Pro, DM Sans) | `brand/fonts/` | Bản chép ở `video-engine/public/fonts/` và `<explainer>/fonts/` do `sync-shared.py` sinh, **gitignored** |
| Logo, màu, token brand | `brand/` (`logos/`, `brand-tokens.json`, `COLOR.md`) | `video-engine/public/brand/` + `<explainer>/logo.svg` là bản sinh |
| SFX dùng chung | `assets/sfx/` (nguồn ghi ở `SOURCES.md`) | SFX tổng hợp khi build nằm ở `final/out/sfx/` (gitignored) |
| Giọng mẫu F5 (reference) | `assets/voice-refs/` | profile nhân vật trỏ vào đây |
| Nhân vật, rig, biểu cảm | `video-engine/src/characters/` (`profiles/`, `rigs/`) | không vẽ nhân vật trong clip |
| Props, layout, motion | `video-engine/src/composition/` (`Props.tsx`, `layout.ts`, `transitions.ts`) | |
| Template HyperFrames | `templates/hyperframes-base/` | |
| Voice takes đã chọn | `video-engine/public/voice/` (key hash, hoặc `v<n>-<scene>`) | file `.json` kèm stt/stt_sim |
| Take thô, thử nghiệm giọng | ngoài repo (`$VOICE_WORK_DIR`, mặc định `~/oneup-tools/voice-work/<job>/`) hoặc `media/` + `MANIFEST.json` | không commit take thô |
| Mỗi clip | `content/clips/<clip>/` chỉ có `final/` (bản hiện hành: `script-*.md`, một file `script-vN-draft.md` đang viết, `spec.json`, `plan-*.voiced.json`, `timing.json`, `cover/`, `preview/`, `out/`), `archive/` (nháp cũ, storyboard/comic cũ, bản box cũ) và `README.md` | check-assets chặn mọi thứ khác; hai draft trong cùng `final/` thì fail |
| Render clip | làm việc: `final/out/` (gitignored), part render `video-engine/out/`; **bản giữ lại**: `media/clips/<clip>/clip-NN-final.mp4` + `-720.mp4` (manifest) | bản gửi Hiệp: 720p faststart < 10 MB |
| Nháp bài X/LinkedIn | `content/published/social/YYYY-MM-DD-<slug>.md` (skill `social-poster`; `status: draft → ready → published`) | không bao giờ tự đăng |
| Review và góp ý một clip | `content/clips/<clip>/final/review.md` (make-video §4b: `verdict, score, script_hash, feedback_seen`) + `final/feedback.md` (lời Hiệp nguyên văn, mỗi góp ý một dòng) | `check-rules --review <draft>` kiểm cả hai |
| Bộ mẫu chuẩn review | `research/review-golden/` (`index.json`, `rejected/<id>.md`; bản duyệt chỉ trỏ `content/archive/`) | hiệu chỉnh reviewer và người viết |
| Phân tích clip nhiều view (Viral DNA Card) | `research/trends/<date>/teardowns/<id>.{md,json}` theo `templates/clip-teardown.md` (6 khối); mạch truyện `ARC-NNN` ở `research/blueprints/index.json` (bảng sinh lại trong `research/trends/patterns.md`, ý chuyển thể trong `content/idea-bank.md`) | `pipeline/scripts/teardown.py` (agy / Gemini CLI) + `pipeline/arc_library.py`, prompt `docs/prompts/gemini-teardown.md` |
| 3 luồng trend | radar outlier `research/trends/<date>/radar.json` · tin upstream chấm điểm trong `raw.json` · inbox `media/footage/inbox/` → hàng đợi `research/trends/teardown-queue.json` + bảng «Inbox (Luồng 3)» trong `ingest.md` | `pipeline/scripts/trend-streams.py`, cấu hình `pipeline/trends/{sources,radar}.yaml` |
| Gate 0 brief | in ra, hoặc mục `## Gate 0` đầu nháp | `pipeline/scripts/gate0.py` |
| Góp ý Hiệp gom (lời script) | `resources/feedback.md` (góp ý từng clip vẫn ở `<clip>/final/feedback.md`) | đọc ở Gate 0, viết, review |
| Dữ liệu TikTok (Apify) và tìm clip (TinyFish) | `research/trends/<date>/apify/` (`clips.json`, `dataset.json`, `comments.json`, `vtt/`, `cost.json`) · `research/trends/<date>/tinyfish/tiktok-candidates.json` | `pipeline/scripts/apify-run.py`, `pipeline/scripts/tinyfish_client.py`; token Apify chỉ ở `~/oneup-tools/env.sh` |
| Bảng dịch thuật ngữ, kho văn nói | `research/explainers/<chủ-đề>.md` · `resources/vn-spoken/` (`sources.md`, `phrase-bank.md`, `bookish.tsv`, `connectors.tsv`, `ai-blacklist.tsv`, `voice-first.md`) · `resources/vn-dict/vi_50k.txt` (CC BY-SA 4.0) | đọc lúc viết theo `docs/research/craft-brief.md` |
| Prompt viết / reviewer / Gemini | `docs/prompts/writer-hi-oneup.md`, `writer-vanhiep-tech.md`, `reviewer-script.md`, `gemini-teardown.md` | sửa prompt ở đây, không sửa trong code |
| Đo reviewer | `research/review-golden/eval-<date>.json` (+ bảng trong README) | `pipeline/scripts/review-eval.py` (leave-one-out, `claude -p`) |
| Voice memo của Hiệp, video tạm để phân tích | `media/voice-memos/<tên>.txt` · `media/tmp/teardown/` (xoá ngay sau phân tích) | gitignored; `voice-memo.py`, `teardown.py --url` |
| Clip đã duyệt | `content/archive/<clip>/` (cùng layout, thêm `final/approved.json`) | luật 66 |
| Media lớn (mp4 sample, footage) | `media/` (gitignored) + `media/MANIFEST.json` | `media/footage/inbox/` cho video quay |
| Test | `tests/` | |
| Script, tool | `pipeline/scripts/`, `pipeline/tts/`, `video-engine/src/` | |
| Research, trend | `research/` (`trends/<date>/`), `docs/research/`, `resources/` (từ điển, văn nói) | |
| Skill | `skills/<skill>/` (nguồn duy nhất, local Mac; bản box cũ đã bỏ) | workflow đa agent cũ: `docs/legacy-box/workflows-agents/` (đã ngưng) |
| Skill cho từng agent | `.agents/skills/` (Antigravity), `.claude/skills/` (Claude Code), `.cursor/skills/` (Cursor): cùng một bộ **symlink tương đối** tới `skills/<skill>`, `skills/hyperframes/<skill>`, `channels/vanhiep-tech/skills/<skill>` (không chép file). Grok đọc `docs/agents/skills-index.md`. Thêm skill mới → thêm symlink cùng tên với `name:` trong **cả ba** thư mục + một dòng skills-index (`tests/test_agent_setup.py` kiểm) | tracked |
| Điểm vào của agent | `AGENTS.md` (nguồn duy nhất); `CLAUDE.md` (`@AGENTS.md`), `GEMINI.md`, `.cursor/rules/oneup.mdc` chỉ trỏ về | tracked |
| Cổng kiểm tra trước commit | `pipeline/scripts/preflight.sh` (pre-commit hook gọi lại; agent không có hook chạy tay); toolchain: `pipeline/scripts/env-check.sh` | tracked |
| Log, bài học, quyết định | `logs/` (`lessons.md`, `decision-log.md`, `runs/`) | |
| Luật | `rules/video-rules.md` | |
| Quy trình | `docs/workflow/per-video-pipeline.md` | |

Thư mục gốc hợp lệ (`TOP_ALLOWED`): GUIDE.md, requirements-ci.txt (deps CI Ubuntu), assets, brand, channels, content, docs, logs, media, pipeline, research, resources, rules, skills, templates, tests, video-engine. `channels/vanhiep-tech/` = kênh cá nhân @vanhiep.tech (talking-head + layer explainer; không áp luật comic @hi.oneup — xem `channels/vanhiep-tech/AGENTS.md`). Đã bỏ: `footage/` → `media/footage/`, `renders/` → `final/out/` của clip, `refs/` → `resources/refs/`, `samples/` → `content/samples/lab/`. `templates/` giữ vì là thư viện chung (scaffold HyperFrames, mẫu post-package).

Cấm: font/logo/giọng mẫu trong `content/`; hai file cùng nội dung (sha256) ngoài các vùng miễn trừ (skills vendored, voice cache, template `.tpl`, bản snapshot `/vN/`, `final/cover.png` theo L-020); thư mục cấp gốc ngoài danh sách `TOP_ALLOWED`.

## Ánh xạ prompt bot nội dung (`docs/prompts/content-bot-prompt.md`)
Repo đã có guide nên giữ cấu trúc hiện tại; cấu trúc mặc định của prompt ánh xạ như sau.

| Prompt (mặc định) | Ở repo này | Ghi chú |
|---|---|---|
| `/GUIDE.md` | `GUIDE.md` (con trỏ ngắn) → file này | không chép nội dung |
| `/INDEX.md` | `INDEX.md` + `index.json` | sinh bằng `build-index.py`; `check-assets.py` FAIL nếu lỗi thời |
| `/research/trends/YYYY-MM-DD_<nguồn>.md` | `research/trends/<YYYY-MM-DD>/` (`digest.md`, `raw.json`, ghi chú theo chủ đề) | giữ thư mục theo ngày (rule-38) |
| `/research/references/` | `research/references/` (mới) | phân tích creator/hook/format; mẫu hook vẫn ở `research/trends/patterns.md` |
| `/scripts/YYYY-MM-DD_<slug>.md` | `content/clips/<clip>/final/script-final.md` (bản hiện hành), bản cũ `archive/script-vN.md` | không tạo `scripts/` |
| `/scripts/_templates/` | `templates/script.md` (mới), `templates/post-package.md` | |
| `/assets/` + metadata | `assets/` (`sfx/SOURCES.md`), `brand/`, media lớn `media/` + `MANIFEST.json`; tài liệu ngoài `resources/refs/README.md` | |
| `/prompts/` | `docs/prompts/` (mới) | prompt routine trend cũ vẫn ở `docs/plans/trend-routine-prompt-v*.md` (đề xuất gộp vào đây) |
| `/published/` | `content/published/README.md` (mới, log đăng) | clip đã duyệt vẫn `content/archive/` (luật 66) |
| `/archive/` | `content/archive/` (clip) + `archive/` trong mỗi clip | |

Front-matter bắt buộc cho `.md` nội dung (mọi file trừ `skills/`, `video-engine/`, `templates/hyperframes-base/`, `docs/legacy-box/`, `resources/refs/<clone>/`): `title, date, type, tags, status, source`. `status` của file mới trong `docs/prompts/`, `research/references/`, `content/published/`, `final/script-final.md`: `draft | ready | published`. Kiểm bằng `check-assets.py` (rule-65 FM). Commit: `<loại>: <mô tả>`.

## Vòng đời clip (luật 66)
`content/clips/<clip>/` (đang làm, được thiếu) → đủ gói đăng + Hiệp nói "duyệt" → `git mv` sang `content/archive/<clip>/`, ghi `final/approved.json`, video full + 720p ở `media/clips/<clip>/` + `MANIFEST.json`.

## File gitignored và nơi giữ trên Mac
Repo: checkout local (gốc = `git rev-parse --show-toplevel`); không ghi cứng đường dẫn tuyệt đối trong tài liệu hay code (test `tests/test_agent_setup.py` chặn).

| Gitignored | Là gì | Trên Mac | Cách có |
|---|---|---|---|
| `media/**` (trừ MANIFEST/README) | video final full + 720p, sample mp4, footage thô | **phải có** | `pipeline/scripts/media-sync.py pack` (box) → CopyFromBox từng `part.NN` vào `.git/media-sync/` → `media-sync.py unpack` (Mac) → tự `verify` sha256 |
| `content/clips/**/final/out/`, `final/*.mp4` | render làm việc, mix, sfx sinh | sinh lại | `build-final.py`; bản giữ lại copy vào `media/clips/` |
| `video-engine/out/` | part render Remotion | sinh lại | `build-final.py` |
| `video-engine/public/fonts/`, `public/brand/`, `**/explainer/fonts/`, `**/explainer/logo.svg`, `templates/hyperframes-base/{fonts,logo.svg}` | bản chép thư viện chung | sinh lại | `sync-shared.py` (build-final tự chạy) |
| `node_modules/`, `.bundle-cache/` | thư viện npm, cache bundle | sinh lại | `npm ci` trong `video-engine/` |
| `video-engine/public/voice/_prosody-job.json` | file job tạm | không cần | — |
| `resources/refs/awesome-ai-motion/` | clone tài liệu ngoài | tuỳ chọn | `git clone` lại |
| `resources/refs/transitions.dev/` | clone tài liệu ngoài (Transitions.dev License, @8c92530) | tuỳ chọn | `git clone` lại; bản port nằm ở `video-engine/src/composition/transitions/` |
| `resources/refs/motionmaxxing/` | **vendored full tree in git** (Apache-2.0 + THIRD_PARTY: GSAP GreenSock Standard, three.js MIT, Inter OFL, brand trademarks; upstream @8c8ec0f; nested .git removed) | tracked | skill entry `skills/motionmaxxing` → symlink here (`INTEGRATION.md`); ports Remotion: `video-engine/src/composition/motionmaxxing/`; notes `research/references/motionmaxxing-notes.md`; `THIRD_PARTY.md` + upstream LICENSE/NOTICE |
| `.env`, `__pycache__/`, `.DS_Store` | bí mật/cache | không chép | — |

Voice take (`video-engine/public/voice/*.wav|json`) **được commit** nên Mac có qua git. Chạy `python3 pipeline/scripts/media-sync.py verify` trên Mac sau mỗi lần sync; exit ≠ 0 = thiếu.

