# Nhật ký sử dụng AI

## Lịch sử

### 1

- Thời gian: 07–08/11/2026, 22/11/2026, 29/11/2026
- Người sử dụng: Vũ
- Công cụ/mô hình: Claude Code (Claude Opus 5.5)
- Mục đích: Tra cứu, tổng hợp lý thuyết và tài liệu liên quan: locality và cache, chia block, PCAM, OpenMP, vector hóa, sai số dấu phẩy động, các chỉ số speedup, efficiency, Amdahl, Karp–Flatt.
- Prompt hoặc tóm tắt prompt:
  1. "trước tiên tôi cần soạn 1 file lý thuyết về tất cả kiến thức toán, lập trình cần nắm để làm project này [...] để tôi và nhóm đọc trước"
  2. Yêu cầu làm việc V8: phân tích locality và số cache miss của 6 thứ tự vòng lặp.
- Kết quả:
  - Tài liệu lý thuyết 27 trang (`Ly_thuyet_nen_tang.docx`, tài liệu nội bộ), gồm cả đoạn mã mẫu ikj, chia block, 1D, tile và các phép thử nhỏ trên toolchain.
  - Ghi chú `docs/phan_tich_thu_tu_vong_lap.md`: số miss mỗi lần lặp (0,25 / 1,125 / 2), các ngưỡng n theo cache của máy đo, dự đoán thứ hạng trước khi đo.
  - Danh mục 20 tài liệu cho báo cáo, ví dụ: Bryant và O'Hallaron (CS:APP), Drepper (bộ nhớ), Lam và cộng sự (chia block), Goto và van de Geijn (nhân ma trận), Foster (PCAM), Higham và Goldberg (sai số), Williams và cộng sự (Roofline), Freivalds, Cannon.
- Phần đã sử dụng: Ghi chú phân tích thứ tự vòng lặp; nội dung lý thuyết dùng cho chương 2 báo cáo và slide.
- Chỉnh sửa của nhóm: -
- Kiểm chứng:
  - Dự đoán số miss được đối chiếu với số liệu do Cường đo (`docs/ket_qua_c7.md`, mục 3).
  - AI tổng hợp từ kiến thức có sẵn, không mở và đọc trực tiếp từng tài liệu, nên danh mục tài liệu phải được đối chiếu với nguồn gốc.
- Commit/issue liên quan: `0c114ae `, PR #12

### 2

- Thời gian: 16–18/11/2026
- Người sử dụng: Vũ
- Công cụ/mô hình: Claude Code (Claude Opus 5.5)
- Mục đích: Cài đặt các helper dùng chung trong `common/`: đọc tham số dòng lệnh, lớp ma trận và sinh dữ liệu theo seed, đọc/ghi file dữ liệu, ghi CSV, kiểm tra kết quả nhân ma trận.
- Prompt hoặc tóm tắt prompt:
  "Nêu 1 số hepler function nhóm tôi có thể sẽ cần, và cách cài đặt chúng"
- Kết quả: `cli.hpp`, `matrix.*`, `data_io.*`, `csv_log.*`, `verify.*` (so với bản tham chiếu theo ngưỡng Higham, phép thử Freivalds, checksum), test `tests/test_common.cpp` và lệnh `make test`.
- Phần đã sử dụng: Dựng các helper và debug hoàn thiện.
- Chỉnh sửa của nhóm: Đặt tên, chỉnh sửa hợp với code convention của nhóm.
- Kiểm chứng:
  - Các helper này được dùng trong các chương trình đo của nhóm; 1070/1070 lần chạy thí nghiệm trên máy đo thành công.
- Commit/issue liên quan: `1b38f54`, `7a103cb`, `1fba286`, `bff9f7e`, `5a88b65`; PR #2, #3, #5, #6, #8

### 3

- Thời gian: 18/11/2026, 24/11/2026
- Người sử dụng: Vũ
- Công cụ/mô hình: Claude Code (Claude Opus 5.5)
- Mục đích: Hỗ trợ cài đặt và gỡ lỗi mã core phần: nhân ma trận tuần tự 6 thứ tự vòng lặp (`mm_seq`) và nhân song song 1D theo dải hàng (`mm_par_1d`).
- Prompt hoặc tóm tắt prompt:
  "Tỉm ra lỗi đang khiến code không chạy được trong source code".
- Kết quả: AI viết và chỉ ra các hướng có thể đang lỗi.
  - **Sáu thứ tự vòng lặp lệch nhau vài ulp ở `-O3 -march=native`, nhưng giống từng bit ở `-O0`.** Nguyên nhân: trình biên dịch dùng FMA không đồng đều giữa các vòng lặp. Cách xử lý: so theo ngưỡng sai số, không so bằng tuyệt đối trên dữ liệu thực.
  - **File kết quả không trùng từng byte với đáp án mẫu trên Windows.** Nguyên nhân: Git đổi xuống dòng LF thành CRLF. Cách xử lý: thêm `data/sample/** text eol=lf` vào `.gitattributes`.
- Phần đã sử dụng: Dựa trên hướng đó, fixbug.
- Chỉnh sửa của nhóm: -
- Kiểm chứng:
  - `--verify` đạt với 1, 2, 6, 12, 16 thread, có và không ghim thread; `make test` đạt 9/9 .
  - Rà soát race condition: mỗi thread chỉ ghi các hàng C của mình, A và B chỉ được đọc.
- Commit/issue liên quan: `5a88b65`, `4d8e63c`, `b82db5b`, `b2d6969`; PR #8, #19

### 4

- Thời gian: 16/11/2026 – 06/12/2026
- Người sử dụng: Cường
- Công cụ/mô hình: Claude Code (Claude Opus 5.5)
- Mục đích: Hỗ trợ gợi ý khung mã nguồn, tra cứu nguyên nhân lỗi môi trường, đề xuất cách trực quan hóa số liệu và rà soát sự đồng bộ của giao diện.
- Prompt hoặc tóm tắt prompt: Nhờ AI gợi ý cấu trúc cho các đầu việc C1–C6 dựa trên kế hoạch có sẵn; hỗ trợ tìm nguyên nhân lỗi IntelliSense; góp ý cách bổ sung biểu đồ cho slide; hỗ trợ đối chiếu giao diện với các chương trình backend.
- Kết quả: Tham khảo gợi ý của AI để hoàn thiện lớp pc::PhaseTimer (đo 3 pha init/compute/io bằng steady_clock), cài đặt tích vô hướng tuần tự/OpenMP (plain/simd, chế độ --verify), các bài test, script thí nghiệm/vẽ biểu đồ và rà soát tham số block size mặc định trên giao diện (từ 64 xuống 48).
- Phần đã sử dụng: Tham khảo khung sườn và áp dụng một phần gợi ý vào common/timer.hpp, dot_product/, tests/test_timer.cpp, tests/test_dot.cpp, scripts/run_experiments.sh, scripts/plot_results.py, scripts/figures.py, ui/static/app.js (block size mặc định).
- Chỉnh sửa của nhóm: Cường tự thiết kế luồng xử lý chính, điều chỉnh lại mã nguồn cho phù hợp với kiến trúc chung của dự án và tự cấu hình lại các script thực nghiệm/biểu đồ để đảm bảo tính chính xác.
- Kiểm chứng: Cường trực tiếp biên dịch (không cảnh báo với GCC 15.2 trên máy i7-9850H) và chạy kiểm thử: test_timer đạt 13/13; test_dot (41 kiểm tra) khớp từng bit với số nguyên nhỏ ở 1–12 thread; --verify tích vô hướng đạt ở 1, 2, 4, 6, 12 thread; kiểm tra giao diện qua API đạt 31/31.
- Commit/issue liên quan: PR #1, #7, #10, #13, #17, #18, #22, #23

### 5

- Thời gian: 22/11/2026 – 20/12/2026
- Người sử dụng: Cường
- Công cụ/mô hình: Claude Code (Claude Opus 5.5)
- Mục đích: Hỗ trợ tạo nhanh khung cấu hình thí nghiệm, gợi ý góc nhìn phân tích số liệu, rà soát (review) mã D5 và hỗ trợ biên tập/gợi ý bố cục báo cáo.
- Prompt hoặc tóm tắt prompt: Nhờ AI gợi ý mẫu file cấu hình thí nghiệm; hỗ trợ tóm tắt và đối chiếu lại các nhận xét từ số liệu do Cường tự đo; review bổ sung mã nguồn D5; hỗ trợ tổng hợp nhanh dàn ý tài liệu C7 và gợi ý cách diễn đạt cho bản thảo báo cáo phần Cường.
- Kết quả: Thu được các mẫu cấu hình gợi ý cho thí nghiệm E2, tile_shape và C7 (E1–E7); các nhận xét tham khảo về E2, E3, tile_shape, C7; ý kiến review mã mm_par_2d; bản nháp/gợi ý diễn đạt cho các mục 3.1, 4.2, chương 5, 6.1, 6.5–6.9 và Phụ lục B.
- Phần đã sử dụng: Tham khảo và chỉnh sửa lại vào các file cấu hình trong scripts/experiments/, docs/ket_qua_c7.md, docs/ket_qua_tile_shape.md, phần kết quả E2 trong docs/phan_tich_thu_tu_vong_lap.md, phần kết quả E3, và dùng làm tư liệu tham khảo khi viết báo cáo phần Cường.
- Chỉnh sửa của nhóm: Cường tự chọn lọc các gợi ý phù hợp, điều chỉnh tham số thí nghiệm theo thực tế, trực tiếp phân tích sâu số liệu gốc và biên tập lại toàn bộ nội dung báo cáo theo văn phong học thuật của nhóm.
- Kiểm chứng: Cường tự chạy toàn bộ các phép đo chính thức trên máy i7-9850H: E2 (90 lần), E3 (310), tile_shape (285), C7 (1070/1070 thành công), đảm bảo mỗi cấu hình đều qua --verify trước khi đo. Các bảng số liệu được đối chiếu và tính toán trực tiếp bằng script từ dữ liệu gốc trong results/raw/.
- Commit/issue liên quan: PR #13, #15, #17, #21, #22

### 6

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

### 7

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

### 8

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

## Tuyên bố

Nhóm chịu trách nhiệm về tính đúng đắn, bản quyền, số liệu thực nghiệm và mọi nội dung đã nộp.
