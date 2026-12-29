> **V6.2 ưu tiên:** Đọc `PRODUCTION_LOCK_V6_2.md` trước. Chuẩn hình thể duy nhất là `reference/PRIMARY_ANGULAR_PROFILE_LOCK.webp`; các hình/model cũ chỉ dùng nếu phù hợp chuẩn mới.

# V5.1 — Direction DNA

**Ưu tiên:** tài liệu này bổ sung V5, không xóa 64 cấu hình procedural, hành động, camera, crowd, môi trường. Không gọi 64 cấu hình là 64 model 8 hướng đã hoàn thành.

## Tài sản đã có
- `reference/APPROVED_8_DIRECTION_SHEET.png`: bảng mẫu người dùng vừa chấp thuận; 4 nhân vật, tám hướng, các panel phụ trợ không phải rig.
- `engine/assets/turnaround/`: 32 PNG RGBA cắt từ bảng, có manifest anchor ở chân. Một số bóng gốc còn giữ lại; độ phân giải gốc từng sprite nhỏ, cần artwork riêng ở kích thước lớn khi sản xuất cận cảnh. Không coi mask tự động là tách lớp xương.
- T01 nam trưởng thành, T02 nữ trưởng thành, T03 người cao tuổi, T04 trẻ em. ID T tách khỏi C01–C64 để không gán sai identity.
- `engine/directional.py`: chọn góc gần nhất, tính heading từ vector đường đi, compositing theo foot anchor. Module độc lập, chưa thay thế rig của render.py.
- `engine/demo_directions.py`: demo tám góc, mỗi góc giữ 1 giây. Đây là chuyển góc pose tĩnh, không phải đi bộ 8 hướng hoặc quay mượt nội suy.

## Góc cố định
0 trước (về phía máy quay / xuống màn hình), 45 trước phải, 90 phải, 135 sau phải, 180 sau, 225 sau trái, 270 trái, 315 trước trái. `heading(dx,dy)` dùng tọa độ màn hình y tăng xuống. Nếu vận tốc gần 0 giữ hướng cũ. Không lật ảnh nếu làm đảo vị trí vật bất đối xứng. Duy trì chiều cao trong cùng identity và foot anchor theo mặt đất. Khi đổi góc ở biên 22.5° nên có hysteresis 5–8° và thời gian giữ tối thiểu 0.15s (quy chuẩn mở rộng, chưa code).

## Production contract (chưa triển khai toàn bộ)
Mỗi character ID phải có 8 ảnh idle riêng, 8 bộ layer (đầu, tóc, torso, tay trên/dưới, bàn tay, đùi, cẳng chân, giày, áo choàng, đạo cụ), rig pivot và thứ tự che khuất theo từng góc. Giữ identity bằng reference sheet. Không dùng front/back giả bằng mirror. Kiểm tra tay, dây túi, gậy, đường viền áo; sửa điểm không nhất quán từ AI trước khi khóa. Tạo walk cycle 8–12 key poses mỗi hướng, nội suy theo thời gian, foot lock, bước và tốc độ phù hợp. Pose quay người nối theo hướng liền kề; không crossfade làm xuất hiện hai tay/đầu. Đạo cụ giữ anchor bàn tay, depth sort theo chân, cảnh vật che đúng lớp. Camera góc cao/thấp cần asset riêng, không gọi 8 hướng yaw là mọi góc camera.

## Quy trình mở rộng 64 model
Duyệt từng bảng turnaround, tách ảnh, kiểm tra độ phân giải/mask, ghi manifest, rig từng hướng, test idle/walk/run/interaction, duyệt clip rồi đánh dấu ready. Chỉ tăng số model hoàn chỉnh khi QC thật sự đạt. 64 × 8 = 512 pose idle là mục tiêu, không phải số pose đã tạo.

## Chạy demo
`python engine/demo_directions.py` (Pillow, FFmpeg; font DejaVu Sans trên Linux, đổi font path nếu dùng Windows). Có thể import `directional.composite()` trong compositor khác. Demo cũ V5 vẫn chạy độc lập.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.
