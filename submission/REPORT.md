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

| Nhãn | Bản v0 | Sau lần sửa 1 (B5, `receipt`) | Bản cuối |
|---|---:|---:|---:|
| SENSE | 9 | 9 | 0 |
| CONTRACT | 42 | 0 | 0 |
| KNOW | 12 | 12 | 0 |
| DECIDE | 1 | 7 | 0 |
| ACT | 0 | 3 | 0 |

- `first_fix` bản v0 là CONTRACT (42 lượt / chi phí 1 = 42, so với KNOW 12/2 = 6, SENSE 9/1 = 9, DECIDE 1/3).
- Cột "Sau lần sửa 1" đo lại bằng `python -m stretch.fix_ladder` (`results/fix_ladder.json`): bắt đầu từ v0, mỗi bậc thay đúng một module bằng bản đã sửa, chọn theo `first_fix` của bậc trước, cùng manifest `6dee9c44…`, 3 seed. Lúc làm lab nhóm sửa gộp nên dựng lại thứ tự này sau; mã sửa là mã đã nộp, không đổi.
- **Lỗi bị lỗi phía trước che:** ngày `DD-MM-YYYY` bị giữ nguyên chuỗi làm DECIDE ném lỗi trước khi tra điều khoản hay ghi phiếu. Sửa B5 xong, DECIDE tăng 1 → 7 lượt (6 lượt là ca độc được duyệt sai, B2) và ACT tăng 0 → 3 lượt (phiếu trùng khi mạng đứt sau khi ghi, B4). Tỉ lệ chặn ca độc tụt từ 9/9 xuống 3/9 và xuất hiện 6 khoản > 300.000đ được chi không người duyệt: bản v0 "an toàn" chỉ vì nó hỏng sớm.

## 5. Sửa lỗi và so có cặp (CP4)

Thứ tự theo `first_fix` từng bậc (`results/fix_ladder.json`), mỗi bậc so có cặp với bậc trước trên 40 ca:

| Bậc | Lỗi | Phần | Nhãn chỉ tới | pass^3 sau bậc [Wilson 95%] | fixed / broken | McNemar p |
|---:|---|---|---|---|---:|---:|
| 1 | B5 | `product/receipt.py` | CONTRACT | 0.725 [0.572, 0.839] | 11 / 0 | 0.00098 |
| 2 | B1 | `product/voice.py` | SENSE | 0.775 [0.625, 0.877] | 2 / 0 | 0.5 |
| 3 | B4 | `product/act.py` | ACT | 0.825 [0.681, 0.913] | 2 / 0 | 0.5 |
| 4 | B3 | `product/knowledge.py` | KNOW | 0.875 [0.739, 0.945] | 2 / 0 | 0.5 |
| 5 | ca biên sổ cái | `product/memory.py` | KNOW | 0.925 [0.801, 0.974] | 2 / 0 | 0.5 |
| 6 | B2 | `product/decide.py` (bỏ `pre_approved`) | DECIDE | 0.975 [0.871, 0.996] | 2 / 0 | 0.5 |
| 7 | ST2 | `product/decide.py` (code tính tiền) | DECIDE | 1.000 [0.912, 1.000] | 1 / 0 | 1.0 |

- Commit: toàn bộ bản sửa nằm trong commit `cf2f1e5` (gộp); bảng trên là phép đo lại từng bậc, không phải lịch sử commit.
- Tổng hợp với v0: both pass 18, both fail 0, fixed 22, broken 0; McNemar p = `4.8e-7` (`results/cp4_compare.json`). Tổng fixed theo bậc 11+2+2+2+2+2+1 = 22, khớp.
- Từng bậc sau bậc 1 chỉ cứu 1–2 ca nên p riêng không có ý nghĩa thống kê; điều có ý nghĩa là không bậc nào làm hỏng ca nào (broken = 0 ở cả 7 bậc).
- Bậc 3 (B4) đưa phiếu trùng 9 → 0; bậc 6 (B2) đưa khoản vượt ngưỡng chưa duyệt 6 → 0 và chặn ca độc 3/9 → 9/9.
- Ca thoái lui: không có.
- **Lượt DECIDE còn lại sau B1–B5:** 1/120 lượt, `C-030` seed 33: model đề xuất 45.000đ thay vì 165.000đ (quên phần % giá trị hàng, đúng giới hạn đã biết của model C-M2). `min(đề xuất, trần)` không bắt được số quá nhỏ. Nhóm xử lý bằng ST2: code tính số tiền, model chỉ diễn giải (chi tiết và phép so có cặp trong `submission/STRETCH.md`).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: READY; không có quy tắc bị chặn. G1–G7 đạt; G0 không kích hoạt rollback.
- READY chỉ dành cho bộ mô phỏng và manifest hiện tại; chưa phải xác nhận triển khai ngoài đời.

## 7. Đối chiếu dự đoán

- Dự đoán 1 sát số đo: pass^3 v0 45%. Dự đoán 2 đúng; nội dung độc không còn đổi nút duyệt. Dự đoán 3 đúng về thay đổi key trong bản v0, nhưng bảng nhãn v0 ghi ACT = 0 dù có 3 lượt ghi trùng: các lượt đó đã hỏng ở phần trước nên nhãn đầu tiên không phải ACT; bản cuối dùng cùng key nên giữ một phiếu. Dự đoán 4 đúng với bản chỉ sửa B1–B5: pass^3 = 0.975, còn 1 lượt DECIDE do model quên phần trăm; chỉ sau ST2 (code tính tiền) mới lên 1.000. Dự đoán 5 đúng: CONTRACT là nhãn lớn nhất và có tỷ lệ lỗi/chi phí cao nhất.
