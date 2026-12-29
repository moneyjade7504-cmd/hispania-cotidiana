> **V6.2 ưu tiên:** Đọc `PRODUCTION_LOCK_V6_2.md` trước. Chuẩn hình thể duy nhất là `reference/PRIMARY_ANGULAR_PROFILE_LOCK.webp`; các hình/model cũ chỉ dùng nếu phù hợp chuẩn mới.

# QC — release gate
Record PASS / REVISE / NOT_TESTED per shot. Reject if any critical item fails.
- [ ] Historical date/place, costumes, architecture, props checked against research.
- [ ] Correct civilian identity, profile/angular face or approved alternate angle; no unrequested soldiers.
- [ ] Full body visible for locomotion tests, no unintended cropped feet or hands; exactly two arms/two legs unless documented exception.
- [ ] Leg length constant, knee direction anatomically plausible, foot stays planted during stance, no ground penetration, no detached wrists or prop drift.
- [ ] Natural independent arm swings, head and blink; carried object steady, no exaggerated synchronized movement.
- [ ] Crowd variation in age/build/role/outfit/phase; no unnecessary repeated five identities; continuity for recurring characters.
- [ ] Background varied by narration; correct depth, shadows, no walking through props/walls, no layer halos.
- [ ] One main action per shot, secondary effects support story; no indiscriminate zoom-only treatment.
- [ ] No logo, watermark, border, English labels in Spanish video or leaked prompt.
- [ ] Scene timeline continuous; voice sync; no duplicate/missing dialogue; captions optional and verified.
- [ ] Render actual MP4, check FPS/resolution/duration/audio, play at speed and inspect start/middle/end.
- [ ] Final delivery includes file paths and explicit limitations; no unverified features called ready.


**V5 override:** Đọc `V5_WORLD_SYSTEM.md` ở thư mục gốc trước khi triển khai; tài liệu này xác định trạng thái code và phần chỉ là catalog, thay thế mọi mô tả số lượng cũ.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.


## V6.1 — Adaptive production override
On each new script + voice, read `adaptive/ADAPTIVE_DIRECTOR.md` and run `adaptive/director.py` with the new project ID, voice, verified SRT if available and shared project history. Review scene semantics, continuity, historical accuracy and pending asset gaps. Four hook scenes in 10s, regular cuts 3–6s, rotate camera/action/extras, preserve named identities and locked style. Draft assets are not rendered assets. Register reviewed assets explicitly with `adaptive/registry.py`. See adaptive guide for limits and example outputs.
