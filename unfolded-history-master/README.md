# UNFOLDED HISTORY MASTER — v2.1
Bộ hướng dẫn agent sản xuất video lịch sử hoạt hình 2D, dành cho The Unfolded Centuries. Điều phối tiếng Việt, nội dung khán giả mặc định tiếng Tây Ban Nha (es); đổi sang ngôn ngữ khác nếu người dùng yêu cầu. Phong cách nguyên bản, lấy cảm hứng từ phương pháp kể chuyện lịch sử hoạt hình, không sao chép nhân vật, câu đùa, đồ họa hay project tác giả.

## Cài đặt / sử dụng
- Agent hỗ trợ skill folder: giải nén, giữ nguyên cấu trúc và đưa thư mục `unfolded-history-master` vào nơi agent đọc skill; tệp vào chính là `SKILL.md`. Cơ chế cài đặt tùy nền tảng.
- ChatGPT / Claude / Gemini có hỗ trợ file: tải ZIP nếu nền tảng đọc được; nếu không, giải nén và tải `SKILL.md`, `MASTER_RULES.md`, `WORKFLOW.md`, `style/STYLE_DNA.md` cùng các module cần thiết. Yêu cầu đọc các tệp trước khi làm.
- Google Flow: không giả định Flow đọc hoặc thực thi cả ZIP; chỉ đưa ảnh nguồn và prompt cảnh đã tạo từ `prompts/MOTION_MASTER.md` vào Flow. Bản đồ, text, cờ và biểu đồ nên dựng bằng vector/keyframe.
- After Effects/Premiere/CapCut: bộ này cung cấp cấu trúc project, kế hoạch edit, preset dạng đặc tả; không chứa .aep, .prproj, plugin, footage, nhạc hay project của tác giả. Editor hoặc agent có quyền sử dụng phần mềm mới có thể dựng/render.
- Các file ví dụ là minh họa, không phải dữ liệu lịch sử đã kiểm chứng. Không dùng ví dụ như dữ liệu thật.

## Bắt đầu nhanh
1. Dùng `START_HERE.txt` làm lệnh đầu tiên.
2. Chọn MODE RESEARCH, SCRIPT, PRODUCTION, EDIT hoặc FULL trong SKILL.md.
3. Cung cấp chủ đề hoặc link đối thủ; nếu có script, voice, SRT, cung cấp luôn. Agent không hỏi lại dữ liệu đã có.
4. Agent xuất các deliverable theo WORKFLOW.md; chỉ thực hiện hành động phần mềm khi có công cụ/quyền thực tế.
5. Thử pilot 30–60 giây trước khi sản xuất toàn bộ. Kiểm tra asset và timeline bằng QC.

## Nội dung
`skills/` = module chuyên môn; `style/` = DNA; `prompts/` = prompt tái sử dụng; `templates/` = schema mẫu; `edit/` = đặc tả dựng; `examples/` = pilot giả lập; `qc/` = checklist; `tools/` = script kiểm tra CSV cơ bản chạy Python 3; `research/` = nguồn và giới hạn.

Phiên bản 2.1: tổng hợp các đề xuất v1/v2, bổ sung batch workflow, dữ liệu handoff, QC, kiểm thử timeline và phân biệt asset có thật với asset dự kiến. Không tuyên bố tái tạo chính xác video Thanh Pahm hay đảm bảo lượt xem/retention.
