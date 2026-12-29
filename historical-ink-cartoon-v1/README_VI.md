# Historical Ink Cartoon V1 — hướng dẫn sử dụng

Bộ skill dành cho kênh lịch sử hoạt hình tiếng Tây Ban Nha. Dựa trên nghiên cứu video SideQuest (https://youtu.be/OzY00opZizE) nhưng xây dựng thiết kế mới, không phải project gốc.

1. Đưa toàn bộ thư mục vào AI Agent; chỉ dẫn agent đọc SKILL.md trước rồi đọc references theo thứ tự. Nếu phần mềm chỉ nhận một file, sử dụng MASTER_ALL_IN_ONE.md.
2. Cung cấp chủ đề và nguồn, kịch bản tiếng Tây Ban Nha, voice và SRT nếu đã có. Yêu cầu DESIGN trước khi STORYBOARD; duyệt DNA và character bible.
3. Dùng template JSON làm cấu trúc xuất; ví dụ chỉ là dữ liệu mẫu, thời gian ước lượng, asset chưa sinh.
4. Chạy thử pilot 30–60 giây với nhân vật, đồ vật, bản đồ và thoại. Kiểm tra trước khi tạo asset hàng loạt.
5. Yêu cầu ASSET, ANIMATION và QC theo từng giai đoạn. Không bắt AI tạo ảnh khi chỉ cần scene map.

Prompt kích hoạt gợi ý: “Load SKILL.md and all references. Use Historical Ink Cartoon V1 for an original Spanish animated history documentary. First produce the research ledger, cast and world bible. After approval, create the exact SRT-aligned scene map, asset manifest, scene prompts, scene text and animation timeline. Do not render or claim assets exist until requested and verified.”

Lưu ý: đây là tài liệu và preset, không chứa PNG nhân vật, audio, project gốc hay engine render Python thực thi. Font, keyframe, màu và nhân vật là đề xuất; không xác nhận chúng là tài sản của video gốc.
