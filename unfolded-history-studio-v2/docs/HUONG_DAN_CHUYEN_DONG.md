# Hướng dẫn chuyển động: engine Studio V2 (bản mở rộng 2026-12)

Tài liệu tra cứu để dựng một tập mới, kể cả tập 15 phút, bằng `project.json`. Mẫu đầy đủ:
`D:\claude\episodes\EP001_pilot_constantinopla_1min\engine_v3\project_v8.json` (17 cảnh, đủ mọi kiểu chuyển động).

## 1. Quy trình cho một tập 15 phút

1. Có giọng đọc sạch (`vo.wav`), bản trộn nhạc và tiếng động (`mix.wav`, −14 LUFS) và phụ đề `subtitles.srt`.
2. Lập scene map theo thời gian thật của giọng đọc: cảnh đầu bắt đầu ở 0, cảnh cuối kết thúc đúng bằng độ dài audio.
3. Viết `project.json`. Mỗi cảnh có nền, chuyển máy, và ít nhất một thứ chuyển động: lớp, mặt, hiệu ứng hoặc rối.
4. Render riêng từng cảnh để chỉnh nhanh (khoảng 3–5 giây mỗi cảnh ở 540p):
   ```powershell
   .\.venv\Scripts\python.exe -m engine.render ep\project.json -o ep\test.mp4 --scenes S010,S011 --width 960 --height 540
   ```
5. Render bản đầy đủ ở 1080p. Thời gian render khoảng 4,4 lần thời lượng video, tức tập 15 phút mất khoảng 65 phút:
   ```powershell
   .\.venv\Scripts\python.exe -m engine.render ep\project.json -o ep\final.mp4
   ```
6. Kiểm tra tự động bằng lệnh dưới đây. Lệnh đo độ to và true peak, tìm khung đen, đoạn câm và hình đứng yên quá 2 giây, rồi xuất ảnh đầu/giữa/cuối của mọi cảnh.
   ```powershell
   .\.venv\Scripts\python.exe -m engine.qc ep\project.json ep\final.mp4 -o ep\qc
   ```
7. Soi cận các khuôn mặt nhép miệng ở 1080p trước khi đăng.

Kết quả phân tích nhép miệng của Rhubarb được lưu ở `.cues_rhubarb_<tên giọng>.json` cạnh file dự án, nên những lần render sau không phải phân tích lại. Muốn phân tích lại thì xoá file đó, hoặc thay file giọng.

## 2. Trường của dự án và của cảnh

| Trường | Ý nghĩa |
|---|---|
| `audio` | Bản trộn cuối, được đưa vào video |
| `lip_audio` | Giọng sạch, dùng để phân tích nhép miệng |
| `lip` | Kiểu nhép miệng: `rhubarb` (chính xác nhất), `spectral` hoặc `rms` |
| `subtitles` | Phụ đề SRT |
| `start`, `end`, `background` | Thời gian và ảnh nền của cảnh |
| `zoom_start`, `zoom` | Mức zoom đầu và cuối cảnh |
| `focus_x`, `focus_x_end`, `focus_y` | Điểm zoom, và lia máy từ điểm đầu tới điểm cuối |
| `label` | Nhãn tiếng Tây Ban Nha ở góc trên |
| `faces` | Khuôn mặt vẽ liền trong nền được nhép miệng (xem mục 4) |
| `fx` | Hiệu ứng cảnh và hiệu ứng "sống" (xem mục 5) |
| `layers` | Nhân vật, đạo cụ, rối (xem mục 3) |

## 3. Lớp (`layers`)

Mọi toạ độ là tỉ lệ 0–1 của khung hình. `ground` là vị trí bàn chân.

- **Ảnh tĩnh:** `image`, `crop`, `x`, `ground`, `height`, `flip`.
- **Xuất hiện:** `appear`, `disappear`, `fade`, `pop` (bật ra kiểu nảy).
- **Nhún, lắc:** `bob`, `bob_speed`, `wobble`, `squash`.
- **Di chuyển:** `move_x`, `move_y`, hoặc `path` là một đường gấp khúc `[[x, ground], …]`. Thêm `scale_end` để nhân vật nhỏ dần khi đi xa, và `move_ease: "linear"` để đi đều.
- **Hoạt cảnh nhiều khung:** `frames` (danh sách vùng cắt), `fps`, `phase`. Thêm `key: "auto"` để tự tách nền giấy hoặc nền phẳng.
- **Lớp phủ toàn khung:** `full: true`, kèm `appear` và `fade`. Dùng để hiện dần lớp bản đồ.
- **Mặt nhép miệng trên lớp:** `faces`, toạ độ là tỉ lệ của ảnh gốc.
- **Biến dạng riêng của lớp:** `warps`, ví dụ chân bò bước hay lính run (xem mục 5).
- **Rối:**
  - `puppet: "rigs/ten.json"` dùng rối tách từ ảnh AI.
  - `puppet: {"vector": "defender", "palette": {…}}` dùng rối vẽ bằng code.
  - Thêm `anim` để chỉnh nhịp riêng cho lớp, ví dụ `{"steps": 2.6}`.

## 4. Nhép miệng trên ảnh có sẵn (`faces`)

```json
{"mouth": [x, y, rộng], "eyes": [[x, y, w, h], …], "mood": -1..1, "speak": true | [[a, b]],
 "fill": "texture|inpaint|flat", "patch": [1.2, 0.7], "patch_offset": [dx, dy], "seed": 1}
```

- **Đo toạ độ:** dùng ảnh lưới (`grid.py`). Miệng lấy theo tâm và bề rộng của miệng gốc.
- **Miệng sát đường viền mặt** (mặt nghiêng): giảm `patch` và đặt `patch_offset` âm để kéo vùng vá vào trong mặt.
- **`fill`:**
  - `texture` (mặc định): vá lại rồi cấy nét râu và da.
  - `inpaint`: chỉ vá lại. Dùng khi `texture` lấy nhầm hoa văn áo hoặc cảnh nền.
- **`speak`:** khoảng thời gian tính theo giây trong cảnh. Ví dụ hai người nói nối tiếp: `[[0, 2.0]]` và `[[2.0, 4.68]]`.

## 5. Hiệu ứng (`fx`)

**Cảnh:**
- `water`: nước gợn. Dùng `mask: "blue"` để chỉ tác động lên vùng nước.
- `sway`: cây cỏ lay. Dùng `mask: "green"`.
- `glow`: đèn hoặc lửa lập loè.
- `smoke`: khói, theo các điểm `points`.
- `birds`: chim bay.
- `motes`: bụi sáng.
- Thêm `front: true` để vẽ hiệu ứng trước nhân vật.

**"Sống", cho nhân vật vẽ liền trong tranh** (mép vùng mờ dần nên không có đường nối, chạy sau bước vẽ mặt nên miệng đi theo đầu):
- `breathe` (`box`, `amp` ≈ .003–.004, `speed` ≈ .3): ngực và vai phập phồng, đáy vùng đứng yên.
- `nod` (`box`, `x`, `y` là cổ, `angle` 1–3°): đầu gật hoặc nghiêng.
- `bob` (`box`, `amp`, `speed`, `phase`): nhún theo nhịp làm việc. Lệch `phase` giữa nhiều người để họ không nhún cùng lúc.
- `legs` (`box` chỉ phần chân, `spacing` là khoảng cách giữa các chân): chân bước xen kẽ, dùng cho thú vật.
- `shake`: run sợ.

## 6. Rối (`engine/puppet.py`)

**Kiểu A, tách từ ảnh AI.** Giữ đúng nét và màu, dùng cho nhân vật chính hoặc ở gần camera.
```json
{"source": "ảnh.png", "key": "auto", "crop": […],
 "parts": [{"name": "arm", "role": "arm_f", "parent": "body", "z": 2, "pivot": [x, y], "poly": [[x, y], …]},
           {"name": "thigh_b", "copy_of": "thigh_f", "role": "thigh_b", "shade": 0.8},
           {"name": "body", "role": "body", "rest": true, "exclude": [[x0, y0, x1, y1]]}],
 "faces": [{"part": "body", "mouth": […], "speak": true}],
 "anim": {"type": "walk|talk|idle", …}}
```
- **Các vai trò (role):** `body`, `head`, `thigh_f/b`, `shin_f/b`, `arm_f/b`, `forearm_f/b`, `prop`.
- Bộ phận tự được nới rộng để lấy trọn nét viền, và thân giữ lại một dải mép ở chỗ nối, nên khi xoay không lộ khe.
- **Mẹo hai chân chồng nhau:** chỉ cắt chân trước, rồi nhân đôi làm chân sau tối màu hơn (`copy_of` kèm `shade`).
- **Mẫu có sẵn:** `rigs/defender_ai_side.json` (đi bộ), `rigs/mehmed_point.json` (chỉ tay khi nói), `rigs/mehmed_idea.json` (lắc tay khi nói).

**Kiểu B, vẽ bằng code.** Cử động mọi khớp, dùng cho nhân vật phụ, đám đông hoặc ở xa.
- `{"vector": "defender", "palette": {...}}` tạo lính tuần, gồm 11 bộ phận, có giáo.
- `palette` đổi màu `tunic`, `quilt`, `trousers`, `boot`, `belt`, `skin`…
- `headgear`: `helmet` (mũ sắt), `bork` (mũ Janissary) hoặc `turban` (khăn xếp).

## 7. Danh sách kiểm tra trước khi đăng

- `engine.qc` báo "Lỗi cần sửa: không có".
- Soi cận từng khuôn mặt nhép miệng: không còn răng hay môi gốc, vùng vá không lấn ra nền.
- Nhân vật đi bộ không trượt chân. Nếu trượt, tăng hoặc giảm `steps` theo quãng đường đi.
- Bản đồ có ghi "Esquema, no a escala" và "Ruta aproximada" nếu tuyến đường là ước lượng.
- Không đặt hiệu ứng hài vào các cảnh bạo lực hoặc mất mát.

## 8. Cập nhật v9

- **Nhép miệng kiểu "hàm cử động"** (`"lipsync": "jaw"`, mặc định): giữ nguyên miệng gốc của tranh, chỉ kéo môi dưới và cằm theo từng âm, nên không vá, không mờ, không lệch.
  - `open`: độ há, mặc định .32.
  - `chin`: độ dài vùng cằm bị kéo theo, mặc định 1.3.
  - `inner: true`: tô lòng miệng tối khi há. Dùng cho miệng đang ngậm hoặc nghiến răng; đừng dùng cho miệng cười hở răng.
  - `tilt`: độ nghiêng của đường môi.
  - `"lipsync": "draw"` quay lại kiểu cũ (xoá miệng gốc rồi vẽ miệng mới).
- **Khói** (`smoke`): cột khói bốc lên và đã thành hình ngay từ khung đầu. Mỗi điểm là `[x, y, cỡ]`. Các trường `rate`, `life`, `size`, `rise`, `drift`, `alpha`, `color` (gốc khói), `color_top` (đỉnh khói).
- **Đường hành trình** (lớp `line`): `[[x, y], …]` kèm `color`, `outline`, `width`, `dash: [nét, khoảng]`, `draw` (số giây để vẽ xong) và `arrow`.
- **Hiện dần lớp phủ toàn khung:** `"wipe": "down|up|left|right"` kèm `wipe_time`.
- **Bản đồ minh hoạ:** `render/maps_v2/make_maps.py` (ví dụ ở EP001) tạo nền bản đồ cùng các lớp xích, đội thuyền và chú thích. Tập mới thì sao chép file này và đổi toạ độ bờ biển, nhãn.

## 9. Từ kịch bản + voice tới video (quy trình chuẩn cho tập mới)

Bạn gửi: `script.txt` (mỗi câu thoại một dòng, đúng thứ tự đọc) và `voice.wav` (giọng sạch, chưa trộn nhạc). Có nhạc nền thì gửi kèm.
Chạy các lệnh dưới đây trong thư mục kit `D:\claude\unfolded-history-studio-v2`, `EP` là thư mục của tập.

1. **Căn mốc thời gian:** tạo `timings.json`, `subtitles.srt` (tối đa 2 hàng × 42 ký tự) và `align_report.md` (liệt kê các dòng cần nghe lại).
   ```powershell
   .\.venv\Scripts\python.exe -m engine.align EP\script.txt EP\voice.wav -o EP\build
   ```
2. **Trộn âm:** giọng, nhạc tự nhỏ đi khi có lời, tiếng động. Chuẩn hoá về −14 LUFS, true peak −2 dBTP.
   ```powershell
   .\.venv\Scripts\python.exe -m engine.mix EP\voice.wav -o EP\build\mix.wav --music EP\music\intro.mp3@0 --music EP\music\march.mp3@95 --sfx EP\build\sfx.json
   ```
3. **Kế hoạch cảnh:** viết `plan.csv`, mỗi cảnh một hàng (xem `engine/scaffold.py` để biết các cột). Muốn một câu dài chia nhiều cảnh thì lặp lại số dòng đó ở nhiều hàng. Rồi tạo khung dự án:
   ```powershell
   .\.venv\Scripts\python.exe -m engine.scaffold EP\build\timings.json EP\plan.csv -o EP\build\project.json --audio mix.wav --voice ..\voice.wav --srt subtitles.srt
   ```
   Sau đó thêm vào `project.json` các phần riêng của tập: mặt nhép miệng, rối, lớp nhân vật, bản đồ (mục 3–8).
4. **Xem thử vài cảnh:**
   ```powershell
   .\.venv\Scripts\python.exe -m engine.render EP\build\project.json -o EP\build\t.mp4 --scenes S010,S011 --width 960 --height 540
   ```
5. **Render bản cuối song song** (máy có 12 nhân, dùng 6–8 phần):
   ```powershell
   .\.venv\Scripts\python.exe -m engine.render EP\build\project.json -o EP\final.mp4 --jobs 8
   ```
6. **Kiểm tra tự động:** đọc `qc_auto.md`, xem ảnh từng cảnh, sửa những cảnh bị báo rồi render lại cảnh đó.
   ```powershell
   .\.venv\Scripts\python.exe -m engine.qc EP\build\project.json EP\final.mp4 -o EP\qc
   ```

Số liệu đo trên máy này:
- Bộ căn xử lý 10 phút giọng trong khoảng 5 giây, sai số dưới 0,12 s mỗi dòng.
- Render song song 6 phần nhanh gấp khoảng 2 lần, tính cả lần đầu Rhubarb phân tích giọng.
- Tập 15 phút ước tính 35–45 phút render ở 1080p.

**Phần engine không tự tạo được:** ảnh nền, ảnh nhân vật (tách nền) và nhạc có bản quyền. Các thứ này cần từ công cụ tạo ảnh (vidIQ, Higgsfield…) hoặc thư viện có giấy phép. Một tập 15 phút cần khoảng 40–70 ảnh nền và 6–15 nhân vật, vì mỗi ảnh nền dùng lại được cho 2–4 cảnh với máy quay khác nhau.

## 10. Vẽ bằng code hay tạo bằng AI: bảng phân loại để tiết kiệm credit

Nguyên tắc: thứ gì vẽ được bằng code thì vẽ bằng code (miễn phí, cử động đầy đủ, đồng bộ). AI chỉ dùng cho những thứ cần chi tiết hoặc cảm xúc mà code chưa làm được.

| Loại hình | Làm bằng | Công cụ |
|---|---|---|
| Bản đồ, sơ đồ, tuyến đường, dòng thời gian | **CODE** | `make_maps.py`, lớp `line`, `wipe` |
| Nền ngoài trời đơn giản: trời, biển, cảng, đồi, núi, đồng, đường đất | **CODE** | `engine.paint` |
| Tường thành, tháp, cổng, trại lều, thành phố nhìn xa | **CODE** | `engine.paint` (`wall`, `tower`, `tents`, `city`, `dome`) |
| Lính, thợ, dân, đám đông, nhân vật phụ | **CODE** | rối vector (`outfit`, `headgear`, `beard`, `prop`, bảng màu) |
| Đạo cụ, hiệu ứng: khói, lửa, đèn, chim, bụi, nước, xích | **CODE** | `fx`, `make_maps.py` |
| Thẻ ngày, nhãn, chữ tiêu đề | **CODE** | `label` của cảnh, phụ đề |
| Nhân vật chính (chân dung, biểu cảm mạnh, cận mặt) | **AI**, 1 lần cho mỗi tư thế, sau đó tách rối kiểu A | vidIQ hoặc Higgsfield, rồi `rigs/*.json` |
| Cảnh mở đầu hoành tráng, cảnh cao trào, thumbnail | **AI** | vidIQ hoặc Higgsfield |
| Nội thất chi tiết (cung điện, lều sultan, nhà thờ) | **AI** | vidIQ hoặc Higgsfield |
| Kiến trúc nổi tiếng nhìn cận (Santa Sofía…) | **AI**, hoặc tư liệu public-domain có ghi nguồn | |

Một tập 15 phút làm theo bảng này cần khoảng **10–20 ảnh AI**: 4–8 tư thế nhân vật chính, 3–6 cảnh mở đầu và cao trào, 3–6 nội thất. Phần còn lại (khoảng 70–80% số cảnh) vẽ bằng code. EP001 dùng 29 ảnh AI cho một phút video.

**Cách dùng:** trong `plan.csv`, ô `background` ghi `paint:../paint/ten.json`. Engine tự vẽ cảnh và lưu bộ đệm cạnh file công thức, khi sửa công thức sẽ tự vẽ lại. Mẫu công thức: `EP001/render/paint/S014_seawall.json`.

**Phong cách:** cảnh code là hoạt hình phẳng (viền đậm, mảng màu, đổ bóng nhẹ, vân giấy, viền tối ở góc khung). Đặt cạnh cảnh AI thì vẫn nhận ra khác nhau, nên tốt nhất xếp các cảnh code thành từng cụm liền nhau (ví dụ cả đoạn bản đồ và chiến thuật), đừng xen kẽ AI và code từng cảnh một.

## 11. Bản đồ địa lý thật (`engine/geomap.py`)

Dữ liệu: **Natural Earth** (miền công cộng), lưu trong `data/naturalearth/` (khoảng 290 MB, không đưa lên git).
- Đất liền, đảo, sông, hồ ở tỉ lệ 1:10m.
- Ảnh địa hình bóng đổ SR_HR, khoảng 1,8 km mỗi điểm ảnh.

```powershell
.\.venv\Scripts\python.exe -m engine.geomap maps\iberia_base.json -o maps\iberia_base.png
.\.venv\Scripts\python.exe -m engine.geomap maps\pueblos.json -o maps\pueblos.png
```

Thành phần của bản đồ nền:
- `bbox` (kinh độ và vĩ độ), tự vừa khung 16:9.
- `relief`: độ đậm của địa hình.
- `rivers`: tên sông theo Natural Earth (Ebro, Duero, Tajo, Tejo, Guadiana, Guadalquivir…).
- `river_labels`, `labels` với các kiểu `region`, `sea`, `range`, `people`.
- `places` (thành phố, trại, trận đánh, có tên hiện đại kèm theo), `title`, `note`.

Lớp phủ trong suốt (`"overlay": true`, `"base": "iberia_base.json"`) dùng cùng phép chiếu với bản đồ nền:
- `regions` vẽ vùng theo đa giác kinh/vĩ độ (đã cắt theo đất liền).
- `partition` chia kín lãnh thổ theo các điểm hạt giống, đường biên tự nhiên kiểu atlas, có `within` để giới hạn vùng.

Muốn đổi kinh/vĩ độ sang toạ độ khung hình cho lớp `line` hoặc `path` thì dùng `geomap.project(spec, lon, lat)`.

**Ghi chú về độ chính xác:** bờ biển và sông là của **ngày nay**. Bờ biển cổ đại khác ở một số nơi, ví dụ cửa sông Guadalquivir xưa là vịnh Lacus Ligustinus. Lãnh thổ các dân tộc chỉ mang tính **ước lượng**, nên phải luôn ghi chú điều này trên bản đồ.
