---
name: lemo-opuscar
description: Thư viện Lemo-Opuscar đã cài đầy đủ (plugin + tools + 99 style). Với clip series @hi.oneup dùng làm tham chiếu đạo diễn/style cho make-video §2Q; với phim lẻ (trailer kênh, promo một lần theo một style) có thể chạy pipeline của nó. Không thay make-video.
version: "1.0.0"
metadata:
  author: OneUp Studio
  upstream: https://github.com/lemomo-ai/lemo-opuscar (code MIT, tài liệu CC-BY-NC-4.0)
  tags: [video, direction, styles, reference]
---
# lemo-opuscar (bản OneUp, cài đầy đủ)

**Đã cài (09/12/2026):**
- Plugin Claude Code `lemo-opuscar@lemolab` (scope user, commit `439b98af08b04400f8fd8a8dd19cd773c0c96532`); cập nhật: `claude plugin marketplace update lemolab && claude plugin update lemo-opuscar@lemolab`, rồi khởi động lại Claude Code.
- Thư viện + tools ở `~/lemo-opuscar` (`LIB`, ngoài repo): clone thưa (không có demo media), gói **core + voice + music** qua `sh ~/lemo-opuscar/plugin/skills/lemo-opuscar/scripts/setup.sh deps voice music`. Kiểm: chạy `setup.sh` không đối số (in `packages: core ✓ · voice ✓ · music ✓` và `LIB=`). Thêm demo một style: `setup.sh demo <slug>`.
- Đường dẫn dưới đây `styles/<slug>/STYLE.md`, `DIRECTOR.md`... đều tính từ `~/lemo-opuscar`.

## Phân vai với make-video (tránh hai quy trình đá nhau)
| Yêu cầu | Chạy |
|---|---|
| «Làm clip…», «làm lại clip-NN», góp ý beat, trend | **`make-video`** (luật 48). Opuscar chỉ là tham chiếu ở §2Q |
| Phim lẻ ngoài series (trailer kênh, promo một style, thử style) và Hiệp nói rõ «theo style X của opuscar» | Plugin/pipeline của opuscar: đọc `~/lemo-opuscar/AGENTS.md`, phim vào thư mục riêng ngoài `content/clips/`, không qua Chốt/VieNeu của kênh |
- Pipeline opuscar dùng canvas/WebGL + TTS riêng (Kokoro/edge-tts), **không** có token thương hiệu, giọng Hiệp, nhãn AI, hay check-rules của kênh. Phim lẻ làm bằng nó muốn đăng trên @hi.oneup thì phải qua Hiệp duyệt riêng (nhãn AI, giọng, DL-028).
- **Giấy phép:** code MIT nhưng **mọi `.md` (DIRECTOR/TECHNIQUE/STYLE) là CC-BY-NC-4.0** (`REUSE.toml`). Phim làm theo style là của người dùng, nhưng **không chép nguyên văn** STYLE/prompt vào file tracked trong repo này. Nếu kênh bật kiếm tiền trực tiếp thì hỏi Hiệp trước khi dựa nặng vào một style (cùng kiểu cảnh báo F5-TTS).
- Bản clone thưa ban đầu trong repo (`resources/refs/lemo-opuscar/`) đã bỏ, thay bằng `~/lemo-opuscar`.

## Dùng cái gì
1. **`DIRECTOR.md`** (đọc §2–§4, §6–§9, §11): benchmark trước; câu chuyện một chủ thể, một mục tiêu, một bước ngoặt; hook 3 giây; **ba cấu trúc ứng viên rồi mới chọn** (khác cấu trúc, không diễn giải lại); một «native move» ở đỉnh cảm xúc; ít nhất hai quãng gần-im; J-cut/L-cut hai lần; đổi tốc độ rõ (nhanh/chậm/hơi thở); mỗi cú máy có lý do; kiểm trước giao: tự xem, **một vòng sửa**, «không lặp lại demo». Những mục này đã được rút gọn vào make-video §2Q.
2. **`styles/<slug>/STYLE.md`** làm cuốn «sổ nhìn» cho beat explainer, nhưng **qua bộ lọc thương hiệu**: giữ bất biến của style (hình học, chuyển động, luật camera), thay màu/chữ bằng token OneUp (paper `#F7F7F5`, ink `#111111`, accent `#FF5A36`, Be Vietnam Pro).
3. Quy tắc bản đồ §13 (nếu beat có bản đồ): không vẽ biên giới trừ khi chủ đề là biên giới; hiển thị Trung Quốc thì phải đủ lãnh thổ theo bản đồ chuẩn; Đài Loan/Hồng Kông/Ma Cao không liệt kê như quốc gia. Dữ liệu biên giới mặc định không đạt chuẩn này.

## Style hợp / không hợp @hi.oneup (dựa trên đọc `STYLE.md` + `doodle gate`, L-050)
| Nhóm | Style | Ghi chú |
|---|---|---|
| Hợp (đối tượng + hành động + tỉ lệ, gần bảng màu giấy/mực) | `instruction-manual`, `pictogram-motion`, `flat-space-explainer` (đã đọc đầu `STYLE.md`); `precise-mechanism`, `iso-infographic`, `dataviz` (chỉ suy từ tên) | `instruction-manual`: giấy trắng, nét mực, «vàng = mới ở bước này» khớp vai accent. `pictogram-motion`: lưới hình học, bỏ phần khóa theo nhạc. `flat-space-explainer`: zoom tỉ lệ, đổi nền xanh đêm sang token OneUp. Ba style chỉ suy từ tên: đọc `STYLE.md` trước khi chọn |
| Bị `doodle gate` chặn mặc định | `whiteboard` (đã đọc: viết tay từng nét); `sketchnote`, `marker-paper`, `one-line`, `chalkboard`, `stick-explainer` (suy từ tên, đọc để xác nhận) | Dựa vào nét vẽ tay/viết từng nét. Chỉ dùng nếu Hiệp duyệt ngoại lệ theo 4 điều kiện của doodle gate |
| Cần footage thật hoặc nhạc | `caption-news` (footage nền), mọi style khóa theo nhịp nhạc | Kênh không footage, không nhạc nền (rule-21). Chỉ mượn ý «chữ là cú máy chính» |
| Không bàn tới | style vẽ bằng bộ tạo ảnh (✦ trong README upstream) | Cần image generator; ngoài phạm vi |

## Giới hạn
- Không chạy `core/` render/TTS/mux của upstream cho **clip series** (chỉ phim lẻ, xem bảng phân vai); không sửa `~/lemo-opuscar/core/` hay `styles/` cho phim của người dùng (luật của upstream).
- Style chỉ cho **hướng**; kịch bản, bố cục, nhân vật vẫn do kênh quyết (upstream cũng nói vậy: «STYLE.md bất biến, câu chuyện của bạn»).
