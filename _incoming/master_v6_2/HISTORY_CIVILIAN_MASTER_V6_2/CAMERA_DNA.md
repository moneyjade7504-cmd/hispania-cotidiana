> **V6.2 ưu tiên:** Đọc `PRODUCTION_LOCK_V6_2.md` trước. Chuẩn hình thể duy nhất là `reference/PRIMARY_ANGULAR_PROFILE_LOCK.webp`; các hình/model cũ chỉ dùng nếu phù hợp chuẩn mới.

# CAMERA DNA
Extreme wide: thiết lập thành phố; wide: nhiều nhân vật; full shot: nhìn rõ đầu, bàn tay, hai bàn chân và mặt đất; medium: tương tác; close-up: cảm xúc; insert: đạo cụ; 3/4 hoặc profile: hành động. Khi test dáng đi luôn full-body, có khoảng trống đầu/chân và hướng di chuyển; không crop. Tránh hơn 3 cảnh cùng góc liên tiếp nếu không cần. Giữ trục 180° và eyeline trong đối thoại. Cut theo ý, không lạm dụng fade; camera move nhẹ, không zoom vô lý. Background có phối cảnh và foreground occlusion. Engine demo chỉ có optional zoom, chưa parallax nhiều lớp; sản xuất cần compositing nhiều lớp riêng.


**V5 override:** Đọc `V5_WORLD_SYSTEM.md` ở thư mục gốc trước khi triển khai; tài liệu này xác định trạng thái code và phần chỉ là catalog, thay thế mọi mô tả số lượng cũ.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.


## V6.1 — Adaptive production override
On each new script + voice, read `adaptive/ADAPTIVE_DIRECTOR.md` and run `adaptive/director.py` with the new project ID, voice, verified SRT if available and shared project history. Review scene semantics, continuity, historical accuracy and pending asset gaps. Four hook scenes in 10s, regular cuts 3–6s, rotate camera/action/extras, preserve named identities and locked style. Draft assets are not rendered assets. Register reviewed assets explicitly with `adaptive/registry.py`. See adaptive guide for limits and example outputs.
