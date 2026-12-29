# HISTORY CIVILIAN MASTER V6.2 — Production Pack
Bắt đầu bằng `SKILL.md`, `PRODUCTION_LOCK_V6_2.md` và `START_PROMPT.txt`. Đây là bản tổng hợp V6.1 + các bản vá Cooking V2/V3/V4, không thay thế toàn bộ engine cũ bằng rig artwork mới.

- `reference/PRIMARY_ANGULAR_PROFILE_LOCK.webp`: chuẩn nhân vật cao nhất.
- `adaptive/`: lập kế hoạch theo script/voice/SRT, asset queue và registry.
- `engine/`: thư viện procedural, demo và code V6.1.
- `production_patches/03_costume_current/`: code, SVG, nền, preview và MP4 nấu ăn mới nhất.
- `templates/`: các mẫu sản xuất.

Cài Python 3, FFmpeg/ffprobe; engine dùng Pillow; bản vá nấu ăn cần thêm NumPy, OpenCV, CairoSVG. Từ thư mục gốc chạy lệnh mẫu trong adaptive/ADAPTIVE_DIRECTOR.md. Với bản vá nấu ăn chạy `python production_patches/03_costume_current/render.py --preview` hoặc chạy render đầy đủ theo hướng dẫn trong thư mục đó. Đọc giới hạn trước khi dùng.

---
## README V6.1 lưu lại
# HISTORY CINEMATIC V5 — CIVILIAN MASTER
Bộ độc lập, ngày 09/12/2026. Đây là bản tổng hợp thay thế các V1–V3, lấy model dân thường đã duyệt làm chuẩn. Mở `SKILL.md` trước, rồi `MASTER_SKILL.md`. Chạy demo trong `engine/` theo hướng dẫn. V3 chỉ lưu để đối chiếu, không phải preset mặc định.

## Thứ tự ưu tiên
1. Yêu cầu mới nhất của người dùng, `STYLE_DNA.md`, `CHARACTER_DNA.md`.
2. `reference/APPROVED_MODEL_SHEET.png` cho đa dạng hình dáng, `APPROVED_PROFILE.png` cho mặt nghiêng và tỷ lệ, `APPROVED_MARKET.png` cho cách đặt người vào cảnh.
3. 15 ảnh tham chiếu gốc cho ánh sáng, phối cảnh và bối cảnh; không lấy lại thiết kế người que hoặc logo.
4. Engine là bản thử rig độc lập, không phải artwork chuẩn để dùng nguyên xi trong video cuối.

## Dùng ngay
- Dán `START_PROMPT.txt` với script, voice, SRT; đọc các file DNA và QC.
- Để xem clip: `engine/DEMO_CROWD.mp4` (6 giây, 720p, 30 fps, không voice).
- Để chạy lại: cài Python 3, Pillow và FFmpeg, dùng lệnh trong `engine/README.md`.
- Các ảnh tham chiếu là ảnh người dùng cung cấp hoặc đã duyệt; không phát hành lại hình của video nguồn như footage sản xuất. Tạo artwork mới.

## Giới hạn
16 model rig tham số là bản minh họa bằng code, không phải 64 nhân vật AI đã tách lớp. Bảng model là ảnh tĩnh dùng để phát triển asset. Bản thử có đi bộ, tay tự do đung đưa, chớp mắt, 3 biểu cảm, vẫy tay, đạo cụ gắn tay, bóng tiếp xúc, chim/bụi/lửa/gợn nước và zoom đơn giản. Clip kiểm tra chỉ chạy 6 model, chim/bụi; các hiệu ứng còn lại có code nhưng chưa được kiểm tra trong clip này. Đi bộ có IK hai khớp, chưa đạt animation phim chuyên nghiệp; chuyển giao vật, ngồi, chạy, xe/động vật, parallax nhiều lớp, rig ảnh AI chính xác và đồng bộ khẩu hình cần asset và triển khai thêm. Không tự động biến một ảnh tĩnh thành nhân vật chuyển động hoàn chỉnh. Thông số video nguồn chưa xác minh từ ảnh tĩnh.


**V5 override:** Đọc `V5_WORLD_SYSTEM.md` ở thư mục gốc trước khi triển khai; tài liệu này xác định trạng thái code và phần chỉ là catalog, thay thế mọi mô tả số lượng cũ.


**V5.1 bổ sung:** đọc `DIRECTION_DNA.md` và xem `reference/APPROVED_8_DIRECTION_SHEET.png` trước khi tạo model 8 hướng. 4 model ảnh × 8 pose đã tách; 64 cấu hình rig V5 vẫn là hệ riêng. Không tuyên bố walk cycle 8 hướng đã hoàn thành.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.


## V6.1 — Adaptive production override
On each new script + voice, read `adaptive/ADAPTIVE_DIRECTOR.md` and run `adaptive/director.py` with the new project ID, voice, verified SRT if available and shared project history. Review scene semantics, continuity, historical accuracy and pending asset gaps. Four hook scenes in 10s, regular cuts 3–6s, rotate camera/action/extras, preserve named identities and locked style. Draft assets are not rendered assets. Register reviewed assets explicitly with `adaptive/registry.py`. See adaptive guide for limits and example outputs.
