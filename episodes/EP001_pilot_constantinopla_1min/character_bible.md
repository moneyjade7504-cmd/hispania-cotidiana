# Character Bible — EP001 (dùng lại cho tập dài Constantinopla 1453)
Quy tắc chung: CHARACTER_DNA — đầu lớn, tỷ lệ 3–4 đầu, viền charcoal #292827, màu phẳng, 0–2 tông bóng, nền trong suốt, padding 10%, không chữ. Không biếm họa sắc tộc. Ngoại hình nhân vật lịch sử = DIỄN GIẢI nghệ thuật, không phải chân dung đã kiểm chứng.

## CHR_MEHMED2 — Mehmed II (21 tuổi, 1453)
- Bằng chứng vs diễn giải: chân dung đương thời đều vẽ ông khi lớn tuổi (vd. Bellini 1480) → bản trẻ là DIỄN GIẢI.
- Mặt/hình khối: mặt trái xoan, mũi cong rõ (nét nhận diện), mắt nâu sẫm sắc, lông mày dày, râu ngắn tỉa gọn màu nâu đen. Dáng thẳng, tự tin.
- Trang phục: khăn quấn trắng lớn hình củ hành quanh mũ đỏ; kaftan dài màu xanh rêu đậm (#39483D) viền vàng (#D8AC53), thắt lưng vải; giày da đỏ. UNVERIFIED chi tiết vải → cần ảnh tham khảo trang phục Ottoman thế kỷ 15.
- Palette: #F1E5CE (khăn), #39483D, #D8AC53, #A23D35 (mũ), da #C99A72.
- Silhouette khóa: khăn tròn lớn + kaftan hình thang. Screen direction mặc định: nhìn sang PHẢI (hướng về thành).
- Biểu cảm cần: neutral, determined, smirk (ý tưởng), focused, satisfied.
- Cấm đổi: màu kaftan, kích thước khăn, râu.

## CHR_CONST11 — Constantino XI Paleólogo
- Bằng chứng vs diễn giải: không có chân dung đương thời đáng tin → DIỄN GIẢI dựa trên trang phục hoàng gia Palaiologos.
- Mặt: khoảng 49 tuổi (sinh 1405 — UNVERIFIED, kiểm tra trước khi nói ra), râu dài chẻ đôi màu xám nâu, mắt mệt mỏi, nếp nhăn trán.
- Trang phục: mũ miện vòm vàng đính ngọc, áo choàng gấm đỏ thẫm (#A23D35) có họa tiết đại bàng hai đầu đơn giản (vàng), áo trong xanh biển (#41647C).
- Silhouette khóa: mũ vòm + râu dài + áo choàng rộng. Screen direction: nhìn sang TRÁI.
- Biểu cảm: worried, shocked, determined, sad (không bi thảm hóa quá mức).

## CHR_DEFENDER — lính phòng thủ (đại diện)
- Mũ sắt tròn đơn giản, áo giáp vải độn màu đất (#C7B18A), giáo. Không cờ.
- Biểu cảm: neutral, surprised, scared.
- Dùng cho cảnh S002/S003; có thể nhân bản 2–3 biến thể màu.

## CHR_OTT_WORKER — lính/thợ Ottoman kéo thuyền (đại diện)
- Mũ vải trắng (börk đơn giản), áo ngắn màu nâu/xanh, quần rộng, tay áo xắn. 2 biến thể (A gầy, B to).
- Tư thế cần (FRAME_LOOP): kéo dây — 6 khung loop.
- Biểu cảm: effort, tired, cheering.

## Rig / layer (theo RIG_PARTS & skill 14)
CHR_MEHMED2 và CHR_CONST11: head, khăn/mũ, brows, eyes(8), mouth(8–10), beard, torso, upper/lower arm L/R, hands L/R (4 cử chỉ: chỉ tay, nắm, mở, chống cằm), legs ẩn dưới áo dài (chỉ cần chân + giày). Pivot: cổ, vai, khuỷu, cổ tay.
CHR_DEFENDER, CHR_OTT_WORKER: rig đơn giản (đầu, thân, tay, mắt/miệng swap).

## Trạng thái
Tất cả: PROPOSED (chưa tạo ảnh). Version v001 khi được duyệt.
