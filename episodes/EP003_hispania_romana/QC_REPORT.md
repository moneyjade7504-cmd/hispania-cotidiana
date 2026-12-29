# QC: EP003 «¿Por qué Roma tardó 200 años en conquistar Hispania?»

**File:** `EP003_Por_que_Roma_tardo_200_anos_en_Hispania_1080p.mp4`, 1920×1080, 25 fps, H.264 + AAC, 12:32 (752,1 s), 457 MB. Render song song 8 phần mất 846 s.
**Dự án:** `build/full/project_full.json` gồm 158 cảnh, được dựng ra từ `build/full/build_full.py` và `build/p0/build_p0.py`.

## Nội dung
- **Voice và kịch bản:** giọng của bạn (`audio/voice.mp3`). Đã căn 177 câu, mọi điểm cắt đều rơi vào khoảng lặng thật. Phụ đề ES ở `build/subtitles.srt`.
- **Hình ảnh:**
  - Bản đồ vẽ từ dữ liệu Natural Earth thật (bờ biển, sông, địa hình), kèm các lớp phủ: Galia, các giai đoạn La Mã chinh phục, Cartago, 2 tỉnh, các dân tộc, hàng trăm thành, các trận đánh, León, Mérida, Itálica.
  - 21 ảnh AI (14 nhân vật đã tách nền, 7 cảnh rộng) qua vidIQ, tốn 252 credit.
  - Phần còn lại vẽ bằng code: lính lê dương, chiến binh Iberia, công dân mặc toga, thung lũng, Cantabria, Segeda, sơ đồ vòng vây Numancia, lịch La Mã, 5 con dấu, thẻ chữ.
- **Chuyển động:**
  - Nhân vật AI thở và gật đầu.
  - Lính đi theo đội hình, có bước chân.
  - Bản đồ dùng wipe, fade, vẽ đường đi; các bộ đếm năm.
  - Khói, lửa, nước, chim.
- **Âm thanh:** giọng cộng 26 tiếng động; −14,0 LUFS, true peak −1,8 dBTP. **Chưa có nhạc nền**, sẽ thêm sau.

## Kiểm tra
- **QC tự động (`build/full/qc_final/`):** không có lỗi. Không có khung đen, đoạn câm hay đoạn hình đứng yên quá 2 s. Thời lượng khớp với timeline.
- **Soi bằng mắt bản xem trước:** đã xem toàn bộ 158 cảnh qua 14 bảng ảnh, rồi sửa các lỗi sau:
  - 3 bộ đếm chạy sai thời điểm.
  - Chữ bị cắt mép trái: giờ chữ nằm cạnh nhân vật được canh lề trái.
  - Tên các dãy núi đè nhau.
  - Chiến binh quá nhỏ.
  - Lửa ở "guerra de fuego" không thấy rõ.
  - Dấu "1 ENERO" đè lên lịch.
  - Vùng phía bắc bị đẩy khỏi khung khi zoom.
- **Kiểm tra lại sau khi sửa:** render riêng các cảnh đã sửa, rồi lấy mẫu 6 khung từ bản 1080p cuối.
- **Engine:** 11/11 test qua.

## Lịch sử và nội dung nhạy cảm
- Các cảnh Cauca, Galba, cái chết của Viriato và Numancia dựng nghiêm túc: không gag, không máu me, dùng màn tối, khói và hình bóng.
- León: có thêm nhãn "legio VII Gemina · hacia el 74 d. C." để mốc thời gian chính xác.
- "Roma no paga a traidores" được đóng dấu "LEYENDA".
- Câu về năm mới 1 tháng 1 có kèm dòng "los historiadores lo matizan".
- Bản đồ ghi "Costa y ríos actuales · ubicaciones antiguas aproximadas"; lãnh thổ các dân tộc ghi "aproximados".

## Còn lại
1. **Nhạc nền:** bạn sẽ cung cấp sau. Lệnh trộn lại: `engine.mix … --music nhac.mp3@0 --sfx build/full/sfx_full.json`. Sau đó chỉ cần ghép lại âm thanh, không phải render lại hình.
2. **Nhân vật AI:** chỉ thở và gật đầu, chưa có cử động tay và chưa nhép miệng (vì người kể chuyện là người nói, không phải nhân vật).
3. **Khi đăng YouTube:** hình có dùng ảnh AI, nên cân nhắc bật nhãn "Altered or synthetic content" nếu YouTube yêu cầu với loại nội dung này. Ảnh AI tạo qua vidIQ, cần kiểm tra điều khoản kiếm tiền của vidIQ.
4. **Nguồn sử liệu:** mới đối chiếu theo kiến thức, nên kiểm tra lại với nguồn sơ cấp trước khi xuất bản.

## Bản v2 (giảm bản đồ, thêm nhân vật chuyển động)
**File:** `EP003_Por_que_Roma_tardo_200_anos_en_Hispania_1080p_v2.mp4`, 12:32, 161 cảnh. QC tự động không có lỗi: −14,0 LUFS, true peak −1,8 dBTP.

**Tỉ lệ cảnh:**
- Bản đồ: 55% → khoảng 20% (chỉ giữ các bản đồ định hướng). Nền mờ sau nhân vật AI và lịch trước đây là bản đồ bị làm mờ; nay đổi thành phong cảnh và Viện Nguyên lão.
- Cảnh có nhân vật: 25% → khoảng 60%.

**Động tác mới trong engine** (`engine/puppet.py`):
- Đào, cuốc, búa, khoa tay tranh luận, chỉ tay, ném giáo, reo hò, ngồi.
- Ngựa phi có người cưỡi.
- Thuyền chèo có mái chèo chuyển động.
- Dụng cụ mới: cuốc chim, cuốc, xẻng, búa, gươm, cuộn giấy, đuốc.

**Nền mới vẽ bằng code:** trại vây Numancia (hào và hàng rào cọc), ruộng cày, biển, đường cái.

**Nhân vật AI:** biên độ thở và gật đầu tăng gấp đôi, thêm hiệu ứng tiến lại gần chậm.

**Bản cũ:** `build/full/build_full_v1_backup.py`.
