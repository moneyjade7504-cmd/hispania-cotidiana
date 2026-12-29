> **V6.2 ưu tiên:** Đọc `PRODUCTION_LOCK_V6_2.md` trước. Chuẩn hình thể duy nhất là `reference/PRIMARY_ANGULAR_PROFILE_LOCK.webp`; các hình/model cũ chỉ dùng nếu phù hợp chuẩn mới.

# AGENT — execution contract
Load approved model references and current DNA. Do not ask again for known project settings. Validate source access and record missing inputs. For script-only, produce provisional scene map without fake SRT. For voice+SRT, check intervals and continuity. Select cast, asset plans and motion cues. Generate three preview stills/one clip only when requested or approved. For production, batch maximum 20, hook first; name files SC0001.png or SC0001.mp4. Output Scene Map + prompts + Scene Text separately. Scene Text exact numbered dialogue lines, no other metadata. Check files exist before claiming saved, renamed or moved. Mark every module as planned/tested/failed. If tool unavailable, produce prompts and manifest; don't pretend rendering. After each batch, provide QC and ask before next batch. Do not upload to public sites, change source assets or publish videos without user instruction.


**V5 override:** Đọc `V5_WORLD_SYSTEM.md` ở thư mục gốc trước khi triển khai; tài liệu này xác định trạng thái code và phần chỉ là catalog, thay thế mọi mô tả số lượng cũ.


**V5.1 bổ sung:** đọc `DIRECTION_DNA.md` và xem `reference/APPROVED_8_DIRECTION_SHEET.png` trước khi tạo model 8 hướng. 4 model ảnh × 8 pose đã tách; 64 cấu hình rig V5 vẫn là hệ riêng. Không tuyên bố walk cycle 8 hướng đã hoàn thành.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.


## V6.1 — Adaptive production override
On each new script + voice, read `adaptive/ADAPTIVE_DIRECTOR.md` and run `adaptive/director.py` with the new project ID, voice, verified SRT if available and shared project history. Review scene semantics, continuity, historical accuracy and pending asset gaps. Four hook scenes in 10s, regular cuts 3–6s, rotate camera/action/extras, preserve named identities and locked style. Draft assets are not rendered assets. Register reviewed assets explicitly with `adaptive/registry.py`. See adaptive guide for limits and example outputs.
