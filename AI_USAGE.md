### 5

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
### 6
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

### 7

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
