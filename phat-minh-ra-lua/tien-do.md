# Tiến độ — Phát minh ra lửa

## Thử nghiệm 26/11/2026 — Google Flow, Omni 1.2 Flash, 360p, 16:9, 8s
Dự án Flow: https://flow.google.com/project/35faa718-c66c-4860-b964-bc691345e951
Credit: 1.050 → 1.034 (đã dùng 16 / trần 30)

| Đoạn | Tên trong Flow | Credit | Đánh giá (xem khung hình, chưa nghe tiếng) |
|---|---|---|---|
| 1 | Prehistoric man making fire | 8 | Đạt: nét A3, đủ 3 nhân vật khớp mô tả, bố cục hang trái/tuyết phải, lửa bật ~5–6s, kết thúc Ục cầm 2 que há hốc. Lỗi nhỏ: cận cảnh tay Ục thành găng trắng. |
| 2 | Prehistoric characters making fire | 8 | Chưa đạt: không dùng khung cuối Đoạn 1 (mở bằng hố lửa tắt); Bé Tí đổi kiểu tóc/mặt; Ục mất chỏm tóc ở cuối; không có cảnh Tù trưởng nhấc bổng Ục. Lửa lớn dần và ánh ấm thì đúng. |

Âm thanh: chưa nghe (not_checked).

## Nhân vật tham chiếu (Nano Banana 2.1, 0 credit)
Trong Flow → Nhân vật: UG, CHIEF BO, TI — mỗi nhân vật có ảnh ba góc (trước/ngang/sau) tách từ khung 1s của Đoạn 1. Đều khớp mô tả.

## Tạo lại Đoạn 2 — "Prehistoric characters making fire" (bản thứ 2), 8 credit
Credit: 1.034 → 1.026 (tổng đã dùng 24 / trần 30)
- Flow chỉ nhận MỘT ảnh đầu vào khi có khung đầu → không dùng được ảnh nhân vật cùng lúc.
- Khung đầu thực tế là khung 1s của Đoạn 1 (hố lửa tắt), không phải khung 7,5s → mở đầu lặp lại cảnh cũ ~1,5s.
- Đạt: nhân vật giữ đúng như Đoạn 1; Tù trưởng nhấc bổng Ục (~4–8s); Bé Tí nhảy múa; hai que rơi nằm cạnh hố lửa.
- Chưa đạt: đến 7,5s Ục vẫn đang được nhấc, chưa có cảnh cả ba ngồi sưởi; Tù trưởng không cầm gậy khi nhấc.
- Hướng dựng nếu giữ bản này: giữ Đoạn 2 từ ~2,5s đến 8s (lửa đã cháy); Đoạn 3 mở bằng cảnh Tù trưởng đặt Ục xuống rồi cả ba ngồi sưởi.
- Xem lại: ở ~7,8s Ục đã được đặt xuống, cả ba ngồi sưởi — đúng trạng thái kết thúc. Người dùng đã chấp nhận nét vẽ/nhân vật.

## Sản xuất — 360p, trần 60 credit cho phần còn lại (người dùng duyệt 26/11)
Giữ lại Đoạn 1 và Đoạn 2 (bản tạo lại). Credit trước sản xuất: 1.026.

| Đoạn | Flow edit id | Credit | Đầu vào | Đánh giá khung hình |
|---|---|---|---|---|
| 3 (10s) | 1d926db6 | 10 | Khung đầu e9d95005 = khung cuối Đoạn 2 | Đạt: nối khớp Đoạn 2, nhân vật giữ nguyên, lửa to dần, rèm cháy ~8s, cháy lan vào hang, cuối đoạn cả ba sửng sốt. Chưa đạt: Tí KHÔNG ném chăn, Tù trưởng KHÔNG ném gậy. |
| 4 (8s) | a064b5ed | 8 | Tham chiếu nhân vật UG, CHIEF BO, TI (không khung đầu) | Đạt: nhân vật khớp, đứng ngây nhìn hang cháy 0–3s, Tí nhặt que, Ục lao tới giật. Tí còn chăn, Tù trưởng còn gậy — khớp với Đoạn 3 thực tế. |

Đã dùng trong sản xuất: 18 / 60. Một lần "Từ chối" (0 credit) để xác minh khung đầu.

## Tệp đã tải (360p gốc, 640×360, có tiếng)
clips/doan1.mp4 (8,04s) · clips/doan2.mp4 (8,04s, bản tạo lại) · clips/doan3.mp4 (10,03s) · clips/doan4.mp4 (8,04s)

## Dựng dự kiến
Đoạn 1: 0–7,5 → 0–7,5 · Đoạn 2: 2,5–8,0 → 7,5–13 · Đoạn 3: 0–10 → 13–23 · Đoạn 4: 0–7 → 23–30

## Bản dựng (26/11)
- output/ban-dung-hinh-tieng-goc.mp4 — 30,0s, hình theo dựng dự kiến, tiếng gốc các đoạn. Kiểm tra khung hai bên mỗi mối nối: đạt.
- output/ban-nhap-1-chua-loi-dan.mp4 — thêm nhạc "Teller of the Tales" (Kevin MacLeod, CC BY 4.0) 0–23s, tắt ở 23s; limiter, đỉnh −1,9 dB. Thay cho "trống gỗ mộc" vì thư viện không có bản đó.
- output/phu-de-nhap.srt — thời điểm tạm, căn lại theo giọng thật sau khi thu.
- output/ghi-nguon.txt — ghi nguồn nhạc.

Người dùng duyệt bản nháp 1 (hình + tiếng gốc + nhạc) ngày 26/11.

## Phim hoàn chỉnh (26/11)
- Giọng: Charon (gemini-3.8-flash-tts, gói miễn phí) — người dùng chọn.
- Lời dẫn chia 4 đoạn tại khoảng lặng, đặt: 0,3–6,7 · 8,0–11,1 · 15,3–19,6 · 24,4–29,7 (audio/loi-dan-timeline.wav). Không cắt chữ, không tăng tốc.
- output/phat-minh-ra-lua-30s.mp4 — 30,0s, 640×360, phụ đề tiếng Việt in sẵn (Arial, 1 dòng), tiếng gốc + nhạc giảm khi có lời (sidechain), đỉnh −2,0 dB.
- output/phu-de.srt — phụ đề rời, căn theo giọng thật (đo khoảng lặng; ranh giới câu 4/5 suy từ khoảng lặng, chưa nghe xác nhận).
- Kiểm tra khung hình: phụ đề hiển thị đúng dấu tiếng Việt ở cả 10 câu.
- Nghe toàn bộ bản cuối: not_checked (Claude không nghe được) — chờ người dùng nghe.

## Còn mở
- Lời dẫn câu 3: ĐÃ SỬA (người dùng duyệt 26/11) thành "Nhưng ấm rồi lại muốn ấm hơn. Lửa to thêm. To thêm nữa…" để khớp hình Đoạn 3.
- GEMINI_API_KEY: đã đặt (gói miễn phí). Model gemini-3.8-flash-tts.
- Lời dẫn đã thu 2 bản (audio/loi-dan.txt): audio/loi-dan-Charon.wav (21,2s), audio/loi-dan-Gacrux.wav (22,3s). Chờ người dùng nghe và chọn giọng. Adapter của skill bỏ kết quả vì Gemini trả audio/wav (không phải PCM) → dùng tts-gemini.mjs trong dự án.
- Âm thanh gốc các đoạn: chưa nghe (not_checked).

## Bản code, 0 credit (25/12/2026)
- output/phat-minh-ra-lua-ban-code-1080p.mp4: 30,0s, 1920x1080, 24 hình/giây. Vẽ lại toàn bộ bằng code (ban-code/), dùng lại lời dẫn Charon và nhạc; tiếng động làm mới.
- Thêm cảnh ném chăn, ném gậy mà bản Flow thiếu. Xuất lại: bash ban-code/xuat.sh
- Đã xem khung hình cả phim; chưa nghe âm thanh (not_checked).
