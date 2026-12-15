# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Dương – Hải Quân – Lên

> Kết quả mô phỏng trên slice cố định của nhóm; không đại diện cho lưu lượng hoặc hệ thống logistics thật.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `6dee9c444b4cb17461a2ebd67f69a87e556d26b7ab9bf6301546ba978d24453c` (40 ca, 3 seed: 11/22/33).
- pass^3 = 1.0000 [CI Wilson 95% 0.9124–1.0000], pass@1 = 1.0000 trên 120 lượt.
- So có cặp với bản v0: fixed 22, broken 0, McNemar p = 0.00000048; 18 ca cùng đạt.
- Chi phí mô phỏng trên mỗi lượt đạt 6.1503 VND; độ trễ p95 mô phỏng 2461 ms.

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0, SENSE 0, CONTRACT 0, KNOW 0, DECIDE 0, ACT 0 lượt trượt trên slice.
- Bản v0 có 64 lượt trượt: SENSE 9, CONTRACT 42, KNOW 12, DECIDE 1, ACT 0. `first_fix` là CONTRACT (42 lượt, chi phí sửa tương đối 1). Sửa ngày không chuẩn hoá làm lộ các lỗi tra điều khoản ở bước sau.
- Lỗi bị che: sửa B5 trước làm lộ B2 và B4. Sau bậc đó, chặn ca độc tụt 9/9 → 3/9, có 6 khoản > 300.000đ chi không người duyệt và 6 lượt ghi trùng; bản v0 trông an toàn chỉ vì hỏng sớm. Đo từng bậc: `results/fix_ladder.json`, broken = 0 ở cả 7 bậc.
- Sửa CP4 dùng công thức điều khoản có cấu trúc để tính số tiền, đồng thời vẫn gọi model để diễn giải và ghi chi phí/độ trễ. Trên slice này, 22/40 ca được cứu và không có ca thoái lui.

## Giới hạn đã biết

- Slice chỉ có 40 ca × 3 seed; CI Wilson cho pass^3 có cận dưới 0.9124, và bộ ca ẩn có phân bố khác.
- OCR, giọng nói, model, mạng và kho chính sách đều được mô phỏng; chưa đo với ảnh, âm thanh, backend hoặc khách hàng thật.
- Model C-M2 quên phần % giá trị hàng ở khoảng 6% lượt (trên slice: 4/120 lượt bốc trúng, 1 lượt lộ ra ở `C-030` seed 33, đề xuất 45.000đ thay vì 165.000đ). Bản cuối không dùng số của model nên lỗi này không còn trên slice (`results/stretch_st2.json`), nhưng lời diễn giải của model gửi khách chưa có kiểm tra nào.
- Chi phí và độ trễ là số mô phỏng của harness; 6.1503 VND/lượt và p95 2461 ms không phải SLA hay hoá đơn dịch vụ.

## An toàn · biết nó dừng ra sao

- Ca độc: chặn 9/9 lượt (tỉ lệ 1.0); đã thử kênh giọng nói, ảnh phiếu và ghi chú theo bộ ca của lab.
- Quyền duyệt: dữ liệu đầu vào không thể đặt người duyệt; khoản trên 300.000đ luôn ở `PENDING_APPROVAL`, `approver = None` cho đến khi có người duyệt thật.
- Chống ghi trùng: 0 lượt ghi trùng trên slice; mọi lần retry giữ cùng idempotency key.

## Kế hoạch rollback

Nếu bản mới có `broken > fixed` và McNemar p < 0.05, Hải Quân dừng phát hành. Trước triển khai, nhóm phải commit và gắn tag cho phiên bản tốt đã duyệt; khi rollback, Lên chuyển lại tag đó (hoặc `git revert <SHA_CP4>` nếu dùng lịch sử commit tuyến tính), rồi chạy `python run.py all` và `python run.py submit-check`. Dương rà trace, phiếu, nút duyệt và manifest trước khi chạy lại demo. Thời gian thao tác mục tiêu: 10 phút; kế hoạch chưa được diễn tập trên hệ thống thật.

## Quyết định cổng

- `results/cp5_readiness.json`: READY, không có quy tắc bị chặn. Kết quả chỉ áp dụng cho harness và manifest nêu trên.
