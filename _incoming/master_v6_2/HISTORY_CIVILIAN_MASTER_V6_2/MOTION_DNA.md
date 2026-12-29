> **V6.2 ưu tiên:** Đọc `PRODUCTION_LOCK_V6_2.md` trước. Chuẩn hình thể duy nhất là `reference/PRIMARY_ANGULAR_PROFILE_LOCK.webp`; các hình/model cũ chỉ dùng nếu phù hợp chuẩn mới.

# MOTION DNA — chuẩn và giới hạn triển khai
## Chuẩn sản xuất
Walk loop 8 key poses, 24–30fps nội suy: contact, down, passing, up, contact đối bên, down, passing, up. Hai chân lệch nửa chu kỳ; khoảng 60–65% stance, còn lại swing. Root displacement = tốc độ × thời gian. Chân trụ có tọa độ world cố định đến lúc nhấc; IK hai xương giải gối và ankle trong tầm với. Không đảo gối, kéo dài chân, trượt chân, bật gót bất hợp lý. Hông nhún nhẹ, tay tự do đối pha chân gần, elbow hơi gập; tay giữ rổ không vung. Trọng tâm nghiêng nhẹ phù hợp hành động. Người già bước ngắn; gậy có plant-release; trẻ bước nhanh, không đồng bộ. Khẩu hình/biểu cảm phụ thuộc lời thoại, không rung mặt.
## Module hiện tại
`engine/render.py`: walk với stance bù root và IK, arm swing, idle, wave, blink, 3 biểu cảm, carry prop, bóng, zoom; effects birds/dust/flame/water. 64 cấu hình model procedural. Demo render 6 giây dùng 6 model, birds/dust. Các effect flame/water và zoom có code nhưng chưa xác nhận bằng clip demo. Cane grip có nhưng chưa có plant-release riêng. Rig vẫn đơn giản, chưa tách AI asset thành xương thực.
## Module mở rộng (chưa có trong renderer V5)
Run: tạo flight phase, chuyển trọng tâm; sit/stand: hip trajectory, seat contact; eat: hand+spoon parent; handoff: chuyển owner ở thời điểm grip contact; cart: wheel angle = displacement/radius, bánh không trượt; cloth/hair: secondary sway, không đổi identity; crowd: tránh va chạm và depth mask; animal: gait theo loài; parallax: camera transform khác theo depth; smoke: particle alpha; lip sync: viseme timestamps. Dựng bằng rig hoặc pose assets, test trước khi ghi PASS. Không nhập engine V1/V3 mà không điều chỉnh model lock.


**V5 override:** Đọc `V5_WORLD_SYSTEM.md` ở thư mục gốc trước khi triển khai; tài liệu này xác định trạng thái code và phần chỉ là catalog, thay thế mọi mô tả số lượng cũ.


**V5.1 bổ sung:** đọc `DIRECTION_DNA.md` và xem `reference/APPROVED_8_DIRECTION_SHEET.png` trước khi tạo model 8 hướng. 4 model ảnh × 8 pose đã tách; 64 cấu hình rig V5 vẫn là hệ riêng. Không tuyên bố walk cycle 8 hướng đã hoàn thành.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.


## V6.1 — Adaptive production override
On each new script + voice, read `adaptive/ADAPTIVE_DIRECTOR.md` and run `adaptive/director.py` with the new project ID, voice, verified SRT if available and shared project history. Review scene semantics, continuity, historical accuracy and pending asset gaps. Four hook scenes in 10s, regular cuts 3–6s, rotate camera/action/extras, preserve named identities and locked style. Draft assets are not rendered assets. Register reviewed assets explicitly with `adaptive/registry.py`. See adaptive guide for limits and example outputs.
