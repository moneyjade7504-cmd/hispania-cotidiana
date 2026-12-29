# Unfolded History Studio V2 — Hướng dẫn sử dụng (VI)
Bộ skill và Python engine độc lập để tạo video hoạt hình lịch sử tiếng Tây Ban Nha. Đây là prototype hoạt động thực tế, không phải phần mềm làm phim hoàn chỉnh hoặc bản sao công cụ NTC. Cảnh demo hư cấu, asset tự thiết kế bằng SVG, giọng TTS eSpeak để test; không phải chất lượng lồng tiếng cuối cùng. Không có nhạc/SFX trong demo. Mặc định 1080p/30fps, demo 720p/24fps. Asset PNG/SVG đã có sẵn, không cần AI tạo ảnh để chạy thử.

## 1. Cài trên Windows
Cài Python 3.10+ (thêm PATH), FFmpeg (ffmpeg.exe trong PATH). Mở PowerShell tại thư mục đã giải nén. Không cần cài Cairo để render asset có sẵn.
```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
ffmpeg -version
.\.venv\Scripts\python.exe -m engine.render examples/project.json -o outputs/demo.mp4 --width 1280 --height 720 --fps 24
```
Linux/macOS: `python3 -m venv .venv`, dùng `.venv/bin/python` thay cho đường dẫn Windows. Chạy từ thư mục gốc.

## 2. Nhép miệng
Lệnh trên dùng RMS theo âm lượng, không nhận diện từ. Cần voice sạch chưa chèn nhạc. Chế độ nâng cấp: tải Rhubarb Lip Sync từ GitHub chính thức, giải nén và thêm PATH (hoặc dùng đường dẫn exe); engine gọi nhận dạng phonetic cho ES. Ví dụ:
```powershell
.\.venv\Scripts\python.exe -m engine.render examples/project.json -o outputs/phonetic.mp4 --lip rhubarb --rhubarb "C:\Tools\Rhubarb\rhubarb.exe"
```
Hoặc sửa JSON cue do engine tạo, nhập cue chính xác từ công cụ khác:
```powershell
.\.venv\Scripts\python.exe -m engine.render examples/project.json -o outputs/custom.mp4 --lip cues --cues examples/manual_cues.json
```
`manual_cues.json` chứa cues RMS của demo để minh họa định dạng; bạn có thể sửa bằng tay, không phải alignment đã hiệu chỉnh thủ công. Xem docs/ANIMATION_LIPSYNC.md. Rhubarb chưa được kiểm thử ở môi trường hiện tại; không cam kết nhép miệng đúng từng âm tiếng Tây Ban Nha.

## 3. Dùng cho video mới
Copy examples/project.json vào project mới, sửa đường dẫn audio, subtitles, rig, background (tương đối với file JSON). Đo thời lượng voice: `ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 voice.wav`. Phân cảnh khớp thời gian voice; start đầu tiên = 0, end cuối = thời lượng audio. Chỉnh speaker, speak_ranges, x, height, ground, emotion, gesture, move_x, flip và zoom. Mỗi scene có thể có nhiều actor, chỉ speaker được nhép miệng. Giữ hình PNG alpha và sửa rig.json cho đúng pivot. Không đặt miệng/mắt sẵn trên ảnh đầu. Chạy preview, chỉnh asset và cue, rồi render ở mặc định 1080p/30fps. Với video dài, render theo chapter, dựng âm thanh và ghép trong NLE; không render cả phim nếu chưa QC.

## 4. Tài liệu
SKILL.md = workflow agent; STYLE_DNA.md = visual bible; docs/MASTER_PROMPTS.md = prompts; docs/ANIMATION_LIPSYNC.md = schema/engine; docs/PRODUCTION_QC.md = kiểm duyệt; docs/scene_map_template.csv = kế hoạch cảnh. engine/render.py và lipsync.py là mã nguồn. examples/build_assets.py là generator gốc tùy chọn (cần thêm cairosvg và Cairo), file PNG/SVG đã có sẵn. Hỗ trợ render video, không tự tạo tất cả asset từ script, không tích hợp AI voice thương mại, không có bộ xương đầy đủ hay map tự động. Phần nâng cấp production-grade cần artist/editor và asset chất lượng cao.

## 5. Test
`python -m unittest discover -s tests -v` từ thư mục gốc. Xem TEST_REPORT.md. Các file demo được render trong môi trường Linux; hướng dẫn Windows chưa thử trực tiếp trên máy của bạn.
