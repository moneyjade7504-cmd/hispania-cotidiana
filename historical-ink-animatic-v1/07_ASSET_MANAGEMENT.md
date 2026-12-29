# 07 — ASSET MANAGEMENT
## Quản lý thư viện nhân vật, bối cảnh và đạo cụ

### 1. Folder structure cho từng video
```text
PROJECT_ID/
  00_RESEARCH/
  01_SCRIPT/
  02_VOICEOVER/
  03_SRT/
  04_CHARACTER_BIBLE/
    CHAR_MAIN_01/
      model_sheet/
      expressions/
      mouth_shapes/
      poses/
      costume_variants/
    supporting/
    crowd/
  05_SCENE_BIBLE/
    ENV_01/
      master_background/
      camera_variants/
      parallax_layers/
      weather_variants/
    ENV_02/
  06_PROPS/
  07_SCENE_MAP/
  08_GENERATED_SCENES/
  09_ANIMATION/
  10_EDIT/
  11_EXPORT/
  12_QC/
```

### 2. Naming convention
Dùng ID ổn định và số phiên bản:
- `CHAR_MAIN_01_MODEL_v01.png`
- `CHAR_MAIN_01_EXPR_ANGRY_v01.png`
- `CHAR_MAIN_01_MOUTH_A_v01.png`
- `ENV_PORT_01_MASTER_WIDE_v01.png`
- `ENV_PORT_01_NIGHT_WIDE_v01.png`
- `PROP_MAP_01_v01.png`
- `SC_001_IMAGE_v01.png`
- `SC_001_ANIM_v01.mp4`

Không đặt tên kiểu `final_final_new2.png`.

### 3. Reference priority
Khi tạo ảnh mới, thứ tự tham chiếu:
1. Character model sheet đã duyệt.
2. Environment master đã duyệt.
3. Prop reference đã duyệt.
4. Master Style prompt.
5. Scene-specific description.

### 4. Versioning
- Không ghi đè asset đã được dùng trong scene đã duyệt.
- Khi sửa model sheet, tăng version và rà soát tất cả scene liên quan.
- Lưu một `asset_manifest.csv` để biết scene nào dùng asset nào.
- Ghi rõ asset mới, asset tái sử dụng và asset đã loại bỏ.

### 5. Reuse policy
Có thể tái sử dụng:
- Nhân vật và rig trong cùng dự án.
- Nhân vật lịch sử quay lại ở phần tiếp theo nếu cùng cách diễn giải tạo hình.
- Background địa điểm quay lại.
- Crowd silhouettes, props phổ thông, hiệu ứng và animation chung.

Không tái sử dụng máy móc:
- Trang phục sai thời kỳ.
- Kiến trúc của một nền văn hóa cho địa điểm khác.
- Nhân vật không liên quan chỉ vì có sẵn asset.
- Đạo cụ có niên đại không phù hợp.
