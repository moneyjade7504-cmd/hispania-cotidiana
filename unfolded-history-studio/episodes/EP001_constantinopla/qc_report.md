# QC report — EP001 Pilot "Los barcos que cruzaron una montaña"
**Revision / date:** rev B (render v2 final) / 2026-12-02 / tự kiểm (Claude)

## File đã tạo thật (đường dẫn đã kiểm tra)
| File | Nội dung |
|---|---|
| `EP001_pilot_Los_barcos_que_cruzaron_una_montana_1080p.mp4` | BẢN CHÍNH — 1920x1080, 25fps, H.264 + AAC 48kHz stereo, 64,00 s, 77 MB |
| `subtitles_es.srt` | Phụ đề ES tách riêng (16 dòng, khớp giọng) |
| `EP001_preview_v0_still_frames.mp4`, `EP001_preview_v1_10of14_ai.mp4` | Bản xem trước cũ (để so sánh, có thể xóa) |
| `audio/vo_paced.wav`, `audio/vo_lines/*.mp3`, `audio/music_vidiq.mp3` | Giọng đọc (Francisco, ES Latam) + nhạc nền |
| `render/clips_ai/*.mp4` | 14 clip MiniMax H3 768p gốc |
| `render/maps/*` | Bản đồ vector S006/S012 (SVG + PNG + MP4) |
| `render/overlay.ass` | Lớp chữ (phụ đề, thẻ ngày, nhãn tên, CTA) — sửa được |
| `seo_pack_es.md` | Tiêu đề, mô tả có nguồn, tag, 2 ý tưởng thumbnail |

## Kiểm tra đã làm
- Kỹ thuật: ffprobe 1920x1080/25fps/64,0 s; loudness −14,0 LUFS, true peak −1,5 dBTP, LRA 1,9; blackdetect 0 đoạn đen >0,5 s; silencedetect 0 đoạn câm >1 s.
- Timing: cảnh căn theo độ dài thật của 16 câu thoại + khoảng nghỉ; hook 4 cảnh trong 10,12 s đầu; không hở/chồng.
- Hình: 14 clip AI kiểm 4 khung/clip — nhân vật, trang phục ổn định, không biến dạng; Santa Sofía không minaret; cảnh thất thủ không bạo lực; bản đồ là vector (không AI), ghi "Ruta aproximada" + "Esquema, no a escala".
- Chữ trên hình: toàn bộ ES, chèn hậu kỳ (ASS); không có chữ do AI vẽ.
- Lịch sử: mọi câu thoại có fact ID (fact_ledger.csv); chỗ tranh cãi nói thận trọng ("unas setenta", "hacia el 22 de abril").

## BLOCKER: không còn.
## MAJOR (nên xử lý trước khi đăng chính thức)
1. Bản đồ là sơ đồ tự vẽ, đường bờ chưa theo dữ liệu GIS.
2. Nguồn mới ở mức bách khoa (Britannica/Wikipedia/WHE); chưa đối chiếu nguồn sơ cấp.
3. YouTube yêu cầu đánh dấu nội dung tổng hợp/chỉnh sửa bằng AI khi nó trông giống thật — video này là hoạt hình rõ ràng, nhưng giọng đọc là AI: nên bật nhãn "Altered or synthetic content" khi upload cho an toàn.
## MINOR
- Clip gốc 768p được phóng lên 1080p → hơi mềm so với keyframe 2K.
- Tỷ lệ nhân vật ~6–7 đầu (người dùng đã duyệt giữ).
- S004 bóng sultan khăn nhỏ hơn bản chốt; S011 mái chèo chạm đường lăn; S013 nhìn sang phải.
- Video 64 s (dài hơn mục tiêu 60 s 4 s do khoảng nghỉ tự nhiên giữa câu).

## Bản quyền
Ảnh, clip, giọng, nhạc: tạo bằng vidIQ (gpt_image_2_6, MiniMax H3, giọng Francisco, nhạc AI royalty-free theo mô tả công cụ) — kiểm tra điều khoản vidIQ cho kiếm tiền. Bản đồ và chữ: tự tạo. Không dùng tài sản của kênh khác.

## Chi phí vidIQ (credit)
Nghiên cứu 25 · batch 1 216 · batch 2 168 · giọng 14 · nhạc 25 · 14 clip 400 = **848**.

**Final status:** APPROVED FOR REVIEW (pilot) — chờ người dùng xem và duyệt.

---
# Rev C — Bản hài cắt giấy (2026-12-02)
**File:** `EP001_v2_comic_Los_barcos_que_cruzaron_una_montana_1080p.mp4` — 1920x1080, 25fps, H.264 + AAC 48kHz, 64,00 s, 31 MB.
**Hướng:** người dùng chọn giọng hài như video mẫu (Thanh Pahm). Nhân vật vẽ bằng code (rối vector, IK tay/chân, biểu cảm, nhép miệng ở S009), nền/đạo cụ dùng lại ảnh AI có sẵn; ~149 SFX tổng hợp bằng ffmpeg.
**Kiểm tra:** −14,0 LUFS, peak −1,1 dBFS, LRA 2,2; blackdetect 0; silencedetect 0; lưới 32 khung `render/qc/comic_full_grid.jpg` — 16 cảnh đúng thứ tự, phụ đề ES đủ.
**Lịch sử:** lời thoại giữ nguyên bản đã kiểm chứng; chữ gag (¡CLANK!, ¡GRASA!, ¡MUY POCOS!...) chỉ minh hoạ lời thoại; "+14 días" = "más de dos semanas"; "~70 naves"; bản đồ vẫn "Ruta aproximada / Esquema". S015 (thất thủ) giữ giọng nghiêm, không gag, không bạo lực.
**Tồn đọng:** SFX tổng hợp còn "điện tử"; nhân vật phẳng không đổ bóng; giọng đọc vẫn là giọng kể nghiêm túc; nhãn AI-synthetic khi upload (giọng AI).
**Chi phí thêm:** 78 credit vidIQ (phân tích mẫu 30 + 4 cutout thử 48); bản full: 0 credit.
**Tool:** `render/comic_tools/` (rig.js, full.html, cdp_render.js, mix_full.js).
**Final status:** APPROVED FOR REVIEW (comic v2).

---
# Rev D — Bản render bằng engine Studio V2 (2026-12-02)
**File:** `EP001_v3_engine_Los_barcos_que_cruzaron_una_montana_1080p.mp4` — 1920x1080, 25fps, H.264 + AAC 48kHz stereo, 64,00 s, 45 MB.
**Cách làm:** engine Python `D:\claude\unfolded-history-studio-v2` (thêm lớp `layers`: ảnh cắt nguyên khối/đạo cụ/lớp phủ toàn khung, pop-in, nhún, lắc, trượt, fade; zoom/pan). Dự án: `engine_v3/project.json`. 10 cảnh dùng keyframe batch_02 + đẩy/lia máy; S003, S008, S009, S011 ghép cutout_v1 + đạo cụ batch_01 lên nền ENV; S006/S012 bản đồ vector với lớp xích/tuyến đường hiện dần. Âm thanh: `render/mix.wav` (giọng + nhạc) + 9 SFX → `engine_v3/mix_v3.wav`.
**Kiểm tra:** −14,0 LUFS, true peak −1,9 dBTP; blackdetect 0; silencedetect 0 đoạn >1 s; lưới 16 khung `engine_v3/qc_grid.jpg` — 16 cảnh đúng thứ tự, phụ đề ES + nhãn đủ; sửa S003 (thuyền đặt trên mặt nước).
**Hạn chế:** không nhép miệng (ảnh cutout nguyên khối); nhân vật ở cảnh keyframe đứng yên (chỉ chuyển động máy); bò/thợ ở S011 trượt chứ không có chu kỳ bước; SFX vẫn là bộ tổng hợp cũ.
**Chi phí:** 0 credit.
**Final status:** APPROVED FOR REVIEW (engine v3).

---
# Rev E — Nhép miệng + cảnh động (2026-12-02)
**File:** `EP001_v4_lipsync_Los_barcos_que_cruzaron_una_montana_1080p.mp4` — 1920x1080, 25fps, H.264 + AAC, 64,00 s, 48 MB. Dự án: `engine_v3/project_v4.json`.
**Nhép miệng:** engine mới `engine/face.py` — xoá miệng gốc bằng inpaint OpenCV (Telea), vẽ 9 hình miệng (X, A–H) + chớp mắt; cue lấy từ giọng sạch `audio/vo_paced.wav` bằng phân tích phổ (`spectral_cues`). Nhân vật nói: Mehmed S007/S008/S009, Constantino S013, S016 chia đôi (Mehmed 0–2,0 s, Constantino 2,0–4,68 s).
**Cảnh động:** `engine/fx.py` — nước gợn (S001–S003, S009, S011, S013–S015), cây/cỏ lay (S009–S011), đèn dầu lập loè (S004, S007, S008), khói bốc (S005, S015), chim bay, bụi sáng trong lều.
**Kiểm tra:** −14,0 LUFS, true peak −1,9 dBTP; blackdetect 0; lưới 16 khung `engine_v3/qc_v4_full_grid.jpg`; soi mặt 1080p S007/S008/S013; sửa toạ độ miệng S008 và vùng vá S013; 5/5 test engine.
**Hạn chế:** nhép miệng theo phổ âm, chưa phải nhận dạng âm vị (Rhubarb chưa cài); vùng vá miệng hơi mờ so với nét râu khi xem cận; cảnh S003 (lính hét) và S002/S004 không nhép; nhân vật nói lời người kể (phong cách hài cắt giấy); thân nhân vật trong keyframe vẫn đứng yên.
**Chi phí:** 0 credit. **Final status:** APPROVED FOR REVIEW (v4 lip-sync).

---
# Rev F — Nhép miệng bằng Rhubarb (2026-12-02)
**File:** `EP001_v5_rhubarb_Los_barcos_que_cruzaron_una_montana_1080p.mp4` — 1920x1080, 25fps, 64,00 s, 48 MB; cue: `EP001_v5_rhubarb_...mouth.json` (454 cue, đủ 9 hình X/A–H).
**Công cụ:** Rhubarb Lip Sync v1.14.0 (bản Windows chính thức từ GitHub DanielSWolf/rhubarb-lip-sync, zip SHA-256 62fa416a…1fe3, exe không ký số như các bản chính thức) cài ở `unfolded-history-studio-v2/tools/rhubarb/`; engine tự tìm. Bộ nhận dạng `phonetic` (không phụ thuộc ngôn ngữ) cho giọng ES. `project_v4.json` đặt `"lip": "rhubarb"`.
**Kiểm tra:** −14,0 LUFS, true peak −1,9 dBTP; blackdetect 0; dải khung S009/S013 cho thấy miệng đổi hình theo âm (`engine_v3/qc_v5_mouths.png`).
**Hạn chế:** vẫn còn vệt mờ nhẹ cạnh miệng S013 (vùng vá trên râu); Rhubarb phonetic ít chọn hình D (mở to) với tiếng Tây Ban Nha.

---
# Rev G — Sửa vết mờ miệng + cảnh làm việc/di chuyển (2026-12-02)
**File:** `EP001_v6_Los_barcos_que_cruzaron_una_montana_1080p.mp4` — 1920x1080, 25fps, 64,00 s, 49 MB. Dự án: `engine_v3/project_v6.json` (17 cảnh).
**Miệng:** engine thêm chế độ vá `texture` (mặc định): inpaint + cấy chi tiết nét râu/da lấy từ vùng lân cận (chỉ chi tiết, không đổi màu); `patch_offset` để kéo vùng vá vào trong mặt khi miệng sát đường viền. S013 hết vệt mờ lấn ra nền nước; S007 dùng `fill: inpaint` (vân cổ áo lẫn vào khi cấy).
**Cảnh mới/động:** S010b (đường gỗ bật ra dọc sườn đồi + 2 thợ kéo dây đi lên); S011 dựng lại (bò, 3 thợ đi bằng 6 khung bước chân, thuyền cùng lên dốc theo con đường, nhỏ dần); S012 (3 thuyền chạy theo tuyến vòng qua Pera trên bản đồ); S014 (lính đi tuần dọc tường). Engine: flip-book `frames`, tách nền giấy `key`, đi theo `path`, `scale_end`.
**Kiểm tra:** −14,0 LUFS, true peak −1,9 dBTP; blackdetect 0; lưới 18 khung `engine_v3/qc_v6_full_grid.jpg`; soi 1080p mặt S007/S013 và đoàn thợ S011; 5/5 test engine.
**Hạn chế:** S007 còn hơi mềm cạnh trái miệng; lính đi tuần S014 chỉ nhún lắc (không có khung bước chân); bò chưa có chu kỳ bước; thuyền S011 trượt chứ không lăn trên con lăn.

---
# Rev H — Kết hợp rối A (tách từ ảnh AI) + B (vẽ bằng code) (2026-12-02)
**File:** `EP001_v7_Los_barcos_que_cruzaron_una_montana_1080p.mp4` — 1920x1080, 25fps, 64,00 s, 51 MB. Dự án `engine_v3/project_v7.json`; rig ở `engine_v3/rigs/`.
**A:** S008 Mehmed giơ ngón tay (bàn tay lắc, rig `mehmed_idea.json`), S009 Mehmed chỉ tay (cánh tay nhấn nhịp, `mehmed_point.json`) — cả hai giữ nhép miệng Rhubarb trên rối; S014 lính đi tuần bằng chân có khớp gối (`defender_ai_side.json`).
**B:** S005 năm lính Ottoman vẽ bằng code diễu hành giữa trại (rối 11 bộ phận, bảng màu riêng).
**Engine:** `engine/puppet.py` (bộ phận, điểm xoay, cây cha-con, đi bộ/nói/đứng thở, mặt nhép miệng trên rối, dải mép chống khe hở, nới vùng cắt lấy trọn nét viền); clip so sánh `EP001_TEST_rig_A-ai_B-vector.mp4`.
**Kiểm tra:** −14,0 LUFS, true peak −1,9 dBTP; blackdetect 0; lưới `engine_v3/qc_v7_grid.jpg`; soi 1080p S005/S008/S009; 5/5 test engine.
**Hạn chế:** lính Ottoman B mũ tròn + áo đỏ trông hơi giống "lính đồ chơi", chưa có khăn/mũ börk đặc trưng Ottoman — cần chỉnh thiết kế nếu dùng cận; lính B ở xa nên chênh phong cách khó thấy; tay cầm giáo của lính A đứng yên.

---
# Rev I — Mọi cảnh có nhân vật đều chuyển động (2026-12-02)
**File:** `EP001_v8_Los_barcos_que_cruzaron_una_montana_1080p.mp4` — 1920x1080, 25fps, 64,00 s. Dự án `engine_v3/project_v8.json`.
**Thêm:** hiệu ứng "sống" cho nhân vật vẽ liền trong tranh: S002 lính thở + quay đầu; S004 bóng Mehmed thở; S007 Mehmed thở + gật đầu khi nói; S010 bảy thợ nhún theo nhịp làm việc, thợ quét mỡ đưa tay; S013 Constantino thở + gật; S016 cả hai thở + gật. S003 lính run; S011 bò bước chân + gật đầu; S005 lính Janissary (mũ börk, áo xanh/đỏ xen kẽ).
**Engine:** warp `breathe/nod/bob/legs/shake` (cv2.remap, mép mờ dần, chạy sau bước vẽ mặt); `warps` trên từng lớp; vector `headgear` (helmet/börk/turban); `--scenes` render riêng cảnh; bộ đệm cue Rhubarb; `engine/qc.py` QC tự động; hướng dẫn `docs/HUONG_DAN_CHUYEN_DONG.md`.
**Kiểm tra:** `engine.qc`: không lỗi (−14,0 LUFS, −1,9 dBTP, không đen/câm/đứng hình); ảnh `engine_v3/qc_v8_auto/contact_0*.jpg`; ảnh chênh lệch khung S010 xác nhận chuyển động chỉ ở người; soi 1080p S002/S005/S011/S013; 5/5 test engine.
**Hạn chế:** chuyển động warp là nhỏ (thở/gật/nhún), không đổi tư thế; S001, S006, S012, S015 chỉ có cảnh/máy chuyển động (không có nhân vật).

---
# Rev J — Bản đồ minh hoạ, khói bốc, nhép miệng không vá (2026-12-02)
**File:** `EP001_v9_Los_barcos_que_cruzaron_una_montana_1080p.mp4` — 1920x1080, 25fps, 64,00 s. Dự án `engine_v3/project_v9.json`.
**Miệng:** chế độ `jaw` — giữ miệng gốc, kéo môi dưới/cằm theo cue Rhubarb; hết vệt mờ, hết lệch (S007, S008, S009, S013, S016).
**Khói:** S005 mười cột khói từ trại bốc cao qua tường thành; S015 khói thành phố đậm hơn.
**Bản đồ:** `render/maps_v2/` vẽ lại kiểu bản đồ cổ (giấy da, sóng ven bờ, đồi cây, tường thành có tháp, tháp Gálata, Santa Sofía, hoa hồng gió, khung, khung tiêu đề, chữ Bookman). S006: zoom vào cửa vịnh, xích hiện từ trên xuống, đội thuyền ở Bósforo. S012: đường "Ruta aproximada" tự vẽ qua đồi Pera có mũi tên, thuyền chạy theo, đội thuyền hiện trong Cuerno de Oro + "unas 70 naves". Vẫn ghi "Esquema, no a escala".
**Kiểm tra:** `engine.qc`: không lỗi (−14,0 LUFS, −1,9 dBTP); `engine_v3/qc_v9_auto/`; soi miệng 1080p `engine_v3/mouths_v9.png`; 5/5 test.
**Hạn chế:** bản đồ vẫn là sơ đồ (chưa theo GIS); ở S006 phụ đề che một phần chữ "Mar de Mármara" khi zoom.

---
# Rev K — Thử quy trình tự động từ kịch bản + voice (2026-12-02)
Công cụ mới: `engine/align.py` (kịch bản + giọng → mốc thời gian + SRT), `engine/mix.py` (giọng + nhạc ducking + SFX → −14 LUFS), `engine/scaffold.py` (plan.csv → project.json, preset máy quay/hiệu ứng), `render --jobs` (render song song, nạp cảnh theo nhu cầu).
Thử trên EP001 (`engine_v3/e2e/`): căn 16/16 dòng sai số ≤0,114 s so với mốc vidIQ; thử 10 phút (160 dòng) trong 4,6 s, sai số ≤0,114 s; trộn −14,0 LUFS; render 6 phần song song 148 s (tuần tự ~280 s), đủ 1600 khung; QC tự động bắt đúng cảnh S016 đứng yên (cảnh thử chưa gắn mặt). 9/9 test.

---
# Rev L — Vẽ bằng code (2026-12-02)
`engine/paint.py`: vẽ nền từ công thức JSON (trời/mây âm u, đồi, thành phố, biển + phản chiếu, tường có phối cảnh, tháp, lều, cây bách, bụi, đá); `paint:` dùng trực tiếp trong project. Rối vector thêm `outfit: robe`, `beard`, `prop: none`. Thử: `EP001_TEST_S014_AI_vs_CODE.mp4` (S014 vẽ hoàn toàn bằng code, 3 lính tuần đi trên tường, nước phản chiếu, chim). 11/11 test. Bảng phân loại code/AI: `docs/HUONG_DAN_CHUYEN_DONG.md` §10.
