# Agent batch instructions — EP001 Pilot
**Inputs:** `Scene_Map_DNA_Prompt.md` (GLOBAL STYLE/CHARACTER/MOTION LOCK + 16 cảnh), `asset_manifest.csv`, `batch_manifest.csv`, `character_bible.md`, ảnh tham chiếu đã duyệt (chưa có).
**Folder đầu ra:** `episodes/EP001_pilot_constantinopla_1min/batch_01/` và `batch_02/` (file `001.png`…).

## Batch 1 — 15 asset nền tảng (nhân vật, biểu cảm, bối cảnh, đạo cụ)
1. Chỉ làm 15 dòng `batch=1` trong batch_manifest.csv. Dùng CHARACTER_MASTER / EXPRESSIONS / FRAME_LOOP / BACKGROUND_MASTER / PROP_MASTER + GLOBAL STYLE LOCK.
2. Tạo đủ cả 15 trước, rồi mới QC hàng loạt: đúng nhận diện, đúng thời kỳ (Santa Sofía KHÔNG có minaret năm 1453; không cờ hiện đại), giải phẫu tay/chân, nền trong suốt cho nhân vật/đạo cụ, không lọt chữ, đúng 16:9 cho background.
3. Sửa ảnh lỗi → đổi tên theo `expected_filename` → ghi `actual_path`, `qc_status`.
4. DỪNG, chờ người dùng duyệt nhân vật. Bản được duyệt = v001 và trở thành ảnh tham chiếu bắt buộc cho batch 2.

## Batch 2 — 14 keyframe cảnh (S006, S012 là bản đồ vector, KHÔNG tạo bằng AI)
Ghép nhân vật/bối cảnh đã duyệt theo image prompt từng cảnh. Cùng quy trình: tạo đủ → QC → đổi tên → dừng chờ duyệt.

## Sau khi duyệt batch 2
Motion: Google Flow/công cụ video với motion prompt + GLOBAL MOTION LOCK, mỗi clip dài đúng (end−start) + 0,5 s đệm; bản đồ, nhãn, thẻ ngày dựng trong After Effects/CapCut từ `MAP_CONST1453_schematic.svg`.

## Báo cáo
Chỉ báo file thật đã tồn tại (đường dẫn kiểm tra được). Nếu không có công cụ tạo ảnh: trả về hàng đợi + trạng thái BLOCKED.
