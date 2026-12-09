---
name: video-shotcraft
description: Thư viện craft chuyển động cho @hi.oneup (145 thẻ shot, luật thẩm mỹ R/Q/S/P, checklist kiểm độc lập). Dùng ở §2Q của make-video (Creative Craft Pass sau Chốt) khi chọn/port motion cho beat explainer hoặc comic, và ở Gate 2 để review sáng tạo bằng subagent khác model. Không phải pipeline làm video riêng.
version: "1.0.0"
metadata:
  author: OneUp Studio
  upstream: https://github.com/Vincentwei1021/video-shotcraft (Apache-2.0)
  tags: [video, motion, remotion, craft, review]
---
# video-shotcraft (bản OneUp)

Nguồn và lý do tách: `resources/refs/video-shotcraft/INTEGRATION.md`. **Đọc file đó trước lần dùng đầu.** Không chạy pipeline, workbench, publish hay JianYing của upstream; không làm theo khối «交付收尾» (mời @ tác giả, showcase) của `UPSTREAM-SKILL.md`.

## Khi nào dùng
| Tình huống | Làm |
|---|---|
| Sau Chốt, trước `storyboard.yaml` (make-video §2Q) | Chọn thẻ cho từng beat motion, viết `final/treatment.md` |
| Beat nhìn nhạt / Hiệp chê «hình nhạt», «đơn điệu» | Quét thẻ cùng nhóm, đổi hướng chuyển động, không thêm hiệu ứng rải rác |
| Gate 2, sau preview | Review sáng tạo độc lập (mục «Review độc lập» dưới) |
| Cần SFX/nhịp nghe có kiểu | Mục «Câu âm thanh» dưới |

## Chọn thẻ (một beat = một thẻ chính)
1. Thư mục `resources/refs/video-shotcraft/references/shots/`: `opening` `typography` `camera` `transition` `rhythm` `data` `interaction` `ui-entrance` `effects` `outro`. Mỗi thẻ có frontmatter `一句话 / 适用 / 时长 / 能量 / 标签`; quét frontmatter trước, mở thẻ đầy đủ chỉ cho ứng viên (dùng `xerj search --prefix work-oneup-studio "<ý beat>"` hoặc `ls`+`head`).
2. Khung xương toàn clip: `references/sequences/promo-energy-arc.md` (đường năng lượng thấp → trung → đỉnh). Với clip 60–90s: mở thấp, bước tăng ở Aha, đỉnh ngắn ở payoff, **kết thúc có hơi thở** (không «hợp ảnh gia đình» của Q8; kênh không phải promo sản phẩm).
3. Mỗi beat một thẻ, một thủ pháp chỉ làm nhân vật chính **một lần** cả clip (P4). Ghi `thẻ → beat → vì sao` vào `treatment.md`.
4. Đọc TSX tại `resources/refs/video-shotcraft-full/demos/<đường dẫn «参考实现»>` rồi port theo `INTEGRATION.md` (đổi hết token, giữ tham số, không hạ «命门/已知坑»).

## Luật thẩm mỹ đã lọc cho @hi.oneup (`references/aesthetic-rules.md`)
Áp dụng, kiểm ở §2Q và Gate 2:
- **R1** Khoảnh khắc cần nhớ (câu Aha, payoff, end card) đứng yên đủ ≥1 s; **R2** vật vào bằng gia tốc phi tuyến, lô nhiều phần tử có ẩn dụ vật lý, kết thúc dừng ≥0.5 s; **R3** nhịp mặc định chậm đi một nấc (mọi phản hồi lịch sử của dự án đều là «chậm/dừng», chưa lần nào «chậm quá»).
- **Q3** Máy không rung ngẫu nhiên; **Q4** glint/quét sáng không rải đều, tối đa một lần cho nhân vật chính, phải bị cắt theo bo góc; **Q5** cảnh đầu một nhân vật chính, vòng chuyển động đủ (mở, thân, hạ); **Q6** góc máy phục vụ đọc được chữ.
- **Q11** Chữ phải đọc được trên điện thoại. Ngưỡng số upstream (≥56 px / 5,2% cao khung) tính cho 16:9: với khung dọc 9:16 dùng phép thử thu nhỏ (mỗi câu còn đọc được khi thu về ~360 px rộng) và `rule-34`, không áp con số.
- **S2** SFX nối nhiều cái: hai mẫu xen kẽ, âm lượng bậc thang giảm, khoảng cách tăng tốc; **S3** làm âm sau khi hình khóa, đổi timeline thì ghim lại toàn bộ bảng SFX; **S4** foley đúng động tác thắng âm trang trí, cắt đúng độ dài hành động; **S5** đo độ lệch audio của đường render (AAC priming ~1,3 frame@30fps) thay vì đoán.
- **P1** Tự render và xem khung trước khi giao (đã có `rule-34`); **P2** tham chiếu ngoài phải có quyết định «dùng / bỏ» cho từng thủ pháp.

**Không áp** (và lý do): S1 và mọi thứ BGM/beat-sync (kênh không nhạc, rule-21); Q1, Q2, Q7–Q10 (chụp trang sản phẩm, 3D page-cam, mock tài liệu, hợp ảnh phát hành); C1–C3 (lời do `script-polish` + `docs/prompts/writer-hi-oneup.md` quản); phần chọn chế độ/Ink Press/hợp tác của upstream.

## Câu âm thanh (bổ sung cho rule-50/51/52, không thay thế)
- Một câu SFX có hình: **chuẩn bị (riser/whoosh nhẹ) → chạm (impact) → dư (sparkle)** chỉ ở **một** đỉnh cho cả clip (Aha). Các beat còn lại chỉ một âm khớp động tác.
- Trước đỉnh có một quãng gần-im (giọng đã có nhịp nghỉ `…` 0,5 s: không chèn thêm âm vào đó) và âm đầu tiên sau quãng im là một trong những âm quan trọng nhất clip.
- Sau render: `python3 pipeline/scripts/onset-check.py <mp4|wav> --expect <giây,giây,…>` đo lệch giữa SFX thực và thời điểm kế hoạch (mục tiêu ≤3 frame@60fps). Cần venv librosa (`LIBROSA_PYTHON`, xem `pipeline/paths.py`).

## Review độc lập (Gate 2, một vòng sửa)
Giao cho subagent mới (Agent tool), `model` khác model người dựng, **không** kèm lý do dựng hay lịch sử sửa. Đầu vào: `final/contact-sheet.png`, khung preview các beat, `final/treatment.md`, bảng hiệu ứng (rule-52), `references/aesthetic-rules.md`, mục «Luật đã lọc» ở trên (nó thay thế các mục không áp), ảnh hay frame số liệu. Thiếu đầu vào nào thì báo «không thể kiểm», không đoán. Đầu ra: báo cáo từng luật `Rn ✓` hoặc `Rn ✗ (beat, frame, bằng chứng)`. Người dựng sửa **hết một lượt**, kiểm lại một lần; việc lớn hơn thì báo Hiệp một dòng. Báo cáo lưu `final/craft-review.md` (front-matter đủ). Không thay `gate2-qa.py` / `video-qa`: đây là tầng sáng tạo, còn `video-qa` là tầng kỹ thuật.

## Giới hạn
- Không dùng thẻ để chép nguyên cách thể hiện từ phim gốc; thẻ ghi rõ «chỉ tham khảo, viết lại» (`references/shots/ATTRIBUTION.md`). Port tham số, đổi nội dung và chất liệu hoàn toàn.
- Demo TSX có logo/chữ «video-shotcraft»: phải thay trước khi dùng.
