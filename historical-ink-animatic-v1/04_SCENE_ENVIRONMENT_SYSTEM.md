# 04 — SCENE & ENVIRONMENT SYSTEM
## Bối cảnh thay đổi theo câu chuyện, tái sử dụng có kiểm soát

### Nguyên tắc
Mỗi video tạo một Scene Bible riêng. Không dùng mặc định làng, lều, cảng hoặc sa mạc cho mọi chủ đề. Địa điểm phải xuất phát từ kịch bản và kiểm chứng lịch sử.

### 1. Phân loại địa điểm
- Establishing location: toàn cảnh thành phố, làng, cảng, chiến trường.
- Interior: phòng họp, cung điện, nhà dân, kho, lều.
- Exterior: đường phố, đồng bằng, rừng, sa mạc, bờ biển.
- Tactical/map space: bản đồ, bàn chiến lược, sơ đồ tuyến đường.
- Transition location: cổng thành, bến tàu, ngã đường, hành lang.
- Symbolic/illustrative space: dùng cho khái niệm khó thể hiện trực tiếp; phải phân biệt với cảnh tái dựng thực tế.

### 2. Scene Bible — trường bắt buộc
- Environment ID
- Tên địa điểm
- Vị trí/địa lý
- Niên đại
- Loại không gian
- Kiến trúc/vật liệu
- Địa hình/khí hậu
- Ánh sáng/thời gian trong ngày
- Palette
- Các vật thể cố định
- Lối vào/ra và hướng di chuyển
- Vị trí camera có thể dùng
- Các lớp parallax
- Nhân vật thường xuất hiện
- Những điều phải giữ nguyên
- Biến thể thời tiết/thời gian
- Nguồn tham khảo

### 3. Khóa bối cảnh tái xuất
Nếu một địa điểm xuất hiện nhiều lần:
- Giữ layout kiến trúc.
- Giữ vị trí cửa, cột, cửa sổ, bàn, lối đi.
- Giữ hướng tương quan của địa hình.
- Giữ chất liệu và palette.
- Thay đổi ánh sáng/thời tiết chỉ khi thời gian trong truyện thay đổi.
- Tạo một master background và các camera crop/angle variants.
- Tách foreground, midground, background để pan/parallax.

### 4. Scene asset set
Mỗi địa điểm quan trọng nên có:
- Establishing wide shot
- Medium/working angle
- Reverse angle nếu có hội thoại
- Close-up/insert assets
- Day/night variant nếu cần
- Weather variant nếu cần
- Foreground layer
- Background layer
- Prop pack riêng

### 5. Geography continuity
- Vẽ sơ đồ đơn giản vị trí nhân vật/đạo cụ trong không gian.
- Ghi hướng nhìn và hướng di chuyển.
- Không để nhân vật đi qua cửa ở một phía rồi xuất hiện ở phía ngược lại nếu không có chuyển cảnh giải thích.
- Duy trì trục 180 độ trong hội thoại trừ khi có lý do phá trục.
- Địa điểm tái xuất phải dùng đúng Environment ID.

### 6. Environment ID naming
Ví dụ:
- ENV_CITY_01
- ENV_PORT_01
- ENV_PALACE_HALL_01
- ENV_CAMP_01
- ENV_BATTLEFIELD_01
- ENV_DESERT_ROUTE_01
- ENV_MAP_TABLE_01
