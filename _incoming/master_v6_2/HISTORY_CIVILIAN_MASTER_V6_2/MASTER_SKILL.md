> **V6.2 ưu tiên:** Đọc `PRODUCTION_LOCK_V6_2.md` trước. Chuẩn hình thể duy nhất là `reference/PRIMARY_ANGULAR_PROFILE_LOCK.webp`; các hình/model cũ chỉ dùng nếu phù hợp chuẩn mới.

# MASTER SKILL — từ ý tưởng đến video
## 0. Khóa dự án
Ghi PROJECT_ID, kênh, ngôn ngữ (mặc định tiếng Tây Ban Nha nếu phù hợp), thời kỳ, địa điểm, tầng lớp xã hội, độ dài voice, tỉ lệ 16:9. Đầu vào: script, WAV/MP3, SRT (nếu có), mẫu phong cách, thông số xuất. Mục tiêu 1920×1080 30fps, không khung viền. Không sử dụng thông số của video nguồn như đã đo khi chỉ có ảnh.
## 1. Nghiên cứu và nội dung
Lập claim ledger: sự kiện, ngày, địa danh, nguồn, mức chắc chắn. Kiểm tra quần áo, đồ dùng, nhà cửa và giao thông theo vùng/thời kỳ. Không tái sử dụng nguyên mẫu La Mã cho thời trung cổ hoặc Mexico 1950. Không bịa lời trích dẫn. Nếu giả lập đời sống, ghi rõ tính tái dựng trong hồ sơ. Hook nêu câu hỏi/tình huống cụ thể, phát triển theo nguyên nhân, đời sống, hệ quả và payoff; tránh mở đầu dài. CTA sau khi có giá trị.
## 2. Audio và timeline
Voice là đồng hồ chính. SRT đã căn theo voice thì giữ timestamps gốc. Nếu chưa có, tạo timing provisional và căn thủ công/ASR trước khi sản xuất. 10 giây đầu mục tiêu 4 cảnh 2–3s nếu đúng lời, các cảnh thường 3–6s, map có thể dài hơn. Chia theo một ý chính/cảnh, phủ timeline liên tục, không chồng lấn. Giữ nguyên thoại khi xuất SCENE_TEXT.txt: chỉ dòng đánh số 1., 2., không timestamp, không ID, không title.
## 3. Casting và bối cảnh
Lập character bible: ID, tuổi, nghề, ngoại hình, biểu cảm, trang phục, prop, chiều cao, góc nhìn, pivot, continuity. Cast từ 64 cấu hình + biến thể; không ép dùng toàn bộ. Lập environment bible theo ánh sáng và địa lý. Chọn 3 keyframe (toàn thân/đám đông/nội thất) + một test chuyển động để duyệt trước batch.
## 4. Asset và rig
Tạo background plate sạch 16:9, no people/watermark, lớp foreground nếu cần. Tạo sprite full-body nền alpha thật; phần head/hair/face/torso/upper-arm/forearm/hand/thigh/shin/shoe/prop riêng, khớp có overlap. Ghi pivot pixel và layer order. Dùng cùng ID cho cùng nhân vật; không đổi tóc/mặt theo cảnh. Các props tách riêng và gắn joint tương ứng. Dùng model sheet làm reference, không phải rig đã cắt. Kiểm tra hai tay/chân, mắt, hướng bàn chân, alpha và đường viền.
## 5. Diễn hoạt
Chọn motion theo động từ lời thoại. Nhân vật bước thật: heel strike→weight transfer→passing→toe off→swing; chân trụ giữ mặt đất, thân nhún vừa đủ, tay tự do vung đối pha; tay mang đồ giữ grip. Nhân vật nền lệch pha và hướng. Ánh sáng, bóng, lửa, khói, xe, nước được diễn hoạt khi phù hợp. Camera chỉ hỗ trợ câu chuyện, không thay chuyển động nhân vật. Dùng rig/key pose, hoặc image-to-video được người dùng cung cấp nếu cần cảnh phức tạp; kiểm tra morphing.
## 6. Batch
BATCH_01 chứa hook và các cảnh tiếp theo đến tối đa 20 cảnh. Mỗi batch tối đa 20; tên SC0001…; lưu scene map, prompt, scene text, asset manifest và motion plan. Không render quá số lượng được yêu cầu. Sau khi kiểm tra, chuyển file vào collection/batch tương ứng nếu có quyền và công cụ; nếu không chỉ xuất manifest. Dừng để duyệt batch tiếp theo. Không tuyên bố đã chuyển collection nếu chưa làm.
## 7. Dựng và xuất
Dựng theo timeline tuyệt đối; giữ nguyên voice; nhạc nền và SFX nhẹ dưới lời thoại, tránh che giọng; chỉ thêm phụ đề/chữ nếu được yêu cầu, tiếng của video, không prompt rò rỉ. Giữ continuity, kiểm tra cut, audio clipping, lip sync nếu có. Mục tiêu MP4 H264, 1080p native, 30fps, AAC 48kHz, 16:9. Demo code 720p, tùy chọn upscale 1080p không tương đương native 1080p.
## 8. QC và giao
Kiểm tra từng shot đầu/giữa/cuối, xem liên tục ở tốc độ thật, đọc timeline, kiểm tra silhouette và lịch sử. Đánh dấu PASS/REVISE/NOT_TESTED. Giao file MP4, scene map, manifest, captions (nếu yêu cầu), project settings, report và nêu rõ phần chưa kiểm chứng. Không gọi ảnh tĩnh là video.


**V5 override:** Đọc `V5_WORLD_SYSTEM.md` ở thư mục gốc trước khi triển khai; tài liệu này xác định trạng thái code và phần chỉ là catalog, thay thế mọi mô tả số lượng cũ.


**V5.1 bổ sung:** đọc `DIRECTION_DNA.md` và xem `reference/APPROVED_8_DIRECTION_SHEET.png` trước khi tạo model 8 hướng. 4 model ảnh × 8 pose đã tách; 64 cấu hình rig V5 vẫn là hệ riêng. Không tuyên bố walk cycle 8 hướng đã hoàn thành.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.


## V6.1 — Adaptive production override
On each new script + voice, read `adaptive/ADAPTIVE_DIRECTOR.md` and run `adaptive/director.py` with the new project ID, voice, verified SRT if available and shared project history. Review scene semantics, continuity, historical accuracy and pending asset gaps. Four hook scenes in 10s, regular cuts 3–6s, rotate camera/action/extras, preserve named identities and locked style. Draft assets are not rendered assets. Register reviewed assets explicitly with `adaptive/registry.py`. See adaptive guide for limits and example outputs.
