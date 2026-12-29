# 06 — SCENE MAP WORKFLOW
## Từ kịch bản đến hình ảnh và dựng phim

### Giai đoạn 1 — Script lock
- Chốt chủ đề, luận điểm, cấu trúc và nguồn lịch sử.
- Chốt thời lượng mục tiêu 9–20 phút.
- Gắn nhãn sự kiện, nhân vật, địa điểm, thời gian và vật thể quan trọng.
- Không bắt đầu tạo ảnh khi kịch bản còn thay đổi lớn.

### Giai đoạn 2 — Voice-over và SRT
- Thu/tao voice-over theo bản script đã duyệt.
- Tạo SRT theo audio thực tế.
- SRT là nguồn timing ưu tiên cho Scene Map.
- Nếu sửa lời đọc, cập nhật SRT trước khi chia cảnh.

### Giai đoạn 3 — Character Bible
- Liệt kê tất cả nhân vật.
- Phân loại main/supporting/extra/crowd.
- Khóa mô tả và tạo model sheet.
- Duyệt model sheet trước khi tạo scene.
- Tạo costume variants riêng nếu diễn biến yêu cầu.

### Giai đoạn 4 — Scene Bible
- Liệt kê địa điểm theo thứ tự xuất hiện.
- Gộp các cảnh cùng địa điểm thành một Environment ID.
- Thiết kế layout và master background.
- Tạo góc máy/ánh sáng/thời tiết variants.
- Khóa kiến trúc và geography continuity.

### Giai đoạn 5 — Scene Map
Mỗi scene gồm:
1. Scene ID
2. Start/end time
3. SRT line range
4. Narration
5. Story purpose
6. Character IDs
7. Environment ID
8. Prop IDs
9. Shot size/camera angle
10. Character action/expression
11. Background motion
12. Image prompt
13. Animation prompt
14. Sound/SFX
15. Transition
16. Continuity notes

### Giai đoạn 6 — Asset generation
Ưu tiên theo thứ tự:
1. Main character model sheets.
2. Supporting character sheets.
3. Master environment backgrounds.
4. Important prop sheets.
5. Expression/action variants.
6. Scene-specific assets.

### Giai đoạn 7 — Animation
- Dùng puppet rig/sprite/layer animation.
- Ưu tiên tái sử dụng rig đã duyệt.
- Dùng pan, zoom, parallax để tăng sức sống.
- Không animate mọi thành phần cùng lúc.
- Kiểm tra chuyển động ở tốc độ thực trước khi render toàn bộ.

### Giai đoạn 8 — Editing and sound
- Khớp shot với SRT.
- Dùng hard cut là chính; fade/wipe chỉ khi phù hợp.
- Cân bằng voice, music, ambience, SFX.
- Kiểm tra nhịp xem ở toàn màn hình.

### Giai đoạn 9 — QC and export
- Chạy checklist trong `08_QC_CHECKLIST.md`.
- Kiểm tra lỗi hình, continuity, nội dung lịch sử, audio và phụ đề.
- Xuất 16:9, 1080p trở lên.
