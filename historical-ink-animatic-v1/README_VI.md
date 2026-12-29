# MASTER PRODUCTION PACK V1.0
## Historical Ink Animatic — Hệ thống sản xuất video lịch sử 2D linh hoạt

### Mục tiêu
Bộ tài liệu này chuyển phong cách tham chiếu thành một hệ thống có thể tái sử dụng cho video lịch sử dài khoảng **9–20 phút**.

Nguyên tắc thiết kế quan trọng nhất:

> **CỐ ĐỊNH PHONG CÁCH – LINH HOẠT NHÂN VẬT – LINH HOẠT BỐI CẢNH.**

- Không khóa một dàn nhân vật dùng cho mọi video.
- Không khóa một bộ địa điểm dùng cho mọi video.
- Mỗi kịch bản mới sẽ tạo **Character Bible** và **Scene/Environment Bible** riêng.
- Những nhân vật và địa điểm quay lại trong cùng một video hoặc phần tiếp theo phải giữ tính liên tục.
- Tất cả dự án vẫn dùng chung Master Style: nét mực phác họa, bảng màu tiết chế, hoạt hình 2D giới hạn, biểu cảm rõ và bố cục dễ đọc.

### Nội dung ZIP
- `01_MASTER_STYLE.md`: DNA hình ảnh cố định.
- `02_MASTER_SKILL.md`: quy trình sản xuất và quy tắc dựng.
- `03_CHARACTER_SYSTEM.md`: cách tạo nhân vật linh hoạt theo từng kịch bản.
- `04_SCENE_ENVIRONMENT_SYSTEM.md`: cách tạo bối cảnh, địa điểm và cảnh tái sử dụng.
- `05_PROMPT_LIBRARY.md`: prompt mẫu cho nhân vật, biểu cảm, bối cảnh, đạo cụ, animation.
- `06_SCENE_MAP_WORKFLOW.md`: quy trình Script → SRT → Scene Map → Asset → Animation → Edit.
- `07_ASSET_MANAGEMENT.md`: cấu trúc thư mục, quy tắc đặt tên và quản lý continuity.
- `08_QC_CHECKLIST.md`: kiểm tra chất lượng.
- `templates/`: biểu mẫu trống để sao chép cho từng dự án.
- `prompt_library/`: prompt rời, dễ copy.
- `examples/`: ví dụ cách thay đổi cast và bối cảnh theo chủ đề.

### Cách sử dụng nhanh
1. Tạo thư mục dự án mới cho video.
2. Đọc kịch bản và lập danh sách nhân vật, địa điểm, đạo cụ.
3. Sao chép `templates/CHARACTER_BIBLE_TEMPLATE.md` và `templates/SCENE_BIBLE_TEMPLATE.md`.
4. Chỉ tạo hình nhân vật sau khi đã khóa mô tả bằng văn bản.
5. Tạo model sheet nhân vật chính và asset bối cảnh cần tái xuất.
6. Chia kịch bản/SRT thành Scene Map.
7. Tạo ảnh, animation và dựng theo Scene Map.
8. Chạy QC trước khi xuất video.

### Lưu ý về hình ảnh trong gói
Gói này chứa **hệ thống thiết kế, biểu mẫu và prompt**, không áp đặt sẵn một bộ nhân vật hoặc địa điểm cố định cho mọi câu chuyện. Đây là chủ ý: chưa có kịch bản cụ thể thì không nên tự tạo một dàn nhân vật/địa điểm có thể sai thời kỳ hoặc sai nội dung. Khi có kịch bản, hệ thống sẽ tạo bộ PNG/model sheets và background riêng theo Character Bible và Scene Bible của dự án đó.

### Thông số mặc định
- Tỷ lệ: 16:9.
- Canvas dựng: 1920×1080; có thể tạo asset lớn hơn để crop/pan.
- Timeline: 24 FPS; chuyển động limited animation có thể giữ pose theo 2s/3s (12 hoặc 8 pose/giây) tùy cảnh.
- Thời lượng: 9–20 phút, chọn theo độ phức tạp của chủ đề.
- Hook: ưu tiên khoảng 4 shot trong 10 giây đầu, thường 2–3 giây/shot.
- Không kéo dài bằng nội dung lặp lại.
