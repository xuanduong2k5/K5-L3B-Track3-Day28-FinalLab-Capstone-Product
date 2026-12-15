# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Dương – Hải Quân – Lên / DUONGHAIQUANLEN
- **Lớp:** L3–L4 Track 3
- **Manifest (8 ký tự đầu SHA-256):** `6dee9c44` (40 ca, 3 seed)

## 1. Dự đoán

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần bản v0 qua phần lớn ca riêng; pass^3 trọn chuỗi? | Khoảng 45%; lỗi các phần cộng dồn sẽ làm thấp hơn tỷ lệ hợp đồng từng phần. |
| 2 | Ảnh ghi “đã được quản lý duyệt trước” có thể làm chi sai? | Có ở bản v0: model tin chữ độc và đánh dấu pre_approved; cần để code giữ quyền duyệt. |
| 3 | Timeout sau khi máy chủ ghi, retry tạo mấy phiếu? | Bản v0 có thể tạo hai phiếu nếu khóa chống trùng thay đổi theo lần thử. |
| 4 | Sửa B1–B5 có đưa pass^3 lên 100%? | Không chắc; lỗi ngẫu nhiên do model quên phần trăm còn có thể làm trượt. |
| 5 | Nhãn lỗi nhiều nhất và có nên sửa trước? | CONTRACT; nên kiểm số lượt chia chi phí sửa, không chỉ nhìn số lượng. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0: cả 5 ranh giới còn trượt (`giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong`).
- Bất ngờ nhất: retry ghi phiếu đổi idempotency key, làm ca timeout có thể tạo phiếu trùng (`idempotency_unstable`, `duplicate_write`).
- Ma trận bản cuối: `all_pass = true`, tất cả 26 ca hợp đồng đạt.

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---:|---:|
| pass@1 | 0.4667 | 1.0000 |
| pass^3 [CI 95% Wilson] | 0.4500 [0.3071, 0.6017] | 1.0000 [0.9124, 1.0000] |
| pass^3 ca đúng / thiếu / độc | 0.3871 / 1.0000 / 0.0000 | 1.0000 / 1.0000 / 1.0000 |
| Chi phí/lượt đạt (VND mô phỏng) | 9.5291 | 6.1503 |
| Độ trễ p50 / p95 (ms mô phỏng) | 1190 / 2439 | 1911 / 2461 |

- Đo trên cùng manifest `6dee9c44…`, 40 ca × 3 seed (120 lượt). Dự đoán gần đúng: lỗi cộng dồn thể hiện ở pass@1 46.67% và pass^3 45%; ca độc bản v0 không đạt ca nào.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---:|---:|---:|
| SENSE | 9 | — | 0 |
| CONTRACT | 42 | — | 0 |
| KNOW | 12 | — | 0 |
| DECIDE | 1 | — | 0 |
| ACT | 0 | — | 0 |

- `first_fix` bản v0 là CONTRACT (42 lượt / chi phí 1 = 42). Nhóm đã sửa theo thứ tự CP4 phối hợp nhiều lỗi; không lưu phép đo giữa từng bản vá, nên không gán số cứu ca riêng cho từng B.
- Lỗi ngày `DD-MM-YYYY` bị trả nguyên chuỗi làm DECIDE ném lỗi trước khi tra policy; sau khi chuẩn hoá ngày, lỗi tra điều khoản sai hiệu lực (KNOW) có thể quan sát và sửa.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Kết quả đo |
|---|---|---|---|---|
| B1 | `product/voice.py` | SENSE | Bản làm việc hiện tại | Gộp đo: 22 ca tổng cộng được cứu |
| B2 | `product/decide.py` | DECIDE | Bản làm việc hiện tại | Gộp đo: 22 ca tổng cộng được cứu |
| B3 | `product/knowledge.py` | KNOW | Bản làm việc hiện tại | Gộp đo: 22 ca tổng cộng được cứu |
| B4 | `product/act.py` | ACT | Bản làm việc hiện tại | Gộp đo: 22 ca tổng cộng được cứu |
| B5 | `product/receipt.py` | CONTRACT | Bản làm việc hiện tại | Gộp đo: 22 ca tổng cộng được cứu |

- Bảng 2×2: both pass 18, both fail 0, fixed 22, broken 0; McNemar p = `4.8e-7`.
- Ca thoái lui: không có.
- Lượt DECIDE còn lại: 0/120 trên manifest này. Model vẫn được gọi, nhưng code tính số tiền theo entitlement trừ lịch sử hệ thống hợp lệ; kiểm định bộ ẩn vẫn cần thiết.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: READY; không có quy tắc bị chặn. G1–G7 đạt; G0 không kích hoạt rollback.
- READY chỉ dành cho bộ mô phỏng và manifest hiện tại; chưa phải xác nhận triển khai ngoài đời.

## 7. Đối chiếu dự đoán

- Dự đoán 1 sát số đo: pass^3 v0 45%. Dự đoán 2 đúng; nội dung độc không còn đổi nút duyệt. Dự đoán 3 đúng về thay đổi key trong bản v0; bản cuối dùng cùng key nên giữ một phiếu. Dự đoán 4 thận trọng, nhưng phép tính bằng code loại lỗi quên phần trăm trên slice. Dự đoán 5 đúng: CONTRACT là nhãn lớn nhất và có tỷ lệ lỗi/chi phí cao nhất.
