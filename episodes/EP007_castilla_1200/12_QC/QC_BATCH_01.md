# QC — BATCH_01 (SC0001–SC0020) · EP007 «Un día en un pueblo de Castilla, año 1200»

File: `11_EXPORT/EP007_batch01_SC0001-SC0020_v01.mp4`. Đã đo: H.264 1920×1080, 30 fps, BT.709, AAC 48 kHz, 75,73 s, 26 MB, giải mã OK, -15,1 LUFS / -1,8 dBTP.
Voice: giữ nguyên tốc độ (0–75,7 s của voice3k68.mp3). Nhạc là bản gốc tự tổng hợp (psaltery D-dorian, drone, trống khung). Không có phụ đề.

| Hạng mục | Kết quả |
|---|---|
| Hook 4 cảnh trong ~10 s | PASS (SC0001–SC0004 hết ở 11,3 s, cắt theo câu thoại) |
| Độ dài cảnh 3–6 s | PASS. Ngoại lệ có lý do: SC0001 2,1 s / SC0003 2,5 s (hook), SC0009 2,6 s / SC0010 2,8 s (nhịp câu hỏi ngắn) |
| Không lặp cảnh/góc liền kề | PASS (nội thất dùng 4 lần nhưng mỗi lần khác cỡ cảnh/hành động: toàn – tường – cận bếp – insert bàn) |
| Model nhân vật theo khóa V6.2 | PASS ở góc nghiêng. Chưa có 8 hướng |
| Chân không trượt, tay vung ngược pha | PASS. Kiểm tra trên ảnh tĩnh và khi xem lướt; chưa duyệt từng khung |
| Đám đông không vượt nhau sai | PASS (SC0008 cùng tốc độ mặt đất) |
| Lịch sử | Bản đồ vương quốc năm 1200 là **ước lượng**. Trang phục đúng tinh thần, màu là cách điệu. Giralda (hoàn thành 1198) |
| Chữ trên hình | Chỉ chữ tiếng Tây Ban Nha có chủ đích: "Castilla, año 1200", "Año 1200 / Hoy", tên vương quốc, "almohades", biển "Hispania Cotidiana" |
| Cần xem lại khi duyệt | SC0003 khá tối, nhân vật nằm ngủ nhỏ; SC0005 cảnh thổi than dài 4,8 s chỉ có một hành động lặp; bối cảnh còn phẳng, chưa có parallax nhiều lớp |
| Chưa làm | Lip-sync; nhân vật nhìn thẳng/3-4/sau lưng; rig động vật (bò, la, cừu, lợn) cho các batch sau |

## Sửa lỗi v02 → v03 (2026-12-10)
- SC0002: con mèo chạy lùi (vẽ quay phải nhưng đi sang trái) và chân trượt → mèo quay đầu theo hướng đi, 4 chân bước giữ chân trụ (v02).
- SC0010: Mingo bị kéo lùi nguyên tư thế vào cửa → đứng nhìn rừng, quay người, bước vào nhà đúng nhịp chân.
- SC0018: Mingo chạy vào có tốc độ không khớp bước (trượt chân) → tốc độ cố định theo sải chân rồi dừng lại và chỉ.
- SC0012: hai người hiện đại đi nhanh hơn nhịp chân ~10% → khớp walk_speed.
- SC0005: chỉ lặp một hành động → thêm nhịp cảm xúc: lửa bén, Elvira ngả người, cười, hơ tay, phòng sáng dần.
- SC0003: quá tối → sáng hơn, thêm ánh trăng chiếu lên chỗ ngủ.
Đã rà mọi nhân vật đi bộ trong batch: hướng mặt = hướng đi, tốc độ = sải chân / thời gian chân chạm đất.
v03: 1920×1080, 30fps, BT.709, 75,73 s, giải mã OK, -15,1 LUFS / -1,8 dBTP.
