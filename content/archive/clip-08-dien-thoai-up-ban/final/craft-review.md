---
title: "Craft review độc lập clip-08 (Gate 2, DL-096)"
date: 2026-12-09
id: clip-08-craft-review
type: review
status: draft
source: "subagent độc lập (model opus, ngữ cảnh sạch) trên render 2026-11-29; xử lý bởi người dựng"
updated: 2026-12-09
tags: [clip-08, craft-review, gate2, dl-096]
reviewer_model: opus
---
# Craft review clip-08

**Đầu vào reviewer có:** 2 tấm 5×2 khung cắt từ `clip-08-final.mp4` (tại 1,5…62,5 s), `contact-sheet.png`, `storyboard.yaml`, `timing.json`, số đo `onset-check` (6 quãng gần-im, 24/26 SFX ≤3f), 12 luật đã lọc từ `skills/video-shotcraft`. **Không** có treatment, lý do dựng hay lịch sử sửa. Lưu ý: tấm A chỉ có 9 khung (không phải 10), reviewer tự đối chiếu nhãn thời gian.

## Phán quyết của reviewer
«Chưa sẵn sàng»: clip là một talking head vẽ thành comic; chiếc điện thoại úp, chủ đề của cả clip, không bao giờ là nhân vật chính đọc được trong bất kỳ khung nào, và thí nghiệm không được kể bằng vật.

## Checklist (nguyên kết quả, kèm ghi chú đối chiếu của người dựng)
| Luật | Kết quả | Đối chiếu |
|---|---|---|
| R1 giữ ≥1 s | ✗ | **Đúng theo số đo:** b04b hết 33,87 s, swish 34,0, ding 34,27 ⇒ ~0,15 s; b06a hết 52,15, b06b vào 52,55 ⇒ 0,4 s. End card: gần-im 64,55–67,57 nhưng reviewer không xem được khung |
| R2 easing/batch | không kiểm được | Cần xem chuyển động, ảnh tĩnh không đủ |
| R3 nhịp chậm | ✗ | **Đúng theo số đo:** khe giữa b01→b01mid→b01a chỉ 0,08 s; còn lại 0,15–0,45 s. Nhịp do giọng quy định (voice-direct/VieNeu), đổi khe là sửa `gap` chứ không phải sửa lời |
| Q3 / Q4 | không kiểm được | |
| Q5 một chủ thể | ✗ | Đồng ý: chủ thể là «đầu + bong bóng»; điện thoại chỉ là cục đen nhỏ cạnh tay |
| Q6 | ✗ một phần | b01a cận mặt cắt đầu, caption đè thân; ở 32,5 s ô «phòng khác» bị cắt mép phải |
| Q11 đọc trên điện thoại | ✗ một phần | Chữ trong bong bóng đọc được ở ~337 px; từ xám sắp tới của caption EN (vd «focus.», «will.») thì không; bong bóng 4 dòng dày; thẻ nguồn Ward chỉ có icon vali, không năm/tên |
| P4 một thủ pháp chính | ✗ | 18/19 beat `character_closeup`; khung 46, 56,5, 60, 62,5 s gần như giống hệt |
| S2 biến thể SFX | ✗ | 7 swish giống nhau ở mỗi chỗ cắt cảnh (~10 s một lần); tick 5 lần, click 3 lần; biến thể mẫu/mức chưa kiểm được |
| S3 ghim theo hành động | ✗ | Đúng theo timing: SFX đa số vào đầu câu; `rise` 31,1 s nhưng chữ then chốt «tệ» ~33,5 s; `ding` b05 34,27 s trúng «tắt nguồn», không trúng «Chỗ» |
| S4 mỗi hành động có tiếng | ✗ | click 0,98 / 2,36 / 11,99 và tick 52,55 / 55,05 không có hành động hình nhìn thấy; mắt b02 lia 3 lần nhưng chỉ 1 tick |
| Câu âm thanh | ✗ | 3 quãng gần-im trước đỉnh ✓ (7,57 / 17,09 / 30,48), `rise` đặt sau 30,95 là đúng chỗ; nhưng cú chạm rơi sang beat sau, không có phần dư |
| Đa dạng hình | ~3 khung hình (5 nếu tính thẻ icon và hai ô chữ nhật) | Trong beat bằng chứng 24,4–44 s người xem chỉ thấy Hiệp trên giấy trắng + bong bóng + một thẻ vali + một khối đen cạnh khối xám bị cắt |

## Top 5 sửa của reviewer, và quyết định của người dựng
| # | Đề xuất | Quyết định |
|---|---|---|
| 1 | b04b/b05: kể thí nghiệm bằng vật: nhìn từ trên xuống, bàn có máy úp cạnh tờ bài + chồng thẻ đáp án; phòng bên có máy; chồng thẻ trái thấp hơn đúng chữ «tệ»; b05 bấm nguồn, màn hình tắt mà chồng không đổi, đến chữ «Chỗ» máy trượt ra cửa và chồng trái cao lên | **Nhận, gộp vào treatment §4** (b04b = so sánh hai bàn, b05 = máy rời bàn). Thêm ý «chồng thẻ đáp án» làm thước đo thấy được thay cho số bịa (khác ứng viên B bị loại vì không có dữ liệu thật) |
| 2 | b01mid: tay lật máy úp và thả xuống, có tiếng đặt «thịch»; làm máy thành nhân vật chính của b01a, b02, b03; mắt lia 3 lần mỗi lần một biến thể tick | **Nhận một phần:** máy làm nhân vật chính từ b01mid, mỗi cú lia có tick riêng (S4). Không thêm «tay» nếu bộ rig `video-engine` chưa có pose tay: kiểm `brand/characters/` trước khi hứa |
| 3 | b06a: Hiệp bê máy đi cắm sạc ở cửa, tiếng cắm; bàn trống chỉ còn giấy và đèn; giữ bàn trống ≥1 s | **Nhận**, nhưng thủ pháp «máy rời bàn» chỉ là nhân vật chính một lần (P4): ở b06a chỉ **kết quả** (bàn trống, giữ ≥1 s), hành động rời bàn nằm ở b05 |
| 4 | Thêm ~1 s im sau 33,87 và 52,15; một câu âm thanh ở phát hiện; ghim lại mọi SFX theo hành động; bỏ swish ở cú cắt không chuyển động; đổi biến thể | **Nhận một phần:** 2 quãng im: đồng ý (đúng R1) nhưng giọng cố định ⇒ chỉ làm được bằng cách chèn `gap` giữa các dòng (đụng timing, cần Hiệp duyệt). **Không nhận «bỏ swish»:** rule-50 (DL-042) bắt mỗi chuyển cảnh có SFX; nếu muốn đổi thì sửa luật, không lách |
| 5 | Bỏ caption EN karaoke (hoặc ít nhất từ xám); b07a lặp lại cảnh mở đầu | **Không nhận bỏ caption EN:** caption tiếng Anh là luật kênh (rule L-051, `en` ≤8 từ, check-rules chặn). **Nhận** ý giảm từ xám sắp tới (Q11) như đề xuất đổi style caption cho Hiệp duyệt, và b07a lặp lại máy úp + một cú liếc như callback vòng lặp (thay cho pull-back đã ghi ở treatment §4; chọn một trong hai khi dựng) |

## Việc người dựng làm / chưa làm
- Đã: ghi treatment (`treatment.md`), đo SFX, chạy review độc lập, đối chiếu từng nhận xét với `timing.json`.
- **Chưa làm (cần Hiệp quyết):** dựng lại hình b01mid–b03, b04b, b05, b06a, b07a; dời `rise`/`ding`; thêm `gap`; đổi style caption. Chưa render lại, chưa chạy `check-rules --final` cho bản mới.
- Hạn chế của review: reviewer chỉ có ảnh tĩnh nên không đánh giá được easing, rung máy, glint, chuyển động thật; kết luận R2/Q3/Q4 vẫn «chưa kiểm».
