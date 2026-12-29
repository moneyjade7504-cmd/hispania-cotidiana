# Engine V5 — chạy local
Python 3 + Pillow + FFmpeg (đặt ffmpeg trong PATH). Mở terminal tại thư mục gốc ZIP đã giải nén:
```
python -m pip install -r engine/requirements.txt
python engine/render.py --scene engine/scene.json --output engine/my_demo.mp4 --preview engine/my_preview.jpg
```
`--fps 30`, `--duration 6`, `--audio voice.wav` (pad/cut audio theo duration demo), `--size 1080` upscale từ raster 720p. Không tự nhận diện tiếng nói/SRT. JSON actors: id từ characters.json, x/y là vị trí chân pixel trong 1280×720, scale, speed pixel/s, direction ±1, phase 0–1, action walk/idle/wave, expression neutral/happy/worried. Đặt actor trên nền đi được, tự tránh overlap và crop. Background phải nằm trong engine/assets; effects type birds/dust/flame/water + x/y. camera_zoom mặc định 0.

Render procedural có 64 cấu hình dùng chung rig tham số; không sử dụng nguyên artwork AI của sheet, chưa hỗ trợ input layer sprite tùy ý. Để đưa asset AI vào production, dùng contract `../templates/RIG_MANIFEST.json` và triển khai compositing, key pose hoặc rig bên ngoài. V3 archive có sprite pilot cũ để tham khảo; không trộn thiết kế cũ. Demo không phải video tái dựng chính xác nguồn.


**V5 override:** Đọc `V5_WORLD_SYSTEM.md` ở thư mục gốc trước khi triển khai; tài liệu này xác định trạng thái code và phần chỉ là catalog, thay thế mọi mô tả số lượng cũ.

V5.1: `python engine/demo_directions.py` xuất video đổi góc pose tĩnh 8 hướng của 4 nhân vật. Import `directional` để dùng sprite selector; chưa tích hợp với rig chuyển động chân tay V5. Xem `../DIRECTION_DNA.md`.


**V6 override:** read V6_WORLD_SYSTEM.md at package root first; use its counts, status and commands in place of older versions. Preserve approved style and identity. Catalog items are not automatically generated assets.
