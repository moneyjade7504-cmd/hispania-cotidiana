# G0 — Brief tiếp nhận (Intake)
Kênh: The Unfolded Centuries
Ngày: 2026-12-02
Bộ quy tắc: Unfolded History Master v2.1 (bản sao tại `unfolded-history-master/`)

## Thông số đã khóa
| Mục | Giá trị |
|---|---|
| Ngôn ngữ điều phối | Tiếng Việt |
| Ngôn ngữ khán giả (script, voice, caption, title, mô tả) | Tiếng Tây Ban Nha (es) |
| Phong cách | Hybrid 2D Historical Cartoon Animation (STYLE_DNA v2.1) |
| Khung hình | 16:9, 1920x1080, 25fps (đề xuất) |
| Hook | 4 cảnh trong 10 giây đầu |
| Batch ảnh | 20 asset/batch, dừng chờ duyệt giữa các batch |
| Ưu tiên | Tái sử dụng asset, nhất quán nhân vật, giữ chân người xem, chính xác lịch sử |

## Dữ liệu đầu vào đã nhận
- Bộ Master v2.1: ĐÃ ĐỌC toàn bộ (SKILL, MASTER_RULES, WORKFLOW, 7 file style DNA, 18 skill, 10 prompt, templates, edit, qc, examples).
- Chủ đề / link đối thủ: CHƯA CÓ
- Script / voice / SRT: CHƯA CÓ
- Thư viện asset đã duyệt: CHƯA CÓ (thư viện trống → mọi asset đều phải tạo mới ở tập đầu)

## Mode xác định
RESEARCH (G0 → G1) — vì chưa có chủ đề, script hay audio. Dừng tại G1 chờ chọn chủ đề, trừ khi người dùng yêu cầu FULL.

## Năng lực công cụ (đã kiểm tra trong phiên này)
| Công cụ | Trạng thái | Ghi chú |
|---|---|---|
| Tìm kiếm web | CÓ | dùng cho nghiên cứu lịch sử & nguồn |
| vidIQ (YouTube search, outliers, competitors, stats) | CÓ (connector) | có thể tiêu tốn credit → cần người dùng đồng ý |
| Tạo ảnh / video (Higgsfield connector) | CÓ (connector) | tốn credit → chỉ chạy khi được duyệt từng batch |
| Phần mềm dựng (AE/Premiere/CapCut) | KHÔNG | chỉ giao kế hoạch edit, không render MP4 |
| TTS / voice | Có thể qua connector | chưa kiểm tra giọng tiếng Tây Ban Nha |
| Python 3 (validator) | KHÔNG CÀI trên máy | `tools/validate_scene_map.py` chưa chạy được; cần cài Python hoặc kiểm tra thủ công |

## Trạng thái
G0: HOÀN TẤT (chờ chủ đề). Chưa tạo ảnh, video, project hay audio nào.
