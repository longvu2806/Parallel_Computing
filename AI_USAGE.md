### 1

- Thời gian: 21/11/2026, 03–07/12/2026
- Người sử dụng: Đức
- Công cụ/mô hình: Claude Code (Claude Opus 5.5)
- Mục đích: Phân tích cache để chọn dải block size; tìm hiểu lý thuyết phần phụ trách: chia block, vector hóa, tile 2D, Cannon, lập lịch, ghim thread, PCAM.
- Prompt hoặc tóm tắt prompt:
  1. “Giải thích các thuật toán, lý thuyết cần nắm cho phần được nhóm giao”
  2. Yêu cầu thực hiện D3: phân tích cache, chọn dải block size cho E3
- Kết quả:
  - File `scripts/experiments/e3_block.conf`: các ngưỡng block size theo cache của máy đo (b ≤ 63 với L1, b ≤ 181 với L2), dự đoán trước khi đo.
  - Giải thích lý thuyết kèm ví dụ tính tay
- Phần đã sử dụng: Cấu hình và phân tích E3; nội dung lý thuyết dùng để chuẩn bị cho phần việc được giao.
- Chỉnh sửa của nhóm: 
- Kiểm chứng:
  - Dự đoán block size được đối chiếu với số liệu do Cường đo (`docs/ket_qua_c7.md`, mục 4): nhanh nhất ở b = 48–56, b = 64 đã chậm lại.
- Commit/issue liên quan: `effa9b9`, PR #11
### 2
- Thời gian: 16/11/2026
- Người sử dụng: Đức
- Công cụ/mô hình: Claude Code (Claude Opus 5.5)
- Mục đích: Cài đặt phần ghim thread dùng chung trong `common/`: đọc cấu trúc CPU, xếp thứ tự lõi, ghim thread OpenMP trên Windows.
- Prompt hoặc tóm tắt prompt: Hỏi cách đọc topology CPU, thứ tự ưu tiên lõi và API ghim thread OpenMP trên Windows; đối chiếu edge case cho `affinity.*` và `tests/test_affinity.cpp`.
- Kết quả: Khung/gợi ý cho `affinity.*`, tham chiếu kiểm thử `tests/test_affinity.cpp`.
- Phần đã sử dụng: Gợi ý API/thiết kế và rà soát edge case 
- Chỉnh sửa của nhóm: Rà soát, tích hợp vào `common/` và tự chạy kiểm chứng.
- Kiểm chứng:
  - Không thread nào chạy lệch CPU đã ghim với 1, 2, 8, 12 thread.
  - Được dùng trong thí nghiệm E7 trên máy đo: ở 6 thread, ghim thread nhanh hơn 54–64%.
- Commit/issue liên quan: `dcf2218`, PR #4

### 3

- Thời gian: 18/11/2026, 22–23/11/2026, 26/11/2026
- Người sử dụng: Đức
- Công cụ/mô hình: Claude Code (Claude Opus 5.5)
- Mục đích: Tham khảo thiết kế và bản nháp kiểm thử cho nhân ma trận tuần tự chia block (`mm_block_seq`), song song tile 2D (`mm_par_2d`) và Cannon (`mm_cannon`); nhóm tự tích hợp, đo đạc và chốt tham số.
- Prompt hoặc tóm tắt prompt:
  1. Hỏi hướng triển khai/ràng buộc cho D5, D6 và đề xuất khung mã + test nháp để Cường chạy thử trước khi chốt.
  2. Rà soát trường hợp biên của Cannon và cập nhật cấu hình tile về `b × b` sau khi có kết quả đo của Cường.
- Kết quả: Bản nháp mã nguồn và test cho `mm_block_seq`, `mm_par_2d`, `mm_cannon` (đã loại bỏ đề xuất tile `b × 4b`).
- Phần đã sử dụng: Khung thuật toán/cấu trúc file và một phần test ban đầu sau khi rà soát, chỉnh sửa.
- Chỉnh sửa của nhóm:
  - Bác bỏ tile `b × 4b` (chỉ vượt độ phân tán ở 2/18 cấu hình trên máy đo của Cường), chốt tile `b × b` với `b = 48`.
  - Bổ sung test kiểm tra riêng lịch khối cho Cannon sau khi phát hiện test ban đầu chỉ so kết quả cuối.
- Kiểm chứng:
  - `--verify` đạt; `make test` đạt 9/9; tile chạy với 1–12 thread, Cannon với 1–12 và 16 thread.
  - Rà soát race condition: mỗi tile hoặc khối C chỉ do một thread ghi, A và B chỉ được đọc.
- Commit/issue liên quan: `52256ed`, `fbc20f9`, `191aa38`, `bbb2d19`; PR #9, #14, #16, #20
### 4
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

### 5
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
