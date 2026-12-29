---
name: history-cinematic-civilian-v6-2
description: Lập kế hoạch, tạo asset và diễn hoạt video lịch sử 2D dân thường theo model tham chiếu đã duyệt; đồng bộ kịch bản, voice và SRT; kiểm soát chất lượng theo batch.
---
# Skill entry point
Đọc README.md, MASTER_SKILL.md, STYLE_DNA.md, CHARACTER_DNA.md, MOTION_DNA.md, ENVIRONMENT_DNA.md, CAMERA_DNA.md, PROMPT_MASTER.md, QC_CHECKLIST.md, AGENT.md theo thứ tự. Xem 3 reference đã duyệt. Áp dụng các template. Nếu chỉ có script, trả scene plan tạm thời; không bịa timeline. Nếu không có công cụ tạo ảnh hoặc video, xuất prompt, manifest và báo đúng giới hạn; không tuyên bố đã render. Dùng engine/render.py để kiểm tra chuyển động procedural, không thay thế artwork sản xuất. Không tự tạo ảnh nếu người dùng chỉ yêu cầu phân cảnh. Không sử dụng V3 archive trừ khi được yêu cầu so sánh.


**V5 override:** Đọc `V5_WORLD_SYSTEM.md` ở thư mục gốc trước khi triển khai; tài liệu này xác định trạng thái code và phần chỉ là catalog, thay thế mọi mô tả số lượng cũ.


**V5.1 bổ sung:** đọc `DIRECTION_DNA.md` và xem `reference/APPROVED_8_DIRECTION_SHEET.png` trước khi tạo model 8 hướng. 4 model ảnh × 8 pose đã tách; 64 cấu hình rig V5 vẫn là hệ riêng. Không tuyên bố walk cycle 8 hướng đã hoàn thành.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.


## V6.1 — Adaptive production override
On each new script + voice, read `adaptive/ADAPTIVE_DIRECTOR.md` and run `adaptive/director.py` with the new project ID, voice, verified SRT if available and shared project history. Review scene semantics, continuity, historical accuracy and pending asset gaps. Four hook scenes in 10s, regular cuts 3–6s, rotate camera/action/extras, preserve named identities and locked style. Draft assets are not rendered assets. Register reviewed assets explicitly with `adaptive/registry.py`. See adaptive guide for limits and example outputs.

## V6.2 — highest-priority production override
Read PRODUCTION_LOCK_V6_2.md and the primary angular profile references BEFORE every other style reference. Use production_patches/03_costume_current for the latest cooking prototype. Rules apply to new production; old engines remain prototypes.
