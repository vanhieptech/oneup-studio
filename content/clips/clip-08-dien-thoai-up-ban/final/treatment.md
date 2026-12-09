---
title: "Treatment hình + âm clip-08 (§2Q, kiểm lại sau render)"
date: 2026-12-09
id: clip-08-treatment
type: treatment
status: implemented-v2
source: "oneup-studio · make-video §2Q (DL-096), đo trên render 2026-11-29"
updated: 2026-12-09
tags: [clip-08, treatment, craft, dl-096]
---
# Treatment clip-08 «Điện thoại úp bàn»

**Phạm vi.** §2Q ra đời sau khi clip-08 đã Chốt (DL-091) và render xong. Đây là bản kiểm lại hình và âm trên render có sẵn, kèm đề xuất hình v2. **Không đổi lời, không đổi giọng, chưa render lại.** Mọi thay đổi dưới đây chờ Hiệp quyết.

## 0. Hiện trạng (đo trên `out/clip-08-final.mp4`, 1080×1920 @30fps, 67,6 s)
- 19 beat; **18 beat dùng preset `character_closeup`**, 1 beat `cta_peer` (`storyboard.yaml`). Contact sheet: Hiệp cận mặt + bong bóng gần như xuyên suốt. Beat bằng chứng (b04–b05a, thí nghiệm Ward 2017) chỉ có thẻ caption nhỏ, **chiếc điện thoại, chủ thể của cả clip, hầu như không xuất hiện như một vật**.
- Quãng gần-im (`onset-check.py --silences 0.4`, ngưỡng −45 dBFS chưa hiệu chỉnh): 7,57 · 17,09 · 30,48 · 39,45 · 62,52 s và end card 64,55–67,57. Trước đỉnh (34,27 s) có **3** quãng ⇒ đạt tiêu chí «≥2 quãng gần-im».
- SFX thật vs kế hoạch (26 mốc, `timing.json`): 24/26 trong ±3 frame @30fps, lệch trung vị +0,2 frame. Hai swish ở 54,48 s và 64,32 s đo sớm ~6 frame: chưa kết luận (có thể lẫn tiếng giọng trong cửa sổ ±0,25 s).
- Mix.wav so với âm thanh trong mp4: lệch trung vị 0,01 frame ⇒ bước mux không thêm độ trễ đo được (S5). **Chưa đo** độ lệch tiếng so với hình.
- Câu âm thanh: `rise` dài 0,6 s đặt ở 31,10 s, `ding` ở 34,27 s ⇒ riser kết thúc cách đỉnh ~2,6 s, **không dẫn vào cú chạm**; không có phần dư riêng (tick kế tiếp ở 40,03 s).

## 1. Benchmark (học gì, không lấy gì)
- **Nội bộ:** clip-06 «thẻ LALLY 2010» và clip-07 «phone badge 9» đã duyệt (`logs/effects-log.md`): bằng chứng được cụ thể hóa bằng một **vật** có nhãn nhỏ. Học: để vật làm việc, không chỉ chữ. Không lấy: lặp thẻ nhãn lần nữa.
- **Ngoài (đã đọc STYLE.md):** `instruction-manual` của lemo-opuscar: «một màu nhấn chỉ cho thứ mới ở bước này». Học: màu accent `#FF5A36` chỉ dành cho vật đang thay đổi vị trí (điện thoại). Không lấy: góc isometric, tông giấy hướng dẫn, chữ chỉ dẫn.

## 2. Ba cấu trúc hình ứng viên (cùng lời đã Chốt)
| | Cấu trúc | Vì sao được/loại |
|---|---|---|
| A | **Một vật, hai căn phòng**: điện thoại là vật nối xuyên suốt, luôn thấy nó ở đâu; bằng chứng được kể bằng việc nó **đổi chỗ** (bàn → phòng bên) | Lời chính là «chỗ để máy»: hình phải cho thấy khoảng cách. Một chủ thể, một hành động |
| B | **Đồng hồ liếc**: thanh đếm số lần liếc chạy dưới đáy, tăng khi máy trên bàn, về 0 khi máy ở phòng khác | Loại: không có dữ liệu thật về số lần liếc (bịa số), và overlay chỉ lặp lại lời (rule-60/61) |
| C | **Hai bàn song song**: khung dọc chia đôi (bàn có máy / bàn máy phòng bên), thanh chia quét qua | Chỉ hợp **một lần**: ở 9:16 mỗi nửa chỉ rộng 540 px, Hiệp nhỏ đi; cả clip thì mỏi |

**Chọn A làm xương sống, mượn ý C đúng một lần ở b04b** (nơi lời nói thẳng «bàn vs phòng khác»). Điểm vượt cliché: preset mặc định cho beat bằng chứng là «Hiệp cận mặt + thẻ nhỏ» (đúng cái đang có); A thắng vì chỉ A cho người xem thấy cái **khoảng cách** mà thí nghiệm đo.

## 3. Đỉnh và hơi thở
- **Aha = b05** (34,27–39,33 s): «Họ còn thử tắt nguồn: không đổi gì. Chỗ để máy mới làm kết quả khác đi.» *Native move:* công tắc nguồn gạt (hai bàn y nguyên) rồi **chính chiếc điện thoại rời bàn** (contact-shadow-lift) sang phòng bên: chỉ chất liệu hình mới nói được «không phải nguồn, là chỗ».
- **Giữ ≥1 s (R1):** sau câu chốt b05 (từ ~39,3 s đã có quãng 39,45–40,02 gần-im) và b07 «summary»; end card 3,0 s đã tĩnh.
- **Gần-im:** giữ nguyên 30,48 / 17,09 / 7,57; **không chèn âm vào đó**.
- **Nhịp:** giọng cố định, nhịp không đổi (R3 không áp lại được ở clip này).

## 4. Thẻ shot theo beat (`skills/video-shotcraft`)
| Beat | Thẻ | Vì sao | Tham số không được hạ (命门) |
|---|---|---|---|
| b01–b03a, b06–b07b | giữ `character_closeup` | Đây là beat cảm xúc, cận mặt đúng | không đổi |
| b04b (30,85–33,87) | `data/before-after-slider-scrub` | Lời nói «bàn vs phòng khác» ⇒ so sánh hai điều kiện, **cùng bố cục cùng góc máy** | tỉ lệ quét nhanh : chậm ≥3:1 (thẻ dùng ~5:1); hai bên cùng layout; dừng ở ~40% để kết quả còn thấy |
| b05 (34,27–39,33) | `ui-entrance/element-body-moves` (contact-shadow-lift) | Aha: máy rời bàn, bóng trên bàn nở ra, mờ đi | độ nhấc trên màn hình ≥40 px (thẻ cấm dưới 12 px), **một vật một lần** |
| b07a (58,17–) | `camera/tension-camera-moves` kiểu B (pull-back-isolation) | «chỗ máy còn trống»: lùi ra, mọi thứ quanh tối dần, chỉ còn chỗ trống sáng | hold ≥30–40 f; tối dần theo thứ tự khoảng cách; ≤1 lần cả clip |
Kiểm: không thẻ nào dựa nét vẽ tay (doodle gate ✓); toàn bộ là vật + hành động + tỉ lệ (L-050 ✓); mỗi thủ pháp chính chỉ một lần (P4 ✓). Port theo `resources/refs/video-shotcraft/INTEGRATION.md` (copy từ demo trong `resources/refs/video-shotcraft-full/demos/`, đổi token màu/chữ sang paper/ink/accent + Be Vietnam Pro, bỏ logo «video-shotcraft»).

## 5. Câu âm thanh (đề xuất, không đụng giọng)
- Hiện: `rise` 31,10 s → `ding` 34,27 s.
- Đề xuất: ding bám đúng **khoảnh khắc máy rời bàn** (cần mốc từ «Chỗ» trong b05, lấy từ STT theo từ rồi mới ghim, không đoán), `rise` 0,6 s kết thúc ≤0,1 s trước ding (không đè lên tiếng giọng b05 nếu có thể), `ding` 0,5 s giữ làm phần dư. Phần còn lại giữ một âm một động tác.
- Ghim lại bảng SFX sau khi hình khóa (S3), rồi chạy `onset-check.py` trên bản mới.

## 6. Quyết định cần Hiệp
1. Làm v2 hình cho b04b, b05, b07a (cache giọng giữ nguyên; chỉ dựng lại hình) hay giữ bản đã render?
2. Nếu làm: dời `rise`/`ding` như §5.
3. Hai swish lệch ~6 f (54,48 s, 64,32 s): để mình kiểm bằng stem SFX riêng trước khi sửa.

## 7. Đã dựng v2 (2026-12-10, DL-097)
Thực hiện theo Hiệp «Yes, build v2». Khác treatment: b07a dùng callback máy úp (không dùng pull-back); b04b/b05 dùng hai cột + chồng thẻ thay cho slider (cùng ý «so sánh cùng bố cục»); `phone8` thêm mũi tên liếc thay cho cử động mắt vì rig chưa có hành động nhìn. Dữ liệu chồng thẻ là minh họa, không có số. Dữ liệu sửa: `final/v2-edits.json`.
