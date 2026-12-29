> **V6.2 ưu tiên:** Đọc `PRODUCTION_LOCK_V6_2.md` trước. Chuẩn hình thể duy nhất là `reference/PRIMARY_ANGULAR_PROFILE_LOCK.webp`; các hình/model cũ chỉ dùng nếu phù hợp chuẩn mới.

# PROMPT MASTER — sử dụng prompt tiếng Anh, thoại theo ngôn ngữ dự án
## Base image prompt
Original 2D historical editorial cartoon, approved civilian character design: compact angular profile face with defined nose and chin, small head, slender elongated body, filled articulated arms and legs, varied natural body shapes and ages, dark warm brown ink outlines, flat muted earthy colors with subtle hand-painted shading, period-appropriate civilian garments and props. Detailed hand-drawn historical environment, atmospheric perspective, textured plaster, stone and wood, natural coherent lighting, cinematic full-bleed 16:9. [PERIOD/PLACE], [ACTION], [CAST_ID+description], [CAMERA], [LIGHT]. Keep full body and feet visible for locomotion shots. No text unless requested.
Negative: oversized round head, stick-line limbs, military armor or shield by default, extra fingers/limbs, disconnected joints, distorted face, foot cropped, duplicated character, random costume change, modern object, logo, watermark, border, UI, labels, prompt leakage, 3D, anime, photorealism.
## Asset prompt
Same approved identity [ID] in [ANGLE] neutral pose, head-to-toe with clean alpha background, consistent scale and light, no shadow baked, limbs visible and separate from torso as possible. Generate separate turnaround and part sheet; do not assume model image is already rigged.
## Background prompt
[PERIOD] [PLACE] [TIME/WEATHER] empty background plate, no people, no moving props baked unless intentionally static, consistent ground plane, room for actors, hand-drawn 2D historical architectural illustration, depth and atmospheric color, 16:9 full bleed. Separate foreground objects when needed.
## Motion prompt
[SCENE_ID] [DURATION] [ACTOR_ID] walks [direction] on ground plane from [start] to [end], natural alternating foot contacts and opposing free arm swing, coherent cloth, same face and costume throughout, prop attached to grip, no sliding or morphing. [secondary environmental movement], [camera]. Full body in view. Use precise action cue tied to narration. Render only motion permitted by tool; inspect actual output.


**V5 override:** Đọc `V5_WORLD_SYSTEM.md` ở thư mục gốc trước khi triển khai; tài liệu này xác định trạng thái code và phần chỉ là catalog, thay thế mọi mô tả số lượng cũ.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.


## V6.1 — Adaptive production override
On each new script + voice, read `adaptive/ADAPTIVE_DIRECTOR.md` and run `adaptive/director.py` with the new project ID, voice, verified SRT if available and shared project history. Review scene semantics, continuity, historical accuracy and pending asset gaps. Four hook scenes in 10s, regular cuts 3–6s, rotate camera/action/extras, preserve named identities and locked style. Draft assets are not rendered assets. Register reviewed assets explicitly with `adaptive/registry.py`. See adaptive guide for limits and example outputs.
