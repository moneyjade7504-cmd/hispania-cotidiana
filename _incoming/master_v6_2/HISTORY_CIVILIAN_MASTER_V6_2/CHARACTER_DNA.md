> **V6.2 ưu tiên:** Đọc `PRODUCTION_LOCK_V6_2.md` trước. Chuẩn hình thể duy nhất là `reference/PRIMARY_ANGULAR_PROFILE_LOCK.webp`; các hình/model cũ chỉ dùng nếu phù hợp chuẩn mới.

# CHARACTER DNA — thư viện dân thường
`engine/characters.json` chứa 16 model parametric với chiều cao, build, tóc, da, trang phục, props và tốc độ. Bảng model được duyệt là visual bible, không đồng nghĩa với 16 sprite tách lớp sẵn. Mỗi model sản xuất cần ảnh riêng trước/nghiêng/3-4/sau và pose toàn thân trung tính, chân tay tách rời, nền alpha. Không thêm giới tính/tuổi vào hình bằng chữ.

Quy tắc: người lớn đầu nhỏ và mặt có mũi/cằm, cổ ngắn, chân dài có độ dày; người già bước ngắn, thân hơi khom tùy người; trẻ có chiều cao nhỏ và nhịp linh hoạt, không chỉ scale mọi chi tiết; vóc dáng gầy, trung bình, đậm người, vai rộng/hẹp. Đa dạng tóc thẳng/xoăn/búi/tết/bạc/hói, râu, sắc da tự nhiên; outfit phù hợp vùng và địa vị, không đóng đinh nghề theo giới. Giữ cùng model identity qua cảnh. Không có đội hình marching đồng bộ khi mô tả dân thường.

## Rig sản xuất
Local foot origin (0,0), joint root pelvis, spine, neck, head, clavicle, shoulder, elbow, wrist, hip, knee, ankle, toe; mỗi part RGBA, ghi pivot và parent. Tách mắt/lông mày/miệng và hand poses. Hand grip dùng local offset, khi đổi tay xác định một owner duy nhất. Skin tone, nét viền, scale và shadow giữ nhất quán. Mỗi góc camera có turnaround đã duyệt, không mirror chữ/đạo cụ bất đối xứng. Layer order: tay/chân xa → torso/cloth → tay/chân gần → prop/hand grip theo occlusion.

## Biểu cảm sản xuất
Neutral, happy, worried, sad, surprised, angry, tired, focused, confused, determined. Engine hiện chỉ neutral/happy/worried + blink; các biểu cảm còn lại là asset cần tạo. Cử chỉ: idle, walk, fast walk, run, carry, talk, point, wave, sit, kneel, eat, lift, trade; chỉ walk/idle/wave và carry đơn giản đã có trong rig prototype.


**V5 override:** Đọc `V5_WORLD_SYSTEM.md` ở thư mục gốc trước khi triển khai; tài liệu này xác định trạng thái code và phần chỉ là catalog, thay thế mọi mô tả số lượng cũ.


**V5.1 bổ sung:** đọc `DIRECTION_DNA.md` và xem `reference/APPROVED_8_DIRECTION_SHEET.png` trước khi tạo model 8 hướng. 4 model ảnh × 8 pose đã tách; 64 cấu hình rig V5 vẫn là hệ riêng. Không tuyên bố walk cycle 8 hướng đã hoàn thành.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.


## V6.1 — Adaptive production override
On each new script + voice, read `adaptive/ADAPTIVE_DIRECTOR.md` and run `adaptive/director.py` with the new project ID, voice, verified SRT if available and shared project history. Review scene semantics, continuity, historical accuracy and pending asset gaps. Four hook scenes in 10s, regular cuts 3–6s, rotate camera/action/extras, preserve named identities and locked style. Draft assets are not rendered assets. Register reviewed assets explicitly with `adaptive/registry.py`. See adaptive guide for limits and example outputs.
