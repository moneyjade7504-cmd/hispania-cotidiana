> **V6.2 ưu tiên:** Đọc `PRODUCTION_LOCK_V6_2.md` trước. Chuẩn hình thể duy nhất là `reference/PRIMARY_ANGULAR_PROFILE_LOCK.webp`; các hình/model cũ chỉ dùng nếu phù hợp chuẩn mới.

# ENVIRONMENT DNA
Tạo ngân hàng môi trường theo thời kỳ: phố chợ, quảng trường, nhà nghèo, gian bếp, xưởng, bến cảng, đường quê, ruộng, sân trong, nhà giàu, công trình công cộng, đêm mùa đông, ngõ mưa, cảnh ngoại ô. Không ép cảnh nào cũng có đền La Mã. Phân lớp sky/distant/architecture/ground/midprops/actors/foreground/atmosphere. Tách vật cản và mặt đất, ghi depth và ground plane, không để chân đi lên xe/giỏ/vật cản. Đường đi phải hợp lý với phối cảnh. Cảnh đông và vắng xen kẽ theo lời thoại. Bảng màu theo trời sáng, chiều, đêm, nội thất, mưa; tránh cùng nền lặp liên tiếp nếu không continuity.

Props: túi, bánh mì, rổ, gốm, cuộn giấy, công cụ, vải, tiền xu đúng thời; xe kéo bánh tách lớp; nguồn lửa và nước xác định rõ. Nền không nhân vật nếu diễn hoạt foreground. Nền prototype hiện là một quảng trường từ asset thử nghiệm V3; không phải thư viện bối cảnh hoàn chỉnh.


**V5 override:** Đọc `V5_WORLD_SYSTEM.md` ở thư mục gốc trước khi triển khai; tài liệu này xác định trạng thái code và phần chỉ là catalog, thay thế mọi mô tả số lượng cũ.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.


## V6.1 — Adaptive production override
On each new script + voice, read `adaptive/ADAPTIVE_DIRECTOR.md` and run `adaptive/director.py` with the new project ID, voice, verified SRT if available and shared project history. Review scene semantics, continuity, historical accuracy and pending asset gaps. Four hook scenes in 10s, regular cuts 3–6s, rotate camera/action/extras, preserve named identities and locked style. Draft assets are not rendered assets. Register reviewed assets explicitly with `adaptive/registry.py`. See adaptive guide for limits and example outputs.
