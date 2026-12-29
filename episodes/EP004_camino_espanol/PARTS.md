# EP004: El Camino Español. Phân tích voice và chia phần

- **Voice:** `audio/voice.mp3` (bản gốc `voice2k68.mp3`), dài **15:36,9** (936,9 s).
  - Độ to −18,7 LUFS, LRA 2,7, giọng sạch, không nhạc nền.
  - Tốc độ khoảng 154 từ/phút.
- **Căn câu:** 188/188 câu khớp với voice, không có dòng nào cần nghe lại.
  - Kết quả ở `build/timings.json`; phụ đề ở `build/subtitles.srt`.
  - Phần căn câu chạy tự động, chưa có ai nghe lại toàn bộ để đối chiếu.
- **Dựng hình:** `build/full/build_full.py` → `project_full.json`, gồm 155 cảnh.
  - Bản đồ khoảng 22% thời lượng, phần còn lại là cảnh nhân vật vẽ bằng code.
  - Không dùng ảnh AI, không tốn credit.

| Phần | Thời gian | Dài | Câu | Nội dung | Hình chính |
|---|---|---|---|---|---|
| P0 | 0:00–1:01 | 61 s | 1–11 | Câu móc "poner una pica en Flandes", 1.000 km, 1567–1620, giới thiệu kênh | Đoàn tercio hành quân, leo núi Alps trong tuyết, lộ trình trên bản đồ với bộ đếm km |
| P1 | 1:01–1:58 | 57 s | 12–22 | Châu Âu năm 1566: Felipe II, Países Bajos, phá tượng, giới quý tộc phản đối, Alba | Bản đồ lãnh thổ Felipe II, đám đông trước nhà thờ, quý tộc tranh luận, cung điện |
| P2 | 1:58–3:37 | 99 s | 23–42 | Đi biển hay đi bộ: biển nguy hiểm, Địa Trung Hải an toàn, Granvela, tuyết, tân binh | Đường biển trên bản đồ, biển bão, tàu phiến quân, Granvela, Aranjuez, Cartagena → Génova |
| P3 | 3:37–4:38 | 61 s | 43–52 | Chuẩn bị: người đo đạc, họa sĩ, kỹ sư, 300 lính công binh. Rời Milán, có súng hỏa mai | Lính công binh đào đường trên núi, Alba cưỡi ngựa, bộ đếm 8.600 bộ binh và 1.200 kỵ binh |
| P4 | 4:38–6:18 | 100 s | 53–76 | Cuộc hành quân năm 1567: "cả một thành phố", Mont Cenis, Chambéry, Bruselas | Xe ngựa, la thồ, phụ nữ, tuyết rơi, ngủ ngoài trời bên lửa, vào Bruselas |
| P5 | 6:18–7:33 | 75 s | 77–93 | Từng chặng: Piamonte, Mont Cenis, Saboya, Franco Condado, Lorena, Flandes | Mỗi chặng một cảnh. Bản đồ đồng minh, "một chuỗi thỏa thuận" |
| P6 | 7:33–8:41 | 68 s | 94–105 | Tốc độ và kỷ lục: 23 km/ngày, 40–60 ngày, Figueroa 32 ngày | Bộ đếm, hành quân giữa mùa đông, bảng kỷ lục |
| P7 | 8:41–10:36 | 115 s | 106–128 | Hậu cần: điểm dừng, lương thực, trả tiền, 411 tờ sổ sách, chỗ ngủ, kỷ luật, Suiza | Dân làng giao bánh mì, sổ sách, trại đêm, phụ nữ nấu ăn và chăm người ốm |
| P8 | 10:36–12:17 | 100 s | 129–146 | Lời nhắc bấm like, Parker, 123.000 người đi bộ so với 17.600 người đi biển, chi phí, câu thành ngữ, Armada | Cuốn sách, tỉ lệ 7:1, "CARÍSIMO", hạm đội 1588 |
| P9 | 12:17–14:18 | 121 s | 147–170 | Đóng cửa: Lyon 1601, San Gotardo, Valtelina, Monzón, dịch hạch, 1635, Las Dunas, Breisach, Rocroi | Bresse/Bugey, các tuyến thay thế, kỵ binh, hải chiến, "CERRADO" |
| P10 | 14:18–15:37 | 79 s | 171–188 | Kết: "một hệ thống", Parker 1972, Chemin des Espagnols, câu hỏi cho người xem, đăng ký | Người đi bộ ngày nay trên đường mòn, đoàn quân trong tuyết, màn chào |

## Ghi chú nội dung
- **Câu 130**, "Parker… lo recorrió él mismo dos veces": chưa xác minh. Nên kiểm tra trước khi đăng.
- **Câu 164**, Las Dunas: thực tế phần lớn hạm đội Tây Ban Nha bị đánh tan, chứ không chỉ đoàn hộ tống. Lời đọc vẫn chấp nhận được.
- **Câu 11 và 187:** voice gọi tên kênh là "Hispania Cotidiana", hình cũng ghi theo tên này.
- **Bản đồ:** ghi chú "fronteras aproximadas"; lãnh thổ được vẽ theo dạng gần đúng.
- **Nhạc nền:** chưa có. Lệnh trộn khi có nhạc: `engine.mix … --music nhac.mp3@0 --sfx build/full/sfx_full.json`.
