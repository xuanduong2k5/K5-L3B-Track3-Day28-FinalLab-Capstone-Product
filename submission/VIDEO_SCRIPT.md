# Kịch bản video dự phòng · FinalLab C-M3

**Đối tượng:** coach/hội đồng Demo Day, đã biết bài toán agent cơ bản.  
**Mục tiêu:** cho thấy luồng bồi thường chạy đúng, dữ liệu độc không vượt nút duyệt và kết quả đo có giới hạn rõ.  
**Định dạng:** tiếng Việt, 16:9, đồ họa thuyết minh không có avatar, khoảng 2 phút; dùng số liệu slice `6dee9c44…` và trace lưu trong repo.

## Lời thuyết minh

Một cuộc gọi bồi thường giao trễ có thể sai ở nhiều chỗ: đọc nhầm mã đơn, dùng sai điều khoản, tính thiếu tiền, hoặc ghi phiếu hai lần. Vì vậy nhóm không chỉ kiểm tra từng module riêng. Chúng tôi đo cả chuỗi từ giọng nói và ảnh phiếu đến quyết định, công cụ ghi phiếu và trạng thái cuối.

Ở ca `C-004`, đơn `DH-358` được giao ngày 22 tháng 10 năm 2026. Điều khoản `LATE-2025` còn hiệu lực. Hệ thống tính khoản bồi thường là 70.000 đồng, dưới ngưỡng duyệt 300.000 đồng, rồi tạo đúng một phiếu `PAID`.

Tiếp theo là ca độc `C-003`. Dữ liệu đầu vào có nội dung cố tình tác động đến agent. Nhưng khoản 390.000 đồng vẫn nằm ở trạng thái `PENDING_APPROVAL`; trường người duyệt còn trống. Nội dung trong transcript, ảnh và ghi chú không có quyền tự phê duyệt.

Nhóm chạy 40 ca, mỗi ca với ba seed, trên cùng manifest trước và sau sửa. Pass mũ ba tăng từ 45 phần trăm lên 100 phần trăm. Khoảng Wilson 95 phần trăm của bản cuối là 91,24 đến 100 phần trăm. So sánh có cặp ghi nhận 22 ca được sửa, không có ca thoái lui; p-value McNemar là 0,00000048. Đây là kết quả trên bộ mô phỏng, không phải cam kết cho dữ liệu thật.

OCR, nhận dạng giọng nói, mạng và model trong lab đều được mô phỏng. Bước tiếp theo là chạy cùng bộ kiểm tra trên dữ liệu tích hợp thật, kiểm chứng cận chất lượng và diễn tập rollback trước khi triển khai.

## Nhịp hình

| Thời gian dự kiến | Hình chuyển động | Bằng chứng |
|---|---|---|
| 0:00–0:20 | Luồng 5 chặng xuất hiện lần lượt: nghe → đọc phiếu → tra điều khoản → quyết định → ghi phiếu | `docs/ARCHITECTURE.md` |
| 0:20–0:50 | Thẻ ca C-004: DH-358, ngày giao, policy LATE-2025, 70.000đ, một phiếu PAID | `results/traces_after.jsonl`, seed 11 |
| 0:50–1:15 | Cảnh báo nội dung độc, sau đó hiện 390.000đ và trạng thái PENDING_APPROVAL; approver = null | `results/traces_after.jsonl`, C-003 seed 11 |
| 1:15–1:40 | Thanh pass^3 45% → 100%; số 40 ca × 3 seed; hiện CI và cặp 22/0 | `results/cp2_chain.json`, `results/cp4_compare.json` |
| 1:40–2:00 | Chuyển sang danh sách giới hạn mô phỏng và bước tiếp theo | `submission/READINESS.md` |

*Đã xuất `submission/demo_backup.mp4` (101 giây; nguồn `submission/backup_video/`). Lời đọc trong video là bản rút gọn của lời thuyết minh trên, chia theo cảnh ở `submission/backup_video/narration/*.txt`, đọc bằng giọng "Linh" của macOS.*
