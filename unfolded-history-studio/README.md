# Unfolded History Studio

Bộ công cụ dựng video hoạt hình lịch sử tiếng Tây Ban Nha cho kênh **The Unfolded Centuries**. Đầu vào là kịch bản và giọng đọc, đầu ra là video 1080p có nhép miệng, nhân vật chuyển động, bản đồ động, hiệu ứng cảnh, phụ đề và âm thanh chuẩn −14 LUFS.

Phát triển từ bộ "Unfolded History Studio V2", mở rộng và kiểm thử trên tập thử EP001 (*Los barcos que cruzaron una montaña*, 1453).

## Có gì trong repo

| Thư mục | Nội dung |
|---|---|
| `engine/render.py` | Dựng video từ `project.json`: lớp, rối, mặt, hiệu ứng, máy quay, phụ đề. Có `--scenes` để render từng cảnh, `--jobs` để render song song |
| `engine/align.py` | Căn kịch bản với giọng đọc, tạo mốc thời gian và SRT |
| `engine/mix.py` | Trộn giọng, nhạc nền (tự nhỏ đi khi có lời) và tiếng động, chuẩn hoá −14 LUFS |
| `engine/scaffold.py` | Từ `plan.csv` tạo `project.json`, có sẵn kiểu máy quay và hiệu ứng |
| `engine/paint.py` | Vẽ cảnh nền bằng code từ công thức JSON (trời, biển, đồi, tường thành, tháp, lều, thành phố) |
| `engine/puppet.py` | Rối cắt giấy: kiểu A tách từ ảnh AI, kiểu B vẽ bằng code (lính, quý tộc, Janissary, thợ) |
| `engine/face.py` | Nhép miệng trên ảnh có sẵn (kiểu "hàm cử động" giữ miệng gốc) và chớp mắt |
| `engine/fx.py` | Nước, cây lay, đèn, khói, chim, bụi; các hiệu ứng "sống": thở, gật, nhún, chân bước, run |
| `engine/lipsync.py` | Phân tích hình miệng: Rhubarb, phổ âm, âm lượng |
| `engine/qc.py` | Kiểm tra tự động: độ to, khung đen, đoạn câm, hình đứng yên, ảnh từng cảnh |
| `docs/HUONG_DAN_CHUYEN_DONG.md` | **Hướng dẫn đầy đủ (tiếng Việt)**: các trường trong file dự án, quy trình từ kịch bản tới video, bảng phân loại vẽ bằng code hay tạo bằng AI |
| `SKILL.md`, `STYLE_DNA.md` | Quy trình sản xuất và phong cách hình ảnh |
| `episodes/EP001_constantinopla/` | Tập mẫu: kịch bản, nghiên cứu, scene map, các bản dự án (`project_v9.json`, `project_v10.json`), rig, file tạo bản đồ, công thức vẽ, QC report |
| `tests/` | 11 test (`python -m unittest discover -s tests`) |

**Không có trong repo:** ảnh do AI tạo, video, file âm thanh của tập, và Rhubarb. Lý do: dung lượng lớn, và ảnh AI còn chịu điều khoản của công cụ đã tạo ra chúng. Các file này vẫn nằm trên máy (`D:\claude\episodes\…`). Vì vậy dự án mẫu EP001 chỉ render được trên máy có đủ media.

## Cài đặt (Windows)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Cần cài thêm FFmpeg (có trong PATH). Rhubarb Lip Sync 1.14.0 tải từ https://github.com/DanielSWolf/rhubarb-lip-sync/releases rồi giải nén vào `tools/rhubarb/`; engine tự tìm thấy.

## Quy trình một tập (tóm tắt)

```powershell
.\.venv\Scripts\python.exe -m engine.align EP\script.txt EP\voice.wav -o EP\build
.\.venv\Scripts\python.exe -m engine.mix EP\voice.wav -o EP\build\mix.wav --music EP\music\bed.mp3@0
.\.venv\Scripts\python.exe -m engine.scaffold EP\build\timings.json EP\plan.csv -o EP\build\project.json --audio mix.wav --voice ..\voice.wav --srt subtitles.srt
.\.venv\Scripts\python.exe -m engine.render EP\build\project.json -o EP\final.mp4 --jobs 8
.\.venv\Scripts\python.exe -m engine.qc EP\build\project.json EP\final.mp4 -o EP\qc
```

Chi tiết từng bước ở `docs/HUONG_DAN_CHUYEN_DONG.md`, mục 9 và 10.
