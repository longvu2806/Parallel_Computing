# Nhật ký sử dụng AI

## Lịch sử

1
Thời gian: 16/11/2026 – 06/12/2026
Người sử dụng: Cường
Công cụ/mô hình: Claude Code (Claude Opus 5.5)
Mục đích: Hỗ trợ gợi ý khung mã nguồn, tra cứu nguyên nhân lỗi môi trường, đề xuất cách trực quan hóa số liệu và rà soát sự đồng bộ của giao diện.
Prompt hoặc tóm tắt prompt: Nhờ AI gợi ý cấu trúc cho các đầu việc C1–C6 dựa trên kế hoạch có sẵn; hỗ trợ tìm nguyên nhân lỗi IntelliSense; góp ý cách bổ sung biểu đồ cho slide; hỗ trợ đối chiếu giao diện với các chương trình backend.
Kết quả: Tham khảo gợi ý của AI để hoàn thiện lớp pc::PhaseTimer (đo 3 pha init/compute/io bằng steady_clock), cài đặt tích vô hướng tuần tự/OpenMP (plain/simd, chế độ --verify), các bài test, script thí nghiệm/vẽ biểu đồ và rà soát tham số block size mặc định trên giao diện (từ 64 xuống 48).
Phần đã sử dụng: Tham khảo khung sườn và áp dụng một phần gợi ý vào common/timer.hpp, dot_product/, tests/test_timer.cpp, tests/test_dot.cpp, scripts/run_experiments.sh, scripts/plot_results.py, scripts/figures.py, ui/static/app.js (block size mặc định).
Chỉnh sửa của nhóm: Cường tự thiết kế luồng xử lý chính, điều chỉnh lại mã nguồn cho phù hợp với kiến trúc chung của dự án và tự cấu hình lại các script thực nghiệm/biểu đồ để đảm bảo tính chính xác.
Kiểm chứng: Cường trực tiếp biên dịch (không cảnh báo với GCC 15.2 trên máy i7-9850H) và chạy kiểm thử: test_timer đạt 13/13; test_dot (41 kiểm tra) khớp từng bit với số nguyên nhỏ ở 1–12 thread; --verify tích vô hướng đạt ở 1, 2, 4, 6, 12 thread; kiểm tra giao diện qua API đạt 31/31.
Commit/issue liên quan: PR #1, #7, #10, #13, #17, #18, #22, #23

2
Thời gian: 22/11/2026 – 20/12/2026
Người sử dụng: Cường
Công cụ/mô hình: Claude Code (Claude Opus 5.5)
Mục đích: Hỗ trợ tạo nhanh khung cấu hình thí nghiệm, gợi ý góc nhìn phân tích số liệu, rà soát (review) mã D5 và hỗ trợ biên tập/gợi ý bố cục báo cáo.
Prompt hoặc tóm tắt prompt: Nhờ AI gợi ý mẫu file cấu hình thí nghiệm; hỗ trợ tóm tắt và đối chiếu lại các nhận xét từ số liệu do Cường tự đo; review bổ sung mã nguồn D5; hỗ trợ tổng hợp nhanh dàn ý tài liệu C7 và gợi ý cách diễn đạt cho bản thảo báo cáo phần Cường.
Kết quả: Thu được các mẫu cấu hình gợi ý cho thí nghiệm E2, tile_shape và C7 (E1–E7); các nhận xét tham khảo về E2, E3, tile_shape, C7; ý kiến review mã mm_par_2d; bản nháp/gợi ý diễn đạt cho các mục 3.1, 4.2, chương 5, 6.1, 6.5–6.9 và Phụ lục B.
Phần đã sử dụng: Tham khảo và chỉnh sửa lại vào các file cấu hình trong scripts/experiments/, docs/ket_qua_c7.md, docs/ket_qua_tile_shape.md, phần kết quả E2 trong docs/phan_tich_thu_tu_vong_lap.md, phần kết quả E3, và dùng làm tư liệu tham khảo khi viết báo cáo phần Cường.
Chỉnh sửa của nhóm: Cường tự chọn lọc các gợi ý phù hợp, điều chỉnh tham số thí nghiệm theo thực tế, trực tiếp phân tích sâu số liệu gốc và biên tập lại toàn bộ nội dung báo cáo theo văn phong học thuật của nhóm.
Kiểm chứng: Cường tự chạy toàn bộ các phép đo chính thức trên máy i7-9850H: E2 (90 lần), E3 (310), tile_shape (285), C7 (1070/1070 thành công), đảm bảo mỗi cấu hình đều qua --verify trước khi đo. Các bảng số liệu được đối chiếu và tính toán trực tiếp bằng script từ dữ liệu gốc trong results/raw/.
Commit/issue liên quan: PR #13, #15, #17, #21, #22

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.
